import importlib.util
import sys
import types
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Stub optional heavy deps so unit tests run cleanly without PIL/requests/torch
sys.modules.setdefault("requests", types.SimpleNamespace())
sys.modules.setdefault("PIL", types.SimpleNamespace(Image=object))
sys.modules.setdefault("PIL.Image", types.SimpleNamespace())
sys.modules.setdefault("numpy", types.SimpleNamespace())
sys.modules.setdefault("torch", types.SimpleNamespace())


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ModelscopeCustomSizeTests(unittest.TestCase):
    def test_api_node_supports_custom_width_and_height(self):
        mod = _load_module("ms_api", REPO_ROOT / "Modelscope_Node" / "modelscope_image_api.py")
        cls = mod.ModelscopeImageAPI
        inputs = cls.INPUT_TYPES()
        self.assertIn("custom", inputs["required"]["ratio"][0])
        self.assertIn("custom_width", inputs["optional"])
        self.assertIn("custom_height", inputs["optional"])

        node = cls()
        self.assertEqual(node._resolve_size("1:1", "1k"), (1024, 1024))
        self.assertEqual(node._resolve_size("custom", "1k", 1280, 720), (1280, 720))
        self.assertEqual(node._resolve_size("1:1", "1k", 960, 640), (960, 640))
        # Custom ratio without positive dimensions falls back safely to 1:1
        self.assertEqual(node._resolve_size("custom", "1k", 0, 0), (1024, 1024))

    def test_web_node_supports_custom_width_and_height(self):
        mod = _load_module("ms_web", REPO_ROOT / "Modelscope_Node" / "modelscope_image_web.py")
        cls = mod.ModelScopeImageWeb
        inputs = cls.INPUT_TYPES()
        self.assertIn("custom", inputs["required"]["ratio"][0])
        self.assertIn("custom_width", inputs["optional"])
        self.assertIn("custom_height", inputs["optional"])

        node = cls()
        self.assertEqual(node._parse_ratio_to_size("custom", 1280, 720), (1280, 720))
        self.assertEqual(node._parse_ratio_to_size("1:1", 800, 600), (800, 600))


if __name__ == "__main__":
    unittest.main()
