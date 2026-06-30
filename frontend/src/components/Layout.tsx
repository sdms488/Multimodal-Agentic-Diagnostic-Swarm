import React, { useState } from 'react';
import { Outlet, useLocation, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import {
  LayoutDashboard,
  Server,
  ClipboardList,
  Activity,
  BarChart3,
  Settings,
  ChevronLeft,
  ChevronRight,
  Zap,
  Wrench,
  Upload,
  LogOut,
  MessageSquare,
  Bell,
  Sun,
  Moon,
} from 'lucide-react';

const NAV_ITEMS = [
  { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { label: 'Machines', path: '/machines', icon: Server },
  { label: 'Register Machine', path: '/machines/new', icon: Wrench },
  { divider: true, label: 'DIAGNOSTICS' },
  { label: 'Live Diagnosis', path: '/diagnosis', icon: Activity },
  { label: 'Chat', path: '/chat', icon: MessageSquare },
  { label: 'Reports', path: '/reports', icon: ClipboardList },
  { divider: true, label: 'UPLOADS' },
  { label: 'Upload', path: '/upload', icon: Upload },
  { divider: true, label: 'ANALYTICS' },
  { label: 'Maintenance', path: '/maintenance', icon: Wrench },
  { label: 'Fleet Analytics', path: '/analytics', icon: BarChart3 },
  { divider: true, label: 'ADMIN' },
  { label: 'Notifications', path: '/notifications', icon: Bell },
  { label: 'Settings', path: '/settings', icon: Settings },
];

const PAGE_TITLES: Record<string, string> = {
  '/dashboard': 'Command Center',
  '/machines': 'Machine Fleet',
  '/machines/new': 'Register Machine',
  '/diagnosis': 'Live Swarm Diagnosis',
  '/reports': 'Reports & Analytics',
  '/upload': 'Upload Media',
  '/chat': 'Diagnostic Chat',
  '/analytics': 'Analytics',
  '/maintenance': 'Maintenance Dashboard',
  '/notifications': 'Notifications',
  '/settings': 'Settings',
};

export default function Layout() {
  const [collapsed, setCollapsed] = useState(false);
  const { user, logout } = useAuth();
  const toast = useToast();
  const { theme, toggleTheme } = useTheme();
  const { pathname } = useLocation();

  const title = PAGE_TITLES[pathname] || 'Industrial Asset Intelligence';

  const handleLogout = () => {
    logout();
    toast('Logged out successfully.', { type: 'success' });
  };

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      <div className="aurora-bg" />
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex flex-col border-r border-border bg-sidebar transition-all duration-300 ${collapsed ? 'w-16' : 'w-64'}`}
      >
        {/* Logo */}
        <div className="flex h-16 items-center justify-between border-b border-border px-4">
          <div className="flex items-center gap-2">
            <Zap size={20} className="text-primary" />
            {!collapsed && (
              <div>
                <div className="text-sm font-bold tracking-tight">DiagnoSwarm</div>
                <div className="text-[10px] text-muted-foreground uppercase tracking-wider">Industrial AI</div>
              </div>
            )}
          </div>
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="rounded-md p-1.5 text-muted-foreground hover:bg-secondary hover:text-foreground"
            aria-label="Toggle sidebar"
          >
            {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto py-4">
          {NAV_ITEMS.map((item, i) => {
            if (item.divider) {
              return collapsed ? null : (
                <div key={i} className="px-4 py-2 text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                  {item.label}
                </div>
              );
            }
            const Icon = item.icon as React.ComponentType<{ size?: number }>;
            const itemPath = item.path as string;
            const isActive = pathname === itemPath || pathname.startsWith(`${itemPath}/`);
            return (
              <Link
                key={itemPath}
                to={itemPath}
                className={`flex items-center gap-3 px-4 py-2.5 text-sm transition-colors ${
                  isActive
                    ? 'bg-secondary text-foreground font-medium'
                    : 'text-muted-foreground hover:bg-secondary/60 hover:text-foreground'
                }`}
              >
                <Icon size={18} />
                {!collapsed && <span>{item.label}</span>}
              </Link>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="border-t border-border p-4">
          {!collapsed && user && (
            <div className="mb-3 flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/20 text-sm font-bold text-primary">
                {user.name.charAt(0).toUpperCase()}
              </div>
              <div className="min-w-0">
                <div className="truncate text-sm font-medium">{user.name}</div>
                <div className="truncate text-xs text-muted-foreground">{user.role}</div>
              </div>
            </div>
          )}
          <div className="flex items-center gap-1">
            <button
              onClick={toggleTheme}
              className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:bg-secondary hover:text-foreground"
              aria-label="Toggle theme"
            >
              {theme === 'light' ? <Moon size={16} /> : <Sun size={16} />}
              {!collapsed && <span>{theme === 'light' ? 'Dark Mode' : 'Light Mode'}</span>}
            </button>
            <button
              onClick={handleLogout}
              className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:bg-secondary hover:text-foreground"
            >
              <LogOut size={16} />
              {!collapsed && <span>Logout</span>}
            </button>
          </div>
        </div>
      </aside>

      <main className={`flex-1 transition-all duration-300 ${collapsed ? 'ml-16' : 'ml-64'}`}>
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-border bg-background/80 px-6 backdrop-blur-sm">
          <h1 className="text-lg font-semibold">{title}</h1>
          <div className="flex items-center gap-2">
            <Link
              to="/notifications"
              className="relative rounded-lg p-2 text-muted-foreground hover:bg-secondary hover:text-foreground"
            >
              <Bell size={18} />
              <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-red-500" />
            </Link>
          </div>
        </header>
        <div className="p-6">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
