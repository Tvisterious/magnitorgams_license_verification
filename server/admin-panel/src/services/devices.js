import api from '../api/axios';

export const getUserDevices = async (userId) => {
  const response = await api.get(`/admin/users/${userId}/devices`);
  return response.data;
};

export const updateDeviceStatus = async (deviceId, isAllowed) => {
  const response = await api.put(`/admin/devices/${deviceId}/status`, { is_allowed: isAllowed });
  return response.data;
};