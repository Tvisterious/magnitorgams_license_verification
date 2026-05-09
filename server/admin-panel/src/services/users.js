import api from '../api/axios';

export const getUsers = async (skip = 0, limit = 100) => {
  const response = await api.get('/admin/users', { params: { skip, limit } });
  return response.data;
};

export const updateUserStatus = async (userId, status) => {
  const response = await api.put(`/admin/users/${userId}/status`, { status });
  return response.data;
};