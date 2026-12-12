import os

import folder_paths

from .py import config, download, information, manager, upload, utils


folder_paths.supported_pt_extensions.add(".gguf")
config.extension_uri = utils.normalize_path(os.path.dirname(__file__))

routes = config.routes

manager.ModelManager().add_routes(routes)
download.ModelDownload().add_routes(routes)
information.Information().add_routes(routes)
upload.ModelUploader().add_routes(routes)


WEB_DIRECTORY = "web"
NODE_CLASS_MAPPINGS = {}
__all__ = ["WEB_DIRECTORY", "NODE_CLASS_MAPPINGS"]
