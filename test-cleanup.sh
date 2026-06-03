#!/bin/bash
# Test script for OperatorWeb cleanup functionality

echo "========================================="
echo "OperatorWeb Cleanup Test"
echo "========================================="
echo ""

# Check backend is running
echo "1. Checking if backend is running..."
if curl -s http://localhost:5000/ > /dev/null 2>&1; then
    echo "   ✓ Backend is running"
else
    echo "   ✗ Backend not running. Start it with:"
    echo "     cd /home/ydandge/operatorweb"
    echo "     source venv/bin/activate"
    echo "     python src/backend/app.py"
    exit 1
fi

echo ""
echo "2. Checking disk usage BEFORE upload..."
echo "   /tmp usage:"
df -h /tmp | tail -1
echo "   ~/operatorweb-uploads size:"
du -sh ~/operatorweb-uploads/ 2>/dev/null || echo "   (empty)"

echo ""
echo "3. Testing cleanup API..."
# Test cleanup-all endpoint
RESPONSE=$(curl -s -X DELETE http://localhost:5000/api/cleanup-all)
echo "   Response: $RESPONSE"

echo ""
echo "4. Checking disk usage AFTER cleanup..."
echo "   /tmp usage:"
df -h /tmp | tail -1
echo "   ~/operatorweb-uploads size:"
du -sh ~/operatorweb-uploads/ 2>/dev/null || echo "   (empty)"

echo ""
echo "========================================="
echo "Test complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Open http://localhost:5173 in your browser"
echo "2. Upload a must-gather file"
echo "3. View the analysis"
echo "4. Click 'Delete Upload' button to test cleanup"
