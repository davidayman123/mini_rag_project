from fastapi import FastAPI
import inspect
from routes import base,data,nlp
from helpers.config import get_settings
from stores.llm.LLM_Provider_Factory import LLM_Provider_Factory
from stores.vectordb.VectorDbProviderfactory import VectorDbProviderFactory
from stores.llm.templetes.templete_parser import templete_parser
from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlalchemy.orm import sessionmaker
app=FastAPI()

@app.on_event("startup")
async def startup_db_client():
    settings=get_settings()
    postgres_conn=f"postgresql+asyncpg://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"

    app.db_engine=create_async_engine(postgres_conn)
    app.db_client=sessionmaker(app.db_engine, expire_on_commit=False, class_=AsyncSession)
    
    
    llm_factory=LLM_Provider_Factory(settings)
    
    vector_db_factory=VectorDbProviderFactory(settings, db_client=app.db_client)

    app.generation_client=llm_factory.create_provider(provider=settings.GENERATIONBACKEND)
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)

    app.embedding_client=llm_factory.create_provider(provider=settings.EMBEDDINGBACKEND)
    app.embedding_client.set_embedding_model(model_id=settings.EMBEDDING_MODEL_ID,embedding_size=settings.EMBEDDING_MODEL_SIZE)

    app.vector_database_client=vector_db_factory.create_provider(provider=settings.VECTORDATABASEBACKEND)
    connect_result = app.vector_database_client.connect()
    if inspect.isawaitable(connect_result):
        await connect_result
    app.templete_parser=templete_parser(language=settings.PRIMARY_LANGUAGE,default_language=settings.DEFAULT_LANG)
    
@app.on_event("shutdown")
async def shutdown_db_client():
    await app.db_engine.dispose()
    disconnect_result = app.vector_database_client.disconnect()
    if inspect.isawaitable(disconnect_result):
        await disconnect_result

app.include_router(base.base_router)
app.include_router(data.data_router)
app.include_router(nlp.nlp_router)
