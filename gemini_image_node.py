"""
Gemini 直接生图节点
调用 Gemini 2.0 Flash 图像生成 API，返回 ComfyUI IMAGE tensor
"""
import os
import base64
import io
import numpy as np
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")


class GeminiImageGenerator:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "水彩插画，敦煌壁画配色，山海经风格，古风场景"
                }),
                "model": (["gemini-2.5-flash-image", "gemini-3.1-flash-image-preview", "gemini-3-pro-image", "imagen-4.0-generate-001", "imagen-4.0-fast-generate-001"], {
                    "default": "gemini-2.5-flash-image"
                }),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
            },
            "optional": {
                "negative_prompt": ("STRING", {
                    "multiline": True,
                    "default": "低质量，模糊，写实照片，3D渲染"
                }),
                "image": ("IMAGE",),
                "image_2": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "generate"
    CATEGORY = "LLM生图"
    OUTPUT_NODE = False

    def generate(self, prompt, model, seed, negative_prompt="", image=None, image_2=None):
        from google import genai
        from google.genai import types
        from PIL import Image
        import torch

        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key or api_key.startswith("填入"):
            raise ValueError("请先在 E:/ComfyUI/.env 中填写 GEMINI_API_KEY")

        client = genai.Client(api_key=api_key)

        full_prompt = prompt
        if negative_prompt:
            full_prompt += f"\n\nAvoid: {negative_prompt}"

        def _tensor_to_pil(t):
            arr = (t[0].cpu().numpy() * 255.0).clip(0, 255).astype(np.uint8)
            return Image.fromarray(arr)

        contents = []
        if image is not None:
            contents.append(_tensor_to_pil(image))
        if image_2 is not None:
            contents.append(_tensor_to_pil(image_2))
        contents.append(full_prompt)

        if len(contents) == 1:
            contents = contents[0]

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE", "TEXT"],
                seed=seed if seed != 0 else None,
            )
        )

        image_data = None
        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                image_data = base64.b64decode(part.inline_data.data)
                break

        if image_data is None:
            raise RuntimeError(f"Gemini 未返回图片。响应文本: {response.text[:200] if hasattr(response, 'text') else '无'}")

        pil_img = Image.open(io.BytesIO(image_data)).convert("RGB")
        img_array = np.array(pil_img).astype(np.float32) / 255.0
        # ComfyUI IMAGE shape: (batch, H, W, C)
        import torch
        tensor = torch.from_numpy(img_array).unsqueeze(0)
        return (tensor,)


NODE_CLASS_MAPPINGS = {
    "GeminiImageGenerator": GeminiImageGenerator,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "GeminiImageGenerator": "Gemini 直接生图",
}
