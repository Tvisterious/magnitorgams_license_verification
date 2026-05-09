import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { logout } from '../services/auth';

const Layout = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { path: '/', label: 'Аналитики', icon: '👥' },
    { path: '/software', label: 'Версии ПО', icon: '⚙️' },
    { path: '/logs', label: 'Логи', icon: '📋' },
  ];

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h1>License Admin</h1>
          <p>Управление лицензиями</p>
        </div>
        
        <nav className="sidebar-nav">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`nav-link ${isActive ? 'active' : ''}`}
              >
                <span className="icon">{item.icon}</span>
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
        
        <button onClick={handleLogout} className="logout-btn">
          <span className="icon">🚪</span>
          <span>Выйти</span>
        </button>
      </aside>
      
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;