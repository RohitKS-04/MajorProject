import { useNavigate } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';

const STEPS = [
    {
        icon: (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" stroke="#2C7BE5" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        ),
        step: '01',
        title: 'Upload Audio',
        desc: 'Upload a doctor–patient consultation recording in any common audio format.',
    },
    {
        icon: (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2z" stroke="#2C7BE5" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        ),
        step: '02',
        title: 'Automatic Transcription',
        desc: 'Whisper AI transcribes the full conversation with high accuracy.',
    },
    {
        icon: (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" stroke="#2C7BE5" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        ),
        step: '03',
        title: 'Speaker Identification',
        desc: 'LSTM-based model separates doctor and patient speech for context accuracy.',
    },
    {
        icon: (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="#2C7BE5" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
        ),
        step: '04',
        title: 'Clinical Form Generation',
        desc: 'LLM extracts structured clinical data — complaints, history, habits — into a downloadable PDF report.',
    },
];

export default function LandingPage() {
    const navigate = useNavigate();

    return (
        <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#F8FAFC' }}>
            <Header />

            <main style={{ flex: 1 }}>
                {/* ── HERO ──────────────────────────────────────────────────────── */}
                <section
                    style={{
                        backgroundColor: '#FFFFFF',
                        borderBottom: '1px solid #E5E7EB',
                        padding: '80px 24px 72px',
                        textAlign: 'center',
                    }}
                >
                    <div style={{ maxWidth: '640px', margin: '0 auto' }}>
                        <div
                            style={{
                                display: 'inline-block',
                                padding: '4px 12px',
                                backgroundColor: '#EFF6FF',
                                borderRadius: '100px',
                                marginBottom: '20px',
                            }}
                        >
                            <span style={{ fontSize: '12px', fontWeight: 600, color: '#2C7BE5', letterSpacing: '0.5px' }}>
                                AI · Medical · Research
                            </span>
                        </div>

                        <h1
                            style={{
                                margin: '0 0 16px',
                                fontSize: '40px',
                                fontWeight: 700,
                                color: '#111827',
                                lineHeight: '1.2',
                                letterSpacing: '-0.8px',
                            }}
                        >
                            AI Clinical Intake System
                        </h1>

                        <p
                            style={{
                                margin: '0 0 36px',
                                fontSize: '17px',
                                color: '#6B7280',
                                lineHeight: '1.7',
                                maxWidth: '520px',
                                marginLeft: 'auto',
                                marginRight: 'auto',
                            }}
                        >
                            Transform doctor–patient conversations into structured clinical intake forms.
                            Upload audio, get a structured PDF report in seconds.
                        </p>

                        <button
                            onClick={() => navigate('/extract')}
                            style={{
                                padding: '13px 32px',
                                backgroundColor: '#2C7BE5',
                                color: '#FFFFFF',
                                border: 'none',
                                borderRadius: '6px',
                                fontSize: '15px',
                                fontWeight: 600,
                                cursor: 'pointer',
                                fontFamily: 'inherit',
                                boxShadow: '0 1px 3px rgba(44, 123, 229, 0.3)',
                                letterSpacing: '-0.1px',
                            }}
                            onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#1a5cbf')}
                            onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#2C7BE5')}
                        >
                            Start Extraction →
                        </button>
                    </div>
                </section>

                {/* ── HOW IT WORKS ───────────────────────────────────────────────── */}
                <section style={{ maxWidth: '1000px', margin: '0 auto', padding: '72px 24px' }}>
                    <div style={{ textAlign: 'center', marginBottom: '48px' }}>
                        <p style={{ margin: '0 0 8px', fontSize: '12px', fontWeight: 600, letterSpacing: '1px', color: '#2C7BE5', textTransform: 'uppercase' }}>
                            Pipeline
                        </p>
                        <h2 style={{ margin: 0, fontSize: '26px', fontWeight: 700, color: '#111827', letterSpacing: '-0.4px' }}>
                            How It Works
                        </h2>
                    </div>

                    <div
                        style={{
                            display: 'grid',
                            gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
                            gap: '24px',
                        }}
                    >
                        {STEPS.map((s) => (
                            <div
                                key={s.step}
                                style={{
                                    backgroundColor: '#FFFFFF',
                                    border: '1px solid #E5E7EB',
                                    borderRadius: '8px',
                                    padding: '28px 24px',
                                }}
                            >
                                {/* Icon */}
                                <div
                                    style={{
                                        width: '44px',
                                        height: '44px',
                                        backgroundColor: '#EFF6FF',
                                        borderRadius: '8px',
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'center',
                                        marginBottom: '16px',
                                    }}
                                >
                                    {s.icon}
                                </div>

                                <p style={{ margin: '0 0 4px', fontSize: '11px', fontWeight: 700, color: '#9CA3AF', letterSpacing: '1px' }}>
                                    STEP {s.step}
                                </p>
                                <h3 style={{ margin: '0 0 8px', fontSize: '15px', fontWeight: 700, color: '#111827' }}>
                                    {s.title}
                                </h3>
                                <p style={{ margin: 0, fontSize: '13px', color: '#6B7280', lineHeight: '1.6' }}>
                                    {s.desc}
                                </p>
                            </div>
                        ))}
                    </div>
                </section>

                {/* ── CTA STRIP ──────────────────────────────────────────────────── */}
                <section
                    style={{
                        backgroundColor: '#2C7BE5',
                        padding: '48px 24px',
                        textAlign: 'center',
                    }}
                >
                    <h2 style={{ margin: '0 0 12px', fontSize: '22px', fontWeight: 700, color: '#FFFFFF' }}>
                        Ready to generate a clinical report?
                    </h2>
                    <p style={{ margin: '0 0 28px', color: '#BFD9F7', fontSize: '14px' }}>
                        Upload your audio file and receive a structured clinical intake form.
                    </p>
                    <button
                        onClick={() => navigate('/extract')}
                        style={{
                            padding: '12px 28px',
                            backgroundColor: '#FFFFFF',
                            color: '#2C7BE5',
                            border: 'none',
                            borderRadius: '6px',
                            fontSize: '14px',
                            fontWeight: 700,
                            cursor: 'pointer',
                            fontFamily: 'inherit',
                        }}
                        onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#F0F7FF')}
                        onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#FFFFFF')}
                    >
                        Start Extraction →
                    </button>
                </section>
            </main>

            <Footer />
        </div>
    );
}
