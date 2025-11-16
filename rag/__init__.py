"""
RAG (Retrieval Augmented Generation) module for SmartCart
"""

from .rag import retrieve, load_docs, add_document, reindex_all, get_collection_stats, initialize_rag

__all__ = ["retrieve", "load_docs", "add_document", "reindex_all", "get_collection_stats", "initialize_rag"]
