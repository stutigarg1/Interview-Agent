import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { getFeedback } from '../api/feedbackApi';
import { setFeedback, setFetchingFeedback, setError } from '../store/slices/sessionSlice';
import { RootState } from '../store';
import { FeedbackResponse } from '../types';

function getRecommendationColor(rec: string) {
  if (rec.includes('Strong Yes')) return 'text-green-400';
  if (rec.includes('Yes')) return 'text-emerald-400';
  if (rec.includes('Maybe')) return 'text-yellow-400';
  if (rec.includes('Strong No')) return 'text-red-500';
  return 'text-red-400';
}

export default function Feedback() {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const { sessionId, feedback, isFetchingFeedback, error } = useSelector(
    (state: RootState) => state.session
  );
  const [localFeedback, setLocalFeedback] = useState<FeedbackResponse | null>(feedback);

  useEffect(() => {
    if (!sessionId) {
      navigate('/');
      return;
    }
    if (!localFeedback) {
      dispatch(setFetchingFeedback(true));
      getFeedback(sessionId)
        .then((data) => {
          dispatch(setFeedback(data));
          setLocalFeedback(data);
        })
        .catch((err: unknown) => {
          const msg = err instanceof Error ? err.message : 'Failed to fetch feedback';
          dispatch(setError(msg));
        })
        .finally(() => dispatch(setFetchingFeedback(false)));
    }
  }, [sessionId, localFeedback, dispatch, navigate]);

  if (isFetchingFeedback) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center">
        <div className="text-blue-400 text-4xl mb-4 animate-pulse">⚙</div>
        <p className="text-slate-300 text-lg">Generating your feedback report...</p>
        <p className="text-slate-500 text-sm mt-2">This may take a moment</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-4">
        <div className="card max-w-md w-full text-center">
          <p className="text-red-400 mb-4">{error}</p>
          <button className="btn-primary" onClick={() => navigate('/')}>
            Start Over
          </button>
        </div>
      </div>
    );
  }

  if (!localFeedback) return null;

  const radarData = [
    { subject: 'Technical', score: localFeedback.dimension_scores.technical_knowledge },
    { subject: 'Problem Solving', score: localFeedback.dimension_scores.problem_solving },
    { subject: 'Communication', score: localFeedback.dimension_scores.communication },
    { subject: 'Depth', score: localFeedback.dimension_scores.depth_of_knowledge },
    { subject: 'Presence', score: localFeedback.dimension_scores.professional_presence },
  ];

  const recColor = getRecommendationColor(localFeedback.hire_recommendation);

  return (
    <div className="min-h-screen py-10 px-4">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center">
          <h1 className="text-3xl font-bold text-white mb-2">Interview Complete</h1>
          <p className="text-slate-400">Here's your detailed performance report</p>
        </div>

        {/* Score + Recommendation */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="card text-center">
            <p className="text-slate-400 text-sm mb-2">Overall Score</p>
            <p className="text-6xl font-bold text-white">{Math.round(localFeedback.overall_score)}</p>
            <p className="text-slate-500 text-sm">/ 100</p>
          </div>
          <div className="card text-center">
            <p className="text-slate-400 text-sm mb-2">Hire Recommendation</p>
            <p className={`text-2xl font-bold ${recColor}`}>{localFeedback.hire_recommendation}</p>
            <p className="text-slate-400 text-sm mt-2">{localFeedback.hire_reasoning}</p>
          </div>
        </div>

        {/* Radar Chart */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Performance Dimensions</h2>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="#334155" />
              <PolarAngleAxis dataKey="subject" tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <Radar
                name="Score"
                dataKey="score"
                stroke="#3b82f6"
                fill="#3b82f6"
                fillOpacity={0.25}
              />
              <Tooltip
                contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                labelStyle={{ color: '#f1f5f9' }}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        {/* Strengths & Improvements */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="card">
            <h2 className="text-lg font-semibold text-green-400 mb-4">Strengths</h2>
            <ul className="space-y-3">
              {localFeedback.strengths.map((s, i) => (
                <li key={i} className="flex gap-2 text-slate-300 text-sm">
                  <span className="text-green-400 mt-0.5">+</span>
                  {s}
                </li>
              ))}
            </ul>
          </div>
          <div className="card">
            <h2 className="text-lg font-semibold text-yellow-400 mb-4">Areas to Improve</h2>
            <ul className="space-y-3">
              {localFeedback.improvement_areas.map((a, i) => (
                <li key={i} className="flex gap-2 text-slate-300 text-sm">
                  <span className="text-yellow-400 mt-0.5">!</span>
                  {a}
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Next Steps */}
        <div className="card">
          <h2 className="text-lg font-semibold text-blue-400 mb-4">Next Steps</h2>
          <ol className="space-y-2">
            {localFeedback.next_steps.map((step, i) => (
              <li key={i} className="flex gap-3 text-slate-300 text-sm">
                <span className="text-blue-400 font-semibold min-w-[20px]">{i + 1}.</span>
                {step}
              </li>
            ))}
          </ol>
        </div>

        {/* Question Breakdown */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Question-by-Question Breakdown</h2>
          <div className="space-y-4">
            {localFeedback.question_breakdown.map((qb) => (
              <div key={qb.question_number} className="border-l-2 border-slate-700 pl-4">
                <div className="flex items-center justify-between mb-1">
                  <p className="text-xs text-slate-500">Q{qb.question_number}</p>
                  <span
                    className={`text-sm font-semibold ${
                      qb.score >= 7 ? 'text-green-400' : qb.score >= 4 ? 'text-yellow-400' : 'text-red-400'
                    }`}
                  >
                    {qb.score}/10
                  </span>
                </div>
                <p className="text-slate-300 text-sm">{qb.question}</p>
                <p className="text-slate-500 text-xs mt-1 italic">{qb.key_observation}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Executive Summary */}
        <div className="card bg-blue-950/20 border-blue-900">
          <h2 className="text-lg font-semibold text-blue-300 mb-3">Summary</h2>
          <p className="text-slate-300 leading-relaxed">{localFeedback.executive_summary}</p>
        </div>

        {/* Actions */}
        <div className="flex gap-4">
          <button className="btn-primary flex-1" onClick={() => navigate('/')}>
            Start New Interview
          </button>
          <button
            className="btn-secondary flex-1"
            onClick={() => {
              const json = JSON.stringify(localFeedback, null, 2);
              const blob = new Blob([json], { type: 'application/json' });
              const url = URL.createObjectURL(blob);
              const a = document.createElement('a');
              a.href = url;
              a.download = `interview-feedback-${sessionId}.json`;
              a.click();
            }}
          >
            Export Report
          </button>
        </div>
      </div>
    </div>
  );
}
