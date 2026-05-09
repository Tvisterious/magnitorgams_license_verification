import { useState, useEffect } from 'react';
import { getVersions, getCurrentVersion, createVersion, setCurrentVersion } from '../services/software';

const Software = () => {
  const [versions, setVersions] = useState([]);
  const [currentVersion, setCurrentVersionState] = useState(null);
  const [newVersion, setNewVersion] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [versionsData, currentData] = await Promise.all([
        getVersions(),
        getCurrentVersion().catch(() => null),
      ]);
      setVersions(versionsData);
      setCurrentVersionState(currentData);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddVersion = async (e) => {
    e.preventDefault();
    if (!newVersion) return;
    try {
      await createVersion(newVersion);
      setNewVersion('');
      loadData();
    } catch (err) {
      alert('Ошибка добавления версии');
    }
  };

  const handleSetCurrent = async (version) => {
    try {
      await setCurrentVersion(version);
      loadData();
    } catch (err) {
      alert('Ошибка установки текущей версии');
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
        <h1>Управление версиями ПО</h1>
        <p>Добавление и настройка актуальных версий клиентского приложения</p>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>Текущая версия</h3>
        </div>
        <div className="table-container">
          <div style={{ padding: '1rem' }}>
            {currentVersion ? (
              <strong style={{ fontSize: '1.25rem', color: '#10b981' }}>
                {currentVersion.version}
              </strong>
            ) : (
              <span style={{ color: '#ef4444' }}>не установлена</span>
            )}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>Добавить новую версию</h3>
        </div>
        <div className="add-version-form">
          <input
            type="text"
            placeholder="Например: 1.1.0"
            value={newVersion}
            onChange={(e) => setNewVersion(e.target.value)}
          />
          <button onClick={handleAddVersion} className="btn btn-primary">
            Добавить
          </button>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3>Все версии</h3>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Версия</th>
                <th>Текущая</th>
                <th>Дата релиза</th>
                <th>Действия</th>
              </tr>
            </thead>
            <tbody>
              {versions.map(v => (
                <tr key={v.id}>
                  <td><strong>{v.version}</strong></td>
                  <td>{v.is_current ? '✅' : ''}</td>
                  <td>{new Date(v.release_date).toLocaleString()}</td>
                  <td>
                    {!v.is_current && (
                      <button
                        className="btn btn-secondary"
                        onClick={() => handleSetCurrent(v.version)}
                      >
                        Сделать текущей
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Software;