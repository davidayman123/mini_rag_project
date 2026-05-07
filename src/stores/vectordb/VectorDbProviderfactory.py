from .providers import QdrantDBProvider
from .VectorDbEnums import VectorDbEnum, DistanceMethodEnum
from controllers.BaseController import BaseController
class VectorDbProviderFactory:
    def __init__(self,config:dict):
        self.config = config
        self.base_controller = BaseController()
    def create_provider(self,provider:str):
        if provider == VectorDbEnum.QDRANT.value:
            db_path = self.base_controller.get_database_path(dbname=self.config.VECTORDATABASEPATH)
            return QdrantDBProvider(
                db_path=self.config.VECTORDATABASEPATH,
                distance_method=self.config.DISTANCE_METHOD
            )
        return None