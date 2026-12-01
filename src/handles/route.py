"Pega todos os objetos de api route e coloca em um dict"
import importlib
from pathlib import Path


def get_handles() -> dict:
    base_dir = Path(__file__).resolve().parent
    routes = {}

    for path in base_dir.glob("*.py"):
        if path.name in ("__init__.py", Path(__file__).name):
            continue

        module = importlib.import_module(f"{__package__}.{path.stem}")
        router = getattr(module, "router", None)

        if router is not None:
            routes[path.stem] = router

    return routes


print(get_handles())