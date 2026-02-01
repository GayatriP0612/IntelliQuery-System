"""
Graph Storage Service for Knowledge Graph.

Handles persistence of entities and relationships to MySQL database
and builds in-memory NetworkX graph for fast querying.
"""

import logging
import json
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import networkx as nx
from contextlib import contextmanager

from ..database import MySQLClient

logger = logging.getLogger(__name__)


class GraphStorage:
    """
    Storage layer for Knowledge Graph.
    
    Manages:
    - Entity persistence in MySQL
    - Relationship persistence in MySQL
    - In-memory NetworkX graph for fast querying
    """
    
    def __init__(self, mysql_client: MySQLClient):
        """
        Initialize graph storage.
        
        Args:
            mysql_client: MySQL client for database operations
        """
        self.mysql = mysql_client
        self.graph = nx.DiGraph()  # Directed graph for relationships
        self._load_graph_from_db()
    
    def add_entity(self, entity: Dict[str, Any]) -> Optional[int]:
        """
        Add or update an entity in the graph.
        
        If entity already exists (same normalized_text and type), updates frequency.
        
        Args:
            entity: Entity dictionary with keys:
                - entity_text: Original text
                - entity_type: Entity type
                - normalized_text: Normalized form
                - source_type: Source type
                - source_id: Source identifier
                - metadata: Additional metadata (dict)
        
        Returns:
            Entity ID (int) or None if failed
        """
        try:
            # Check if entity already exists
            existing_id = self._get_entity_id(
                entity['normalized_text'], 
                entity['entity_type']
            )
            
            if existing_id:
                # Update existing entity
                self._update_entity_frequency(existing_id)
                return existing_id
            
            # Insert new entity
            insert_query = """
            INSERT INTO kg_entities 
            (entity_text, entity_type, normalized_text, source_type, source_id, metadata)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(insert_query, (
                    entity['entity_text'],
                    entity['entity_type'],
                    entity['normalized_text'],
                    entity.get('source_type'),
                    entity.get('source_id'),
                    json.dumps(entity.get('metadata', {}))
                ))
                conn.commit()
                entity_id = cursor.lastrowid
            
            # Add to in-memory graph
            self.graph.add_node(entity_id, **entity)
            
            logger.info(f"Added entity: {entity['entity_text']} (ID: {entity_id})")
            return entity_id
            
        except Exception as e:
            logger.error(f"Failed to add entity: {str(e)}")
            return None
    
    def add_relationship(self, from_entity_id: int, to_entity_id: int, 
                        relationship_type: str, confidence: float = 1.0,
                        metadata: Optional[Dict] = None) -> Optional[int]:
        """
        Add a relationship between two entities.
        
        Args:
            from_entity_id: Source entity ID
            to_entity_id: Target entity ID
            relationship_type: Type of relationship
            confidence: Confidence score (0.0 to 1.0)
            metadata: Additional metadata
            
        Returns:
            Relationship ID or None if failed
        """
        try:
            insert_query = """
            INSERT INTO kg_relationships 
            (from_entity_id, to_entity_id, relationship_type, confidence, metadata)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
                confidence = GREATEST(confidence, VALUES(confidence)),
                updated_at = CURRENT_TIMESTAMP
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(insert_query, (
                    from_entity_id,
                    to_entity_id,
                    relationship_type,
                    confidence,
                    json.dumps(metadata or {})
                ))
                conn.commit()
                rel_id = cursor.lastrowid
            
            # Add to in-memory graph
            self.graph.add_edge(
                from_entity_id, 
                to_entity_id, 
                relationship_type=relationship_type,
                confidence=confidence,
                metadata=metadata
            )
            
            logger.info(f"Added relationship: {from_entity_id} -{relationship_type}-> {to_entity_id}")
            return rel_id
            
        except Exception as e:
            logger.error(f"Failed to add relationship: {str(e)}")
            return None
    
    def get_entity(self, entity_id: int) -> Optional[Dict[str, Any]]:
        """
        Get entity by ID.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Entity dictionary or None
        """
        try:
            query = "SELECT * FROM kg_entities WHERE id = %s"
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, (entity_id,))
                result = cursor.fetchone()
            
            if result and result.get('metadata'):
                result['metadata'] = json.loads(result['metadata'])
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get entity {entity_id}: {str(e)}")
            return None
    
    def get_entity_relationships(self, entity_id: int, 
                                 direction: str = 'both') -> List[Dict[str, Any]]:
        """
        Get all relationships for an entity.
        
        Args:
            entity_id: Entity ID
            direction: 'outgoing', 'incoming', or 'both'
            
        Returns:
            List of relationship dictionaries
        """
        try:
            if direction == 'outgoing':
                query = """
                SELECT r.*, e.entity_text as to_entity_text, e.entity_type as to_entity_type
                FROM kg_relationships r
                JOIN kg_entities e ON r.to_entity_id = e.id
                WHERE r.from_entity_id = %s
                """
                params = (entity_id,)
            elif direction == 'incoming':
                query = """
                SELECT r.*, e.entity_text as from_entity_text, e.entity_type as from_entity_type
                FROM kg_relationships r
                JOIN kg_entities e ON r.from_entity_id = e.id
                WHERE r.to_entity_id = %s
                """
                params = (entity_id,)
            else:  # both
                query = """
                SELECT r.*, 
                       e1.entity_text as from_entity_text, e1.entity_type as from_entity_type,
                       e2.entity_text as to_entity_text, e2.entity_type as to_entity_type
                FROM kg_relationships r
                JOIN kg_entities e1 ON r.from_entity_id = e1.id
                JOIN kg_entities e2 ON r.to_entity_id = e2.id
                WHERE r.from_entity_id = %s OR r.to_entity_id = %s
                """
                params = (entity_id, entity_id)
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                results = cursor.fetchall()
            
            # Parse metadata JSON
            for result in results:
                if result.get('metadata'):
                    result['metadata'] = json.loads(result['metadata'])
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to get relationships for entity {entity_id}: {str(e)}")
            return []
    
    def search_entities(self, entity_text: str = None, entity_type: str = None, 
                       limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for entities.
        
        Args:
            entity_text: Text to search for (partial match)
            entity_type: Entity type to filter by
            limit: Maximum results
            
        Returns:
            List of entity dictionaries
        """
        try:
            conditions = []
            params = []
            
            if entity_text:
                conditions.append("(entity_text LIKE %s OR normalized_text LIKE %s)")
                search_term = f"%{entity_text}%"
                params.extend([search_term, search_term])
            
            if entity_type:
                conditions.append("entity_type = %s")
                params.append(entity_type)
            
            where_clause = " AND ".join(conditions) if conditions else "1=1"
            query = f"""
            SELECT * FROM kg_entities 
            WHERE {where_clause}
            ORDER BY frequency DESC, last_seen DESC
            LIMIT %s
            """
            params.append(limit)
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                results = cursor.fetchall()
            
            # Parse metadata
            for result in results:
                if result.get('metadata'):
                    result['metadata'] = json.loads(result['metadata'])
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to search entities: {str(e)}")
            return []
    
    def get_graph_for_visualization(self, limit: int = 50) -> Dict[str, Any]:
        """
        Get graph data formatted for frontend visualization.
        
        Returns most frequent entities and their relationships.
        
        Args:
            limit: Maximum number of entities to include
            
        Returns:
            Dictionary with 'nodes' and 'edges' lists
        """
        try:
            # Get top entities by frequency
            query = """
            SELECT id, entity_text, entity_type, frequency
            FROM kg_entities
            ORDER BY frequency DESC, last_seen DESC
            LIMIT %s
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, (limit,))
                entities = cursor.fetchall()
            
            if not entities:
                return {'nodes': [], 'edges': []}
            
            entity_ids = [e['id'] for e in entities]
            
            # Get relationships between these entities
            placeholders = ','.join(['%s'] * len(entity_ids))
            rel_query = f"""
            SELECT r.*, 
                   e1.entity_text as from_text, e1.entity_type as from_type,
                   e2.entity_text as to_text, e2.entity_type as to_type
            FROM kg_relationships r
            JOIN kg_entities e1 ON r.from_entity_id = e1.id
            JOIN kg_entities e2 ON r.to_entity_id = e2.id
            WHERE r.from_entity_id IN ({placeholders})
              AND r.to_entity_id IN ({placeholders})
            ORDER BY r.confidence DESC
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(rel_query, entity_ids + entity_ids)
                relationships = cursor.fetchall()
            
            # Format for frontend
            nodes = [
                {
                    'id': str(e['id']),
                    'label': e['entity_text'],
                    'type': e['entity_type'],
                    'frequency': e['frequency']
                }
                for e in entities
            ]
            
            edges = [
                {
                    'from': str(r['from_entity_id']),
                    'to': str(r['to_entity_id']),
                    'type': r['relationship_type'],
                    'label': r['relationship_type'],
                    'confidence': r['confidence']
                }
                for r in relationships
            ]
            
            return {'nodes': nodes, 'edges': edges}
            
        except Exception as e:
            logger.error(f"Failed to get graph for visualization: {str(e)}")
            return {'nodes': [], 'edges': []}
    
    def _get_entity_id(self, normalized_text: str, entity_type: str) -> Optional[int]:
        """Get entity ID by normalized text and type."""
        try:
            query = """
            SELECT id FROM kg_entities 
            WHERE normalized_text = %s AND entity_type = %s
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (normalized_text, entity_type))
                result = cursor.fetchone()
            
            return result[0] if result else None
            
        except Exception as e:
            logger.error(f"Failed to get entity ID: {str(e)}")
            return None
    
    def _update_entity_frequency(self, entity_id: int):
        """Increment entity frequency and update last_seen."""
        try:
            query = """
            UPDATE kg_entities 
            SET frequency = frequency + 1,
                last_seen = CURRENT_TIMESTAMP
            WHERE id = %s
            """
            
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (entity_id,))
                conn.commit()
                
        except Exception as e:
            logger.error(f"Failed to update entity frequency: {str(e)}")
    
    def _load_graph_from_db(self):
        """Load existing graph from database into NetworkX."""
        try:
            # Load entities
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM kg_entities LIMIT 1000")
                entities = cursor.fetchall()
            
            for entity in entities:
                if entity.get('metadata'):
                    entity['metadata'] = json.loads(entity['metadata'])
                self.graph.add_node(entity['id'], **entity)
            
            # Load relationships
            with self.mysql.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM kg_relationships LIMIT 5000")
                relationships = cursor.fetchall()
            
            for rel in relationships:
                if rel.get('metadata'):
                    rel['metadata'] = json.loads(rel['metadata'])
                self.graph.add_edge(
                    rel['from_entity_id'],
                    rel['to_entity_id'],
                    relationship_type=rel['relationship_type'],
                    confidence=rel['confidence'],
                    metadata=rel['metadata']
                )
            
            logger.info(f"Loaded graph: {self.graph.number_of_nodes()} nodes, "
                       f"{self.graph.number_of_edges()} edges")
            
        except Exception as e:
            logger.error(f"Failed to load graph from database: {str(e)}")
