import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useParams } from 'react-router-dom';

const ReportDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'details' | 'rewrite'>('overview');

  useEffect(() => {
    fetchReport();
  }, [id]);

  const fetchReport = async () => {
    try {
      const response = await axios.get(`http://localhost:8000/api/v1/detection/report/${id}`);
      setReport(response.data);
    } catch (error) {
      console.error('Failed to fetch report', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-12">Loading report...</div>;
  }

  if (!report) {
    return <div className="text-center py-12">Report not found</div>;
  }

  const getScoreColor = (score: number) => {
    if (score < 30) return 'text-success-600';
    if (score < 60) return 'text-warning-600';
    return 'text-danger-600';
  };

  const getScoreBgColor = (score: number) => {
    if (score < 30) return 'bg-success-100';
    if (score < 60) return 'bg-warning-100';
    return 'bg-danger-100';
  };

  return (
    <div className="px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Plagiarism Report</h1>
        <p className="mt-2 text-sm text-gray-600">
          Detailed analysis and recommendations
        </p>
      </div>

      {/* Overall Score Card */}
      <div className={`${getScoreBgColor(report.overall_score)} rounded-lg p-8 mb-6`}>
        <div className="text-center">
          <div className="text-6xl font-bold ${getScoreColor(report.overall_score)} mb-2">
            {report.overall_score.toFixed(1)}%
          </div>
          <p className="text-lg font-medium text-gray-900">
            {report.overall_score < 30 ? 'Excellent Originality' :
             report.overall_score < 60 ? 'Moderate Similarity Detected' :
             'High Similarity Detected'}
          </p>
          <p className="text-sm text-gray-600 mt-2">
            {report.overall_score < 30 ? 'Your work shows strong originality. Keep it up!' :
             report.overall_score < 60 ? 'Review flagged sections and consider rewriting' :
             'Significant similarities found. Please review and revise extensively'}
          </p>
        </div>
      </div>

      {/* Score Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Verbatim</p>
              <p className={`text-2xl font-bold ${getScoreColor(report.verbatim_score)}`}>
                {report.verbatim_score.toFixed(1)}%
              </p>
            </div>
            <span className="text-4xl">📋</span>
          </div>
          <p className="text-xs text-gray-500 mt-2">Exact text matches</p>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Semantic</p>
              <p className={`text-2xl font-bold ${getScoreColor(report.semantic_score)}`}>
                {report.semantic_score.toFixed(1)}%
              </p>
            </div>
            <span className="text-4xl">🔄</span>
          </div>
          <p className="text-xs text-gray-500 mt-2">Paraphrased content</p>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Structural</p>
              <p className={`text-2xl font-bold ${getScoreColor(report.structural_score)}`}>
                {report.structural_score.toFixed(1)}%
              </p>
            </div>
            <span className="text-4xl">🏗️</span>
          </div>
          <p className="text-xs text-gray-500 mt-2">Structure similarity</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white shadow rounded-lg">
        <div className="border-b border-gray-200">
          <nav className="flex -mb-px">
            <button
              onClick={() => setActiveTab('overview')}
              className={`py-4 px-6 text-sm font-medium ${
                activeTab === 'overview'
                  ? 'border-b-2 border-primary-500 text-primary-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setActiveTab('details')}
              className={`py-4 px-6 text-sm font-medium ${
                activeTab === 'details'
                  ? 'border-b-2 border-primary-500 text-primary-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Details
            </button>
            <button
              onClick={() => setActiveTab('rewrite')}
              className={`py-4 px-6 text-sm font-medium ${
                activeTab === 'rewrite'
                  ? 'border-b-2 border-primary-500 text-primary-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Rewriting Help
            </button>
          </nav>
        </div>

        <div className="p-6">
          {activeTab === 'overview' && (
            <div>
              <h3 className="text-lg font-medium text-gray-900 mb-4">Analysis Overview</h3>
              {report.report_data?.explanations?.map((exp: any, idx: number) => (
                <div key={idx} className="mb-4 p-4 border rounded-lg">
                  <div className="flex items-start">
                    <span className="text-2xl mr-3">
                      {exp.severity === 'high' ? '🔴' : exp.severity === 'medium' ? '🟡' : '🟢'}
                    </span>
                    <div>
                      <h4 className="font-medium text-gray-900">{exp.title}</h4>
                      <p className="text-sm text-gray-600 mt-1">{exp.description}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'details' && (
            <div>
              <h3 className="text-lg font-medium text-gray-900 mb-4">Detailed Matches</h3>
              {report.report_data?.verbatim_matches?.slice(0, 5).map((match: any, idx: number) => (
                <div key={idx} className="mb-4 p-4 bg-danger-50 border border-danger-200 rounded-lg">
                  <p className="text-sm text-gray-900 mb-2">"{match.sentence}"</p>
                  <p className="text-xs text-gray-600">
                    {match.similarity * 100}% similar to: {match.source_title}
                  </p>
                </div>
              ))}
              {report.report_data?.semantic_matches?.slice(0, 5).map((match: any, idx: number) => (
                <div key={idx} className="mb-4 p-4 bg-warning-50 border border-warning-200 rounded-lg">
                  <p className="text-sm text-gray-900 mb-2">"{match.sentence}"</p>
                  <p className="text-xs text-gray-600">
                    {(match.similarity * 100).toFixed(1)}% semantically similar to: {match.source_title}
                  </p>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'rewrite' && (
            <div>
              <h3 className="text-lg font-medium text-gray-900 mb-4">Get Rewriting Help</h3>
              <div className="bg-primary-50 border border-primary-200 rounded-lg p-6 text-center">
                <span className="text-4xl block mb-3">✨</span>
                <p className="text-gray-700">
                  Select flagged text to get AI-powered rewriting suggestions
                </p>
                <p className="text-sm text-gray-500 mt-2">
                  This feature helps you learn to paraphrase effectively
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ReportDetails;
