import { Link, useLocation } from 'react-router-dom';

export default function Header() {
    const { pathname } = useLocation();

    return (
        <header
            style={{
                backgroundColor: '#FFFFFF',
                borderBottom: '1px solid #E5E7EB',
                position: 'sticky',
                top: 0,
                zIndex: 50,
            }}
        >
            <div
                style={{
                    maxWidth: '1100px',
                    margin: '0 auto',
                    padding: '0 24px',
                    height: '60px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                }}
            >
                {/* Logo */}
                <Link
                    to="/"
                    style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '10px',
                        textDecoration: 'none',
                    }}
                >
                    <div
                        style={{
                            width: '32px',
                            height: '32px',
                            backgroundColor: '#2C7BE5',
                            borderRadius: '6px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                        }}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                            <path
                                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                                stroke="#FFFFFF"
                                strokeWidth="2"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                            />
                        </svg>
                    </div>
                    <span
                        style={{
                            fontWeight: 700,
                            fontSize: '15px',
                            color: '#1F2937',
                            letterSpacing: '-0.2px',
                        }}
                    >
                        ClinicalAI
                    </span>
                </Link>

                {/* Navigation */}
                <nav style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <NavLink to="/" label="Home" active={pathname === '/'} />
                    <NavLink to="/extract" label="Extract" active={pathname === '/extract'} />
                    {pathname === '/report' && (
                        <NavLink to="/report" label="Report" active />
                    )}
                </nav>
            </div>
        </header>
    );
}

function NavLink({ to, label, active }) {
    return (
        <Link
            to={to}
            style={{
                padding: '6px 14px',
                borderRadius: '6px',
                fontSize: '14px',
                fontWeight: 500,
                textDecoration: 'none',
                color: active ? '#2C7BE5' : '#6B7280',
                backgroundColor: active ? '#EFF6FF' : 'transparent',
                transition: 'all 0.15s',
            }}
        >
            {label}
        </Link>
    );
}
