from .mini_rag_DB_base import SQLAlchemyBase

from sqlalchemy import Column, String,Integer,Text,DateTime,func,ForeignKey
from sqlalchemy.dialects.postgresql import UUID,JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import Index
import uuid
class Asset(SQLAlchemyBase):
    __tablename__ = "assets"
    asset_id = Column(Integer, primary_key=True, autoincrement=True)
    asset_uuid=Column(UUID(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4)

    asset_type=Column(String(50), nullable=False)
    asset_name=Column(String(255), nullable=False)
    asset_size=Column(Integer, nullable=False)
    asset_config=Column(JSONB, nullable=True)


    asset_project_id=Column(Integer, ForeignKey("projects.project_id"),nullable=False)
    
    project=relationship("Project", back_populates="assets")
    chunks=relationship("DataChunk", back_populates="asset")

    __table_args__ = (
        Index('ix_assets_project_id_asset_name',asset_project_id),
        Index('ix_assets_type',asset_type),
    )
