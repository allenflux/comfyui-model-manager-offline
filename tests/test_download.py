import asyncio
import gzip
import http.server
import importlib.util
import pathlib
import re
import socketserver
import sys
import tempfile
import threading
import types
import unittest


ROOT = pathlib.Path(__file__).parents[1]


def load_modules(workdir):
    folder_paths = types.ModuleType("folder_paths")
    folder_paths.folder_names_and_paths = {}
    folder_paths.filter_files_extensions = lambda files, extensions: files
    sys.modules["folder_paths"] = folder_paths

    comfy = types.ModuleType("comfy")
    comfy.__path__ = []
    comfy_utils = types.ModuleType("comfy.utils")
    comfy.utils = comfy_utils
    sys.modules["comfy"] = comfy
    sys.modules["comfy.utils"] = comfy_utils

    server = types.ModuleType("server")

    class Routes:
        def get(self, *args, **kwargs):
            return lambda function: function

        post = put = delete = get

    class PromptServer:
        instance = types.SimpleNamespace(routes=Routes(), loop=object(), events=[])

    PromptServer.instance.send_sync = lambda event, data, sid=None: PromptServer.instance.events.append((event, data, sid))
    server.PromptServer = PromptServer
    sys.modules["server"] = server

    package_name = "model_manager_test"
    package = types.ModuleType(package_name)
    package.__path__ = [str(ROOT / "py")]
    sys.modules[package_name] = package
    loaded = {}
    for name in ("config", "utils", "thread", "download"):
        module_name = f"{package_name}.{name}"
        spec = importlib.util.spec_from_file_location(module_name, ROOT / "py" / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        loaded[name] = module

    config, utils = loaded["config"], loaded["utils"]
    config.extension_uri = str(workdir)
    config.serverInstance = PromptServer.instance
    downloads = workdir / "downloads"
    models = workdir / "models"
    downloads.mkdir()
    models.mkdir()
    utils.get_download_path = lambda: str(downloads)
    utils.get_full_path = lambda model_type, path_index, filename: str(models / filename)
    utils.get_model_preview_name = lambda path: "no-preview.png"
    utils.rename_model = lambda source, target: pathlib.Path(source).replace(target)
    return loaded, downloads, models


DATA = b"0123456789abcdef" * 65536


class DownloadHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/gzip":
            encoded = gzip.compress(DATA)
            self.send_response(200)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
            return

        requested_range = self.headers.get("Range")
        if self.path == "/bad-range" and requested_range:
            self.send_response(206)
            self.send_header("Content-Range", f"bytes 0-{len(DATA) - 1}/{len(DATA)}")
            self.send_header("Content-Length", str(len(DATA)))
            self.end_headers()
            self.wfile.write(DATA)
            return

        if self.path == "/ignore-range" or not requested_range:
            self.send_response(200)
            self.send_header("Content-Length", str(len(DATA)))
            self.end_headers()
            self.wfile.write(DATA)
            return

        start = int(re.match(r"bytes=(\d+)-", requested_range).group(1))
        if start >= len(DATA):
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{len(DATA)}")
            self.end_headers()
            return

        body = DATA[start:]
        self.send_response(206)
        self.send_header("Content-Range", f"bytes {start}-{len(DATA) - 1}/{len(DATA)}")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class DownloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = socketserver.TCPServer(("127.0.0.1", 0), DownloadHandler)
        cls.server_url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.modules, self.downloads, self.models = load_modules(pathlib.Path(self.tempdir.name))

    def tearDown(self):
        self.tempdir.cleanup()

    def run_download(self, name, path, partial=None, expected_error=None, size=None):
        download = self.modules["download"]
        manager = download.ModelDownload()
        content = download.TaskContent(
            type="checkpoints",
            pathIndex=0,
            fullname=f"{name}.bin",
            description="",
            downloadPlatform="test",
            downloadUrl=self.server_url + path,
            sizeBytes=len(DATA) if size is None else size,
        )
        manager.set_task_content(name, content)
        manager.download_model_task_status[name] = download.TaskStatus(
            taskId=name,
            type="checkpoints",
            fullname=f"{name}.bin",
            preview="",
            totalSize=content.sizeBytes,
            status="doing",
        )
        if partial is not None:
            (self.downloads / f"{name}.download").write_bytes(DATA[:partial])

        async def execute():
            await manager.download_model_file(name, {}, lambda status: asyncio.sleep(0), interval=999)

        if expected_error:
            with self.assertRaisesRegex(RuntimeError, expected_error):
                asyncio.run(execute())
        else:
            asyncio.run(execute())
            self.assertEqual((self.models / f"{name}.bin").read_bytes(), DATA)

    def test_fresh_resume_range_ignored_and_416_complete(self):
        self.run_download("fresh", "/file")
        self.run_download("resume", "/file", partial=222222)
        self.run_download("ignore", "/ignore-range", partial=333333)
        self.run_download("complete", "/file", partial=len(DATA))

    def test_invalid_resume_offset_is_rejected(self):
        self.run_download("bad", "/bad-range", partial=111111, expected_error="Invalid resume offset")

    def test_encoded_response_uses_decoded_file_size(self):
        self.run_download("gzip", "/gzip", size=0)

    def test_preview_is_optional_and_cleanup_is_idempotent(self):
        utils = self.modules["utils"]
        manager = self.modules["download"].ModelDownload()
        utils.save_model_preview(str(self.downloads / "task.task"), None)
        asyncio.run(manager.delete_model_download_task("missing-task"))


if __name__ == "__main__":
    unittest.main()
