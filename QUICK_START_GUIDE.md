# IntelliQuery - Quick Start Guide

## For Project Evaluators & Reviewers

This guide helps you quickly set up and test the IntelliQuery system for evaluation purposes.

---

## Prerequisites Check

Before starting, ensure you have:

- [ ] Python 3.8+ installed (`python --version`)
- [ ] Node.js 16+ installed (`node --version`)
- [ ] MySQL 8.0+ installed and running
- [ ] Docker installed (for Qdrant)
- [ ] Internet connection (for API calls)

---

## Quick Setup (15 minutes)

### 1. Database Setup (5 minutes)

```bash
# Start MySQL
sudo systemctl start mysql

# Create database
mysql -u root -p << EOF
CREATE DATABASE intelliquery;
CREATE USER 'intelliquery'@'localhost' IDENTIFIED BY 'intelliquery123';
GRANT ALL PRIVILEGES ON intelliquery.* TO 'intelliquery'@'localhost';
FLUSH PRIVILEGES;
EOF

# Initialize schema
cd BE_Project/backend
mysql -u intelliquery -p intelliquery < services/database/schema.sql
```

### 2. Start Qdrant (2 minutes)

```bash
# Pull and run Qdrant
docker pull qdrant/qdrant
docker run -d -p 6333:6333 -p 6334:6334 --name qdrant qdrant/qdrant
```

### 3. Backend Setup (5 minutes)

```bash
cd BE_Project/backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# OR .venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Create .env file
cat > .env << EOF
GEMINI_API_KEY=your_api_key_here
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=intelliquery
MYSQL_PASSWORD=intelliquery123
MYSQL_DATABASE=intelliquery
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=intelliquery_docs
EMBEDDING_MODEL=all-MiniLM-L6-v2
SPACY_MODEL=en_core_web_sm
FAISS_INDEX_PATH=data/faiss_index/index.faiss
WORKSPACE_CATALOG_PATH=services/intent_agent/config/workspace_catalog.json
PORT=5000
DEBUG=False
EOF

# Edit .env and add your Gemini API key
nano .env  # or vim, code, etc.
```

**Get Gemini API Key**: https://makersuite.google.com/app/apikey

### 4. Frontend Setup (3 minutes)

```bash
cd ../../intelliquery

# Install dependencies
npm install

# Create .env
echo "VITE_API_URL=http://localhost:5000" > .env
```

---

## Running the System

### Terminal 1 - Backend

```bash
cd BE_Project/backend
source .venv/bin/activate
python app.py
```

**Expected Output:**

```
INFO - All services initialized successfully
INFO - Knowledge Graph initialized successfully
INFO - Starting IntelliQuery API on port 5000
 * Running on http://0.0.0.0:5000
```

### Terminal 2 - Frontend

```bash
cd intelliquery
npm run dev
```

**Expected Output:**

```
VITE v5.4.21  ready in 500 ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

---

## Testing the System

### 1. Open Browser

Navigate to: http://localhost:5173

### 2. Test Queries

Try these sample queries in order:

#### Basic Query

```
Show me all customers
```

**Expected**: SQL query generated, table results displayed

#### Aggregation Query

```
What's the total sales amount?
```

**Expected**: SUM query, single result

#### Date-based Query

```
Show sales from last month
```

**Expected**: Date filtering, filtered results

#### Location Query

```
Find all orders from Mumbai
```

**Expected**: WHERE clause with location, results + knowledge graph

#### Comparison Query

```
Compare revenue between January and February
```

**Expected**: GROUP BY query, comparative results

### 3. Test Voice (Optional)

1. Click microphone icon
2. Say: "Show me all products"
3. Wait for transcription
4. Submit query

### 4. Check Knowledge Graph

After running queries, click the "Graph" tab to see:

- Extracted entities (locations, products, customers)
- Relationships between entities
- Interactive visualization

### 5. View Metrics

Check the metrics strip at the top:

- Response time (should be < 500ms)
- Query type
- Success status

---

## API Testing (Alternative)

If you prefer command-line testing:

```bash
# Test query endpoint
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all sales",
    "include_similar_documents": true
  }'

# Test health check
curl http://localhost:5000/api/health

# Test metrics
curl http://localhost:5000/api/metrics

