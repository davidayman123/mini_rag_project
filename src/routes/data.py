from fastapi import FastAPI,APIRouter,Depends,UploadFile,File,status
from fastapi.responses import JSONResponse
import os
import aiofiles
from helpers.config import get_settings
from controllers import DataController,projectController,ProcessController
from routes.schemes.data import ProcessDataRequest
from models import ResponseEnum
import logging
logger=logging.getLogger("uvicorn.error")
data_router=APIRouter(
    prefix="/api/v1/data",
    tags=["data_api_v1"],
)
@data_router.post("/upload/{project_id}")
async def upload_data(project_id:str,file:UploadFile,
                      app_settings=Depends(get_settings)):
    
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
    return JSONResponse(
            content={
                "signal":ResponseEnum.FILE_UPLOADED_SUCCESS.value,
                "file_id":file_id
            }
        )

@data_router.post("/process/{project_id}")
async def process_endpoint(project_id:str,process_request:ProcessDataRequest):
    file_id=process_request.file_id
    chunksize=process_request.chunk_size
    overlap_size=process_request.overlap_size
    process_controller=ProcessController(project_id=project_id)
    file_content=process_controller.get_file_content(file_id=file_id)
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
    return chunks
