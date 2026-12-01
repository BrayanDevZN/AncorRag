"le o prompt"
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent / "prompt.md"
with open(BASE_DIR, "r", encoding="utf-8") as file:

    PROMPT = file.read()