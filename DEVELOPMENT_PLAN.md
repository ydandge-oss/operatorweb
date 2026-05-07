# OperatorWeb - Development Plan

**Project Start:** May 7, 2026  
**Target MVP:** May 21, 2026 (2 weeks)  
**Target v1.0:** July 2, 2026 (8 weeks total)

---

## 🎯 **Development Phases**

---

## **Phase 1: MVP - Core Parsing & Analysis (Weeks 1-2)**

**Goal:** Basic operator discovery and dependency mapping from must-gather

### **Week 1: Must-gather Parser & Data Model**

#### **Day 1-2: Project Setup**
- [x] Create project directory structure
- [ ] Initialize git repository
- [ ] Create virtual environment
- [ ] Install base dependencies (kubernetes, networkx, pyyaml)
- [ ] Create requirements.txt
- [ ] Write initial README

#### **Day 3-4: Must-gather Parser**
- [ ] Implement `mustgather_parser.py`
  - Extract operators from `cluster-scoped-resources/operators.coreos.com/`
  - Parse ClusterServiceVersion (CSV) files
  - Extract operator metadata (name, version, namespace, phase)
  - Parse CRD manifests
- [ ] Test with sample must-gather
- [ ] Handle common must-gather formats

#### **Day 5-7: Data Model & Operator Parser**
- [ ] Define `Operator`, `Dependency`, `ClusterState` data models
- [ ] Implement `operator_parser.py`
  - Parse CSV dependencies
  - Extract owned CRDs
  - Extract required CRDs
- [ ] Unit tests for parser

### **Week 2: Dependency Graph & Basic Analysis**

#### **Day 8-10: Dependency Graph Builder**
- [ ] Implement `dependency_graph.py`
  - Build NetworkX graph from operators
  - Detect circular dependencies
  - Identify orphaned operators
  - Calculate dependency depth
- [ ] CLI output for dependency tree (text format)
- [ ] Test with complex dependency scenarios

#### **Day 11-12: Basic Upgrade Compatibility**
- [ ] Create reference data: `ocp_versions.json`
  - Manual data for 3 OCP versions (4.16, 4.17, 4.18)
  - 5-10 common operators (logging, servicemesh, etc.)
- [ ] Implement simple `upgrade_checker.py`
  - Match operator version against compatibility database
  - Categorize: Compatible / NeedsUpgrade / Incompatible
- [ ] CLI output for compatibility check

#### **Day 13-14: Basic Risk Scoring & MVP Demo**
- [ ] Implement simple `risk_scorer.py`
  - Count incompatible operators
  - Count deprecated API usage (basic detection)
  - Calculate overall risk (0-100)
- [ ] Create CLI tool `main.py`
  - Accepts must-gather path as input
  - Outputs dependency graph, compatibility, risk score
- [ ] Test with real must-gather
- [ ] **MVP Demo Ready**

**MVP Deliverables:**
- ✅ Parse must-gather
- ✅ Extract operators and dependencies
- ✅ Build dependency graph (CLI text output)
- ✅ Basic upgrade compatibility check (3 OCP versions)
- ✅ Risk score (0-100)
- ✅ CLI tool working

---

## **Phase 2: Core Features (Weeks 3-4)**

**Goal:** Upgrade sequence generation, breaking changes detection, basic web UI

### **Week 3: Breaking Changes & Upgrade Sequence**

#### **Day 15-17: Breaking Changes Detector**
- [ ] Create deprecated API database: `deprecated_apis.json`
  - Kubernetes API deprecations
  - OCP-specific API changes
- [ ] Implement `breaking_changes_detector.py`
  - Scan must-gather for deprecated API usage
  - Match against database
  - Show migration path (old API → new API)
- [ ] CLI output for breaking changes

#### **Day 18-21: Upgrade Sequence Generator**
- [ ] Implement `upgrade_sequence_generator.py`
  - Topological sort of operator dependencies
  - Generate step-by-step upgrade plan
  - Time estimation per step
  - Pre-upgrade tasks, upgrade steps, validation
- [ ] CLI output for upgrade sequence
- [ ] Test with multiple upgrade scenarios

### **Week 4: Web UI Foundation**

#### **Day 22-24: Backend API**
- [ ] Implement Flask/FastAPI backend (`app.py`)
  - REST API endpoints:
    - POST `/analyze` (upload must-gather)
    - GET `/operators`
    - GET `/dependencies`
    - GET `/compatibility`
    - GET `/risk`
    - GET `/upgrade-sequence`
