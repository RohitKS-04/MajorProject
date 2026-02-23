import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';
import UploadCard from '../components/UploadCard';
import Stepper from '../components/Stepper';
import { extractFromAudio } from '../services/api';

const STEP_LABELS = {
    1: 'Uploading file…',
    2: 'Transcribing audio with Whisper…',
    3: 'Identifying speakers with LSTM…',
    4: 'Generating clinical form…',
};

export default function ExtractPage() {
    const navigate = useNavigate();
    const [selectedFile, setSelectedFile] = useState(null);
    const [processing, setProcessing] = useState(false);
    const [currentStep, setCurrentStep] = useState(0);
    const [error, setError] = useState(null);

    const handleFileSelect = (file) => {
        setSelectedFile(file);
        setError(null);
    };

    const simulate = (step, ms) =>
        new Promise((resolve) => {
            setCurrentStep(step);
            setTimeout(resolve, ms);
        });

    const handleSubmit = async () => {
        if (!selectedFile || processing) return;

        setProcessing(true);
        setError(null);
        setCurrentStep(1);

        try {
            await simulate(1, 600);
            await simulate(2, 800);
            await simulate(3, 600);
            setCurrentStep(4);

            const data = await extractFromAudio(selectedFile);
            const result = data.result ?? data;

            navigate('/report', {
                state: { result, filename: selectedFile.name },
            });
        } catch (err) {
            setError(err.message || 'An error occurred during extraction. Please try again.');
            setCurrentStep(0);
        } finally {
            setProcessing(false);
        }
    };

    return (
        <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#F8FAFC' }}>
            <Header />

            <main style={{ flex: 1 }}>
                <div style={{ maxWidth: '680px', margin: '0 auto', padding: '48px 24px' }}>

                    {/* Page title */}
                    <div style={{ marginBottom: '32px' }}>
                        <h1 style={{ margin: '0 0 6px', fontSize: '24px', fontWeight: 700, color: '#111827', letterSpacing: '-0.3px' }}>
                            Clinical Extraction
                        </h1>
                        <p style={{ margin: 0, fontSize: '14px', color: '#6B7280' }}>
                            Upload a doctor–patient audio recording to generate a structured clinical report.
                        </p>
                    </div>

                    {/* Stepper */}
                    {processing && (
                        <div
                            style={{
                                backgroundColor: '#FFFFFF',
                                border: '1px solid #E5E7EB',
                                borderRadius: '8px',
                                padding: '24px 16px 8px',
                                marginBottom: '24px',
                            }}
                        >
                            <Stepper currentStep={currentStep} />
                            <p style={{ textAlign: 'center', fontSize: '13px', color: '#6B7280', margin: '0 0 16px' }}>
                                {STEP_LABELS[currentStep] || 'Processing…'}
                            </p>
                        </div>
                    )}

                    {/* Upload card */}
                    <div style={{ marginBottom: '24px' }}>
                        <UploadCard
                            onFileSelect={handleFileSelect}
                            disabled={processing}
                            selectedFile={selectedFile}
                        />
                    </div>

                    {/* Error alert */}
                    {error && (
                        <div
                            style={{
                                padding: '14px 16px',
                                backgroundColor: '#FEF2F2',
                                border: '1px solid #FECACA',
                                borderRadius: '6px',
                                marginBottom: '20px',
                                display: 'flex',
                                alignItems: 'flex-start',
                                gap: '10px',
                            }}
                        >
                            <svg width="16" height="16" viewBox="0 0 20 20" fill="#DC2626" style={{ marginTop: '2px', flexShrink: 0 }}>
                                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                            </svg>
                            <p style={{ margin: 0, fontSize: '13px', color: '#991B1B', lineHeight: '1.5' }}>
                                {error}
                            </p>
                        </div>
                    )}

                    {/* Submit button */}
                    <button
                        onClick={handleSubmit}
                        disabled={!selectedFile || processing}
                        style={{
                            width: '100%',
                            padding: '13px',
                            backgroundColor: !selectedFile || processing ? '#E5E7EB' : '#2C7BE5',
                            color: !selectedFile || processing ? '#9CA3AF' : '#FFFFFF',
                            border: 'none',
                            borderRadius: '6px',
                            fontSize: '15px',
                            fontWeight: 600,
                            cursor: !selectedFile || processing ? 'not-allowed' : 'pointer',
                            fontFamily: 'inherit',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '10px',
                        }}
                        onMouseEnter={(e) => {
                            if (selectedFile && !processing) e.currentTarget.style.backgroundColor = '#1a5cbf';
                        }}
                        onMouseLeave={(e) => {
                            if (selectedFile && !processing) e.currentTarget.style.backgroundColor = '#2C7BE5';
                        }}
                    >
                        {processing ? (
                            <>
                                <SpinnerIcon />
                                Processing…
                            </>
                        ) : (
                            'Run Extraction'
                        )}
                    </button>

                    {/* Info note */}
                    <p style={{ textAlign: 'center', fontSize: '12px', color: '#9CA3AF', marginTop: '16px' }}>
                        Processing may take 30–90 seconds depending on audio length.
                    </p>
                </div>
            </main>

            <Footer />
        </div>
    );
}

function SpinnerIcon() {
    return (
        <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            style={{ animation: 'spin 1s linear infinite' }}
        >
            <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
            <circle cx="12" cy="12" r="10" stroke="#D1D5DB" strokeWidth="3" />
            <path d="M12 2a10 10 0 0110 10" stroke="#2C7BE5" strokeWidth="3" strokeLinecap="round" />
        </svg>
    );
}
