from .BaseController import BaseController
from .project_controller import projectController
from models import ProcessingEnum
import os
from langchain_community.document_loaders import PyMuPDFLoader 
from langchain_community.document_loaders import TextLoader 
from typing import List, Dict
from dataclasses import dataclass

@dataclass
class document:
    page_content: str
    metadata: Dict

class ProcessController(BaseController):
    def __init__(self,project_id:str):
        super().__init__()

        self.project_id=project_id
        self.project_path=projectController().get_project_path(project_id=project_id)


    def get_file_extension(self,file_id:str):
        return os.path.splitext(file_id)[-1]  
    

    def get_file_loader(self,file_id:str):
        file_ext=self.get_file_extension(file_id=file_id)
        file_path=os.path.join(self.project_path,file_id)
        if not os.path.exists(file_path):
            return None
        if file_ext==ProcessingEnum.TXT.value:
            return TextLoader(file_path,encoding="utf-8")
        if file_ext==ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)
        return None
    

    def get_file_content(self,file_id:str):
        loader=self.get_file_loader(file_id=file_id)
        if loader:
            return loader.load()
        return None
    
    def process_file_content(self,file_content:list,file_id:str,chunk_size:int=100,overlap_size:int=20):
        
        file_content_text=[
            rec.page_content
            for rec in file_content
        ]
        file_content_metadata=[
            rec.metadata
            for rec in file_content
        ]
        # chunks=textsplitter.create_documents(
        #     file_content_text,
        #     metadatas=file_content_metadata)

        
        chunks=self.process_simpler_spliter(
            texts=file_content_text,
            metadatas=file_content_metadata,
            chunk_size=chunk_size,
            spliter_tag="\n"
        )
        return [
            {
                "page_content": chunk.page_content,
                "metadata": chunk.metadata,
                "type": "Document"
            }
            for chunk in chunks
        ]

    def process_simpler_spliter(self,texts:List[str],metadatas:List[Dict],chunk_size:int,spliter_tag:str="\n"):
        full_txt="".join(texts)
        #split by \n
        lines=[doc.strip()for doc in full_txt.split(spliter_tag) if len(doc.strip())>1]
        chunks=[]
        current_chunk=""
        for line in lines:
            current_chunk+=line+spliter_tag
            if len(current_chunk)>=chunk_size:
                chunks.append(document(page_content=current_chunk.strip(),metadata={}))
                current_chunk=""

        if len(current_chunk)>0:
            chunks.append(document(page_content=current_chunk.strip(),metadata={}))        

        return chunks        
