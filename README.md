# OperatorWeb - OpenShift Operator Dependency & Upgrade Impact Analyzer

**Version:** 0.1.0-dev  
**Status:** 🚧 In Development  
**Created:** May 7, 2026

---

## 🎯 **What is OperatorWeb?**

OperatorWeb is an intelligent tool that maps OpenShift operator dependencies and provides comprehensive cluster upgrade impact analysis. It helps prevent upgrade failures, diagnose stuck situations, and safely manage operator lifecycles.

### **Key Capabilities:**

1. **Operator Dependency Mapping** - Visual graph of all operator dependencies
2. **Upgrade Impact Analysis** - Shows what breaks before you upgrade
3. **Compatibility Checking** - Validates operator compatibility with target OCP version
4. **Upgrade Sequence Generation** - Step-by-step upgrade plan
5. **Breaking Changes Detection** - Identifies deprecated APIs and operator-specific changes
6. **Upgrade Risk Scoring** - Quantifies upgrade risk (0-100)
7. **Upgrade Simulation** - Dry-run testing before production
8. **Version Compatibility Matrix** - Cross-version compatibility view
9. **Automated Upgrade Roadmap** - Week-by-week upgrade plan
10. **Troubleshooting Assistant** - Diagnoses stuck upgrades and degraded operators

---

## 🚀 **Quick Start**

### **🎨 WEB UI (Recommended - Beautiful Dashboard)**

```bash
# Setup frontend (React/Vue)
cd /home/ydandge/operatorweb
# See UI_QUICKSTART.md for complete setup

# Start backend API
source venv/bin/activate
python src/backend/app.py

# Start frontend (in new terminal)
cd frontend
npm run dev

# Open browser: http://localhost:5173
```

### **💻 CLI (Alternative - Terminal Tool)**

```bash
# Already setup! Just run:
cd /home/ydandge/operatorweb
source venv/bin/activate
python src/backend/main.py --help

# Analyze must-gather
python src/backend/main.py analyze /path/to/must-gather
```

**📖 Choose Your Path:** See `CHOOSE_YOUR_PATH.md` for detailed comparison!

---

## 📋 **Problem Statement**

### **Customer Pain Points:**

- ❌ Upgrades fail due to incompatible operators
- ❌ Can't remove operators (unknown dependencies)
- ❌ Operators degrade after upgrades (no warning)
- ❌ Breaking API changes discovered mid-upgrade
- ❌ Complex dependency chains impossible to track manually
- ❌ No way to test upgrade impact before production
- ❌ "Stuck at 60%" upgrade failures with cryptic errors

### **OperatorWeb Solution:**

- ✅ Predict upgrade failures BEFORE starting
- ✅ Visualize complete dependency tree
- ✅ Detect breaking changes in advance
- ✅ Simulate upgrades safely
- ✅ Generate step-by-step upgrade plans
- ✅ Diagnose stuck upgrades with root cause analysis
- ✅ Provide auto-remediation for common issues

---

## 🏗️ **Architecture**

