"""Build flat index document from normalized config and source data."""

from typing import Dict, Any, List, Tuple

from .field_value_extractor import extract_value, extract_component_value
from .validation_helper import has_content
from app_config import (
    CONFIG_KEY_ENTITIES,
    CONFIG_KEY_STANDALONE_ENTITIES,
    CONFIG_KEY_COMPONENTS,
    CONFIG_KEY_FIELDS,
    FIELD_PROP_VECTORIZABLE,
    FIELD_PROP_NAME,
    FIELD_PROP_NORMALIZED_PATH,
    FIELD_PROP_COMPONENT_ID,
    DATA_KEY_ID,
    DATA_KEY_TENANT_ID,
    DATA_KEY_ENTITY_TYPE_ID,
)


class IndexDocumentBuilder:
    """Builds flat index document from normalized config and data."""

    def add_core_metadata(self, index_doc: Dict[str, Any], data_json: Dict[str, Any]) -> None:
        """Add id, tenantId, entityTypeId to index document."""
        for key in (DATA_KEY_ID, DATA_KEY_TENANT_ID, DATA_KEY_ENTITY_TYPE_ID):
            if key in data_json:
                index_doc[key] = data_json[key]

    def process_fields(
        self,
        fields: List[Dict[str, Any]],
        value_getter,
        index_doc: Dict[str, Any],
    ) -> List[str]:
        """Extract field values into index_doc; return list of vectorizable field names."""
        vectorizable = []

        for field in fields:
            field_name = field.get(FIELD_PROP_NAME)
            path = field.get(FIELD_PROP_NORMALIZED_PATH)

            if not field_name or not path:
                continue

            value = value_getter(path)
            # Always set the field so Azure stores it (empty string instead of null when no content)
            index_doc[field_name] = value if has_content(value) else ""

            if field.get(FIELD_PROP_VECTORIZABLE, False) and has_content(value):
                vectorizable.append(field_name)

        return vectorizable

    def process_entity(
        self,
        entity: Dict[str, Any],
        data_json: Dict[str, Any],
        index_doc: Dict[str, Any],
    ) -> List[str]:
        """Process an entity and its components."""
        vectorizable = []

        # Entity-level fields
        vectorizable.extend(
            self.process_fields(
                entity.get(CONFIG_KEY_FIELDS, []),
                lambda path: extract_value(data_json, path),
                index_doc,
            )
        )

        # Component-level fields
        for component in entity.get(CONFIG_KEY_COMPONENTS, []):
            component_id = component.get(FIELD_PROP_COMPONENT_ID)
            if component_id is None:
                continue

            vectorizable.extend(
                self.process_fields(
                    component.get(CONFIG_KEY_FIELDS, []),
                    lambda path, cid=component_id: extract_component_value(data_json, cid, path),
                    index_doc,
                )
            )

        return vectorizable

    def build_index_doc(
        self,
        normalized_config_json: Dict[str, Any],
        data_json: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], List[str]]:
        """Build index document and list of vectorizable field names."""
        index_doc: Dict[str, Any] = {}
        vectorizable_fields: List[str] = []

        self.add_core_metadata(index_doc, data_json)

        for entity in normalized_config_json.get(CONFIG_KEY_ENTITIES, []):
            vectorizable_fields.extend(
                self.process_entity(entity, data_json, index_doc)
            )

        for entity in normalized_config_json.get(CONFIG_KEY_STANDALONE_ENTITIES, []):
            vectorizable_fields.extend(
                self.process_entity(entity, data_json, index_doc)
            )

        return index_doc, vectorizable_fields