# Test knowledge graph
curl http://localhost:5000/api/graph?limit=20
```

---

## Verification Checklist

After testing, verify:

- [ ] Backend server started without errors
- [ ] Frontend loads successfully
- [ ] Queries return SQL results
- [ ] Intent is correctly detected
- [ ] Knowledge graph is populated
- [ ] Response time < 500ms
- [ ] Error handling works (try "asdfghjkl")
- [ ] Validation works (try "DELETE FROM users")

---

## Common Issues & Solutions

### Issue: "Gemini API Error"

**Solution**: Check your API key in `.env` file and verify quota

### Issue: "MySQL Connection Failed"

**Solution**:

```bash
sudo systemctl status mysql
mysql -u intelliquery -p  # Test connection
```

### Issue: "Qdrant Connection Failed"

**Solution**:

```bash
docker ps  # Check if running
docker start qdrant  # If stopped
```

### Issue: "spaCy Model Not Found"

**Solution**:

```bash
python -m spacy download en_core_web_sm
```

### Issue: "CORS Error in Browser"

**Solution**: Check `VITE_API_URL` in `intelliquery/.env`

---

## Sample Data (Optional)

To populate with sample data for better demonstration:

```sql
-- Connect to MySQL
mysql -u intelliquery -p intelliquery

-- Insert sample data
INSERT INTO customers (name, email, city) VALUES
('Amit Sharma', 'amit@example.com', 'Mumbai'),
('Priya Patel', 'priya@example.com', 'Delhi'),
('Rahul Kumar', 'rahul@example.com', 'Bangalore');

INSERT INTO products (name, category, price) VALUES
('Laptop', 'Electronics', 50000),
('Phone', 'Electronics', 30000),
('Desk', 'Furniture', 15000);

INSERT INTO sales (customer_id, product_id, amount, date, location) VALUES
(1, 1, 50000, '2024-01-15', 'Mumbai'),
(2, 2, 30000, '2024-01-20', 'Delhi'),
(3, 3, 15000, '2024-02-10', 'Bangalore');
```

---

## Stopping the System

```bash
# Stop frontend (Ctrl+C in terminal)

# Stop backend (Ctrl+C in terminal)

# Stop Qdrant
docker stop qdrant

# Stop MySQL (optional)
sudo systemctl stop mysql
```

---

## Demo Script for Presentation

### 1. Introduction (2 min)

- Show the UI
- Explain the problem being solved
- Highlight key features

### 2. Basic Query Demo (3 min)

- Type: "Show me all customers from Mumbai"
- Explain intent detection
- Show SQL generation
- Display results

### 3. Advanced Query Demo (3 min)

- Type: "Compare sales between January and February"
- Show aggregation
- Explain multi-table joins
- Display comparative results

### 4. Knowledge Graph Demo (2 min)

- Show the graph tab
- Explain entity extraction
- Demonstrate relationship visualization
- Highlight automatic construction

### 5. Voice Demo (2 min)

- Use voice input
- Show transcription
- Execute query
- Play TTS response

### 6. Validation Demo (2 min)

- Try invalid query: "asdfghjkl"
- Show error handling
- Try dangerous query: "DELETE FROM users"
- Show security validation

### 7. Metrics & Performance (1 min)

- Show response times
- Explain phase breakdown
- Demonstrate real-time monitoring

---

## Evaluation Criteria Coverage

| Criteria               | Demonstration                              |
| ---------------------- | ------------------------------------------ |
| Problem Understanding  | Natural language query processing          |
| Technical Complexity   | Multi-agent architecture, LLM integration  |
| Innovation             | Hybrid SQL+Vector search, Knowledge graphs |
| Implementation Quality | Clean code, error handling, validation     |
| Performance            | Sub-500ms response time                    |
| User Interface         | Modern React UI, voice support             |
| Documentation          | Comprehensive docs, API reference          |
| Testing                | Validation tests, error cases              |
| Scalability            | Connection pooling, caching                |
| Security               | SQL injection prevention, read-only        |

---

## Contact for Issues

If you encounter any issues during evaluation:

1. Check the troubleshooting section above
2. Review logs in terminal output
3. Check `PROJECT_DOCUMENTATION.md` for detailed info
4. Contact: [Your Email/Phone]

---

**Estimated Setup Time**: 15 minutes  
**Estimated Demo Time**: 15 minutes  
**Recommended Test Queries**: 10-15 queries

**Good luck with your evaluation! 🚀**
