# EasyKCS - Quick Reference Card

**Location:** `/home/ydandge/operatorweb/`

---

## ⚡ Quick Commands

### Interactive Mode (Easiest)
```bash
cd /home/ydandge/operatorweb
./easykcs -i
```

### Template Mode (Fast)
```bash
# NFD CrashLoopBackOff
./easykcs --template nfd-crashloop --ocp-version 4.19

# Logging issues
./easykcs --template logging-crashloop --ocp-version 4.18

# Service Mesh
./easykcs --template servicemesh-degraded --ocp-version 4.17

# ODF issues
./easykcs --template odf-not-ready --ocp-version 4.19
```

### Custom KCS
```bash
./easykcs \
  --operator <name> \
  --issue "<description>" \
  --ocp-version <version>
```

### Full Example
```bash
./easykcs \
  --operator nfd \
  --issue "pods in CrashLoopBackOff after upgrade" \
  --ocp-version 4.19 \
  --pod-name nfd-master-64567865b9-7vd4d \
  --namespace openshift-nfd \
  --error-message "Startup probe error: connection refused"
```

---

## 📋 Available Templates

| Template | Use For | OCP Version |
|----------|---------|-------------|
| `nfd-crashloop` | NFD master pod crashes | 4.19+ |
| `logging-crashloop` | Logging operator issues | 4.14+ |
| `servicemesh-degraded` | Service Mesh degraded | 4.14+ |
| `odf-not-ready` | ODF StorageCluster issues | 4.14+ |

---

## 📂 Output Location

```
/home/ydandge/operatorweb/kcs_output/
```

---

## 🎯 Common Operators

| Operator | Namespace | CR Type |
|----------|-----------|---------|
| nfd | openshift-nfd | NodeFeatureDiscovery |
| logging | openshift-logging | ClusterLogging |
| servicemesh | openshift-operators | ServiceMeshControlPlane |
| odf | openshift-storage | StorageCluster |
| pipelines | openshift-pipelines | TektonConfig |
| gitops | openshift-gitops | ArgoCD |

---

## 💡 Pro Tips

1. **Use templates** for known issues - saves time
2. **Include pod names** - makes diagnostics easier
3. **Add error messages** - helps root cause analysis
4. **Review before publishing** - always validate
5. **Test resolution** - verify steps work

---

## 🔧 Options

| Flag | Description |
|------|-------------|
| `-i, --interactive` | Interactive mode |
| `-t, --template` | Use predefined template |
| `-o, --operator` | Operator name |
| `--issue` | Issue description |
| `--ocp-version` | OpenShift version |
| `--pod-name` | Pod name |
| `--namespace` | Namespace |
| `--error-message` | Error message |
| `--no-ai` | Disable AI assistance |
| `--help` | Show help |

---

## 📚 Documentation

- **Full Guide:** `EASYKCS_GUIDE.md`
- **Examples:** `kcs_examples/`
- **Script:** `scripts/easykcs.py`

---

## 🚨 Troubleshooting

### Tool won't run
```bash
chmod +x /home/ydandge/operatorweb/easykcs
```

### AI not working
```bash
# Disable AI
./easykcs --no-ai -i
```

### Missing operator data
```bash
python3 scripts/update_operator_catalog.py
```

---

**Quick Start:** `./easykcs -i`

**Full Guide:** `cat EASYKCS_GUIDE.md`
