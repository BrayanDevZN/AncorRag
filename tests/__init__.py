"Os testes usam a lib publicada (import ancor), não a pasta ancor/ do repositório"
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

#Tira a raiz do projeto do sys.path, senão o import acha a pasta ancor/ local antes da instalada
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != ROOT]

import ancor

if Path(ancor.__file__).resolve().is_relative_to(ROOT / "ancor"):
    raise ImportError(f"import ancor veio do repositório ({ancor.__file__}); instale a lib: pip install ancor")
