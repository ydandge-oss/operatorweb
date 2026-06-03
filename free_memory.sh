#!/bin/bash
# Free up system memory before running backend

echo "Current memory usage:"
free -h

echo ""
echo "Clearing system caches..."
sudo sync
sudo sh -c 'echo 3 > /proc/sys/vm/drop_caches'

echo ""
echo "Memory after cleanup:"
free -h

echo ""
echo "Ready to start backend with more available memory!"
