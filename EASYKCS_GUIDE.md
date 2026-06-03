# EasyKCS - Red Hat KCS Article Generator

**Version:** 1.0.0  
**Author:** Yash Dandge  
**Purpose:** Quickly generate Red Hat Knowledge Centered Service (KCS) articles for OpenShift operator issues

---

## 🎯 What is EasyKCS?

EasyKCS is a command-line tool that automates the creation of Red Hat KCS articles for OpenShift operator issues. It:

- ✅ Generates properly formatted KCS articles following Red Hat standards
- ✅ Includes all required sections (Environment, Issue, Resolution, Root Cause, Diagnostic Steps)
- ✅ Provides predefined templates for common operator issues
- ✅ Integrates with OperatorWeb's operator database for accurate information
- ✅ Supports AI-assisted content generation (optional, via Ollama)
- ✅ Interactive mode for easy article creation

---

## 🚀 Quick Start

### Installation

EasyKCS is already installed in the OperatorWeb project:

```bash
cd /home/ydandge/operatorweb
./scripts/easykcs.py --interactive
```

### First KCS Article in 60 Seconds

```bash
# Interactive mode (easiest)
cd /home/ydandge/operatorweb
./scripts/easykcs.py -i

# Follow the prompts:
# - Operator name: nfd
# - Issue: pods in CrashLoopBackOff after upgrade
# - OCP version: 4.19
# - Select template: 1 (nfd-crashloop)
```

**Output:** A complete KCS article saved to `~/operatorweb/kcs_output/`

---

## 📚 Usage Modes

### 1. Interactive Mode (Recommended for Beginners)

```bash
./scripts/easykcs.py --interactive
# or
./scripts/easykcs.py -i
```

**What it does:**
- Asks for operator, issue, OCP version
- Optionally: pod name, namespace, error message
- Shows available templates
- Generates complete KCS article
- Saves to file automatically

**Example session:**
```
🚀 EasyKCS - Red Hat KCS Article Generator
======================================================================

Operator name (e.g., nfd, logging, odf): nfd
Issue description (e.g., pods in CrashLoopBackOff): pods in CrashLoopBackOff after upgrade
OCP version (e.g., 4.19): 4.19
Pod name (optional, press Enter to skip): nfd-master-64567865b9-7vd4d
Namespace (optional, press Enter to skip): openshift-nfd
Error message (optional, press Enter to skip): 

📋 Available templates:
  1. nfd-crashloop
  2. logging-crashloop
  3. servicemesh-degraded
  4. odf-not-ready
  5. None - generate from scratch

Select template (1-5): 1

⏳ Generating KCS article...
```

---

### 2. Template Mode (Quick Generation)

Use predefined templates for common issues:

```bash
# NFD CrashLoopBackOff after upgrade
./scripts/easykcs.py --template nfd-crashloop --ocp-version 4.19

# Logging operator issues
./scripts/easykcs.py --template logging-crashloop --ocp-version 4.18

# Service Mesh degraded
./scripts/easykcs.py --template servicemesh-degraded --ocp-version 4.17

# ODF StorageCluster not ready
./scripts/easykcs.py --template odf-not-ready --ocp-version 4.19
```

**Available Templates:**
- `nfd-crashloop` - NFD master pod CrashLoopBackOff issues
- `logging-crashloop` - Logging operator pod crashes
- `servicemesh-degraded` - Service Mesh degraded state
- `odf-not-ready` - ODF StorageCluster issues

---

### 3. Parameter Mode (Scripting/Automation)

Generate KCS from command-line parameters:

```bash
./scripts/easykcs.py \
  --operator nfd \
  --issue "pods in CrashLoopBackOff after upgrade" \
  --ocp-version 4.19 \
  --pod-name nfd-master-64567865b9-7vd4d \
  --namespace openshift-nfd \
  --error-message "Startup probe error: connection refused"
```

