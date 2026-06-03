import { useState } from 'react';
import { CommandList, CommandBlock } from './CommandBlock';
import { Server, Shield, Database, AlertCircle, Info, FileText } from 'lucide-react';
import DisconnectedWorkflow from './DisconnectedWorkflow';

/**
 * DisconnectedInstallation - Component for displaying disconnected/air-gapped
 * installation instructions with oc-mirror and manual mirroring approaches
 */
const DisconnectedInstallation = ({ data }) => {
  const [mirrorMethod, setMirrorMethod] = useState('oc-mirror'); // 'oc-mirror' or 'manual'
  const [ocpVersion, setOcpVersion] = useState('4.14'); // '4.13' or '4.14'

  if (!data) {
    return (
      <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
        <p className="text-gray-600 dark:text-gray-400">
          Disconnected installation instructions not available for this operator.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Registry Information */}
      {data.registry_info && (
        <div className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-700 rounded-lg">
          <h4 className="text-sm font-semibold text-blue-900 dark:text-blue-100 mb-2 flex items-center">
            <Database className="w-4 h-4 mr-2" />
            Operator Registry Information
          </h4>
          <div className="space-y-1 text-sm text-blue-800 dark:text-blue-200">
            {data.registry_info.catalog_image && (
              <p><strong>Catalog Image:</strong> {data.registry_info.catalog_image}</p>
            )}
            {data.registry_info.operator_package && (
              <p><strong>Package Name:</strong> {data.registry_info.operator_package}</p>
            )}
            {data.registry_info.estimated_size && (
              <p><strong>Estimated Mirror Size:</strong> {data.registry_info.estimated_size}</p>
            )}
          </div>
        </div>
      )}

      {/* Configuration Selectors */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Mirroring Method Selector */}
        <div>
          <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">
            Mirroring Method:
          </h4>
          <div className="space-y-2">
            <button
              onClick={() => setMirrorMethod('oc-mirror')}
              className={`w-full p-3 rounded-lg border-2 text-left transition-colors ${
                mirrorMethod === 'oc-mirror'
                  ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20'
                  : 'border-gray-300 dark:border-gray-600 hover:border-indigo-300'
              }`}
            >
              <div className="flex items-center">
                <Server className={`w-4 h-4 mr-2 ${mirrorMethod === 'oc-mirror' ? 'text-indigo-600' : 'text-gray-600'}`} />
                <span className={`font-semibold text-sm ${mirrorMethod === 'oc-mirror' ? 'text-indigo-900 dark:text-indigo-100' : 'text-gray-900 dark:text-gray-100'}`}>
                  oc-mirror (Recommended)
                </span>
              </div>
            </button>

            <button
              onClick={() => setMirrorMethod('manual')}
              className={`w-full p-3 rounded-lg border-2 text-left transition-colors ${
                mirrorMethod === 'manual'
                  ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20'
                  : 'border-gray-300 dark:border-gray-600 hover:border-indigo-300'
              }`}
            >
              <div className="flex items-center">
                <Shield className={`w-4 h-4 mr-2 ${mirrorMethod === 'manual' ? 'text-indigo-600' : 'text-gray-600'}`} />
                <span className={`font-semibold text-sm ${mirrorMethod === 'manual' ? 'text-indigo-900 dark:text-indigo-100' : 'text-gray-900 dark:text-gray-100'}`}>
                  Manual Mirroring
                </span>
              </div>
            </button>
          </div>
        </div>

        {/* OCP Version Selector */}
        <div>
          <h4 className="text-sm font-semibold text-gray-900 dark:text-gray-100 mb-2">
            OpenShift Version:
          </h4>
          <div className="space-y-2">
            <button
              onClick={() => setOcpVersion('4.13')}
              className={`w-full p-3 rounded-lg border-2 text-left transition-colors ${
                ocpVersion === '4.13'
                  ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20'
                  : 'border-gray-300 dark:border-gray-600 hover:border-indigo-300'
              }`}
            >
              <p className={`font-semibold text-sm ${ocpVersion === '4.13' ? 'text-indigo-900 dark:text-indigo-100' : 'text-gray-900 dark:text-gray-100'}`}>
                4.13 and earlier (ICSP)
              </p>
            </button>

            <button
              onClick={() => setOcpVersion('4.14')}
              className={`w-full p-3 rounded-lg border-2 text-left transition-colors ${
                ocpVersion === '4.14'
                  ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20'
                  : 'border-gray-300 dark:border-gray-600 hover:border-indigo-300'
              }`}
            >
              <p className={`font-semibold text-sm ${ocpVersion === '4.14' ? 'text-indigo-900 dark:text-indigo-100' : 'text-gray-900 dark:text-gray-100'}`}>
                4.14 and later (IDMS)
              </p>
            </button>
          </div>
        </div>
      </div>

      {/* Sequential Workflow */}
      <DisconnectedWorkflow
        data={data}
        mirrorMethod={mirrorMethod}
        ocpVersion={ocpVersion}
      />
    </div>
  );
};

export default DisconnectedInstallation;
