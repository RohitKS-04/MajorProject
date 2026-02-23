function Field({ label, value }) {
    const isEmpty = !value || (Array.isArray(value) && value.length === 0);
    return (
        <div style={{ marginBottom: '12px' }}>
            <span style={{ fontSize: '12px', fontWeight: 600, color: '#6B7280', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                {label}
            </span>
            <p style={{ margin: '4px 0 0', fontSize: '14px', color: isEmpty ? '#9CA3AF' : '#1F2937', fontStyle: isEmpty ? 'italic' : 'normal' }}>
                {isEmpty ? 'Not reported' : Array.isArray(value) ? value.join(', ') : value}
            </p>
        </div>
    );
}

function SectionDivider({ title }) {
    return (
        <div style={{ margin: '24px 0 16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <h3 style={{ margin: 0, fontSize: '13px', fontWeight: 700, color: '#374151', textTransform: 'uppercase', letterSpacing: '0.8px', whiteSpace: 'nowrap' }}>
                    {title}
                </h3>
                <div style={{ flex: 1, height: '1px', backgroundColor: '#D1D5DB' }} />
            </div>
        </div>
    );
}

function GridRow({ children }) {
    return (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 24px' }}>
            {children}
        </div>
    );
}

export default function MedicalForm({ result }) {
    const now = new Date();
    const dateStr = now.toLocaleDateString('en-IN', {
        day: '2-digit', month: 'long', year: 'numeric',
    });
    const timeStr = now.toLocaleTimeString('en-IN', {
        hour: '2-digit', minute: '2-digit',
    });

    const r = result || {};

    return (
        <div
            id="medical-form"
            style={{
                backgroundColor: '#FFFFFF',
                border: '1px solid #D1D5DB',
                fontFamily: "'Inter', system-ui, sans-serif",
                fontSize: '14px',
                color: '#1F2937',
                padding: '40px 48px',
                maxWidth: '860px',
                margin: '0 auto',
            }}
        >
            {/* ── Report Header ─────────────────────────────────────────── */}
            <div style={{ textAlign: 'center', marginBottom: '32px', paddingBottom: '24px', borderBottom: '2px solid #1F2937' }}>
                <p style={{ margin: '0 0 4px', fontSize: '11px', fontWeight: 600, color: '#6B7280', letterSpacing: '1.5px', textTransform: 'uppercase' }}>
                    Confidential — Medical Record
                </p>
                <h1 style={{ margin: '4px 0 8px', fontSize: '22px', fontWeight: 700, color: '#1F2937', letterSpacing: '-0.3px' }}>
                    AI Dental Clinical Intake Report
                </h1>
                <p style={{ margin: 0, fontSize: '12px', color: '#6B7280' }}>
                    Generated: {dateStr} at {timeStr} &nbsp;|&nbsp; System: ClinicalAI v2.0
                </p>
            </div>

            {/* ── Chief Complaint ───────────────────────────────────────── */}
            <SectionDivider title="Chief Complaint" />
            <Field label="Chief Complaint" value={r['Chief Complaint']} />
            <Field label="Presenting Problem" value={r['Presenting Problem']} />

            {/* ── Pain Assessment ───────────────────────────────────────── */}
            <SectionDivider title="Pain Assessment" />
            <GridRow>
                <Field label="Severity" value={r['Pain Severity']} />
                <Field label="Character" value={r['Pain Character']} />
                <Field label="Duration" value={r['Pain Duration']} />
                <Field label="Radiation" value={r['Pain Radiation']} />
                <Field label="Triggers" value={r['Pain Triggers']} />
                <Field label="Night Pain" value={r['Night Pain']} />
            </GridRow>

            {/* ── Medical History ───────────────────────────────────────── */}
            <SectionDivider title="Medical History" />
            <Field label="Medical History" value={r['Medical History']} />
            <Field label="Medications" value={r['Medications']} />
            <Field label="Allergies" value={r['Allergies']} />
            <Field label="Dental History" value={r['Dental History']} />

            {/* ── Family History ────────────────────────────────────────── */}
            <SectionDivider title="Family History" />
            <GridRow>
                <Field label="Family Members" value={r['Family Members']} />
                <Field label="Family Conditions" value={r['Family Conditions']} />
            </GridRow>
            <Field label="Condition Duration" value={r['Family Condition Duration']} />

            {/* ── Personal & Social History ─────────────────────────────── */}
            <SectionDivider title="Personal & Social History" />
            <GridRow>
                <Field label="Marital Status" value={r['Marital Status']} />
                <Field label="Diet" value={r['Diet']} />
                <Field label="Sleep" value={r['Sleep']} />
                <Field label="Menstruation" value={r['Menstruation']} />
            </GridRow>

            {/* ── Oral Hygiene ──────────────────────────────────────────── */}
            <SectionDivider title="Oral Hygiene Habits" />
            <GridRow>
                <Field label="Brushing Frequency" value={r['Brushing Frequency']} />
                <Field label="Brush Type" value={r['Brush Type']} />
                <Field label="Brushing Technique" value={r['Brushing Technique']} />
                <Field label="Brushing Duration" value={r['Brushing Duration']} />
                <Field label="Brush Change Frequency" value={r['Brush Change Frequency']} />
            </GridRow>

            {/* ── Social Habits ─────────────────────────────────────────── */}
            <SectionDivider title="Social Habits" />
            <GridRow>
                <Field label="Smoking" value={r['Smoking']} />
                <Field label="Alcohol" value={r['Alcohol']} />
                <Field label="Nail Biting" value={r['Nail Biting']} />
            </GridRow>

            {/* ── Signature Block ───────────────────────────────────────── */}
            <div style={{ marginTop: '48px', paddingTop: '24px', borderTop: '1px solid #D1D5DB' }}>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px' }}>
                    <div>
                        <div style={{ borderBottom: '1px solid #374151', marginBottom: '6px', paddingBottom: '1px' }}>&nbsp;</div>
                        <p style={{ margin: 0, fontSize: '11px', color: '#6B7280' }}>Doctor Signature &amp; Stamp</p>
                    </div>
                    <div>
                        <div style={{ borderBottom: '1px solid #374151', marginBottom: '6px', paddingBottom: '1px' }}>&nbsp;</div>
                        <p style={{ margin: 0, fontSize: '11px', color: '#6B7280' }}>Date</p>
                    </div>
                </div>
                <p style={{ marginTop: '24px', fontSize: '10px', color: '#9CA3AF', textAlign: 'center', lineHeight: '1.5' }}>
                    AI-generated output. Must be reviewed and validated by a licensed medical professional before use in clinical settings.
                </p>
            </div>
        </div>
    );
}
