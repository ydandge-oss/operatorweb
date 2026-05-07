# OperatorWeb - Development Plan (UI PRIORITY)

**Project Start:** May 7, 2026  
**Target MVP:** May 21, 2026 (2 weeks)  
**Target v1.0:** July 2, 2026 (8 weeks total)

**PRIORITY:** Web UI First, CLI Second

---

## 🎯 **Development Approach**

### **Primary: Web UI** (90% effort)
- Beautiful, interactive web dashboard
- Drag-and-drop must-gather upload
- Visual dependency graphs
- Real-time analysis results
- Interactive upgrade planning

### **Secondary: CLI** (10% effort)
- Simple command-line interface for automation
- Same backend as web UI
- Optional for power users

---

## 🚀 **Revised Development Phases**

---

## **Phase 1: Web UI Foundation + Basic Parser (Weeks 1-2)**

**Goal:** Working web app with must-gather upload and operator display

### **Week 1: Frontend Setup + Backend API**

#### **Day 1-2: Frontend Setup**
- [x] Project structure created
- [ ] **Setup React/Vue frontend**
  - Choose: React (more popular) or Vue (simpler)
  - Install: `create-react-app` or `Vite + React`
  - Setup Tailwind CSS for styling
  - Install dependencies (axios, react-router, etc.)
- [ ] **Create basic UI pages:**
  - Home page with drag-and-drop upload
  - Dashboard page (skeleton)
  - Loading states

**Frontend Structure:**
```
src/frontend/
├── public/
│   └── index.html
├── src/
│   ├── App.jsx
│   ├── index.jsx
│   ├── pages/
│   │   ├── Home.jsx           # Upload page
│   │   ├── Dashboard.jsx      # Analysis results
│   │   └── UpgradeCheck.jsx   # Upgrade planning
│   ├── components/
│   │   ├── FileUpload.jsx     # Drag-and-drop
│   │   ├── OperatorCard.jsx   # Operator display
│   │   ├── DependencyGraph.jsx # Graph viz (later)
│   │   └── RiskScore.jsx      # Risk meter
│   └── api/
│       └── client.js          # API calls
├── package.json
└── vite.config.js
```

#### **Day 3-5: Backend API**
- [ ] **Flask/FastAPI backend setup**
  - Create REST API endpoints
  - Handle file uploads
  - CORS configuration
- [ ] **API Endpoints:**
  - `POST /api/upload` - Upload must-gather
  - `GET /api/operators/<upload_id>` - Get operators
  - `GET /api/analyze/<upload_id>` - Run analysis
  - `GET /api/upgrade-check/<upload_id>?target=4.18` - Upgrade check

**Backend Structure:**
```python
src/backend/
├── app.py              # Flask/FastAPI app
├── routes/
│   ├── upload.py       # File upload endpoint
│   ├── operators.py    # Operator endpoints
│   └── analysis.py     # Analysis endpoints
├── parsers/
│   └── mustgather_parser.py  # Must-gather parser
└── models/
    └── operator.py     # Data models
```

#### **Day 6-7: Must-gather Parser**
- [ ] **Implement parser (same as before)**
  - Extract operators from must-gather
  - Parse ClusterServiceVersion (CSV)
  - Return JSON to frontend

### **Week 2: Display Results + Dependency Graph**

#### **Day 8-10: Frontend - Display Operators**
- [ ] **Dashboard page:**
  - Display list of operators (name, version, status)
  - Filter and search
  - Operator cards with details
- [ ] **Styling:**
  - Beautiful UI with Tailwind CSS
  - Dark/light mode toggle
  - Responsive design

#### **Day 11-14: Dependency Graph Visualization**
- [ ] **Install graph library:**
  - D3.js or React-Flow or Cytoscape.js
  - Choose: React-Flow (easiest for React)
- [ ] **Implement backend:**
  - Build dependency graph (NetworkX)
  - Return graph data to frontend
- [ ] **Frontend visualization:**
  - Display interactive dependency graph
  - Zoom, pan, highlight
  - Click operator to see details
- [ ] **MVP Demo Ready**

**MVP Deliverables:**
- ✅ Web UI with upload
- ✅ Backend API working
- ✅ Must-gather parser
- ✅ Display operators
- ✅ Visual dependency graph
- ✅ Beautiful UI

---

## **Phase 2: Upgrade Analysis + Risk Scoring (Weeks 3-4)**

**Goal:** Full upgrade compatibility check with visual risk scoring

### **Week 3: Upgrade Compatibility**

#### **Day 15-17: Backend - Compatibility Database**
- [ ] Create compatibility database (`data/reference-data/ocp_versions.json`)
- [ ] Implement upgrade compatibility checker
- [ ] Breaking changes detector
- [ ] API endpoint for upgrade check

