# Model Manager

简体中文 · [English](README.en.md)

## 简介

在 ComfyUI 界面中浏览本地模型、预览图和元数据。

**主要功能**

- 在模型面板浏览本地目录和预览图
- 显示模型文件的元数据
- 可在同一面板管理模型下载任务

## 示例

<details>
<summary>通过预览和元数据查找模型</summary>

![通过预览和元数据查找模型](docs-cn/art/workflow.svg)

</details>

## 使用方法

在模型管理面板中浏览本地目录，通过预览图和元数据区分名称相似的文件。确认需要的模型版本后，再回到画布选择对应文件。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-model-manager-offline@2.8.7 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后加载扩展。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

---

[打包说明](PACKAGING.md) · [许可协议](LICENSE)

<a name="original"></a>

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
