import { createContext, useContext, useState, useEffect, ReactNode, useCallback, useRef } from 'react';
import { Chat, ChatContextType, Message } from '../types';
import { saveChats, loadChats } from '../utils/storage';
import { getSessionId } from '../utils/session';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const WS_BASE = API_BASE.replace('http', 'ws');

const ChatContext = createContext<ChatContextType | undefined>(undefined);

export function ChatProvider({ children }: { children: ReactNode }) {
  const [chats, setChats] = useState<Chat[]>([]);
  const [currentChatId, setCurrentChatId] = useState<string | null>(null);
  const [sessionId] = useState<string>(getSessionId());
  const [isStreaming, setIsStreaming] = useState(false);
  // Ref so streaming callbacks always see the latest chatId without stale closure
  const currentChatIdRef = useRef<string | null>(null);

  useEffect(() => {
    const loadedChats = loadChats();
    setChats(loadedChats);
    if (loadedChats.length > 0) {
      setCurrentChatId(loadedChats[0].id);
    }
  }, []);

  useEffect(() => {
    saveChats(chats);
  }, [chats]);

  const createNewChat = useCallback(() => {
    const newChat: Chat = {
      id: Date.now().toString(),
      title: 'New Chat',
      messages: [],
      createdAt: Date.now(),
      updatedAt: Date.now(),
    };
    setChats((prev) => [newChat, ...prev]);
    setCurrentChatId(newChat.id);
    currentChatIdRef.current = newChat.id;
    return newChat.id;
  }, []);

  const selectChat = useCallback((chatId: string) => {
    setCurrentChatId(chatId);
    currentChatIdRef.current = chatId;
  }, []);

  const addMessage = useCallback((chatId: string, message: Message) => {
    setChats((prev) => {
      return prev.map((chat) => {
        if (chat.id === chatId) {
          const updatedMessages = [...chat.messages, message];
          let title = chat.title;
          if (chat.messages.length === 0 && message.role === 'user') {
            title = message.content.slice(0, 50) + (message.content.length > 50 ? '...' : '');
          }
          return {
            ...chat,
            messages: updatedMessages,
            title,
            updatedAt: Date.now(),
          };
        }
        return chat;
      });
    });
  }, []);

  const updateLastMessage = useCallback((chatId: string, content: string, streaming: boolean = true, confidence?: string) => {
    setChats((prev) => {
      return prev.map((chat) => {
        if (chat.id === chatId) {
          const messages = [...chat.messages];
          if (messages.length > 0 && messages[messages.length - 1].role === 'assistant') {
            messages[messages.length - 1] = {
              ...messages[messages.length - 1],
              content,
              streaming,
              ...(confidence !== undefined ? { confidenceLabel: confidence } : {}),
            };
          }
          return {
            ...chat,
            messages,
            updatedAt: Date.now(),
          };
        }
        return chat;
      });
    });
    if (streaming === false) {
      setIsStreaming(false);
    }
  }, []);

  const sendMessage = useCallback(async (message: string, useWebSocket: boolean = false) => {
    // Get or create a chat, fixing the race condition by working with the ID directly
    let chatId = currentChatIdRef.current;
    if (!chatId) {
      chatId = createNewChat();
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: Date.now(),
    };

    addMessage(chatId, userMessage);

    const assistantMessage: Message = {
      id: (Date.now() + 1).toString(),
      role: 'assistant',
      content: '',
      timestamp: Date.now(),
      streaming: true,
    };

    addMessage(chatId, assistantMessage);
    setIsStreaming(true);

    try {
      if (useWebSocket) {
        await sendWebSocketMessage(chatId, message);
      } else {
        await sendStreamingMessage(chatId, message);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      updateLastMessage(chatId, 'Sorry, there was an error processing your request. Please ensure the backend server is running.', false);
    } finally {
      setIsStreaming(false);
    }
  }, [createNewChat, addMessage, updateLastMessage]);

  const sendStreamingMessage = async (chatId: string, message: string) => {
    const response = await fetch(`${API_BASE}/ask/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        question: message,
        session_id: sessionId,
      }),
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status} ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    let accumulatedContent = '';
    let confidence: string | undefined;

    if (reader) {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6).trim();
            if (data === '[DONE]') {
              updateLastMessage(chatId, accumulatedContent || 'No response received', false, confidence);
              return;
            }
            try {
              const parsed = JSON.parse(data);
              if (parsed.error) {
                accumulatedContent = `Error: ${parsed.error}`;
                updateLastMessage(chatId, accumulatedContent, false);
                return;
              }
              if (parsed.token) {
                if (parsed.token.trim() !== "Thinking...") {
                  accumulatedContent += parsed.token;
                  updateLastMessage(chatId, accumulatedContent, true);
                }
              }
              if (parsed.confidence !== undefined) {
                confidence = parsed.confidence;
              }
            } catch (e) {
              // Non-JSON data chunk, skip
            }
          }
        }
      }
    }

    updateLastMessage(chatId, accumulatedContent, false, confidence);
  };

  const sendWebSocketMessage = async (chatId: string, message: string) => {
    return new Promise<void>((resolve, reject) => {
      const ws = new WebSocket(`${WS_BASE}/ws/chat`);
      let accumulatedContent = '';

      ws.onopen = () => {
        ws.send(JSON.stringify({
          question: message,
          session_id: sessionId,
        }));
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.token) {
            if (data.token.trim() !== "Thinking...") {
              accumulatedContent += data.token;
              updateLastMessage(chatId, accumulatedContent, true);
            }
          }
          if (data.done) {
            updateLastMessage(chatId, accumulatedContent, false);
            ws.close();
            resolve();
          }
        } catch (e) {
          if (event.data.trim() !== "Thinking...") {
            accumulatedContent += event.data;
            updateLastMessage(chatId, accumulatedContent, true);
          }
        }
      };

      ws.onerror = (error) => {
        reject(error);
      };

      ws.onclose = () => {
        updateLastMessage(chatId, accumulatedContent, false);
        resolve();
      };
    });
  };

  return (
    <ChatContext.Provider
      value={{
        chats,
        currentChatId,
        sessionId,
        createNewChat,
        selectChat,
        sendMessage,
        isStreaming,
      }}
    >
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
}
