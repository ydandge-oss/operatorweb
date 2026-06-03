import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getOperators, getProblems, getRecommendations, cleanupUpload } from '../api/client';
import Loading from '../components/Loading';
import ProblemsList from '../components/ProblemsList';
import RecommendationCard from '../components/RecommendationCard';
import DependencyGraph from '../components/DependencyGraph';
import UpgradeCheck from '../components/UpgradeCheck';
import { CheckCircle, AlertTriangle, XCircle, Package, Trash2, Search, Filter } from 'lucide-react';

function Dashboard() {
  const { uploadId } = useParams();
  const navigate = useNavigate();
  const [operators, setOperators] = useState([]);
  const [problems, setProblems] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [targetVersion, setTargetVersion] = useState(null);
  const [cleanupLoading, setCleanupLoading] = useState(false);

  // Search and filter state for operator list
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilterDashboard, setStatusFilterDashboard] = useState('all');

  const handleCleanup = async () => {
    if (!uploadId || uploadId === 'demo') {
      return;
    }

    if (!window.confirm('Are you sure you want to delete this upload and its data? This cannot be undone.')) {
      return;
    }

    try {
      setCleanupLoading(true);
      await cleanupUpload(uploadId);
      // Navigate back to home after successful cleanup
      navigate('/');
    } catch (err) {
      console.error('Error cleaning up upload:', err);
      alert('Failed to clean up upload: ' + err.message);
    } finally {
      setCleanupLoading(false);
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const id = uploadId || 'demo';

        // Fetch operators
        const operatorsData = await getOperators(id);
        setOperators(operatorsData.operators || []);

        // Fetch problems and recommendations (only for real uploads, not demo)
        if (uploadId && uploadId !== 'demo') {
          try {
            const problemsData = await getProblems(id, targetVersion);
            setProblems(problemsData.problems);
          } catch (err) {
            console.error('Error fetching problems:', err);
          }

          try {
            const recsData = await getRecommendations(id, targetVersion);
            setRecommendations([
              ...(recsData.recommendations.critical || []),
              ...(recsData.recommendations.high || []),
              ...(recsData.recommendations.medium || []),
              ...(recsData.recommendations.low || [])
            ]);
          } catch (err) {
            console.error('Error fetching recommendations:', err);
          }
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();

    // Optional: Cleanup on component unmount (when user navigates away)
    // Uncomment if you want automatic cleanup when leaving the page
    // return () => {
    //   if (uploadId && uploadId !== 'demo') {
    //     cleanupUpload(uploadId).catch(err => console.error('Auto-cleanup failed:', err));
    //   }
    // };
  }, [uploadId, targetVersion]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
        <div className="container mx-auto px-4">
          <Loading message="Analyzing must-gather..." />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
        <div className="container mx-auto px-4">
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-6">
            <XCircle className="w-6 h-6 text-red-600 mb-2" />
            <p className="text-red-800 dark:text-red-200">Error: {error}</p>
          </div>
        </div>
      </div>
    );
  }

  const statusIcon = {
    'Succeeded': <CheckCircle className="w-5 h-5 text-green-500" />,
    'Failed': <XCircle className="w-5 h-5 text-red-500" />,
    'Pending': <AlertTriangle className="w-5 h-5 text-yellow-500" />,
  };

  const statusColor = {
    'Succeeded': 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800',
    'Failed': 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800',
    'Pending': 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800',
  };

  // Filter operators for dashboard
  const filteredOperators = operators.filter(op => {
    const matchesSearch = searchTerm === '' ||
      op.name.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesStatus = statusFilterDashboard === 'all' ||
      (statusFilterDashboard === 'healthy' && op.phase === 'Succeeded') ||
      (statusFilterDashboard === 'failed' && op.phase === 'Failed') ||
      (statusFilterDashboard === 'pending' && op.phase === 'Pending');

    return matchesSearch && matchesStatus;
  });

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className="mb-8 flex items-start justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
              Operator Analysis Dashboard
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Upload ID: <span className="font-mono text-sm">{uploadId || 'demo'}</span>
            </p>
          </div>

          {/* Cleanup Button (only for real uploads, not demo) */}
          {uploadId && uploadId !== 'demo' && (
            <button
              onClick={handleCleanup}
              disabled={cleanupLoading}
              className="flex items-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-red-400 text-white rounded-lg transition-colors"
            >
              <Trash2 className="w-4 h-4" />
              <span>{cleanupLoading ? 'Cleaning...' : 'Delete Upload'}</span>
            </button>
          )}
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Total Operators</p>
                <p className="text-3xl font-bold text-gray-900 dark:text-white mt-1">
                  {operators.length}
                </p>
              </div>
              <Package className="w-12 h-12 text-indigo-500 opacity-50" />
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Healthy</p>
                <p className="text-3xl font-bold text-green-600 dark:text-green-400 mt-1">
                  {operators.filter(op => op.phase === 'Succeeded').length}
                </p>
              </div>
              <CheckCircle className="w-12 h-12 text-green-500 opacity-50" />
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Issues</p>
                <p className="text-3xl font-bold text-red-600 dark:text-red-400 mt-1">
                  {operators.filter(op => op.phase === 'Failed').length}
                </p>
              </div>
              <XCircle className="w-12 h-12 text-red-500 opacity-50" />
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Problems</p>
                <p className="text-3xl font-bold text-yellow-600 dark:text-yellow-400 mt-1">
                  {problems ? (
                    (problems.critical?.length || 0) +
                    (problems.warnings?.length || 0) +
                    (problems.info?.length || 0)
                  ) : '--'}
                </p>
              </div>
              <AlertTriangle className="w-12 h-12 text-yellow-500 opacity-50" />
            </div>
          </div>
        </div>

        {/* Operators List */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                Operators ({filteredOperators.length}{filteredOperators.length !== operators.length && ` of ${operators.length}`})
              </h2>
            </div>

            {/* Search and Filter for Dashboard */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Search Input */}
              <div>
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

              {/* Status Filter */}
              <div>
                <select
                  value={statusFilterDashboard}
                  onChange={(e) => setStatusFilterDashboard(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="all">All Statuses</option>
                  <option value="healthy">✓ Healthy</option>
                  <option value="failed">✕ Failed</option>
                  <option value="pending">⚠ Pending</option>
                </select>
              </div>
            </div>

            {/* Active Filters Display */}
            {(searchTerm || statusFilterDashboard !== 'all') && (
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <span className="text-xs text-gray-600 dark:text-gray-400">Active filters:</span>
                {searchTerm && (
                  <span className="inline-flex items-center px-2 py-1 text-xs bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-200 rounded">
                    Search: "{searchTerm}"
                    <button onClick={() => setSearchTerm('')} className="ml-1 hover:text-indigo-600">✕</button>
                  </span>
                )}
                {statusFilterDashboard !== 'all' && (
                  <span className="inline-flex items-center px-2 py-1 text-xs bg-indigo-100 dark:bg-indigo-900/40 text-indigo-800 dark:text-indigo-200 rounded">
                    Status: {statusFilterDashboard}
                    <button onClick={() => setStatusFilterDashboard('all')} className="ml-1 hover:text-indigo-600">✕</button>
                  </span>
                )}
                <button
                  onClick={() => {
                    setSearchTerm('');
                    setStatusFilterDashboard('all');
                  }}
                  className="text-xs text-indigo-600 dark:text-indigo-400 hover:text-indigo-800 dark:hover:text-indigo-300 font-medium"
                >
                  Clear all
                </button>
              </div>
            )}
          </div>

          <div className="divide-y divide-gray-200 dark:divide-gray-700">
            {filteredOperators.length === 0 ? (
              <div className="p-8 text-center text-gray-500 dark:text-gray-400">
                <Package className="w-12 h-12 mx-auto mb-3 opacity-50" />
                <p>No operators match your filters</p>
              </div>
            ) : (
              filteredOperators.map((operator, index) => (
              <div
                key={index}
                className={`p-6 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors border-l-4 ${
                  operator.phase === 'Succeeded' ? 'border-green-500' :
                  operator.phase === 'Failed' ? 'border-red-500' : 'border-yellow-500'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      {statusIcon[operator.phase] || statusIcon['Pending']}
                      <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                        {operator.name}
                      </h3>
                      <span className="px-2 py-1 text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded">
                        v{operator.version}
                      </span>
                    </div>
                    <div className="mt-2 flex items-center space-x-6 text-sm text-gray-600 dark:text-gray-400">
                      <span>Namespace: <span className="font-mono">{operator.namespace}</span></span>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        statusColor[operator.phase] || statusColor['Pending']
                      }`}>
                        {operator.phase}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              ))
            )}
          </div>
        </div>

        {/* Problems Section */}
        {uploadId && uploadId !== 'demo' && problems && (
          <div className="mt-8">
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Detected Problems
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                Issues found in your cluster configuration
              </p>
            </div>
            <ProblemsList problems={problems} />
          </div>
        )}

        {/* Recommendations Section */}
        {uploadId && uploadId !== 'demo' && recommendations.length > 0 && (
          <div className="mt-8">
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Recommendations
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                Suggested actions to improve your cluster
              </p>
            </div>
            <div className="space-y-4">
              {recommendations.map((rec, idx) => (
                <RecommendationCard key={idx} recommendation={rec} />
              ))}
            </div>
          </div>
        )}

        {/* Dependency Graph */}
        {uploadId && uploadId !== 'demo' && (
          <div className="mt-8">
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Dependency Graph
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                Visualize operator dependencies and relationships
              </p>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <DependencyGraph uploadId={uploadId} />
            </div>
          </div>
        )}

        {/* Upgrade Check */}
        {uploadId && uploadId !== 'demo' && (
          <div className="mt-8">
            <div className="mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                Upgrade Check
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mt-1">
                Check compatibility for OpenShift upgrades
              </p>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
              <UpgradeCheck uploadId={uploadId} />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