- [ ] Test API with Postman/curl

#### **Day 25-28: Basic Web Dashboard**
- [ ] Setup React/Vue frontend
- [ ] Create pages:
  - Upload page (must-gather upload)
  - Dashboard (operator list, risk score)
  - Dependency graph (basic visualization)
  - Upgrade sequence (step-by-step view)
- [ ] Connect frontend to backend API
- [ ] Basic styling (no fancy graphs yet)

**Phase 2 Deliverables:**
- ✅ Breaking changes detection
- ✅ Upgrade sequence generation
- ✅ REST API backend
- ✅ Basic web UI

---

## **Phase 3: AI Integration (Weeks 5-6)**

**Goal:** AI-powered impact prediction and remediation suggestions

### **Week 5: Ollama Integration**

#### **Day 29-31: Ollama Client**
- [ ] Install Ollama locally
- [ ] Pull Granite model
- [ ] Implement `ollama_client.py`
  - Connect to Ollama (localhost:11434)
  - Generate prompts for impact prediction
  - Parse Ollama responses
- [ ] Test AI responses

#### **Day 32-35: Impact Predictor**
- [ ] Implement `impact_predictor.py`
  - Predict impact of incompatible operators
  - Predict impact of deprecated APIs
  - Predict impact of upgrade failures
- [ ] Integrate with main analysis pipeline
- [ ] Show AI predictions in CLI and web UI

### **Week 6: Remediation & Known Issues**

#### **Day 36-38: Remediation Generator**
- [ ] Implement `remediation_generator.py`
  - Generate fix instructions for common issues
  - Auto-generate YAML for operator upgrades
  - Provide step-by-step remediation
- [ ] Test with real scenarios

#### **Day 39-42: Known Issues Database**
- [ ] Create `known_issues.json`
  - Common operator issues (10-15 entries)
  - Known upgrade blockers
  - Links to Red Hat KCS articles
- [ ] Implement issue matching
  - Match cluster issues to known issues
  - Suggest fixes from database
- [ ] Show known issues in web UI

**Phase 3 Deliverables:**
- ✅ Ollama integration (100% offline AI)
- ✅ Impact prediction
- ✅ Remediation suggestions
- ✅ Known issues database

---

## **Phase 4: Advanced Features (Weeks 7-8)**

**Goal:** Version compatibility matrix, automated roadmap, advanced web UI

### **Week 7: Advanced Analysis**

#### **Day 43-45: Version Compatibility Matrix**
- [ ] Expand compatibility database (10+ OCP versions, 20+ operators)
- [ ] Implement version matrix view
  - Show operator compatibility across OCP versions
  - Visualize upgrade paths
  - Recommend safe upgrade paths
- [ ] Add to web UI

#### **Day 46-49: Automated Upgrade Roadmap**
- [ ] Implement `upgrade_roadmap_generator.py`
  - Week-by-week upgrade plan
  - Pre-upgrade preparation tasks
  - Upgrade execution steps
  - Post-upgrade validation
  - Timeline estimation
- [ ] Export roadmap as PDF/JSON
- [ ] Web UI roadmap view

### **Week 8: Troubleshooting & Polish**

#### **Day 50-52: Troubleshooting Assistant**
- [ ] Implement stuck upgrade diagnosis
  - Analyze operator degradation
  - Root cause analysis
  - Recovery plan generation
- [ ] Integrate with AI for troubleshooting
- [ ] Test with real stuck upgrade scenarios

#### **Day 53-56: UI Polish & Testing**
- [ ] Advanced dependency graph visualization (D3.js)
  - Interactive graph
  - Zoom, pan, highlight
  - Click to see operator details
- [ ] Improve UI/UX
  - Better styling
  - Loading states
  - Error handling
- [ ] End-to-end testing
- [ ] Documentation updates
- [ ] **v1.0 Release**

**Phase 4 Deliverables:**
- ✅ Version compatibility matrix
- ✅ Automated upgrade roadmap
- ✅ Troubleshooting assistant
- ✅ Advanced web UI with interactive graphs
- ✅ Complete documentation

---

## 📊 **Development Milestones**

| Milestone | Target Date | Status | Deliverables |
|-----------|-------------|--------|--------------|
| **MVP** | May 21, 2026 | 🚧 In Progress | CLI tool, basic parsing, risk score |
| **Core Features** | June 4, 2026 | ⏸️ Pending | Upgrade sequence, breaking changes, web UI |
| **AI Integration** | June 18, 2026 | ⏸️ Pending | Ollama, impact prediction, remediation |
| **v1.0 Release** | July 2, 2026 | ⏸️ Pending | Full feature set, polished UI |

