# Admin Panel - Data Management Guide

## 🎯 Overview

The Admin Panel provides a user-friendly interface to manually add and manage operator data without editing JSON files directly.

**Access:** http://localhost:5173/admin

---

## ✨ Features

### 1. **Operator Catalog Management**
Add or update operators in the catalog with full metadata.

**Fields:**
- **Operator Name*** (required) - Full name like "Red Hat OpenShift Pipelines"
- **Source*** - redhat, certified, community, or marketplace
- **Category** - Observability, CI/CD, Storage, Security, etc.
- **Support Level** - e.g., "Red Hat Supported"
- **Vendor** - For certified operators (e.g., "NVIDIA", "Crunchy Data")
- **Documentation URL** - Link to official docs
- **Description** - Brief description of the operator
- **Note** - Additional notes (migration recommendations, etc.)
- **Deprecated** - Checkbox to mark as deprecated
- **Deprecation Note** - Reason for deprecation

**Example Entry:**
```
Name: My Custom Operator
Source: community
Category: Storage
Support: Community supported
Description: Custom storage operator for OpenShift
Documentation: https://github.com/myorg/my-operator
```

---

### 2. **Compatibility Matrix Management**
Define which operator versions work with which OpenShift versions.

**Fields:**
- **OpenShift Version*** (required) - Select from 4.14-4.21
- **Operator Name*** (required) - Autocomplete from existing operators
- **Minimum Version** - Lowest compatible version
- **Maximum Version** - Highest tested version
- **Recommended Version*** (required) - Best version for this OCP release

**Example Entry:**
```
OpenShift Version: 4.21
Operator Name: My Custom Operator
Minimum Version: 1.0.0
Maximum Version: 2.0.0
Recommended Version: 1.5.0
```

**What This Means:**
- For OCP 4.21, version 1.5.0 is recommended
- Versions 1.0.0 to 2.0.0 are compatible
- Versions below 1.0.0 will show as incompatible

---

### 3. **Upgrade Requirements Management**
Document pre-upgrade actions, breaking changes, and known issues.

**Fields:**
- **Operator Name*** (required) - The operator being upgraded
- **Version Path*** (required) - Format: `v1.0->v2.0`
- **Pre-upgrade Actions** - One per line, things to do before upgrading
- **Breaking Changes** - One per line, changes that break compatibility
- **Known Issues** - One per line, known bugs or workarounds
- **Estimated Downtime** - e.g., "5-10 minutes"
- **Rollback Supported** - Checkbox if rollback is possible

**Example Entry:**
```
Operator Name: My Custom Operator
Version Path: v1.0->v2.0
Pre-upgrade Actions:
  Backup existing data
  Check storage capacity
  Verify cluster health
Breaking Changes:
  API v1 deprecated, use v2
  Configuration format changed
Known Issues:
  Bug #123: Restart required after upgrade
Estimated Downtime: 10-15 minutes
Rollback Supported: ✓ Yes
```

---

## 🚀 How to Use

### Adding a New Operator

1. **Go to Admin Panel** - Click "Admin" in the navbar or visit http://localhost:5173/admin
2. **Select "Operator Catalog" tab** (should be selected by default)
3. **Fill in the form:**
   - Enter operator name
   - Select source (Red Hat/Certified/Community/Marketplace)
   - Choose category
   - Add description, documentation, etc.
4. **Click "Save Operator"**
5. **Success!** - You'll see a green message confirming the save

### Adding Compatibility for New OpenShift Version

1. **Go to "Compatibility Matrix" tab**
2. **Fill in the form:**
   - Select OpenShift version (e.g., 4.21)
   - Enter operator name (use autocomplete)
   - Set min, max, and recommended versions
3. **Click "Save Compatibility Entry"**
4. **Repeat** for all operators you want to add for this OCP version

### Adding Upgrade Requirements

1. **Go to "Upgrade Requirements" tab**
2. **Fill in the form:**
   - Enter operator name
   - Enter version path (e.g., `v5.4->v5.9`)
   - List pre-upgrade actions (one per line)
   - List breaking changes (one per line)
   - List known issues (one per line)
   - Set estimated downtime
   - Check rollback support if applicable
3. **Click "Save Upgrade Requirements"**

---

## 📁 Where Data is Saved

All data is saved to JSON files:

- **Operator Catalog:** `/home/ydandge/operatorweb/data/reference-data/operator_catalog.json`
- **Compatibility Matrix:** `/home/ydandge/operatorweb/data/reference-data/compatibility_matrix.json`
- **Upgrade Requirements:** `/home/ydandge/operatorweb/data/reference-data/upgrade_requirements.json`

Changes are **immediately saved** and will be available in the upgrade checker.

---

## 🔧 Backend API Endpoints

For advanced users or automation:

### Operator Catalog
- **GET** `/api/admin/operator-catalog` - Get all operators
- **POST** `/api/admin/operator-catalog` - Add/update operator
- **DELETE** `/api/admin/operator-catalog/<name>` - Delete operator

### Compatibility Matrix
- **GET** `/api/admin/compatibility-matrix` - Get full matrix
- **POST** `/api/admin/compatibility-matrix` - Add/update entry
- **DELETE** `/api/admin/compatibility-matrix/<ocp>/<operator>` - Delete entry

### Upgrade Requirements
- **GET** `/api/admin/upgrade-requirements` - Get all requirements
- **POST** `/api/admin/upgrade-requirements` - Add/update requirement

### Helpers
- **GET** `/api/admin/ocp-versions` - Get list of OCP versions
- **GET** `/api/admin/categories` - Get list of categories

---

## 💡 Tips

1. **Use Autocomplete** - When adding compatibility or upgrade requirements, the operator name field has autocomplete from existing operators
2. **One Entry at a Time** - Add one operator/version at a time for better control
3. **Test Your Changes** - After adding data, upload a must-gather and check the upgrade checker to verify
4. **Backup Before Bulk Changes** - If you're making many changes, backup the JSON files first
5. **Version Format** - Use semantic versioning (1.0.0, 2.5.1, etc.) for consistency

---

## ✅ Example Workflow: Adding a Brand New Operator

Let's say you want to add "My Custom Storage Operator":

### Step 1: Add to Catalog
```
Tab: Operator Catalog
Name: My Custom Storage Operator
Source: community
Category: Storage
Support: Community supported
Description: Custom S3-compatible storage operator
Documentation: https://github.com/myorg/storage-operator
Click "Save Operator"
```

### Step 2: Add Compatibility for OCP 4.21
```
Tab: Compatibility Matrix
OpenShift Version: 4.21
Operator Name: My Custom Storage Operator
Min Version: 1.0.0
Recommended: 1.2.0
Click "Save Compatibility Entry"
```

### Step 3: Add Compatibility for OCP 4.20
```
(Same as Step 2, but select OCP 4.20)
Recommended: 1.1.0
Click "Save Compatibility Entry"
```

### Step 4: Add Upgrade Requirements
```
Tab: Upgrade Requirements
Operator Name: My Custom Storage Operator
Version Path: v1.0->v1.2
Pre-upgrade Actions:
  Backup all storage volumes
  Check storage quota
Breaking Changes:
  S3 API v1 removed, use v2
Estimated Downtime: 15-20 minutes
Rollback Supported: ✓
Click "Save Upgrade Requirements"
```

### Step 5: Test
```
1. Upload a must-gather with your operator
2. Go to Upgrade Check
3. Select OCP 4.21
4. Verify your operator shows up with correct compatibility
```

---

## 🎉 Success!

You now have a complete manual data entry system for managing operator data without touching JSON files directly!

**Access the Admin Panel:** http://localhost:5173/admin
