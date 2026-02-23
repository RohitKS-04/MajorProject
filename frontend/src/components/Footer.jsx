export default function Footer() {
    return (
        <footer
            style={{
                borderTop: '1px solid #E5E7EB',
                backgroundColor: '#FFFFFF',
                padding: '24px',
                marginTop: 'auto',
            }}
        >
            <div
                style={{
                    maxWidth: '1100px',
                    margin: '0 auto',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: '8px',
                }}
            >
                <p
                    style={{
                        fontSize: '12px',
                        color: '#9CA3AF',
                        textAlign: 'center',
                        maxWidth: '560px',
                        margin: 0,
                        lineHeight: '1.6',
                    }}
                >
                    <strong style={{ color: '#6B7280' }}>Research Disclaimer:</strong>{' '}
                    This system is intended for research and demonstration purposes only.
                    Clinical outputs must be reviewed and validated by a licensed medical professional
                    before use in any patient care setting.
                </p>
                <p style={{ fontSize: '11px', color: '#D1D5DB', margin: 0 }}>
                    ClinicalAI · Version 2.0 · {new Date().getFullYear()}
                </p>
            </div>
        </footer>
    );
}
