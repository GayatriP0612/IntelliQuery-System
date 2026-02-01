# IntelliQuery - Technical Specifications

## System Specifications Document

**Version**: 1.0  
**Date**: February 2026  
**Project**: IntelliQuery - Unified Data Communication System

---

## 1. Functional Requirements

### 1.1 Natural Language Query Processing

- **FR-001**: System shall accept natural language queries in English
- **FR-002**: System shall classify queries into intent types (read, compare, summarize, analyze, predict)
- **FR-003**: System shall extract entities from queries (dates, locations, names, organizations)
- **FR-004**: System shall generate executable SQL from natural language
- **FR-005**: System shall support multi-turn conversations with context retention

### 1.2 Data Access

- **FR-006**: System shall execute SQL queries on MySQL database
- **FR-007**: System shall perform vector similarity search on document repository
- **FR-008**: System shall combine structured and unstructured results
- **FR-009**: System shall support read-only database operations
- **FR-010**: System shall handle multiple database schemas

### 1.3 Voice Interface

- **FR-011**: System shall accept voice input via microphone
- **FR-012**: System shall transcribe speech to text using Whisper
- **FR-013**: System shall provide text-to-speech output
- **FR-014**: System shall support multiple audio formats (WAV, MP3)

### 1.4 Knowledge Graph

- **FR-015**: System shall extract entities from query results
- **FR-016**: System shall detect relationships between entities
- **FR-017**: System shall persist graph data in database
- **FR-018**: System shall provide graph visualization data
- **FR-019**: System shall support incremental graph updates

### 1.5 Validation & Security

- **FR-020**: System shall validate query coherence
- **FR-021**: System shall prevent SQL injection attacks
- **FR-022**: System shall block dangerous SQL operations (DELETE, DROP, UPDATE)
- **FR-023**: System shall provide query rewrite suggestions
- **FR-024**: System shall log all query attempts

---

## 2. Non-Functional Requirements

### 2.1 Performance

- **NFR-001**: Query response time shall be < 500ms for 95% of queries
- **NFR-002**: System shall support 50+ concurrent users
- **NFR-003**: System shall handle 20+ queries per second
- **NFR-004**: Database connection pool shall maintain 10-20 connections
- **NFR-005**: Vector search shall return results in < 100ms

### 2.2 Reliability

- **NFR-006**: System uptime shall be > 99%
- **NFR-007**: System shall gracefully handle API failures
- **NFR-008**: System shall provide meaningful error messages
- **NFR-009**: System shall retry failed operations (max 3 attempts)
- **NFR-010**: System shall log all errors with stack traces

### 2.3 Scalability

- **NFR-011**: System shall support horizontal scaling
- **NFR-012**: Database shall support 1M+ records
- **NFR-013**: Vector database shall support 100K+ documents
- **NFR-014**: Knowledge graph shall support 10K+ entities
- **NFR-015**: System shall use caching for frequently accessed data

### 2.4 Usability

- **NFR-016**: UI shall be responsive (mobile, tablet, desktop)
- **NFR-017**: UI shall provide real-time feedback
- **NFR-018**: Error messages shall be user-friendly
- **NFR-019**: System shall support keyboard shortcuts
- **NFR-020**: System shall maintain query history

### 2.5 Maintainability

- **NFR-021**: Code shall follow PEP 8 (Python) and ESLint (TypeScript)
- **NFR-022**: Code coverage shall be > 80%
- **NFR-023**: API shall be versioned
- **NFR-024**: System shall have comprehensive logging
- **NFR-025**: Documentation shall be up-to-date

---

## 3. System Architecture

### 3.1 Architecture Pattern

- **Pattern**: Microservices-inspired modular architecture
- **Communication**: REST API (synchronous)
- **Data Flow**: Request → Validation → Intent → Execution → Response

### 3.2 Component Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend Layer                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  React UI    │  │ Voice Input  │  │ Visualization│  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                      API Gateway                         │
│                   Flask REST API                         │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Validation  │  │    Intent    │  │    Query     │
│    Agent     │  │    Agent     │  │   Executor   │
└──────────────┘  └──────────────┘  └──────────────┘
                        │                   │
        ┌───────────────┼───────────────────┤
        ▼               ▼                   ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Gemini     │  │ Sentence-    │  │   spaCy      │
│     LLM      │  │    BERT      │  │     NER      │
└──────────────┘  └──────────────┘  └──────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│    MySQL     │  │    Qdrant    │  │  Knowledge   │
│   Database   │  │  Vector DB   │  │    Graph     │
└──────────────┘  └──────────────┘  └──────────────┘
```

### 3.3 Data Flow

```
User Query
    │
    ├─→ Validation Agent
    │       ├─→ Linguistic Check
    │       ├─→ Logical Check
    │       └─→ Safety Check
    │
    ├─→ Intent Agent
    │       ├─→ Preprocessing
    │       ├─→ Embedding Generation
    │       ├─→ Similarity Retrieval
    │       ├─→ Entity Extraction
    │       ├─→ Intent Classification
    │       ├─→ LLM Mapping (SQL Generation)
    │       └─→ Schema Validation
    │
    └─→ Query Executor
            ├─→ SQL Validation
            ├─→ SQL Execution (MySQL)
            ├─→ Vector Search (Qdrant)
            ├─→ Knowledge Graph Building
            └─→ Result Merging
                    │
                    └─→ Response to User
