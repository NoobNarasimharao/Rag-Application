import { useNavigate } from 'react-router-dom';
import { Rocket, Shield, Zap, Database, ChevronRight, Sparkles } from 'lucide-react';
import { useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';

export default function LandingPage() {
  const navigate = useNavigate();
  const { user, isLoading } = useAuth();

  // Redirect if already logged in
  useEffect(() => {
    if (!isLoading && user) {
      navigate('/chat');
    }
  }, [user, isLoading, navigate]);

  const handleGetStarted = () => {
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <div
        className="relative min-h-screen bg-cover bg-center bg-no-repeat"
        style={{
          backgroundImage: `linear-gradient(rgba(0, 0, 0, 0.75), rgba(0, 0, 0, 0.85)), url('https://images.pexels.com/photos/2159/flight-sky-earth-space.jpg?auto=compress&cs=tinysrgb&w=1920')`,
        }}
      >
        <nav className="absolute top-0 left-0 right-0 z-10 px-6 py-6">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Rocket className="w-8 h-8 text-cyan-400" />
              <span className="text-xl font-bold">ISRO Intelligence</span>
            </div>
            <button
              onClick={handleGetStarted}
              className="px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 transition-all duration-200 backdrop-blur-sm border border-white/20"
            >
              Sign In
            </button>
          </div>
        </nav>

        <div className="flex items-center justify-center min-h-screen px-6">
          <div className="max-w-4xl mx-auto text-center">
            <div className="mb-6 inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-cyan-500/10 border border-cyan-500/20 backdrop-blur-sm">
              <Sparkles className="w-4 h-4 text-cyan-400" />
              <span className="text-sm text-cyan-400">AI-Powered Space Research</span>
            </div>

            <h1 className="text-6xl md:text-7xl font-bold mb-6 leading-tight">
              ISRO Intelligence
              <span className="block text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">
                Platform
              </span>
            </h1>

            <p className="text-xl md:text-2xl text-gray-300 mb-12 max-w-3xl mx-auto leading-relaxed">
              AI-powered knowledge engine for India's space research. Get accurate, grounded answers from official ISRO documents and verified sources.
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <button
                onClick={handleGetStarted}
                className="group px-8 py-4 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 transition-all duration-300 font-semibold text-lg shadow-lg shadow-cyan-500/25 flex items-center space-x-2"
              >
                <span>Get Started</span>
                <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>

            {/* Scroll indicator */}
            <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2 animate-bounce">
              <div className="w-6 h-10 rounded-full border-2 border-white/30 flex items-start justify-center p-2">
                <div className="w-1 h-3 bg-white/50 rounded-full"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <section id="features" className="py-24 px-6 bg-gradient-to-b from-black to-gray-900">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold mb-4">
              Built for Precision
            </h2>
            <p className="text-xl text-gray-400">
              Advanced AI technology meets space research excellence
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="p-8 rounded-2xl bg-gradient-to-br from-gray-900 to-gray-800 border border-gray-700 hover:border-cyan-500/50 transition-all duration-300 group">
              <div className="w-14 h-14 rounded-xl bg-cyan-500/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Shield className="w-7 h-7 text-cyan-400" />
              </div>
              <h3 className="text-xl font-bold mb-3">Grounded AI</h3>
              <p className="text-gray-400 leading-relaxed">
                No hallucinations. Every answer is backed by verified documents and official sources.
              </p>
            </div>

            <div className="p-8 rounded-2xl bg-gradient-to-br from-gray-900 to-gray-800 border border-gray-700 hover:border-blue-500/50 transition-all duration-300 group">
              <div className="w-14 h-14 rounded-xl bg-blue-500/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Database className="w-7 h-7 text-blue-400" />
              </div>
              <h3 className="text-xl font-bold mb-3">Comprehensive Knowledge</h3>
              <p className="text-gray-400 leading-relaxed">
                Access ISRO's official documentation combined with verified Wikipedia knowledge base.
              </p>
            </div>

            <div className="p-8 rounded-2xl bg-gradient-to-br from-gray-900 to-gray-800 border border-gray-700 hover:border-green-500/50 transition-all duration-300 group">
              <div className="w-14 h-14 rounded-xl bg-green-500/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Zap className="w-7 h-7 text-green-400" />
              </div>
              <h3 className="text-xl font-bold mb-3">Real-time Streaming</h3>
              <p className="text-gray-400 leading-relaxed">
                Get instant responses with streaming answers that appear as they're generated.
              </p>
            </div>

            <div className="p-8 rounded-2xl bg-gradient-to-br from-gray-900 to-gray-800 border border-gray-700 hover:border-purple-500/50 transition-all duration-300 group">
              <div className="w-14 h-14 rounded-xl bg-purple-500/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <Sparkles className="w-7 h-7 text-purple-400" />
              </div>
              <h3 className="text-xl font-bold mb-3">Research-Grade</h3>
              <p className="text-gray-400 leading-relaxed">
                Built for researchers, engineers, and space enthusiasts who need accurate information.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="py-24 px-6 bg-gray-900">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold mb-4">
              How It Works
            </h2>
            <p className="text-xl text-gray-400">
              Simple, powerful, and reliable
            </p>
          </div>

          <div className="space-y-8">
            <div className="flex items-start space-x-6 p-8 rounded-2xl bg-gradient-to-r from-cyan-500/5 to-blue-500/5 border border-cyan-500/20">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-gradient-to-r from-cyan-500 to-blue-600 flex items-center justify-center text-xl font-bold">
                1
              </div>
              <div>
                <h3 className="text-2xl font-bold mb-2">Ask Your Question</h3>
                <p className="text-gray-400 text-lg leading-relaxed">
                  Type any question about ISRO missions, satellites, launch vehicles, or space technology.
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-6 p-8 rounded-2xl bg-gradient-to-r from-blue-500/5 to-green-500/5 border border-blue-500/20">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-gradient-to-r from-blue-500 to-green-500 flex items-center justify-center text-xl font-bold">
                2
              </div>
              <div>
                <h3 className="text-2xl font-bold mb-2">AI Retrieves Official Documents</h3>
                <p className="text-gray-400 text-lg leading-relaxed">
                  Our RAG system searches through verified ISRO documentation and trusted sources to find relevant information.
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-6 p-8 rounded-2xl bg-gradient-to-r from-green-500/5 to-cyan-500/5 border border-green-500/20">
              <div className="flex-shrink-0 w-12 h-12 rounded-full bg-gradient-to-r from-green-500 to-cyan-500 flex items-center justify-center text-xl font-bold">
                3
              </div>
              <div>
                <h3 className="text-2xl font-bold mb-2">Get Accurate Answers with Evidence</h3>
                <p className="text-gray-400 text-lg leading-relaxed">
                  Receive comprehensive answers backed by sources, complete with confidence scores and grounding verification.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <footer className="py-12 px-6 bg-black border-t border-gray-800">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between space-y-4 md:space-y-0">
            <div className="flex items-center space-x-2">
              <Rocket className="w-6 h-6 text-cyan-400" />
              <span className="font-semibold">ISRO Intelligence Platform</span>
            </div>
            <p className="text-gray-500">
              Built with local AI for space research excellence
            </p>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-400 hover:text-cyan-400 transition-colors"
            >
              GitHub
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
