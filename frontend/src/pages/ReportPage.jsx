import { useLocation, useNavigate } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';
import MedicalForm from '../components/MedicalForm';
import PdfButton from '../components/PdfButton';

export default function ReportPage() {
    const { state } = useLocation();
    const navigate = useNavigate();

    const result = state?.result;
    const filename = state?.filename || 'audio';
    const stem = filename.replace(/\.[^.]+$/, '');
    const pdfName = `clinical-report-${stem}.pdf`;

    if (!result) {
        return (
            <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#F8FAFC' }}>
                <Header />
                <main style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '48px 24px' }}>
                    <div style={{ textAlign: 'center', maxWidth: '400px' }}>
                        <p style={{ fontSize: '36px', margin: '0 0 16px' }}>📋</p>
                        <h2 style={{ margin: '0 0 8px', fontSize: '18px', fontWeight: 700, color: '#111827' }}>
                            No Report Data
                        </h2>
                        <p style={{ margin: '0 0 24px', fontSize: '14px', color: '#6B7280' }}>
                            Please run an extraction first to view the report.
                        </p>
                        <button
                            onClick={() => navigate('/extract')}
                            style={{
                                padding: '10px 24px',
                                backgroundColor: '#2C7BE5',
                                color: '#FFFFFF',
                                border: 'none',
                                borderRadius: '6px',
                                fontSize: '14px',
                                fontWeight: 600,
                                cursor: 'pointer',
                                fontFamily: 'inherit',
                            }}
                        >
                            Go to Extraction
                        </button>
                    </div>
                </main>
                <Footer />
            </div>
        );
    }

    return (
        <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#F8FAFC' }}>
            <Header />

            <main style={{ flex: 1 }}>
                {/* ── Action bar ──────────────────────────────────────────── */}
                <div
                    className="no-print"
                    style={{
                        backgroundColor: '#FFFFFF',
                        borderBottom: '1px solid #E5E7EB',
                        padding: '14px 24px',
                    }}
                >
                    <div
                        style={{
                            maxWidth: '940px',
                            margin: '0 auto',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            flexWrap: 'wrap',
                            gap: '12px',
                        }}
                    >
                        <div>
                            <h1 style={{ margin: '0 0 2px', fontSize: '16px', fontWeight: 700, color: '#111827' }}>
                                Clinical Report
                            </h1>
                            <p style={{ margin: 0, fontSize: '12px', color: '#9CA3AF' }}>
                                Source: {filename}
                            </p>
                        </div>

                        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                            <button
                                onClick={() => navigate('/extract')}
                                style={{
                                    padding: '9px 16px',
                                    backgroundColor: 'transparent',
                                    color: '#6B7280',
                                    border: '1px solid #D1D5DB',
                                    borderRadius: '6px',
                                    fontSize: '13px',
                                    fontWeight: 500,
                                    cursor: 'pointer',
                                    fontFamily: 'inherit',
                                }}
                            >
                                ← New Extraction
                            </button>
                            <PdfButton
                                targetId="medical-form"
                                filename={pdfName}
                                disabled={false}
                            />
                        </div>
                    </div>
                </div>

                {/* ── Form ────────────────────────────────────────────────── */}
                <div style={{ padding: '32px 24px 48px' }}>
                    <MedicalForm result={result} />
                </div>
            </main>

            <Footer />
        </div>
    );
}