```

---

## 4. Technology Stack Details

### 4.1 Backend Technologies

| Component     | Technology        | Version | Purpose              |
| ------------- | ----------------- | ------- | -------------------- |
| Runtime       | Python            | 3.8+    | Core language        |
| Web Framework | Flask             | 3.0+    | REST API             |
| WSGI Server   | Werkzeug          | 3.0+    | Development server   |
| LLM           | Google Gemini Pro | 1.5     | Intent understanding |
| Embeddings    | Sentence-BERT     | 2.2+    | Text vectorization   |
| NLP           | spaCy             | 3.7+    | Entity extraction    |
| Vector Search | FAISS             | 1.7+    | Similarity search    |
| Vector DB     | Qdrant            | 1.7+    | Document storage     |
| Database      | MySQL             | 8.0+    | Structured data      |
| ORM           | PyMySQL           | 1.1+    | Database driver      |
| Validation    | Pydantic          | 2.5+    | Schema validation    |
| SQL Parsing   | sqlparse          | 0.4+    | SQL validation       |
| Voice (ASR)   | Whisper           | 1.0+    | Speech recognition   |
| Voice (TTS)   | gTTS              | 2.5+    | Text-to-speech       |
| Metrics       | Prometheus Client | 0.19+   | Monitoring           |
| HTTP          | Requests          | 2.31+   | API calls            |

### 4.2 Frontend Technologies

| Component     | Technology   | Version | Purpose             |
| ------------- | ------------ | ------- | ------------------- |
| Framework     | React        | 18.3+   | UI framework        |
| Language      | TypeScript   | 5.8+    | Type safety         |
| Build Tool    | Vite         | 5.4+    | Build & dev server  |
| UI Library    | shadcn/ui    | Latest  | Components          |
| Primitives    | Radix UI     | Latest  | Headless components |
| Styling       | Tailwind CSS | 3.4+    | Utility CSS         |
| Icons         | Lucide React | 0.462+  | Icon library        |
| Notifications | Sonner       | 1.7+    | Toast messages      |
| Routing       | React Router | 6.30+   | Client routing      |
| State         | React Hooks  | 18.3+   | State management    |

### 4.3 Development Tools

| Tool     | Purpose                 |
| -------- | ----------------------- |
| Git      | Version control         |
| pip      | Python package manager  |
| npm      | Node.js package manager |
| Docker   | Containerization        |
| pytest   | Python testing          |
| ESLint   | JavaScript linting      |
| Prettier | Code formatting         |

---

## 5. Database Schema

### 5.1 MySQL Tables

#### query_logs

```sql
CREATE TABLE query_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    query_text TEXT NOT NULL,
    query_type VARCHAR(50) NOT NULL,
    execution_time_ms FLOAT NOT NULL,
    status VARCHAR(50) NOT NULL,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_query_type (query_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);
```

#### query_metrics

```sql
CREATE TABLE query_metrics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    metric_value FLOAT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    labels JSON,
    INDEX idx_metric_name (metric_name),
    INDEX idx_timestamp (timestamp)
);
```

#### kg_entities

```sql
CREATE TABLE kg_entities (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    entity_text VARCHAR(255) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    source_query_id VARCHAR(255),
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity_text (entity_text),
    INDEX idx_entity_type (entity_type)
);
```

#### kg_relationships

```sql
CREATE TABLE kg_relationships (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    from_entity_id BIGINT NOT NULL,
    to_entity_id BIGINT NOT NULL,
    relationship_type VARCHAR(100) NOT NULL,
    confidence FLOAT DEFAULT 1.0,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (from_entity_id) REFERENCES kg_entities(id),
    FOREIGN KEY (to_entity_id) REFERENCES kg_entities(id),
    INDEX idx_from_entity (from_entity_id),
    INDEX idx_to_entity (to_entity_id),
    INDEX idx_relationship_type (relationship_type)
);
```

### 5.2 Qdrant Collections

#### intelliquery_docs

```json
{
  "collection_name": "intelliquery_docs",
  "vector_size": 384,
  "distance": "Cosine",
  "payload_schema": {
    "document_id": "string",
    "title": "string",
    "content": "text",
    "category": "string",
    "created_at": "datetime",
    "metadata": "json"
  }
}
```

---

## 6. API Specifications

### 6.1 REST API Endpoints

#### POST /api/query

**Description**: Process natural language query

**Request:**

```json
{
  "query": "string (required)",
  "include_similar_documents": "boolean (optional, default: true)"
}
```

**Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "intent_analysis": {
      "type": "string",
      "entities": {}
    },
    "generated_sql": "string",
    "sql_results": [],
    "similar_documents": [],
    "entities": [],
    "relationships": []
  },
  "execution_time": "float",
  "query_type": "string",
  "timestamp": "string (ISO 8601)"
}
```

