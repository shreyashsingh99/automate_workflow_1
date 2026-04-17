import { LogOut, Workflow } from 'lucide-react';
import { Link, Outlet, useNavigate } from 'react-router-dom';
import { logout } from '../api/client';
import { useAuth } from '../hooks/useAuth';

export default function Layout() {
  const { setToken } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    setToken(null);
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2 text-indigo-600 font-bold text-xl">
            <Workflow className="w-6 h-6" />
            Workflow Engine
          </Link>
          <button
            onClick={handleLogout}
            className="flex items-center gap-1.5 text-sm text-gray-600 hover:text-gray-900 transition-colors cursor-pointer"
          >
            <LogOut className="w-4 h-4" />
            Sign out
          </button>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>
    </div>
  );
}
