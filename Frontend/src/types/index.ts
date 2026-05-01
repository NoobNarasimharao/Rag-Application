export interface User {
  id: string;
  email: string;
  name: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  confidence?: number;
  confidenceLabel?: string;
  sources?: string[];
  timestamp: number;
  streaming?: boolean;
}

export interface Chat {
  id: string;
  title: string;
  messages: Message[];
  createdAt: number;
  updatedAt: number;
}

export interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  loginAsGuest: () => Promise<void>;
  logout: () => void;
}

export interface ChatContextType {
  chats: Chat[];
  currentChatId: string | null;
  sessionId: string;
  createNewChat: () => void;
  selectChat: (chatId: string) => void;
  sendMessage: (message: string, useWebSocket?: boolean) => Promise<void>;
  isStreaming: boolean;
}
