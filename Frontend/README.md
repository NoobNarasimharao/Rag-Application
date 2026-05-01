# ISRO Intelligence Platform

A modern, dark-themed AI chat interface for ISRO-focused RAG (Retrieval-Augmented Generation) AI system. Built with React, TypeScript, and Tailwind CSS.

## Features

- **Dark Theme UI** - Sleek, modern interface inspired by OpenAI/ChatGPT
- **Google OAuth** - Secure authentication with Google Sign-In
- **Real-time Streaming** - SSE-based streaming responses from AI
- **WebSocket Support** - Alternative WebSocket chat implementation
- **Session Management** - Persistent chat history with session-based memory
- **Responsive Design** - Works seamlessly on desktop and mobile devices

## Tech Stack

- **Framework:** React 18 with TypeScript
- **Build Tool:** Vite
- **Styling:** Tailwind CSS
- **Routing:** React Router DOM
- **Icons:** Lucide React
- **Authentication:** Google OAuth

## Backend API Requirements

This frontend connects to a backend API with the following endpoints:

### Streaming Q&A (SSE)
```
POST http://localhost:8000/ask/stream
Content-Type: application/json

{
  "question": "User question",
  "session_id": "user-session-id"
}
```

### WebSocket Chat
```
ws://localhost:8000/ws/chat
```

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
VITE_GOOGLE_CLIENT_ID=your_google_client_id_here
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Set Up Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google+ API
4. Go to "Credentials" and create OAuth 2.0 Client ID
5. Add authorized JavaScript origins:
   - `http://localhost:5173`
   - `http://localhost:4173`
6. Copy the Client ID to your `.env` file

### 4. Start Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### 5. Build for Production

```bash
npm run build
```

## Project Structure

```
src/
├── components/       # Reusable UI components
│   ├── ChatInput.tsx
│   ├── EmptyState.tsx
│   ├── MessageBubble.tsx
│   └── Sidebar.tsx
├── contexts/        # React contexts for state management
│   ├── AuthContext.tsx
│   └── ChatContext.tsx
├── pages/           # Page components
│   ├── ChatPage.tsx
│   └── LandingPage.tsx
├── types/           # TypeScript type definitions
│   └── index.ts
├── utils/           # Utility functions
│   ├── session.ts
│   └── storage.ts
├── App.tsx          # Main app component with routing
├── main.tsx         # App entry point
└── index.css        # Global styles
```

## Features Overview

### Landing Page
- Hero section with space imagery
- Features showcase
- How it works section
- Responsive navigation

### Chat Interface
- Left sidebar with chat history
- New chat creation
- Message streaming with typing animation
- Confidence scores display
- Source citations
- User profile management
- Logout functionality

### Authentication
- Google OAuth integration
- Persistent user sessions
- Protected chat routes

### Data Management
- Local storage for chat history
- Session-based conversation memory
- UUID-based session IDs

## API Integration

The app integrates with your backend API through:

1. **SSE Streaming** - Default mode for receiving AI responses
2. **WebSocket** - Alternative real-time connection method

Both methods support:
- Session-based conversation context
- Streaming token-by-token responses
- Confidence scores
- Source attribution

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## License

MIT
