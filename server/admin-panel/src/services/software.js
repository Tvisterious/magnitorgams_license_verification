import api from '../api/axios';

export const getVersions = async () => {
  const response = await api.get('/admin/software/versions');
  return response.data;
};

export const getCurrentVersion = async () => {
  const response = await api.get('/admin/software/current');
  return response.data;
};

export const createVersion = async (version) => {
  const response = await api.post('/admin/software/versions', { version });
  return response.data;
};

export const setCurrentVersion = async (version) => {
  const response = await api.put('/admin/software/current', { version });
  return response.data;
};