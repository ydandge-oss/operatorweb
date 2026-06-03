import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadMustGather = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    timeout: 60000, // 1 minute timeout for upload (parsing happens in background)
    maxBodyLength: Infinity,
    maxContentLength: Infinity,
  });

  return response.data;
};

export const getUploadStatus = async (uploadId) => {
  const response = await apiClient.get(`/status/${uploadId}`);
  return response.data;
};

export const getOperators = async (uploadId) => {
  const response = await apiClient.get(`/operators/${uploadId}`);
  return response.data;
};

export const analyzeCluster = async (uploadId) => {
  const response = await apiClient.get(`/analyze/${uploadId}`);
  return response.data;
};

export const checkUpgrade = async (uploadId, targetVersion) => {
  const response = await apiClient.get(`/upgrade-check/${uploadId}`, {
    params: { target: targetVersion },
  });
  return response.data;
};

export const getProblems = async (uploadId, targetVersion = null) => {
  const params = targetVersion ? { target: targetVersion } : {};
  const response = await apiClient.get(`/problems/${uploadId}`, { params });
  return response.data;
};

export const getRecommendations = async (uploadId, targetVersion = null) => {
  const params = targetVersion ? { target: targetVersion } : {};
  const response = await apiClient.get(`/recommendations/${uploadId}`, { params });
  return response.data;
};

export const getDependencies = async (uploadId) => {
  const response = await apiClient.get(`/dependencies/${uploadId}`);
  return response.data;
};

export const cleanupUpload = async (uploadId) => {
  const response = await apiClient.delete(`/cleanup/${uploadId}`);
  return response.data;
};

export const cleanupAllUploads = async () => {
  const response = await apiClient.delete('/cleanup-all');
  return response.data;
};

// Operator Commands
export const getOperatorCommands = async (operatorName) => {
  const response = await apiClient.get(`/operator-commands/${encodeURIComponent(operatorName)}`);
  return response.data;
};

// =============================================================================
// ADMIN / DATA MANAGEMENT APIs
// =============================================================================

// Operator Catalog
export const getOperatorCatalog = async () => {
  const response = await apiClient.get('/admin/operator-catalog');
  return response.data;
};

export const addOperatorToCatalog = async (operatorData) => {
  const response = await apiClient.post('/admin/operator-catalog', operatorData);
  return response.data;
};

export const deleteOperatorFromCatalog = async (operatorName) => {
  const response = await apiClient.delete(`/admin/operator-catalog/${operatorName}`);
  return response.data;
};

// Compatibility Matrix
export const getCompatibilityMatrix = async () => {
  const response = await apiClient.get('/admin/compatibility-matrix');
  return response.data;
};

export const addCompatibilityEntry = async (entryData) => {
  const response = await apiClient.post('/admin/compatibility-matrix', entryData);
  return response.data;
};

export const deleteCompatibilityEntry = async (ocpVersion, operatorName) => {
  const response = await apiClient.delete(`/admin/compatibility-matrix/${ocpVersion}/${operatorName}`);
  return response.data;
};

// Upgrade Requirements
export const getUpgradeRequirements = async () => {
  const response = await apiClient.get('/admin/upgrade-requirements');
  return response.data;
};

export const addUpgradeRequirement = async (requirementData) => {
  const response = await apiClient.post('/admin/upgrade-requirements', requirementData);
  return response.data;
};

// Helpers
export const getOCPVersions = async () => {
  const response = await apiClient.get('/admin/ocp-versions');
  return response.data;
};

export const getCategories = async () => {
  const response = await apiClient.get('/admin/categories');
  return response.data;
};

// Operator Commands (Admin)
export const getAllOperatorCommands = async () => {
  const response = await apiClient.get('/admin/operator-commands');
  return response.data;
};

export const addOperatorCommands = async (operatorName, commandsData) => {
  const response = await apiClient.post(`/admin/operator-commands/${encodeURIComponent(operatorName)}`, commandsData);
  return response.data;
};

export const deleteOperatorCommands = async (operatorName) => {
  const response = await apiClient.delete(`/admin/operator-commands/${encodeURIComponent(operatorName)}`);
  return response.data;
};

export default apiClient;
