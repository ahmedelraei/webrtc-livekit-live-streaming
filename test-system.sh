#!/bin/bash

# LiveKit Scalable Streaming - System Test Script

echo "🧪 Testing LiveKit Scalable Streaming System"
echo "============================================="
echo ""

BASE_URL="http://localhost:3001"

# Test 1: Backend Health Check
echo "Test 1: Backend Health Check"
HEALTH=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/health)
if [ "$HEALTH" = "200" ]; then
    echo "✅ Backend is healthy"
else
    echo "❌ Backend health check failed (HTTP $HEALTH)"
    exit 1
fi
echo ""

# Test 2: Get Statistics
echo "Test 2: Get System Statistics"
STATS=$(curl -s $BASE_URL/api/stats/)
if echo "$STATS" | grep -q "total_rooms"; then
    echo "✅ Statistics API working"
    echo "$STATS" | python3 -m json.tool
else
    echo "❌ Statistics API failed"
    exit 1
fi
echo ""

# Test 3: Create Room
echo "Test 3: Create Test Room"
ROOM_NAME="test-room-$(date +%s)"
CREATE_RESPONSE=$(curl -s -X POST $BASE_URL/api/rooms/ \
    -H "Content-Type: application/json" \
    -d "{\"room_name\":\"$ROOM_NAME\",\"host_identity\":\"test-host\"}")

if echo "$CREATE_RESPONSE" | grep -q "room_name"; then
    echo "✅ Room created successfully: $ROOM_NAME"
    echo "$CREATE_RESPONSE" | python3 -m json.tool
else
    echo "❌ Room creation failed"
    echo "$CREATE_RESPONSE"
    exit 1
fi
echo ""

# Test 4: Get Room
echo "Test 4: Get Room Details"
GET_ROOM=$(curl -s $BASE_URL/api/rooms/$ROOM_NAME)
if echo "$GET_ROOM" | grep -q "$ROOM_NAME"; then
    echo "✅ Room retrieval successful"
else
    echo "❌ Room retrieval failed"
    exit 1
fi
echo ""

# Test 5: Generate Host Token
echo "Test 5: Generate Host Token"
HOST_TOKEN=$(curl -s -X POST $BASE_URL/api/rooms/token \
    -H "Content-Type: application/json" \
    -d "{\"room_name\":\"$ROOM_NAME\",\"participant_identity\":\"host-1\",\"participant_type\":\"host\"}")

if echo "$HOST_TOKEN" | grep -q "token"; then
    echo "✅ Host token generated"
else
    echo "❌ Host token generation failed"
    exit 1
fi
echo ""

# Test 6: Generate Viewer Token
echo "Test 6: Generate Viewer Token"
VIEWER_TOKEN=$(curl -s -X POST $BASE_URL/api/rooms/token \
    -H "Content-Type: application/json" \
    -d "{\"room_name\":\"$ROOM_NAME\",\"participant_identity\":\"viewer-1\",\"participant_type\":\"viewer\"}")

if echo "$VIEWER_TOKEN" | grep -q "token"; then
    echo "✅ Viewer token generated"
else
    echo "❌ Viewer token generation failed"
    exit 1
fi
echo ""

# Test 7: Check Replication Status
echo "Test 7: Check Track Replication Status"
REPLICATION=$(curl -s $BASE_URL/api/rooms/$ROOM_NAME/replication-status)
echo "$REPLICATION" | python3 -m json.tool
echo ""

# Test 8: Get Updated Statistics
echo "Test 8: Get Updated Statistics (After Room Creation)"
UPDATED_STATS=$(curl -s $BASE_URL/api/stats/)
echo "$UPDATED_STATS" | python3 -m json.tool
echo ""

# Test 9: Delete Room
echo "Test 9: Delete Test Room"
DELETE_RESPONSE=$(curl -s -X DELETE $BASE_URL/api/rooms/$ROOM_NAME)
if echo "$DELETE_RESPONSE" | grep -q "success"; then
    echo "✅ Room deleted successfully"
else
    echo "❌ Room deletion failed"
    exit 1
fi
echo ""

# Test 10: Check LiveKit Pods
echo "Test 10: Check LiveKit Pods"
PODS=("7880" "7890" "7900")
for PORT in "${PODS[@]}"; do
    POD_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/)
    if [ "$POD_STATUS" = "200" ] || [ "$POD_STATUS" = "404" ]; then
        echo "✅ Pod on port $PORT is reachable"
    else
        echo "⚠️  Pod on port $PORT returned HTTP $POD_STATUS"
    fi
done
echo ""

echo "============================================="
echo "✨ All tests completed successfully!"
echo "============================================="
echo ""
echo "System is ready for use! 🎉"
echo ""
echo "Next steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Create a room as host"
echo "3. Join the room as viewer (in another browser/tab)"
echo "4. View statistics at http://localhost:3000/stats"

