from pydantic import BaseModel, Field,validator
from typing import  Optional
from bson import ObjectId
from datetime import datetime
class Asset(BaseModel):
    id:Optional[ObjectId]=Field(None,alias="_id")
    asset_name:str=Field(...,min_length=1)
    asset_type:str=Field(...,min_length=1)
    asset_size:int=Field(ge=0,default=None)
    asset_push_at:datetime=Field(default=datetime.utcnow)
    asset_project_id:ObjectId
    asset_config:dict=Field(default=None)
    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("asset_project_id",1)
                ],
                "name":"asset_project_id_index",
                "unique":False
            },
            {
                "key":[
                    ("asset_name",1),
                    ("asset_project_id",1)
                ],
                "name":"asset_name_project_id_unique_index",
                "unique":True
            }
        ]