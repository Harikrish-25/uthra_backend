from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, BigInteger, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from ..core.database import Base

class ServiceType(str, enum.Enum):
    MOD = "MOD"
    MOD_CANCEL = "MOD (Cancel)"
    SALES = "Sales"
    SETTLEMENT = "Settlement"

class DocumentType(str, enum.Enum):
    AADHAR_LOANER = "Aadhar - Loaner"
    AADHAR_WITNESS = "Aadhar - Witness"
    AADHAR_GIVER = "Aadhar - Giver"
    AADHAR_GETTER = "Aadhar - Getter"
    PROPERTY_DOCUMENT = "Property Document"
    ONLINE_PATTA = "Online Patta"
    GPS_PHOTO = "GPS Photo"
    MOD_ORIGINAL = "MOD Original"

class DocumentStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(Enum(ServiceType), nullable=False)
    document_type = Column(Enum(DocumentType), nullable=False)
    file_path = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    file_size = Column(BigInteger, nullable=False)
    mime_type = Column(String, nullable=False)
    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(DocumentStatus), default=DocumentStatus.PENDING, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    uploaded_by = relationship("User", back_populates="documents")