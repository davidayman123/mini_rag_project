from fastapi import FastAPI,APIRouter,Depends,UploadFile,File,status,Request
from fastapi.responses import JSONResponse
import os
import aiofiles
from helpers.config import get_settings
from controllers import DataController,projectController,ProcessController
from routes.schemes.data import ProcessDataRequest
from models.ProjectModel import ProjectModel
from models.chunkmodel import ChunkModel
from models.assetmodel import AssetModel
from models import ResponseEnum
from models.db_schemes import DataChunk,Asset
from models.enums.AssetTypeEnum import AssetTypeEnum
import logging
from controllers.NLPController import NLPController
logger=logging.getLogger("uvicorn.error")
data_router=APIRouter(
    prefix="/api/v1/data",
    tags=["data_api_v1"],
)
@data_router.post("/upload/{project_id}")
async def upload_data(request:Request,project_id:int,file:UploadFile,
                      app_settings=Depends(get_settings)):
    
    project_model=await ProjectModel.create_instance(db_client=request.app.db_client)
    project=await project_model.get_project_or_create_by_id(project_id=project_id)
    data_controller=DataController()
    is_valid,result_signal=data_controller.validate_file(file)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "is_valid":is_valid,
                "result_signal":result_signal
            }
        )
    project_dir=projectController().get_project_path(project_id=project_id)
    file_path=data_controller.generate_unique_filename(orig_filename=file.filename,project_id=project_id)
    file_id=os.path.basename(file_path)


    try:
        async with aiofiles.open(file_path,"wb") as f:
            while chunk:=await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseEnum.FILE_UPLOADED_FAILED.value,

            }
        )
    #store the assets to database
    asset_model=await AssetModel.create_instance(db_client=request.app.db_client)
    asset_recource=Asset(
        
        asset_type=AssetTypeEnum.FILE.value,
        asset_name=file_id,
        asset_size=os.path.getsize(file_path),
        asset_project_id=project.project_id,
    )
    asset_record=await asset_model.create_asset(asset=asset_recource)


    
    
    return JSONResponse(
            content={
                "signal":ResponseEnum.FILE_UPLOADED_SUCCESS.value,
                "file_id":str(asset_record.asset_id),
                
            }
        )

@data_router.post("/process/{project_id}")
async def process_endpoint(request:Request,project_id:int,process_request:ProcessDataRequest):
    chunksize=process_request.chunk_size
    overlap_size=process_request.overlap_size
    do_reset=process_request.do_reset


    project_model=await ProjectModel.create_instance(
        db_client=request.app.db_client
        )
    nlp_controller=NLPController(
        vector_db_client=request.app.vector_database_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client,
        templete_parser=request.app.templete_parser
    )
    
    
    project=await project_model.get_project_or_create_by_id(
        project_id=project_id
        )
    
    asset_model=await AssetModel.create_instance(
            db_client=request.app.db_client
        )
    project_file_ids={}
    if process_request.file_id:
        asset_record=await asset_model.get_asset_record(
            asset_project_id=project.project_id,
            asset_name=process_request.file_id
        )
        if asset_record is None:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal":ResponseEnum.FILE_ID_ERROR.value,

                }
            )
        project_file_ids={
            asset_record.asset_id:asset_record.asset_name
        }
    else:
        


        project_files=await asset_model.get_all_project_asset(
            asset_project_id=project.project_id,
            asset_type=AssetTypeEnum.FILE.value
        )
        
        project_file_ids={
            record.asset_id:record.asset_name 
            for record in project_files
        }
    if len(project_file_ids)==0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseEnum.NO_FILE_TO_PROCESS.value,

            }
        )    



    process_controller=ProcessController(project_id=project_id)
    
    no_records=0
    no_files=0
    for asset_id,file_id in project_file_ids.items():    
        chunk_model=await ChunkModel.create_instance(db_client=request.app.db_client)
        
        
        
        if do_reset==1:
            #step1: delete existing collection and chunks
            collection_name=nlp_controller.create_collection_name(project_id=project.project_id)
            _=await request.app.vector_database_client.delete_collection(collection_name=collection_name)
            _= await chunk_model.delete_chunks_by_project_id(project_id=project.project_id)
        file_content=process_controller.get_file_content(file_id=file_id)
        
        
        
        if file_content is None:
            logger.error(f"File content is None for file_id: {file_id}")
            continue

        chunks=process_controller.process_file_content(
            file_content=file_content
            ,file_id=file_id,
            chunk_size=chunksize,
            overlap_size=overlap_size)
        if chunks is None or len(chunks)==0:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal":ResponseEnum.FILE_PROCESSING_FAILED.value,

                }
            )
        file_chunks_records=[
            DataChunk(
                chunk_text=chunk['page_content'],
                chunk_metadata=chunk['metadata'],
                chunk_order=i+1,
                chunk_project_id=project.project_id,
                chunk_asset_id=asset_id
            )
            for i, chunk in enumerate(chunks)
        ]
        
        
        no_records+= await chunk_model.insert_many_chunks(chunks=file_chunks_records)
        no_files+=1
    
    
    return JSONResponse(
        content={
            "signal":ResponseEnum.FILE_PROCESSING_SUCCESS.value,
            "inserted_chunks":no_records,
            "processed_files":no_files
        }
    )
