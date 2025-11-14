"""
LlamaIndex Server Enterprise
Complete microservice for document indexing with Google Drive & Sheets integration
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path
import json
import csv
from io import BytesIO, StringIO

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import pandas as pd
from docx import Document as DocxDocument
from pdfminer.high_level import extract_text as pdf_extract_text

# Google APIs
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# LlamaIndex
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    load_index_from_storage,
    Document as LlamaDocument,
    Settings
)
from llama_index.core.node_parser import SimpleNodeParser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="LlamaIndex Server Enterprise",
    description="Microservice for document indexing with Google Drive & Sheets",
    version="1.0.0"
)

# Configuration
INDEX_DIR = Path("/index")
INDEX_STORAGE = INDEX_DIR / "storage"
CREDENTIALS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "/app/credentials.json")
FOLDER_ID = os.getenv("FOLDER_ID", "")
SPREADSHEET_IDS = os.getenv("SPREADSHEET_IDS", "").split(",")

# Global index
global_index = None


# ==================== GOOGLE API SETUP ====================

def get_drive_service():
    """Initialize Google Drive API service"""
    try:
        credentials = service_account.Credentials.from_service_account_file(
            CREDENTIALS_PATH,
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        return build('drive', 'v3', credentials=credentials)
    except Exception as e:
        logger.error(f"Failed to initialize Drive service: {e}")
        raise


def get_sheets_service():
    """Initialize Google Sheets API service"""
    try:
        credentials = service_account.Credentials.from_service_account_file(
            CREDENTIALS_PATH,
            scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
        )
        return build('sheets', 'v4', credentials=credentials)
    except Exception as e:
        logger.error(f"Failed to initialize Sheets service: {e}")
        raise


# ==================== PYDANTIC MODELS ====================

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5


class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    metadata: Optional[Dict] = None


class ReindexResponse(BaseModel):
    success: bool
    message: str
    documents_indexed: int


# ==================== DOCUMENT PARSERS ====================

def parse_pdf(file_path: Path) -> str:
    """Extract text from PDF"""
    try:
        return pdf_extract_text(str(file_path))
    except Exception as e:
        logger.error(f"Error parsing PDF {file_path}: {e}")
        return ""


def parse_docx(file_path: Path) -> str:
    """Extract text from DOCX"""
    try:
        doc = DocxDocument(str(file_path))
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        logger.error(f"Error parsing DOCX {file_path}: {e}")
        return ""


def parse_xlsx(file_path: Path) -> str:
    """Extract text from XLSX"""
    try:
        df = pd.read_excel(file_path, sheet_name=None)
        text_parts = []
        for sheet_name, sheet_df in df.items():
            text_parts.append(f"=== Sheet: {sheet_name} ===")
            text_parts.append(sheet_df.to_string())
        return "\n\n".join(text_parts)
    except Exception as e:
        logger.error(f"Error parsing XLSX {file_path}: {e}")
        return ""


def parse_csv(file_path: Path) -> str:
    """Extract text from CSV"""
    try:
        df = pd.read_csv(file_path)
        return df.to_string()
    except Exception as e:
        logger.error(f"Error parsing CSV {file_path}: {e}")
        return ""


def parse_txt(file_path: Path) -> str:
    """Extract text from TXT"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error parsing TXT {file_path}: {e}")
        return ""


# ==================== GOOGLE DRIVE FUNCTIONS ====================

def list_drive_files(folder_id: str = None) -> List[Dict]:
    """List files from Google Drive folder"""
    try:
        service = get_drive_service()
        folder_id = folder_id or FOLDER_ID
        
        query = f"'{folder_id}' in parents and trashed=false"
        results = service.files().list(
            q=query,
            fields="files(id, name, mimeType, size, modifiedTime)"
        ).execute()
        
        return results.get('files', [])
    except Exception as e:
        logger.error(f"Error listing Drive files: {e}")
        return []


def download_drive_file(file_id: str, file_name: str) -> Optional[Path]:
    """Download file from Google Drive"""
    try:
        service = get_drive_service()
        request = service.files().get_media(fileId=file_id)
        
        file_path = INDEX_DIR / file_name
        fh = BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        
        done = False
        while not done:
            status, done = downloader.next_chunk()
            logger.info(f"Download {int(status.progress() * 100)}%")
        
        with open(file_path, 'wb') as f:
            f.write(fh.getvalue())
        
        logger.info(f"Downloaded: {file_name}")
        return file_path
    except Exception as e:
        logger.error(f"Error downloading file {file_id}: {e}")
        return None


def process_drive_folder() -> List[LlamaDocument]:
    """Process all files from Google Drive folder"""
    documents = []
    files = list_drive_files()
    
    for file in files:
        try:
            file_path = download_drive_file(file['id'], file['name'])
            if not file_path:
                continue
            
            # Parse based on MIME type
            mime_type = file['mimeType']
            text_content = ""
            
            if mime_type == 'application/pdf':
                text_content = parse_pdf(file_path)
            elif mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
                text_content = parse_docx(file_path)
            elif mime_type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
                text_content = parse_xlsx(file_path)
            elif mime_type == 'text/csv':
                text_content = parse_csv(file_path)
            elif mime_type == 'text/plain':
                text_content = parse_txt(file_path)
            elif mime_type == 'application/vnd.google-apps.spreadsheet':
                # Handle Google Sheets separately
                continue
            
            if text_content:
                doc = LlamaDocument(
                    text=text_content,
                    metadata={
                        'source': 'google_drive',
                        'file_name': file['name'],
                        'file_id': file['id'],
                        'mime_type': mime_type
                    }
                )
                documents.append(doc)
                logger.info(f"Processed Drive file: {file['name']}")
        
        except Exception as e:
            logger.error(f"Error processing Drive file {file['name']}: {e}")
    
    return documents


# ==================== GOOGLE SHEETS FUNCTIONS ====================

def fetch_sheet_data(spreadsheet_id: str) -> Optional[str]:
    """Fetch data from Google Sheets"""
    try:
        service = get_sheets_service()
        
        # Get spreadsheet metadata
        spreadsheet = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        sheet_title = spreadsheet['sheets'][0]['properties']['title']
        
        # Fetch values
        range_name = f"{sheet_title}!A1:ZZ"
        result = service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=range_name
        ).execute()
        
        values = result.get('values', [])
        if not values:
            return None
        
        # Convert to readable text
        text_parts = [f"=== Google Sheet: {spreadsheet['properties']['title']} ==="]
        text_parts.append(f"Sheet: {sheet_title}\n")
        
        for row in values:
            text_parts.append(" | ".join(str(cell) for cell in row))
        
        return "\n".join(text_parts)
    
    except Exception as e:
        logger.error(f"Error fetching sheet {spreadsheet_id}: {e}")
        return None


def process_sheets() -> List[LlamaDocument]:
    """Process all configured Google Sheets"""
    documents = []
    
    for sheet_id in SPREADSHEET_IDS:
        if not sheet_id.strip():
            continue
        
        try:
            text_content = fetch_sheet_data(sheet_id.strip())
            if text_content:
                doc = LlamaDocument(
                    text=text_content,
                    metadata={
                        'source': 'google_sheets',
                        'spreadsheet_id': sheet_id.strip()
                    }
                )
                documents.append(doc)
                logger.info(f"Processed Google Sheet: {sheet_id}")
        except Exception as e:
            logger.error(f"Error processing sheet {sheet_id}: {e}")
    
    return documents


# ==================== INDEX MANAGEMENT ====================

def build_index(documents: List[LlamaDocument]) -> VectorStoreIndex:
    """Build LlamaIndex from documents"""
    try:
        logger.info(f"Building index with {len(documents)} documents")
        
        # Create parser
        parser = SimpleNodeParser.from_defaults(
            chunk_size=1024,
            chunk_overlap=200
        )
        
        # Create index
        index = VectorStoreIndex.from_documents(
            documents,
            node_parser=parser,
            show_progress=True
        )
        
        # Persist index
        INDEX_STORAGE.mkdir(parents=True, exist_ok=True)
        index.storage_context.persist(persist_dir=str(INDEX_STORAGE))
        
        logger.info("Index built and persisted successfully")
        return index
    
    except Exception as e:
        logger.error(f"Error building index: {e}")
        raise


def load_index() -> Optional[VectorStoreIndex]:
    """Load existing index from storage"""
    try:
        if not INDEX_STORAGE.exists():
            logger.warning("No existing index found")
            return None
        
        storage_context = StorageContext.from_defaults(persist_dir=str(INDEX_STORAGE))
        index = load_index_from_storage(storage_context)
        logger.info("Index loaded successfully")
        return index
    
    except Exception as e:
        logger.error(f"Error loading index: {e}")
        return None


