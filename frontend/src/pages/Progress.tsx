import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const Progress: React.FC = () => {
  const [progress, setProgress] = useState<any[]>([]);
  const [feedback, setFeedback] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProgress();
  }, []);

  const fetchProgress = async () => {
    try {
      const [progressRes, feedbackRes] = await Promise.all([
        axios.get('http://localhost:8000/api/v1/feedback/progress'),
        axios.get('http://localhost:8000/api/v1/feedback/personalized')
      ]);

      setProgress(progressRes.data);
      setFeedback(feedbackRes.data);
    } catch (error) {
      console.error('Failed to fetch progress', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-12">Loading...</div>;
  }

  return (
    <div className="px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Your Progress</h1>
        <p className="mt-2 text-sm text-gray-600">
          Track your improvement and get personalized feedback
        </p>
      </div>

      {/* Personalized Feedback */}
      {feedback && (
        <div className="bg-white shadow rounded-lg p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">📊 Your Assessment</h2>
          <p className="text-gray-700 mb-4">{feedback.overall_assessment}</p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h3 className="text-sm font-medium text-gray-900 mb-3">💪 Your Strengths</h3>
              <ul className="space-y-2">
                {feedback.strengths.map((strength: string, idx: number) => (
                  <li key={idx} className="flex items-start text-sm text-gray-700">
                    <span className="text-success-600 mr-2">✓</span>
                    {strength}
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="text-sm font-medium text-gray-900 mb-3">📈 Areas for Improvement</h3>
              <ul className="space-y-2">
                {feedback.areas_for_improvement.map((area: string, idx: number) => (
                  <li key={idx} className="flex items-start text-sm text-gray-700">
                    <span className="text-warning-600 mr-2">→</span>
                    {area}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Progress Summary */}
      {feedback?.progress_summary && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <div className="bg-white shadow rounded-lg p-6">
            <div className="text-center">
              <span className="text-4xl block mb-2">📝</span>
              <p className="text-2xl font-bold text-gray-900">
                {feedback.progress_summary.total_submissions}
              </p>
              <p className="text-sm text-gray-600">Total Submissions</p>
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <div className="text-center">
              <span className="text-4xl block mb-2">⭐</span>
              <p className="text-2xl font-bold text-gray-900">
                {feedback.progress_summary.average_score.toFixed(1)}
              </p>
              <p className="text-sm text-gray-600">Average Score</p>
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <div className="text-center">
              <span className="text-4xl block mb-2">
                {feedback.progress_summary.improvement_trend === 'improving' ? '📈' : '📊'}
              </span>
              <p className="text-2xl font-bold text-success-600">
                {feedback.progress_summary.improvement_rate > 0 ? '+' : ''}
                {feedback.progress_summary.improvement_rate.toFixed(1)}%
              </p>
              <p className="text-sm text-gray-600">Improvement</p>
            </div>
          </div>
        </div>
      )}

      {/* Skill Levels */}
      {progress.length > 0 && (
        <div className="bg-white shadow rounded-lg p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">🎯 Your Skills</h2>
          <div className="space-y-4">
            {progress.map((skill: any) => (
              <div key={skill.id}>
                <div className="flex justify-between mb-1">
                  <span className="text-sm font-medium text-gray-700 capitalize">
                    {skill.skill_type}
                  </span>
                  <span className="text-sm font-medium text-gray-700">
                    {skill.skill_level.toFixed(0)}/100
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div
                    className="bg-primary-600 h-2.5 rounded-full"
                    style={{ width: `${skill.skill_level}%` }}
                  ></div>
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  {skill.submissions_count} submissions • {skill.improvement_rate > 0 ? '↑' : '→'} {Math.abs(skill.improvement_rate).toFixed(1)}% change
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {feedback?.recommendations && feedback.recommendations.length > 0 && (
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">💡 Recommended for You</h2>
          <div className="space-y-4">
            {feedback.recommendations.map((rec: any, idx: number) => (
              <div key={idx} className="border rounded-lg p-4 hover:bg-gray-50">
                <div className="flex items-start">
                  <span className="text-3xl mr-4">
                    {rec.content_type === 'tutorial' ? '📚' :
                     rec.content_type === 'video' ? '🎥' : '✏️'}
                  </span>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">{rec.title}</h3>
                    <p className="text-sm text-gray-600 mt-1">{rec.description}</p>
                    <div className="flex items-center mt-2 text-xs text-gray-500">
                      <span className={`px-2 py-1 rounded ${
                        rec.priority === 'high' ? 'bg-danger-100 text-danger-700' :
                        'bg-warning-100 text-warning-700'
                      }`}>
                        {rec.priority} priority
                      </span>
                      <span className="ml-3">⏱️ {rec.estimated_time}</span>
                    </div>
                  </div>
                  <button className="ml-4 px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700">
                    Start
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Progress;
