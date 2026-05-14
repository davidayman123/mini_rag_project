from enum import Enum
class VectorDbEnum(Enum):
    QDRANT = "QDRANT"
class DistanceMethodEnum(Enum):
    COSINE = "COSINE"
    EUCLIDEAN = "EUCLIDEAN"
    DOT_PRODUCT = "DOT_PRODUCT"    