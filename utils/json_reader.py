import json
from pathlib import Path
from typing import List, Any

def load_json(file_path: str | Path) -> List[dict]:
    """
    Load a JSON file that contains a list of objects.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")

    with path.open("r", encoding="utf-8") as f:
        data: Any = json.load(f)

    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        return data.get("items", [])
    else:
        raise ValueError("Unsupported JSON structure")
