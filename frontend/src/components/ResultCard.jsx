export default function ResultCard({ result, onDownload }) {
  if (!result || typeof result !== 'object') return null;

  const entries = Object.entries(result).filter(([, v]) => v !== undefined && v !== null && String(v).trim() !== '');

  return (
    <div className="bg-white rounded-xl shadow-md border border-slate-200 overflow-hidden">
      <div className="px-5 py-3 bg-slate-100 border-b border-slate-200 flex items-center justify-between">
        <h2 className="font-semibold text-slate-800">Extraction result</h2>
        {onDownload && (
          <button
            type="button"
            onClick={onDownload}
            className="text-sm px-3 py-1.5 bg-sky-600 text-white rounded-lg hover:bg-sky-700"
          >
            Download JSON
          </button>
        )}
      </div>
      <div className="p-5">
        {entries.length === 0 ? (
          <p className="text-slate-500 text-sm">No fields extracted.</p>
        ) : (
          <dl className="space-y-3">
            {entries.map(([key, value]) => (
              <div key={key}>
                <dt className="text-xs font-medium text-slate-500 uppercase tracking-wide">{key}</dt>
                <dd className="mt-0.5 text-slate-800">{String(value)}</dd>
              </div>
            ))}
          </dl>
        )}
      </div>
    </div>
  );
}
