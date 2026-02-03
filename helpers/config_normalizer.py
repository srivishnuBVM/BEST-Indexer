"""Config Normalizer - Normalizes field paths and flattens names for indexing."""

import json
from typing import Dict, Any

from app_config import (
    CONFIG_KEY_ENTITIES,
    CONFIG_KEY_STANDALONE_ENTITIES,
    CONFIG_KEY_COMPONENTS,
    CONFIG_KEY_FIELDS,
)


class ConfigNormalizer:
    """Normalizes config field paths and flattens names for indexing."""

    def normalize_field(self, field: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a single field definition."""
        if "name" not in field:
            return field
        raw_name = field["name"]
        normalized_path = raw_name.rstrip(":").strip()
        flat_name = normalized_path.replace(".", "_")
        normalized = field.copy()
        normalized["name"] = flat_name
        normalized["_original_name"] = raw_name
        normalized["_normalized_path"] = normalized_path
        return normalized

    def normalize_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Walk the config tree and normalize all fields."""
        normalized = config.copy()
        for entity in normalized.get(CONFIG_KEY_ENTITIES, []):
            if CONFIG_KEY_FIELDS in entity:
                entity[CONFIG_KEY_FIELDS] = [self.normalize_field(f) for f in entity[CONFIG_KEY_FIELDS]]
            for component in entity.get(CONFIG_KEY_COMPONENTS, []):
                if CONFIG_KEY_FIELDS in component:
                    component[CONFIG_KEY_FIELDS] = [self.normalize_field(f) for f in component[CONFIG_KEY_FIELDS]]
        for entity in normalized.get(CONFIG_KEY_STANDALONE_ENTITIES, []):
            if CONFIG_KEY_FIELDS in entity:
                entity[CONFIG_KEY_FIELDS] = [self.normalize_field(f) for f in entity[CONFIG_KEY_FIELDS]]
        return normalized

    def normalize(self, config_json: Any) -> Dict[str, Any]:
        """Entry point. Accepts dict or JSON string."""
        if isinstance(config_json, str):
            config_json = json.loads(config_json)

        return self.normalize_config(config_json)
