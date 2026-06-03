import { AlertTriangle, XCircle, Info } from 'lucide-react';

function ProblemsList({ problems }) {
  if (!problems) return null;

  const { critical = [], warnings = [], info = [] } = problems;
  const totalProblems = critical.length + warnings.length + info.length;

  if (totalProblems === 0) {
    return (
      <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-6 text-center">
        <p className="text-green-700 dark:text-green-300 font-semibold">
          ✓ No problems detected!
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {critical.length > 0 && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <div className="p-4 border-b border-red-200 dark:border-red-800">
            <h3 className="text-lg font-semibold text-red-800 dark:text-red-200 flex items-center">
              <XCircle className="w-5 h-5 mr-2" />
              Critical Issues ({critical.length})
            </h3>
          </div>
          <div className="divide-y divide-red-200 dark:divide-red-800">
            {critical.map((problem, idx) => (
              <div key={idx} className="p-4">
                <p className="font-semibold text-red-900 dark:text-red-100">
                  {problem.title}
                </p>
                <p className="text-sm text-red-700 dark:text-red-300 mt-1">
                  {problem.description}
                </p>
                {problem.impact && (
                  <p className="text-xs text-red-600 dark:text-red-400 mt-2">
                    Impact: {problem.impact}
                  </p>
                )}
                {problem.resolution && (
                  <p className="text-xs text-red-800 dark:text-red-200 mt-2 bg-red-100 dark:bg-red-900/40 p-2 rounded">
                    Fix: {problem.resolution}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {warnings.length > 0 && (
        <div className="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg">
          <div className="p-4 border-b border-yellow-200 dark:border-yellow-800">
            <h3 className="text-lg font-semibold text-yellow-800 dark:text-yellow-200 flex items-center">
              <AlertTriangle className="w-5 h-5 mr-2" />
              Warnings ({warnings.length})
            </h3>
          </div>
          <div className="divide-y divide-yellow-200 dark:divide-yellow-800">
            {warnings.map((problem, idx) => (
              <div key={idx} className="p-4">
                <p className="font-semibold text-yellow-900 dark:text-yellow-100">
                  {problem.title}
                </p>
                <p className="text-sm text-yellow-700 dark:text-yellow-300 mt-1">
                  {problem.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {info.length > 0 && (
        <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
          <div className="p-4 border-b border-blue-200 dark:border-blue-800">
            <h3 className="text-lg font-semibold text-blue-800 dark:text-blue-200 flex items-center">
              <Info className="w-5 h-5 mr-2" />
              Information ({info.length})
            </h3>
          </div>
          <div className="divide-y divide-blue-200 dark:divide-blue-800">
            {info.map((problem, idx) => (
              <div key={idx} className="p-4">
                <p className="font-semibold text-blue-900 dark:text-blue-100">
                  {problem.title}
                </p>
                <p className="text-sm text-blue-700 dark:text-blue-300 mt-1">
                  {problem.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ProblemsList;
