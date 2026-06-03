import { useState } from 'react';
import { CommandBlock } from './CommandBlock';
import { CheckCircle, Circle, ChevronRight } from 'lucide-react';

/**
 * DisconnectedWorkflow - Sequential step-by-step workflow for disconnected installation
 */
const DisconnectedWorkflow = ({ data, mirrorMethod, ocpVersion }) => {
  const [completedPhases, setCompletedPhases] = useState([]);

  if (!data) return null;

  const togglePhase = (phaseNum) => {
    if (completedPhases.includes(phaseNum)) {
      setCompletedPhases(completedPhases.filter(p => p !== phaseNum));
    } else {
      setCompletedPhases([...completedPhases, phaseNum]);
    }
  };

  const PhaseHeader = ({ num, title, description, completed }) => (
    <div
      onClick={() => togglePhase(num)}
      className={`flex items-center p-4 rounded-lg border-2 cursor-pointer transition-all ${
        completed
          ? 'border-green-500 bg-green-50 dark:bg-green-900/20'
          : 'border-blue-500 bg-blue-50 dark:bg-blue-900/20 hover:border-blue-600'
      }`}
    >
      <div className="flex-shrink-0">
        {completed ? (
          <CheckCircle className="w-8 h-8 text-green-600 dark:text-green-400" />
        ) : (
          <div className="w-8 h-8 rounded-full bg-blue-600 dark:bg-blue-500 flex items-center justify-center text-white font-bold">
            {num}
          </div>
        )}
      </div>
      <div className="ml-4 flex-1">
        <h3 className={`font-bold text-lg ${completed ? 'text-green-900 dark:text-green-100' : 'text-blue-900 dark:text-blue-100'}`}>
          Phase {num}: {title}
        </h3>
        <p className={`text-sm mt-1 ${completed ? 'text-green-700 dark:text-green-300' : 'text-blue-700 dark:text-blue-300'}`}>
          {description}
        </p>
      </div>
      <ChevronRight className={`w-5 h-5 ${completed ? 'text-green-600' : 'text-blue-600'}`} />
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Workflow Overview */}
      <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-900/20 dark:to-indigo-900/20 border border-blue-200 dark:border-blue-700 rounded-lg">
        <h3 className="font-bold text-blue-900 dark:text-blue-100 mb-2">📋 Disconnected Installation Workflow</h3>
        <p className="text-sm text-blue-800 dark:text-blue-200 mb-3">
          Follow these 5 phases in sequence. Click on each phase header to mark as completed.
        </p>
        <div className="flex items-center space-x-2 text-xs">
          <span className="px-2 py-1 bg-white dark:bg-gray-800 rounded border border-blue-300 dark:border-blue-600">
            ☁️ Bastion Host (Internet)
          </span>
          <ChevronRight className="w-3 h-3" />
          <span className="px-2 py-1 bg-white dark:bg-gray-800 rounded border border-blue-300 dark:border-blue-600">
            🔄 Transfer to Registry
          </span>
          <ChevronRight className="w-3 h-3" />
          <span className="px-2 py-1 bg-white dark:bg-gray-800 rounded border border-blue-300 dark:border-blue-600">
            🔒 Air-Gapped Cluster
          </span>
        </div>
      </div>

      {/* PHASE 1: Preparation */}
      <div>
        <PhaseHeader
          num={1}
          title="Preparation & Prerequisites"
          description="Set up your environment and verify requirements"
          completed={completedPhases.includes(1)}
        />
        <div className="mt-3 ml-12 space-y-3">
          <div className="p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <h4 className="font-semibold text-gray-900 dark:text-white mb-2">✅ Prerequisites Checklist:</h4>
            <ul className="space-y-2 text-sm">
              {data.prerequisites?.map((prereq, idx) => (
                <li key={idx} className="flex items-start">
                  <Circle className="w-4 h-4 mr-2 mt-0.5 text-gray-400" />
                  <span className="text-gray-700 dark:text-gray-300">{prereq}</span>
                </li>
              ))}
            </ul>
          </div>

          {data.yaml_samples?.imageset_config && (
            <div>
              <CommandBlock
                description="📝 Create ImageSetConfiguration file (save as imageset-config.yaml)"
                command={data.yaml_samples.imageset_config}
                required={true}
                collapsible={true}
              />
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 ml-2">
                💡 This file defines what to mirror. Customize the registry URL and operator channels as needed.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* PHASE 2: Mirror Images */}
      <div>
        <PhaseHeader
          num={2}
          title="Mirror Operator Images"
          description={`Using ${mirrorMethod === 'oc-mirror' ? 'oc-mirror (automated)' : 'manual commands'} - Run on bastion host with internet access`}
          completed={completedPhases.includes(2)}
        />
        <div className="mt-3 ml-12">
          <div className="p-4 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-700 rounded-lg mb-3">
            <p className="text-sm text-yellow-800 dark:text-yellow-200">
              <strong>⚠️ Run on bastion host:</strong> This step requires internet access to download images from Red Hat registries.
            </p>
          </div>

          {mirrorMethod === 'oc-mirror' && data.oc_mirror_approach?.commands && (
            <div className="space-y-3">
              <h4 className="font-semibold text-gray-900 dark:text-white">Using oc-mirror (Recommended):</h4>
              {data.oc_mirror_approach.commands.map((cmd, idx) => (
                <div key={idx}>
                  <CommandBlock
                    step={cmd.step}
                    description={cmd.description}
                    command={cmd.command}
                    required={cmd.required}
                  />
                  {idx === 0 && (
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 ml-8">
                      💡 Use the imageset-config.yaml file created in Phase 1
                    </p>
                  )}
                  {idx === 1 && (
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 ml-8">
                      ⏱️ This may take 30-60 minutes depending on operator size. Images are downloaded to your registry.
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}

          {mirrorMethod === 'manual' && data.manual_mirror_approach?.commands && (
            <div className="space-y-3">
              <h4 className="font-semibold text-gray-900 dark:text-white">Using Manual Mirroring:</h4>
              {data.manual_mirror_approach.commands.map((cmd, idx) => (
                <CommandBlock
                  key={idx}
                  step={cmd.step}
                  description={cmd.description}
                  command={cmd.command}
                  required={cmd.required}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* PHASE 3: Configure Image Mirroring */}
      <div>
        <PhaseHeader
          num={3}
          title="Configure Image Source Policy"
          description={`Apply ${ocpVersion === '4.13' ? 'ICSP' : 'IDMS'} to redirect image pulls - Run on OpenShift cluster`}
          completed={completedPhases.includes(3)}
        />
        <div className="mt-3 ml-12">
          <div className="p-4 bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-200 dark:border-indigo-700 rounded-lg mb-3">
            <p className="text-sm text-indigo-800 dark:text-indigo-200">
              <strong>🔒 Run on cluster:</strong> This configures OpenShift to pull images from your private registry instead of the internet.
            </p>
          </div>

          {ocpVersion === '4.13' && data.yaml_samples?.icsp && (
            <div>
              <CommandBlock
                description="📝 Apply ImageContentSourcePolicy (ICSP) for OCP 4.13 and earlier"
                command={data.yaml_samples.icsp}
                required={true}
                collapsible={true}
              />
              <div className="mt-3 p-3 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-700 rounded text-sm">
                <p className="text-orange-800 dark:text-orange-200">
                  ⚠️ <strong>Node restart required:</strong> Applying ICSP will trigger a rolling restart of all cluster nodes. This may take 30-60 minutes.
                </p>
              </div>
            </div>
          )}

          {ocpVersion === '4.14' && data.yaml_samples?.idms && (
            <div>
              <CommandBlock
                description="📝 Apply ImageDigestMirrorSet (IDMS) for OCP 4.14 and later"
                command={data.yaml_samples.idms}
                required={true}
                collapsible={true}
              />
              <div className="mt-3 p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-700 rounded text-sm">
                <p className="text-green-800 dark:text-green-200">
                  ✅ <strong>Improved:</strong> IDMS applies faster than ICSP and includes mirrorSourcePolicy for better control.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* PHASE 4: Create CatalogSource */}
      <div>
        <PhaseHeader
          num={4}
          title="Deploy Mirrored Catalog"
          description="Create CatalogSource pointing to your mirrored registry"
          completed={completedPhases.includes(4)}
        />
        <div className="mt-3 ml-12 space-y-3">
          {data.yaml_samples?.catalogsource && (
            <div>
              <CommandBlock
                description="📝 Apply CatalogSource to make operators available"
                command={data.yaml_samples.catalogsource}
                required={true}
                collapsible={true}
              />
            </div>
          )}

          <div className="p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <h4 className="font-semibold text-gray-900 dark:text-white mb-2">Verify CatalogSource is ready:</h4>
            <CommandBlock
              description="Check catalog status (should show READY)"
              command="oc get catalogsource -n openshift-marketplace"
              required={true}
            />
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              ⏱️ Wait until the catalog shows "READY" state before proceeding. This may take 2-5 minutes.
            </p>
          </div>
        </div>
      </div>

      {/* PHASE 5: Install Operator */}
      <div>
        <PhaseHeader
          num={5}
          title="Install Operator"
          description="Create namespace and subscribe to operator from mirrored catalog"
          completed={completedPhases.includes(5)}
        />
        <div className="mt-3 ml-12 space-y-3">
          {data.installation_commands && data.installation_commands.length > 0 && (
            <div className="space-y-3">
              {data.installation_commands.map((cmd, idx) => (
                <div key={idx}>
                  <CommandBlock
                    step={cmd.step}
                    description={cmd.description}
                    command={cmd.command}
                    required={cmd.required}
                  />
                  {cmd.step === 3 && data.yaml_samples?.subscription && (
                    <div className="mt-2 ml-8">
                      <p className="text-xs text-gray-600 dark:text-gray-400 mb-2">
                        Or use this complete Subscription YAML:
                      </p>
                      <CommandBlock
                        description="📝 Complete Subscription YAML (alternative to inline command above)"
                        command={data.yaml_samples.subscription}
                        required={false}
                        collapsible={true}
                      />
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Verification */}
          {data.post_install_verification && data.post_install_verification.length > 0 && (
            <div className="p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-700 rounded-lg">
              <h4 className="font-semibold text-green-900 dark:text-green-100 mb-2">✅ Verify Installation:</h4>
              <div className="space-y-2">
                {data.post_install_verification.map((cmd, idx) => (
                  <CommandBlock
                    key={idx}
                    description={cmd.description}
                    command={cmd.command}
                  />
                ))}
              </div>
              <p className="text-xs text-green-700 dark:text-green-300 mt-3">
                💡 All pod images should point to <code className="px-1 py-0.5 bg-green-200 dark:bg-green-800 rounded">$&#123;REGISTRY&#125;</code> instead of registry.redhat.io
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Completion Summary */}
      {completedPhases.length === 5 && (
        <div className="p-6 bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-900/20 dark:to-emerald-900/20 border-2 border-green-500 dark:border-green-600 rounded-lg text-center">
          <div className="text-4xl mb-2">🎉</div>
          <h3 className="text-xl font-bold text-green-900 dark:text-green-100 mb-2">
            Disconnected Installation Complete!
          </h3>
          <p className="text-green-700 dark:text-green-300">
            Your operator is now running in your air-gapped environment, pulling all images from your private registry.
          </p>
        </div>
      )}

      {/* Notes */}
      {data.notes && data.notes.length > 0 && (
        <div className="p-4 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg">
          <h4 className="font-semibold text-gray-900 dark:text-white mb-2">📌 Important Notes:</h4>
          <ul className="list-disc list-inside space-y-1 text-sm text-gray-700 dark:text-gray-300">
            {data.notes.map((note, idx) => (
              <li key={idx}>{note}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Estimated Time */}
      {data.estimated_time && (
        <div className="text-sm text-gray-600 dark:text-gray-400 text-center">
          ⏱️ <strong>Total Estimated Time:</strong> {data.estimated_time}
        </div>
      )}
    </div>
  );
};

export default DisconnectedWorkflow;
