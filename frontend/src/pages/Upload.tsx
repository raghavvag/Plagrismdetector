import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const Upload: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState('');
  const [documentId, setDocumentId] = useState('');
  const navigate = useNavigate();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError('');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setUploading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', file);

      const uploadRes = await axios.post('http://localhost:8000/api/v1/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      const docId = uploadRes.data.id;
      setDocumentId(docId);

      // Start analysis
      setUploading(false);
      setAnalyzing(true);

      await axios.post(`http://localhost:8000/api/v1/detection/analyze/${docId}`);

      // Navigate to report
      navigate(`/reports/${docId}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.');
      setUploading(false);
      setAnalyzing(false);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError('');
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Upload Document</h1>
        <p className="mt-2 text-sm text-gray-600">
          Upload your document for plagiarism analysis and get instant feedback
        </p>
      </div>

      <div className="bg-white shadow rounded-lg p-6">
        {error && (
          <div className="mb-4 bg-danger-50 border border-danger-500 text-danger-700 px-4 py-3 rounded">
            {error}
          </div>
        )}

        <div
          onDragOver={handleDragOver}
          onDrop={handleDrop}
          className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-primary-500 transition-colors"
        >
          {file ? (
            <div>
              <span className="text-6xl mb-4 block">📄</span>
              <p className="text-lg font-medium text-gray-900">{file.name}</p>
              <p className="text-sm text-gray-500 mt-2">
                {(file.size / 1024).toFixed(2)} KB
              </p>
              <button
                onClick={() => setFile(null)}
                className="mt-4 text-sm text-danger-600 hover:text-danger-700"
              >
                Remove file
              </button>
            </div>
          ) : (
            <div>
              <span className="text-6xl mb-4 block">📤</span>
              <p className="text-lg font-medium text-gray-900 mb-2">
                Drag and drop your file here
              </p>
              <p className="text-sm text-gray-500 mb-4">or</p>
              <label className="cursor-pointer inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50">
                Browse Files
                <input
                  type="file"
                  accept=".pdf,.docx,.txt,.doc"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
              <p className="text-xs text-gray-500 mt-4">
                Supported formats: PDF, DOCX, TXT (Max 10MB)
              </p>
            </div>
          )}
        </div>

        {file && (
          <div className="mt-6">
            <button
              onClick={handleUpload}
              disabled={uploading || analyzing}
              className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading
                ? 'Uploading...'
                : analyzing
                ? 'Analyzing document... This may take a minute'
                : 'Upload and Analyze'}
            </button>
          </div>
        )}

        <div className="mt-8 border-t pt-6">
          <h3 className="text-sm font-medium text-gray-900 mb-3">What happens next?</h3>
          <div className="space-y-3">
            <div className="flex items-start">
              <span className="text-lg mr-3">1️⃣</span>
              <div>
                <p className="text-sm font-medium text-gray-900">Document Upload</p>
                <p className="text-xs text-gray-500">Your document is securely uploaded</p>
              </div>
            </div>
            <div className="flex items-start">
              <span className="text-lg mr-3">2️⃣</span>
              <div>
                <p className="text-sm font-medium text-gray-900">AI Analysis</p>
                <p className="text-xs text-gray-500">Multi-level plagiarism detection runs</p>
              </div>
            </div>
            <div className="flex items-start">
              <span className="text-lg mr-3">3️⃣</span>
              <div>
                <p className="text-sm font-medium text-gray-900">Detailed Report</p>
                <p className="text-xs text-gray-500">Get explanations and improvement suggestions</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Upload;
