import { Sparkles, Rocket, Satellite, Globe } from 'lucide-react';

interface EmptyStateProps {
  onExampleClick: (question: string) => void;
}

export default function EmptyState({ onExampleClick }: EmptyStateProps) {
  const examples = [
    {
      icon: Rocket,
      question: "What are ISRO's recent successful missions?",
      color: 'from-cyan-500 to-blue-600',
    },
    {
      icon: Satellite,
      question: "Tell me about Chandrayaan-3 mission",
      color: 'from-blue-500 to-purple-600',
    },
    {
      icon: Globe,
      question: "How does ISRO's PSLV launch vehicle work?",
      color: 'from-green-500 to-cyan-600',
    },
  ];

  return (
    <div className="flex-1 flex items-center justify-center p-8">
      <div className="max-w-3xl w-full">
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 mb-6 shadow-lg shadow-cyan-500/25">
            <Sparkles className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl font-bold mb-4">
            How can I help you today?
          </h1>
          <p className="text-gray-400 text-lg">
            Ask me anything about ISRO missions, satellites, launch vehicles, or space technology
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-4">
          {examples.map((example, idx) => {
            const Icon = example.icon;
            return (
              <button
                key={idx}
                onClick={() => onExampleClick(example.question)}
                className="p-6 rounded-xl bg-gray-900 border border-gray-800 hover:border-cyan-500/50 transition-all duration-300 text-left group hover:shadow-lg hover:shadow-cyan-500/10"
              >
                <div className={`w-10 h-10 rounded-lg bg-gradient-to-br ${example.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <Icon className="w-5 h-5 text-white" />
                </div>
                <p className="text-sm text-gray-300 leading-relaxed">
                  {example.question}
                </p>
              </button>
            );
          })}
        </div>

        <div className="mt-12 p-6 rounded-xl bg-gray-900/50 border border-gray-800">
          <p className="text-sm text-gray-500 text-center">
            All answers are grounded in official ISRO documentation and verified sources
          </p>
        </div>
      </div>
    </div>
  );
}
