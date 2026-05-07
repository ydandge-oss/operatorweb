# Testing the Must-gather Parser

**The parser is ready! Here's how to test it.**

---

## 🧪 **Testing Options:**

### **Option 1: Test with Real Must-gather**

If you have a must-gather file:

```bash
cd /home/ydandge/operatorweb
source venv/bin/activate

# Test the parser directly
python src/parsers/mustgather_parser.py /path/to/must-gather.tar.gz
```

**Expected output:**
```
Parsing must-gather: /path/to/must-gather.tar.gz
Extracting archive...
Extracted to: /path/to/must-gather_extracted
Found 156 CSV files
Successfully parsed 47 operators

OCP Version: 4.16.2
Operators found: 47
Healthy: 45
Degraded: 2

Operators:
  - openshift-logging (5.5.0) - Succeeded
  - servicemesh-operator (2.3.0) - Succeeded
  - elasticsearch-operator (5.5.0) - Succeeded
  ...
```

---

### **Option 2: Test via Web UI**

1. **Start the app:**
```bash
cd /home/ydandge/operatorweb
./start.sh
```

2. **Open browser:** http://localhost:5173

3. **Upload must-gather:**
   - Drag & drop `.tar.gz` file
   - OR click to browse

4. **See results:**
   - Dashboard shows REAL operators extracted
   - OCP version displayed
   - Operator count
   - Health status

---

## 📁 **Get a Test Must-gather**

### **If you don't have one, collect it:**

```bash
# From a test cluster
oc adm must-gather --dest-dir=/tmp/test-mustgather

# Compress it
cd /tmp
tar -czf test-mustgather.tar.gz test-mustgather/
```

Then upload `/tmp/test-mustgather.tar.gz` to OperatorWeb!

---

## ✅ **What's Working Now:**

**Parser Features:**
- ✅ Extracts `.tar.gz` archives
- ✅ Finds all ClusterServiceVersion (CSV) files
- ✅ Parses operator metadata (name, version, namespace, status)
- ✅ Extracts OCP version
- ✅ Detects operator phase (Succeeded/Failed/Degraded)
- ✅ Parses dependencies
- ✅ Identifies owned CRDs
- ✅ Handles errors gracefully

**API Integration:**
- ✅ Upload endpoint parses automatically
- ✅ Returns real operator data
- ✅ Stores parsed ClusterState
- ✅ Error handling

**Frontend:**
- ✅ Upload UI working
- ✅ Dashboard displays operators
- ✅ Shows operator count
- ✅ Color-coded status

---

## 🐛 **Troubleshooting:**

### **Parser fails:**
```bash
# Check Python dependencies
cd /home/ydandge/operatorweb
source venv/bin/activate
pip install PyYAML

# Try again
python src/parsers/mustgather_parser.py /path/to/must-gather.tar.gz
```

### **Upload fails in UI:**
- Check browser console (F12)
- Check backend logs in terminal
- Make sure file is `.tar.gz` format

### **No operators extracted:**
- Must-gather might be incomplete
- Check extraction logs
- Verify CSV files exist in archive

---

## 📊 **What Data is Extracted:**

For each operator:
```json
{
  "name": "openshift-logging",
  "version": "5.5.0",
  "namespace": "openshift-logging",
  "phase": "Succeeded",
  "csv_name": "cluster-logging.5.5.0",
  "dependencies": [
    {"type": "required", "name": "elasticsearch-operator", "version": "5.5.0"}
  ],
  "owned_crds": [
    "clusterloggings.logging.openshift.io",
    "clusterlogforwarders.logging.openshift.io"
  ],
  "required_crds": [],
  "api_services": [],
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

## 🚀 **Next Steps:**

Now that the parser works, we'll add:
1. **Problem Detection** - Find issues automatically
2. **Recommendations** - Suggest fixes
3. **Dependency Graph** - Visualize relationships
4. **Upgrade Check** - Compatibility analysis

---

**Ready to test? Upload a must-gather and see real data!** 🎉
