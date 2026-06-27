import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".azure_voice_maker" / "config.json"

DEFAULTS = {
    "subscription_key": "",
    "region": "japaneast",
    "voice_name": "ja-JP-NanamiNeural",
    "language": "ja-JP",
    "speed": "+0%",
    "pitch": "+0%",
    "output_dir": str(Path.home() / "Downloads"),
    "theme": "dark",
}


class Settings:
    def __init__(self):
        self._data = dict(DEFAULTS)
        self._load()

    def _load(self):
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, encoding="utf-8") as f:
                    self._data.update(json.load(f))
            except (json.JSONDecodeError, OSError):
                pass

    def save(self):
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def get(self, key: str):
        return self._data.get(key, DEFAULTS.get(key))

    def set(self, key: str, value):
        self._data[key] = value
