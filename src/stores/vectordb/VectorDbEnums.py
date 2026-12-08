from enum import Enum
class VectorDbEnum(Enum):
    QDRANT = "QDRANT"
    PGVECTOR = "PGVECTOR"
class DistanceMethodEnum(Enum):
    COSINE = "COSINE"
    EUCLIDEAN = "EUCLIDEAN"
    DOT_PRODUCT = "DOT_PRODUCT" 
class PgvectorTableSchemaEnum(Enum):
    ID = "id"
    VECTOR = "vector"
    METADATA = "metadata"
    TEXT="text"
    CHUNK_ID = "chunk_id"
    _PREFIX="pgvector"
class PgvectorDistanceMethodEnum(Enum):
    COSINE = "vector_cosine_ops"
    DOT_PRODUCT = "vector_12_ops"

class PgvectorIndexTypeEnum(Enum):
    IVFFLAT = "ivfflat"
    HNSW = "hnsw"
                