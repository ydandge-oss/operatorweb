# OperatorWeb - Architecture Overview

**Last Updated:** May 7, 2026

---

## 🏗️ **System Architecture**

```
┌──────────────────────────────────────────────────────────────────┐
│                         OperatorWeb System                        │
└──────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│  INPUT SOURCES  │
└─────────────────┘
    │
    ├─→ Must-gather (tar.gz)
    ├─→ Live Cluster (kubeconfig)
    └─→ Manual YAML files
         │
         ↓
┌──────────────────────────────────────────────────────────────────┐
│                        PARSING LAYER                              │
├──────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │ Must-gather     │  │ Live Cluster     │  │ Operator        │ │
│  │ Parser          │  │ Client           │  │ Manifest Parser │ │
│  └─────────────────┘  └──────────────────┘  └─────────────────┘ │
│           │                    │                      │           │
│           └────────────────────┴──────────────────────┘           │
│                               │                                   │
└───────────────────────────────┼───────────────────────────────────┘
                                ↓
┌──────────────────────────────────────────────────────────────────┐
│                      DATA MODEL LAYER                             │
├──────────────────────────────────────────────────────────────────┤
│  Cluster State:                                                   │
│  - Operators (name, version, namespace, health)                  │
│  - CustomResourceDefinitions (CRDs)                              │
│  - CustomResources (CRs)                                         │
│  - ClusterVersion                                                │
│  - API Resources                                                 │
│  - Dependencies                                                  │
└───────────────────────────────┬───────────────────────────────────┘
                                ↓
┌──────────────────────────────────────────────────────────────────┐
│                      ANALYSIS ENGINE                              │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 1. Dependency Graph Builder                                │ │
│  │    - Operator → CRD relationships                          │ │
│  │    - CRD → Operator ownership                              │ │
│  │    - Inter-operator dependencies                           │ │
│  │    - Circular dependency detection                         │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 2. Upgrade Compatibility Checker                           │ │
│  │    - Compare operator versions vs OCP version              │ │
│  │    - Query compatibility database                          │ │
│  │    - Categorize: Compatible/NeedsUpgrade/Incompatible     │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 3. Breaking Changes Detector                               │ │
│  │    - Scan for deprecated APIs                              │ │
│  │    - Check operator-specific breaking changes              │ │
│  │    - API version migration analysis                        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 4. Risk Scorer                                             │ │
│  │    - Calculate overall upgrade risk (0-100)               │ │
│  │    - Category risks: Deps, APIs, Operators, Config        │ │
│  │    - Confidence scoring                                    │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 5. Upgrade Sequence Generator                              │ │
│  │    - Topological sort of operator dependencies             │ │
│  │    - Generate step-by-step upgrade plan                    │ │
│  │    - Time estimation per step                              │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 6. Upgrade Simulator                                       │ │
│  │    - Dry-run validation                                    │ │
│  │    - Predict state changes                                 │ │
│  │    - Rollback plan generation                              │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                ↓
┌──────────────────────────────────────────────────────────────────┐
│                      AI/ML LAYER (OPTIONAL)                       │
├──────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐│
│  │ Ollama (Granite Model)                                      ││
│  │  - Impact prediction: "This operator degradation causes..." ││
│  │  - Remediation suggestions: "Apply this fix..."            ││
│  │  - Root cause analysis: "Stuck because..."                 ││
│  │  - Known issues matching                                    ││
│  └─────────────────────────────────────────────────────────────┘│
└───────────────────────────────┬───────────────────────────────────┘
                                ↓
┌──────────────────────────────────────────────────────────────────┐
│                      OUTPUT LAYER                                 │
├──────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │ CLI Output   │  │ Web Dashboard│  │ JSON/PDF Reports       │ │
│  │ - Text graph │  │ - Visual     │  │ - Export upgrade plan  │ │
│  │ - Risk score │  │   graph      │  │ - Compliance reports   │ │
│  │ - Sequence   │  │ - Interactive│  │ - Salesforce attach    │ │
│  └──────────────┘  └──────────────┘  └────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📦 **Component Details**

### **1. Parsing Layer**

#### **Must-gather Parser**
- **Input:** Compressed must-gather archive (`.tar.gz`)
- **Process:**
  1. Extract archive
  2. Parse `cluster-scoped-resources/operators.coreos.com/`
  3. Parse `namespaces/*/operators.coreos.com/`
  4. Extract ClusterVersion info
  5. Parse API resources
- **Output:** Structured operator data

#### **Live Cluster Client**
- **Input:** Kubeconfig
- **Process:**
  1. Connect to cluster
  2. Query `operators.coreos.com` API
  3. List all operators, CRDs, CRs
  4. Get ClusterVersion
- **Output:** Real-time cluster state

#### **Operator Manifest Parser**
- **Input:** Operator YAML manifests
- **Process:**
  1. Parse ClusterServiceVersion (CSV)
  2. Extract dependencies from CSV
  3. Parse CRD manifests
- **Output:** Operator metadata

---

### **2. Data Model**

#### **Operator Model**
```python
class Operator:
    name: str              # e.g., "openshift-logging"
    version: str           # e.g., "5.5.0"
    namespace: str         # e.g., "openshift-logging"
    csv_name: str          # ClusterServiceVersion name
    phase: str             # Succeeded, Failed, etc.
    dependencies: List[Dependency]
    owned_crds: List[str]  # CRDs this operator owns
    required_crds: List[str]  # CRDs this operator needs
    api_services: List[str]
```

#### **Dependency Model**
```python
class Dependency:
    type: str              # "Required" or "Optional"
    name: str              # Operator name
    version: str           # Version constraint
```

#### **ClusterState Model**
```python
class ClusterState:
    ocp_version: str       # Current OCP version
    operators: List[Operator]
    crds: List[CRD]
    api_resources: List[APIResource]
    deprecated_apis: List[DeprecatedAPI]
```

---

### **3. Analysis Engine**

#### **Dependency Graph Builder**

**Algorithm:**
```python
def build_dependency_graph(operators):
    graph = NetworkX.DiGraph()
    
    # Add nodes
    for op in operators:
        graph.add_node(op.name, version=op.version)
    
    # Add edges
    for op in operators:
        for dep in op.dependencies:
            graph.add_edge(op.name, dep.name, type=dep.type)
    
    # Detect cycles
    cycles = NetworkX.simple_cycles(graph)
    
    return graph, cycles
```

**Outputs:**
- Directed graph of dependencies
- List of circular dependencies (errors)
- Orphaned operators (no dependencies)

---

#### **Upgrade Compatibility Checker**

**Reference Database:**
```json
{
  "operators": {
    "openshift-logging": {
      "5.5.0": {
        "compatible_ocp": ["4.14", "4.15", "4.16"],
        "incompatible_ocp": ["4.17", "4.18"],
        "recommended_version_for_4.18": "5.8.0"
      }
    }
  }
}
```

**Algorithm:**
```python
def check_compatibility(operator, target_ocp_version):
    db = load_compatibility_database()
    op_data = db["operators"][operator.name][operator.version]
    
    if target_ocp_version in op_data["compatible_ocp"]:
        return "Compatible"
    elif target_ocp_version in op_data["incompatible_ocp"]:
        recommended = op_data.get("recommended_version_for_" + target_ocp_version)
        return f"Incompatible - Upgrade to {recommended}"
    else:
        return "Unknown"
```

---

#### **Breaking Changes Detector**

**Deprecated API Database:**
```json
{
  "kubernetes_apis": {
    "networking.k8s.io/v1beta1": {
      "deprecated_in": "1.19",
      "removed_in": "1.22",
      "ocp_removed": "4.16",
      "replacement": "networking.k8s.io/v1"
    }
  }
}
```

**Detection:**
1. Scan all CRs in cluster
2. Check API versions against deprecated API database
3. Flag resources using deprecated APIs
4. Provide migration path

---

#### **Risk Scorer**

**Risk Calculation:**
```python
def calculate_risk(cluster_state, target_ocp):
    risk_score = 0
    factors = []
    
    # Incompatible operators (high risk)
    incompatible = count_incompatible_operators(cluster_state, target_ocp)
    risk_score += incompatible * 20
    factors.append(f"{incompatible} incompatible operators")
    
    # Deprecated APIs (medium risk)
    deprecated = count_deprecated_apis(cluster_state)
    risk_score += deprecated * 10
    factors.append(f"{deprecated} deprecated APIs")
    
    # Circular dependencies (critical risk)
    cycles = detect_circular_dependencies(cluster_state)
    risk_score += len(cycles) * 30
    
    # Complex dependency chains (low risk)
    long_chains = count_long_dependency_chains(cluster_state)
    risk_score += long_chains * 5
    
    # Normalize to 0-100
    risk_score = min(risk_score, 100)
    
    return {
        "score": risk_score,
        "level": categorize_risk(risk_score),
        "factors": factors
    }
```

**Risk Categories:**
- 0-25: Low Risk ✅
- 26-50: Medium Risk ⚠️
- 51-75: High Risk ⚠️⚠️
- 76-100: Critical Risk ❌

---

#### **Upgrade Sequence Generator**

**Algorithm:**
```python
def generate_upgrade_sequence(cluster_state, target_ocp):
    sequence = []
    
    # 1. Operators that need upgrade
    incompatible_ops = get_incompatible_operators(cluster_state, target_ocp)
    for op in incompatible_ops:
        recommended_version = get_recommended_version(op, target_ocp)
        sequence.append({
            "step": f"Upgrade {op.name}",
            "from_version": op.version,
            "to_version": recommended_version,
            "estimated_time": "15-20 min"
        })
    
    # 2. API migrations
    deprecated_apis = get_deprecated_apis(cluster_state)
    for api in deprecated_apis:
        sequence.append({
            "step": f"Migrate {api.kind} from {api.old_version} to {api.new_version}",
            "estimated_time": "10-15 min"
        })
    
    # 3. Pre-upgrade validation
    sequence.append({
        "step": "Run oc adm upgrade --dry-run",
        "estimated_time": "5 min"
    })
    
    # 4. OCP upgrade
    sequence.append({
        "step": f"Upgrade OCP to {target_ocp}",
        "estimated_time": "60-90 min"
    })
    
    return sequence
```

---

### **4. AI/ML Layer**

#### **Ollama Integration**

**Use Cases:**
1. **Impact Prediction**
   - Input: Operator degradation info
   - Output: "This degradation causes 40% slower API responses"

2. **Remediation Suggestions**
   - Input: Error logs, cluster state
   - Output: Step-by-step fix instructions

3. **Root Cause Analysis**
   - Input: Stuck upgrade symptoms
   - Output: "Upgrade stuck because operator X waiting for CRD Y"

**Example:**
```python
def predict_impact(operator, issue):
    prompt = f"""
    Operator: {operator.name}
    Issue: {issue}
    Cluster Version: {cluster.ocp_version}
    
    Predict the impact of this issue on cluster operations.
    Provide specific consequences and affected components.
    """
    
    response = ollama.generate(model="granite", prompt=prompt)
    return response
```

---

### **5. Output Layer**

#### **CLI Output**
- Text-based dependency tree
- Risk score summary
- Upgrade sequence list
- Color-coded warnings

#### **Web Dashboard**
- Interactive dependency graph (D3.js)
- Upgrade impact visualization
- Risk score meters
- Step-by-step upgrade wizard

#### **Reports**
- JSON export (machine-readable)
- PDF reports (human-readable)
- Attach to Salesforce cases

---

## 🔄 **Data Flow**

### **Scenario: Analyze Upgrade Impact**

```
1. User provides must-gather
   ↓
2. Must-gather Parser extracts operator data
   ↓
3. Data Model populated with ClusterState
   ↓
4. Dependency Graph Builder creates graph
   ↓
5. Upgrade Compatibility Checker validates operators
   ↓
6. Breaking Changes Detector scans APIs
   ↓
7. Risk Scorer calculates upgrade risk
   ↓
8. Upgrade Sequence Generator creates plan
   ↓
9. AI Layer predicts impact (optional)
   ↓
10. Output: Web dashboard shows results
```

---

## 🛡️ **Security & Privacy**

- **100% Offline**: No external API calls (except optional Ollama on localhost)
- **No PII**: Sanitize cluster names, namespaces if needed
- **Read-only**: Never modifies cluster state (unless explicit simulation mode)
- **Local Processing**: All analysis runs locally

---

## 🚀 **Performance**

### **Expected Performance:**

- **Must-gather parsing**: 5-10 seconds (100MB archive)
- **Dependency graph generation**: 2-3 seconds (50 operators)
- **Upgrade compatibility check**: 1-2 seconds (50 operators)
- **Risk calculation**: <1 second
- **Full analysis**: <15 seconds total

### **Scalability:**

- Tested with: 100+ operators, 500+ CRDs
- Memory usage: <500MB
- Supports clusters with 1000+ namespaces

---

## 📚 **Reference Data**

### **Required Databases:**

1. **OCP Version Compatibility**
   - Maps OCP versions to supported operator versions
   - Updated quarterly

2. **Deprecated APIs**
   - Kubernetes API deprecation timeline
   - OCP-specific API changes

3. **Known Issues**
   - Common operator issues
   - Known upgrade blockers
   - Links to Red Hat KCS articles

---

## 🔧 **Future Enhancements**

- **Live cluster monitoring**: Continuous compatibility tracking
- **Upgrade automation**: Auto-execute upgrade sequence (with approval)
- **Integration with OpenShift Console**: Web console plugin
- **Salesforce integration**: Auto-attach reports to cases
- **Multi-cluster analysis**: Compare operator versions across clusters
- **Custom rules engine**: User-defined upgrade policies

---

**Architecture designed for: Reliability, Performance, Scalability, Offline Operation**
