import { useState, useEffect } from 'react';
import { getLogs } from '../services/logs';

const Logs = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadLogs();
  }, []);

  const loadLogs = async () => {
    try {
      const data = await getLogs(0, 200);
      setLogs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return (
    <div className="loading">
      <div className="loading-spinner"></div>
      <div>Загрузка...</div>
    </div>
  );

  return (
    <div>
      <div className="content-header">
        <h1>Логи действий</h1>
        <p>Журнал всех операций, выполненных в системе</p>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>История событий</h3>
        </div>
        <div className="table-container">
          <table className="logs-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Пользователь</th>
                <th>Действие</th>
                <th>Детали</th>
                <th>IP</th>
                <th>Время</th>
              </tr>
            </thead>
            <tbody>
              {logs.map(log => (
                <tr key={log.id}>
                  <td>{log.id}</td>
                  <td>{log.user_id || '—'}</td>
                  <td>{log.action_type}</td>
                  <td>
                    <pre>{JSON.stringify(log.details, null, 2)}</pre>
                  </td>
                  <td>{log.ip_address || '—'}</td>
                  <td>{new Date(log.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Logs;