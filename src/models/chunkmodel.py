from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums.databasenum import DatabaseNum
from pymongo import InsertOne
from bson import ObjectId
from sqlalchemy import select,insert,func,delete

class ChunkModel(BaseDataModel):
    def __init__(self,db_client:object):
        super().__init__(db_client=db_client)
        self.db_client=db_client
    @classmethod
    async def create_instance(cls,db_client:object):
        instance=cls(db_client=db_client)
        return instance
    
    


    async def create_chunk(self,chunk:DataChunk):
        async with self.db_client()as session:
            async with session.begin():
                session.add(chunk)
            await session.commit()
            await session.refresh(chunk)
        return chunk
    
    async def get_chunk(self,chunk_id:str):
        async with self.db_client()as session:
            stmt=select(DataChunk).where(DataChunk.chunk_id==chunk_id)
            result=await session.execute(stmt)
            chunk=result.scalar_one_or_none()
        return chunk
    async def insert_many_chunks(self,chunks:list,batch_size:int=100):
        async with self.db_client()as session:
            async with session.begin():
                for i in range(0,len(chunks),batch_size):
                    batch_chunks=chunks[i:i+batch_size]
                    session.add_all(batch_chunks)
            await session.commit()
        return len(chunks)            
        
    async def delete_chunks_by_project_id(self,project_id:ObjectId):
        async with self.db_client()as session:
            stmt=delete(DataChunk).where(DataChunk.chunk_project_id==project_id)
            result=await session.execute(stmt)
            await session.commit()
        return result.rowcount       
    async def get_project_chunks(self,project_id:ObjectId,page:int=1,page_size:int=100):
        async with self.db_client()as session:
            stmt=select(DataChunk).where(DataChunk.chunk_project_id==project_id).offset((page-1)*page_size).limit(page_size)
            result=await session.execute(stmt)
            chunks=result.scalars().all()
        return chunks    


    async def get_total_chunks_count(self,project_id:ObjectId):
        total_count=0
        async with self.db_client()as session:
            count_sql=select(func.count(DataChunk.chunk_id)).where(DataChunk.chunk_project_id==project_id) 
            records_count=await session.execute(count_sql)
            total_count=records_count.scalar_one_or_none()
        return total_count