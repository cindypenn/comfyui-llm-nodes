"""
LLM 提示词增强节点
输入中文场景描述 → Claude 或 Gemini → 输出完整生图提示词
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")

SYSTEM_PROMPT = """你是一个专业的 AI 生图提示词工程师，专注于中国古风水墨动漫插画风格。

风格规范：
- 画风：2D水彩插画，敦煌壁画配色，山海经插画风格，手绘线条感，水墨晕染笔触
- 色调：朱砂红 #C0392B、墨黑 #1A1A1A、神金 #D4A017、青绿 #2E6B5E
- 人物比例：头身比1:7，非写实但有分量感

任务：
将用户提供的中文场景描述扩写成完整的即梦/ComfyUI 生图正向提示词。
- 保留所有原有要点
- 补充构图、光线、氛围、细节
- 输出中文提示词（即梦用），逗号分隔
- 不要输出任何解释，只输出提示词本身"""


class LLMPromptEnhancer:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "scene_description": ("STRING", {
                    "multiline": True,
                    "default": "在此粘贴 shots.yaml 里的场景描述..."
                }),
                "provider": (["claude", "gemini"], {"default": "claude"}),
                "style_hint": ("STRING", {
                    "multiline": False,
                    "default": "水墨古风，幽冥城地底场景"
                }),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("enhanced_prompt", "negative_prompt")
    FUNCTION = "enhance"
    CATEGORY = "LLM生图"

    def enhance(self, scene_description, provider, style_hint):
        user_message = f"风格提示：{style_hint}\n\n场景描述：\n{scene_description}"

        if provider == "claude":
            result = self._call_claude(user_message)
        else:
            result = self._call_gemini(user_message)

        negative = (
            "3D渲染，写实照片，CGI建模，西方奇幻，日漫萌系，Q版，现代元素，"
            "水印，低质量，模糊，画面中的文字"
        )
        return (result, negative)

    def _call_claude(self, user_message):
        import anthropic

        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key or api_key.startswith("填入"):
            raise ValueError("请先在 E:/ComfyUI/.env 中填写 ANTHROPIC_API_KEY")

        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}]
        )
        return message.content[0].text.strip()

    def _call_gemini(self, user_message):
        from google import genai
        from google.genai import types

        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key or api_key.startswith("填入"):
            raise ValueError("请先在 E:/ComfyUI/.env 中填写 GEMINI_API_KEY")

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=1024,
            )
        )
        return response.text.strip()


NODE_CLASS_MAPPINGS = {
    "LLMPromptEnhancer": LLMPromptEnhancer,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "LLMPromptEnhancer": "LLM 提示词增强（Claude/Gemini）",
}