**Required parameters:**
- `--operator` - Operator name
- `--issue` - Issue description
- `--ocp-version` - OpenShift version

**Optional parameters:**
- `--pod-name` - Pod exhibiting the issue
- `--namespace` - Namespace
- `--error-message` - Error message from logs/events
- `--no-ai` - Disable AI assistance

---

### 4. Must-Gather Analysis Mode (Coming Soon)

Analyze must-gather and auto-generate KCS:

```bash
./scripts/easykcs.py --analyze /path/to/must-gather
```

**Status:** Feature in development

---

## 📋 KCS Article Structure

EasyKCS generates articles with the following sections:

### 1. Title
- Format: `{Operator} {issue} on OpenShift {version}`
- Example: `A nfd-master pod is in CrashLoopBackOff state post upgrade to RHOCP 4.19`

### 2. Header
- Solution status (Unverified/Verified)
- Last updated date
- Language

### 3. Environment
- OpenShift version
- Operator version (if known)
- Other relevant components

### 4. Issue
- Detailed problem description
- Sample pod status (if provided)
- Error messages (if provided)

### 5. Resolution
- Step-by-step instructions
- All commands in `Raw` code blocks
- Example YAML configurations
- Verification steps

### 6. Root Cause
- Technical explanation
- Why the issue occurs
- Version-specific behavior
- Bug/BZ references

### 7. Diagnostic Steps
- Commands to identify the issue
- Log analysis steps
- Event checking
- CR status inspection

### 8. Private Notes (Red Hat Internal)
- Internal discussion links
- Case numbers
- Bug numbers

---

## 🎨 Customization

### Adding New Templates

Edit `/home/ydandge/operatorweb/scripts/easykcs.py` and add to the `templates` dictionary:

```python
"my-template": {
    "title": "My custom issue on OCP {version}",
    "environment": ["RHOCP:", "{version}"],
    "issue_keywords": ["keyword1", "keyword2"],
    "root_cause_pattern": "description of root cause",
    "resolution_type": "CR modification"  # or "operator upgrade"
}
```

### Resolution Types

Two main patterns supported:

**1. CR Modification Pattern:**
- Backup CR
- Delete CR
- Edit YAML (remove fields)
- Reapply CR
- Delete CSV

**2. Operator Upgrade Pattern:**
- Check current version
- Update subscription
- Wait for upgrade
- Verify pods

---

## 🤖 AI Assistance (Optional)

EasyKCS can use Ollama/Granite for AI-assisted content generation:

### Setup Ollama (Optional)

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh

# Pull Granite model
ollama pull granite

# Start Ollama service
ollama serve
```

### Features with AI:
- ✅ Better KCS titles
- ✅ More detailed root cause explanations
- ✅ Enhanced diagnostic steps
- ✅ Context-aware resolutions

### Disable AI:

```bash
./scripts/easykcs.py --no-ai --operator logging --issue "issue" --ocp-version 4.19
```

---

## 📂 Output

### Default Output Directory

```
/home/ydandge/operatorweb/kcs_output/
├── kcs_nfd_20260526_153045.txt
├── kcs_logging_20260526_154523.txt
└── kcs_odf_20260526_160012.txt
```

### Filename Format

```
kcs_{operator}_{YYYYMMDD_HHMMSS}.txt
```

### File Content

Plain text file formatted for Red Hat KCS system. Can be:
- Copy/pasted directly into KCS editor
- Converted to HTML
- Used as template for manual editing

---

## 🔧 Integration with OperatorWeb

EasyKCS integrates with OperatorWeb's operator database:

### Automatic Data Enrichment

- **Operator namespaces**: Auto-detects correct namespace
- **CR types**: Knows Custom Resource types for each operator
- **Documentation links**: Pulls from operator catalog
- **Version compatibility**: Uses compatibility matrix data

### Data Sources

```
/home/ydandge/operatorweb/data/reference-data/
├── operator_catalog.json        # Operator metadata
├── compatibility_matrix.json    # Version compatibility
├── known_issues.json           # Common issues
└── upgrade_requirements.json   # Upgrade prerequisites
```

---

## 💡 Examples

### Example 1: NFD CrashLoopBackOff

```bash
./scripts/easykcs.py \
  --template nfd-crashloop \
  --ocp-version 4.19
