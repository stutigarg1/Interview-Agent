import { useNavigate } from 'react-router-dom';

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4">
      {/* Hero */}
      <div className="text-center max-w-3xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-blue-900/40 border border-blue-700 text-blue-300 text-sm font-medium px-4 py-1.5 rounded-full mb-6">
          <span className="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></span>
          AI-Powered Mock Interview Platform
        </div>

        <h1 className="text-5xl md:text-6xl font-bold text-white mb-6 leading-tight">
          Ace Your Next
          <span className="text-blue-400"> Technical Interview</span>
        </h1>

        <p className="text-xl text-slate-400 mb-10 leading-relaxed">
          Upload your resume, get role-specific adaptive questions, receive real-time feedback
          on your answers, with video, audio, and technical scoring powered by AI.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <button
            className="btn-primary text-lg py-3 px-8"
            onClick={() => navigate('/upload')}
          >
            Start Mock Interview
          </button>
          <button
            className="btn-secondary text-lg py-3 px-8"
            onClick={() => navigate('/upload')}
          >
            See How It Works
          </button>
        </div>
      </div>

      {/* Feature Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-20 max-w-5xl w-full">
        {[
          {
            icon: '📄',
            title: 'Resume-Aware',
            desc: 'Parses your resume to infer your ideal role and tailor every question to your background.',
          },
          {
            icon: '🎯',
            title: 'Adaptive Questions',
            desc: 'AI adjusts difficulty in real time based on your answers. Goes deeper when you excel, clarifies when you struggle.',
          },
          {
            icon: '📊',
            title: 'Scored Feedback',
            desc: 'Get detailed scores on technical depth, communication, eye contact, posture, and more.',
          },
        ].map((f) => (
          <div key={f.title} className="card text-center">
            <div className="text-4xl mb-3">{f.icon}</div>
            <h3 className="text-lg font-semibold text-white mb-2">{f.title}</h3>
            <p className="text-slate-400 text-sm">{f.desc}</p>
          </div>
        ))}
      </div>

      {/* Stack Badge */}
      <div className="mt-16 text-center text-slate-600 text-sm">
        Powered by Gemini 1.5 Flash · Whisper STT · OpenCV Vision · React + FastAPI
      </div>
    </div>
  );
}
