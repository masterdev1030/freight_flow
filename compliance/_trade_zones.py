import yaml
from pathlib import Path

_trade_zones_cache = None


def get_trade_zones():
    global _trade_zones_cache
    if _trade_zones_cache is None:
        config_path = Path(__file__).resolve().parent.parent / "config" / "trade_zones.yaml"
        with open(config_path) as f:
            _trade_zones_cache = yaml.safe_load(f)
    return _trade_zones_cache
