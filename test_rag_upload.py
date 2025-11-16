"""
Test script for RAG document upload functionality
"""

import os
import sys

print("Testing RAG Upload System...")
print("-" * 60)

# Test 1: Import modules
print("\n✓ Test 1: Importing upload modules...")
try:
    from routes.rag_upload import router, extract_text_from_txt, get_file_extension
    from rag.rag import add_document, reindex_all, get_collection_stats
    print("  SUCCESS: Upload modules imported")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 2: Check uploads directory
print("\n✓ Test 2: Checking uploads directory...")
try:
    uploads_dir = os.path.join(os.path.dirname(__file__), "rag", "data", "uploads")
    if os.path.exists(uploads_dir):
        print(f"  SUCCESS: Uploads directory exists at {uploads_dir}")
    else:
        print(f"  WARNING: Uploads directory not found, will be created on first upload")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 3: Test add_document function
print("\n✓ Test 3: Testing add_document function...")
try:
    test_text = """
    # Test Document
    
    This is a test document to verify the add_document functionality.
    It should be split into chunks and added to the vector store.
    
    ## Section 1
    Some content here about meal planning.
    
    ## Section 2
    More content about nutrition.
    """
    
    tokens = add_document(test_text, metadata={"source": "test_script", "type": "test"})
    print(f"  SUCCESS: Added document with {tokens} chunks")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 4: Get collection stats
print("\n✓ Test 4: Getting collection statistics...")
try:
    stats = get_collection_stats()
    print(f"  SUCCESS: Collection stats retrieved")
    print(f"    Total documents: {stats.get('total_documents', 0)}")
    print(f"    Sources: {stats.get('sources', [])}")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 5: Test file extension detection
print("\n✓ Test 5: Testing file extension detection...")
try:
    assert get_file_extension("test.pdf") == ".pdf"
    assert get_file_extension("document.TXT") == ".txt"
    assert get_file_extension("readme.MD") == ".md"
    print("  SUCCESS: File extension detection working")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 6: Create a sample text file for upload testing
print("\n✓ Test 6: Creating sample test file...")
try:
    test_file_path = os.path.join(os.path.dirname(__file__), "test_upload.txt")
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write("""
# Sample Meal Plan Document

## Budget-Friendly Indian Meals

### Breakfast Options
- Poha with peanuts and vegetables (₹20 per serving)
- Upma with sambhar (₹25 per serving)
- Paratha with curd (₹30 per serving)

### Lunch Options
- Dal Rice with pickle (₹40 per serving)
- Vegetable pulao (₹50 per serving)
- Chole with rice (₹45 per serving)

### Dinner Options
- Khichdi with papad (₹35 per serving)
- Roti with dal and sabzi (₹50 per serving)

## Weekly Budget Estimate
For a family of 4: ₹3500-4000 per week
""")
    print(f"  SUCCESS: Created test file at {test_file_path}")
    print(f"  You can test upload by running the server and using:")
    print(f"  curl -X POST 'http://localhost:8000/rag/upload' -F 'file=@{test_file_path}'")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

print("\n" + "=" * 60)
print("ALL UPLOAD TESTS PASSED! ✓")
print("=" * 60)
print("\nRAG Upload system is ready to use.")
print("\nAvailable Endpoints:")
print("  POST   /rag/upload       - Upload PDF, TXT, or MD files")
print("  GET    /rag/uploads      - List uploaded files")
print("  DELETE /rag/uploads/{id} - Delete uploaded file")
print("  POST   /rag/reindex      - Rebuild vector database")
print("  GET    /rag/stats        - Get collection statistics")
print("\nNext steps:")
print("1. Start server: uvicorn main:app --reload")
print("2. Test upload: See curl command above")
print("3. Check FastAPI docs: http://localhost:8000/docs")
