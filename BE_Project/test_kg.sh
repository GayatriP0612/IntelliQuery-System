#!/bin/bash
# Quick test script for Knowledge Graph implementation

echo "==================================="
echo "IntelliQuery Knowledge Graph Test"
echo "==================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if backend is running
echo "1. Checking if backend is running..."
if curl -s http://localhost:5000/api/health > /dev/null; then
    echo -e "${GREEN}✓ Backend is running${NC}"
else
    echo -e "${RED}✗ Backend is not running. Start it with: cd backend && python app.py${NC}"
    exit 1
fi

echo ""
echo "2. Testing /api/query endpoint with Knowledge Graph..."
RESPONSE=$(curl -s -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Show sales in Mumbai"}')

# Check if response contains entities
if echo "$RESPONSE" | grep -q "entities"; then
    echo -e "${GREEN}✓ Query endpoint returns entities${NC}"
    ENTITY_COUNT=$(echo "$RESPONSE" | jq -r '.data.entities | length' 2>/dev/null || echo "0")
    echo "  Found $ENTITY_COUNT entities"
else
    echo -e "${RED}✗ No entities in response${NC}"
fi

# Check if response contains relationships
if echo "$RESPONSE" | grep -q "relationships"; then
    echo -e "${GREEN}✓ Query endpoint returns relationships${NC}"
    REL_COUNT=$(echo "$RESPONSE" | jq -r '.data.relationships | length' 2>/dev/null || echo "0")
    echo "  Found $REL_COUNT relationships"
else
    echo -e "${RED}✗ No relationships in response${NC}"
fi

echo ""
echo "3. Testing /api/graph endpoint..."
GRAPH_RESPONSE=$(curl -s "http://localhost:5000/api/graph?limit=10")

if echo "$GRAPH_RESPONSE" | grep -q "nodes"; then
    echo -e "${GREEN}✓ Graph endpoint working${NC}"
    NODE_COUNT=$(echo "$GRAPH_RESPONSE" | jq -r '.graph.nodes | length' 2>/dev/null || echo "0")
    EDGE_COUNT=$(echo "$GRAPH_RESPONSE" | jq -r '.graph.edges | length' 2>/dev/null || echo "0")
    echo "  Graph has $NODE_COUNT nodes and $EDGE_COUNT edges"
else
    echo -e "${RED}✗ Graph endpoint failed${NC}"
fi

echo ""
echo "4. Testing /api/tts endpoint..."
TTS_RESPONSE=$(curl -s -X POST http://localhost:5000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello from IntelliQuery"}')

if echo "$TTS_RESPONSE" | grep -q "audio"; then
    echo -e "${GREEN}✓ TTS endpoint working${NC}"
else
    echo -e "${RED}✗ TTS endpoint failed${NC}"
fi

echo ""
echo "5. Checking database tables..."
mysql -u intelliuser -p$(grep MYSQL_PASSWORD ../backend/.env | cut -d'=' -f2) intelliquery_db \
  -e "SELECT COUNT(*) as entity_count FROM kg_entities; SELECT COUNT(*) as rel_count FROM kg_relationships;" 2>/dev/null

echo ""
echo "==================================="
echo "Test Complete!"
echo "==================================="
