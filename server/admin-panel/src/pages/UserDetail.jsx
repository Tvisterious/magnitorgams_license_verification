import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getUserDevices, updateDeviceStatus } from '../services/devices';

const UserDetail = () => {
  const { id } = useParams();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDevices();
  }, [id]);

  const loadDevices = async () => {
    try {
      const data = await getUserDevices(id);
      setDevices(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeviceStatus = async (deviceId, isAllowed) => {
    try {
      await updateDeviceStatus(deviceId, !isAllowed);
      loadDevices();
    } catch (err) {
      alert('Ошибка изменения статуса устройства');
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="loading-spinner"></div>
        <div>Загрузка устройств...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="content-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <Link to="/" className="btn btn-secondary" style={{ padding: '0.5rem 1rem' }}>
            ← Назад
          </Link>
          <h1>Устройства аналитика #{id}</h1>
        </div>
        <p>Управление доверенными устройствами пользователя</p>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>Список устройств</h3>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>MAC-адрес</th>
                <th>Статус</th>
                <th>Действия</th>
              </tr>
            </thead>
            <tbody>
              {devices.length === 0 ? (
                <tr>
                  <td colSpan="4" style={{ textAlign: 'center', padding: '2rem' }}>
                    У этого аналитика пока нет устройств
                  </td>
                </tr>
              ) : (
                devices.map(device => (
                  <tr key={device.id}>
                    <td>#{device.id}</td>
                    <td><code style={{ background: '#f1f5f9', padding: '0.25rem 0.5rem', borderRadius: '6px' }}>{device.mac_address}</code></td>
                    <td>
                      <span className={`status-badge ${device.is_allowed ? 'active' : 'blocked'}`}>
                        {device.is_allowed ? 'Разрешено' : 'Заблокировано'}
                      </span>
                    </td>
                    <td>
                      <button
                        className={`btn ${device.is_allowed ? 'btn-danger' : 'btn-success'}`}
                        onClick={() => handleDeviceStatus(device.id, device.is_allowed)}
                      >
                        {device.is_allowed ? 'Заблокировать' : 'Разрешить'}
                      </button>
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

export default UserDetail;