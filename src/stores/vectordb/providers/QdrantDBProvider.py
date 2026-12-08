from ..VectorDbInterface import VectorDbInterface
import logging
from qdrant_client import QdrantClient, models
from ..VectorDbEnums import VectorDbEnum, DistanceMethodEnum
from models.db_schemes import DataChunk, RetriveeDocument
from typing import List, Dict, Any
class QdrantDBProvider(VectorDbInterface):
    def __init__(self,db_client:str,default_vector_size:int=768,distance_method:str=None,index_threshold: int=100):
        self.db_client = db_client
        self.client=None
        self.distance_method = None
        self.default_vector_size = default_vector_size
        if distance_method == DistanceMethodEnum.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnum.EUCLIDEAN.value:
            self.distance_method = models.Distance.EUCLID
        elif distance_method == DistanceMethodEnum.DOT_PRODUCT.value:
            self.distance_method = models.Distance.DOT
        else:
            raise ValueError(f"Unsupported distance method: {distance_method}")
        self.logger = logging.getLogger('uvicorn')
    async def connect(self):
        self.client = QdrantClient(path=self.db_client)
        self.logger.info(f"Connected to QdrantDB at {self.db_client}")
    async def disconnect(self):
        self.client = None
    async def is_collection_exists(self, collection_name:str)->bool:
        return self.client.collection_exists(collection_name=collection_name)
    async def list_of_all_collections(self)->list:
        return self.client.get_collections()
    async def get_collection_info(self, collection_name:str)->dict:
        return self.client.get_collection(collection_name=collection_name)
    async def delete_collection(self, collection_name:str)->bool:
        if self.is_collection_exists(collection_name):
            return self.client.delete_collection(collection_name=collection_name)
        return False         
    async def create_collection(self, collection_name:str, embedding_size:int, do_reset:bool=False):
        if do_reset:
            _=self.delete_collection(collection_name)
        if not self.is_collection_exists(collection_name):
            self.logger.info(f"Creating new qdrant collection : {collection_name}")
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=embedding_size, distance=self.distance_method)
            )
            return True
        return False
    async def insert_one(self, collection_name:str, vector: list,text:str, metadata: dict=None,record_id:str=None):
        if not self.is_collection_exists(collection_name):
            self.logger.error(f"Collection {collection_name} does not exist.")
            return False
        try:
            _=self.client.upload_records(
                collection_name=collection_name,
                records=[
                    models.Record(
                        id=[record_id],
                        vector=vector,
                        payload={
                            "text": text,
                            "metadata": metadata
                        }
                    )
                ]
            )
        except Exception as e:
            self.logger.error(f"Error inserting record: {e}")
            return False    
        return True
    async def insert_many(self, collection_name:str, vectors: list,texts:list, metadatas: list=None,record_ids:list=None,batch_size:int=50):
        if metadatas is None:
            metadatas = [None] * len(texts)
        if record_ids is None:
            record_ids =list(range(0,len(texts)))
        for i in range(0, len(texts), batch_size):
            batch_end=i+batch_size
            batch_vectors = vectors[i:i+batch_size]
            batch_texts = texts[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            batch_record_ids=record_ids[i:batch_end]
            batch_records = [
                models.Record(
                    id=batch_record_ids[x],
                    vector=batch_vectors[x],
                    payload={
                        "text": batch_texts[x],
                        "metadata": batch_metadatas[x],
                    }
                )
                for x in range(len(batch_texts))
            ]
            try:
                _=self.client.upload_records(
                    collection_name=collection_name,
                    records=batch_records
                )
            except Exception as e:
                self.logger.error(f"Error inserting batch: {e}")
                return False
        return True
    async def search_by_vector(self, collection_name, vector, limit:int=5):
        results= self.client.search(
            collection_name=collection_name,
            query_vector=vector,
            limit=limit
        )
        if not results or len(results)==0:
            return None
        return[
            RetriveeDocument(**(
                {
                    "text": result.payload["text"],
                    "score": result.score
                }
            )
                
            )
            for result in results
        ]