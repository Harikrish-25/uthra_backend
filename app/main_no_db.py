from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Create a simple FastAPI app without database dependency
app = FastAPI(
    title="Uthra Job Centre - Document Management System",
    description="A comprehensive document management system for Uthra Job Centre",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
uploads_dir = "uploads"
os.makedirs(uploads_dir, exist_ok=True)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Uthra Job Centre Document Management System",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "Running without database connection"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "not connected",
        "message": "API is running, database connection pending"
    }

@app.get("/test")
def test_endpoint():
    return {
        "message": "Test endpoint working!",
        "timestamp": "2025-08-04",
        "status": "success"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main_no_db:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )