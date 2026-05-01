import { Chat, User } from '../types';

const CHATS_KEY = 'isro_chats';
const USER_KEY  = 'isro_user';
const TOKEN_KEY = 'isro_token';

export function saveChats(chats: Chat[]): void {
  localStorage.setItem(CHATS_KEY, JSON.stringify(chats));
}

export function loadChats(): Chat[] {
  const stored = localStorage.getItem(CHATS_KEY);
  if (!stored) return [];
  try { return JSON.parse(stored); } catch { return []; }
}

export function saveUser(user: User | null): void {
  if (user) localStorage.setItem(USER_KEY, JSON.stringify(user));
  else localStorage.removeItem(USER_KEY);
}

export function loadUser(): User | null {
  const stored = localStorage.getItem(USER_KEY);
  if (!stored) return null;
  try { return JSON.parse(stored); } catch { return null; }
}

export function saveToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function loadToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearAllData(): void {
  localStorage.removeItem(CHATS_KEY);
  localStorage.removeItem(USER_KEY);
  localStorage.removeItem(TOKEN_KEY);
}
