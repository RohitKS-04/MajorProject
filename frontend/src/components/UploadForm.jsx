import { useRef } from 'react';

export default function UploadForm({ onFileSelect, disabled, accept = '.wav,.mp3,.m4a,.flac,.ogg,.webm,.mp4,.mpeg,video/mp4,video/mpeg' }) {
  const inputRef = useRef(null);

  const handleChange = (e) => {
    const file = e.target.files?.[0];
    if (file) onFileSelect(file);
    e.target.value = '';
  };

  return (
    <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center bg-slate-50 hover:border-sky-400 transition-colors">
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={handleChange}
        disabled={disabled}
        className="hidden"
      />
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        disabled={disabled}
        className="px-6 py-3 bg-sky-600 text-white font-medium rounded-lg hover:bg-sky-700 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Choose audio file
      </button>
      <p className="mt-2 text-sm text-slate-500">WAV, MP3, M4A, FLAC, OGG, WebM, MP4, MPEG</p>
    </div>
  );
}
