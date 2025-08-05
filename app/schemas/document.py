from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from ..models.document import ServiceType, DocumentType, DocumentStatus

class DocumentBase(BaseModel):
    service_name: ServiceType
    document_type: DocumentType
    notes: Optional[str] = None

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    status: DocumentStatus
    notes: Optional[str] = None

class DocumentInDB(DocumentBase):
    id: int
    file_path: str
    file_name: str
    file_size: int
    mime_type: str
    uploaded_by_id: int
    status: DocumentStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class Document(DocumentInDB):
    uploaded_by: Optional[dict] = None

class DocumentStatusUpdate(BaseModel):
    status: DocumentStatus
    notes: Optional[str] = None