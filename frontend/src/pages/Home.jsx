import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import FileUpload from '../components/FileUpload';
import Loading from '../components/Loading';
import { uploadMustGather, getUploadStatus } from '../api/client';
import { CheckCircle, XCircle, Clock, Loader } from 'lucide-react';

function Home() {
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [parsing, setParsing] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);
  const [statusMessage, setStatusMessage] = useState('');
  const navigate = useNavigate();
  const pollIntervalRef = useRef(null);

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
    };
  }, []);

  const pollUploadStatus = async (uploadId) => {
    try {
      const status = await getUploadStatus(uploadId);

      if (status.status === 'parsed') {
        // Parsing complete
        clearInterval(pollIntervalRef.current);
        setParsing(false);
        setStatusMessage('Parsing complete! Redirecting to dashboard...');

        // Redirect to dashboard
        setTimeout(() => {
          navigate(`/dashboard/${uploadId}`);
        }, 1000);
      } else if (status.status === 'error') {
        // Parsing error
        clearInterval(pollIntervalRef.current);
        setParsing(false);
        setUploadStatus({
          success: false,
          error: status.error || 'Error parsing must-gather'
        });
      } else if (status.status === 'parsing') {
        setStatusMessage('Parsing must-gather... This may take a few minutes for large files.');
      } else if (status.status === 'uploaded') {
        setStatusMessage('Upload complete. Starting parser...');
      }
    } catch (error) {
      console.error('Error polling status:', error);
      clearInterval(pollIntervalRef.current);
      setParsing(false);
      setUploadStatus({
        success: false,
        error: 'Error checking upload status'
      });
    }
  };

  const handleFileUpload = async (file) => {
    setUploadedFile(file);
    setUploading(true);
    setUploadStatus(null);
    setStatusMessage('Uploading file...');

    try {
      const result = await uploadMustGather(file);

      if (result.success) {
        // Upload successful, start polling for parsing status
        setUploading(false);
        setParsing(true);
        setStatusMessage('Upload complete. Starting parser...');

        // Start polling every 2 seconds
        pollIntervalRef.current = setInterval(() => {
          pollUploadStatus(result.upload_id);
        }, 2000);

        // Poll immediately
        pollUploadStatus(result.upload_id);
      } else {
        setUploading(false);
        setUploadStatus({
          success: false,
          error: result.error || 'Upload failed'
        });
      }
    } catch (error) {
      setUploading(false);
      setUploadStatus({
        success: false,
        error: error.message || 'Upload failed'
      });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold text-gray-900 dark:text-white mb-4">
            OperatorWeb
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
            OpenShift Operator Dependency & Upgrade Impact Analyzer
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
            Analyze operator dependencies, check upgrade compatibility, and prevent failures
          </p>
        </div>

        {/* Upload Section */}
        <div className="max-w-2xl mx-auto">
          <FileUpload onFileUpload={handleFileUpload} />
        </div>

        {/* Upload Status */}
        {uploading && (
          <div className="mt-8 max-w-2xl mx-auto">
            <Loading message="Uploading must-gather..." />
          </div>
        )}

        {/* Parsing Status */}
        {parsing && (
          <div className="mt-8 max-w-2xl mx-auto p-6 rounded-lg bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800">
            <div className="flex items-start space-x-3">
              <Loader className="w-6 h-6 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-0.5 animate-spin" />
              <div className="flex-1">
                <p className="font-semibold text-blue-800 dark:text-blue-200">
                  Processing...
                </p>
                <p className="text-sm mt-1 text-blue-700 dark:text-blue-300">
                  {statusMessage}
                </p>
                <p className="text-xs mt-2 text-blue-600 dark:text-blue-400">
                  File: {uploadedFile?.name}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Error Status */}
        {uploadStatus && !uploadStatus.success && (
          <div className="mt-8 max-w-2xl mx-auto p-6 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800">
            <div className="flex items-start space-x-3">
              <XCircle className="w-6 h-6 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
              <div className="flex-1">
                <p className="font-semibold text-red-800 dark:text-red-200">
                  ✗ Upload Failed
                </p>
                <p className="text-sm mt-1 text-red-700 dark:text-red-300">
                  {uploadStatus.error}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Recent Analyses (Placeholder) */}
        <div className="mt-16 max-w-4xl mx-auto">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">
            Recent Analyses
          </h2>
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-8">
            <div className="text-center text-gray-500 dark:text-gray-400">
              <Clock className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p>No recent analyses yet</p>
              <p className="text-sm mt-1">Upload a must-gather to get started</p>
            </div>
          </div>
        </div>

        {/* Features */}
        <div className="mt-16 max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="text-center">
            <div className="w-16 h-16 bg-indigo-100 dark:bg-indigo-900/30 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">📊</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              Dependency Analysis
            </h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              Visualize operator dependencies and detect circular references
            </p>
          </div>

          <div className="text-center">
            <div className="w-16 h-16 bg-purple-100 dark:bg-purple-900/30 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">🎯</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              Upgrade Impact
            </h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              Check compatibility and predict upgrade failures before they happen
            </p>
          </div>

          <div className="text-center">
            <div className="w-16 h-16 bg-pink-100 dark:bg-pink-900/30 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">🤖</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              AI-Powered Insights
            </h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              Get intelligent recommendations and troubleshooting guidance
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Home;
