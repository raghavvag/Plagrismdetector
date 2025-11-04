import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';

const Reports: React.FC = () => {
  const [documents, setDocuments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/v1/documents/');
      setDocuments(response.data);
    } catch (error) {
      console.error('Failed to fetch documents', error);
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
        <h1 className="text-3xl font-bold text-gray-900">Your Reports</h1>
        <p className="mt-2 text-sm text-gray-600">
          View all your plagiarism analysis reports
        </p>
      </div>

      {documents.length === 0 ? (
        <div className="text-center bg-white shadow rounded-lg p-12">
          <span className="text-6xl block mb-4">📋</span>
          <h3 className="text-lg font-medium text-gray-900 mb-2">No reports yet</h3>
          <p className="text-sm text-gray-500 mb-6">
            Upload your first document to get started
          </p>
          <Link
            to="/upload"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
          >
            Upload Document
          </Link>
        </div>
      ) : (
        <div className="bg-white shadow rounded-lg overflow-hidden">
          <ul className="divide-y divide-gray-200">
            {documents.map((doc) => (
              <li key={doc.id} className="p-6 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div className="flex items-center flex-1">
                    <span className="text-3xl mr-4">📄</span>
                    <div className="flex-1">
                      <h3 className="text-lg font-medium text-gray-900">
                        {doc.filename}
                      </h3>
                      <div className="mt-1 flex items-center text-sm text-gray-500">
                        <span>Uploaded {new Date(doc.uploaded_at).toLocaleDateString()}</span>
                        <span className="mx-2">•</span>
                        <span>{(doc.file_size / 1024).toFixed(2)} KB</span>
                      </div>
                    </div>
                  </div>
                  <div className="ml-4">
                    {doc.processed ? (
                      <Link
                        to={`/reports/${doc.id}`}
                        className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
                      >
                        View Report
                      </Link>
                    ) : (
                      <span className="inline-flex items-center px-4 py-2 text-sm font-medium text-gray-500">
                        Processing...
                      </span>
                    )}
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default Reports;
