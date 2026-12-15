# Model Manager

[简体中文](README.md) · English

## About

Browse local models in ComfyUI, inspect previews and metadata, and manage model downloads from the same panel.

**Features**

- Browse local folders and previews in the model panel
- Inspect metadata for individual model files
- Manage model downloads from the same panel

## Examples

<details>
<summary>Identify a model by preview and metadata</summary>

![Identify a model by preview and metadata (Chinese diagram)](docs-cn/art/workflow.svg)

</details>

## Usage

1. Open the model manager.
2. Browse local model folders.
3. Inspect previews and metadata.
4. Confirm the model file to load.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-model-manager-offline@2.8.7 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI to load the extension.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

---

[Packaging](PACKAGING.md) · [License](LICENSE) · [Original documentation](README.md#original)