#### **Day 18-21: Frontend - Upgrade Check UI**
- [ ] **Upgrade Check page:**
  - Select target OCP version (dropdown)
  - Run upgrade check button
  - Display compatibility results:
    - ✅ Compatible operators (green)
    - ⚠️ Need upgrade (yellow)
    - ❌ Incompatible (red)
  - Show required operator versions
  - Show deprecated APIs

### **Week 4: Risk Scoring + Upgrade Sequence**

#### **Day 22-24: Risk Scoring**
- [ ] Backend: Implement risk scorer
- [ ] Frontend: Risk meter component
  - Circular progress bar (0-100)
  - Color-coded: Green/Yellow/Orange/Red
  - Category breakdown (pie chart)

#### **Day 25-28: Upgrade Sequence**
- [ ] Backend: Generate step-by-step upgrade plan
- [ ] Frontend: Timeline visualization
  - Step-by-step upgrade sequence
  - Estimated time per step
  - Expandable details

**Phase 2 Deliverables:**
- ✅ Upgrade compatibility check
- ✅ Risk scoring with visual meter
- ✅ Breaking changes detection
- ✅ Upgrade sequence with timeline

---

## **Phase 3: AI Integration (Weeks 5-6)**

**Goal:** AI-powered impact prediction and remediation

### **Week 5: Ollama Integration**

#### **Day 29-31: Backend - Ollama**
- [ ] Install Ollama
- [ ] Pull Granite model
- [ ] Implement `ollama_client.py`
- [ ] Impact predictor

#### **Day 32-35: Frontend - AI Results**
- [ ] Display AI predictions
- [ ] "Impact Analysis" section
- [ ] Remediation suggestions
- [ ] Known issues matching

### **Week 6: Troubleshooting Assistant**

#### **Day 36-42: AI-Powered Troubleshooting**
- [ ] Root cause analysis
- [ ] Recovery plan generation
- [ ] Frontend UI for troubleshooting
- [ ] Export reports (PDF/JSON)

**Phase 3 Deliverables:**
- ✅ Ollama integration
- ✅ AI impact prediction
- ✅ Remediation suggestions
- ✅ Troubleshooting assistant

---

## **Phase 4: Polish + CLI (Weeks 7-8)**

**Goal:** Production-ready UI + bonus CLI tool

### **Week 7: UI Polish**

#### **Day 43-49: Advanced Features**
- [ ] Version compatibility matrix (table view)
- [ ] Automated upgrade roadmap (Gantt chart)
- [ ] Export reports (PDF download)
- [ ] Dark mode polish
- [ ] Loading states and animations
- [ ] Error handling UI

### **Week 8: CLI + Final Testing**

#### **Day 50-53: CLI Tool (Bonus)**
- [ ] Enhance existing CLI (already have skeleton)
- [ ] Connect to same backend
- [ ] CLI commands mirror web UI features
- [ ] Documentation for CLI

#### **Day 54-56: Final Testing + Demo**
- [ ] End-to-end testing
- [ ] Performance optimization
- [ ] Demo preparation
- [ ] **v1.0 Release**

**Phase 4 Deliverables:**
- ✅ Polished web UI
- ✅ Full feature set
- ✅ Bonus CLI tool
- ✅ Demo-ready

---

## 📊 **Development Focus**

| Component | Priority | Time Allocation |
|-----------|----------|----------------|
| **Web UI** | 🔥 HIGH | 70% (5-6 weeks) |
| **Backend API** | 🔥 HIGH | 20% (1-2 weeks) |
| **CLI Tool** | 💡 LOW | 10% (3-4 days) |

---

## 🎨 **UI/UX Design Goals**

### **Home Page (Upload)**
```
┌─────────────────────────────────────────────────┐
│  OperatorWeb                           🌓 Theme  │
├─────────────────────────────────────────────────┤
│                                                  │
│        ┌─────────────────────────────┐          │
│        │  📁 Drag & Drop             │          │
│        │  Must-gather Archive        │          │
│        │                             │          │
│        │  or Click to Browse         │          │
│        └─────────────────────────────┘          │
│                                                  │
│     [Recent Analyses]                           │
│     - production-east-1.tar.gz (2 hours ago)    │
│     - staging-west-2.tar.gz (1 day ago)         │
│                                                  │
└─────────────────────────────────────────────────┘
```

