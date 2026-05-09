import api from '../api/axios';

export const login = async (username, password, client_version) => {
  const response = await api.post('/auth/login', {
    username,
    password,
    client_version,
  });
  if (response.data.access_token) {
    localStorage.setItem('access_token', response.data.access_token);
  }
  return response.data;
};

export const logout = () => {
  localStorage.removeItem('access_token');
};

export const isAuthenticated = () => {
  return !!localStorage.getItem('access_token');
};