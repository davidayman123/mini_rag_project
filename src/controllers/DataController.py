from .BaseController import BaseController
from fastapi import UploadFile,File
from models import ResponseEnum
from .project_controller import projectController
import re
import os
class DataController(BaseController):
    def __init__(self):
        super().__init__()
        self.size_scale=1048576 # 1MB in bytes
    def validate_file(self,file:UploadFile):
        if file.content_type not in self.app_settings.FILE_ALLOWED_EXTENTION:
            return False,ResponseEnum.FILE_TYPE_NOT_SUPPORTED.value
        if file.size>self.app_settings.FILE_MAX_SIZE*self.size_scale:
            return False,ResponseEnum.FILE_SIZE_EXCEEDS_LIMIT.value
        return True,ResponseEnum.FILE_VALIDATED_SUCCESS.value
    
    def generate_unique_filename(self,orig_filename:str,project_id:str):
        random_filename=self.generate_random_string()
        project_path=projectController().get_project_path(project_id=project_id)
        clean_file_name=self.get_claen_filename(orig_filename=orig_filename)
        
        new_file_path=os.path.join(project_path,f"{random_filename}_{clean_file_name}")
        
        
        while os.path.exists(new_file_path):
            random_filename=self.generate_random_string()
            new_file_path=os.path.join(project_path,f"{random_filename}_{clean_file_name}")
        
        
        return new_file_path    
    
    
    def get_claen_filename(self,orig_filename:str):
        clean_filename=re.sub(r'[^a-zA-Z0-9_.-]', '_', orig_filename.strip())
        clean_filename=clean_filename.replace(" ","_")
        return clean_filename