### **Dashboard Page**
```
┌─────────────────────────────────────────────────────────────┐
│  OperatorWeb > production-east-1              🌓 Export PDF  │
├─────────────────────────────────────────────────────────────┤
│  Cluster: production-east-1  │  OCP: 4.16.2  │  47 Operators│
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────┐│
│  │  Risk Score      │  │  Compatibility   │  │  Issues    ││
│  │      68/100      │  │  ✅ 15  ⚠️ 3     │  │    ❌ 2    ││
│  │   [=======   ]   │  │  ❌ 2            │  │            ││
│  │   MEDIUM RISK    │  │                  │  │            ││
│  └──────────────────┘  └──────────────────┘  └────────────┘│
│                                                              │
│  [Operators] [Dependencies] [Upgrade Check] [Troubleshoot]  │
│                                                              │
│  📊 Dependency Graph:                                        │
│  ┌────────────────────────────────────────────────────────┐ │
│  │          ○───○                                         │ │
│  │         /     \                                        │ │
│  │        ○       ○───○                                   │ │
│  │         \     /     \                                  │ │
│  │          ○───○       ○                                 │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  📋 Operators:                                               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ ✅ openshift-logging        5.5.0      Succeeded       │ │
│  │ ⚠️  servicemesh-operator     2.3.0      Needs Upgrade  │ │
│  │ ✅ cluster-monitoring        4.16.0     Succeeded       │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### **Upgrade Check Page**
```
┌─────────────────────────────────────────────────────────────┐
│  OperatorWeb > Upgrade Check                                 │
├─────────────────────────────────────────────────────────────┤
│  Current: 4.16.2  →  Target: [4.18.0 ▼]  [Check Upgrade]   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  🎯 Upgrade Impact Analysis                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Risk Score: 68/100 (MEDIUM RISK)                      │ │
│  │  ⚠️ 3 Operators need upgrade                            │ │
│  │  ⚠️ 2 Deprecated APIs detected                          │ │
│  │  ✅ 15 Operators compatible                             │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  ❌ Incompatible Operators:                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ openshift-logging 5.5.0 → requires 5.8.0+ for 4.18     │ │
│  │ servicemesh-operator 2.3.0 → requires 2.5.0+ for 4.18  │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  📋 Upgrade Sequence (Est. 2-3 hours):                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ 1. ⚙️  Upgrade openshift-logging (15 min)              │ │
│  │ 2. ⚙️  Upgrade servicemesh-operator (20 min)           │ │
│  │ 3. 🔄 Migrate Ingress API (10 min)                      │ │
│  │ 4. ✅ Validate (5 min)                                  │ │
│  │ 5. 🚀 Upgrade OCP (60-90 min)                           │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  [Export Upgrade Plan] [Simulate Upgrade] [AI Analysis]     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ **Tech Stack (Updated)**

### **Frontend (Priority)**
- **Framework:** React 18+ (or Vue 3)
- **Build Tool:** Vite (fastest)
- **Styling:** Tailwind CSS
- **Graph Viz:** React-Flow or Cytoscape.js
- **Charts:** Recharts or Chart.js
- **HTTP:** Axios
- **Router:** React Router

### **Backend**
- **Framework:** Flask or FastAPI
- **CORS:** flask-cors
- **File Upload:** Werkzeug
- **AI:** Ollama (localhost)

### **CLI (Bonus)**
- **Framework:** Click (already implemented)
- **Output:** Colorama, Tabulate

---

## 📁 **Updated Project Structure**

```
operatorweb/
├── src/
│   ├── frontend/  ← PRIMARY FOCUS
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── App.jsx
│   │   │   ├── pages/
│   │   │   ├── components/
│   │   │   └── api/
│   │   ├── package.json
│   │   └── vite.config.js
│   │
│   └── backend/
│       ├── app.py           # Flask/FastAPI
│       ├── routes/
│       ├── parsers/
│       └── main.py          # CLI (bonus)
```

---

## 🚀 **Immediate Next Steps**

### **Option 1: React Frontend (Recommended)**
```bash
cd /home/ydandge/operatorweb/src/frontend
npm create vite@latest . -- --template react
npm install
npm install tailwindcss axios react-router-dom reactflow
npm run dev
```

### **Option 2: Vue Frontend (Simpler)**
```bash
cd /home/ydandge/operatorweb/src/frontend
npm create vite@latest . -- --template vue
npm install
npm install tailwindcss axios vue-router cytoscape
npm run dev
```

---

## 🎯 **Deliverables Summary**

| Phase | Weeks | Deliverables |
|-------|-------|--------------|
| **Phase 1** | 1-2 | Web UI, upload, parser, dependency graph |
| **Phase 2** | 3-4 | Upgrade check, risk scoring, sequence |
| **Phase 3** | 5-6 | AI integration, troubleshooting |
| **Phase 4** | 7-8 | Polish, CLI bonus, v1.0 |

---

**UI-First Development: Build a beautiful web app that customers will love!** 🎨🚀
