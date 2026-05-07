# OperatorWeb - Week 2 Implementation Plan

**Goal:** Build Must-gather Analysis Mode

**Duration:** Days 8-14 (1 week)

---

## 🎯 **What We're Building:**

Upload must-gather → Extract operators → Detect problems → Show recommendations

---

## 📅 **Daily Breakdown:**

### **Day 8-9: Must-gather Parser** 🔧

**Goal:** Extract operator data from must-gather archives

**Tasks:**
- [ ] Create `src/parsers/mustgather_parser.py`
- [ ] Handle `.tar.gz` extraction
- [ ] Parse operator YAML files
- [ ] Extract: name, version, namespace, status
- [ ] Parse ClusterServiceVersion (CSV)
- [ ] Test with sample must-gather

**Deliverable:** Parser that returns list of operators with metadata

**Test:**
```python
from parsers.mustgather_parser import parse_mustgather

operators = parse_mustgather("/path/to/must-gather.tar.gz")
# Returns: [
#   {"name": "openshift-logging", "version": "5.5.0", "status": "Succeeded"},
#   ...
# ]
```

---

### **Day 10-11: Problem Detection** 🔍

**Goal:** Analyze operators and detect issues

**Tasks:**
- [ ] Create compatibility matrix (OCP versions vs operator versions)
- [ ] Implement version compatibility checker
- [ ] Detect degraded/failed operators
- [ ] Find missing dependencies
- [ ] Check for known issues
- [ ] Categorize by severity (Critical/Warning/Info)

**Deliverable:** Problem detector that returns issues

**Test:**
```python
problems = detect_problems(operators, ocp_version="4.18.0")
# Returns: [
#   {
#     "severity": "critical",
#     "operator": "servicemesh-operator",
#     "issue": "Incompatible with OCP 4.18",
#     "impact": "Upgrade will fail"
#   }
# ]
```

---

### **Day 12: Dependency Analysis** 🔗

**Goal:** Build dependency graph

**Tasks:**
- [ ] Parse CSV dependencies
- [ ] Build NetworkX graph
- [ ] Detect circular dependencies
- [ ] Identify missing dependencies
- [ ] Calculate dependency depth

**Deliverable:** Dependency graph structure

**Test:**
```python
graph = build_dependency_graph(operators)
# Returns NetworkX graph with operators as nodes
```

---

### **Day 13: Recommendations Engine** 💡

**Goal:** Generate actionable recommendations

**Tasks:**
- [ ] Create recommendation templates
- [ ] Upgrade suggestions with versions
- [ ] Configuration optimization tips
- [ ] Remediation step generator
- [ ] Risk assessment (Low/Medium/High)
- [ ] Time estimation

**Deliverable:** Recommendations for each detected problem

**Test:**
```python
recommendations = generate_recommendations(problems, operators)
# Returns: [
#   {
#     "title": "Upgrade servicemesh-operator",
#     "description": "Upgrade to v2.5.0+ for OCP 4.18 compatibility",
#     "steps": ["1. Backup", "2. Run upgrade", "3. Validate"],
#     "risk": "low",
#     "time_estimate": "15 min"
#   }
# ]
```

---

### **Day 14: Integration & UI** 🎨

**Goal:** Connect backend to frontend, display results

**Tasks:**
- [ ] Update Flask API endpoints
- [ ] Create frontend components for:
  - Problems list
  - Recommendations cards
  - Operator health status
- [ ] Update Dashboard page
- [ ] Test end-to-end flow
- [ ] Handle loading states and errors

**Deliverable:** Working must-gather analysis flow

**Test:**
- Upload must-gather
- See real operator data
- View detected problems
- Read recommendations

---

## 📊 **Week 2 Deliverables:**

By end of Week 2, you'll have:

✅ **Must-gather Parser**
- Extracts operators from archives
- Parses YAML manifests
- Returns structured data

✅ **Problem Detection**
- Version compatibility checks
- Missing dependency detection
- Known issue matching
- Severity categorization

✅ **Dependency Analysis**
- Dependency graph builder
- Circular dependency detection
- Missing dependency finder

✅ **Recommendations Engine**
- Actionable suggestions
- Remediation steps
- Risk assessment
- Time estimates

✅ **Updated UI**
- Problems panel
- Recommendations display
- Enhanced operator cards
- Real data integration

---

## 🛠️ **Tech Stack:**

### **Backend:**
- **Python** - Core language
- **PyYAML** - Parse operator manifests
- **NetworkX** - Dependency graphs
- **tarfile** - Extract must-gather archives

### **Frontend:**
- **React** - UI framework
- **Tailwind CSS** - Styling
- **Axios** - API calls
- **Lucide React** - Icons

---

## 📁 **Files to Create:**

### **Backend:**
```
src/
├── parsers/
│   ├── mustgather_parser.py      # NEW
│   └── operator_parser.py        # NEW
├── backend/
│   ├── analyzers/
│   │   ├── problem_detector.py   # NEW
│   │   ├── dependency_analyzer.py # NEW
│   │   └── recommendations_engine.py # NEW
│   └── models/
│       └── operator.py           # NEW
└── data/
    └── reference-data/
        ├── compatibility_matrix.json # NEW
        └── known_issues.json         # NEW
```

### **Frontend:**
```
src/frontend/src/
├── components/
│   ├── ProblemsList.jsx          # NEW
│   ├── RecommendationCard.jsx    # NEW
│   └── OperatorHealthCard.jsx    # NEW
└── pages/
    └── Dashboard.jsx             # UPDATE
```

---

## 🧪 **Testing Strategy:**

### **Unit Tests:**
- Test parser with sample YAML files
- Test problem detection logic
- Test recommendation generation

### **Integration Tests:**
- Test with real must-gather files
- Validate end-to-end flow
- Test error handling

### **Manual Testing:**
- Upload different must-gather archives
- Verify problems detected correctly
- Check recommendations make sense

---

## 🎬 **Demo Scenario (End of Week 2):**

**Input:** Upload must-gather from test cluster

**Output:**
```
Dashboard showing:
✅ 47 operators extracted
❌ 3 critical issues found
⚠️  5 warnings
💡 8 recommendations

Problems:
❌ servicemesh-operator incompatible with OCP 4.18
⚠️  elasticsearch on HDD (should be SSD)
⚠️  logging retention too high (7d → 3d suggested)

Recommendations:
💡 Upgrade servicemesh to v2.5.0+ (15 min, low risk)
💡 Migrate elasticsearch to SSD (30 min, medium risk)
💡 Reduce logging retention to 3 days (5 min, low risk)
```

---

## 🚀 **Success Criteria:**

Week 2 is successful when:
- [ ] Must-gather uploads and parses correctly
- [ ] Real operator data displays in dashboard
- [ ] Problems are detected accurately
- [ ] Recommendations are actionable
- [ ] UI looks polished
- [ ] No errors in browser console
- [ ] Demo-ready for colleagues

---

## 📝 **Daily Standup Questions:**

Each day, check:
1. **What did I build yesterday?**
2. **What am I building today?**
3. **Any blockers?**
4. **Is it working as expected?**

---

## 💡 **Tips:**

- **Start simple:** Parse one operator first, then expand
- **Test frequently:** Use real must-gather files early
- **Commit often:** Git commit after each feature
- **Ask for help:** If stuck, review OpenShift docs
- **Stay focused:** Don't add extra features yet

---

**Let's build an amazing must-gather analyzer!** 🚀

**Ready to start Day 8: Must-gather Parser?**
