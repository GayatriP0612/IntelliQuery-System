"""
Relationship Extractor for Knowledge Graph.

Extracts relationships between entities using simple rule-based patterns.
Suitable for academic project demonstration.

Relationship types extracted:
- LOCATED_IN: Entity is located in a location
- PURCHASED: Customer purchased product
- WORKS_FOR: Person works for organization
- PART_OF: Entity is part of another entity
- CO_OCCURS: Entities appear together (weak relationship)
"""

import logging
from typing import List, Dict, Any, Tuple, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class RelationshipExtractor:
    """Extract relationships between entities for knowledge graph."""
    
    # Relationship patterns based on entity type combinations
    RELATIONSHIP_RULES = {
        ('PERSON', 'LOCATION'): 'LOCATED_IN',
        ('PRODUCT', 'LOCATION'): 'SOLD_IN',
        ('ORGANIZATION', 'LOCATION'): 'LOCATED_IN',
        ('PERSON', 'ORGANIZATION'): 'WORKS_FOR',
        ('PERSON', 'PRODUCT'): 'PURCHASED',
        ('MONEY', 'PRODUCT'): 'PRICE_OF',
        ('QUANTITY', 'PRODUCT'): 'QUANTITY_OF',
        ('DATE', 'PRODUCT'): 'DATE_OF_SALE',
    }
    
    def __init__(self):
        """Initialize relationship extractor."""
        pass
    
    def extract_from_sql_context(self, 
                                 entities: List[Dict[str, Any]], 
                                 sql_results: List[Dict[str, Any]],
                                 query_text: str) -> List[Dict[str, Any]]:
        """
        Extract relationships from SQL query results context.
        
        Uses simple rules:
        1. If entities appear in the same row, they're related
        2. Relationship type based on entity types and column names
        
        Args:
            entities: List of extracted entities
            sql_results: SQL query results
            query_text: Original query text
            
        Returns:
            List of relationship dictionaries
        """
        relationships = []
        
        if not sql_results or not entities:
            return relationships
        
        # Group entities by source row
        entities_by_row = defaultdict(list)
        for entity in entities:
            if entity.get('source_type') == 'sql_result':
                # Entities from SQL don't have row info, so we'll use co-occurrence
                pass
        
        # Extract relationships based on co-occurrence in same query
        relationships.extend(
            self._extract_cooccurrence_relationships(entities, 'sql_result')
        )
        
        # Extract specific relationships based on column patterns
        relationships.extend(
            self._extract_column_based_relationships(entities, sql_results)
        )
        
        return relationships
    
    def extract_from_query_context(self, 
                                   entities: List[Dict[str, Any]], 
                                   query_text: str) -> List[Dict[str, Any]]:
        """
        Extract relationships from query text context.
        
        Args:
            entities: Entities extracted from query
            query_text: Original query text
            
        Returns:
            List of relationship dictionaries
        """
        relationships = []
        
        # Co-occurrence in query suggests relationship
        relationships.extend(
            self._extract_cooccurrence_relationships(entities, 'query')
        )
        
        # Pattern-based extraction from query text
        relationships.extend(
            self._extract_pattern_based_relationships(entities, query_text)
        )
        
        return relationships
    
    def extract_from_document_context(self, 
                                      entities: List[Dict[str, Any]], 
                                      documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract relationships from document context.
        
        Args:
            entities: Entities extracted from documents
            documents: Retrieved documents
            
        Returns:
            List of relationship dictionaries
        """
        relationships = []
        
        # Co-occurrence in same document
        relationships.extend(
            self._extract_cooccurrence_relationships(entities, 'document')
        )
        
        return relationships
    
    def _extract_cooccurrence_relationships(self, 
                                           entities: List[Dict[str, Any]], 
                                           source_type: str) -> List[Dict[str, Any]]:
        """
        Extract relationships based on entity co-occurrence.
        
        Entities that appear together are likely related.
        
        Args:
            entities: List of entities
            source_type: Source type for filtering
            
        Returns:
            List of relationships
        """
        relationships = []
        
        # Filter entities by source type
        relevant_entities = [e for e in entities if e.get('source_type') == source_type]
        
        # Create relationships between all pairs
        for i, entity1 in enumerate(relevant_entities):
            for entity2 in relevant_entities[i+1:]:
                # Determine relationship type based on entity types
                rel_type = self._infer_relationship_type(
                    entity1['entity_type'], 
                    entity2['entity_type']
                )
                
                if rel_type:
                    relationship = {
                        'from_entity': entity1,
                        'to_entity': entity2,
                        'relationship_type': rel_type,
                        'confidence': 0.6,  # Lower confidence for co-occurrence
                        'metadata': {
                            'extraction_method': 'cooccurrence',
                            'source_type': source_type
                        }
                    }
                    relationships.append(relationship)
        
        return relationships
    
    def _extract_column_based_relationships(self, 
                                           entities: List[Dict[str, Any]], 
                                           sql_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract relationships based on SQL column patterns.
        
        Example: If we have 'customer_id' and 'product_id' in same row,
        create PURCHASED relationship.
        
        Args:
            entities: Extracted entities
            sql_results: SQL results
            
        Returns:
            List of relationships
        """
        relationships = []
        
        if not sql_results:
            return relationships
        
        # Get column names
        columns = list(sql_results[0].keys())
        
        # Look for foreign key patterns
        for row in sql_results:
            # Customer + Product = PURCHASED
            if 'customer_id' in columns and 'product_id' in columns:
                customer_entities = [e for e in entities 
                                    if e.get('metadata', {}).get('column_name') == 'customer_id']
                product_entities = [e for e in entities 
                                   if e.get('metadata', {}).get('column_name') == 'product_id']
                
                for customer in customer_entities:
                    for product in product_entities:
                        relationships.append({
                            'from_entity': customer,
                            'to_entity': product,
                            'relationship_type': 'PURCHASED',
                            'confidence': 0.9,
                            'metadata': {
                                'extraction_method': 'column_pattern',
                                'pattern': 'customer_product'
                            }
                        })
            
            # Location + Entity = LOCATED_IN
            location_entities = [e for e in entities 
                                if e['entity_type'] == 'LOCATION']
            other_entities = [e for e in entities 
                             if e['entity_type'] != 'LOCATION']
            
            for loc in location_entities:
                for other in other_entities:
                    relationships.append({
                        'from_entity': other,
                        'to_entity': loc,
                        'relationship_type': 'LOCATED_IN',
                        'confidence': 0.8,
                        'metadata': {
                            'extraction_method': 'type_based',
                            'pattern': 'location_relationship'
                        }
                    })
        
        return relationships
    
    def _extract_pattern_based_relationships(self, 
                                            entities: List[Dict[str, Any]], 
                                            text: str) -> List[Dict[str, Any]]:
        """
        Extract relationships using text patterns.
        
        Looks for patterns like:
        - "X in Y" -> LOCATED_IN
        - "X from Y" -> FROM
        - "X for Y" -> FOR
        
        Args:
            entities: Extracted entities
            text: Source text
            
        Returns:
            List of relationships
        """
        relationships = []
        text_lower = text.lower()
        
        # Pattern: "X in Y"
        if ' in ' in text_lower:
            for i, entity1 in enumerate(entities):
                for entity2 in entities[i+1:]:
                    if entity2['entity_type'] == 'LOCATION':
                        # Check if pattern exists in text
                        pattern = f"{entity1['entity_text'].lower()} in {entity2['entity_text'].lower()}"
                        if pattern in text_lower:
                            relationships.append({
                                'from_entity': entity1,
                                'to_entity': entity2,
                                'relationship_type': 'LOCATED_IN',
                                'confidence': 0.95,
                                'metadata': {
                                    'extraction_method': 'pattern_match',
                                    'pattern': 'X_in_Y'
                                }
                            })
        
        # Pattern: "X for Y" (time period)
        if ' for ' in text_lower:
            for i, entity1 in enumerate(entities):
                for entity2 in entities[i+1:]:
                    if entity2['entity_type'] in ['DATE', 'TIME']:
                        pattern = f"{entity1['entity_text'].lower()} for {entity2['entity_text'].lower()}"
                        if pattern in text_lower:
                            relationships.append({
                                'from_entity': entity1,
                                'to_entity': entity2,
                                'relationship_type': 'DURING',
                                'confidence': 0.85,
                                'metadata': {
                                    'extraction_method': 'pattern_match',
                                    'pattern': 'X_for_Y'
                                }
                            })
        
        return relationships
    
    def _infer_relationship_type(self, type1: str, type2: str) -> Optional[str]:
        """
        Infer relationship type from entity types.
        
        Args:
            type1: First entity type
            type2: Second entity type
            
        Returns:
            Relationship type or None
        """
        # Try direct lookup
        rel_type = self.RELATIONSHIP_RULES.get((type1, type2))
        if rel_type:
            return rel_type
        
        # Try reverse lookup
        rel_type = self.RELATIONSHIP_RULES.get((type2, type1))
        if rel_type:
            return rel_type
        
        # Default: CO_OCCURS for any entity pair
        return 'CO_OCCURS'
    
    def deduplicate_relationships(self, 
                                 relationships: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate relationships.
        
        Args:
            relationships: List of relationships
            
        Returns:
            Deduplicated list
        """
        seen = set()
        unique_rels = []
        
        for rel in relationships:
            # Create key from normalized entity texts and relationship type
            from_text = rel['from_entity']['normalized_text']
            to_text = rel['to_entity']['normalized_text']
            rel_type = rel['relationship_type']
            
            key = (from_text, to_text, rel_type)
            
            if key not in seen:
                seen.add(key)
                unique_rels.append(rel)
        
        return unique_rels
