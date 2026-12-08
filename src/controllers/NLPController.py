from typing import List
from .BaseController import BaseController
from models.db_schemes import Project,DataChunk
from stores.llm.LLMenum import documentTypeEnum
import json
import logging
class NLPController(BaseController):
    def __init__(self,vector_db_client,generation_client,embedding_client,templete_parser):
        super().__init__()
        self.vector_db_client=vector_db_client
        self.generation_client=generation_client
        self.embedding_client=embedding_client
        self.templete_parser=templete_parser
        self.logger = logging.getLogger(__name__)  # ← add this

    def create_collection_name(self,project_id:str):
        return f"collection{self.vector_db_client.default_vector_size}_{project_id}".strip()

    async def reset_vector_db_collection(self,project:Project):
        collection_name=self.create_collection_name(project_id=project.project_id)
        return await self.vector_db_client.delete_collection(collection_name=collection_name)
    
    async def get_vector_db_collection(self,project:Project):
        collection_name=self.create_collection_name(project_id=project.project_id)
        collection_info= await self.vector_db_client.get_collection_info(collection_name=collection_name)
        return json.dumps(collection_info,default=lambda x: x.__dict__) 
    async def index_into_vector_db(self,project:Project,chunks:List[DataChunk],do_reset:bool=False,chunks_ids:List[int]=None):
        #step1 :get collection name
        collection_name=self.create_collection_name(project_id=project.project_id)
        
        #step2: manage items
        texts=[chunk.chunk_text for chunk in chunks]
        metadatas=[chunk.chunk_metadata for chunk in chunks]
        vectors=[
            self.embedding_client.embed_text(text=text,
                                             document_type=documentTypeEnum.DOCUMENT.value)
            for text in texts
        ]

        #step3:create collection if not exists or reset if do_reset is true
        
        _=await self.vector_db_client.create_collection(collection_name=collection_name,embedding_size=self.embedding_client.embedding_size,do_reset=do_reset)
        #step4: insert chunks into collection
        _=await self.vector_db_client.insert_many(collection_name=collection_name,texts=texts,metadatas=metadatas,vectors=vectors,record_ids=chunks_ids,)
        return True
    
    async def search_vector_db(self, project: Project, text: str, limit: int = 5):
        # step1: get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)
        self.logger.info(f"Searching collection: {collection_name}")

        # step2: get text embedding
        vector = self.embedding_client.embed_text(text=text, document_type=documentTypeEnum.QUERY.value)

        if vector is None:
            self.logger.error("Embedding returned None — embedding failed")  # ← add this
            return False

        
        query_vector = vector[0] if isinstance(vector, list) and len(vector) > 0 and isinstance(vector[0], list) else vector

        if not query_vector:
            self.logger.error("Embedding returned an empty vector")  # ← add this
            return False    

        # step3: search in vector db
        search_results = await self.vector_db_client.search_by_vector(
            collection_name=collection_name, vector=query_vector, limit=limit
        )
        if search_results is None:
            self.logger.error("Vector DB search returned None")  # ← add this
            return False

        return search_results
    
    async def answer_rag_question(self,project:Project,query:str,limit:int=5):
        answer,full_prompt,chat_history=None,None,None
        #step1: retreive related documents from vector db
        retreived_docs=await self.search_vector_db(project=project,text=query,limit=limit)
        if not retreived_docs or len(retreived_docs)==0:
              # ← add this
            return answer,full_prompt,chat_history
        #step2: generate answer using llm
        system_prompt=self.templete_parser.get("rag","system_prompt")

        
        document_prompts="\n".join([
            self.templete_parser.get("rag","document_prompt",{
                    "doc_num":idx+1,
                    "chunk_text":self.generation_client.process_text(doc.text),
                }

            )
            for idx,doc in enumerate(retreived_docs)
        ])

        footer_prompt=self.templete_parser.get("rag","footer_prompt",{"query":query})


        chat_history=[
            self.generation_client.construct_prompt(
                prompt=system_prompt,
                role=self.generation_client.enums.SYSTEM.value),

            ]
        
        full_prompt="\n".join([document_prompts,footer_prompt])
        answer=self.generation_client.generate_text(
            prompt=full_prompt,
            chat_history=chat_history
        )
        return answer,full_prompt,chat_history