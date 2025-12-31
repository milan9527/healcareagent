#!/usr/bin/env python3
"""
Test suite for RAG (Retrieval-Augmented Generation) system.
Tests document vectorization and query functionality.
"""

import sys
import os
import tempfile
import json
from datetime import datetime

# Add the parent directory to the path to import shared modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.processing import DocumentVectorizer, RAGQuerySystem
from shared.database import DatabaseConnection, DataAccessLayer
from shared.models import RAGDocument


def test_document_vectorizer():
    """Test document vectorization functionality."""
    print("Testing Document Vectorizer...")
    print("----------------------------------------")
    
    # Initialize components in mock mode
    db_connection = DatabaseConnection()  # Will auto-detect mock mode
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    
    # Test embedding generation
    print("Testing embedding generation...")
    test_text = "Dust mite allergens Der p 1 and Der p 2 are major causes of allergic reactions."
    embedding = vectorizer.generate_embedding(test_text)
    
    assert len(embedding) == 1536, f"Expected 1536 dimensions, got {len(embedding)}"
    assert all(isinstance(x, (int, float)) for x in embedding), "Embedding should contain numeric values"
    print(f"✅ Embedding generated: {len(embedding)} dimensions")
    
    # Test text chunking
    print("Testing document chunking...")
    long_text = """
    Dust mite allergies are among the most common allergic conditions worldwide. 
    The primary allergens are Der p 1 and Der p 2, which are proteins found in dust mite feces.
    These allergens can trigger various symptoms including sneezing, runny nose, and asthma.
    
    Treatment options include allergen avoidance, medications, and immunotherapy.
    Environmental control measures such as using allergen-proof bedding and maintaining low humidity
    can significantly reduce exposure to dust mite allergens.
    
    Immunotherapy, also known as allergy shots, can help desensitize patients to dust mite allergens
    over time. This treatment involves gradually increasing doses of allergen extracts.
    """
    
    chunks = vectorizer.chunk_document(long_text, chunk_size=200, overlap=50)
    
    assert len(chunks) > 0, "Should generate at least one chunk"
    assert all('content' in chunk for chunk in chunks), "All chunks should have content"
    assert all('chunk_index' in chunk for chunk in chunks), "All chunks should have index"
    print(f"✅ Document chunked into {len(chunks)} pieces")
    
    # Test document processing
    print("Testing document processing...")
    test_document = RAGDocument(
        document_id="test_doc_001",
        title="Dust Mite Allergy Guide",
        content=long_text,  # Add the content field
        document_type="clinical_guideline",  # Add required document_type
        category="treatment",
        uploaded_by="test_user",  # Add required uploaded_by
        content_hash="test_hash_001"
    )
    
    success = vectorizer.process_document(test_document, long_text)
    assert success, "Document processing should succeed"
    print("✅ Document processing successful")
    
    # Test embedding validation
    print("Testing embedding validation...")
    validation_result = vectorizer.validate_embedding_quality(embedding)
    
    assert validation_result['valid'], f"Embedding should be valid: {validation_result}"
    assert validation_result['dimension'] == 1536, "Should validate correct dimension"
    print("✅ Embedding validation successful")
    
    print("✅ Document vectorizer tests completed\n")
    return True


