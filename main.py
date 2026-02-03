import copy
import json
import sys
from typing import Dict, Any, List

from vector_embeddings.azure_vector_embeddings import AzureEmbeddingsService
from azure import fetch_azure_search_schema

from helpers.config_normalizer import ConfigNormalizer
from helpers.index_document_builder import IndexDocumentBuilder
from helpers.content_concat_processor import process_content_concat

from vector_generator import VectorGenerator
from pii_redaction.pii_redactor import PIIRedactor
from document_indexer import DocumentIndexer

from app_config import (
    CONTENT_CONCAT_STRING,
    BASE_CONTENT_CONCAT_FIELD,
    BASE_CONTENT_VECTOR_FIELD,
)


def _build_aggregated_content(doc_list: List[tuple]) -> str:
    """Aggregated content_concat: id from dataJson then content per doc, joined by newlines."""
    parts = []
    for doc_id, content in doc_list:
        parts.append(doc_id)
        parts.append(content or "")
    return "\n".join(parts)


def _index_content_to_base(base_index_name: str, base_doc: Dict[str, Any]) -> None:
    """Push one base document (id, content_concat, content_vector) to the base index."""
    DocumentIndexer(index_name=base_index_name).index_documents([base_doc])


def main(index_config: Dict[str, Any], push_to_base: bool = True) -> Dict[str, Any]:
    """
    Pipeline: normalize → build doc → [content concat only if non-base] → redact PII → vectors → index.
    Base entity: fields + vectors only. Non-base: fetch base schema for content_concat, then push to base.
    """
    raw_config = index_config["configJson"]
    config_json = json.loads(raw_config) if isinstance(raw_config, str) else raw_config
    data_json = index_config["dataJson"]
    index_name = index_config.get("searchConfigId")
    is_base = index_config.get("isBaseEntitySchema", True)
    base_index_name = index_config.get("baseSearchConfigId") if not is_base else None

    # 1. Normalize config
    normalized_config = ConfigNormalizer().normalize(config_json)
    print(normalized_config)

    # 2. Build index document
    index_doc, vectorizable_fields = IndexDocumentBuilder().build_index_doc(
        normalized_config,
        data_json
    )

    # 3. Content concatenation (non-base only: fetch base schema, process content concat)
    content_concat_field = None
    if not is_base and base_index_name:
        base_schema = fetch_azure_search_schema(base_index_name)
        index_doc, content_concat_field = process_content_concat(index_doc, base_schema)

    # 4. Redact PII
    index_doc = PIIRedactor().redact_pii_from_index_doc(index_doc, normalized_config)

    # 5. Vector generation
    fields_to_vectorize = list(vectorizable_fields)
    if content_concat_field:
        fields_to_vectorize.append(content_concat_field)
    VectorGenerator(AzureEmbeddingsService()).generate_vectors(index_doc, fields_to_vectorize)

    DocumentIndexer(index_name=index_name).index_documents([index_doc])

    if push_to_base and not is_base and base_index_name and content_concat_field:
        content_value = index_doc.get(content_concat_field) or index_doc.get(CONTENT_CONCAT_STRING) or ""
        content_str = index_doc["id"] + "\n" + content_value
        vector = AzureEmbeddingsService().generate_embedding(content_str)
        base_doc = {"id": index_doc["id"], BASE_CONTENT_CONCAT_FIELD: content_str}
        if vector:
            base_doc[BASE_CONTENT_VECTOR_FIELD] = vector
        _index_content_to_base(base_index_name, base_doc)

    return index_doc


def main_many(index_configs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Run the pipeline for each config, then push one aggregated base document (Option B)."""
    results = [main(cfg, push_to_base=False) for cfg in index_configs]

    if not results:
        return results

    first_cfg = index_configs[0]
    base_index_name = first_cfg.get("baseSearchConfigId")
    if not base_index_name or first_cfg.get("isBaseEntitySchema", True):
        return results

    # One base doc: id = first doc id, content_concat = all sections (Option B)
    content_field = "content_concat" if "content_concat" in results[0] else CONTENT_CONCAT_STRING
    doc_list = [(r["id"], r.get(content_field) or "") for r in results]
    aggregated = _build_aggregated_content(doc_list)

    embeddings = AzureEmbeddingsService()
    vector = embeddings.generate_embedding(aggregated)
    base_doc = {"id": results[0]["id"], BASE_CONTENT_CONCAT_FIELD: aggregated}
    if vector:
        base_doc[BASE_CONTENT_VECTOR_FIELD] = vector
    _index_content_to_base(base_index_name, base_doc)

    return results


# Testing as of now.
if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "10-docs":
            with open("test_data/index_config_10_docs.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            top = {k: v for k, v in data.items() if k not in ("configJson", "indexConfigs")}
            # Same configJson for all 10; each doc gets its own deep copy so no shared refs
            index_configs: List[Dict[str, Any]] = [
                {**copy.deepcopy(top), "configJson": copy.deepcopy(data["configJson"]), "dataJson": copy.deepcopy(item["dataJson"])}
                for item in data["indexConfigs"]
            ]
            results = main_many(index_configs)
            print(f"Indexed {len(results)} documents. IDs: {[r.get('id') for r in results]}")
        else:
            with open("test_data/index_config.json", "r", encoding="utf-8") as f:
                index_config = json.load(f)
            result = main(index_config)
            VECTOR_PREVIEW_LENGTH = 5
            for key, value in result.items():
                if isinstance(value, list) and key.endswith("_vector"):
                    result[key] = value[:VECTOR_PREVIEW_LENGTH]
            print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print("Error:", e)
