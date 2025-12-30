"""
RAG Query System for Smart Allergen Cartoonizer.
Provides semantic search and context retrieval for solution generation.
"""

import logging
import json
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import re

from .document_vectorizer import DocumentVectorizer
from ..database import DataAccessLayer
from ..models import RAGDocument

logger = logging.getLogger(__name__)


class RAGQuerySystem:
    """RAG system for semantic search and context retrieval."""
    
    def __init__(self, data_access: DataAccessLayer, vectorizer: DocumentVectorizer):
        """Initialize the RAG query system."""
        self.data_access = data_access
        self.vectorizer = vectorizer
        
        # Query enhancement patterns
        self.allergen_keywords = [
            'dust mite', 'der p 1', 'der p 2', 'dermatophagoides',
            'allergy', 'allergen', 'sensitivity', 'reaction',
            'ige', 'immunoglobulin', 'antibody', 'histamine'
        ]
        
        self.treatment_keywords = [
            'treatment', 'therapy', 'medication', 'immunotherapy',
            'antihistamine', 'corticosteroid', 'avoidance', 'control',
            'management', 'prevention', 'desensitization'
        ]
        
        self.severity_keywords = [
            'mild', 'moderate', 'severe', 'high', 'low',
            'level', 'concentration', 'score', 'grade'
        ]
    
    def semantic_search(self, query: str, limit: int = 5, 
                       category_filter: Optional[str] = None,
                       min_similarity: float = 0.7) -> List[Dict[str, Any]]:
        """Perform semantic search using vector similarity."""
        try:
            logger.info(f"Performing semantic search for: '{query[:50]}...'")
            
            # Enhance query with domain-specific context
            enhanced_query = self._enhance_query(query)
            
            # Generate query embedding
            query_embedding = self.vectorizer.generate_embedding(enhanced_query)
            
            # Search for similar document chunks
            similar_chunks = self.data_access.search_similar_documents(
                query_embedding=query_embedding,
                limit=limit * 2  # Get more results for filtering
            )
            
            # Filter and rank results
            filtered_results = self._filter_and_rank_results(
                similar_chunks, 
                query, 
                category_filter, 
                min_similarity,
                limit
            )
            
            logger.info(f"Found {len(filtered_results)} relevant chunks")
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return []
    
    def _enhance_query(self, query: str) -> str:
        """Enhance query with domain-specific context."""
        enhanced_parts = [query]
        
        # Add relevant keywords based on query content
        query_lower = query.lower()
        
        # Add allergen context if relevant
        if any(keyword in query_lower for keyword in ['mite', 'dust', 'allergen']):
            enhanced_parts.append("dust mite allergen dermatophagoides")
        
        # Add treatment context if relevant
        if any(keyword in query_lower for keyword in ['treatment', 'therapy', 'help']):
            enhanced_parts.append("allergy treatment management therapy")
        
        # Add severity context if relevant
        if any(keyword in query_lower for keyword in ['severe', 'high', 'level']):
            enhanced_parts.append("severity level concentration score")
        
        return " ".join(enhanced_parts)
    
    def _filter_and_rank_results(self, chunks: List[Dict[str, Any]], 
                                query: str, category_filter: Optional[str],
                                min_similarity: float, limit: int) -> List[Dict[str, Any]]:
        """Filter and rank search results."""
        filtered_chunks = []
        
        for chunk in chunks:
            # Calculate relevance score
            relevance_score = self._calculate_relevance_score(chunk, query)
            
            # Apply similarity threshold
            similarity = 1.0 - chunk.get('distance', 1.0)  # Convert distance to similarity
            if similarity < min_similarity:
                continue
            
            # Apply category filter
            if category_filter and chunk.get('category') != category_filter:
                continue
            
            # Add computed scores
            chunk['similarity_score'] = similarity
            chunk['relevance_score'] = relevance_score
            chunk['combined_score'] = (similarity * 0.6) + (relevance_score * 0.4)
            
            filtered_chunks.append(chunk)
        
        # Sort by combined score
        filtered_chunks.sort(key=lambda x: x['combined_score'], reverse=True)
        
        return filtered_chunks[:limit]
    
    def _calculate_relevance_score(self, chunk: Dict[str, Any], query: str) -> float:
        """Calculate relevance score based on content analysis."""
        content = chunk.get('content', '').lower()
        query_lower = query.lower()
        
        score = 0.0
        
        # Exact query match
        if query_lower in content:
            score += 0.3
        
        # Keyword matching
        query_words = set(query_lower.split())
        content_words = set(content.split())
        
        # Calculate word overlap
        overlap = len(query_words.intersection(content_words))
        if len(query_words) > 0:
            score += (overlap / len(query_words)) * 0.2
        
        # Domain-specific keyword bonus
        allergen_matches = sum(1 for kw in self.allergen_keywords if kw in content)
        treatment_matches = sum(1 for kw in self.treatment_keywords if kw in content)
        severity_matches = sum(1 for kw in self.severity_keywords if kw in content)
        
        score += min(allergen_matches * 0.1, 0.2)
        score += min(treatment_matches * 0.1, 0.2)
        score += min(severity_matches * 0.05, 0.1)
        
        return min(score, 1.0)
    
    def retrieve_context(self, query: str, max_context_length: int = 2000) -> Dict[str, Any]:
        """Retrieve relevant context for query with length limit."""
        try:
            # Get relevant chunks
            relevant_chunks = self.semantic_search(query, limit=10)
            
            if not relevant_chunks:
                return {
                    "context": "",
                    "sources": [],
                    "total_chunks": 0,
                    "context_length": 0
                }
            
            # Build context from chunks
            context_parts = []
            sources = []
            current_length = 0
            
            for chunk in relevant_chunks:
                content = chunk.get('content', '')
                
                # Check if adding this chunk would exceed limit
                if current_length + len(content) > max_context_length:
                    # Try to fit partial content
                    remaining_space = max_context_length - current_length
                    if remaining_space > 100:  # Only add if meaningful space remains
                        partial_content = content[:remaining_space-3] + "..."
                        context_parts.append(partial_content)
                        current_length += len(partial_content)
                    break
                
                context_parts.append(content)
                current_length += len(content)
                
                # Track sources
                source_info = {
                    "document_id": chunk.get('document_id'),
                    "title": chunk.get('title'),
                    "category": chunk.get('category'),
                    "similarity_score": chunk.get('similarity_score', 0.0),
                    "chunk_id": chunk.get('chunk_id')
                }
                sources.append(source_info)
            
            context = "\n\n".join(context_parts)
            
            return {
                "context": context,
                "sources": sources,
                "total_chunks": len(relevant_chunks),
                "context_length": len(context),
                "query": query
            }
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return {
                "context": "",
                "sources": [],
                "total_chunks": 0,
                "context_length": 0,
                "error": str(e)
            }
    
    def generate_answer_with_context(self, question: str, context: str) -> Dict[str, Any]:
        """Generate answer using retrieved context (placeholder for LLM integration)."""
        try:
            # This would integrate with a language model to generate answers
            # For now, return structured response with context analysis
            
            # Analyze context relevance
            context_analysis = self._analyze_context_relevance(question, context)
            
            # Extract key information
            key_info = self._extract_key_information(context, question)
            
            # Generate structured response
            response = {
                "answer": self._generate_basic_answer(question, key_info),
                "confidence": context_analysis.get('relevance_score', 0.0),
                "key_points": key_info.get('key_points', []),
                "recommendations": key_info.get('recommendations', []),
                "context_used": len(context) > 0,
                "context_length": len(context)
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating answer with context: {e}")
            return {
                "answer": "I apologize, but I encountered an error while processing your question.",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _analyze_context_relevance(self, question: str, context: str) -> Dict[str, Any]:
        """Analyze how relevant the context is to the question."""
        if not context:
            return {"relevance_score": 0.0, "analysis": "No context available"}
        
        question_words = set(question.lower().split())
        context_words = set(context.lower().split())
        
        # Calculate word overlap
        overlap = len(question_words.intersection(context_words))
        relevance_score = overlap / len(question_words) if question_words else 0.0
        
        # Check for domain-specific relevance
        domain_relevance = 0.0
        for keyword_list in [self.allergen_keywords, self.treatment_keywords, self.severity_keywords]:
            for keyword in keyword_list:
                if keyword in question.lower() and keyword in context.lower():
                    domain_relevance += 0.1
        
        final_score = min((relevance_score * 0.7) + (domain_relevance * 0.3), 1.0)
        
        return {
            "relevance_score": final_score,
            "word_overlap": overlap,
            "domain_relevance": domain_relevance,
            "analysis": f"Context relevance: {final_score:.2f}"
        }
    
    def _extract_key_information(self, context: str, question: str) -> Dict[str, Any]:
        """Extract key information from context relevant to the question."""
        key_points = []
        recommendations = []
        
        if not context:
            return {"key_points": key_points, "recommendations": recommendations}
        
        # Split context into sentences
        sentences = re.split(r'[.!?]+', context)
        
        question_lower = question.lower()
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:  # Skip very short sentences
                continue
            
            sentence_lower = sentence.lower()
            
            # Identify key points based on question relevance
            if any(word in sentence_lower for word in question_lower.split()):
                key_points.append(sentence)
            
            # Identify recommendations
            if any(word in sentence_lower for word in ['recommend', 'should', 'treatment', 'therapy']):
                recommendations.append(sentence)
        
        return {
            "key_points": key_points[:5],  # Limit to top 5
            "recommendations": recommendations[:3]  # Limit to top 3
        }
    
    def _generate_basic_answer(self, question: str, key_info: Dict[str, Any]) -> str:
        """Generate a basic answer based on extracted information."""
        key_points = key_info.get('key_points', [])
        recommendations = key_info.get('recommendations', [])
        
        if not key_points and not recommendations:
            return "I don't have enough relevant information to answer your question completely."
        
        answer_parts = []
        
        if key_points:
            answer_parts.append("Based on the available information:")
            for i, point in enumerate(key_points[:3], 1):
                answer_parts.append(f"{i}. {point}")
        
        if recommendations:
            answer_parts.append("\nRecommendations:")
            for rec in recommendations[:2]:
                answer_parts.append(f"• {rec}")
        
        return "\n".join(answer_parts)
    
    def get_query_suggestions(self, partial_query: str) -> List[str]:
        """Get query suggestions based on partial input."""
        suggestions = []
        
        partial_lower = partial_query.lower()
        
        # Common allergen-related queries
        allergen_suggestions = [
            "What are dust mite allergen levels?",
            "How to treat dust mite allergies?",
            "What causes high Der p 1 levels?",
            "Dust mite allergy symptoms",
            "Allergen avoidance strategies"
        ]
        
        # Treatment-related queries
        treatment_suggestions = [
            "Best treatments for dust mite allergies",
            "Immunotherapy for allergens",
            "Antihistamine medications",
            "Environmental control measures",
            "Allergy management strategies"
        ]
        
        # Filter suggestions based on partial query
        all_suggestions = allergen_suggestions + treatment_suggestions
        
        for suggestion in all_suggestions:
            if any(word in suggestion.lower() for word in partial_lower.split()):
                suggestions.append(suggestion)
        
        return suggestions[:5]  # Return top 5 suggestions