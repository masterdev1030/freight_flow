import os
import json
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    def __init__(self):
        self.base_dir = _BASE_DIR
        self.data_dir = _BASE_DIR / "data"
        self.config_dir = _BASE_DIR / "config"
        self.templates_dir = _BASE_DIR / "documents" / "templates"

        self.default_currency = "USD"
        self.distance_unit = "km"
        self.weight_unit = "kg"

        self._ports = None
        self._airports = None
        self._hs_codes = None
        self._countries = None
        self._emissions = None

    def _load_json(self, filename):
        with open(self.data_dir / filename) as f:
            return json.load(f)

    @property
    def ports(self):
        if self._ports is None:
            self._ports = self._load_json("ports.json")
        return self._ports

    @property
    def airports(self):
        if self._airports is None:
            self._airports = self._load_json("airports.json")
        return self._airports

    @property
    def hs_codes(self):
        if self._hs_codes is None:
            self._hs_codes = self._load_json("hs_codes.json")
        return self._hs_codes

    @property
    def countries(self):
        if self._countries is None:
            self._countries = self._load_json("country_codes.json")
        return self._countries

    @property
    def emission_factors(self):
        if self._emissions is None:
            self._emissions = self._load_json("emission_factors.json")
        return self._emissions


_settings_instance = None

def get_settings():
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance
