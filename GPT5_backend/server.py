from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
import asyncio
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import PyPDF2
import io
import re
from openai import AsyncOpenAI


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize OpenAI client
openai_client = AsyncOpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# Create the main app without a prefix
app = FastAPI(title="AI Document Research System", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Document(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    content: str
    summary: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    upload_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    word_count: int = 0
    page_count: int = 0

class DocumentCreate(BaseModel):
    filename: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Query(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    question: str
    answer: str
    confidence_score: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    flagged: bool = False
    hallucination_risk: str = "low"  # low, medium, high

class QueryCreate(BaseModel):
    document_id: str
    question: str

class AuditLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    action: str
    details: Dict[str, Any]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ResponsibleAIMetrics(BaseModel):
    total_queries: int
    flagged_queries: int
    average_confidence: float
    high_risk_responses: int

# Helper Functions
def extract_text_from_pdf(file_content: bytes) -> tuple[str, int]:
    """Extract text from PDF and return content with page count"""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ""
        page_count = len(pdf_reader.pages)
        
        for page in pdf_reader.pages:
            text += page.extract_text() + "\
"
        
        return text.strip(), page_count
    except Exception as e:
        logging.error(f"PDF extraction error: {e}")
        raise HTTPException(status_code=400, detail="Failed to extract text from PDF")

def calculate_confidence_score(answer: str, question: str, document_content: str) -> float:
    """Calculate confidence score based on answer quality and relevance"""
    # Simple confidence scoring algorithm
    base_score = 0.7
    
    # Check if answer contains specific information
    if len(answer) > 50:
        base_score += 0.1
    
    # Check if answer references document content
    common_words = set(answer.lower().split()) & set(document_content.lower().split())
    if len(common_words) > 5:
        base_score += 0.15
    
    # Penalize very short or generic answers
    if len(answer) < 20 or "I don't know" in answer.lower():
        base_score -= 0.3
    
    return min(1.0, max(0.0, base_score))

def detect_hallucination_risk(answer: str, document_content: str) -> str:
    """Detect potential hallucination in AI responses"""
    # Check for specific claims not in document
    answer_words = set(answer.lower().split())
    doc_words = set(document_content.lower().split())
    
    # High risk if answer contains many words not in document
    overlap_ratio = len(answer_words & doc_words) / len(answer_words) if answer_words else 0
    
    if overlap_ratio < 0.3:
        return "high"
    elif overlap_ratio < 0.6:
        return "medium"
    else:
        return "low"

async def log_audit_action(action: str, details: Dict[str, Any]):
    """Log actions for audit trail"""
    audit_log = AuditLog(action=action, details=details)
    await db.audit_logs.insert_one(audit_log.dict())

async def generate_ai_summary(content: str, filename: str) -> str:
    """Generate AI summary using OpenAI"""
    try:
        response = await openai_client.chat.completions.create(
            model="gpt-4o",  # Use gpt-4o for local development
            messages=[
                {
                    "role": "system", 
                    "content": "You are a scientific document summarizer. Provide concise, accurate summaries focusing on key findings, methodology, and conclusions."
                },
                {
                    "role": "user", 
                    "content": f"Please provide a comprehensive summary of this scientific document '{filename}' in 2-3 paragraphs:\
\
{content[:3000]}"
                }
            ],
            max_tokens=500,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"AI summary generation failed: {e}")
        return "Summary generation failed. Please try querying the document directly."

async def generate_ai_answer(question: str, document_content: str, filename: str) -> str:
    """Generate AI answer using OpenAI"""
    try:
        response = await openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a scientific document analyst. Answer questions based strictly on the provided document content. If information is not in the document, clearly state that."
                },
                {
                    "role": "user", 
                    "content": f"""Based on the following document content, please answer the question. Be precise and cite specific information from the document.

Document: {filename}
Content: {document_content[:4000]}

Question: {question}

Answer:"""
                }
            ],
            max_tokens=300,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"AI answer generation failed: {e}")
        return f"I apologize, but I encountered an error while processing your question: {str(e)}"

# API Routes
@api_router.get("/")
async def root():
    return {"message": "AI Document Research System API", "version": "1.0.0"}

