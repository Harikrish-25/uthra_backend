import os
import uuid
import aiofiles
from fastapi import HTTPException, status, UploadFile
from PIL import Image
import PyPDF2
from ..core.config import settings

def validate_file(file: UploadFile):
    # Check file extension
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided"
        )
    
    file_extension = file.filename.split(".")[-1].lower()
    if file_extension not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions_list)}"
        )
    
    # Check file size
    if file.size and file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
        )

async def save_upload_file(file: UploadFile) -> str:
    # Generate unique filename
    file_extension = file.filename.split(".")[-1].lower()
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Validate file content (basic check)
    try:
        if file_extension in ['jpg', 'jpeg', 'png', 'gif']:
            # Validate image
            with Image.open(file_path) as img:
                img.verify()
        elif file_extension == 'pdf':
            # Validate PDF
            with open(file_path, 'rb') as pdf_file:
                PyPDF2.PdfReader(pdf_file)
    except Exception:
        # Remove invalid file
        os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format"
        )
    
    return file_path

def delete_file(file_path: str):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass  # Ignore deletion errors