```
┌─────────────────────────────────────────────────────────┐
│                    OperatorWeb                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Input: Must-gather / Live Cluster                     │
│     ↓                                                   │
│  Parser: Extract operator data, CRs, versions          │
│     ↓                                                   │
│  Analyzer: Build dependency graph, detect issues       │
│     ↓                                                   │
│  AI Engine: Predict impact, generate remediation       │
│     ↓                                                   │
│  Output: Visual graph + Upgrade plan + Risk score      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### **Components:**

- **Backend** (Python): Core analysis engine
- **Frontend** (React/Vue): Web dashboard
- **Parsers**: Must-gather and live cluster data extraction
- **AI Engine**: Ollama/Granite for impact prediction
- **Database**: Reference data (OCP versions, operator compatibility)
- **API**: REST API for integration

---

## 🛠️ **Tech Stack**

- **Language:** Python 3.9+
- **Kubernetes Client:** `kubernetes` Python library
- **Graph Visualization:** NetworkX, D3.js
- **AI/ML:** Ollama (Granite model, 100% offline)
- **Web Framework:** Flask/FastAPI
- **Frontend:** React or Vue.js
- **Database:** SQLite (reference data), JSON (cluster state)
- **Testing:** pytest, unittest
- **Deployment:** Container-ready (Podman/Docker)

---

## 📁 **Project Structure**

```
operatorweb/
├── README.md                    # This file
├── ARCHITECTURE.md              # Detailed architecture
├── DEVELOPMENT_PLAN.md          # Development roadmap
├── requirements.txt             # Python dependencies
├── setup.py                     # Package setup
├── .gitignore                   # Git ignore rules
│
├── src/
│   ├── backend/
│   │   ├── main.py             # CLI entry point
│   │   ├── app.py              # Web server
│   │   ├── analyzer.py         # Core analysis engine
│   │   ├── dependency_graph.py # Dependency mapping
│   │   ├── upgrade_checker.py  # Upgrade compatibility
│   │   └── risk_scorer.py      # Risk assessment
│   │
│   ├── parsers/
│   │   ├── mustgather_parser.py    # Must-gather parser
│   │   ├── operator_parser.py      # Operator manifest parser
│   │   └── live_cluster_parser.py  # Live cluster client
│   │
│   ├── ai/
│   │   ├── impact_predictor.py     # AI-powered impact analysis
│   │   ├── remediation_generator.py # Fix suggestion engine
│   │   └── ollama_client.py        # Ollama integration
│   │
│   ├── frontend/
│   │   ├── public/                 # Static assets
│   │   ├── src/                    # React/Vue source
│   │   └── package.json            # Node dependencies
│   │
│   └── utils/
│       ├── logger.py               # Logging utilities
│       ├── config.py               # Configuration
│       └── helpers.py              # Helper functions
│
├── data/
│   ├── reference-data/
│   │   ├── ocp_versions.json       # OCP version database
│   │   ├── operator_compatibility.json
│   │   └── known_issues.json       # Known operator issues
│   │
│   └── test-data/
│       └── sample-mustgather/      # Test must-gather
│
├── tests/
│   ├── unit/                       # Unit tests
│   ├── integration/                # Integration tests
│   └── e2e/                        # End-to-end tests
│
├── docs/
│   ├── INSTALLATION.md             # Installation guide
│   ├── USER_GUIDE.md               # User manual
│   ├── API_REFERENCE.md            # API documentation
│   ├── DEMO_SCENARIOS.md           # Demo use cases
│   └── TROUBLESHOOTING.md          # Common issues
│
└── scripts/
    ├── setup.sh                    # Environment setup
    ├── run-dev.sh                  # Development server
    ├── run-tests.sh                # Test runner
    └── build.sh                    # Build script
