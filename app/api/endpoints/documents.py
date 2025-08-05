import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.config import settings
from ...models.user import User
from ...models.document import Document, ServiceType, DocumentType, DocumentStatus
from ...schemas.document import Document as DocumentSchema, DocumentStatusUpdate
from ...api.deps import get_current_user, get_current_admin_user
from ...utils.file_handler import save_upload_file, validate_file

router = APIRouter()

@router.post("/upload", response_model=DocumentSchema)
async def upload_document(
    service_name: ServiceType = Form(...),
    document_type: DocumentType = Form(...),
    notes: str = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file
    validate_file(file)
    
    # Save file
    file_path = await save_upload_file(file)
    
    # Create document record
    db_document = Document(
        service_name=service_name,
        document_type=document_type,
        file_path=file_path,
        file_name=file.filename,
        file_size=file.size or 0,
        mime_type=file.content_type,
        uploaded_by_id=current_user.id,
        notes=notes
    )
    
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    
    return db_document

@router.get("/my-documents", response_model=List[DocumentSchema])
def get_my_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    documents = db.query(Document).filter(Document.uploaded_by_id == current_user.id).all()
    return documents

@router.get("/all", response_model=List[DocumentSchema])
def get_all_documents(
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    documents = db.query(Document).all()
    for document in documents:
        document.uploaded_by = {
            "id": document.uploaded_by.id,
            "username": document.uploaded_by.username,
            "email": document.uploaded_by.email
        }
    return documents

@router.patch("/{document_id}/status", response_model=DocumentSchema)
def update_document_status(
    document_id: int,
    status_update: DocumentStatusUpdate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    document.status = status_update.status
    if status_update.notes is not None:
        document.notes = status_update.notes
    
    db.commit()
    db.refresh(document)
    
    return document

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check if user owns the document or is admin
    if document.uploaded_by_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Delete file from filesystem
    try:
        os.remove(document.file_path)
    except FileNotFoundError:
        pass  # File already deleted
    
    # Delete from database
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}

@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check if user owns the document or is admin
    if document.uploaded_by_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    if not os.path.exists(document.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return FileResponse(
        path=document.file_path,
        filename=document.file_name,
        media_type=document.mime_type
    )