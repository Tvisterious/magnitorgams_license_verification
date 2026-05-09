import api from '../api/axios';

export const getLogs = async (skip = 0, limit = 100, userId = null) => {
  const params = { skip, limit };
  if (userId) params.user_id = userId;
  const response = await api.get('/admin/logs', { params });
  return response.data;
};