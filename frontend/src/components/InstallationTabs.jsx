import { useState } from 'react';

/**
 * InstallationTabs - Reusable tabs component for switching between
 * Connected and Disconnected installation modes
 */
const InstallationTabs = ({ children, defaultTab = 'connected' }) => {
  const [activeTab, setActiveTab] = useState(defaultTab);

  return (
    <div className="installation-tabs">
      {/* Tab Headers */}
      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-4">
        <button
          onClick={() => setActiveTab('connected')}
          className={`px-6 py-3 font-medium text-sm transition-colors relative ${
            activeTab === 'connected'
              ? 'text-indigo-600 dark:text-indigo-400'
              : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
          }`}
        >
          <span className="flex items-center space-x-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span>Connected</span>
          </span>
          {activeTab === 'connected' && (
            <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-indigo-600 dark:bg-indigo-400"></div>
          )}
        </button>

        <button
          onClick={() => setActiveTab('disconnected')}
          className={`px-6 py-3 font-medium text-sm transition-colors relative ${
            activeTab === 'disconnected'
              ? 'text-indigo-600 dark:text-indigo-400'
              : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
          }`}
        >
          <span className="flex items-center space-x-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
            </svg>
            <span>Disconnected/Air-Gapped</span>
          </span>
          {activeTab === 'disconnected' && (
            <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-indigo-600 dark:bg-indigo-400"></div>
          )}
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {children({ activeTab })}
      </div>
    </div>
  );
};

export default InstallationTabs;