```

**Output:** Complete KCS with:
- CR backup/edit/apply steps
- CSV deletion steps
- Probe error diagnostics
- Root cause explanation

---

### Example 2: Custom Logging Issue

```bash
./scripts/easykcs.py \
  --operator logging \
  --issue "collector pods stuck in ImagePullBackOff" \
  --ocp-version 4.18 \
  --namespace openshift-logging \
  --pod-name collector-zk4pm
```

**Output:** KCS article with:
- Image pull diagnostics
- Registry connectivity checks
- Pull secret verification
- Resolution steps

---

### Example 3: Interactive Mode

```bash
cd /home/ydandge/operatorweb
./scripts/easykcs.py -i
```

Follow the prompts to create a custom KCS.

---

## 🐛 Troubleshooting

### Issue: AI assistance not working

**Solution:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, start Ollama
ollama serve

# Or disable AI
./scripts/easykcs.py --no-ai -i
```

---

### Issue: Operator catalog not loading

**Solution:**
```bash
# Verify operator catalog exists
ls -la /home/ydandge/operatorweb/data/reference-data/operator_catalog.json

# Update operator catalog if needed
cd /home/ydandge/operatorweb
python3 scripts/update_operator_catalog.py
```

---

### Issue: Permission denied

**Solution:**
```bash
chmod +x /home/ydandge/operatorweb/scripts/easykcs.py
```

---

## 🚀 Advanced Usage

### Batch Generation

Generate multiple KCS articles:

```bash
#!/bin/bash
# generate_kcs_batch.sh

OPERATORS=("nfd" "logging" "servicemesh" "odf")
OCP_VERSION="4.19"

for op in "${OPERATORS[@]}"; do
  ./scripts/easykcs.py \
    --operator "$op" \
    --issue "pods in degraded state after upgrade" \
    --ocp-version "$OCP_VERSION"
done
```

---

### Custom Resolution Steps

Create custom resolution in Python:

```python
from easykcs import KCSGenerator

generator = KCSGenerator()

custom_steps = [
    "Backup the configuration",
    "Apply the patch",
    "Restart the operator",
    "Verify the fix"
]

kcs = generator.generate_kcs(
    operator="my-operator",
    issue="custom issue",
    ocp_version="4.19",
    resolution_steps=custom_steps
)

print(kcs)
```

---

## 📞 Support & Feedback

- **Creator:** Yash Dandge (OpenShift Support Engineer)
- **Project:** OperatorWeb
- **Location:** `/home/ydandge/operatorweb/scripts/easykcs.py`

---

## 🔮 Future Enhancements

Planned features:

- [ ] Must-gather automatic analysis
- [ ] KCS article validation
- [ ] Multi-language support
- [ ] Web UI for KCS generation
- [ ] Integration with Red Hat KCS system API
- [ ] AI-powered similar issue detection
- [ ] Automatic BZ/Jira linking
- [ ] Collaboration mode (multi-author)
- [ ] Version history tracking
- [ ] Export to PDF/HTML/Markdown

---

## 📝 Best Practices

1. **Always use templates** for known issue patterns
2. **Include pod names and namespaces** for specific issues
3. **Add error messages** from logs for better diagnostics
4. **Review generated content** before publishing
5. **Update templates** based on new patterns discovered
6. **Use AI assistance** for complex or novel issues
7. **Save all generated KCS** for future reference
8. **Test resolution steps** before publishing as "Verified"

---

**Happy KCS writing! 🚀**

_Generate accurate KCS articles in seconds, not hours._
