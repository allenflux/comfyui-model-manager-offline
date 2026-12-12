import copy
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest import mock


ROOT = pathlib.Path(__file__).parents[1]


def load_information_module():
    folder_paths = types.ModuleType("folder_paths")
    sys.modules["folder_paths"] = folder_paths

    markdownify = types.ModuleType("markdownify")
    markdownify.markdownify = lambda value: value
    sys.modules["markdownify"] = markdownify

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
        instance = types.SimpleNamespace(routes=Routes())

    server.PromptServer = PromptServer
    sys.modules["server"] = server

    package_name = "model_manager_information_test"
    package = types.ModuleType(package_name)
    package.__path__ = [str(ROOT / "py")]
    sys.modules[package_name] = package

    for name in ("config", "utils", "thread"):
        module_name = f"{package_name}.{name}"
        spec = importlib.util.spec_from_file_location(module_name, ROOT / "py" / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

    module_name = f"{package_name}.information"
    spec = importlib.util.spec_from_file_location(module_name, ROOT / "py" / "information.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


MODEL_RESPONSE = {
    "name": "Test Model",
    "type": "Checkpoint",
    "creator": {"username": "tester"},
    "modelVersions": [
        {
            "id": 22,
            "name": "v22",
            "baseModel": "Test",
            "trainedWords": [],
            "images": [],
            "files": [
                {
                    "name": "test.safetensors",
                    "type": "Model",
                    "sizeKB": 1,
                    "downloadUrl": "https://www.civitai.red/api/download/models/22",
                    "hashes": {},
                    "metadata": {},
                }
            ],
        }
    ],
}


class InformationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.information = load_information_module()

    def test_www_red_uses_apex_api_and_download_host(self):
        with mock.patch.object(self.information, "_get_json", return_value=MODEL_RESPONSE) as get_json:
            models = self.information.CivitaiModelSearcher("www.civitai.red").search_by_url(
                "https://www.civitai.red/models/11?modelVersionId=22"
            )

        get_json.assert_called_once_with("https://civitai.red/api/v1/models/11")
        self.assertEqual(models[0]["downloadUrl"], "https://civitai.red/api/download/models/22")
        self.assertIn("https://civitai.red/models/11", models[0]["description"])

    def test_missing_requested_version_is_an_error(self):
        with mock.patch.object(self.information, "_get_json", return_value=MODEL_RESPONSE):
            with self.assertRaisesRegex(RuntimeError, "version 999 was not found"):
                self.information.CivitaiModelSearcher("civitai.red").search_by_url(
                    "https://civitai.red/models/11?modelVersionId=999"
                )

    def test_civarchive_uses_verified_huggingface_mirror(self):
        model_response = copy.deepcopy(MODEL_RESPONSE)
        model_response["modelVersions"][0]["files"][0]["hashes"] = {"SHA256": "ABCD1234"}
        model_response["modelVersions"][0]["files"].append(
            {
                "id": 99,
                "name": "test.yaml",
                "type": "Config",
                "sizeKB": 1,
                "downloadUrl": "https://civitai.red/api/download/models/22?fileId=99",
                "hashes": {},
                "metadata": {},
            }
        )
        mirror_url = "https://huggingface.co/tester/models/resolve/main/test.safetensors"
        mirror_tree = [
            {
                "path": "test.safetensors",
                "size": 1024,
                "lfs": {"oid": "abcd1234", "size": 1024},
            }
        ]

        def get_json(url):
            if url == "https://civitai.red/api/v1/models/11":
                return model_response
            if url == "https://huggingface.co/api/models/tester/models/tree/main?recursive=true&expand=true":
                return mirror_tree
            self.fail(f"Unexpected URL: {url}")

        with (
            mock.patch.object(self.information, "_get_json", side_effect=get_json),
            mock.patch.object(
                self.information,
                "_get_text",
                return_value=f'<a href="{mirror_url}">mirror</a>',
            ) as get_text,
        ):
            models = self.information.CivArchiveModelSearcher("www.civarchive.com").search_by_url(
                "https://www.civarchive.com/models/11?modelVersionId=22"
            )

        get_text.assert_called_once_with("https://civarchive.com/models/11?modelVersionId=22")
        self.assertEqual(models[0]["downloadPlatform"], "civarchive")
        self.assertEqual(models[0]["downloadUrl"], mirror_url)
        self.assertEqual(models[0]["metadata"]["source"], "civarchive")
        self.assertEqual(models[0]["files"][0]["downloadPlatform"], "civarchive")
        self.assertEqual(models[0]["files"][1]["downloadPlatform"], "civitai")

    def test_civarchive_rejects_mirror_with_wrong_hash(self):
        model_response = copy.deepcopy(MODEL_RESPONSE)
        model_response["modelVersions"][0]["files"][0]["hashes"] = {"SHA256": "EXPECTED"}
        mirror_url = "https://huggingface.co/tester/models/resolve/main/test.safetensors"

        def get_json(url):
            if url == "https://civitai.red/api/v1/models/11":
                return model_response
            return [
                {
                    "path": "test.safetensors",
                    "size": 1024,
                    "lfs": {"oid": "wrong", "size": 1024},
                }
            ]

        with (
            mock.patch.object(self.information, "_get_json", side_effect=get_json),
            mock.patch.object(self.information, "_get_text", return_value=mirror_url),
        ):
            models = self.information.CivArchiveModelSearcher().search_by_url(
                "https://civarchive.com/models/11?modelVersionId=22"
            )

        self.assertEqual(models[0]["downloadPlatform"], "civitai")
        self.assertEqual(models[0]["downloadUrl"], "https://civitai.red/api/download/models/22")

    def test_civarchive_rejects_mirror_with_wrong_size(self):
        model_response = copy.deepcopy(MODEL_RESPONSE)
        model_response["modelVersions"][0]["files"][0]["hashes"] = {"SHA256": "EXPECTED"}
        mirror_url = "https://huggingface.co/tester/models/resolve/main/test.safetensors"

        def get_json(url):
            if url == "https://civitai.red/api/v1/models/11":
                return model_response
            return [
                {
                    "path": "test.safetensors",
                    "size": 2048,
                    "lfs": {"oid": "expected", "size": 2048},
                }
            ]

        with (
            mock.patch.object(self.information, "_get_json", side_effect=get_json),
            mock.patch.object(self.information, "_get_text", return_value=mirror_url),
        ):
            models = self.information.CivArchiveModelSearcher().search_by_url(
                "https://civarchive.com/models/11?modelVersionId=22"
            )

        self.assertEqual(models[0]["downloadPlatform"], "civitai")
        self.assertEqual(models[0]["downloadUrl"], "https://civitai.red/api/download/models/22")

    def test_civarchive_page_failure_keeps_civitai_source(self):
        with (
            mock.patch.object(self.information, "_get_json", return_value=MODEL_RESPONSE),
            mock.patch.object(
                self.information,
                "_get_text",
                side_effect=self.information.requests.Timeout("archive unavailable"),
            ),
        ):
            models = self.information.CivArchiveModelSearcher().search_by_url(
                "https://civarchive.com/models/11?modelVersionId=22"
            )

        self.assertEqual(models[0]["downloadPlatform"], "civitai")
        self.assertEqual(models[0]["downloadUrl"], "https://civitai.red/api/download/models/22")

    def test_civarchive_host_selects_civarchive_searcher(self):
        searcher = self.information.Information().get_model_searcher_by_url(
            "https://civarchive.com/models/11?modelVersionId=22"
        )
        self.assertIsInstance(searcher, self.information.CivArchiveModelSearcher)


if __name__ == "__main__":
    unittest.main()