def test_rag_query_system():
    """Test RAG query system functionality."""
    print("Testing RAG Query System...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()  # Will auto-detect mock mode
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    
    # Test semantic search
    print("Testing semantic search...")
    query = "How to treat dust mite allergies?"
    results = rag_system.semantic_search(query, limit=5)
    
    # In mock mode, we expect at least one mock result
    assert isinstance(results, list), "Search should return a list"
    print(f"✅ Semantic search completed: {len(results)} results")
    
    # Test query enhancement
    print("Testing query enhancement...")
    enhanced_query = rag_system._enhance_query("dust mite treatment")
    
    assert "dust mite treatment" in enhanced_query, "Original query should be preserved"
    assert len(enhanced_query) > len("dust mite treatment"), "Query should be enhanced"
    print("✅ Query enhancement successful")
    
    # Test context retrieval
    print("Testing context retrieval...")
    context_result = rag_system.retrieve_context(query, max_context_length=1000)
    
    assert 'context' in context_result, "Should return context"
    assert 'sources' in context_result, "Should return sources"
    assert 'total_chunks' in context_result, "Should return chunk count"
    assert isinstance(context_result['context_length'], int), "Should return context length"
    print("✅ Context retrieval successful")
    
    # Test answer generation
    print("Testing answer generation...")
    test_context = """
    Dust mite allergies can be treated with several approaches:
    1. Allergen avoidance through environmental controls
    2. Antihistamine medications for symptom relief
    3. Immunotherapy for long-term desensitization
    """
    
    answer_result = rag_system.generate_answer_with_context(query, test_context)
    
    assert 'answer' in answer_result, "Should return an answer"
    assert 'confidence' in answer_result, "Should return confidence score"
    assert isinstance(answer_result['confidence'], (int, float)), "Confidence should be numeric"
    print("✅ Answer generation successful")
    
    # Test query suggestions
    print("Testing query suggestions...")
    suggestions = rag_system.get_query_suggestions("dust mite")
    
    assert isinstance(suggestions, list), "Should return list of suggestions"
    assert len(suggestions) <= 5, "Should limit suggestions to 5"
    print(f"✅ Query suggestions generated: {len(suggestions)} suggestions")
    
    print("✅ RAG query system tests completed\n")
    return True


def test_integration():
    """Test integration between vectorizer and query system."""
    print("Testing RAG Integration...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()  # Will auto-detect mock mode
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    
    # Test complete workflow
    print("Testing complete RAG workflow...")
    
    # 1. Process documents
    documents = [
        (RAGDocument(
            document_id="doc_001",
            title="Dust Mite Allergy Treatment",
            content="Dust mite allergies require comprehensive treatment including environmental controls and medications.",
            document_type="clinical_guideline",
            category="treatment",
            uploaded_by="test_user",
            content_hash="hash_001"
        ), "Dust mite allergies require comprehensive treatment including environmental controls and medications."),
        
        (RAGDocument(
            document_id="doc_002", 
            title="Allergen Levels Guide",
            content="Der p 1 and Der p 2 levels above 2 μg/g indicate significant dust mite allergen exposure.",
            document_type="diagnostic_criteria",
            category="diagnosis",
            uploaded_by="test_user",
            content_hash="hash_002"
        ), "Der p 1 and Der p 2 levels above 2 μg/g indicate significant dust mite allergen exposure.")
    ]
    
    batch_results = vectorizer.batch_process_documents(documents)
    
    assert len(batch_results) == 2, "Should process both documents"
    print("✅ Batch document processing successful")
    
    # 2. Query processed documents
    queries = [
        "What are normal allergen levels?",
        "How to control dust mite exposure?",
        "Treatment options for allergies"
    ]
    
    for query in queries:
        context = rag_system.retrieve_context(query)
        answer = rag_system.generate_answer_with_context(query, context['context'])
        
        assert len(answer['answer']) > 0, f"Should generate answer for: {query}"
        print(f"✅ Query processed: '{query[:30]}...'")
    
    # 3. Test statistics
    print("Testing system statistics...")
    stats = vectorizer.get_embedding_statistics()
    
    assert isinstance(stats, dict), "Should return statistics dictionary"
    print("✅ Statistics retrieval successful")
    
    print("✅ RAG integration tests completed\n")
    return True


def test_error_handling():
    """Test error handling in RAG system."""
    print("Testing Error Handling...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()  # Will auto-detect mock mode
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    
    # Test empty content handling
    print("Testing empty content handling...")
    empty_chunks = vectorizer.chunk_document("")
    assert len(empty_chunks) == 0, "Empty content should produce no chunks"
    print("✅ Empty content handled correctly")
    
    # Test invalid embedding validation
    print("Testing invalid embedding validation...")
    invalid_embeddings = [
        [],  # Empty
        [0.0] * 100,  # Wrong dimension
        [0.0] * 1536,  # All zeros
        [10.0] * 1536  # Out of range values
    ]
    
    for invalid_embedding in invalid_embeddings:
        validation = vectorizer.validate_embedding_quality(invalid_embedding)
        assert not validation['valid'], f"Should reject invalid embedding: {len(invalid_embedding)} dims"
    
    print("✅ Invalid embeddings correctly rejected")
    
    # Test empty query handling
    print("Testing empty query handling...")
    empty_results = rag_system.semantic_search("")
    assert isinstance(empty_results, list), "Should handle empty query gracefully"
    print("✅ Empty queries handled correctly")
    
    # Test context retrieval with no results
    print("Testing context retrieval with no matches...")
    no_match_context = rag_system.retrieve_context("completely unrelated query about space travel")
    assert no_match_context['context_length'] >= 0, "Should handle no matches gracefully"
    print("✅ No match scenarios handled correctly")
    
    print("✅ Error handling tests completed\n")
    return True


def main():
    """Run all RAG system tests."""
    print("Smart Allergen Cartoonizer - RAG System Tests")
    print("============================================================\n")
    
    tests = [
        ("Document Vectorizer", test_document_vectorizer),
        ("RAG Query System", test_rag_query_system),
        ("Integration", test_integration),
        ("Error Handling", test_error_handling)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            print(f"============================================================")
            print(f"Running: {test_name}")
            print("============================================================")
            success = test_func()
            results[test_name] = success
            
        except Exception as e:
            print(f"❌ {test_name} failed with error: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print("============================================================")
    print("RAG SYSTEM TEST SUMMARY")
    print("============================================================")
    
    passed = 0
    failed = 0
    
    for test_name, success in results.items():
        status = "PASSED" if success else "FAILED"
        icon = "✅" if success else "❌"
        print(f"{icon} {test_name}: {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL RAG SYSTEM TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)