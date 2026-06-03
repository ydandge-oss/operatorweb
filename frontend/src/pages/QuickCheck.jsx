import { useState, useEffect } from 'react';
import { getOperatorCatalog, getCompatibilityMatrix, getOCPVersions, getOperatorCommands } from '../api/client';
import { Search, CheckCircle, XCircle, AlertTriangle, TrendingUp, ArrowRight, Terminal, Rocket, BookOpen } from 'lucide-react';
import { CommandList } from '../components/CommandBlock';
import InstallationTabs from '../components/InstallationTabs';
import DisconnectedInstallation from '../components/DisconnectedInstallation';

function QuickCheck() {
  const [operatorName, setOperatorName] = useState('');
  const [currentVersion, setCurrentVersion] = useState('');
  const [targetOCP, setTargetOCP] = useState('4.21');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [operatorList, setOperatorList] = useState([]);
  const [ocpVersions, setOcpVersions] = useState([]);
  const [catalog, setCatalog] = useState({});
  const [matrix, setMatrix] = useState({});
  const [operatorCommands, setOperatorCommands] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [catalogData, matrixData, versionsData] = await Promise.all([
        getOperatorCatalog(),
        getCompatibilityMatrix(),
        getOCPVersions()
      ]);

      setCatalog(catalogData.operators || {});
      setMatrix(matrixData.ocp_versions || {});
      setOperatorList(Object.keys(catalogData.operators || {}));
      setOcpVersions(versionsData.versions || []);
    } catch (err) {
      console.error('Error loading data:', err);
    }
  };

  const compareVersions = (v1, v2) => {
    if (!v1 || !v2) return 0;

    // Normalize versions by removing prefixes and suffixes
    const normalize = (v) => {
      return v.replace(/^v/, '')
             .replace(/-snapshot$/, '')
             .replace(/-rc.*$/, '')
             .replace(/-beta.*$/, '')
             .replace(/-alpha.*$/, '');
    };

    const parts1 = normalize(v1).split('.').map(Number);
    const parts2 = normalize(v2).split('.').map(Number);

    for (let i = 0; i < Math.max(parts1.length, parts2.length); i++) {
      const p1 = parts1[i] || 0;
      const p2 = parts2[i] || 0;
      if (p1 > p2) return 1;
      if (p1 < p2) return -1;
    }
    return 0;
  };

  const handleCheck = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // Get operator info
      const operatorInfo = catalog[operatorName];
      if (!operatorInfo) {
        setError(`Operator "${operatorName}" not found in catalog. Please check the spelling or add it via Admin Panel.`);
        setLoading(false);
        return;
      }

      // Get compatibility for target OCP version
      const ocpCompat = matrix[targetOCP];
      if (!ocpCompat) {
        setError(`OpenShift ${targetOCP} not found in compatibility matrix.`);
        setLoading(false);
        return;
      }

      const operatorCompat = ocpCompat.operators[operatorName];
      if (!operatorCompat) {
        setError(`No compatibility data for "${operatorName}" on OpenShift ${targetOCP}.`);
        setLoading(false);
        return;
      }

      // Normalize current version
      const normalizedCurrent = currentVersion.replace(/^v/, '');

      // Check compatibility
      const minVersion = operatorCompat.min_version;
      const maxVersion = operatorCompat.max_version;
      const recommended = operatorCompat.recommended;

      let status = 'unknown';
      let statusMessage = '';
      let upgradeNeeded = false;
      let upgradePath = null;

      // Compare versions
      const vsMin = minVersion ? compareVersions(normalizedCurrent, minVersion) : 1;
      const vsMax = maxVersion ? compareVersions(normalizedCurrent, maxVersion) : -1;
      const vsRec = recommended ? compareVersions(normalizedCurrent, recommended) : 0;

      if (minVersion && vsMin < 0) {
        // Below minimum
        status = 'incompatible';
        statusMessage = `Version ${currentVersion} is below the minimum required version ${minVersion} for OpenShift ${targetOCP}`;
        upgradeNeeded = true;
        upgradePath = `${currentVersion} → ${recommended || minVersion}`;
      } else if (maxVersion && vsMax > 0) {
        // Above maximum
        status = 'warning';
        statusMessage = `Version ${currentVersion} is newer than the tested maximum ${maxVersion}. Compatibility not guaranteed.`;
      } else if (vsRec < 0) {
        // Below recommended but above minimum
        status = 'needs_upgrade';
        statusMessage = `Version ${currentVersion} is compatible but below the recommended version ${recommended}`;
        upgradeNeeded = true;
        upgradePath = `${currentVersion} → ${recommended}`;
      } else if (vsRec === 0) {
        // At recommended
        status = 'ready';
        statusMessage = `Version ${currentVersion} is at the recommended version for OpenShift ${targetOCP}`;
      } else {
        // Above recommended
        status = 'warning';
        statusMessage = `Version ${currentVersion} is newer than recommended ${recommended}. Verify compatibility.`;
      }

      // Find compatible OCP versions
      const compatibleVersions = [];
      for (const [ocpVer, ocpData] of Object.entries(matrix)) {
        const opData = ocpData.operators[operatorName];
        if (opData) {
          const vsMinOcp = opData.min_version ? compareVersions(normalizedCurrent, opData.min_version) : 1;
          const vsMaxOcp = opData.max_version ? compareVersions(normalizedCurrent, opData.max_version) : -1;

          if ((!opData.min_version || vsMinOcp >= 0) && (!opData.max_version || vsMaxOcp <= 0)) {
            compatibleVersions.push({
              version: ocpVer,
              recommended: opData.recommended,
              isRecommended: compareVersions(normalizedCurrent, opData.recommended) === 0
            });
          }
        }
      }

      setResult({
        operatorInfo,
        status,
        statusMessage,
        upgradeNeeded,
        upgradePath,
        currentVersion: normalizedCurrent,
        targetOCP,
        minVersion,
        maxVersion,
        recommended,
        compatibleVersions: compatibleVersions.sort((a, b) => compareVersions(a.version, b.version))
      });

      // Fetch operator commands
      try {
        const commands = await getOperatorCommands(operatorName);
        setOperatorCommands(commands);
      } catch (cmdErr) {
        console.warn('Could not load operator commands:', cmdErr);
        setOperatorCommands(null);
      }

    } catch (err) {
      setError(`Error checking compatibility: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = () => {
    if (!result) return null;

    switch (result.status) {
      case 'ready':
        return <CheckCircle className="w-12 h-12 text-green-600 dark:text-green-400" />;
      case 'needs_upgrade':
        return <TrendingUp className="w-12 h-12 text-yellow-600 dark:text-yellow-400" />;
      case 'warning':
        return <AlertTriangle className="w-12 h-12 text-orange-600 dark:text-orange-400" />;
      case 'incompatible':
        return <XCircle className="w-12 h-12 text-red-600 dark:text-red-400" />;
      default:
        return <AlertTriangle className="w-12 h-12 text-gray-600 dark:text-gray-400" />;
    }
  };

  const getStatusColor = () => {
    if (!result) return '';

    switch (result.status) {
      case 'ready':
        return 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800 text-green-800 dark:text-green-200';
      case 'needs_upgrade':
        return 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800 text-yellow-800 dark:text-yellow-200';
      case 'warning':
        return 'bg-orange-50 dark:bg-orange-900/20 border-orange-200 dark:border-orange-800 text-orange-800 dark:text-orange-200';
      case 'incompatible':
        return 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-200';
      default:
        return 'bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-800 dark:text-gray-200';
    }
  };

  const getSourceBadge = (source) => {
    const badges = {
      'redhat': { color: 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-200', text: '🔴 Red Hat' },
      'certified': { color: 'bg-blue-100 dark:bg-blue-900/40 text-blue-800 dark:text-blue-200', text: '🔵 Certified' },
      'community': { color: 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200', text: '⚪ Community' },
      'marketplace': { color: 'bg-purple-100 dark:bg-purple-900/40 text-purple-800 dark:text-purple-200', text: '◐ Marketplace' }
    };
    return badges[source] || badges['community'];
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="container mx-auto px-4 max-w-4xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Quick Compatibility Check
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Check if your operator version is compatible with a specific OpenShift version
          </p>
        </div>

        {/* Search Form */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6 mb-6">
          <form onSubmit={handleCheck} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Operator Name */}
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Operator Name *
                </label>
                <input
                  type="text"
                  required
                  list="operators-list"
                  value={operatorName}
                  onChange={(e) => setOperatorName(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  placeholder="Type to search operators..."
                />
                <datalist id="operators-list">
                  {operatorList.map(op => (
                    <option key={op} value={op} />
                  ))}
                </datalist>
              </div>

              {/* Current Version */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Current Operator Version *
                </label>
                <input
                  type="text"
                  required
                  value={currentVersion}
                  onChange={(e) => setCurrentVersion(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  placeholder="e.g., 1.15.0 or v1.15.0"
                />
              </div>

              {/* Target OCP Version */}
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Target OpenShift Version *
                </label>
                <select
                  value={targetOCP}
                  onChange={(e) => setTargetOCP(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                >
                  {ocpVersions.map(ver => (
                    <option key={ver} value={ver}>OpenShift {ver}</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={loading}
              className="w-full px-6 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white rounded-lg font-medium flex items-center justify-center"
            >
              <Search className="w-5 h-5 mr-2" />
              {loading ? 'Checking...' : 'Check Compatibility'}
            </button>
          </form>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
            <p className="text-red-800 dark:text-red-200">{error}</p>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6">
            {/* Main Status Card */}
            <div className={`p-6 rounded-lg border ${getStatusColor()}`}>
              <div className="flex items-start space-x-4">
                {getStatusIcon()}
                <div className="flex-1">
                  <h2 className="text-2xl font-bold mb-2">{operatorName}</h2>

                  {/* Source Badge */}
                  {result.operatorInfo && (
                    <div className="mb-3">
                      <span className={`inline-block px-3 py-1 text-sm font-medium rounded ${getSourceBadge(result.operatorInfo.source).color}`}>
                        {getSourceBadge(result.operatorInfo.source).text}
                      </span>
                    </div>
                  )}

                  <p className="text-lg font-medium mb-4">{result.statusMessage}</p>

                  {/* Version Info */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm opacity-75">Your Version</p>
                      <p className="text-xl font-mono font-bold">v{result.currentVersion}</p>
                    </div>
                    <div>
                      <p className="text-sm opacity-75">Target OpenShift</p>
                      <p className="text-xl font-bold">{result.targetOCP}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Upgrade Path */}
            {result.upgradeNeeded && result.upgradePath && (
              <div className="p-6 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
                <h3 className="text-lg font-semibold text-blue-900 dark:text-blue-100 mb-3 flex items-center">
                  <ArrowRight className="w-5 h-5 mr-2" />
                  Recommended Upgrade Path
                </h3>
                <div className="flex items-center space-x-4">
                  <span className="px-4 py-2 bg-white dark:bg-gray-800 rounded-lg font-mono text-lg font-bold text-gray-900 dark:text-white">
                    {result.upgradePath}
                  </span>
                </div>
                <p className="mt-3 text-sm text-blue-800 dark:text-blue-200">
                  To use OpenShift {result.targetOCP}, upgrade to version {result.recommended}
                </p>
              </div>
            )}

            {/* Version Requirements */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Version Requirements for OpenShift {result.targetOCP}
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {result.minVersion && (
                  <div className="p-4 bg-orange-50 dark:bg-orange-900/20 rounded-lg">
                    <p className="text-sm text-orange-800 dark:text-orange-200 mb-1">Minimum Required</p>
                    <p className="text-xl font-mono font-bold text-orange-900 dark:text-orange-100">v{result.minVersion}</p>
                  </div>
                )}
                <div className="p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
                  <p className="text-sm text-green-800 dark:text-green-200 mb-1">Recommended</p>
                  <p className="text-xl font-mono font-bold text-green-900 dark:text-green-100">v{result.recommended}</p>
                </div>
                {result.maxVersion && (
                  <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                    <p className="text-sm text-blue-800 dark:text-blue-200 mb-1">Maximum Tested</p>
                    <p className="text-xl font-mono font-bold text-blue-900 dark:text-blue-100">v{result.maxVersion}</p>
                  </div>
                )}
              </div>
            </div>

            {/* Compatible OCP Versions */}
            {result.compatibleVersions.length > 0 && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  Your Version (v{result.currentVersion}) is Compatible With:
                </h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {result.compatibleVersions.map(({ version, recommended, isRecommended }) => (
                    <div
                      key={version}
                      className={`p-4 rounded-lg border-2 ${
                        isRecommended
                          ? 'bg-green-50 dark:bg-green-900/20 border-green-500'
                          : 'bg-gray-50 dark:bg-gray-700 border-gray-200 dark:border-gray-600'
                      }`}
                    >
                      <p className={`text-sm mb-1 ${isRecommended ? 'text-green-800 dark:text-green-200' : 'text-gray-600 dark:text-gray-400'}`}>
                        OpenShift
                      </p>
                      <p className={`text-xl font-bold ${isRecommended ? 'text-green-900 dark:text-green-100' : 'text-gray-900 dark:text-white'}`}>
                        {version}
                      </p>
                      {isRecommended && (
                        <p className="text-xs text-green-700 dark:text-green-300 mt-1">✓ Recommended</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Installation Commands */}
            {operatorCommands && operatorCommands.installation && operatorCommands.installation.commands && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
                  <Rocket className="w-5 h-5 mr-2 text-green-600 dark:text-green-400" />
                  Installation Guide
                </h3>

                <InstallationTabs defaultTab="connected">
                  {({ activeTab }) => (
                    <>
                      {activeTab === 'connected' && (
                        <div>
                          {operatorCommands.installation.prerequisites && operatorCommands.installation.prerequisites.length > 0 && (
                            <div className="mb-4 p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-700 rounded-lg">
                              <h4 className="text-sm font-semibold text-blue-900 dark:text-blue-100 mb-2">Prerequisites:</h4>
                              <ul className="list-disc list-inside space-y-1 text-sm text-blue-800 dark:text-blue-200">
                                {operatorCommands.installation.prerequisites.map((prereq, idx) => (
                                  <li key={idx}>{prereq}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          <CommandList commands={operatorCommands.installation.commands} />

                          {operatorCommands.installation.post_install_verification && operatorCommands.installation.post_install_verification.length > 0 && (
                            <div className="mt-4">
                              <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Verification Steps:</h4>
                              <CommandList commands={operatorCommands.installation.post_install_verification} />
                            </div>
                          )}

                          {operatorCommands.installation.web_console_available && (
                            <div className="mt-4 p-3 bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-200 dark:border-indigo-700 rounded text-sm text-indigo-800 dark:text-indigo-200">
                              💡 <strong>Alternative:</strong> You can also install this operator via OpenShift Web Console
                              {operatorCommands.installation.web_console_steps && (
                                <ul className="mt-2 ml-4 list-disc list-inside space-y-1 text-xs">
                                  {operatorCommands.installation.web_console_steps.map((step, idx) => (
                                    <li key={idx}>{step}</li>
                                  ))}
                                </ul>
                              )}
                            </div>
                          )}

                          {operatorCommands.installation.estimated_time && (
                            <p className="mt-3 text-xs text-gray-500 dark:text-gray-400">
                              ⏱️ Estimated installation time: {operatorCommands.installation.estimated_time}
                            </p>
                          )}
                        </div>
                      )}

                      {activeTab === 'disconnected' && (
                        <DisconnectedInstallation data={operatorCommands.disconnected_installation} />
                      )}
                    </>
                  )}
                </InstallationTabs>
              </div>
            )}

            {/* Upgrade Commands */}
            {operatorCommands && operatorCommands.upgrade && operatorCommands.upgrade.commands && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
                  <Terminal className="w-5 h-5 mr-2 text-indigo-600 dark:text-indigo-400" />
                  Upgrade Commands
                </h3>

                <div className="mb-3 p-3 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-700 rounded text-sm text-yellow-800 dark:text-yellow-200">
                  <strong>Upgrade Method:</strong> {operatorCommands.upgrade.method || 'OLM'} |
                  <strong className="ml-2">Approval:</strong> {operatorCommands.upgrade.approval_strategy || 'Automatic'}
                </div>

                <CommandList commands={operatorCommands.upgrade.commands} />

                {operatorCommands.upgrade.manual_approval_commands && operatorCommands.upgrade.manual_approval_commands.length > 0 && (
                  <div className="mt-4 p-4 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-700 rounded-lg">
                    <h4 className="text-sm font-semibold text-orange-900 dark:text-orange-100 mb-2">If Manual Approval Required:</h4>
                    <CommandList commands={operatorCommands.upgrade.manual_approval_commands} />
                  </div>
                )}

                {operatorCommands.upgrade.rollback_commands && operatorCommands.upgrade.rollback_commands.length > 0 && (
                  <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-700 rounded-lg">
                    <h4 className="text-sm font-semibold text-red-900 dark:text-red-100 mb-2">Rollback Procedure:</h4>
                    <CommandList commands={operatorCommands.upgrade.rollback_commands} />
                  </div>
                )}
              </div>
            )}

            {/* Enhanced Operator Information */}
            {operatorCommands && operatorCommands.enhanced_info && operatorCommands.enhanced_info.overview && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
                  <BookOpen className="w-5 h-5 mr-2 text-purple-600 dark:text-purple-400" />
                  About {operatorName}
                </h3>

                <p className="text-gray-700 dark:text-gray-300 mb-4">{operatorCommands.enhanced_info.overview}</p>

                {operatorCommands.enhanced_info.why_use_it && operatorCommands.enhanced_info.why_use_it.length > 0 && (
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Why Use It:</h4>
                    <ul className="list-disc list-inside space-y-1 text-sm text-gray-700 dark:text-gray-300 ml-2">
                      {operatorCommands.enhanced_info.why_use_it.map((reason, idx) => (
                        <li key={idx}>{reason}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {operatorCommands.enhanced_info.key_features && operatorCommands.enhanced_info.key_features.length > 0 && (
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Key Features:</h4>
                    <ul className="list-disc list-inside space-y-1 text-sm text-gray-700 dark:text-gray-300 ml-2">
                      {operatorCommands.enhanced_info.key_features.map((feature, idx) => (
                        <li key={idx}>{feature}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {operatorCommands.enhanced_info.use_cases && operatorCommands.enhanced_info.use_cases.length > 0 && (
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Use Cases:</h4>
                    <div className="space-y-2">
                      {operatorCommands.enhanced_info.use_cases.map((useCase, idx) => (
                        <div key={idx} className="ml-2">
                          <span className="text-sm font-medium text-gray-800 dark:text-gray-200">{useCase.title}:</span>
                          <span className="text-sm text-gray-600 dark:text-gray-400"> {useCase.description}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {operatorCommands.enhanced_info.resource_requirements && (
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Resource Requirements:</h4>
                    <div className="grid grid-cols-2 gap-3 text-sm">
                      {operatorCommands.enhanced_info.resource_requirements.minimum_cpu && (
                        <div className="p-2 bg-gray-50 dark:bg-gray-700 rounded">
                          <span className="text-gray-600 dark:text-gray-400">Min CPU:</span>
                          <span className="ml-2 font-mono text-gray-900 dark:text-white">{operatorCommands.enhanced_info.resource_requirements.minimum_cpu}</span>
                        </div>
                      )}
                      {operatorCommands.enhanced_info.resource_requirements.minimum_memory && (
                        <div className="p-2 bg-gray-50 dark:bg-gray-700 rounded">
                          <span className="text-gray-600 dark:text-gray-400">Min Memory:</span>
                          <span className="ml-2 font-mono text-gray-900 dark:text-white">{operatorCommands.enhanced_info.resource_requirements.minimum_memory}</span>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {operatorCommands.enhanced_info.related_operators && operatorCommands.enhanced_info.related_operators.length > 0 && (
                  <div>
                    <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">Related Operators:</h4>
                    <ul className="list-disc list-inside space-y-1 text-sm text-gray-600 dark:text-gray-400 ml-2">
                      {operatorCommands.enhanced_info.related_operators.map((related, idx) => (
                        <li key={idx}>{related}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Operator Info */}
            {result.operatorInfo && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  Operator Information
                </h3>
                <div className="space-y-2 text-sm">
                  <p className="text-gray-600 dark:text-gray-400">
                    <span className="font-medium">Support:</span> {result.operatorInfo.support}
                  </p>
                  {result.operatorInfo.vendor && (
                    <p className="text-gray-600 dark:text-gray-400">
                      <span className="font-medium">Vendor:</span> {result.operatorInfo.vendor}
                    </p>
                  )}
                  {result.operatorInfo.category && (
                    <p className="text-gray-600 dark:text-gray-400">
                      <span className="font-medium">Category:</span> {result.operatorInfo.category}
                    </p>
                  )}
                  {result.operatorInfo.description && (
                    <p className="text-gray-600 dark:text-gray-400">
                      <span className="font-medium">Description:</span> {result.operatorInfo.description}
                    </p>
                  )}
                  {result.operatorInfo.documentation && (
                    <p className="text-gray-600 dark:text-gray-400">
                      <span className="font-medium">Documentation:</span>{' '}
                      <a
                        href={result.operatorInfo.documentation}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-indigo-600 dark:text-indigo-400 hover:underline"
                      >
                        {result.operatorInfo.documentation}
                      </a>
                    </p>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default QuickCheck;
