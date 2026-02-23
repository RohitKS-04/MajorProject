import { useState, useEffect } from 'react';
import { getHealth, getModelStatus } from '../services/api';

export default function Navbar() {
  const [backendOk, setBackendOk] = useState(null);
  const [modelOk, setModelOk] = useState(null);

  useEffect(() => {
    getHealth()
      .then(() => setBackendOk(true))
      .catch(() => setBackendOk(false));
    getModelStatus()
      .then((d) => setModelOk(d.model_loaded))
      .catch(() => setModelOk(false));
  }, []);

  return (
    <nav className="bg-slate-900 text-white shadow-lg">
      <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
        <h1 className="text-xl font-semibold tracking-tight">Medical Project</h1>
        <div className="flex items-center gap-3">
          <span
            className={`text-xs px-2 py-1 rounded-full ${
              backendOk === true ? 'bg-emerald-600' : backendOk === false ? 'bg-red-600' : 'bg-slate-600'
            }`}
          >
            {backendOk === true ? 'API OK' : backendOk === false ? 'API Down' : '…'}
          </span>
          <span
            className={`text-xs px-2 py-1 rounded-full ${
              modelOk === true ? 'bg-emerald-600' : modelOk === false ? 'bg-amber-600' : 'bg-slate-600'
            }`}
          >
            {modelOk === true ? 'Model ready' : modelOk === false ? 'Model not loaded' : '…'}
          </span>
        </div>
      </div>
    </nav>
  );
}
