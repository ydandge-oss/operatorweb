import { Lightbulb, ChevronDown, ChevronUp, Clock, Shield } from 'lucide-react';
import { useState } from 'react';

function RecommendationCard({ recommendation }) {
  const [expanded, setExpanded] = useState(false);

  const priorityColors = {
    critical: 'bg-red-100 dark:bg-red-900/20 border-red-300 dark:border-red-800 text-red-800 dark:text-red-200',
    high: 'bg-orange-100 dark:bg-orange-900/20 border-orange-300 dark:border-orange-800 text-orange-800 dark:text-orange-200',
    medium: 'bg-yellow-100 dark:bg-yellow-900/20 border-yellow-300 dark:border-yellow-800 text-yellow-800 dark:text-yellow-200',
    low: 'bg-blue-100 dark:bg-blue-900/20 border-blue-300 dark:border-blue-800 text-blue-800 dark:text-blue-200'
  };

  const riskColors = {
    low: 'text-green-600 dark:text-green-400',
    medium: 'text-yellow-600 dark:text-yellow-400',
    high: 'text-red-600 dark:text-red-400'
  };

  const colorClass = priorityColors[recommendation.priority] || priorityColors.medium;

  return (
    <div className={`border rounded-lg ${colorClass}`}>
      <div
        className="p-4 cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center">
              <Lightbulb className="w-5 h-5 mr-2 flex-shrink-0" />
              <h4 className="font-semibold">{recommendation.title}</h4>
            </div>
            <p className="text-sm mt-1 opacity-90">
              {recommendation.description}
            </p>
            <div className="flex items-center space-x-4 mt-2 text-xs">
              <span className="flex items-center">
                <Clock className="w-3 h-3 mr-1" />
                {recommendation.time_estimate}
              </span>
              <span className={`flex items-center ${riskColors[recommendation.risk]}`}>
                <Shield className="w-3 h-3 mr-1" />
                Risk: {recommendation.risk}
              </span>
              <span className="px-2 py-1 bg-white dark:bg-gray-800 rounded text-xs font-medium">
                {recommendation.category}
              </span>
            </div>
          </div>
          <button className="ml-4">
            {expanded ? (
              <ChevronUp className="w-5 h-5" />
            ) : (
              <ChevronDown className="w-5 h-5" />
            )}
          </button>
        </div>
      </div>

      {expanded && (
        <div className="border-t border-current/20 p-4">
          {recommendation.steps && recommendation.steps.length > 0 && (
            <div className="mb-4">
              <h5 className="font-semibold mb-2">Steps:</h5>
              <ol className="text-sm space-y-1">
                {recommendation.steps.map((step, idx) => (
                  <li key={idx} className="opacity-90">{step}</li>
                ))}
              </ol>
            </div>
          )}

          {recommendation.yaml_snippet && (
            <div>
              <h5 className="font-semibold mb-2">Configuration:</h5>
              <pre className="bg-gray-900 text-gray-100 p-3 rounded text-xs overflow-x-auto">
                {recommendation.yaml_snippet}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default RecommendationCard;
