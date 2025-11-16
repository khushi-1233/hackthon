"""
Document upload endpoint for RAG system
Supports PDF, TXT, and Markdown file uploads
"""

import os
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException
from datetime import datetime
import shutil

# Import RAG functions
from rag.rag import add_document, initialize_rag

router = APIRouter()

# Supported file types
ALLOWED_EXTENSIONS = {'.txt', '.md', '.pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def extract_text_from_txt(file_path: str) -> str:
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        # Try with different encoding
        with open(file_path, 'r', encoding='latin-1') as f:
            return f.read()


def extract_text_from_md(file_path: str) -> str:
    """Extract text from Markdown file"""
    return extract_text_from_txt(file_path)  # Markdown is plain text


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file using PyPDF2"""
    try:
        import PyPDF2
        
        text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            num_pages = len(pdf_reader.pages)
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n\n"
        
        return text.strip()
    
    except ImportError:
        # Fallback to pdfplumber if PyPDF2 not available
        try:
            import pdfplumber
            
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
            
            return text.strip()
        
        except ImportError:
            raise HTTPException(
                status_code=500,
                detail="PDF extraction library not installed. Please install PyPDF2 or pdfplumber."
            )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to extract text from PDF: {str(e)}"
        )


def get_file_extension(filename: str) -> str:
    """Get file extension in lowercase"""
    return os.path.splitext(filename)[1].lower()


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file"""
    # Check file extension
    ext = get_file_extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not supported. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Check if filename is provided
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Upload a document (PDF, TXT, or Markdown) to the RAG system
    
    The document will be:
    1. Saved to rag/data/uploads/
    2. Text extracted based on file type
    3. Appended to rag/data/docs.txt
    4. Embedded and added to ChromaDB vector store
    
    Returns:
        status: "uploaded"
        filename: name of uploaded file
        tokens_added: number of chunks added to vector store
        file_size: size of uploaded file in bytes
    """
    
    # Validate file
    validate_file(file)
    
    # Ensure RAG system is initialized
    try:
        initialize_rag()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initialize RAG system: {str(e)}"
        )
    
    # Create uploads directory if it doesn't exist
    uploads_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "rag",
        "data",
        "uploads"
    )
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original_name = os.path.splitext(file.filename)[0]
    ext = get_file_extension(file.filename)
    safe_filename = f"{original_name}_{timestamp}{ext}"
    file_path = os.path.join(uploads_dir, safe_filename)
    
    try:
        # Save uploaded file
        with open(file_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(file_path)
        
        # Check file size
        if file_size == 0:
            os.remove(file_path)
            raise HTTPException(
                status_code=400,
                detail="Empty file uploaded"
            )
        
        if file_size > MAX_FILE_SIZE:
            os.remove(file_path)
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        # Extract text based on file type
        extracted_text = ""
        
        if ext == '.txt':
            extracted_text = extract_text_from_txt(file_path)
        elif ext == '.md':
            extracted_text = extract_text_from_md(file_path)
        elif ext == '.pdf':
            extracted_text = extract_text_from_pdf(file_path)
        
        # Validate extracted text
        if not extracted_text or len(extracted_text.strip()) == 0:
            os.remove(file_path)
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the file"
            )
        
        # Append to docs.txt
        docs_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "rag",
            "data",
            "docs.txt"
        )
        
        with open(docs_path, 'a', encoding='utf-8') as f:
            f.write(f"\n\n# --- Uploaded: {file.filename} ({timestamp}) ---\n\n")
            f.write(extracted_text)
            f.write("\n")
        
        # Add document to RAG vector store
        tokens_added = add_document(extracted_text, metadata={
            "source": file.filename,
            "upload_time": timestamp,
            "file_type": ext
        })
        
        return {
            "status": "uploaded",
            "filename": safe_filename,
            "original_filename": file.filename,
            "tokens_added": tokens_added,
            "file_size": file_size,
            "text_length": len(extracted_text),
            "upload_path": f"uploads/{safe_filename}"
        }
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        # Clean up file on error
        if os.path.exists(file_path):
            os.remove(file_path)
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process document: {str(e)}"
        )


@router.get("/uploads")
async def list_uploaded_files() -> Dict[str, Any]:
    """
    List all uploaded files
    
    Returns:
        files: list of uploaded file information
        total: total number of files
    """
    uploads_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "rag",
        "data",
        "uploads"
    )
    
    if not os.path.exists(uploads_dir):
        return {"files": [], "total": 0}
    
    files = []
    for filename in os.listdir(uploads_dir):
        file_path = os.path.join(uploads_dir, filename)
        if os.path.isfile(file_path):
            stat = os.stat(file_path)
            files.append({
                "filename": filename,
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    
    # Sort by creation time (newest first)
    files.sort(key=lambda x: x['created'], reverse=True)
    
    return {
        "files": files,
        "total": len(files)
    }


@router.delete("/uploads/{filename}")
async def delete_uploaded_file(filename: str) -> Dict[str, Any]:
    """
    Delete an uploaded file
    
    Note: This only deletes the file, not the embeddings in the vector store.
    To rebuild the vector store, use the reindex endpoint.
    """
    uploads_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "rag",
        "data",
        "uploads"
    )
    
    file_path = os.path.join(uploads_dir, filename)
    
    # Security check: ensure filename doesn't contain path traversal
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )
    
    try:
        os.remove(file_path)
        return {
            "status": "deleted",
            "filename": filename
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete file: {str(e)}"
        )