def reindex_all() -> Dict:
    """Rebuild index from all sources"""
    try:
        all_documents = []
        
        # 1. Process Google Drive
        logger.info("Processing Google Drive files...")
        drive_docs = process_drive_folder()
        all_documents.extend(drive_docs)
        logger.info(f"Added {len(drive_docs)} documents from Drive")
        
        # 2. Process Google Sheets
        logger.info("Processing Google Sheets...")
        sheet_docs = process_sheets()
        all_documents.extend(sheet_docs)
        logger.info(f"Added {len(sheet_docs)} documents from Sheets")
        
        # 3. Process local files in /index
        logger.info("Processing local files...")
        if INDEX_DIR.exists():
            local_files = [f for f in INDEX_DIR.iterdir() if f.is_file()]
            for file_path in local_files:
                try:
                    text_content = ""
                    if file_path.suffix == '.pdf':
                        text_content = parse_pdf(file_path)
                    elif file_path.suffix in ['.docx', '.doc']:
                        text_content = parse_docx(file_path)
                    elif file_path.suffix in ['.xlsx', '.xls']:
                        text_content = parse_xlsx(file_path)
                    elif file_path.suffix == '.csv':
                        text_content = parse_csv(file_path)
                    elif file_path.suffix == '.txt':
                        text_content = parse_txt(file_path)
                    
                    if text_content:
                        doc = LlamaDocument(
                            text=text_content,
                            metadata={
                                'source': 'local',
                                'file_name': file_path.name
                            }
                        )
                        all_documents.append(doc)
                        logger.info(f"Processed local file: {file_path.name}")
                except Exception as e:
                    logger.error(f"Error processing local file {file_path}: {e}")
        
        # Build index
        global global_index
        global_index = build_index(all_documents)
        
        return {
            'success': True,
            'message': 'Index rebuilt successfully',
            'documents_indexed': len(all_documents),
            'sources': {
                'drive': len(drive_docs),
                'sheets': len(sheet_docs),
                'local': len(all_documents) - len(drive_docs) - len(sheet_docs)
            }
        }
    
    except Exception as e:
        logger.error(f"Error reindexing: {e}")
        return {
            'success': False,
            'message': str(e),
            'documents_indexed': 0
        }


# ==================== FASTAPI ENDPOINTS ====================

@app.on_event("startup")
async def startup_event():
    """Load or build index on startup"""
    global global_index
    logger.info("Starting LlamaIndex Server...")
    
    # Try to load existing index
    global_index = load_index()
    
    if global_index is None:
        logger.info("No existing index found. Building new index...")
        result = reindex_all()
        logger.info(f"Initial indexing result: {result}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "index_loaded": global_index is not None,
        "version": "1.0.0"
    }


@app.post("/query", response_model=QueryResponse)
async def query_index(request: QueryRequest):
    """Query the index"""
    global global_index
    
    if global_index is None:
        raise HTTPException(status_code=503, detail="Index not ready. Please reindex first.")
    
    try:
        query_engine = global_index.as_query_engine(similarity_top_k=request.top_k)
        response = query_engine.query(request.query)
        
        sources = []
        if hasattr(response, 'source_nodes'):
            sources = [
                node.metadata.get('file_name', 'Unknown')
                for node in response.source_nodes
            ]
        
        return QueryResponse(
            answer=str(response),
            sources=sources,
            metadata={"query": request.query, "top_k": request.top_k}
        )
    
    except Exception as e:
        logger.error(f"Error querying index: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reindex", response_model=ReindexResponse)
async def reindex(background_tasks: BackgroundTasks):
    """Trigger reindexing of all sources"""
    try:
        result = reindex_all()
        return ReindexResponse(**result)
    except Exception as e:
        logger.error(f"Error in reindex endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/drive-files")
async def get_drive_files():
    """List files from Google Drive"""
    try:
        files = list_drive_files()
        return {
            "success": True,
            "count": len(files),
            "files": files
        }
    except Exception as e:
        logger.error(f"Error listing Drive files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sheet/{spreadsheet_id}")
async def get_sheet(spreadsheet_id: str):
    """Fetch data from a Google Sheet"""
    try:
        data = fetch_sheet_data(spreadsheet_id)
        if data is None:
            raise HTTPException(status_code=404, detail="Sheet not found or empty")
        
        return {
            "success": True,
            "spreadsheet_id": spreadsheet_id,
            "content": data
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sheet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
async def get_status():
    """Get server status and statistics"""
    return {
        "status": "running",
        "index_loaded": global_index is not None,
        "folder_id": FOLDER_ID,
        "spreadsheet_ids": [s.strip() for s in SPREADSHEET_IDS if s.strip()],
        "index_dir": str(INDEX_DIR),
        "credentials_path": CREDENTIALS_PATH
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
