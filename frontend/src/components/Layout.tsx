import React from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex">
              <Link to="/" className="flex items-center px-2 text-xl font-bold text-primary-600">
                🎓 PlagiarismAI
              </Link>
              <div className="hidden sm:ml-6 sm:flex sm:space-x-4">
                <Link to="/" className="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 hover:text-primary-600">
                  Dashboard
                </Link>
                <Link to="/upload" className="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 hover:text-primary-600">
                  Upload
                </Link>
                <Link to="/reports" className="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 hover:text-primary-600">
                  Reports
                </Link>
                <Link to="/progress" className="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 hover:text-primary-600">
                  Progress
                </Link>
              </div>
            </div>
            <div className="flex items-center">
              <span className="text-sm text-gray-700 mr-4">
                {user?.full_name || user?.email}
              </span>
              <button
                onClick={handleLogout}
                className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
