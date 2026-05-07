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
  });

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

export default apiClient;
