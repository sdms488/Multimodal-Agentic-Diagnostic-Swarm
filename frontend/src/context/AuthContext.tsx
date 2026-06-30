import { createContext, useContext, useState, useEffect } from 'react';

interface AuthContextValue {
  user: { id: string; name: string; email: string; role: string; [key: string]: unknown } | null;
  isAuthenticated: boolean;
  booting: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  register: () => Promise<{ success: boolean; error: string }>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthContextValue['user']>(null);
  const [booting, setBooting] = useState(true);

  useEffect(() => {
    const token = sessionStorage.getItem('auth_token');
    const cached = sessionStorage.getItem('swarm_session');
    if (!token) {
      setBooting(false);
      return;
    }
    import('../services/api')
      .then(({ getMe }) => getMe())
      .then((me) => {
        setUser(me);
        sessionStorage.setItem('swarm_session', JSON.stringify(me));
      })
      .catch(() => {
        sessionStorage.removeItem('auth_token');
        sessionStorage.removeItem('swarm_session');
        if (cached) {
          try {
            setUser(JSON.parse(cached));
          } catch {
            // ignore corrupted cached session
          }
        }
      })
      .finally(() => setBooting(false));
  }, []);

  const login = async (email: string, password: string) => {
    const { login: apiLogin } = await import('../services/api');
    const res = await apiLogin(email, password);
    if ((res as { success: boolean }).success) {
      setUser((res as { user: AuthContextValue['user'] }).user);
      sessionStorage.setItem('swarm_session', JSON.stringify((res as { user: AuthContextValue['user'] }).user));
      return true;
    }
    return false;
  };

  const register = async () => ({
    success: false,
    error: 'Registration is managed by platform admin.',
  });

  const logout = () => {
    import('../services/api').then(({ logout: apiLogout }) => apiLogout());
    setUser(null);
    sessionStorage.removeItem('swarm_session');
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, booting, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
