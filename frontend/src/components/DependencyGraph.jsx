import { useState, useEffect } from 'react';
import ReactFlow, { MiniMap, Controls, Background } from 'reactflow';
import 'reactflow/dist/style.css';
import { getDependencies } from '../api/client';
import Loading from './Loading';
import { AlertCircle } from 'lucide-react';

const getNodeStyle = (phase) => {
  const colors = {
    'Succeeded': {
      background: '#10b981',
      border: '#059669',
      color: '#ffffff'
    },
    'Failed': {
      background: '#ef4444',
      border: '#dc2626',
      color: '#ffffff'
    },
    'Pending': {
      background: '#f59e0b',
      border: '#d97706',
      color: '#ffffff'
    },
    'Degraded': {
      background: '#f97316',
      border: '#ea580c',
      color: '#ffffff'
    }
  };
  return colors[phase] || colors['Pending'];
};

const DependencyGraph = ({ uploadId }) => {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    const fetchGraph = async () => {
      try {
        setLoading(true);
        setError(null);

        const data = await getDependencies(uploadId);

        if (!data || !data.nodes) {
          throw new Error('Invalid graph data received');
        }

        // Transform nodes for ReactFlow
        const reactFlowNodes = data.nodes.map((node, idx) => {
          const style = getNodeStyle(node.phase);

          return {
            id: node.id,
            data: {
              label: (
                <div style={{ textAlign: 'center', padding: '4px' }}>
                  <div style={{ fontWeight: 'bold', fontSize: '12px' }}>
                    {node.label}
                  </div>
                  <div style={{ fontSize: '10px', marginTop: '2px' }}>
                    v{node.version}
                  </div>
                  <div style={{ fontSize: '9px', marginTop: '2px', opacity: 0.9 }}>
                    {node.namespace}
                  </div>
                </div>
              ),
            },
            position: {
              x: (idx % 4) * 350,
              y: Math.floor(idx / 4) * 200
            },
            style: {
              background: style.background,
              border: `2px solid ${style.border}`,
              borderRadius: '8px',
              color: style.color,
              padding: '12px',
              width: 300,
              fontSize: '11px'
            },
            type: 'default'
          };
        });

        // Transform edges for ReactFlow
        const reactFlowEdges = data.edges.map((edge, idx) => ({
          id: `edge-${idx}`,
          source: edge.source,
          target: edge.target,
          label: edge.type,
          type: 'smoothstep',
          animated: edge.type === 'required',
          style: {
            stroke: edge.type === 'required' ? '#6366f1' : '#94a3b8',
            strokeWidth: 2
          },
          labelStyle: {
            fontSize: '10px',
            fill: '#64748b'
          }
        }));

        setNodes(reactFlowNodes);
        setEdges(reactFlowEdges);
        setStats(data.stats);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching dependency graph:', err);
        setError(err.message || 'Failed to load dependency graph');
        setLoading(false);
      }
    };

    if (uploadId && uploadId !== 'demo') {
      fetchGraph();
    } else {
      // Demo data
      setNodes([]);
      setEdges([]);
      setLoading(false);
    }
  }, [uploadId]);

  if (loading) {
    return (
      <div className="h-96 flex items-center justify-center">
        <Loading message="Loading dependency graph..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="h-96 flex items-center justify-center">
        <div className="text-center text-red-600 dark:text-red-400">
          <AlertCircle className="w-12 h-12 mx-auto mb-3" />
          <p className="font-semibold">Error loading graph</p>
          <p className="text-sm mt-1">{error}</p>
        </div>
      </div>
    );
  }

  if (nodes.length === 0) {
    return (
      <div className="h-96 flex items-center justify-center bg-gray-50 dark:bg-gray-800 rounded-lg border-2 border-dashed border-gray-300 dark:border-gray-600">
        <p className="text-gray-500 dark:text-gray-400">
          No dependency data available
        </p>
      </div>
    );
  }

  return (
    <div>
      {/* Stats Summary */}
      {stats && (
        <div className="mb-4 grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-gray-50 dark:bg-gray-800 p-3 rounded-lg border border-gray-200 dark:border-gray-700">
            <p className="text-xs text-gray-600 dark:text-gray-400">Operators</p>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {stats.total_operators}
            </p>
          </div>
          <div className="bg-gray-50 dark:bg-gray-800 p-3 rounded-lg border border-gray-200 dark:border-gray-700">
            <p className="text-xs text-gray-600 dark:text-gray-400">Dependencies</p>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {stats.total_dependencies}
            </p>
          </div>
          <div className="bg-gray-50 dark:bg-gray-800 p-3 rounded-lg border border-gray-200 dark:border-gray-700">
            <p className="text-xs text-gray-600 dark:text-gray-400">Circular</p>
            <p className={`text-2xl font-bold ${
              stats.circular_dependencies > 0
                ? 'text-red-600 dark:text-red-400'
                : 'text-green-600 dark:text-green-400'
            }`}>
              {stats.circular_dependencies}
            </p>
          </div>
          <div className="bg-gray-50 dark:bg-gray-800 p-3 rounded-lg border border-gray-200 dark:border-gray-700">
            <p className="text-xs text-gray-600 dark:text-gray-400">Missing</p>
            <p className={`text-2xl font-bold ${
              stats.missing_dependencies > 0
                ? 'text-yellow-600 dark:text-yellow-400'
                : 'text-green-600 dark:text-green-400'
            }`}>
              {stats.missing_dependencies}
            </p>
          </div>
        </div>
      )}

      {/* Graph Visualization */}
      <div
        className="border border-gray-300 dark:border-gray-600 rounded-lg overflow-hidden bg-white dark:bg-gray-900"
        style={{ height: '600px' }}
      >
        <ReactFlow
          nodes={nodes}
          edges={edges}
          fitView
          attributionPosition="bottom-right"
        >
          <MiniMap
            nodeColor={(node) => {
              const phase = nodes.find(n => n.id === node.id)?.data?.phase;
              return getNodeStyle(phase).background;
            }}
            maskColor="rgba(0, 0, 0, 0.1)"
          />
          <Controls />
          <Background color="#aaa" gap={16} />
        </ReactFlow>
      </div>

      {/* Legend */}
      <div className="mt-4 flex flex-wrap gap-4 text-sm">
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded" style={{ background: '#10b981' }}></div>
          <span className="text-gray-700 dark:text-gray-300">Succeeded</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded" style={{ background: '#ef4444' }}></div>
          <span className="text-gray-700 dark:text-gray-300">Failed</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded" style={{ background: '#f59e0b' }}></div>
          <span className="text-gray-700 dark:text-gray-300">Pending</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded" style={{ background: '#f97316' }}></div>
          <span className="text-gray-700 dark:text-gray-300">Degraded</span>
        </div>
      </div>
    </div>
  );
};

export default DependencyGraph;
