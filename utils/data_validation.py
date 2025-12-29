from typing import List

def ensure_keys(records: List[dict], required_keys: List[str]) -> List[dict]:
    """
    Filter records to only those containing all required keys.
    """
    valid = []
    for r in records:
        if all(k in r for k in required_keys):
            valid.append(r)
    return valid
