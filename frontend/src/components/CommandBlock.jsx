import { useState } from 'react';
import { Copy, Check, Terminal, ChevronDown, ChevronUp } from 'lucide-react';

/**
 * CommandBlock - Reusable component for displaying CLI commands
 *
 * Features:
 * - Syntax highlighting
 * - Copy-to-clipboard functionality
 * - Step numbering
 * - Required/Optional indicators
 * - Collapsible for long commands
 */
const CommandBlock = ({ command, step, description, required = true, collapsible = false }) => {
  const [copied, setCopied] = useState(false);
  const [expanded, setExpanded] = useState(!collapsible);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(command);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  const isMultiLine = command && command.includes('\n');

  return (
    <div className="mb-3">
      {/* Command Header */}
      <div className="flex items-start justify-between mb-1">
        <div className="flex items-start gap-2 flex-1">
          {step && (
            <span className="inline-flex items-center justify-center w-6 h-6 text-xs font-bold text-white bg-blue-600 dark:bg-blue-500 rounded-full flex-shrink-0">
              {step}
            </span>
          )}
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900 dark:text-gray-100">
              {description}
            </p>
            {required !== undefined && (
              <span className={`inline-block mt-1 px-2 py-0.5 text-xs font-medium rounded ${
                required
                  ? 'bg-red-100 dark:bg-red-900/40 text-red-800 dark:text-red-200 border border-red-300 dark:border-red-700'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 border border-gray-300 dark:border-gray-600'
              }`}>
                {required ? 'Required' : 'Optional'}
              </span>
            )}
          </div>
        </div>

        {/* Collapse/Expand button for long commands */}
        {collapsible && isMultiLine && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="ml-2 p-1 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
            title={expanded ? 'Collapse' : 'Expand'}
          >
            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        )}
      </div>

      {/* Command Block */}
      {command && (expanded || !collapsible) && (
        <div className="relative group">
          <div className="relative">
            <div className="absolute top-2 left-2 text-gray-500 dark:text-gray-400">
              <Terminal className="w-4 h-4" />
            </div>

            <pre className="bg-gray-900 dark:bg-gray-800 text-gray-100 dark:text-gray-200 rounded-lg p-3 pl-10 pr-12 overflow-x-auto text-sm font-mono border border-gray-700 dark:border-gray-600">
              <code>{command}</code>
            </pre>

            {/* Copy Button */}
            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 p-1.5 rounded bg-gray-800 dark:bg-gray-700 hover:bg-gray-700 dark:hover:bg-gray-600 text-gray-300 hover:text-white transition-colors opacity-0 group-hover:opacity-100"
              title="Copy to clipboard"
            >
              {copied ? (
                <Check className="w-4 h-4 text-green-400" />
              ) : (
                <Copy className="w-4 h-4" />
              )}
            </button>
          </div>

          {/* Copy feedback */}
          {copied && (
            <div className="absolute -top-8 right-0 bg-green-600 text-white text-xs px-2 py-1 rounded shadow-lg">
              Copied!
            </div>
          )}
        </div>
      )}
    </div>
  );
};

/**
 * CommandList - Component for displaying a list of commands
 */
export const CommandList = ({ commands, title }) => {
  if (!commands || commands.length === 0) return null;

  return (
    <div className="space-y-2">
      {title && (
        <h4 className="font-semibold text-gray-900 dark:text-gray-100 mb-3">
          {title}
        </h4>
      )}
      {commands.map((cmd, index) => (
        <CommandBlock
          key={index}
          command={cmd.command}
          step={cmd.step}
          description={cmd.description}
          required={cmd.required}
          collapsible={cmd.command && cmd.command.length > 200}
        />
      ))}
    </div>
  );
};

// Export both as named and default
export { CommandBlock };
export default CommandBlock;