---

## 🛠️ **Daily Development Workflow**

### **Morning (9:00 AM - 12:00 PM)**
1. Review yesterday's progress
2. Update task checklist
3. Code implementation (deep work)
4. Commit changes to git

### **Afternoon (1:00 PM - 5:00 PM)**
1. Testing & debugging
2. Documentation updates
3. Integration testing
4. Demo preparation (if milestone day)

### **Evening (Optional)**
- Research & learning
- Plan next day's tasks
- Review OpenShift docs

---

## 🧪 **Testing Strategy**

### **Unit Tests**
- Test each parser independently
- Test data models
- Test analysis algorithms
- Target: 80%+ code coverage

### **Integration Tests**
- End-to-end must-gather processing
- API endpoint testing
- Frontend-backend integration

### **Manual Testing**
- Real must-gather files (collect 5-10 samples)
- Test with different cluster sizes
- Test edge cases (no operators, circular deps, etc.)

---

## 📚 **Learning & Research**

### **Technologies to Learn**
- [ ] OpenShift Operator Framework
- [ ] ClusterServiceVersion (CSV) format
- [ ] Kubernetes API versioning
- [ ] NetworkX (graph algorithms)
- [ ] Flask/FastAPI (REST APIs)
- [ ] React/Vue (if needed)
- [ ] D3.js (graph visualization)
- [ ] Ollama API

### **Documentation to Read**
- [ ] OpenShift Operator Lifecycle Manager (OLM) docs
- [ ] Kubernetes API deprecation policy
- [ ] Red Hat OpenShift upgrade guides
- [ ] Must-gather structure documentation

---

## 🎬 **Demo Preparation**

### **Demo Scenarios**
1. **Happy Path:** Compatible cluster, low risk upgrade
2. **Medium Risk:** Few operators need upgrade first
3. **High Risk:** Incompatible operators, deprecated APIs
4. **Complex:** Circular dependencies, stuck upgrade diagnosis

### **Demo Script**
1. Upload must-gather
2. Show operator list
3. Show dependency graph
4. Run upgrade compatibility check (e.g., 4.16 → 4.18)
5. Show risk score breakdown
6. Show upgrade sequence
7. Show AI impact prediction
8. Export upgrade roadmap

---

## 🚀 **Post-v1.0 Roadmap**

### **Future Features (v2.0+)**
- Live cluster monitoring (continuous compatibility check)
- Multi-cluster comparison
- Upgrade automation (with approval gates)
- OpenShift Console plugin
- Salesforce integration (auto-attach reports)
- Custom policy engine
- Historical upgrade tracking
- Operator health scoring over time

---

## 📝 **Git Workflow**

### **Branching Strategy**
- `main` - Stable releases
- `develop` - Integration branch
- `feature/parser` - Feature branches
- `bugfix/issue-name` - Bug fixes

### **Commit Messages**
```
feat: Add must-gather parser for operators
fix: Handle missing CSV files
docs: Update architecture diagram
test: Add unit tests for dependency graph
```

### **Release Tags**
- `v0.1.0-mvp` - MVP release
- `v0.2.0` - Core features
- `v0.3.0` - AI integration
- `v1.0.0` - Full release

---

## 🎯 **Success Criteria**

### **MVP Success**
- [ ] Parses must-gather successfully
- [ ] Extracts 90%+ of operators
- [ ] Builds dependency graph
- [ ] Calculates basic risk score
- [ ] CLI tool works end-to-end

### **v1.0 Success**
- [ ] Full upgrade impact analysis
- [ ] AI-powered predictions working
- [ ] Web UI functional and user-friendly
- [ ] Tested with 10+ real must-gathers
- [ ] Documentation complete
- [ ] Demo-ready for colleagues

---

## 📞 **Support & Resources**

### **When Stuck**
1. Check OpenShift docs
2. Analyze real must-gather files
3. Review Red Hat KCS articles
4. Test with sample data
5. Ask colleagues (if needed)

### **Code Reviews**
- Self-review before commit
- Test all changes locally
- Update docs with code changes

---

**Let's build OperatorWeb step by step!** 🚀

**Next Step:** Initialize git repository and start Week 1, Day 1-2 (Project Setup)
