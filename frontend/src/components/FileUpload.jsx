import { useState } from 'react';
import { Upload } from 'lucide-react';

function FileUpload({ onFileUpload }) {
  const [dragActive, setDragActive] = useState(false);
  const [fileName, setFileName] = useState(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      setFileName(file.name);
      onFileUpload(file);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setFileName(file.name);
      onFileUpload(file);
    }
  };

  return (
    <div
      className={`relative border-2 border-dashed rounded-xl p-12 text-center transition-all duration-200 ${
        dragActive
          ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20 scale-105'
          : 'border-gray-300 dark:border-gray-600 hover:border-indigo-400 hover:bg-gray-50 dark:hover:bg-gray-800'
      }`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      <input
        type="file"
        accept=".tar.gz,.tar,.zip"
        onChange={handleChange}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
      />

      <div className="space-y-4">
        <div className="flex justify-center">
          <Upload className={`w-16 h-16 ${dragActive ? 'text-indigo-500' : 'text-gray-400'} transition-colors`} />
        </div>
        <div>
          <p className="text-lg font-semibold text-gray-700 dark:text-gray-300">
            {fileName ? fileName : 'Drag & Drop Must-gather Archive'}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
            or click to browse
          </p>
        </div>
        <p className="text-xs text-gray-400">
          Supports: .tar.gz, .tar, .zip (max 500MB)
        </p>
      </div>
    </div>
  );
}

export default FileUpload;
