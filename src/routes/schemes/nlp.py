from pydantic import BaseModel
from typing import List, Optional
class push_index_request(BaseModel):
    do_reset:Optional[int]=0  
class search_index_request(BaseModel):
    text:str
    limit:Optional[int]=5      