# OperatorWeb - Quick Start Guide

**Welcome to OperatorWeb!** 🚀

---

## 📁 **What Was Created**

```
/home/ydandge/operatorweb/
├── README.md                    # Project overview
├── ARCHITECTURE.md              # Detailed architecture
├── DEVELOPMENT_PLAN.md          # 8-week development roadmap
├── QUICK_START.md              # This file
├── requirements.txt             # Python dependencies
├── setup.py                     # Package setup
├── .gitignore                   # Git ignore rules
├── .git/                        # Git repository (initialized)
│
├── src/
│   ├── backend/
│   │   ├── __init__.py
│   │   └── main.py             # CLI entry point (skeleton)
│   │
│   ├── parsers/                # (empty, to be implemented)
│   ├── ai/                     # (empty, to be implemented)
│   ├── frontend/               # (empty, to be implemented)
│   └── utils/
│       ├── __init__.py
│       └── logger.py           # Logging utilities
│
├── data/
│   ├── reference-data/         # (empty, will store compatibility DBs)
│   └── test-data/              # (empty, will store test must-gathers)
│
├── tests/                      # (empty, to be created)
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── docs/                       # (empty, will create user guides)
│
└── scripts/
    ├── setup.sh                # Environment setup script
    └── run-dev.sh              # Development server script
```

---

## 🚀 **Getting Started**

### **Step 1: Setup Development Environment**

```bash
cd /home/ydandge/operatorweb

# Run setup script
./scripts/setup.sh
```

This will:
- Create Python virtual environment
- Install all dependencies
- Create data directories
- Setup development environment

### **Step 2: Activate Virtual Environment**

```bash
source venv/bin/activate
```

### **Step 3: Test the CLI**

```bash
# Show help
python src/backend/main.py --help

# Show version
python src/backend/main.py version
```

**Expected output:**
```
OperatorWeb v0.1.0-dev
OpenShift Operator Dependency & Upgrade Impact Analyzer
Author: Yash Dandge
```

---

## 📋 **What to Do Next**

### **Option 1: Start Development (Recommended)**

Follow the **DEVELOPMENT_PLAN.md** step-by-step:

1. **Read:** `DEVELOPMENT_PLAN.md` to understand the 8-week roadmap
2. **Start:** Week 1, Day 1-2 tasks
3. **Implement:** Must-gather parser
4. **Test:** With real must-gather files
5. **Commit:** Changes to git regularly

### **Option 2: Explore the Architecture**

1. **Read:** `ARCHITECTURE.md` to understand the system design
2. **Review:** Data models, analysis engine, AI integration
3. **Understand:** How components work together

### **Option 3: Understand the Goals**

1. **Read:** `README.md` for project overview
2. **Review:** Core features and measurable impact
3. **Check:** Demo scenarios

---

## 🛠️ **Development Workflow**

### **Daily Workflow:**

```bash
# 1. Activate virtual environment
cd /home/ydandge/operatorweb
source venv/bin/activate

# 2. Create a feature branch
git checkout -b feature/mustgather-parser

# 3. Write code
# ... implement features ...

# 4. Test your changes
python src/backend/main.py analyze /path/to/must-gather

# 5. Run tests (when tests are created)
pytest tests/

# 6. Commit changes
git add .
git commit -m "feat: Add must-gather parser"

# 7. Merge to main (or develop branch)
git checkout master
git merge feature/mustgather-parser
```

---

## 📚 **Important Files to Read**

| File | Purpose | When to Read |
|------|---------|--------------|
| **README.md** | Project overview, features, goals | Before starting |
| **ARCHITECTURE.md** | System design, data models, algorithms | Before implementing |
| **DEVELOPMENT_PLAN.md** | 8-week roadmap, milestones | Daily planning |
| **QUICK_START.md** | This file | Getting started |

---

## 🎯 **Current Status**

- ✅ **Project structure created**
- ✅ **Git repository initialized**
- ✅ **Documentation complete**
- ✅ **CLI skeleton implemented**
- ⏸️ **Development not started yet**

**Next Step:** Run `./scripts/setup.sh` to set up the environment!

---

## 🎬 **First Feature to Implement**

**Week 1, Day 3-4: Must-gather Parser**

**Goal:** Parse must-gather and extract operator information

**Tasks:**
1. Create `src/parsers/mustgather_parser.py`
2. Implement extraction from `cluster-scoped-resources/operators.coreos.com/`
3. Parse ClusterServiceVersion (CSV) files
4. Test with a real must-gather

**Expected output:**
```python
operators = [
    {
        "name": "openshift-logging",
        "version": "5.5.0",
        "namespace": "openshift-logging",
        "phase": "Succeeded"
    },
    # ... more operators
]
```

---

## 🧪 **Testing**

### **Get Test Must-gather:**

```bash
# Option 1: Use existing must-gather (if you have one)
ls -la /path/to/existing/must-gather

# Option 2: Collect from a cluster
oc adm must-gather --dest-dir=/home/ydandge/operatorweb/data/test-data/sample-mustgather
```

### **Test the Parser (once implemented):**

```bash
python src/backend/main.py analyze data/test-data/sample-mustgather/
```

---

## 💡 **Tips**

1. **Commit often:** Small, frequent commits are better than large ones
2. **Test manually:** Use real must-gathers to validate your code
3. **Read OCP docs:** https://docs.openshift.com for operator references
4. **Use the logger:** Import and use `logger.py` for debugging
5. **Follow the plan:** Stick to the DEVELOPMENT_PLAN.md timeline

---

## 🚨 **Common Issues**

### **Issue: Virtual environment not activating**
```bash
# Solution: Make sure you're in the project directory
cd /home/ydandge/operatorweb
source venv/bin/activate
```

### **Issue: Dependencies not installing**
```bash
# Solution: Upgrade pip first
pip install --upgrade pip
pip install -r requirements.txt
```

### **Issue: CLI not working**
```bash
# Solution: Check Python path
python src/backend/main.py --help

# Or install in editable mode
pip install -e .
operatorweb --help
```

---

## 📞 **Need Help?**

1. **Check documentation:** README.md, ARCHITECTURE.md
2. **Review examples:** Check similar OpenShift tools
3. **Test with data:** Use real must-gathers
4. **Commit your progress:** Even partial work should be committed

---

## 🎉 **Ready to Build!**

You're all set! The project structure is ready, documentation is complete, and you have a clear 8-week roadmap.

**Next command to run:**

```bash
./scripts/setup.sh
```

Then start implementing the must-gather parser (Week 1, Day 3-4).

**Let's prevent upgrade failures before they happen!** 🚀
