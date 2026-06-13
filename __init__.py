import importlib.util, os

_dir = os.path.dirname(__file__)

def _load(filename):
    spec = importlib.util.spec_from_file_location(filename[:-3], os.path.join(_dir, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

_gemini = _load("gemini_image_node.py")
_enhancer = _load("prompt_enhancer_node.py")

NODE_CLASS_MAPPINGS = {
    **_gemini.NODE_CLASS_MAPPINGS,
    **_enhancer.NODE_CLASS_MAPPINGS,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    **_gemini.NODE_DISPLAY_NAME_MAPPINGS,
    **_enhancer.NODE_DISPLAY_NAME_MAPPINGS,
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
