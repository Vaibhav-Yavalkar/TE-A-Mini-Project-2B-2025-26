"""
Configuration loader for LegalMind.
Loads YAML config with sensible defaults.
"""

from pathlib import Path
from typing import Any, Optional
import yaml

_BASE_DIR = Path(__file__).resolve().parent.parent.parent


def _load_yaml(path: Path) -> dict:
    """Load YAML file safely."""
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


class Config:
    """Central configuration container."""

    def __init__(self, config_path: Optional[Path] = None):
        path = config_path or (_BASE_DIR / "config" / "config.yaml")
        self._raw = _load_yaml(path)
        self._base_dir = _BASE_DIR

    @property
    def base_dir(self) -> Path:
        return self._base_dir

    def get(self, key: str, default: Any = None) -> Any:
        """Get nested config value (e.g., 'preprocessing.lowercase')."""
        keys = key.split(".")
        val = self._raw
        try:
            for k in keys:
                val = val[k]
            return val
        except (KeyError, TypeError, IndexError):
            return default

    @property
    def raw_dataset_path(self) -> Path:
        return self._base_dir / self.get("paths.raw_dataset", "final_legal_dataset.csv")

    @property
    def processed_dir(self) -> Path:
        return self._base_dir / self.get("paths.processed_dir", "data/processed")

    @property
    def models_dir(self) -> Path:
        return self._base_dir / self.get("paths.models_dir", "models")

    @property
    def cache_dir(self) -> Path:
        return self._base_dir / self.get("paths.cache_dir", "cache")


_config_instance: Optional[Config] = None


def get_config(config_path: Optional[Path] = None) -> Config:
    """Singleton config accessor."""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_path)
    return _config_instance
