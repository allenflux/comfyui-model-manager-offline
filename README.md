<h1 align="center"><img width="100%" src="docs-cn/art/header.svg" alt="Model Manager · 浏览本地模型并查看预览图与元数据"></h1>

<p align="center"><a href="#install"><img src="docs-cn/art/setup.svg" alt="安装指南" width="144"></a></p>

在 ComfyUI 界面中浏览本地模型、预览图和元数据。通过模型管理面板查找文件、核对模型信息和管理下载任务。

## 使用示例

![打开模型管理面板 → 浏览本地模型目录 → 查看预览图和元数据 → 核对要加载的模型文件](docs-cn/art/workflow.svg)

<a name="install"></a>

## 安装与定位

接口参考版本 **2.8.7**　·　**界面或启动扩展**　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

配置好对应的 Registry 后，执行以下命令。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-model-manager-offline@2.8.7 --mode local --no-deps --exit-on-fail
```

## 参考资料

[打包说明](PACKAGING.md)　 / 　[许可协议](LICENSE)　 / 　[原版说明](#original)

<a name="original"></a>

## 原版说明

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-model-manager-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`ComfyUI-Model-Manager`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`0` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `1` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `1` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
