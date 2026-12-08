from .providers import QdrantDBProvider, PGVectorProvider
from .VectorDbEnums import VectorDbEnum, DistanceMethodEnum
from controllers.BaseController import BaseController
from sqlalchemy.orm import sessionmaker 
class VectorDbProviderFactory:
    def __init__(self,config:dict,db_client:sessionmaker=None):
        self.config = config
        self.base_controller = BaseController()
        self.db_client = db_client
    def create_provider(self,provider:str):
        if provider == VectorDbEnum.QDRANT.value:
            quadrant_db_client = self.base_controller.get_database_path(dbname=self.config.VECTORDATABASEPATH)
            return QdrantDBProvider(
                db_path=quadrant_db_client,
                distance_method=self.config.DISTANCE_METHOD,
            )

        if provider == VectorDbEnum.PGVECTOR.value:
            return PGVectorProvider(
                db_client=self.db_client,
                distance_method=self.config.DISTANCE_METHOD,
                default_vector_size=self.config.EMBEDDING_MODEL_SIZE,
                index_threshold=self.config.VECTOR_DB_PGVECTOR_index_THRESHOLD
            )
        return None