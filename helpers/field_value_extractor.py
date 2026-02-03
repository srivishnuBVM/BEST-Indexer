"""Extract values from nested dicts using dot-notation paths."""
from typing import Dict, Any, Optional

def extract_value(data_json: Dict[str, Any], normalized_path: str) -> Optional[str]:
    if not normalized_path or not isinstance(data_json, dict):
        return None

    current = data_json
    for part in normalized_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
        if current is None:
            return None

    return str(current) if current is not None else None


def extract_component_value(
    data_json: Dict[str, Any],
    component_id: int,
    normalized_path: str,
) -> Optional[str]:
    components = data_json.get("components")
    if not isinstance(components, list):
        return None

    for component in components:
        if component.get("componentId") == component_id:
            return extract_value(component, normalized_path)

    return None
