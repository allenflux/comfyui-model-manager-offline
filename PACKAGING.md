# Packaging & Hardening Summary — `comfyui-model-manager-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-model-manager-offline` |
| Version | `2.8.6` |
| PublisherId | `thirdparty` |
| Python Files Modified | `2` / `10` |
| OOM Preflight Call Sites Guarded | `0` |
| HuggingFace Calls Hardened (`local_files_only=True`) | `0` |
| Runtime `pip` Calls Neutralized | `1` |
| `torch.cuda.empty_cache()` Guarded | `0` |
| Public Sanitization | 公开化元数据脱敏 |
| Non-Runtime Bloat / Venv Files Stripped | `6` |
| Syntax Check (`compile` all `.py`) | **PASS** (`0` compiled) |
| Strict Public Safety Scan (text + binary) | **PASS** (0 internal domains/IPs/secrets) |

## Offline startup

The extension registers its existing routes and serves the bundled `web/` files on startup. Startup does not read `requirements.txt`, install Python packages, or download and replace the web files. This package has no graph node IDs. A user-initiated Civitai metadata lookup requires `markdownify` and its dependencies in the image and reports the missing dependency when invoked.

The staged source registered 19 routes in a disconnected, 2.5 GiB Linux amd64 container based on `comfyui:0.46.0-5090-test` (`sha256:dd93e610c69d675c246d336015c838b364825df0cbb07e4dfe87b5977382a6af`). Startup exercised the bundled web path and a local model listing, with HTTP requests and subprocesses rejected during extension import. The missing `markdownify` test passed, and the 11 existing tests passed in the same container. The eventual release ZIP and browser workflows still need separate verification.
