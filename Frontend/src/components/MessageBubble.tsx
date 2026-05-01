import { Message } from '../types';
import { User, Sparkles } from 'lucide-react';

interface MessageBubbleProps {
  message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  const confidenceColor = {
    High: 'text-green-400 border-green-800',
    Medium: 'text-yellow-400 border-yellow-800',
    Low: 'text-red-400 border-red-800',
  }[message.confidenceLabel ?? ''] ?? 'text-gray-400 border-gray-700';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-6`}>
      <div className={`flex items-start space-x-3 max-w-3xl ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
        <div className={`flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center ${
          isUser ? 'bg-gradient-to-br from-cyan-500 to-blue-600' : 'bg-gray-800'
        }`}>
          {isUser ? (
            <User className="w-5 h-5 text-white" />
          ) : (
            <Sparkles className="w-5 h-5 text-cyan-400" />
          )}
        </div>

        <div className={`flex-1 ${isUser ? 'text-right' : ''}`}>
          <div
            className={`inline-block px-4 py-3 rounded-2xl ${
              isUser
                ? 'bg-gradient-to-r from-cyan-600 to-blue-600 text-white'
                : 'bg-gray-800 text-gray-100'
            }`}
          >
            <p className="whitespace-pre-wrap leading-relaxed">
              {message.content}
              {message.streaming && (
                <span className="inline-block w-2 h-4 ml-1 bg-cyan-400 animate-pulse"></span>
              )}
            </p>
          </div>

          {!isUser && message.confidenceLabel && (
            <div className="mt-2 flex items-center space-x-2 text-xs">
              <span className={`px-2 py-1 rounded-full bg-gray-900 border ${confidenceColor}`}>
                Confidence: {message.confidenceLabel}
              </span>
            </div>
          )}

          {!isUser && message.sources && message.sources.length > 0 && (
            <div className="mt-2 text-xs text-gray-500">
              <details className="cursor-pointer">
                <summary className="hover:text-gray-400">Sources ({message.sources.length})</summary>
                <ul className="mt-2 space-y-1 pl-4">
                  {message.sources.map((source, idx) => (
                    <li key={idx} className="text-gray-600">• {source}</li>
                  ))}
                </ul>
              </details>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
