# Upgrade Checker Enhancement Guide

## What's New

The upgrade checker now provides comprehensive upgrade guidance including:

### ✨ New Features

1. **Current → Target Version Display**
   - Shows exactly which version you're on and which version you need
   - Visual arrows indicate upgrade path
   - Color-coded version badges

2. **Pre-Upgrade Actions Required**
   - Step-by-step checklist of actions to take BEFORE upgrading
   - Specific to each operator and upgrade path
   - Examples: Backup CRs, verify cluster health, check storage

3. **Breaking Changes Warnings**
   - Highlights API changes, deprecated features
   - Shows what will stop working after upgrade
   - Color-coded orange for visibility

4. **Known Issues**
   - Lists known problems with specific upgrade paths
   - Helps you prepare for common pitfalls
   - Includes workarounds where applicable

5. **Estimated Downtime**
   - Shows expected downtime per operator
   - Helps plan maintenance windows
   - Varies by operator complexity

6. **Rollback Support Indicator**
   - Shows whether you can rollback if upgrade fails
   - Critical for planning upgrade strategy
   - Green = rollback supported, Red = no rollback

7. **General Requirements Section**
   - Universal upgrade best practices
   - Three phases: Before / During / After
   - Applies to all operator upgrades

8. **Expandable Details**
   - Click "Show upgrade details" to expand
   - Keeps UI clean while providing deep information
   - Per-operator detailed guidance

## How to Use

### 1. Select Target OpenShift Version

```
Target OpenShift Version: [Dropdown: 4.14, 4.15, 4.16, 4.17, 4.18]
```

Choose the OpenShift version you plan to upgrade to.

### 2. Review Overall Status

The upgrade checker shows:
- **Readiness Score** (0-100%) - Overall upgrade readiness
- **Overall Status**:
  - 🟢 **Ready** - All operators compatible
  - 🟡 **Needs Attention** - Some upgrades recommended
  - 🔴 **Blocked** - Critical incompatibilities exist

### 3. Review Operator Categories

#### 🔴 Incompatible Operators - Must Upgrade
These operators MUST be upgraded before OpenShift upgrade:
- Shows current vs target version
- Lists pre-upgrade actions required
- Displays breaking changes
- Shows estimated downtime

**Example:**
```
Red Hat OpenShift Logging
v5.4.0 → v5.8.0
⚠️ Required

Pre-Upgrade Actions Required:
✓ Backup existing Elasticsearch indices
✓ Verify ClusterLogging CR is in Ready state
✓ Check available storage for log retention

Breaking Changes:
⚠️ Elasticsearch deprecated in favor of LokiStack

🕒 10-15 minutes  |  🔄 Rollback supported
```

#### 🟡 Operators Recommended for Upgrade
These operators meet minimum requirements but upgrade is recommended:
- Current version works but newer version recommended
- May have new features or bug fixes
- Should be upgraded for best experience

#### 🟢 Compatible Operators - Ready
These operators are already at recommended versions:
- No action needed
- Ready for OpenShift upgrade

#### ❓ Unknown Compatibility
Operators not in the compatibility matrix:
- Manual research needed
- Check vendor documentation

### 4. Expand Operator Details

Click "▶ Show upgrade details" on any operator to see:

1. **Pre-Upgrade Actions** - What to do before upgrading
2. **Breaking Changes** - What will change/break
3. **Known Issues** - Known problems and workarounds

### 5. Review General Requirements

The blue section at the top shows universal requirements:

**Before Any Upgrade:**
- Backup all operator Custom Resources (CRs)
- Verify cluster health
- Test in non-production first
- Review release notes

**During Upgrade:**
- Monitor operator logs
- Watch pod status
- Check for alerts

**After Upgrade:**
- Verify operator phase
- Run smoke tests
- Monitor for 24-48 hours

## Example Workflow

### Scenario: Upgrading from OpenShift 4.15 to 4.18

1. **Upload must-gather** from your 4.15 cluster

2. **Navigate to Upgrade Check** section

3. **Select target version**: 4.18

4. **Review overall status**:
   - Readiness Score: 65%
   - Status: Needs Attention
   - 2 incompatible, 3 need upgrade, 5 compatible

