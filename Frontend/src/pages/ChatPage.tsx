import { useEffect, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useChat } from '../contexts/ChatContext';
import Sidebar from '../components/Sidebar';
import MessageBubble from '../components/MessageBubble';
import ChatInput from '../components/ChatInput';
import EmptyState from '../components/EmptyState';
import { Loader2 } from 'lucide-react';

export default function ChatPage() {
  const { user, isLoading: authLoading, login, loginAsGuest } = useAuth();
  const { chats, currentChatId, sendMessage, isStreaming } = useChat();

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);

  const currentChat = chats.find(chat => chat.id === currentChatId);

  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [currentChat?.messages]);

  const handleSendMessage = async (message: string) => {
    await sendMessage(message);
  };

  const handleExampleClick = (question: string) => {
    sendMessage(question);
  };

  if (authLoading) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-cyan-400 animate-spin" />
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center p-6">
        <div className="max-w-md w-full">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold mb-4">Welcome Back</h1>
            <p className="text-gray-400">
              Sign in to continue to ISRO Intelligence Platform
            </p>
          </div>

          <div className="space-y-4">
            {/* GOOGLE LOGIN */}
            <button
              onClick={async () => {
                try {
                  await login(); // ✅ fixed: no arguments
                } catch (error) {
                  console.error('Login failed:', error);
                }
              }}
              className="w-full flex items-center justify-center space-x-3 px-6 py-4 rounded-xl bg-white hover:bg-gray-100 transition-colors text-gray-900 font-medium shadow-lg"
            >
              <svg
                className="w-5 h-5"
                viewBox="0 0 24 24"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path
                  d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                  fill="#4285F4"
                />
                <path
                  d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                  fill="#34A853"
                />
                <path
                  d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                  fill="#FBBC05"
                />
                <path
                  d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                  fill="#EA4335"
                />
              </svg>
              <span>Continue with Google</span>
            </button>

            {/* GUEST LOGIN */}
            <button
              onClick={loginAsGuest}
              className="w-full px-6 py-4 rounded-xl bg-gray-900 hover:bg-gray-800 transition-colors text-white font-medium border border-gray-800"
            >
              Continue as Guest
            </button>
          </div>

          <p className="text-xs text-gray-600 text-center mt-6">
            By signing in, you agree to our Terms of Service and Privacy Policy
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-black text-white overflow-hidden">
      <Sidebar />

      <div className="flex-1 flex flex-col">
        <div className="flex-1 flex flex-col relative">
          {/* Background */}
          <div
            className="absolute inset-0 bg-cover bg-center opacity-100 pointer-events-none z-0"
            style={{ backgroundImage: 'url(/Satellite.svg)' }}
          ></div>

          {/* Chat area */}
          <div
            ref={messagesContainerRef}
            className="flex-1 overflow-y-auto relative z-10"
          >
            {!currentChat || currentChat.messages.length === 0 ? (
              <EmptyState onExampleClick={handleExampleClick} />
            ) : (
              <div className="max-w-4xl mx-auto p-6 relative">
                {currentChat.messages.map((message) => (
                  <MessageBubble key={message.id} message={message} />
                ))}

                {isStreaming && (
                  <div className="flex items-center space-x-2 text-gray-500 text-sm mb-6">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>AI is thinking...</span>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>
            )}
          </div>
        </div>

        <ChatInput onSend={handleSendMessage} disabled={isStreaming} />
      </div>
    </div>
  );
}