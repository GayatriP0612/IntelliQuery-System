-- Knowledge Graph Schema for IntelliQuery
-- Creates tables for storing entities, relationships, and conversation context

-- ============================================================
-- Entities Table: Stores all extracted entities
-- ============================================================
CREATE TABLE IF NOT EXISTS kg_entities (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    entity_text VARCHAR(255) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,  -- PERSON, LOCATION, DATE, PRODUCT, MONEY, ORG, etc.
    normalized_text VARCHAR(255),      -- Normalized form for deduplication
    source_type VARCHAR(50),           -- 'query', 'sql_result', 'document'
    source_id VARCHAR(255),            -- Reference to source (query_id, doc_id, etc.)
    metadata JSON,                     -- Additional context (confidence, original_value, etc.)
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    frequency INT DEFAULT 1,           -- How many times this entity appeared
    
    -- Indexes for efficient querying
    UNIQUE KEY unique_entity (normalized_text, entity_type),
    INDEX idx_entity_text (entity_text),
    INDEX idx_entity_type (entity_type),
    INDEX idx_source_type (source_type),
    INDEX idx_frequency (frequency DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- Relationships Table: Stores relationships between entities
-- ============================================================
CREATE TABLE IF NOT EXISTS kg_relationships (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    from_entity_id BIGINT NOT NULL,
    to_entity_id BIGINT NOT NULL,
    relationship_type VARCHAR(100) NOT NULL,  -- LOCATED_IN, PURCHASED, WORKS_FOR, etc.
    confidence FLOAT DEFAULT 1.0,             -- Confidence score (0.0 to 1.0)
    source_query_id BIGINT,                   -- Reference to query that created this
    metadata JSON,                            -- Additional context
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign keys
    FOREIGN KEY (from_entity_id) REFERENCES kg_entities(id) ON DELETE CASCADE,
    FOREIGN KEY (to_entity_id) REFERENCES kg_entities(id) ON DELETE CASCADE,
    
    -- Prevent duplicate relationships
    UNIQUE KEY unique_relationship (from_entity_id, to_entity_id, relationship_type),
    
    -- Indexes for efficient querying
    INDEX idx_from_entity (from_entity_id),
    INDEX idx_to_entity (to_entity_id),
    INDEX idx_relationship_type (relationship_type),
    INDEX idx_confidence (confidence DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- Conversation Context Table: Stores multi-turn conversation history
-- ============================================================
CREATE TABLE IF NOT EXISTS conversation_context (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    query_text TEXT NOT NULL,
    query_type VARCHAR(50),               -- 'structured', 'unstructured', 'hybrid'
    entities_mentioned JSON,              -- List of entity IDs mentioned in this query
    relationships_found JSON,             -- List of relationship IDs found
    sql_generated TEXT,                   -- Generated SQL (if applicable)
    results_summary JSON,                 -- Summary of results
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_session_id (session_id),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- Entity Attributes Table: Store additional attributes for entities
-- ============================================================
CREATE TABLE IF NOT EXISTS kg_entity_attributes (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    entity_id BIGINT NOT NULL,
    attribute_name VARCHAR(100) NOT NULL,
    attribute_value TEXT,
    data_type VARCHAR(50),                -- 'string', 'number', 'date', 'json'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign key
    FOREIGN KEY (entity_id) REFERENCES kg_entities(id) ON DELETE CASCADE,
    
    -- Indexes
    INDEX idx_entity_id (entity_id),
    INDEX idx_attribute_name (attribute_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- Views for easier querying
-- ============================================================

-- View: Entity with relationship counts
CREATE OR REPLACE VIEW v_entity_stats AS
SELECT 
    e.id,
    e.entity_text,
    e.entity_type,
    e.frequency,
    e.first_seen,
    e.last_seen,
    COUNT(DISTINCT r1.id) as outgoing_relationships,
    COUNT(DISTINCT r2.id) as incoming_relationships
FROM kg_entities e
LEFT JOIN kg_relationships r1 ON e.id = r1.from_entity_id
LEFT JOIN kg_relationships r2 ON e.id = r2.to_entity_id
GROUP BY e.id;

-- View: Relationship details with entity names
CREATE OR REPLACE VIEW v_relationship_details AS
SELECT 
    r.id,
    e1.entity_text as from_entity,
    e1.entity_type as from_type,
    r.relationship_type,
    e2.entity_text as to_entity,
    e2.entity_type as to_type,
    r.confidence,
    r.created_at
FROM kg_relationships r
JOIN kg_entities e1 ON r.from_entity_id = e1.id
JOIN kg_entities e2 ON r.to_entity_id = e2.id;
