export default function PdfButton({ targetId, filename, disabled }) {
    const handleDownload = async () => {
        const element = document.getElementById(targetId);
        if (!element) return;

        const html2pdf = (await import('html2pdf.js')).default;

        const options = {
            margin: [12, 12, 12, 12],
            filename: filename || 'clinical-report.pdf',
            image: { type: 'jpeg', quality: 0.98 },
            html2canvas: {
                scale: 2,
                useCORS: true,
                backgroundColor: '#ffffff',
            },
            jsPDF: {
                unit: 'mm',
                format: 'a4',
                orientation: 'portrait',
            },
            pagebreak: { mode: ['avoid-all', 'css'], before: '.pdf-page-break' },
        };

        await html2pdf().set(options).from(element).save();
    };

    return (
        <button
            onClick={handleDownload}
            disabled={disabled}
            style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 20px',
                backgroundColor: disabled ? '#E5E7EB' : '#2C7BE5',
                color: disabled ? '#9CA3AF' : '#FFFFFF',
                border: 'none',
                borderRadius: '6px',
                fontSize: '14px',
                fontWeight: 600,
                cursor: disabled ? 'not-allowed' : 'pointer',
                fontFamily: 'inherit',
                transition: 'background-color 0.15s',
            }}
            onMouseEnter={(e) => {
                if (!disabled) e.currentTarget.style.backgroundColor = '#1a5cbf';
            }}
            onMouseLeave={(e) => {
                if (!disabled) e.currentTarget.style.backgroundColor = '#2C7BE5';
            }}
        >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path
                    d="M12 10v6m0 0l-3-3m3 3l3-3M3 17v3a1 1 0 001 1h16a1 1 0 001-1v-3M3 17H1m2 0h18m0 0h2"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                />
            </svg>
            Download PDF
        </button>
    );
}
