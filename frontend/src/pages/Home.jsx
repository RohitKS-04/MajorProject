import { useState } from 'react';
import UploadForm from '../components/UploadForm';
import ResultCard from '../components/ResultCard';
import Loader from '../components/Loader';
import { extractFromAudio } from '../services/api';

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [fileName, setFileName] = useState('');

  const handleFileSelect = async (file) => {
    setError(null);
    setResult(null);
    setFileName(file.name);
    setLoading(true);
    try {
      const data = await extractFromAudio(file);
      setResult(data.result ?? data);
    } catch (e) {
      setError(e.message || 'Something went wrong');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `extraction_${fileName.replace(/\.[^.]+$/, '')}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <h2 className="text-2xl font-semibold text-slate-800 mb-2">Clinical extraction</h2>
      <p className="text-slate-600 mb-6">Upload an audio file to transcribe and extract clinical fields.</p>

      <UploadForm onFileSelect={handleFileSelect} disabled={loading} />

      {loading && <Loader />}

      {error && (
        <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
          {error}
        </div>
      )}

      {!loading && result && (
        <div className="mt-6">
          <ResultCard result={result} onDownload={handleDownload} />
        </div>
      )}

      {!loading && !result && !error && (
        <p className="mt-6 text-slate-500 text-sm text-center">Select an audio file to start.</p>
      )}
    </div>
  );
}
