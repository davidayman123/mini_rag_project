from helpers.config import get_settings,Settings
import os
import random,string
class BaseController:
    def __init__(self):
        self.app_settings:Settings=get_settings()
        self.base_dir=os.path.dirname(os.path.dirname(__file__))
        self.file_dir=os.path.join(self.base_dir,"assets/files/")
        self.database_dir=os.path.join(self.base_dir,"assets/databases")
    def generate_random_string(self,length:int=12):
        letters=string.ascii_lowercase+string.digits
        return ''.join(random.choices(letters, k=length))
    def get_database_path(self,dbname:str):
        databasepath=os.path.join(self.database_dir,dbname) 
        if not os.path.exists(databasepath):
            os.makedirs(databasepath)
        return databasepath    
       