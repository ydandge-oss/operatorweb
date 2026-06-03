import { useState, useEffect } from 'react';
import {
  getOperatorCatalog,
  addOperatorToCatalog,
  deleteOperatorFromCatalog,
  getCompatibilityMatrix,
  addCompatibilityEntry,
  deleteCompatibilityEntry,
  getUpgradeRequirements,
  addUpgradeRequirement,
  getOCPVersions,
  getCategories
} from '../api/client';
import { Plus, Trash2, Save, Database, Grid, AlertTriangle } from 'lucide-react';

function AdminPanel() {
  const [activeTab, setActiveTab] = useState('operator');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  // Operator Catalog Form
  const [operatorForm, setOperatorForm] = useState({
    name: '',
    source: 'community',
    support: '',
    vendor: '',
    description: '',
    documentation: '',
    category: 'Other',
    deprecated: false,
    deprecation_note: '',
    note: ''
  });

  // Compatibility Matrix Form
  const [compatForm, setCompatForm] = useState({
    ocp_version: '4.21',
    operator_name: '',
    min_version: '',
    max_version: '',
    recommended: ''
  });

  // Upgrade Requirements Form
  const [upgradeForm, setUpgradeForm] = useState({
    operator_name: '',
    version_path: '',
    pre_upgrade_actions: '',
    breaking_changes: '',
    known_issues: '',
    estimated_downtime: '5-10 minutes',
    rollback_supported: true
  });

  const [ocpVersions, setOcpVersions] = useState([]);
  const [categories, setCategories] = useState([]);
  const [existingOperators, setExistingOperators] = useState([]);

  useEffect(() => {
    loadMetadata();
  }, []);

  const loadMetadata = async () => {
    try {
      const [versionsData, categoriesData, catalogData] = await Promise.all([
        getOCPVersions(),
        getCategories(),
        getOperatorCatalog()
      ]);
      setOcpVersions(versionsData.versions || []);
      setCategories(categoriesData.categories || []);
      setExistingOperators(Object.keys(catalogData.operators || {}));
    } catch (err) {
      console.error('Error loading metadata:', err);
    }
  };

  const showMessage = (text, type = 'success') => {
    setMessage({ text, type });
    setTimeout(() => setMessage(null), 5000);
  };

  const handleAddOperator = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await addOperatorToCatalog(operatorForm);
      showMessage(`Operator "${operatorForm.name}" saved successfully!`, 'success');
      // Reset form
      setOperatorForm({
        name: '',
        source: 'community',
        support: '',
        vendor: '',
        description: '',
        documentation: '',
        category: 'Other',
        deprecated: false,
        deprecation_note: '',
        note: ''
      });
      loadMetadata(); // Refresh operator list
    } catch (err) {
      showMessage(`Error: ${err.response?.data?.error || err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleAddCompatibility = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await addCompatibilityEntry(compatForm);
      showMessage(`Compatibility entry for "${compatForm.operator_name}" on OCP ${compatForm.ocp_version} saved!`, 'success');
      // Reset form
      setCompatForm({
        ocp_version: '4.21',
        operator_name: '',
        min_version: '',
        max_version: '',
        recommended: ''
      });
    } catch (err) {
      showMessage(`Error: ${err.response?.data?.error || err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleAddUpgradeRequirement = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = {
        ...upgradeForm,
        pre_upgrade_actions: upgradeForm.pre_upgrade_actions.split('\n').filter(x => x.trim()),
        breaking_changes: upgradeForm.breaking_changes.split('\n').filter(x => x.trim()),
        known_issues: upgradeForm.known_issues.split('\n').filter(x => x.trim())
      };
      await addUpgradeRequirement(data);
      showMessage(`Upgrade requirements for "${upgradeForm.operator_name}" saved!`, 'success');
      // Reset form
      setUpgradeForm({
        operator_name: '',
        version_path: '',
        pre_upgrade_actions: '',
        breaking_changes: '',
        known_issues: '',
        estimated_downtime: '5-10 minutes',
        rollback_supported: true
      });
    } catch (err) {
      showMessage(`Error: ${err.response?.data?.error || err.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Admin Panel - Data Management
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Manually add and manage operator catalog, compatibility matrix, and upgrade requirements
          </p>
        </div>

        {/* Message Banner */}
        {message && (
          <div className={`mb-6 p-4 rounded-lg ${
            message.type === 'success'
              ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 text-green-800 dark:text-green-200'
              : 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-800 dark:text-red-200'
          }`}>
            {message.text}
          </div>
        )}

        {/* Tabs */}
        <div className="mb-6 border-b border-gray-200 dark:border-gray-700">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('operator')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'operator'
                  ? 'border-indigo-500 text-indigo-600 dark:text-indigo-400'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <Database className="inline-block w-5 h-5 mr-2" />
              Operator Catalog
            </button>
            <button
              onClick={() => setActiveTab('compatibility')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'compatibility'
                  ? 'border-indigo-500 text-indigo-600 dark:text-indigo-400'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <Grid className="inline-block w-5 h-5 mr-2" />
              Compatibility Matrix
            </button>
            <button
              onClick={() => setActiveTab('upgrade')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'upgrade'
                  ? 'border-indigo-500 text-indigo-600 dark:text-indigo-400'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <AlertTriangle className="inline-block w-5 h-5 mr-2" />
              Upgrade Requirements
            </button>
          </nav>
        </div>

        {/* Operator Catalog Tab */}
        {activeTab === 'operator' && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
              <Plus className="w-5 h-5 mr-2" />
              Add/Update Operator in Catalog
            </h2>

            <form onSubmit={handleAddOperator} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Operator Name */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Operator Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={operatorForm.name}
                    onChange={(e) => setOperatorForm({...operatorForm, name: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="Red Hat OpenShift Pipelines"
                  />
                </div>

                {/* Source */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Source *
                  </label>
                  <select
                    value={operatorForm.source}
                    onChange={(e) => setOperatorForm({...operatorForm, source: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  >
                    <option value="redhat">Red Hat</option>
                    <option value="certified">Certified</option>
                    <option value="community">Community</option>
                    <option value="marketplace">Marketplace</option>
                  </select>
                </div>

                {/* Category */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Category
                  </label>
                  <select
                    value={operatorForm.category}
                    onChange={(e) => setOperatorForm({...operatorForm, category: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  >
                    {categories.map(cat => (
                      <option key={cat} value={cat}>{cat}</option>
                    ))}
                  </select>
                </div>

                {/* Support */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Support Level
                  </label>
                  <input
                    type="text"
                    value={operatorForm.support}
                    onChange={(e) => setOperatorForm({...operatorForm, support: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="Red Hat Supported"
                  />
                </div>

                {/* Vendor (for certified) */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Vendor (for Certified operators)
                  </label>
                  <input
                    type="text"
                    value={operatorForm.vendor}
                    onChange={(e) => setOperatorForm({...operatorForm, vendor: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="NVIDIA, Crunchy Data, etc."
                  />
                </div>

                {/* Documentation URL */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Documentation URL
                  </label>
                  <input
                    type="url"
                    value={operatorForm.documentation}
                    onChange={(e) => setOperatorForm({...operatorForm, documentation: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="https://docs.openshift.com/..."
                  />
                </div>
              </div>

              {/* Description */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Description
                </label>
                <textarea
                  rows="3"
                  value={operatorForm.description}
                  onChange={(e) => setOperatorForm({...operatorForm, description: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  placeholder="Brief description of the operator..."
                />
              </div>

              {/* Note */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Note (e.g., migration recommendations)
                </label>
                <input
                  type="text"
                  value={operatorForm.note}
                  onChange={(e) => setOperatorForm({...operatorForm, note: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  placeholder="Consider migrating to..."
                />
              </div>

              {/* Deprecated */}
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="deprecated"
                  checked={operatorForm.deprecated}
                  onChange={(e) => setOperatorForm({...operatorForm, deprecated: e.target.checked})}
                  className="w-4 h-4 text-indigo-600 rounded"
                />
                <label htmlFor="deprecated" className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  Mark as Deprecated
                </label>
              </div>

              {operatorForm.deprecated && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Deprecation Note
                  </label>
                  <input
                    type="text"
                    value={operatorForm.deprecation_note}
                    onChange={(e) => setOperatorForm({...operatorForm, deprecation_note: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="Reason for deprecation..."
                  />
                </div>
              )}

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading}
                className="w-full md:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white rounded-lg font-medium flex items-center justify-center"
              >
                <Save className="w-5 h-5 mr-2" />
                {loading ? 'Saving...' : 'Save Operator'}
              </button>
            </form>
          </div>
        )}

        {/* Compatibility Matrix Tab */}
        {activeTab === 'compatibility' && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
              <Plus className="w-5 h-5 mr-2" />
              Add/Update Compatibility Entry
            </h2>

            <form onSubmit={handleAddCompatibility} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* OCP Version */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    OpenShift Version *
                  </label>
                  <select
                    value={compatForm.ocp_version}
                    onChange={(e) => setCompatForm({...compatForm, ocp_version: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  >
                    {ocpVersions.map(ver => (
                      <option key={ver} value={ver}>OpenShift {ver}</option>
                    ))}
                  </select>
                </div>

                {/* Operator Name */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Operator Name *
                  </label>
                  <input
                    type="text"
                    required
                    list="existing-operators"
                    value={compatForm.operator_name}
                    onChange={(e) => setCompatForm({...compatForm, operator_name: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="Red Hat OpenShift Pipelines"
                  />
                  <datalist id="existing-operators">
                    {existingOperators.map(op => (
                      <option key={op} value={op} />
                    ))}
                  </datalist>
                </div>

                {/* Min Version */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Minimum Version
                  </label>
                  <input
                    type="text"
                    value={compatForm.min_version}
                    onChange={(e) => setCompatForm({...compatForm, min_version: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="1.0.0"
                  />
                </div>

                {/* Max Version */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Maximum Version
                  </label>
                  <input
                    type="text"
                    value={compatForm.max_version}
                    onChange={(e) => setCompatForm({...compatForm, max_version: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="2.0.0"
                  />
                </div>

                {/* Recommended Version */}
                <div className="md:col-span-2">
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Recommended Version *
                  </label>
                  <input
                    type="text"
                    required
                    value={compatForm.recommended}
                    onChange={(e) => setCompatForm({...compatForm, recommended: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="1.5.0"
                  />
                </div>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading}
                className="w-full md:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white rounded-lg font-medium flex items-center justify-center"
              >
                <Save className="w-5 h-5 mr-2" />
                {loading ? 'Saving...' : 'Save Compatibility Entry'}
              </button>
            </form>
          </div>
        )}

        {/* Upgrade Requirements Tab */}
        {activeTab === 'upgrade' && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
              <Plus className="w-5 h-5 mr-2" />
              Add/Update Upgrade Requirements
            </h2>

            <form onSubmit={handleAddUpgradeRequirement} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Operator Name */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Operator Name *
                  </label>
                  <input
                    type="text"
                    required
                    list="existing-operators"
                    value={upgradeForm.operator_name}
                    onChange={(e) => setUpgradeForm({...upgradeForm, operator_name: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="Red Hat OpenShift Logging"
                  />
                </div>

                {/* Version Path */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Version Path *
                  </label>
                  <input
                    type="text"
                    required
                    value={upgradeForm.version_path}
                    onChange={(e) => setUpgradeForm({...upgradeForm, version_path: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="v5.4->v5.9"
                  />
                </div>

                {/* Estimated Downtime */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Estimated Downtime
                  </label>
                  <input
                    type="text"
                    value={upgradeForm.estimated_downtime}
                    onChange={(e) => setUpgradeForm({...upgradeForm, estimated_downtime: e.target.value})}
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    placeholder="5-10 minutes"
                  />
                </div>

                {/* Rollback Supported */}
                <div className="flex items-center space-x-2 pt-8">
                  <input
                    type="checkbox"
                    id="rollback"
                    checked={upgradeForm.rollback_supported}
                    onChange={(e) => setUpgradeForm({...upgradeForm, rollback_supported: e.target.checked})}
                    className="w-4 h-4 text-indigo-600 rounded"
                  />
                  <label htmlFor="rollback" className="text-sm font-medium text-gray-700 dark:text-gray-300">
                    Rollback Supported
                  </label>
                </div>
              </div>

              {/* Pre-upgrade Actions */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Pre-upgrade Actions (one per line)
                </label>
                <textarea
                  rows="4"
                  value={upgradeForm.pre_upgrade_actions}
                  onChange={(e) => setUpgradeForm({...upgradeForm, pre_upgrade_actions: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white font-mono text-sm"
                  placeholder="Backup existing data&#10;Check storage capacity&#10;Verify cluster health"
                />
              </div>

              {/* Breaking Changes */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Breaking Changes (one per line)
                </label>
                <textarea
                  rows="4"
                  value={upgradeForm.breaking_changes}
                  onChange={(e) => setUpgradeForm({...upgradeForm, breaking_changes: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white font-mono text-sm"
                  placeholder="API v1 deprecated, use v2&#10;Configuration format changed"
                />
              </div>

              {/* Known Issues */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Known Issues (one per line)
                </label>
                <textarea
                  rows="4"
                  value={upgradeForm.known_issues}
                  onChange={(e) => setUpgradeForm({...upgradeForm, known_issues: e.target.value})}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white font-mono text-sm"
                  placeholder="Known bug in version X.Y&#10;Workaround: apply patch ABC"
                />
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading}
                className="w-full md:w-auto px-6 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white rounded-lg font-medium flex items-center justify-center"
              >
                <Save className="w-5 h-5 mr-2" />
                {loading ? 'Saving...' : 'Save Upgrade Requirements'}
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}

export default AdminPanel;
