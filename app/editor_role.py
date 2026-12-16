import json
import os

def parse_role(user):
    if not isinstance(user, dict):
        return False
    try:
        return int(user.get("Is_sardabir") or 0) == 1
    except (TypeError, ValueError):
        return False

def _path():
    base = os.getenv("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "PyNegar", "auth_role.json")


def load_role():
    try:
        with open(_path(), encoding="utf-8") as file:
            return parse_role(json.load(file))
    except (OSError, ValueError):
        return None

def save_role(is_editor):
    try:
        path = _path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump({"Is_sardabir": 1 if is_editor else 0}, file)
    except OSError:
        pass
