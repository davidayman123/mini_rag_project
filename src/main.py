from fastapi import FastAPI
from routes import base,data
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings
from stores.llm.LLM_Provider_Factory import LLM_Provider_Factory
app=FastAPI()

@app.on_event("startup")
async def startup_db_client():
    settings=get_settings()
    app.mongodb_client=AsyncIOMotorClient(settings.MONGO_DB_URL)
    app.mongodb=app.mongodb_client[settings.MONGO_DATABASE]
    llm_factory=LLM_Provider_Factory(settings)
    app.genertion_client=llm_factory.create_provider(provider=settings.GENERATIONBACKEND)
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)

    app.embedding_client=llm_factory.create_provider(provider=settings.EMBEDDINGBACKEND)
    app.embedding_client.set_embedding_model(model_id=settings.EMBEDDING_MODEL_ID,model_size=settings.EMBEDDING_MODEL_SIZE)
@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_client.close()    

app.include_router(base.base_router)
app.include_router(data.data_router)
