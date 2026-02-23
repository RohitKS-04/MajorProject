import { useNavigate } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';

export default function NotFound() {
    const navigate = useNavigate();

    return (
        <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh', backgroundColor: '#F8FAFC' }}>
            <Header />
            <main
                style={{
                    flex: 1,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    padding: '48px 24px',
                    textAlign: 'center',
                }}
            >
                <div style={{ maxWidth: '400px' }}>
                    <p
                        style={{
                            fontSize: '72px',
                            fontWeight: 800,
                            color: '#E5E7EB',
                            margin: '0 0 8px',
                            lineHeight: 1,
                        }}
                    >
                        404
                    </p>
                    <h1
                        style={{
                            margin: '0 0 12px',
                            fontSize: '20px',
                            fontWeight: 700,
                            color: '#111827',
                        }}
                    >
                        Page Not Found
                    </h1>
                    <p style={{ margin: '0 0 28px', fontSize: '14px', color: '#6B7280', lineHeight: '1.6' }}>
                        The page you are looking for does not exist or has been moved.
                    </p>
                    <button
                        onClick={() => navigate('/')}
                        style={{
                            padding: '10px 28px',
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
                        Return to Home
                    </button>
                </div>
            </main>
            <Footer />
        </div>
    );
}
