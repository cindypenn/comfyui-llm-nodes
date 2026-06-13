# comfyui_llm_nodes

涂山有苏项目自用 ComfyUI 自定义节点包，封装 LLM/生成式 API 为 ComfyUI 节点。

## 节点列表

| 节点 | 文件 | 用途 |
|------|------|------|
| Gemini 直接生图 | `gemini_image_node.py` | 调用 Gemini 2.5 Flash Image / Imagen 4，文生图 / 单图生图 / 双图生图（支持 `image` + `image_2` 双锚）|
| Prompt Enhancer | `prompt_enhancer_node.py` | 调用 LLM 把简短提示词扩写成 SDXL 用的精细提示 |

## 依赖

- `google-genai` SDK
- `python-dotenv`
- API Key：`E:/ComfyUI/.env` 的 `GEMINI_API_KEY`

## 安装

直接克隆到 ComfyUI 的 custom_nodes 目录：

```bash
cd ComfyUI/custom_nodes
git clone <remote-url> comfyui_llm_nodes
```

## 设计原则

- ComfyUI 主仓 `.gitignore` 排除整个 `custom_nodes/`，第三方节点各自独立成仓
- 本仓只放节点代码，不放模型/工作流（工作流在 `ComfyUI/workflows/`，由项目仓管理）
- API Key 永远从 `E:/ComfyUI/.env` 读，禁止硬编码
