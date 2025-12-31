"""
Document Vectorization Service for Smart Allergen Cartoonizer RAG system.
"""

import logging
import json
import uuid
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import hashlib
import re

import boto3
from botocore.exceptions import ClientError

from ..models import RAGDocument, DocumentChunk
from ..database import DataAccessLayer

logger = logging.getLogger(__name__)


class DocumentVectorizer:
    """Service for vectorizing documents and storing embeddings."""
    
    def __init__(self, data_access: DataAccessLayer, mock_mode: bool = False):
        """Initialize the document vectorizer."""
        self.data_access = data_access
        self.mock_mode = mock_mode
        
        # Initialize Bedrock client for embeddings
        if not mock_mode:
            try:
                self.bedrock_client = boto3.client('bedrock-runtime', region_name='us-west-2')
                logger.info("Bedrock client initialized for embeddings")
            except Exception as e:
                logger.warning(f"Failed to initialize Bedrock client: {e}. Using mock mode.")
                self.mock_mode = True
        
        if self.mock_mode:
            logger.warning("Document vectorizer running in mock mode")
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using Amazon Bedrock Titan Embeddings."""
        if self.mock_mode:
            # Return mock embedding (1536 dimensions for Titan)
            return [0.1] * 1536
        
        try:
            # Use Amazon Titan Text Embeddings V2
            body = json.dumps({
                "inputText": text,
                "dimensions": 1536,
                "normalize": True
            })
            
            response = self.bedrock_client.invoke_model(
                modelId="amazon.titan-embed-text-v2:0",
                body=body,
                contentType="application/json",
                accept="application/json"
            )
            
            response_body = json.loads(response['body'].read())
            embedding = response_body.get('embedding', [])
            
            if len(embedding) != 1536:
                logger.error(f"Unexpected embedding dimension: {len(embedding)}")
                return [0.0] * 1536
            
            return embedding
            
        except ClientError as e:
            logger.error(f"Bedrock embedding error: {e}")
            return [0.0] * 1536
        except Exception as e:
            logger.error(f"Embedding generation error: {e}")
            return [0.0] * 1536
    
    def chunk_document(self, content: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
        """Split document content into overlapping chunks."""
        if not content or len(content.strip()) == 0:
            return []
        
        # Clean and normalize text
        content = self._clean_text(content)
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(content):
            # Calculate end position
            end = min(start + chunk_size, len(content))
            
            # Try to break at sentence boundary if possible
            if end < len(content):
                # Look for sentence endings within the last 100 characters
                sentence_end = self._find_sentence_boundary(content, end - 100, end)
                if sentence_end > start:
                    end = sentence_end
            
            chunk_text = content[start:end].strip()
            
            if chunk_text:
                chunks.append({
                    'content': chunk_text,
                    'chunk_index': chunk_index,
                    'start_position': start,
                    'end_position': end,
                    'length': len(chunk_text)
                })
                chunk_index += 1
            
            # Move start position with overlap
            start = max(start + 1, end - overlap)
            
            # Prevent infinite loop
            if start >= len(content):
                break
        
        logger.info(f"Document chunked into {len(chunks)} pieces")
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere with processing
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\"\'\/]', '', text)
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        return text.strip()
    
    def _find_sentence_boundary(self, text: str, start: int, end: int) -> int:
        """Find the best sentence boundary within a range."""
        # Look for sentence endings
        sentence_endings = ['.', '!', '?', '\n']
        
        best_pos = -1
        for i in range(end - 1, start - 1, -1):
            if i < len(text) and text[i] in sentence_endings:
                # Make sure it's not an abbreviation (simple check)
                if text[i] == '.' and i > 0 and text[i-1].isupper():
                    continue
                best_pos = i + 1
                break
        
        return best_pos if best_pos > start else end
    
    def process_document(self, document: RAGDocument, content: str) -> bool:
        """Process a document by chunking and generating embeddings."""
        try:
            logger.info(f"Processing document: {document.document_id}")
            
            # Chunk the document
            chunks = self.chunk_document(content)
            
            if not chunks:
                logger.warning(f"No chunks generated for document {document.document_id}")
                return False
            
            # Process each chunk
            processed_chunks = 0
            for chunk_data in chunks:
                chunk_id = f"{document.document_id}_chunk_{chunk_data['chunk_index']}"
                
                # Generate embedding for chunk
                embedding = self.generate_embedding(chunk_data['content'])
                
                # Store chunk in database
                success = self.data_access.store_document_chunk(
                    chunk_id=chunk_id,
                    document_id=document.document_id,
                    content=chunk_data['content'],
                    chunk_index=chunk_data['chunk_index'],
                    start_pos=chunk_data['start_position'],
                    end_pos=chunk_data['end_position'],
                    embedding=embedding
                )
                
                if success:
                    processed_chunks += 1
                else:
                    logger.error(f"Failed to store chunk {chunk_id}")
            
            logger.info(f"Processed {processed_chunks}/{len(chunks)} chunks for document {document.document_id}")
            return processed_chunks > 0
            
        except Exception as e:
            logger.error(f"Error processing document {document.document_id}: {e}")
            return False
    
    def batch_process_documents(self, documents: List[Tuple[RAGDocument, str]]) -> Dict[str, bool]:
        """Process multiple documents in batch."""
        results = {}
        
        for document, content in documents:
            try:
                success = self.process_document(document, content)
                results[document.document_id] = success
                
                if success:
                    logger.info(f"Successfully processed document: {document.document_id}")
                else:
                    logger.error(f"Failed to process document: {document.document_id}")
                    
            except Exception as e:
                logger.error(f"Error in batch processing document {document.document_id}: {e}")
                results[document.document_id] = False
        
        successful = sum(1 for success in results.values() if success)
        logger.info(f"Batch processing completed: {successful}/{len(documents)} documents processed successfully")
        
        return results
    
    def update_document_embeddings(self, document_id: str, content: str) -> bool:
        """Update embeddings for an existing document."""
        try:
            logger.info(f"Updating embeddings for document: {document_id}")
            
            # First, delete existing chunks for this document
            # Note: This would require a delete method in DataAccessLayer
            # For now, we'll just process new chunks
            
            # Create a temporary RAGDocument for processing
            temp_document = RAGDocument(
                document_id=document_id,
                title="Update Document",
                category="update",
                content_hash=hashlib.sha256(content.encode()).hexdigest()
            )
            
            return self.process_document(temp_document, content)
            
        except Exception as e:
            logger.error(f"Error updating document embeddings {document_id}: {e}")
            return False
    
    def get_embedding_statistics(self) -> Dict[str, Any]:
        """Get statistics about processed embeddings."""
        try:
            # This would require additional database queries
            # For now, return mock statistics
            return {
                "total_documents": 0,
                "total_chunks": 0,
                "average_chunks_per_document": 0.0,
                "embedding_dimension": 1536,
                "last_processed": None
            }
            
        except Exception as e:
            logger.error(f"Error getting embedding statistics: {e}")
            return {}
    
    def validate_embedding_quality(self, embedding: List[float]) -> Dict[str, Any]:
        """Validate the quality of an embedding."""
        try:
            if not embedding:
                return {"valid": False, "reason": "Empty embedding"}
            
            if len(embedding) != 1536:
                return {"valid": False, "reason": f"Invalid dimension: {len(embedding)}"}
            
            # Check for all zeros
            if all(x == 0.0 for x in embedding):
                return {"valid": False, "reason": "All zero embedding"}
            
            # Check for reasonable value range
            min_val = min(embedding)
            max_val = max(embedding)
            
            if min_val < -2.0 or max_val > 2.0:
                return {"valid": False, "reason": f"Values out of range: [{min_val}, {max_val}]"}
            
            # Calculate magnitude
            magnitude = sum(x * x for x in embedding) ** 0.5
            
            return {
                "valid": True,
                "dimension": len(embedding),
                "magnitude": magnitude,
                "min_value": min_val,
                "max_value": max_val,
                "mean_value": sum(embedding) / len(embedding)
            }
            
        except Exception as e:
            logger.error(f"Error validating embedding quality: {e}")
            return {"valid": False, "reason": str(e)}