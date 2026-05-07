import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import FileUpload from '../components/FileUpload';
import Loading from '../components/Loading';
import { uploadMustGather } from '../api/client';
import { CheckCircle, XCircle, Clock } from 'lucide-react';

function Home() {
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);
  const navigate = useNavigate();

  const handleFileUpload = async (file) => {
    setUploadedFile(file);
    setUploading(true);
    setUploadStatus(null);

    try {
      const result = await uploadMustGather(file);
      setUploadStatus({ success: true, data: result });

      // Redirect to dashboard after 2 seconds
      setTimeout(() => {
        navigate(`/dashboard/${result.upload_id}`);
      }, 2000);
    } catch (error) {
      setUploadStatus({
        success: false,
        error: error.message || 'Upload failed'
      });
    } finally {
      setUploading(false);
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

        {uploadStatus && (
          <div className={`mt-8 max-w-2xl mx-auto p-6 rounded-lg ${
            uploadStatus.success
              ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800'
              : 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
          }`}>
            <div className="flex items-start space-x-3">
              {uploadStatus.success ? (
                <CheckCircle className="w-6 h-6 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              ) : (
                <XCircle className="w-6 h-6 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
              )}
              <div className="flex-1">
                <p className={`font-semibold ${
                  uploadStatus.success
                    ? 'text-green-800 dark:text-green-200'
                    : 'text-red-800 dark:text-red-200'
                }`}>
                  {uploadStatus.success ? '✓ Upload Successful!' : '✗ Upload Failed'}
                </p>
                <p className={`text-sm mt-1 ${
                  uploadStatus.success
                    ? 'text-green-700 dark:text-green-300'
                    : 'text-red-700 dark:text-red-300'
                }`}>
                  {uploadStatus.success
                    ? `File: ${uploadedFile?.name} • Redirecting to dashboard...`
                    : uploadStatus.error}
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
