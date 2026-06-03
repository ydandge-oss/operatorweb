# OperatorWeb Testing Guide

## Quick Start

### Terminal 1 - Start Backend
```bash
cd /home/ydandge/operatorweb
source venv/bin/activate
python src/backend/app.py
```
Backend runs on: http://localhost:5000

### Terminal 2 - Start Frontend
```bash
cd /home/ydandge/operatorweb/frontend
npm run dev
```
Frontend runs on: http://localhost:5173

### Terminal 3 - Run Tests (Optional)
```bash
cd /home/ydandge/operatorweb
./test-cleanup.sh
```

## Manual Testing Steps

### 1. Test File Upload

1. Open browser: http://localhost:5173
2. Upload a must-gather file:
   - Click "Upload Must-Gather" button
   - Or drag-and-drop a `.tar.gz` file
3. Wait for parsing to complete
4. Should redirect to dashboard automatically

### 2. Test Dashboard Analysis

On the dashboard you should see:
- **Stats Cards:**
  - Total Operators
  - Healthy Operators (green)
  - Failed Operators (red)
  - Problems Detected (yellow)

- **Operators List:**
  - Name, version, namespace
  - Status indicators (Succeeded/Failed/Pending)

- **Problems Section:**
  - Critical issues
  - Warnings
  - Info items

- **Recommendations:**
  - Suggested fixes
  - Priority levels

- **Dependency Graph:**
  - Visual representation of operator dependencies

- **Upgrade Check:**
  - Compatibility for target OpenShift versions

### 3. Test Cleanup Functionality ⭐ NEW!

**Method 1: UI Button**
1. On the dashboard, look for red "Delete Upload" button (top-right)
2. Click it
3. Confirm the deletion
4. Should redirect to home page
5. Verify files removed:
   ```bash
   ls -lh ~/operatorweb-uploads/
   ls -lh /tmp/operatorweb-uploads/
   ```

**Method 2: API Call**
```bash
# Get upload ID from dashboard URL: /dashboard/<upload_id>
# Then call:
curl -X DELETE http://localhost:5000/api/cleanup/<upload_id>

# Or clean all:
curl -X DELETE http://localhost:5000/api/cleanup-all
```

**Method 3: Automatic on Shutdown**
1. Upload a file
2. Stop backend (Ctrl+C in Terminal 1)
3. Files should be automatically cleaned
4. Verify:
   ```bash
   ls -lh ~/operatorweb-uploads/
   ```

## Monitoring Disk Space

### Before Upload
```bash
df -h /tmp
du -sh ~/operatorweb-uploads/
```

### During Upload
```bash
watch -n 1 'df -h /tmp'
```

### After Upload
```bash
df -h /tmp
du -sh ~/operatorweb-uploads/
ls -lh ~/operatorweb-uploads/
```

### After Cleanup
```bash
df -h /tmp
du -sh ~/operatorweb-uploads/
```

## Test Files

You have a must-gather file available:
```bash
~/log-bundle-20251031164210.tar.gz
```

You can also create test files:
```bash
# Small test file
tar -czf test-small.tar.gz /etc/hosts

# Use your existing must-gather
ls -lh ~/must-gather*.tar.gz
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/upload | Upload must-gather file |
| GET | /api/status/<id> | Get upload status |
| GET | /api/operators/<id> | List operators |
| GET | /api/problems/<id> | Get detected problems |
| GET | /api/recommendations/<id> | Get recommendations |
| GET | /api/dependencies/<id> | Get dependency graph |
| GET | /api/upgrade-check/<id>?target=4.18 | Check upgrade compatibility |
| **DELETE** | **/api/cleanup/<id>** | **Clean specific upload** |
| **DELETE** | **/api/cleanup-all** | **Clean all uploads** |

## Expected Behavior

### Successful Upload
1. File uploads (shows progress)
2. Status changes: `uploaded` → `parsing` → `parsed`
3. Dashboard shows data
4. Cleanup removes all files

### Cleanup Success
1. API returns: `{"success": true, "files_removed": [...]}`
2. Files deleted from both `~/operatorweb-uploads/` and `/tmp/operatorweb-uploads/`
3. In-memory data cleared
4. Upload ID no longer accessible

### Error Handling
- Large file > 5GB: Rejected with 413 error
- Invalid file type: Rejected with 400 error
- Parsing error: Status shows `error` with message
- Cleanup error: Returns error message but continues

## Troubleshooting

### Backend won't start
```bash
# Check if port 5000 is in use
lsof -i :5000

# Kill existing process
kill <PID>

# Restart
source venv/bin/activate
python src/backend/app.py
```

### Frontend won't start
```bash
# Check if port 5173 is in use
lsof -i :5173

# Reinstall dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### /tmp still full
```bash
# Manual cleanup
rm -rf /tmp/operatorweb-uploads/*

# Check what's using space
du -sh /tmp/* | sort -hr | head -10
```

### Files not cleaning up
```bash
# Check backend logs for errors
# Verify API is working:
curl http://localhost:5000/
curl -X DELETE http://localhost:5000/api/cleanup-all

# Check file permissions
ls -la ~/operatorweb-uploads/
```

## Success Criteria

✅ Backend starts without errors
✅ Frontend starts without errors
✅ Can upload must-gather file
✅ Parsing completes successfully
✅ Dashboard shows operators and analysis
✅ "Delete Upload" button appears and works
✅ Files removed from both upload directories
✅ /tmp space freed after cleanup
✅ App shutdown automatically cleans up files

## Notes

- **Upload location:** `~/operatorweb-uploads/` (NOT /tmp)
- **Legacy cleanup:** Also cleans `/tmp/operatorweb-uploads/` if exists
- **Automatic cleanup:** Runs on app shutdown (atexit)
- **File size limit:** 5GB maximum
- **Supported formats:** .tar.gz, .tar, .zip
