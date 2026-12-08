from pydantic_settings import BaseSettings ,SettingsConfigDict
from typing import List,Optional
class Settings(BaseSettings):
    APP_NAME:str
    APP_VERSION:str
    FILE_ALLOWED_EXTENTION:list
    FILE_MAX_SIZE:int
    FILE_DEFAULT_CHUNK_SIZE:int
    POSTGRES_USERNAME:str
    POSTGRES_PASSWORD:str
    POSTGRES_HOST:str
    POSTGRES_PORT:int
    POSTGRES_DB:str
    
    GENERATIONBACKEND:str
    EMBEDDINGBACKEND:str
    
    
    OPENAI_API_KEY:str=None
    OPENAI_API_URL:str=None
    COHERE_API_KEY:str=None
    GEMINI_API_KEY:str=None
    GROQ_API_KEY:str=None


    
    GENERATION_MODEL_ID_LIST:List[str]=None
    GENERATION_MODEL_ID:str=None
    EMBEDDING_MODEL_ID:str=None
    EMBEDDING_MODEL_SIZE:int=None

    INPUT_DEFAULT_MAX_CHARACTERS:int=None
    GENERATION_DEFAULT_MAX_TOKENS:int=None
    GENERATION_DEFAULT_TEMPERATURE:float=None



    VECTORDATABASEBACKEND_LITERALS:List[str]=None
    VECTORDATABASEBACKEND:str
    VECTORDATABASEPATH:str
    DISTANCE_METHOD:str=None
    VECTOR_DB_PGVECTOR_index_THRESHOLD:int=100
    VECTOR_DB_PGVECTOR_index_THRESHOLD: int=100




    #------------------- Templete CONFIGURATION ------------------#
    DEFAULT_LANG:str="en"
    PRIMARY_LANGUAGE:str="en"
    class Config:
        env_file= ".env"
def get_settings():
    return Settings()        