"""
Test script for RAG system
"""

print("Testing RAG system...")
print("-" * 60)

# Test 1: Import modules
print("\n✓ Test 1: Importing RAG modules...")
try:
    from rag.rag import retrieve, load_docs, initialize_rag
    print("  SUCCESS: Modules imported")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 2: Initialize RAG
print("\n✓ Test 2: Initializing RAG system...")
try:
    initialize_rag()
    print("  SUCCESS: RAG initialized")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 3: Load documents
print("\n✓ Test 3: Loading documents...")
try:
    load_docs()
    print("  SUCCESS: Documents loaded")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 4: Test retrieval
print("\n✓ Test 4: Testing retrieval...")
try:
    query = "What are budget-friendly vegetarian meals?"
    results = retrieve(query, top_k=3)
    print(f"  SUCCESS: Retrieved {len(results)} results")
    if results:
        print(f"\n  Sample result (first 200 chars):")
        print(f"  {results[0][:200]}...")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 5: Check collection
print("\n✓ Test 5: Checking collection status...")
try:
    from rag.rag import collection
    count = collection.count()
    print(f"  SUCCESS: Collection has {count} documents")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

print("\n" + "=" * 60)
print("ALL TESTS PASSED! ✓")
print("=" * 60)
print("\nRAG system is ready to use.")
print("\nNext steps:")
print("1. Add your GROQ_API_KEY to .env file")
print("2. Start the server: uvicorn main:app --reload")
print("3. Test endpoint: POST http://localhost:8000/rag/ask")
