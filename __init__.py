"""Indexing module for Azure Search."""

from .main import main
from .helpers.config_normalizer import ConfigNormalizer
from .helpers.field_value_extractor import extract_value, extract_component_value
from .helpers.index_document_builder import IndexDocumentBuilder
from .azure import AzureSearchRestClient, fetch_azure_search_schema
from .helpers.content_concat_processor import process_content_concat

__version__ = "0.1.0"
__all__ = [
    "main",
    "ConfigNormalizer",
    "IndexDocumentBuilder",
    "extract_value",
    "extract_component_value",
    "AzureSearchRestClient",
    "fetch_azure_search_schema",
    "process_content_concat",
]
