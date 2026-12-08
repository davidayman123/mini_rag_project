from fastapi import FastAPI,APIRouter,Depends,UploadFile,File,status,Request
from fastapi.responses import JSONResponse
from routes.schemes.nlp import push_index_request,search_index_request
from models import ResponseEnum
from models.ProjectModel import ProjectModel
from models.chunkmodel import ChunkModel
from controllers import NLPController
import os
from typing import List,Dict,Any
import aiofiles
import logging
import json
from tqdm.auto import tqdm
logger=logging.getLogger("uvicorn.error")
nlp_router=APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1,nlp"],
)
@nlp_router.post("/index/push/{project_id}")
async def index_project(request:Request,project_id:int,push_request:push_index_request):
    project_model=await ProjectModel.create_instance(db_client=request.app.db_client)
    project=await project_model.get_project_or_create_by_id(project_id=project_id)
    chunk_model=await ChunkModel.create_instance(db_client=request.app.db_client)
    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "signal":ResponseEnum.PROJECT_NOT_FOUND.value
            }
        )
    nlp_controller=NLPController(
        vector_db_client=request.app.vector_database_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templete_parser=request.app.templete_parser
    )
    has_records=True
    page_no=1
    inserted_items_count=0
    idx=0

    collection_name=nlp_controller.create_collection_name(project_id=project.project_id)
    _=await request.app.vector_database_client.create_collection(
        collection_name=collection_name,
        embedding_size=request.app.embedding_client.embedding_size,
        do_reset=push_request.do_reset)
    
    #setup batching
    total_chunks=await chunk_model.get_total_chunks_count(project_id=project.project_id)
    pbar=tqdm(total=total_chunks,desc=f"Indexing project {project.project_id} into vector db",position=0)
    
    while has_records:
        page_chunks=await chunk_model.get_project_chunks(project_id=project.project_id,page=page_no)
        if len(page_chunks):
            page_no+=1
        
        if not page_chunks or len(page_chunks)==0:
            has_records=False
            break
        chunks_ids=[c.chunk_id for c in page_chunks]
        idx+=len(page_chunks)    
        is_inserted=await nlp_controller.index_into_vector_db(project=project,chunks=page_chunks,do_reset=False,chunks_ids=chunks_ids)
        if not is_inserted:
            logger.error(f"Failed to index chunks for project {project_id} at page {page_no}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "signal":ResponseEnum.INSERT_INTO_VECTOR_DB_FAILED.value,
                    
                }
            )
        pbar.update(len(page_chunks))
        inserted_items_count+=len(page_chunks)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal":ResponseEnum.INSERT_INTO_VECTOR_DB_SUCESS.value,
            "indexed_chunks_count":inserted_items_count       
        }    
    )





@nlp_router.get("/index/info/{project_id}")
async def get_project_index_info(request:Request,project_id:int):
    project_model=await ProjectModel.create_instance(db_client=request.app.db_client)
    project=await project_model.get_project_or_create_by_id(project_id=project_id)
    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "signal":ResponseEnum.PROJECT_NOT_FOUND.value
            }
        )
    nlp_controller=NLPController(
        vector_db_client=request.app.vector_database_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templete_parser=request.app.templete_parser
    )
    collection_info=await nlp_controller.get_vector_db_collection(project=project)
    if collection_info is None:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "signal":ResponseEnum.VECTOR_DB_COLLECTION_RETRIVED_FAILED.value,
                
            }
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal":ResponseEnum.VECTOR_DB_COLLECTION_RETRIVED_SUCCESS.value,
            "collection_info":collection_info       
        }    
    )





@nlp_router.post("/index/search/{project_id}")
async def search_project_index(request:Request,project_id:int,search_request:search_index_request):
    project_model=await ProjectModel.create_instance(db_client=request.app.db_client)
    project=await project_model.get_project_or_create_by_id(project_id=project_id)
    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "signal":ResponseEnum.PROJECT_NOT_FOUND.value
            }
        )
    nlp_controller=NLPController(
        vector_db_client=request.app.vector_database_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templete_parser=request.app.templete_parser
    )
    search_results=await nlp_controller.search_vector_db(project=project,text=search_request.text,limit=search_request.limit)
    if not search_results:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "signal":ResponseEnum.VECTOR_DB_SEARCH_FAILED.value,
                
            }
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal":ResponseEnum.VECTOR_DB_SEARCH_SUCCESS.value,
            "search_results": [result.dict()  for result in search_results]       
        }    
    )


@nlp_router.post("/index/answer/{project_id}")
async def answer_rag(request:Request,project_id:int,search_request:search_index_request):
    project_model=await ProjectModel.create_instance(db_client=request.app.db_client)
    project=await project_model.get_project_or_create_by_id(project_id=project_id)
    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "signal":ResponseEnum.PROJECT_NOT_FOUND.value
            }
        )
    nlp_controller=NLPController(
        vector_db_client=request.app.vector_database_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        templete_parser=request.app.templete_parser
    )
    answer,full_prompt,chat_history=await nlp_controller.answer_rag_question(
        project=project,
        query=search_request.text,
        limit=search_request.limit)
    if answer is None:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "signal":ResponseEnum.RAG_ANSWER_GENERATION_FAILED.value,
                
            }
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal":ResponseEnum.RAG_ANSWER_GENERATION_SUCCESS.value,
            "answer": answer,
            "full_prompt": full_prompt,
            "chat_history": chat_history
        }    
    )