5. **Fix Incompatible Operators** (🔴):

   **OpenShift Logging (v5.5.0 → v5.8.0)**
   - Expand details
   - Read pre-upgrade actions:
     - ✓ Migrate from Elasticsearch to LokiStack
     - ✓ Update log forwarding configs
     - ✓ Test new Loki query syntax
   - Note breaking change: "Elasticsearch deprecated"
   - Plan 10-15 minute downtime
   - Execute pre-upgrade actions
   - Upgrade operator to 5.8.0

   **Service Mesh (v2.3.0 → v2.5.0)**
   - Read pre-upgrade actions:
     - ✓ Migrate to WasmPlugin for extensions
     - ✓ Update mTLS configurations
   - Note: "No rollback support"
   - Test in dev first!

6. **Upgrade Recommended Operators** (🟡):
   - Optional but recommended
   - Lower risk than incompatible ones

7. **Verify Compatible Operators** (🟢):
   - Already good to go
   - No action needed

8. **Re-run upgrade check**:
   - All operators should be green
   - Readiness score should be 100%

9. **Proceed with OpenShift upgrade**

## Data Files

### Compatibility Matrix
`/home/ydandge/operatorweb/data/reference-data/compatibility_matrix.json`

Defines which operator versions are compatible with which OpenShift versions:
- min_version: Minimum required version
- max_version: Maximum tested version
- recommended: Recommended version

### Upgrade Requirements
`/home/ydandge/operatorweb/data/reference-data/upgrade_requirements.json`

Defines upgrade guidance for specific operator version transitions:
- pre_upgrade_actions: Steps to take before upgrade
- breaking_changes: API/feature changes
- known_issues: Known problems
- estimated_downtime: Expected downtime
- rollback_supported: Whether rollback is possible

## Adding New Operators

To add upgrade guidance for a new operator:

1. **Add to compatibility_matrix.json**:
```json
"4.18": {
  "operators": {
    "Your Operator Name": {
      "min_version": "1.0.0",
      "max_version": null,
      "recommended": "1.2.0"
    }
  }
}
```

2. **Add to upgrade_requirements.json**:
```json
"Your Operator Name": {
  "1.0.0->1.2.0": {
    "pre_upgrade_actions": [
      "Backup operator CRs",
      "Check cluster resources"
    ],
    "breaking_changes": [
      "API v1alpha1 removed"
    ],
    "known_issues": [],
    "estimated_downtime": "5-10 minutes",
    "rollback_supported": true
  }
}
```

3. **Restart backend** to load new data

## API Response Structure

The enhanced `/api/upgrade-check/<upload_id>?target=4.18` now returns:

```json
{
  "operators": {
    "incompatible": [{
      "name": "...",
      "current_version": "5.4.0",
      "target_version": "5.8.0",
      "pre_upgrade_actions": [...],
      "breaking_changes": [...],
      "known_issues": [...],
      "estimated_downtime": "10-15 minutes",
      "rollback_supported": true
    }],
    "needs_upgrade": [...],
    "compatible": [...],
    "unknown": [...]
  },
  "general_requirements": {
    "before_any_upgrade": [...],
    "during_upgrade": [...],
    "after_upgrade": [...]
  },
  "upgrade_path_summary": {
    "total_operators": 10,
    "operators_requiring_action": 5,
    "critical_blockers": 2,
    "has_breaking_changes": true
  }
}
```

## Benefits

1. **Actionable Guidance** - Know exactly what to do before upgrading
2. **Risk Assessment** - Understand breaking changes and rollback options
3. **Time Planning** - Estimate downtime and plan maintenance windows
4. **Complete Picture** - See all operators and their upgrade paths
5. **Confidence** - Upgrade with knowledge of what to expect

## Testing

```bash
# Start backend
cd /home/ydandge/operatorweb
source venv/bin/activate
python src/backend/app.py

# Start frontend
cd /home/ydandge/operatorweb/frontend
npm run dev

# Open browser
http://localhost:5173

# Upload must-gather
# Navigate to "Upgrade Check" section
# Select target version (e.g., 4.18)
# Click on operators to expand details
```

## Troubleshooting

**Upgrade requirements not showing?**
- Check `/home/ydandge/operatorweb/data/reference-data/upgrade_requirements.json` exists
- Check backend logs for file loading errors
- Verify JSON syntax is valid

**Versions not matching?**
- Upgrade requirements use exact version matching
- Update upgrade_requirements.json with your version paths

**Empty pre-upgrade actions?**
- Not all operator/version combinations have detailed guidance yet
- Add missing data to upgrade_requirements.json
