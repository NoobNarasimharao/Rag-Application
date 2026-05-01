import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { User, AuthContextType } from '../types';
import { saveUser, loadUser, saveToken, loadToken, clearAllData } from '../utils/storage';
import { clearSessionId } from '../utils/session';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Restore session from stored token on app load
  useEffect(() => {
    const token = loadToken();
    const storedUser = loadUser();
    if (token && storedUser) {
      // Skip verification for guest tokens
      if (token === 'guest-token') {
        setUser(storedUser);
        setIsLoading(false);
        return;
      }
      
      // Verify token is still valid by calling /auth/me
      fetch(`${API_BASE}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then((r) => {
          if (r.ok) {
            setUser(storedUser);
          } else {
            clearAllData();
          }
        })
        .catch(() => {
          // Backend unavailable — keep local session anyway
          setUser(storedUser);
        })
        .finally(() => setIsLoading(false));
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Login failed');
    }
    const data = await res.json();
    const newUser: User = { id: String(data.user.id), email: data.user.email, name: data.user.name };
    setUser(newUser);
    saveUser(newUser);
    saveToken(data.token);
  };

  const register = async (name: string, email: string, password: string) => {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Registration failed');
    }
    const data = await res.json();
    const newUser: User = { id: String(data.user.id), email: data.user.email, name: data.user.name };
    setUser(newUser);
    saveUser(newUser);
    saveToken(data.token);
  };

  const logout = () => {
    setUser(null);
    clearAllData();
    clearSessionId();
  };

  const loginAsGuest = async () => {
    const guestUser: User = { id: 'guest', email: 'guest@isro.ai', name: 'Guest User' };
    setUser(guestUser);
    saveUser(guestUser);
    saveToken('guest-token');
  };

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout, loginAsGuest }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
