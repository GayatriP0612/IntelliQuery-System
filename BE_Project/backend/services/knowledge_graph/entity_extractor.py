"""
Entity Extractor for Knowledge Graph.

Extracts entities from:
1. User queries (using spaCy NER)
2. SQL query results (column values)
3. Document content (using spaCy NER)

Uses simple rule-based extraction for academic project clarity.
"""

import logging
import re
from typing import List, Dict, Any, Optional, Set
from datetime import datetime
import spacy
from dateparser import parse as parse_date

logger = logging.getLogger(__name__)


class EntityExtractor:
    """Extract entities from various sources for knowledge graph building."""
    
    # Entity type mappings
    SPACY_TO_ENTITY_TYPE = {
        'PERSON': 'PERSON',
        'ORG': 'ORGANIZATION',
        'GPE': 'LOCATION',  # Geopolitical entity
        'LOC': 'LOCATION',
        'DATE': 'DATE',
        'TIME': 'TIME',
        'MONEY': 'MONEY',
        'PRODUCT': 'PRODUCT',
        'CARDINAL': 'NUMBER',
        'QUANTITY': 'QUANTITY'
    }
    
    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """
        Initialize entity extractor.
        
        Args:
            spacy_model: spaCy model name to use
        """
        try:
            self.nlp = spacy.load(spacy_model)
            logger.info(f"Loaded spaCy model: {spacy_model}")
        except OSError:
            logger.warning(f"spaCy model {spacy_model} not found. Entity extraction will be limited.")
            self.nlp = None
    
    def extract_from_text(self, text: str, source_type: str = 'query', 
                         source_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Extract entities from text using spaCy NER.
        
        Args:
            text: Text to extract entities from
            source_type: Type of source ('query', 'document', etc.)
            source_id: Identifier for the source
            
        Returns:
            List of entity dictionaries
        """
        if not self.nlp or not text:
            return []
        
        entities = []
        doc = self.nlp(text)
        
        for ent in doc.ents:
            entity_type = self.SPACY_TO_ENTITY_TYPE.get(ent.label_, ent.label_)
            
            entity = {
                'entity_text': ent.text,
                'entity_type': entity_type,
                'normalized_text': self._normalize_entity(ent.text, entity_type),
                'source_type': source_type,
                'source_id': source_id,
                'metadata': {
                    'original_label': ent.label_,
                    'start_char': ent.start_char,
                    'end_char': ent.end_char,
                    'confidence': 1.0  # spaCy doesn't provide confidence scores
                }
            }
            entities.append(entity)
        
        # Also extract custom patterns (product names, etc.)
        custom_entities = self._extract_custom_patterns(text, source_type, source_id)
        entities.extend(custom_entities)
        
        return self._deduplicate_entities(entities)
    
    def extract_from_sql_results(self, sql_results: List[Dict[str, Any]], 
                                 query_text: str,
                                 source_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Extract entities from SQL query results.
        
        Extracts:
        - Location values from 'location' columns
        - Product names from 'product' columns
        - Names from 'name' columns
        - Dates from date columns
        - Monetary values from amount columns
        
        Args:
            sql_results: List of result rows (dicts)
            query_text: Original SQL query for context
            source_id: Identifier for this query
            
        Returns:
            List of entity dictionaries
        """
        if not sql_results:
            return []
        
        entities = []
        
        # Get column names
        columns = list(sql_results[0].keys()) if sql_results else []
        
        for row in sql_results:
            for col_name, value in row.items():
                if value is None:
                    continue
                
                # Determine entity type based on column name and value
                entity_type = self._infer_entity_type_from_column(col_name, value)
                
                if entity_type:
                    entity = {
                        'entity_text': str(value),
                        'entity_type': entity_type,
                        'normalized_text': self._normalize_entity(str(value), entity_type),
                        'source_type': 'sql_result',
                        'source_id': source_id,
                        'metadata': {
                            'column_name': col_name,
                            'from_sql': True,
                            'confidence': 0.9
                        }
                    }
                    entities.append(entity)
        
        return self._deduplicate_entities(entities)
    
    def extract_from_documents(self, documents: List[Dict[str, Any]], 
                               source_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Extract entities from retrieved documents.
        
        Args:
            documents: List of document dicts with 'content' or 'text' field
            source_id: Identifier for this retrieval
            
        Returns:
            List of entity dictionaries
        """
        entities = []
        
        for doc in documents:
            # Get document content
            content = doc.get('content') or doc.get('text') or doc.get('metadata', {}).get('content', '')
            
            if content:
                doc_id = doc.get('id') or doc.get('document_id')
                doc_entities = self.extract_from_text(
                    content, 
                    source_type='document',
                    source_id=doc_id
                )
                entities.extend(doc_entities)
        
        return self._deduplicate_entities(entities)
    
    def _infer_entity_type_from_column(self, col_name: str, value: Any) -> Optional[str]:
        """
        Infer entity type from column name and value.
        
        Args:
            col_name: Column name
            value: Column value
            
        Returns:
            Entity type string or None
        """
        col_lower = col_name.lower()
        
        # Location patterns
        if any(keyword in col_lower for keyword in ['location', 'city', 'country', 'region', 'address']):
            return 'LOCATION'
        
        # Person patterns
        if any(keyword in col_lower for keyword in ['name', 'customer', 'employee', 'manager', 'person']):
            # Check if value looks like a name (not a number)
            if isinstance(value, str) and not value.isdigit():
                return 'PERSON'
        
        # Product patterns
        if any(keyword in col_lower for keyword in ['product', 'item', 'sku']):
            return 'PRODUCT'
        
        # Organization patterns
        if any(keyword in col_lower for keyword in ['company', 'organization', 'org', 'department']):
            return 'ORGANIZATION'
        
        # Date patterns
        if any(keyword in col_lower for keyword in ['date', 'time', 'created', 'updated']):
            return 'DATE'
        
        # Money patterns
        if any(keyword in col_lower for keyword in ['amount', 'price', 'cost', 'revenue', 'salary']):
            return 'MONEY'
        
        # Quantity patterns
        if any(keyword in col_lower for keyword in ['quantity', 'count', 'total']):
            if isinstance(value, (int, float)):
                return 'QUANTITY'
        
        return None
    
    def _extract_custom_patterns(self, text: str, source_type: str, 
                                 source_id: Optional[str]) -> List[Dict[str, Any]]:
        """
        Extract entities using custom regex patterns.
        
        Args:
            text: Text to extract from
            source_type: Source type
            source_id: Source identifier
            
        Returns:
            List of entity dictionaries
        """
        entities = []
        
        # Product pattern: "Widget X", "Product ABC", etc.
        product_pattern = r'\b(Widget|Product|Item)\s+([A-Z0-9]+)\b'
        for match in re.finditer(product_pattern, text):
            entity = {
                'entity_text': match.group(0),
                'entity_type': 'PRODUCT',
                'normalized_text': match.group(0).lower(),
                'source_type': source_type,
                'source_id': source_id,
                'metadata': {
                    'pattern': 'product_pattern',
                    'confidence': 0.8
                }
            }
            entities.append(entity)
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        for match in re.finditer(email_pattern, text):
            entity = {
                'entity_text': match.group(0),
                'entity_type': 'EMAIL',
                'normalized_text': match.group(0).lower(),
                'source_type': source_type,
                'source_id': source_id,
                'metadata': {
                    'pattern': 'email_pattern',
                    'confidence': 0.95
                }
            }
            entities.append(entity)
        
        return entities
    
    def _normalize_entity(self, text: str, entity_type: str) -> str:
        """
        Normalize entity text for deduplication.
        
        Args:
            text: Entity text
            entity_type: Entity type
            
        Returns:
            Normalized text
        """
        normalized = text.strip().lower()
        
        # Remove common prefixes/suffixes
        if entity_type == 'MONEY':
            normalized = re.sub(r'[₹$€£,]', '', normalized)
        
        # Standardize dates
        if entity_type == 'DATE':
            try:
                parsed_date = parse_date(text)
                if parsed_date:
                    normalized = parsed_date.strftime('%Y-%m-%d')
            except:
                pass
        
        return normalized
    
    def _deduplicate_entities(self, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate entities based on normalized text and type.
        
        Args:
            entities: List of entity dictionaries
            
        Returns:
            Deduplicated list
        """
        seen = set()
        unique_entities = []
        
        for entity in entities:
            key = (entity['normalized_text'], entity['entity_type'])
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities
