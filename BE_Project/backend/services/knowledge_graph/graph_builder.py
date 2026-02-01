"""
Graph Builder - Orchestrator for Knowledge Graph construction.

Coordinates entity extraction, relationship extraction, and graph storage
to build the knowledge graph from queries, SQL results, and documents.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from .entity_extractor import EntityExtractor
from .relationship_extractor import RelationshipExtractor
from .graph_storage import GraphStorage

logger = logging.getLogger(__name__)


class GraphBuilder:
    """
    Orchestrates knowledge graph building from multiple sources.
    
    Main entry point for adding data to the knowledge graph.
    """
    
    def __init__(self, graph_storage: GraphStorage, 
                 entity_extractor: Optional[EntityExtractor] = None,
                 relationship_extractor: Optional[RelationshipExtractor] = None):
        """
        Initialize graph builder.
        
        Args:
            graph_storage: Graph storage instance
            entity_extractor: Entity extractor instance (creates if None)
            relationship_extractor: Relationship extractor instance (creates if None)
        """
        self.storage = graph_storage
        self.entity_extractor = entity_extractor or EntityExtractor()
        self.relationship_extractor = relationship_extractor or RelationshipExtractor()
    
    def build_from_query(self, query_text: str, 
                        query_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract entities and relationships from user query.
        
        Args:
            query_text: User's natural language query
            query_id: Unique identifier for this query
            
        Returns:
            Dictionary with extracted entities and relationships
        """
        try:
            # Extract entities from query
            entities = self.entity_extractor.extract_from_text(
                query_text,
                source_type='query',
                source_id=query_id
            )
            
            # Store entities and get their IDs
            entity_ids = []
            for entity in entities:
                entity_id = self.storage.add_entity(entity)
                if entity_id:
                    entity['id'] = entity_id
                    entity_ids.append(entity_id)
            
            # Extract relationships from query context
            relationships = self.relationship_extractor.extract_from_query_context(
                entities,
                query_text
            )
            
            # Store relationships
            stored_relationships = self._store_relationships(relationships)
            
            logger.info(f"Built graph from query: {len(entities)} entities, "
                       f"{len(stored_relationships)} relationships")
            
            return {
                'entities': entities,
                'relationships': stored_relationships,
                'entity_ids': entity_ids
            }
            
        except Exception as e:
            logger.error(f"Failed to build graph from query: {str(e)}")
            return {'entities': [], 'relationships': [], 'entity_ids': []}
    
    def build_from_sql_results(self, sql_results: List[Dict[str, Any]], 
                               query_text: str,
                               query_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract entities and relationships from SQL query results.
        
        Args:
            sql_results: List of result rows
            query_text: Original SQL or natural language query
            query_id: Unique identifier for this query
            
        Returns:
            Dictionary with extracted entities and relationships
        """
        try:
            if not sql_results:
                return {'entities': [], 'relationships': [], 'entity_ids': []}
            
            # Extract entities from SQL results
            entities = self.entity_extractor.extract_from_sql_results(
                sql_results,
                query_text,
                source_id=query_id
            )
            
            # Store entities
            entity_ids = []
            for entity in entities:
                entity_id = self.storage.add_entity(entity)
                if entity_id:
                    entity['id'] = entity_id
                    entity_ids.append(entity_id)
            
            # Extract relationships from SQL context
            relationships = self.relationship_extractor.extract_from_sql_context(
                entities,
                sql_results,
                query_text
            )
            
            # Store relationships
            stored_relationships = self._store_relationships(relationships)
            
            logger.info(f"Built graph from SQL results: {len(entities)} entities, "
                       f"{len(stored_relationships)} relationships")
            
            return {
                'entities': entities,
                'relationships': stored_relationships,
                'entity_ids': entity_ids
            }
            
        except Exception as e:
            logger.error(f"Failed to build graph from SQL results: {str(e)}")
            return {'entities': [], 'relationships': [], 'entity_ids': []}
    
    def build_from_documents(self, documents: List[Dict[str, Any]], 
                            query_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract entities and relationships from retrieved documents.
        
        Args:
            documents: List of document dictionaries
            query_id: Unique identifier for this query
            
        Returns:
            Dictionary with extracted entities and relationships
        """
        try:
            if not documents:
                return {'entities': [], 'relationships': [], 'entity_ids': []}
            
            # Extract entities from documents
            entities = self.entity_extractor.extract_from_documents(
                documents,
                source_id=query_id
            )
            
            # Store entities
            entity_ids = []
            for entity in entities:
                entity_id = self.storage.add_entity(entity)
                if entity_id:
                    entity['id'] = entity_id
                    entity_ids.append(entity_id)
            
            # Extract relationships from document context
            relationships = self.relationship_extractor.extract_from_document_context(
                entities,
                documents
            )
            
            # Store relationships
            stored_relationships = self._store_relationships(relationships)
            
            logger.info(f"Built graph from documents: {len(entities)} entities, "
                       f"{len(stored_relationships)} relationships")
            
            return {
                'entities': entities,
                'relationships': stored_relationships,
                'entity_ids': entity_ids
            }
            
        except Exception as e:
            logger.error(f"Failed to build graph from documents: {str(e)}")
            return {'entities': [], 'relationships': [], 'entity_ids': []}
    
    def build_comprehensive(self, query_text: str, 
                           sql_results: Optional[List[Dict[str, Any]]] = None,
                           documents: Optional[List[Dict[str, Any]]] = None,
                           query_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Build graph from all available sources in one call.
        
        Args:
            query_text: User's natural language query
            sql_results: SQL query results (if any)
            documents: Retrieved documents (if any)
            query_id: Unique identifier for this query
            
        Returns:
            Combined dictionary with all extracted data
        """
        all_entities = []
        all_relationships = []
        all_entity_ids = []
        
        # From query
        query_data = self.build_from_query(query_text, query_id)
        all_entities.extend(query_data['entities'])
        all_relationships.extend(query_data['relationships'])
        all_entity_ids.extend(query_data['entity_ids'])
        
        # From SQL results
        if sql_results:
            sql_data = self.build_from_sql_results(sql_results, query_text, query_id)
            all_entities.extend(sql_data['entities'])
            all_relationships.extend(sql_data['relationships'])
            all_entity_ids.extend(sql_data['entity_ids'])
        
        # From documents
        if documents:
            doc_data = self.build_from_documents(documents, query_id)
            all_entities.extend(doc_data['entities'])
            all_relationships.extend(doc_data['relationships'])
            all_entity_ids.extend(doc_data['entity_ids'])
        
        return {
            'entities': all_entities,
            'relationships': all_relationships,
            'entity_ids': list(set(all_entity_ids))  # Deduplicate
        }
    
    def get_context_for_query(self, query_text: str, 
                              max_entities: int = 10) -> Dict[str, Any]:
        """
        Get relevant graph context for a new query.
        
        Useful for multi-turn conversations to understand references.
        
        Args:
            query_text: New query text
            max_entities: Maximum entities to return
            
        Returns:
            Dictionary with relevant entities and relationships
        """
        try:
            # Extract entities from query (without storing)
            query_entities = self.entity_extractor.extract_from_text(
                query_text,
                source_type='temp'
            )
            
            # Search for related entities in graph
            related_entities = []
            for entity in query_entities:
                # Search for similar entities
                matches = self.storage.search_entities(
                    entity_text=entity['entity_text'],
                    entity_type=entity['entity_type'],
                    limit=3
                )
                related_entities.extend(matches)
            
            # Get relationships for these entities
            related_relationships = []
            for entity in related_entities[:max_entities]:
                rels = self.storage.get_entity_relationships(entity['id'])
                related_relationships.extend(rels)
            
            return {
                'context_entities': related_entities[:max_entities],
                'context_relationships': related_relationships
            }
            
        except Exception as e:
            logger.error(f"Failed to get context for query: {str(e)}")
            return {'context_entities': [], 'context_relationships': []}
    
    def get_graph_visualization_data(self, limit: int = 50) -> Dict[str, Any]:
        """
        Get graph data formatted for frontend visualization.
        
        Args:
            limit: Maximum number of nodes
            
        Returns:
            Dictionary with nodes and edges for visualization
        """
        return self.storage.get_graph_for_visualization(limit)
    
    def _store_relationships(self, relationships: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Store relationships in database.
        
        Args:
            relationships: List of relationship dictionaries
            
        Returns:
            List of successfully stored relationships
        """
        stored = []
        
        for rel in relationships:
            from_entity = rel.get('from_entity')
            to_entity = rel.get('to_entity')
            
            if not from_entity or not to_entity:
                continue
            
            # Get entity IDs (should already be set by entity storage)
            from_id = from_entity.get('id')
            to_id = to_entity.get('id')
            
            if not from_id or not to_id:
                # Try to find entities in storage
                from_id = self.storage._get_entity_id(
                    from_entity['normalized_text'],
                    from_entity['entity_type']
                )
                to_id = self.storage._get_entity_id(
                    to_entity['normalized_text'],
                    to_entity['entity_type']
                )
            
            if from_id and to_id:
                rel_id = self.storage.add_relationship(
                    from_id,
                    to_id,
                    rel['relationship_type'],
                    rel.get('confidence', 1.0),
                    rel.get('metadata')
                )
                
                if rel_id:
                    stored.append({
                        'id': rel_id,
                        'from': from_entity['entity_text'],
                        'to': to_entity['entity_text'],
                        'type': rel['relationship_type'],
                        'confidence': rel.get('confidence', 1.0)
                    })
        
        return stored
