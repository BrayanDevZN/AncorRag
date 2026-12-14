"Pega todos os objetos de app das tools e coloca em um dict"
import importlib
from pathlib import Path


def get_tools() -> dict:
    base_dir = Path(__file__).resolve().parent
    tools = {}

    for path in base_dir.glob("*.py"):
        if path.name in ("__init__.py", Path(__file__).name):
            continue

        module = importlib.import_module(f"{__package__}.{path.stem}")
        app = getattr(module, "app", None)

        if app is not None:
            tools[path.stem] = app

    return tools
