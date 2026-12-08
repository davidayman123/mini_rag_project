from ..VectorDbEnums import VectorDbEnum, DistanceMethodEnum, PgvectorTableSchemaEnum, PgvectorDistanceMethodEnum, PgvectorIndexTypeEnum
from ..VectorDbInterface import VectorDbInterface
from models.db_schemes import DataChunk, RetriveeDocument
from typing import List, Dict, Any
import logging
from sqlalchemy.sql import text as sql_text
import json
class PGVectorProvider(VectorDbInterface):
    def __init__(self,db_client,default_vector_size:int=768,distance_method:str=None,index_threshold: int=100):
        self.db_client = db_client
        self.default_vector_size = default_vector_size
        
        self.pgvector_table_prefix = PgvectorTableSchemaEnum._PREFIX.value
        self.logger = logging.getLogger("uvicorn")
        self.index_threshold=index_threshold
        if distance_method == DistanceMethodEnum.COSINE.value:
            distance_method=PgvectorDistanceMethodEnum.COSINE.value
        elif distance_method == DistanceMethodEnum.DOT.value:
            distance_method=PgvectorDistanceMethodEnum.DOT.value   
        self.default_distance_method = distance_method
        self.default_index_name=lambda collection_name:f"{collection_name}_vector_idx"
        
    
    
        
    async def connect(self):
        async with self.db_client() as session:
            async with session.begin():
                await session.execute(sql_text(
                    "CREATE EXTENSION IF NOT EXISTS vector"
                ))

    async def disconnect(self):
        pass

    async def is_index_existed(self,collection_name: str) ->bool:
        index_name=self.default_index_name(collection_name)
        async with self.db_client() as session:
            async with session.begin():
                check_sql=sql_text("""
                SELECT 1
                FROM pg_indexes
                WHERE tablename = :collection_name
                AND indexname = :index_name
                """)

                results=await session.execute(check_sql,{
                    'collection_name':collection_name,
                    'index_name':index_name
                })  
                return bool(results.scalar_one_or_none())  

    async def create_vector_index(self,collection_name:str,index_type: str = PgvectorIndexTypeEnum.HNSW.value):
        
        is_index_existed=await self.is_index_existed(collection_name=collection_name)
        if is_index_existed:
            return False
        async with self.db_client() as session:
            async with session.begin():
                count_sql=sql_text(f'SELECT COUNT(*) FROM {collection_name}')
                result= await session.execute(count_sql)
                records_count=result.scalar_one()

                if records_count <self.index_threshold:
                    return False

                self.logger.info(f"start: creating vector index for collection: {collection_name}")
                index_name=self.default_index_name(collection_name)
                ops = "vector_cosine_ops" if self.default_distance_method == DistanceMethodEnum.COSINE.value else "vector_l2_ops"
                create_idx_sql=sql_text(f'CREATE INDEX {index_name} ON {collection_name} '
                f'USING {index_type} ({PgvectorTableSchemaEnum.VECTOR.value} {ops})')
                
                await session.execute(create_idx_sql)

                self.logger.info(f"END: created vector index for collection: {collection_name}")         
         
    async def reset_vector_idx(self,collection_name:str,index_type: str = PgvectorIndexTypeEnum.HNSW.value
    )->bool:
        index_name=self.default_index_name(collection_name)
        async with self.db_client() as session:
            async with session.begin():
                drop_sql=sql_text(f'DROP INDEX IF EXISTS {index_name}')
                await session.execute(drop_sql)
        return await self.create_vector_index(collection_name=collection_name,index_type=index_type)
                


    async def is_collection_exists(self, collection_name: str) -> bool:
        async with self.db_client() as session:
            async with session.begin():
                list_tbl=sql_text('SELECT * FROM pg_tables WHERE tablename = :collection_name')
                result = await session.execute(list_tbl, {"collection_name": collection_name})
                records=result.scalar_one_or_none()
        return records is not None
               

    async def list_of_all_collections(self) -> List[str]:
        records=[]
        async with self.db_client() as session:
            async with session.begin():
                list_tbl=sql_text('SELECT tablename FROM pg_tables WHERE tablename LIKE :prefix')
                result = await session.execute(list_tbl, {"prefix": f"{self.pgvector_table_prefix}%"})
                records=result.scalars().all()
        return records
    

    async def get_collection_info(self, collection_name: str) -> Dict:
        async with self.db_client() as session:
            async with session.begin():
                list_tbl=sql_text('''SELECT schemaname,tablename,tableowner,tablespace,hasindexes
                FROM pg_tables
                WHERE tablename = :collection_name
                ''')
                count_sql=sql_text(f'SELECT COUNT(*) FROM {collection_name}')
                table_info_result = await session.execute(list_tbl, {"collection_name": collection_name})
                table_info=table_info_result.fetchone()
                if table_info is None:
                    return None
                record_count=(await session.execute(count_sql)).scalar_one()
                return{
                    "table_info":dict(table_info._mapping),
                    "record_count":record_count
                }


    async def delete_collection(self, collection_name: str) -> bool:
        async with self.db_client() as session:
            async with session.begin():
                self.logger.info(f"Dropping collection {collection_name}")
                drop_tbl=sql_text(f'DROP TABLE IF EXISTS {collection_name}')
                await session.execute(drop_tbl)
        return True



    async def create_collection(self, collection_name: str,embedding_size:int, do_reset:bool=False):
        if do_reset:
            _=await self.delete_collection(collection_name=collection_name)
        is_collection_exists=await self.is_collection_exists(collection_name)        
        if not is_collection_exists:
            self.logger.info(f"Creating collection {collection_name} with embedding size {embedding_size}")
            async with self.db_client() as session:
                async with session.begin():
                    create_tbl=sql_text(
                        f'CREATE TABLE {collection_name} ('
                        f'{PgvectorTableSchemaEnum.ID.value} bigserial PRIMARY KEY, '
                        f'{PgvectorTableSchemaEnum.VECTOR.value} vector({embedding_size}), '
                        f'{PgvectorTableSchemaEnum.METADATA.value} jsonb DEFAULT \'{{}}\', '
                        f'{PgvectorTableSchemaEnum.CHUNK_ID.value} integer, '
                        f'{PgvectorTableSchemaEnum.TEXT.value} text, '
                        f'FOREIGN KEY ({PgvectorTableSchemaEnum.CHUNK_ID.value}) REFERENCES chunks(chunk_id)'
                        ')'
                    )
                    await session.execute(create_tbl)
            return True
        return False


    async def insert_one(self, collection_name:str, vector: list,text:str, metadata: dict=None,record_id:str=None):
        is_collection_exists=await self.is_collection_exists(collection_name)
        if not is_collection_exists:
            self.logger.error(f"Collection {collection_name} does not exist.")
            return False
        if not record_id:
            self.logger.error(f"Record ID is required for inserting a record.{collection_name}")
            return False    
        
        async with self.db_client() as session:
            async with session.begin():
                insert_sql=sql_text(f'INSERT INTO {collection_name} '
                f'({PgvectorTableSchemaEnum.VECTOR.value}, {PgvectorTableSchemaEnum.TEXT.value}, {PgvectorTableSchemaEnum.METADATA.value}, {PgvectorTableSchemaEnum.CHUNK_ID.value}) '
                'VALUES (:vector, :text, :metadata, :chunk_id)'
                )
                await session.execute(insert_sql, {
                    "vector": "["+",".join([str(v)for v in vector])+"]",
                      "text": text,
                    "metadata": json.dumps(metadata), "chunk_id": record_id})
                await session.commit()
                await self.create_vector_index(collection_name=collection_name)
    
        return True


    async def insert_many(self, collection_name:str, vectors: list,texts:list, metadatas: list=None,record_ids:list=None,batch_size:int=50):
        is_collection_exists=await self.is_collection_exists(collection_name)
        if not is_collection_exists:
            self.logger.error(f"Collection {collection_name} does not exist.")
            return False
        if len(vectors) != len(record_ids):
            self.logger.error(f"INVALID data items for collection {collection_name}. Length of vectors and record_ids must be same.")
            return False
        if not metadatas:
            metadatas=[None]*len(texts)
        async with self.db_client() as session:
            async with session.begin():
                for i in range(0, len(texts), batch_size):
                    batch_end=i+batch_size
                    batch_vectors = vectors[i:batch_end]
                    batch_texts = texts[i:batch_end]
                    batch_metadatas = metadatas[i:batch_end] if metadatas else [None] * len(batch_texts)
                    batch_record_ids=record_ids[i:batch_end]
                    values=[]
                    for _text, _vector, _metadata, _record_id in zip(batch_texts, batch_vectors, batch_metadatas, batch_record_ids):
                        values.append({
                            "vector": "["+",".join([str(v)for v in _vector])+"]",
                            "text": _text,
                            "metadata": json.dumps(_metadata),
                            "chunk_id": _record_id
                        })
                    batch_insert_sql=sql_text(f'INSERT INTO {collection_name} '
                    f'({PgvectorTableSchemaEnum.VECTOR.value}, {PgvectorTableSchemaEnum.TEXT.value}, {PgvectorTableSchemaEnum.METADATA.value}, {PgvectorTableSchemaEnum.CHUNK_ID.value}) '
                    'VALUES (:vector, :text, :metadata, :chunk_id)'
                    )
                    await session.execute(batch_insert_sql, values)
        await self.create_vector_index(collection_name=collection_name)
                    
        return True
    async def search_by_vector(self, collection_name, vector, limit:int=5):
        is_collection_exists=await self.is_collection_exists(collection_name)
        if not is_collection_exists:
            self.logger.error(f"Collection {collection_name} does not exist.")
            return False
        vector_str="["+",".join([str(v)for v in vector])+"]"
        
        async with self.db_client() as session:
            async with session.begin():
                search_sql=sql_text(
                    f'SELECT {PgvectorTableSchemaEnum.TEXT.value} as text, '
                    f'1 - ({PgvectorTableSchemaEnum.VECTOR.value} <=> :vector) as score '
                    f'FROM {collection_name} '
                    f'ORDER BY score DESC '
                    f'LIMIT :limit'
                )
                result = await session.execute(search_sql, {"vector": vector_str, "limit": limit})
                records=result.fetchall()
                return [
                    RetriveeDocument(
                        text=record.text,
                        score=record.score
                    )
                    for record in records
                ]
        
        