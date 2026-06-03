import { useState, useEffect } from 'react';
import { checkUpgrade } from '../api/client';
import Loading from './Loading';
import { CheckCircle, AlertTriangle, XCircle, AlertOctagon, HelpCircle, TrendingUp, ArrowRight, Clock, RotateCcw, AlertCircle, ListChecks, Search, Filter, Terminal, BookOpen, Rocket } from 'lucide-react';
import { CommandList } from './CommandBlock';
import InstallationTabs from './InstallationTabs';
import DisconnectedInstallation from './DisconnectedInstallation';

const UpgradeCheck = ({ uploadId }) => {
  const [targetVersion, setTargetVersion] = useState('4.18');
  const [upgradeData, setUpgradeData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Search and filter state
  const [searchTerm, setSearchTerm] = useState('');
  const [sourceFilter, setSourceFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  const availableVersions = ['4.14', '4.15', '4.16', '4.17', '4.18', '4.19', '4.20', '4.21'];

  useEffect(() => {
    if (uploadId && uploadId !== 'demo') {
      fetchUpgradeCheck();
    }
  }, [uploadId, targetVersion]);

  const fetchUpgradeCheck = async () => {
    try {
      setLoading(true);
      setError(null);

      const data = await checkUpgrade(uploadId, targetVersion);
      setUpgradeData(data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching upgrade check:', err);
      setError(err.message || 'Failed to check upgrade compatibility');
      setLoading(false);
    }
  };

  // Filter operators based on search and filters
  const filterOperators = (operators) => {
    return operators.filter(op => {
      // Search filter
      const matchesSearch = searchTerm === '' ||
        op.name.toLowerCase().includes(searchTerm.toLowerCase());

      // Source filter
      const matchesSource = sourceFilter === 'all' ||
        (op.source && op.source.toLowerCase() === sourceFilter.toLowerCase());

      return matchesSearch && matchesSource;
    });
  };

  const getStatusIcon = (status) => {
    const icons = {
      'ready': <CheckCircle className="w-6 h-6 text-green-600 dark:text-green-400" />,
      'needs_attention': <AlertTriangle className="w-6 h-6 text-yellow-600 dark:text-yellow-400" />,
      'blocked': <AlertOctagon className="w-6 h-6 text-red-600 dark:text-red-400" />
    };
    return icons[status] || <HelpCircle className="w-6 h-6 text-gray-600 dark:text-gray-400" />;
  };

  const getStatusColor = (status) => {
    const colors = {
      'ready': 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800 text-green-800 dark:text-green-200',
      'needs_attention': 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800 text-yellow-800 dark:text-yellow-200',
      'blocked': 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-200'
    };
    return colors[status] || 'bg-gray-50 dark:bg-gray-900/20 border-gray-200 dark:border-gray-800 text-gray-800 dark:text-gray-200';
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 dark:text-green-400';
    if (score >= 50) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const getSourceBadge = (source) => {
    const badges = {
      'redhat': { color: 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-200 border-red-300 dark:border-red-700', text: '✓ Red Hat', icon: '✓' },
      'certified': { color: 'bg-blue-100 dark:bg-blue-900/40 text-blue-800 dark:text-blue-200 border-blue-300 dark:border-blue-700', text: '✓ Certified', icon: '✓' },
      'community': { color: 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 border-gray-300 dark:border-gray-600', text: '○ Community', icon: '○' },
      'marketplace': { color: 'bg-purple-100 dark:bg-purple-900/40 text-purple-800 dark:text-purple-200 border-purple-300 dark:border-purple-700', text: '◐ Marketplace', icon: '◐' },
      'unknown': { color: 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 border-gray-300 dark:border-gray-600', text: '? Unknown', icon: '?' }
    };
    return badges[source] || badges['unknown'];
  };

  const OperatorUpgradeCard = ({ operator, type }) => {
    const [expanded, setExpanded] = useState(false);

    const hasUpgradeInfo = operator.pre_upgrade_actions || operator.breaking_changes || operator.known_issues;
    const sourceBadge = getSourceBadge(operator.source || 'unknown');

    return (
      <div className={`p-4 border rounded-lg ${
        type === 'incompatible' ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800' :
        type === 'needs_upgrade' ? 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800' :
        'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
      }`}>
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center flex-wrap gap-2">
              <h4 className={`font-semibold ${
                type === 'incompatible' ? 'text-red-900 dark:text-red-100' :
                type === 'needs_upgrade' ? 'text-yellow-900 dark:text-yellow-100' :
                'text-green-900 dark:text-green-100'
              }`}>
                {operator.name}
              </h4>

              {/* Source Badge */}
              <span className={`px-2 py-0.5 text-xs font-medium rounded border ${sourceBadge.color}`}>
                {sourceBadge.text}
              </span>

              {operator.upgrade_required && (
                <span className="px-2 py-0.5 text-xs font-medium bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-200 rounded">
                  Required
                </span>
              )}

              {operator.deprecated && (
                <span className="px-2 py-0.5 text-xs font-medium bg-orange-100 dark:bg-orange-900/40 text-orange-800 dark:text-orange-200 rounded border border-orange-300 dark:border-orange-700">
                  ⚠️ Deprecated
                </span>
              )}
            </div>

            {/* Support Information */}
            {operator.support && (
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                Support: {operator.support}
                {operator.vendor && ` (${operator.vendor})`}
              </p>
            )}

            {/* Operator Note (e.g., migration recommendations) */}
            {operator.note && (
              <p className="text-xs text-blue-700 dark:text-blue-300 mt-1 italic">
                ℹ️ {operator.note}
              </p>
            )}
            {operator.catalog_note && (
              <p className="text-xs text-blue-700 dark:text-blue-300 mt-1 italic">
                ℹ️ {operator.catalog_note}
              </p>
            )}

            {/* Version Information */}
            <div className="mt-2 space-y-1">
              <div className="flex items-center space-x-2 text-sm">
                <span className="text-gray-600 dark:text-gray-400 font-medium min-w-[100px]">Current:</span>
                <span className={`font-mono px-2 py-1 rounded ${
                  type === 'incompatible' ? 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-200' :
                  type === 'needs_upgrade' ? 'bg-yellow-100 dark:bg-yellow-900/40 text-yellow-800 dark:text-yellow-200' :
                  'bg-green-100 dark:bg-green-900/40 text-green-800 dark:text-green-200'
                }`}>
                  v{operator.current_version}
                </span>
              </div>
              {operator.target_version && operator.current_version !== operator.target_version && (
                <>
                  {operator.min_required && operator.min_required !== operator.target_version && (
                    <div className="flex items-center space-x-2 text-sm">
                      <span className="text-gray-600 dark:text-gray-400 font-medium min-w-[100px]">Minimum:</span>
                      <span className="font-mono px-2 py-1 rounded bg-orange-100 dark:bg-orange-900/40 text-orange-800 dark:text-orange-200">
                        v{operator.min_required}
                      </span>
                    </div>
                  )}
                  <div className="flex items-center space-x-2 text-sm">
                    <span className="text-gray-600 dark:text-gray-400 font-medium min-w-[100px]">Recommended:</span>
                    <span className="font-mono px-2 py-1 rounded bg-blue-100 dark:bg-blue-900/40 text-blue-800 dark:text-blue-200">
                      v{operator.target_version}
                    </span>
                  </div>
                </>
              )}
            </div>

            <p className={`text-sm mt-2 ${
              type === 'incompatible' ? 'text-red-700 dark:text-red-300' :
              type === 'needs_upgrade' ? 'text-yellow-700 dark:text-yellow-300' :
              'text-green-700 dark:text-green-300'
            }`}>
              {operator.reason || operator.status}
            </p>

            {/* Quick Info Pills */}
            {hasUpgradeInfo && (
              <div className="mt-3 flex flex-wrap gap-2">
                {operator.estimated_downtime && (
                  <span className="inline-flex items-center space-x-1 px-2 py-1 text-xs bg-white dark:bg-gray-800 rounded border border-gray-300 dark:border-gray-600">
                    <Clock className="w-3 h-3" />
                    <span>{operator.estimated_downtime}</span>
                  </span>
                )}
                {operator.rollback_supported !== undefined && (
                  <span className={`inline-flex items-center space-x-1 px-2 py-1 text-xs rounded border ${
                    operator.rollback_supported
                      ? 'bg-green-50 dark:bg-green-900/20 border-green-300 dark:border-green-700 text-green-800 dark:text-green-200'
                      : 'bg-red-50 dark:bg-red-900/20 border-red-300 dark:border-red-700 text-red-800 dark:text-red-200'
                  }`}>
                    <RotateCcw className="w-3 h-3" />
                    <span>{operator.rollback_supported ? 'Rollback supported' : 'No rollback'}</span>
                  </span>
                )}
                {operator.breaking_changes && operator.breaking_changes.length > 0 && (
                  <span className="inline-flex items-center space-x-1 px-2 py-1 text-xs bg-orange-50 dark:bg-orange-900/20 border border-orange-300 dark:border-orange-700 text-orange-800 dark:text-orange-200 rounded">
                    <AlertCircle className="w-3 h-3" />
                    <span>{operator.breaking_changes.length} breaking change(s)</span>
                  </span>
                )}
              </div>
            )}

            {/* Expandable Details */}
            {hasUpgradeInfo && (
              <div className="mt-3">
                <button
                  onClick={() => setExpanded(!expanded)}
                  className="text-sm font-medium text-indigo-600 dark:text-indigo-400 hover:text-indigo-800 dark:hover:text-indigo-300"
                >
                  {expanded ? '▼ Hide' : '▶ Show'} upgrade details
                </button>

                {expanded && (
                  <div className="mt-3 space-y-3">
                    {/* Pre-upgrade Actions */}
                    {operator.pre_upgrade_actions && operator.pre_upgrade_actions.length > 0 && (
                      <div>
                        <h5 className="text-sm font-semibold text-gray-900 dark:text-white flex items-center space-x-2 mb-2">
                          <ListChecks className="w-4 h-4" />
                          <span>Pre-Upgrade Actions Required:</span>
                        </h5>
                        <ul className="list-disc list-inside space-y-1 text-sm text-gray-700 dark:text-gray-300 ml-6">
                          {operator.pre_upgrade_actions.map((action, idx) => (
                            <li key={idx}>{action}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Breaking Changes */}
                    {operator.breaking_changes && operator.breaking_changes.length > 0 && (
                      <div>
                        <h5 className="text-sm font-semibold text-orange-900 dark:text-orange-100 flex items-center space-x-2 mb-2">
                          <AlertCircle className="w-4 h-4" />
                          <span>Breaking Changes:</span>
                        </h5>
                        <ul className="list-disc list-inside space-y-1 text-sm text-orange-800 dark:text-orange-200 ml-6">
                          {operator.breaking_changes.map((change, idx) => (
                            <li key={idx}>{change}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Known Issues */}
                    {operator.known_issues && operator.known_issues.length > 0 && (
                      <div>
                        <h5 className="text-sm font-semibold text-yellow-900 dark:text-yellow-100 flex items-center space-x-2 mb-2">
                          <AlertTriangle className="w-4 h-4" />
                          <span>Known Issues:</span>
                        </h5>
                        <ul className="list-disc list-inside space-y-1 text-sm text-yellow-800 dark:text-yellow-200 ml-6">
                          {operator.known_issues.map((issue, idx) => (
                            <li key={idx}>{issue}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Upgrade Commands */}
                    {operator.upgrade_commands && operator.upgrade_commands.commands && operator.upgrade_commands.commands.length > 0 && (
                      <div className="mt-4 p-4 bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-200 dark:border-indigo-700 rounded-lg">
                        <h5 className="text-sm font-semibold text-indigo-900 dark:text-indigo-100 flex items-center space-x-2 mb-3">
                          <Terminal className="w-4 h-4" />
                          <span>Upgrade Commands</span>
                        </h5>
                        <CommandList commands={operator.upgrade_commands.commands} />
                        {operator.upgrade_commands.manual_approval_commands && operator.upgrade_commands.manual_approval_commands.length > 0 && (
                          <div className="mt-4">
                            <h6 className="text-xs font-semibold text-gray-700 dark:text-gray-300 mb-2">If Manual Approval Required:</h6>
                            <CommandList commands={operator.upgrade_commands.manual_approval_commands} />
                          </div>
                        )}
                      </div>
                    )}

                    {/* Installation Commands - Tabbed (Connected/Disconnected) */}
                    {((operator.installation_commands && operator.installation_commands.commands) || operator.disconnected_installation) && (
                      <div className="mt-4">
                        <InstallationTabs>
                          {({ activeTab }) => (
                            <>
                              {/* Connected Installation Tab */}
                              {activeTab === 'connected' && operator.installation_commands && operator.installation_commands.commands && operator.installation_commands.commands.length > 0 && (
                                <div className="p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-700 rounded-lg">
                                  <h5 className="text-sm font-semibold text-green-900 dark:text-green-100 flex items-center space-x-2 mb-3">
                                    <Rocket className="w-4 h-4" />
                                    <span>Installation Guide (Connected Cluster)</span>
                                  </h5>
                                  {operator.installation_commands.prerequisites && operator.installation_commands.prerequisites.length > 0 && (
                                    <div className="mb-3">
                                      <h6 className="text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1">Prerequisites:</h6>
                                      <ul className="list-disc list-inside space-y-1 text-xs text-gray-600 dark:text-gray-400 ml-2">
                                        {operator.installation_commands.prerequisites.map((prereq, idx) => (
                                          <li key={idx}>{prereq}</li>
                                        ))}
                                      </ul>
                                    </div>
                                  )}
                                  <CommandList commands={operator.installation_commands.commands} />
                                  {operator.installation_commands.web_console_available && (
                                    <div className="mt-3 p-2 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-700 rounded text-xs text-blue-800 dark:text-blue-200">
                                      💡 <strong>Tip:</strong> You can also install this operator via the OpenShift Web Console (Operators → OperatorHub)
                                    </div>
                                  )}
                                </div>
                              )}

                              {/* Disconnected Installation Tab */}
                              {activeTab === 'disconnected' && operator.disconnected_installation && (
                                <DisconnectedInstallation data={operator.disconnected_installation} />
                              )}

                              {/* Show message if no data for selected tab */}
                              {activeTab === 'connected' && (!operator.installation_commands || !operator.installation_commands.commands) && (
                                <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
                                  <p className="text-gray-600 dark:text-gray-400">Connected installation instructions not available.</p>
                                </div>
                              )}
                              {activeTab === 'disconnected' && !operator.disconnected_installation && (
                                <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
                                  <p className="text-gray-600 dark:text-gray-400">Disconnected installation instructions not available.</p>
                                </div>
                              )}
                            </>
                          )}
                        </InstallationTabs>
                      </div>
                    )}

                    {/* Enhanced Operator Information */}
                    {operator.enhanced_info && operator.enhanced_info.overview && (
                      <div className="mt-4 p-4 bg-purple-50 dark:bg-purple-900/20 border border-purple-200 dark:border-purple-700 rounded-lg">
                        <h5 className="text-sm font-semibold text-purple-900 dark:text-purple-100 flex items-center space-x-2 mb-3">
                          <BookOpen className="w-4 h-4" />
                          <span>About This Operator</span>
                        </h5>
                        <p className="text-sm text-gray-700 dark:text-gray-300 mb-3">{operator.enhanced_info.overview}</p>

                        {operator.enhanced_info.why_use_it && operator.enhanced_info.why_use_it.length > 0 && (
                          <div className="mb-3">
                            <h6 className="text-xs font-semibold text-gray-900 dark:text-gray-100 mb-1">Why Use It:</h6>
                            <ul className="list-disc list-inside space-y-1 text-xs text-gray-700 dark:text-gray-300 ml-2">
                              {operator.enhanced_info.why_use_it.map((reason, idx) => (
                                <li key={idx}>{reason}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {operator.enhanced_info.key_features && operator.enhanced_info.key_features.length > 0 && (
                          <div className="mb-3">
                            <h6 className="text-xs font-semibold text-gray-900 dark:text-gray-100 mb-1">Key Features:</h6>
                            <ul className="list-disc list-inside space-y-1 text-xs text-gray-700 dark:text-gray-300 ml-2">
                              {operator.enhanced_info.key_features.map((feature, idx) => (
                                <li key={idx}>{feature}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {operator.enhanced_info.use_cases && operator.enhanced_info.use_cases.length > 0 && (
                          <div className="mb-3">
                            <h6 className="text-xs font-semibold text-gray-900 dark:text-gray-100 mb-1">Use Cases:</h6>
                            {operator.enhanced_info.use_cases.map((useCase, idx) => (
                              <div key={idx} className="ml-2 mb-2">
                                <span className="text-xs font-medium text-gray-800 dark:text-gray-200">{useCase.title}:</span>
                                <span className="text-xs text-gray-600 dark:text-gray-400"> {useCase.description}</span>
                              </div>
                            ))}
                          </div>
                        )}

                        {operator.enhanced_info.related_operators && operator.enhanced_info.related_operators.length > 0 && (
                          <div>
                            <h6 className="text-xs font-semibold text-gray-900 dark:text-gray-100 mb-1">Related Operators:</h6>
                            <ul className="list-disc list-inside space-y-1 text-xs text-gray-600 dark:text-gray-400 ml-2">
                              {operator.enhanced_info.related_operators.map((related, idx) => (
                                <li key={idx}>{related}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="py-8">
        <Loading message="Checking upgrade compatibility..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
        <div className="flex items-center space-x-3">
          <XCircle className="w-6 h-6 text-red-600 dark:text-red-400" />
          <div>
            <p className="font-semibold text-red-800 dark:text-red-200">Error</p>
            <p className="text-sm text-red-700 dark:text-red-300 mt-1">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      {/* Version Selector */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          Target OpenShift Version
        </label>
        <select
          value={targetVersion}
          onChange={(e) => setTargetVersion(e.target.value)}
          className="block w-full max-w-xs px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
        >
          {availableVersions.map((ver) => (
            <option key={ver} value={ver}>
              OpenShift {ver}
            </option>
          ))}
        </select>
      </div>

      {upgradeData && (
        <>
          {/* Search and Filter Section */}
          <div className="mb-6 bg-gray-50 dark:bg-gray-800 p-4 rounded-lg border border-gray-200 dark:border-gray-700">
            <div className="flex items-center mb-3">
              <Filter className="w-5 h-5 text-gray-600 dark:text-gray-400 mr-2" />
              <h3 className="text-sm font-semibold text-gray-900 dark:text-white">Search & Filter</h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Search Input */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Search by name
                </label>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Search operators..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-400 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                  />
                  {searchTerm && (
                    <button
                      onClick={() => setSearchTerm('')}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
                    >
                      ✕
                    </button>
                  )}
                </div>
              </div>

              {/* Source Filter */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Filter by source
                </label>
                <select
                  value={sourceFilter}
                  onChange={(e) => setSourceFilter(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="all">All Sources</option>
                  <option value="redhat">🔴 Red Hat</option>
                  <option value="certified">🔵 Certified</option>
                  <option value="community">⚪ Community</option>
                  <option value="marketplace">◐ Marketplace</option>
                </select>
              </div>

              {/* Status Filter */}
              <div>
                <label className="block text-xs font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Filter by status
                </label>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="all">All Statuses</option>
                  <option value="compatible">✓ Compatible</option>
                  <option value="needs_upgrade">⚠ Needs Upgrade</option>
                  <option value="incompatible">✕ Incompatible</option>
                  <option value="unknown">? Unknown</option>
                </select>
              </div>
            </div>

            {/* Active Filters Display */}
            {(searchTerm || sourceFilter !== 'all' || statusFilter !== 'all') && (
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <span className="text-xs text-gray-600 dark:text-gray-400">Active filters:</span>
                {searchTerm && (
                  <span className="inline-flex items-center px-2 py-1 text-xs bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-200 rounded">
                    Search: "{searchTerm}"
                    <button onClick={() => setSearchTerm('')} className="ml-1 hover:text-indigo-600">✕</button>
                  </span>
                )}
                {sourceFilter !== 'all' && (
                  <span className="inline-flex items-center px-2 py-1 text-xs bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-200 rounded">
                    Source: {sourceFilter}
                    <button onClick={() => setSourceFilter('all')} className="ml-1 hover:text-indigo-600">✕</button>
                  </span>
                )}
                {statusFilter !== 'all' && (
                  <span className="inline-flex items-center px-2 py-1 text-xs bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-200 rounded">
                    Status: {statusFilter}
                    <button onClick={() => setStatusFilter('all')} className="ml-1 hover:text-indigo-600">✕</button>
                  </span>
                )}
                <button
                  onClick={() => {
                    setSearchTerm('');
                    setSourceFilter('all');
                    setStatusFilter('all');
                  }}
                  className="text-xs text-indigo-600 dark:text-indigo-400 hover:text-indigo-800 dark:hover:text-indigo-300 font-medium"
                >
                  Clear all
                </button>
              </div>
            )}
          </div>

          {/* Overall Status Card */}
          <div className={`p-6 rounded-lg border mb-6 ${getStatusColor(upgradeData.overall_status)}`}>
            <div className="flex items-start justify-between">
              <div className="flex items-start space-x-4">
                {getStatusIcon(upgradeData.overall_status)}
                <div>
                  <h3 className="text-lg font-semibold mb-1">
                    {upgradeData.overall_status === 'ready' && 'Ready for Upgrade'}
                    {upgradeData.overall_status === 'needs_attention' && 'Upgrade Possible with Attention'}
                    {upgradeData.overall_status === 'blocked' && 'Upgrade Blocked'}
                  </h3>
                  <p className="text-sm opacity-90">
                    Upgrading from OpenShift {upgradeData.current_version} to {upgradeData.target_version}
                  </p>
                </div>
              </div>
              <div className="text-right">
                <div className={`text-4xl font-bold ${getScoreColor(upgradeData.readiness_score)}`}>
                  {upgradeData.readiness_score}%
                </div>
                <p className="text-xs mt-1 opacity-75">Readiness Score</p>
              </div>
            </div>
          </div>

          {/* Stats Grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg border border-green-200 dark:border-green-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-green-800 dark:text-green-200">Ready</p>
                  <p className="text-2xl font-bold text-green-600 dark:text-green-400">
                    {upgradeData.stats.compatible}
                  </p>
                </div>
                <CheckCircle className="w-8 h-8 text-green-500 opacity-50" />
              </div>
            </div>

            <div className="bg-yellow-50 dark:bg-yellow-900/20 p-4 rounded-lg border border-yellow-200 dark:border-yellow-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-yellow-800 dark:text-yellow-200">Needs Upgrade</p>
                  <p className="text-2xl font-bold text-yellow-600 dark:text-yellow-400">
                    {upgradeData.stats.needs_upgrade}
                  </p>
                </div>
                <TrendingUp className="w-8 h-8 text-yellow-500 opacity-50" />
              </div>
            </div>

            <div className="bg-red-50 dark:bg-red-900/20 p-4 rounded-lg border border-red-200 dark:border-red-800">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-red-800 dark:text-red-200">Incompatible</p>
                  <p className="text-2xl font-bold text-red-600 dark:text-red-400">
                    {upgradeData.stats.incompatible}
                  </p>
                </div>
                <XCircle className="w-8 h-8 text-red-500 opacity-50" />
              </div>
            </div>

            <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-lg border border-gray-200 dark:border-gray-700">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Unknown</p>
                  <p className="text-2xl font-bold text-gray-900 dark:text-white">
                    {upgradeData.stats.unknown}
                  </p>
                </div>
                <HelpCircle className="w-8 h-8 text-gray-500 opacity-50" />
              </div>
            </div>
          </div>

          {/* General Requirements */}
          {upgradeData.general_requirements && Object.keys(upgradeData.general_requirements).length > 0 && (
            <div className="mb-6 p-6 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
              <h3 className="text-lg font-semibold text-blue-900 dark:text-blue-100 mb-4 flex items-center">
                <ListChecks className="w-5 h-5 mr-2" />
                General Upgrade Requirements
              </h3>

              {upgradeData.general_requirements.before_any_upgrade && (
                <div className="mb-4">
                  <h4 className="text-sm font-semibold text-blue-800 dark:text-blue-200 mb-2">Before Any Upgrade:</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm text-blue-700 dark:text-blue-300 ml-4">
                    {upgradeData.general_requirements.before_any_upgrade.map((req, idx) => (
                      <li key={idx}>{req}</li>
                    ))}
                  </ul>
                </div>
              )}

              {upgradeData.general_requirements.during_upgrade && (
                <div className="mb-4">
                  <h4 className="text-sm font-semibold text-blue-800 dark:text-blue-200 mb-2">During Upgrade:</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm text-blue-700 dark:text-blue-300 ml-4">
                    {upgradeData.general_requirements.during_upgrade.map((req, idx) => (
                      <li key={idx}>{req}</li>
                    ))}
                  </ul>
                </div>
              )}

              {upgradeData.general_requirements.after_upgrade && (
                <div>
                  <h4 className="text-sm font-semibold text-blue-800 dark:text-blue-200 mb-2">After Upgrade:</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm text-blue-700 dark:text-blue-300 ml-4">
                    {upgradeData.general_requirements.after_upgrade.map((req, idx) => (
                      <li key={idx}>{req}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {/* Operator Lists */}
          <div className="space-y-6">
            {(() => {
              // Apply filters to all operator categories
              const filteredIncompatible = statusFilter === 'all' || statusFilter === 'incompatible'
                ? filterOperators(upgradeData.operators.incompatible)
                : [];
              const filteredNeedsUpgrade = statusFilter === 'all' || statusFilter === 'needs_upgrade'
                ? filterOperators(upgradeData.operators.needs_upgrade)
                : [];
              const filteredCompatible = statusFilter === 'all' || statusFilter === 'compatible'
                ? filterOperators(upgradeData.operators.compatible)
                : [];
              const filteredUnknown = statusFilter === 'all' || statusFilter === 'unknown'
                ? filterOperators(upgradeData.operators.unknown)
                : [];

              const totalFiltered = filteredIncompatible.length + filteredNeedsUpgrade.length +
                                   filteredCompatible.length + filteredUnknown.length;

              return (
                <>
                  {/* No Results Message */}
                  {totalFiltered === 0 && (
                    <div className="text-center py-12 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
                      <HelpCircle className="w-12 h-12 text-gray-400 mx-auto mb-3" />
                      <p className="text-gray-600 dark:text-gray-400 font-medium">No operators match your filters</p>
                      <p className="text-sm text-gray-500 dark:text-gray-500 mt-1">Try adjusting your search or filter criteria</p>
                    </div>
                  )}

                  {/* Incompatible Operators */}
                  {filteredIncompatible.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold text-red-600 dark:text-red-400 mb-3 flex items-center">
                        <XCircle className="w-5 h-5 mr-2" />
                        Incompatible Operators - Must Upgrade ({filteredIncompatible.length}
                        {filteredIncompatible.length !== upgradeData.operators.incompatible.length &&
                          ` of ${upgradeData.operators.incompatible.length}`})
                      </h4>
                      <div className="space-y-3">
                        {filteredIncompatible.map((op, idx) => (
                          <OperatorUpgradeCard key={idx} operator={op} type="incompatible" />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Needs Upgrade Operators */}
                  {filteredNeedsUpgrade.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold text-yellow-600 dark:text-yellow-400 mb-3 flex items-center">
                        <TrendingUp className="w-5 h-5 mr-2" />
                        Operators Recommended for Upgrade ({filteredNeedsUpgrade.length}
                        {filteredNeedsUpgrade.length !== upgradeData.operators.needs_upgrade.length &&
                          ` of ${upgradeData.operators.needs_upgrade.length}`})
                      </h4>
                      <div className="space-y-3">
                        {filteredNeedsUpgrade.map((op, idx) => (
                          <OperatorUpgradeCard key={idx} operator={op} type="needs_upgrade" />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Compatible Operators */}
                  {filteredCompatible.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold text-green-600 dark:text-green-400 mb-3 flex items-center">
                        <CheckCircle className="w-5 h-5 mr-2" />
                        Compatible Operators - Ready ({filteredCompatible.length}
                        {filteredCompatible.length !== upgradeData.operators.compatible.length &&
                          ` of ${upgradeData.operators.compatible.length}`})
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {filteredCompatible.map((op, idx) => (
                          <OperatorUpgradeCard key={idx} operator={op} type="compatible" />
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Unknown Operators */}
                  {filteredUnknown.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold text-gray-600 dark:text-gray-400 mb-3 flex items-center">
                        <HelpCircle className="w-5 h-5 mr-2" />
                        Unknown Compatibility ({filteredUnknown.length}
                        {filteredUnknown.length !== upgradeData.operators.unknown.length &&
                          ` of ${upgradeData.operators.unknown.length}`})
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                        {filteredUnknown.map((op, idx) => (
                          <div
                            key={idx}
                            className="p-3 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg"
                          >
                            <p className="font-semibold text-gray-900 dark:text-white text-sm">{op.name}</p>
                            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                              v{op.current_version} • {op.reason}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              );
            })()}
          </div>
        </>
      )}
    </div>
  );
};

export default UpgradeCheck;
