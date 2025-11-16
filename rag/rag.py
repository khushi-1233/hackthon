"""
RAG System using ChromaDB and SentenceTransformers
"""

import os
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings


# Global variables
model = None
collection = None
chroma_client = None
is_loaded = False


def initialize_rag():
    """
    Initialize the RAG system with SentenceTransformer and ChromaDB
    """
    global model, collection, chroma_client, is_loaded
    
    if is_loaded:
        return
    
    try:
        print("Initializing RAG system...")
        
        # Initialize SentenceTransformer model
        model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB client (persistent storage)
        db_path = os.path.join(os.path.dirname(__file__), "chroma_db")
        chroma_client = chromadb.PersistentClient(path=db_path)
        
        # Get or create collection
        collection = chroma_client.get_or_create_collection(
            name="meal_planning_docs",
            metadata={"description": "Meal planning knowledge base"}
        )
        
        is_loaded = True
        print("✓ RAG system initialized successfully")
        
    except Exception as e:
        print(f"✗ Error initializing RAG system: {str(e)}")
        raise


def load_docs():
    """
    Load documents from data/docs.txt and store in ChromaDB
    """
    global collection, model, is_loaded
    
    # Initialize if not already done
    if not is_loaded:
        initialize_rag()
    
    try:
        # Get the path to docs.txt
        docs_path = os.path.join(os.path.dirname(__file__), "data", "docs.txt")
        
        if not os.path.exists(docs_path):
            print(f"Warning: {docs_path} not found. Creating empty file.")
            os.makedirs(os.path.dirname(docs_path), exist_ok=True)
            with open(docs_path, 'w', encoding='utf-8') as f:
                f.write("# Knowledge base is empty. Add your documents here.")
            return
        
        # Read the document
        with open(docs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.strip():
            print("Warning: docs.txt is empty")
            return
        
        # Split content into chunks (by paragraphs/sections)
        chunks = split_into_chunks(content)
        
        if not chunks:
            print("Warning: No valid chunks found in docs.txt")
            return
        
        # Check if collection already has documents
        existing_count = collection.count()
        
        if existing_count > 0:
            print(f"Collection already contains {existing_count} documents. Skipping load.")
            return
        
        # Generate embeddings for each chunk
        print(f"Generating embeddings for {len(chunks)} chunks...")
        embeddings = model.encode(chunks).tolist()
        
        # Prepare IDs and metadata
        ids = [f"doc_{i}" for i in range(len(chunks))]
        metadatas = [{"chunk_id": i, "source": "docs.txt"} for i in range(len(chunks))]
        
        # Add to ChromaDB collection
        collection.add(
            embeddings=embeddings,
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )
        
        print(f"✓ Successfully loaded {len(chunks)} document chunks into RAG system")
        
    except Exception as e:
        print(f"✗ Error loading documents: {str(e)}")
        raise


def split_into_chunks(text: str, chunk_size: int = 500) -> List[str]:
    """
    Split text into chunks by paragraphs and headers
    """
    chunks = []
    
    # Split by double newlines (paragraphs)
    paragraphs = text.split('\n\n')
    
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # If adding this paragraph exceeds chunk_size, save current chunk
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = para
        else:
            current_chunk += "\n\n" + para if current_chunk else para
    
    # Add the last chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def search_with_scores(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Retrieve relevant documents with similarity scores
    
    Args:
        query: User's question or search query
        top_k: Number of top results to return
        
    Returns:
        List of dictionaries with 'document', 'score', and 'metadata'
    """
    global collection, model, is_loaded
    
    if not is_loaded:
        initialize_rag()
    
    try:
        # Check if collection has any documents
        if collection.count() == 0:
            print("Warning: Collection is empty. Loading documents...")
            load_docs()
        
        if collection.count() == 0:
            print("Warning: No documents available for retrieval")
            return []
        
        # Generate embedding for the query
        query_embedding = model.encode([query]).tolist()
        
        # Query the collection with distances
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, collection.count()),
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results with scores
        formatted_results = []
        if results and results['documents'] and len(results['documents']) > 0:
            documents = results['documents'][0]
            distances = results.get('distances', [[]])[0]
            metadatas = results.get('metadatas', [[]])[0]
            
            for i, doc in enumerate(documents):
                # Convert distance to similarity score (0-1, higher is better)
                # ChromaDB uses L2 distance, so we convert it
                distance = distances[i] if i < len(distances) else 1.0
                similarity_score = 1 / (1 + distance)
                
                formatted_results.append({
                    'document': doc,
                    'score': round(similarity_score, 4),
                    'metadata': metadatas[i] if i < len(metadatas) else {}
                })
        
        return formatted_results
        
    except Exception as e:
        print(f"✗ Error during retrieval: {str(e)}")
        return []


def retrieve(query: str, top_k: int = 3) -> List[str]:
    """
    Retrieve relevant documents for a given query
    
    Args:
        query: User's question or search query
        top_k: Number of top results to return
        
    Returns:
        List of relevant text chunks
    """
    # Use search_with_scores internally but only return documents
    results = search_with_scores(query, top_k)
    return [result['document'] for result in results]


def add_document(text: str, metadata: dict = None) -> int:
    """
    Add a new document to the RAG system dynamically
    
    Args:
        text: The text content to add
        metadata: Optional metadata dictionary (source, upload_time, etc.)
        
    Returns:
        Number of chunks added to the vector store
    """
    global collection, model, is_loaded
    
    if not is_loaded:
        initialize_rag()
    
    try:
        # Split text into chunks
        chunks = split_into_chunks(text)
        
        if not chunks:
            print("Warning: No valid chunks to add")
            return 0
        
        # Get current collection size to generate unique IDs
        current_count = collection.count()
        
        # Generate embeddings
        embeddings = model.encode(chunks).tolist()
        
        # Prepare IDs (ensure they don't collide with existing ones)
        ids = [f"doc_{current_count + i}" for i in range(len(chunks))]
        
        # Prepare metadata
        if metadata is None:
            metadata = {}
        
        metadatas = []
        for i in range(len(chunks)):
            chunk_meta = {
                "chunk_id": current_count + i,
                **metadata  # Merge with provided metadata
            }
            metadatas.append(chunk_meta)
        
        # Add to ChromaDB collection
        collection.add(
            embeddings=embeddings,
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )
        
        print(f"✓ Added {len(chunks)} new chunks to RAG system")
        return len(chunks)
        
    except Exception as e:
        print(f"✗ Error adding document: {str(e)}")
        raise


def reindex_all():
    """
    Rebuild the entire vector database from docs.txt
    
    This will:
    1. Delete existing collection
    2. Recreate collection
    3. Load all documents from docs.txt
    
    Use this when you want to rebuild from scratch
    """
    global collection, chroma_client, is_loaded
    
    if not is_loaded:
        initialize_rag()
    
    try:
        print("Starting reindex operation...")
        
        # Delete existing collection
        try:
            chroma_client.delete_collection(name="meal_planning_docs")
            print("✓ Deleted existing collection")
        except Exception:
            print("No existing collection to delete")
        
        # Recreate collection
        collection = chroma_client.get_or_create_collection(
            name="meal_planning_docs",
            metadata={"description": "Meal planning knowledge base"}
        )
        print("✓ Created new collection")
        
        # Load all documents
        load_docs()
        
        final_count = collection.count()
        print(f"✓ Reindex complete. Collection now has {final_count} documents")
        
        return final_count
        
    except Exception as e:
        print(f"✗ Error during reindex: {str(e)}")
        raise


def get_collection_stats():
    """
    Get statistics about the current vector store
    
    Returns:
        Dictionary with collection statistics
    """
    global collection, is_loaded
    
    if not is_loaded:
        initialize_rag()
    
    try:
        count = collection.count()
        
        # Get sample metadata to understand sources
        if count > 0:
            sample_results = collection.get(limit=min(10, count), include=["metadatas"])
            sources = set()
            
            if sample_results and sample_results.get('metadatas'):
                for meta in sample_results['metadatas']:
                    if 'source' in meta:
                        sources.add(meta['source'])
            
            return {
                "total_documents": count,
                "sources": list(sources),
                "collection_name": collection.name
            }
        
        return {
            "total_documents": 0,
            "sources": [],
            "collection_name": collection.name
        }
        
    except Exception as e:
        print(f"Error getting stats: {str(e)}")
        return {"error": str(e)}


def reset_collection():
    """
    Reset the ChromaDB collection (useful for testing)
    """
    global collection, chroma_client
    
    if chroma_client and collection:
        try:
            chroma_client.delete_collection(name="meal_planning_docs")
            print("✓ Collection reset successfully")
        except Exception as e:
            print(f"Error resetting collection: {str(e)}")