@api_router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF document"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Read file content
        file_content = await file.read()
        
        # Extract text from PDF
        content, page_count = extract_text_from_pdf(file_content)
        
        if not content.strip():
            raise HTTPException(status_code=400, detail="No text content found in PDF")
        
        # Create document
        word_count = len(content.split())
        metadata = {
            "file_size": len(file_content),
            "content_preview": content[:200] + "..." if len(content) > 200 else content
        }
        
        document = Document(
            filename=file.filename,
            content=content,
            word_count=word_count,
            page_count=page_count,
            metadata=metadata
        )
        
        # Save to database
        await db.documents.insert_one(document.dict())
        
        # Generate summary using AI
        try:
            summary = await generate_ai_summary(content, file.filename)
            document.summary = summary
            
            # Update document with summary
            await db.documents.update_one(
                {"id": document.id}, 
                {"$set": {"summary": summary}}
            )
            
        except Exception as e:
            logging.error(f"Summary generation failed: {e}")
            document.summary = "Summary generation failed. Please try querying the document directly."
        
        # Log upload action
        await log_audit_action("document_upload", {
            "document_id": document.id,
            "filename": file.filename,
            "word_count": word_count,
            "page_count": page_count
        })
        
        return document
        
    except Exception as e:
        logging.error(f"Document upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/documents", response_model=List[Document])
async def get_documents():
    """Get all uploaded documents"""
    documents = await db.documents.find().to_list(1000)
    return [Document(**doc) for doc in documents]

@api_router.get("/documents/{document_id}", response_model=Document)
async def get_document(document_id: str):
    """Get a specific document by ID"""
    doc = await db.documents.find_one({"id": document_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return Document(**doc)

@api_router.post("/documents/{document_id}/query", response_model=Query)
async def query_document(document_id: str, query_data: QueryCreate):
    """Query a document using natural language"""
    try:
        # Get document
        doc = await db.documents.find_one({"id": document_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document = Document(**doc)
        
        # Generate answer using AI
        answer = await generate_ai_answer(query_data.question, document.content, document.filename)
        
        # Calculate confidence score
        confidence_score = calculate_confidence_score(answer, query_data.question, document.content)
        
        # Detect hallucination risk
        hallucination_risk = detect_hallucination_risk(answer, document.content)
        
        # Flag if low confidence or high hallucination risk
        flagged = confidence_score < 0.5 or hallucination_risk == "high"
        
        # Create query record
        query_record = Query(
            document_id=document_id,
            question=query_data.question,
            answer=answer,
            confidence_score=confidence_score,
            flagged=flagged,
            hallucination_risk=hallucination_risk
        )
        
        # Save to database
        await db.queries.insert_one(query_record.dict())
        
        # Log query action
        await log_audit_action("document_query", {
            "document_id": document_id,
            "question": query_data.question,
            "confidence_score": confidence_score,
            "flagged": flagged,
            "hallucination_risk": hallucination_risk
        })
        
        return query_record
        
    except Exception as e:
        logging.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/documents/{document_id}/queries", response_model=List[Query])
async def get_document_queries(document_id: str):
    """Get all queries for a specific document"""
    queries = await db.queries.find({"document_id": document_id}).to_list(1000)
    return [Query(**query) for query in queries]

@api_router.get("/queries", response_model=List[Query])
async def get_all_queries():
    """Get all queries across all documents"""
    queries = await db.queries.find().sort("timestamp", -1).to_list(1000)
    return [Query(**query) for query in queries]

@api_router.get("/audit/logs")
async def get_audit_logs():
    """Get audit logs for responsible AI monitoring"""
    logs = await db.audit_logs.find().sort("timestamp", -1).to_list(100)
    return [AuditLog(**log) for log in logs]

@api_router.get("/audit/metrics", response_model=ResponsibleAIMetrics)
async def get_responsible_ai_metrics():
    """Get responsible AI metrics and statistics"""
    # Get all queries
    all_queries = await db.queries.find().to_list(10000)
    
    if not all_queries:
        return ResponsibleAIMetrics(
            total_queries=0,
            flagged_queries=0,
            average_confidence=0.0,
            high_risk_responses=0
        )
    
    total_queries = len(all_queries)
    flagged_queries = sum(1 for q in all_queries if q.get('flagged', False))
    average_confidence = sum(q.get('confidence_score', 0) for q in all_queries) / total_queries
    high_risk_responses = sum(1 for q in all_queries if q.get('hallucination_risk') == 'high')
    
    return ResponsibleAIMetrics(
        total_queries=total_queries,
        flagged_queries=flagged_queries,
        average_confidence=round(average_confidence, 3),
        high_risk_responses=high_risk_responses
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()