import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { getOperators } from '../api/client';
import Loading from '../components/Loading';
import { CheckCircle, AlertTriangle, XCircle, Package } from 'lucide-react';

function Dashboard() {
  const { uploadId } = useParams();
  const [operators, setOperators] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchOperators = async () => {
      try {
        const data = await getOperators(uploadId || 'demo');
        setOperators(data.operators || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchOperators();
  }, [uploadId]);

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

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Operator Analysis Dashboard
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Upload ID: <span className="font-mono text-sm">{uploadId || 'demo'}</span>
          </p>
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
                <p className="text-sm text-gray-600 dark:text-gray-400">Risk Score</p>
                <p className="text-3xl font-bold text-yellow-600 dark:text-yellow-400 mt-1">
                  --
                </p>
              </div>
              <AlertTriangle className="w-12 h-12 text-yellow-500 opacity-50" />
            </div>
          </div>
        </div>

        {/* Operators List */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
              Operators ({operators.length})
            </h2>
          </div>

          <div className="divide-y divide-gray-200 dark:divide-gray-700">
            {operators.map((operator, index) => (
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
            ))}
          </div>
        </div>

        {/* Placeholder for Future Features */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Dependency Graph
            </h3>
            <div className="bg-gray-100 dark:bg-gray-700 rounded-lg h-64 flex items-center justify-center">
              <p className="text-gray-500 dark:text-gray-400">Coming soon...</p>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Upgrade Check
            </h3>
            <div className="bg-gray-100 dark:bg-gray-700 rounded-lg h-64 flex items-center justify-center">
              <p className="text-gray-500 dark:text-gray-400">Coming soon...</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
