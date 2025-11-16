# RAG System Documentation

## Overview
This RAG (Retrieval Augmented Generation) system provides intelligent Q&A capabilities for meal planning, grocery budgets, and dietary preferences.

## Architecture

```
rag/
├── __init__.py           # Module exports
├── rag.py                # Core RAG logic (ChromaDB + SentenceTransformers)
├── data/
│   └── docs.txt          # Knowledge base document
└── chroma_db/            # ChromaDB persistent storage (auto-created)
```

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Keys
Add to `.env` file:
```env
GROQ_API_KEY=your_groq_api_key_here
# or
OPENAI_API_KEY=your_openai_api_key_here
```

Get free Groq API key: https://console.groq.com/

### 3. Start the Server
```bash
uvicorn main:app --reload
```

The RAG system automatically loads documents on startup.

## API Endpoints

### POST /rag/ask
Ask a question and get an AI-generated answer based on the knowledge base.

**Request:**
```json
{
  "query": "What are some budget-friendly vegetarian meals?"
}
```

**Response:**
```json
{
  "answer": "Based on the knowledge base, here are some budget-friendly vegetarian meals...",
  "context_found": true,
  "llm_used": "groq",
  "num_contexts": 3
}
```

### GET /rag/health
Check RAG system status.

**Response:**
```json
{
  "status": "healthy",
  "documents_loaded": 47,
  "groq_available": true,
  "openai_available": false
}
```

## How It Works

1. **Document Loading**: `docs.txt` is split into chunks and embedded using `all-MiniLM-L6-v2`
2. **Storage**: Embeddings are stored in ChromaDB for fast retrieval
3. **Query Processing**: User queries are embedded and matched against stored documents
4. **Context Retrieval**: Top 3 most relevant chunks are retrieved
5. **Answer Generation**: Context + query sent to LLM (Groq/OpenAI) for final answer

## Customization

### Add More Documents
Edit `rag/data/docs.txt` to add more knowledge:
- Meal recipes
- Nutritional information
- Grocery price lists
- Cooking tips

Then restart the server or call:
```python
from rag.rag import reset_collection, load_docs
reset_collection()
load_docs()
```

### Change Retrieval Settings
In `routes/rag_route.py`:
```python
contexts = retrieve(request.query, top_k=5)  # Get top 5 instead of 3
```

### Change LLM Model
In `routes/rag_route.py`, update:
```python
"model": "llama3-70b-8192"  # Use larger Groq model
# or
"model": "gpt-4"            # Use GPT-4 for OpenAI
```

## Example Queries

- "What are high protein vegetarian meals?"
- "Create a weekly meal plan for ₹2000 budget"
- "What vegetables are in season during winter?"
- "How to store cooked dal?"
- "What are good low-calorie breakfast options?"

## Performance

- **Embedding Model**: all-MiniLM-L6-v2 (fast, lightweight, 384 dimensions)
- **Vector Store**: ChromaDB (persistent, no external DB required)
- **LLM**: Groq (ultra-fast) or OpenAI (high quality)

## Troubleshooting

### No documents loaded
Check if `rag/data/docs.txt` exists and has content.

### API key errors
Verify `GROQ_API_KEY` or `OPENAI_API_KEY` in `.env` file.

### Empty responses
Ensure documents are loaded: visit `/rag/health` endpoint.

## Tech Stack

- **FastAPI**: Web framework
- **SentenceTransformers**: Text embeddings
- **ChromaDB**: Vector database
- **Groq/OpenAI**: LLM for answer generation