**Response (400 Bad Request):**

```json
{
  "success": false,
  "status": "invalid_query",
  "error": "string",
  "validation": {
    "is_coherent": "boolean",
    "is_valid": "boolean",
    "issues": ["string"],
    "suggested_rewrite": "string"
  }
}
```

### 6.2 Rate Limits

- **Requests per minute**: 60
- **Concurrent connections**: 50
- **Max query length**: 500 characters
- **Max response size**: 10MB

---

## 7. Security Specifications

### 7.1 SQL Injection Prevention

- Parameterized queries only
- SQL parsing and validation
- Whitelist of allowed SQL keywords
- Blacklist of dangerous operations

### 7.2 Access Control

- Read-only database user
- No DELETE, UPDATE, INSERT, DROP operations
- Schema-level permissions
- Query logging for audit

### 7.3 Data Protection

- No sensitive data in logs
- Encrypted API keys in environment
- HTTPS in production (recommended)
- CORS configuration

---

## 8. Performance Specifications

### 8.1 Response Time Targets

| Operation      | Target | P95   | P99    |
| -------------- | ------ | ----- | ------ |
| Simple Query   | 200ms  | 400ms | 600ms  |
| Complex Query  | 300ms  | 500ms | 750ms  |
| Voice Query    | 500ms  | 800ms | 1000ms |
| Graph Building | 100ms  | 200ms | 300ms  |
| Vector Search  | 50ms   | 100ms | 150ms  |

### 8.2 Throughput Targets

- **Queries per second**: 20+
- **Concurrent users**: 50+
- **Database connections**: 10-20 pooled
- **Cache hit rate**: 70%+

### 8.3 Resource Usage

- **CPU**: < 50% average
- **Memory**: < 2GB average
- **Disk I/O**: < 100 MB/s
- **Network**: < 10 Mbps

---

## 9. Testing Specifications

### 9.1 Test Coverage Requirements

- **Unit Tests**: 80%+ coverage
- **Integration Tests**: Critical paths
- **End-to-End Tests**: User workflows
- **Performance Tests**: Load testing

### 9.2 Test Cases

#### Intent Classification

- ✓ Read queries
- ✓ Compare queries
- ✓ Summarize queries
- ✓ Analyze queries
- ✓ Edge cases (empty, gibberish)

#### SQL Generation

- ✓ Simple SELECT
- ✓ Multi-table JOIN
- ✓ Aggregation (SUM, AVG, COUNT)
- ✓ Date filtering
- ✓ Complex WHERE clauses

#### Validation

- ✓ Valid queries pass
- ✓ Invalid queries rejected
- ✓ Dangerous queries blocked
- ✓ Suggestions provided

---

## 10. Deployment Specifications

### 10.1 Production Environment

- **OS**: Ubuntu 22.04 LTS or similar
- **Python**: 3.8+ with virtual environment
- **Node.js**: 16+ LTS
- **MySQL**: 8.0+ with InnoDB
- **Qdrant**: Docker container
- **Web Server**: Nginx (reverse proxy)
- **Process Manager**: systemd or PM2

### 10.2 Scaling Strategy

- **Horizontal**: Multiple backend instances behind load balancer
- **Vertical**: Increase CPU/RAM for single instance
- **Database**: Read replicas for MySQL
- **Caching**: Redis for query results

---

## 11. Monitoring & Logging

### 11.1 Metrics Collected

- Query response time (avg, p95, p99)
- Query success/failure rate
- Phase-wise timing (intent, SQL, vector, graph)
- API endpoint usage
- Error rates by type
- Resource usage (CPU, memory, disk)

### 11.2 Logging Levels

- **DEBUG**: Detailed execution flow
- **INFO**: Normal operations
- **WARNING**: Recoverable issues
- **ERROR**: Failures requiring attention
- **CRITICAL**: System-level failures

### 11.3 Log Format

```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

---

## 12. Compliance & Standards

### 12.1 Code Standards

- **Python**: PEP 8
- **TypeScript**: ESLint + Prettier
- **SQL**: Standard SQL (ANSI)
- **API**: REST best practices

### 12.2 Documentation Standards

- **Code**: Docstrings for all functions
- **API**: OpenAPI/Swagger spec
- **Architecture**: Diagrams and descriptions
- **User**: Guides and examples

---

**Document Version**: 1.0  
**Last Updated**: February 1, 2026  
**Approved By**: [Your Name]
