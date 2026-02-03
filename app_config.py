from dotenv import load_dotenv
import os

load_dotenv()

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# Azure AI Search Configuration
AZURE_SEARCH_SERVICE_URL = os.getenv("AZURE_SEARCH_SERVICE_URL")
AZURE_SEARCH_ADMIN_KEY = os.getenv("AZURE_SEARCH_ADMIN_KEY")
AZURE_SEARCH_INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME")

# Field name constants (base uses "content_concat")
CONTENT_CONCAT = "content_concat"
CONTENT_CONCAT_STRING = "content_concat_string"
CONTENT_CONCAT_STRUCTURED = "content_concat_structured"
VECTOR_SUFFIX = "_vector"

# Configuration JSON Keys
CONFIG_KEY_ENTITIES = 'entities'
CONFIG_KEY_STANDALONE_ENTITIES = 'standalone_entities'
CONFIG_KEY_COMPONENTS = 'components'
CONFIG_KEY_FIELDS = 'fields'

# Field Property Keys
FIELD_PROP_PII = 'pii'
FIELD_PROP_VECTORIZABLE = 'vectorizable'
FIELD_PROP_NAME = 'name'
FIELD_PROP_NORMALIZED_PATH = '_normalized_path'
FIELD_PROP_COMPONENT_ID = 'componentId'

# Data JSON Keys
DATA_KEY_ID = 'id'
DATA_KEY_TENANT_ID = 'tenantId'
DATA_KEY_ENTITY_TYPE_ID = 'entityTypeId'

# Schema Keys
SCHEMA_KEY_FIELDS = 'fields'
SCHEMA_KEY_NAME = 'name'
SCHEMA_KEY_TYPE = 'type'
SCHEMA_KEY_SEARCHABLE = 'searchable'

# Azure Search Schema Types
SCHEMA_TYPE_STRING = 'Edm.String'
SCHEMA_TYPE_COMPLEX = 'Edm.ComplexType'

# Base entity index field names (for pushing content to base index)
BASE_CONTENT_CONCAT_FIELD = CONTENT_CONCAT
BASE_CONTENT_VECTOR_FIELD = "content_vector"

# Embedding Configuration
DEFAULT_EMBEDDING_DEPLOYMENT = 'text-embedding-ada-002'
DEFAULT_EMBEDDING_DIMENSIONS = 1536

# PII Redaction Configuration
DEFAULT_PII_LANGUAGE = 'en'

# Azure Search Batch Configuration
AZURE_SEARCH_MAX_DOCS_PER_BATCH = 1000
AZURE_SEARCH_INDEX_API_VERSION = "2023-11-01"

# Search Actions
SEARCH_ACTION_MERGE_OR_UPLOAD = "mergeOrUpload"