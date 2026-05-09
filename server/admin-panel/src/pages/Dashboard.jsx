import { useState, useEffect } from 'react';
import { getUsers, updateUserStatus } from '../services/users';
import { Link } from 'react-router-dom';

const Dashboard = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null); // для отслеживания загрузки конкретного пользователя

  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      const data = await getUsers();
      setUsers(data);
    } catch (err) {
      console.error(err);
      alert('Ошибка загрузки пользователей');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (userId, currentStatus) => {
    // Определяем новый статус
    let newStatus = '';
    if (currentStatus === 'pending') {
      newStatus = 'active';      // из ожидания -> активен
    } else if (currentStatus === 'active') {
      newStatus = 'blocked';     // из активен -> заблокирован
    } else if (currentStatus === 'blocked') {
      newStatus = 'active';      // из заблокирован -> активен
    }
    
    setActionLoading(userId);
    try {
      await updateUserStatus(userId, newStatus);
      // Обновляем список после успешного изменения
      await loadUsers();
    } catch (err) {
      console.error('Ошибка изменения статуса:', err);
      alert(err.response?.data?.detail || 'Ошибка изменения статуса');
    } finally {
      setActionLoading(null);
    }
  };

  // Функция для определения текста кнопки
  const getButtonText = (status) => {
    switch (status) {
      case 'pending':
        return 'Активировать';
      case 'active':
        return 'Заблокировать';
      case 'blocked':
        return 'Разблокировать';
      default:
        return 'Изменить статус';
    }
  };

  // Функция для определения класса кнопки
  const getButtonClass = (status) => {
    switch (status) {
      case 'pending':
        return 'btn-success';
      case 'active':
        return 'btn-danger';
      case 'blocked':
        return 'btn-success';
      default:
        return 'btn-secondary';
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="loading-spinner"></div>
        <div>Загрузка данных...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="content-header">
        <h1>Аналитики</h1>
        <p>Управление пользователями и их доступом к системе</p>
      </div>
      
      <div className="card">
        <div className="card-header">
          <h3>Список аналитиков ({users.length})</h3>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Логин</th>
                <th>Статус</th>
                <th>Действия</th>
                <th>Устройства</th>
              </tr>
            </thead>
            <tbody>
              {users.length === 0 ? (
                <tr>
                  <td colSpan="5" style={{ textAlign: 'center', padding: '2rem' }}>
                    Нет зарегистрированных аналитиков
                  </td>
                </tr>
              ) : (
                users.map(user => (
                  <tr key={user.id}>
                    <td>#{user.id}</td>
                    <td>
                      <strong>{user.username}</strong>
                      <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.25rem' }}>
                        Зарегистрирован: {new Date(user.created_at).toLocaleDateString()}
                      </div>
                    </td>
                    <td>
                      <span className={`status-badge ${user.status}`}>
                        {user.status === 'active' ? 'Активен' : 
                         user.status === 'blocked' ? 'Заблокирован' : 
                         'Ожидает подтверждения'}
                      </span>
                    </td>
                    <td>
                      <button
                        className={`btn ${getButtonClass(user.status)}`}
                        onClick={() => handleStatusChange(user.id, user.status)}
                        disabled={actionLoading === user.id}
                        style={{ minWidth: '120px' }}
                      >
                        {actionLoading === user.id ? (
                          <span>⏳</span>
                        ) : (
                          getButtonText(user.status)
                        )}
                      </button>
                    </td>
                    <td>
                      <Link 
                        to={`/users/${user.id}`} 
                        className="btn btn-secondary"
                        style={{ padding: '0.5rem 1rem', fontSize: '0.875rem' }}
                      >
                        📱 Просмотр ({user.devices?.length || 0})
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;