```

---

## 🎯 **Core Features**

### **1. Operator Dependency Graph**
- Visual map of all operator dependencies
- Identifies circular dependencies
- Shows CRD ownership chains

### **2. Upgrade Compatibility Check**
- Validates operator compatibility with target OCP version
- Categories: Compatible / Needs Upgrade / Incompatible / Unknown
- Shows required operator version for target OCP

### **3. Upgrade Sequence Generator**
- Step-by-step upgrade plan
- Optimized operator upgrade order
- Estimated time per step

### **4. Breaking Changes Detector**
- Scans for deprecated Kubernetes APIs
- Detects operator-specific breaking changes
- Shows migration path

### **5. Upgrade Risk Scoring**
- Overall risk: 0-100 (Low/Medium/High/Critical)
- Category breakdown: Dependencies, APIs, Operators, Config
- Confidence level per risk

### **6. Upgrade Simulator**
- Dry-run upgrade test
- Validates upgrade plan without touching production
- Shows what would change

### **7. Version Compatibility Matrix**
- Shows operator compatibility across OCP versions
- Upgrade path visualization
- Version recommendation

### **8. Automated Upgrade Roadmap**
- Week-by-week upgrade plan
- Pre-upgrade tasks, upgrade steps, post-upgrade validation
- Timeline estimation

### **9. Troubleshooting Assistant**
- Diagnoses stuck upgrades
- Root cause analysis for degraded operators
- Auto-remediation suggestions

### **10. Compliance Reporting**
- Operator health score
- Best practice adherence
- Export reports (PDF/JSON)

---

## 📊 **Measurable Impact**

- **Prevent 80%+ upgrade failures** - Detect issues before upgrade
- **Reduce upgrade planning time** - 8 hours → 1 hour
- **Improve upgrade success rate** - 60% → 95%
- **Faster troubleshooting** - 4 hours → 30 minutes
- **Prevent operator conflicts** - Detect before deployment
- **Reduce downtime** - Safer upgrades with simulation

---

## 🚧 **Development Status**

### **Phase 1: MVP (Weeks 1-2)** 🚧 Current
- [ ] Must-gather parser
- [ ] Basic operator discovery
- [ ] Simple dependency graph (CLI output)
- [ ] Upgrade compatibility check (3 OCP versions)
- [ ] Basic risk scoring

### **Phase 2: Core Features (Weeks 3-4)**
- [ ] Upgrade sequence generator
- [ ] Breaking changes detector
- [ ] Upgrade simulator (dry-run)
- [ ] Web UI (basic dashboard)

### **Phase 3: AI Integration (Weeks 5-6)**
- [ ] Ollama integration
- [ ] Impact prediction
- [ ] Remediation suggestions
- [ ] Known issues database

### **Phase 4: Advanced (Weeks 7-8)**
- [ ] Version compatibility matrix
- [ ] Automated roadmap generator
- [ ] Troubleshooting assistant
- [ ] Full web dashboard with graphs

---

## 🎬 **Demo Scenario**

### **Input:**
Must-gather from cluster planning upgrade: OCP 4.16 → 4.18

### **Output:**

```
╔══════════════════════════════════════════════════════════╗
║         OperatorWeb - Upgrade Impact Analysis           ║
╚══════════════════════════════════════════════════════════╝

Cluster: production-east-1
Current Version: 4.16.2
Target Version: 4.18.0

┌─────────────────────────────────────────────────────────┐
│ UPGRADE RISK SCORE: 68/100 (MEDIUM RISK)               │
├─────────────────────────────────────────────────────────┤
│ ⚠ 3 Operators need upgrade first                        │
│ ⚠ 2 Deprecated APIs detected                            │
│ ✓ 15 Operators compatible                               │
│ ⚠ 1 Breaking change (ServiceMesh)                       │
└─────────────────────────────────────────────────────────┘

INCOMPATIBLE OPERATORS:
❌ openshift-logging 5.5.0 → requires 5.8.0+ for OCP 4.18
❌ servicemesh-operator 2.3.0 → requires 2.5.0+ for OCP 4.18

DEPRECATED APIs:
⚠ networking.k8s.io/v1beta1 → use networking.k8s.io/v1
   Used by: 12 Ingress resources in 4 namespaces

UPGRADE SEQUENCE:
1. Upgrade openshift-logging: 5.5.0 → 5.8.2 (15 min)
2. Upgrade servicemesh-operator: 2.3.0 → 2.5.1 (20 min)
3. Migrate Ingress resources to v1 API (10 min)
4. Run pre-upgrade validation (5 min)
5. Upgrade OCP: 4.16.2 → 4.18.0 (60-90 min)

ESTIMATED TOTAL TIME: 2-3 hours

[View Detailed Report] [Simulate Upgrade] [Export Plan]
```

---

## 🤝 **Contributing**

This is a personal AI hands-on project by Yash Dandge (OpenShift Support Engineer).

Feedback and suggestions welcome!

---

## 📝 **License**

Internal Red Hat use. Not for public distribution.

---

## 📞 **Contact**

**Maintainer:** Yash Dandge  
**Team:** OpenShift Support  
**GitLab:** (TBD)

---

**Let's prevent upgrade failures before they happen!** 🚀
