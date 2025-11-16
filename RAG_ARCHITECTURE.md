# RAG Upload System Architecture

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND / CLIENT                            │
│                                                                      │
│  [File Selection] → [Upload Button] → POST /rag/upload              │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     FASTAPI (routes/rag_upload.py)                   │
│                                                                      │
│  1. Validate file (type, size)                                      │
│  2. Save to /rag/data/uploads/                                      │
│  3. Extract text based on file type:                                │
│     • .txt  → read_text()                                           │
│     • .md   → read_text()                                           │
│     • .pdf  → PyPDF2 / pdfplumber                                   │
│  4. Append to docs.txt                                              │
│  5. Call add_document()                                             │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       RAG ENGINE (rag/rag.py)                        │
│                                                                      │
│  add_document(text, metadata):                                      │
│    1. Split text into chunks (500 chars)                            │
│    2. Generate embeddings (SentenceTransformer)                     │
│    3. Create unique IDs (doc_100, doc_101, ...)                     │
│    4. Store in ChromaDB                                             │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  CHROMADB (Persistent Vector Store)                  │
│                                                                      │
│  Collection: "meal_planning_docs"                                   │
│    • Embeddings (384 dimensions)                                    │
│    • Documents (text chunks)                                        │
│    • Metadata (source, timestamp, type)                             │
│    • IDs (doc_0, doc_1, ..., doc_N)                                 │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
Upload Request
    │
    ├─ PDF File
    │   └─> PyPDF2.extract_text()
    │       └─> "Extracted text..."
    │
    ├─ TXT File
    │   └─> open().read()
    │       └─> "File contents..."
    │
    └─ MD File
        └─> open().read()
            └─> "Markdown contents..."
                │
                ▼
        ┌───────────────┐
        │ Text Content  │
        └───────┬───────┘
                │
                ▼
        ┌───────────────────┐
        │ split_into_chunks │ (500 chars each)
        └───────┬───────────┘
                │
                ▼
        ["Chunk 1", "Chunk 2", "Chunk 3", ...]
                │
                ▼
        ┌─────────────────────────┐
        │ SentenceTransformer     │ (all-MiniLM-L6-v2)
        │ model.encode(chunks)    │
        └───────┬─────────────────┘
                │
                ▼
        [[0.12, -0.43, ...], [0.87, 0.21, ...], ...]
                │
                ▼
        ┌───────────────────┐
        │ ChromaDB.add()    │
        └───────┬───────────┘
                │
                ▼
        ✅ Document Added to Vector Store
```

## API Endpoints Structure

```
/rag/
  ├─ POST   /ask              → Query RAG system
  ├─ GET    /health           → System health check
  ├─ POST   /reindex          → Rebuild vector DB
  ├─ GET    /stats            → Collection statistics
  │
  ├─ POST   /upload           → Upload document (NEW)
  ├─ GET    /uploads          → List uploaded files (NEW)
  └─ DELETE /uploads/{id}     → Delete uploaded file (NEW)
```

## File Storage Structure

```
smartcart-backend/
├── rag/
│   ├── __init__.py
│   ├── rag.py                    # Core RAG logic
│   ├── data/
│   │   ├── docs.txt              # Master knowledge base
│   │   └── uploads/              # Uploaded files
│   │       ├── meal_plan_20241116_143022.pdf
│   │       ├── nutrition_20241116_150134.txt
│   │       └── recipes_20241116_152045.md
│   └── chroma_db/                # ChromaDB persistent storage
│       └── [vector data]
│
├── routes/
│   ├── rag_route.py              # Q&A endpoints
│   └── rag_upload.py             # Upload endpoints (NEW)
│
└── main.py                       # FastAPI app
```

## Vector Store Schema

```
ChromaDB Collection: "meal_planning_docs"

Document Entry:
{
  "id": "doc_47",
  "embedding": [0.12, -0.43, 0.87, ..., 0.21],  # 384 dimensions
  "document": "Budget-friendly meals include dal rice...",
  "metadata": {
    "chunk_id": 47,
    "source": "nutrition_guide.pdf",
    "upload_time": "20241116_143022",
    "file_type": ".pdf"
  }
}
```

## Query Flow (How RAG Uses Uploaded Docs)

```
User Query: "What are budget-friendly meals?"
    │
    ▼
┌───────────────────────┐
│ SentenceTransformer   │
│ Embed query           │
└──────────┬────────────┘
           │
           ▼
[0.34, -0.12, 0.56, ...]  # Query embedding
           │
           ▼
┌───────────────────────┐
│ ChromaDB.query()      │
│ Find similar vectors  │
└──────────┬────────────┘
           │
           ▼
Top 3 Most Similar Chunks:
1. "Budget meals: dal rice ₹40/serving..." (similarity: 0.92)
2. "Affordable options include khichdi..." (similarity: 0.87)
3. "Monthly budget ₹3500 for family..." (similarity: 0.82)
           │
           ▼
┌───────────────────────┐
│ LLM (Groq/OpenAI)     │
│ Generate answer       │
│ using context         │
└──────────┬────────────┘
           │
           ▼
"Based on the knowledge base, budget-friendly meals 
include dal rice at ₹40/serving, khichdi, and chole.
For a family of 4, expect ₹3500-4000/month..."
```

## Integration Points

### 1. Frontend Upload Component
```jsx
<FileUpload 
  accept=".pdf,.txt,.md"
  maxSize={10 * 1024 * 1024}
  onUpload={handleUpload}
/>
```

### 2. Backend Processing
```python
# routes/rag_upload.py
@router.post("/upload")
async def upload_document(file: UploadFile):
    # Validate → Extract → Embed → Store
```

### 3. Vector Store
```python
# rag/rag.py
def add_document(text, metadata):
    # Split → Encode → Add to ChromaDB
```

### 4. Query System
```python
# routes/rag_route.py
@router.post("/ask")
async def ask_question(query):
    # Retrieve → LLM → Response
```

## Success Metrics

- ✅ Upload Speed: ~2-5 seconds for average PDF
- ✅ Embedding Speed: ~500ms for 10 chunks
- ✅ Query Speed: ~1-2 seconds (retrieval + LLM)
- ✅ Storage: Persistent across server restarts
- ✅ Scalability: ChromaDB handles thousands of documents
- ✅ Accuracy: Semantic search with 384-dim embeddings
