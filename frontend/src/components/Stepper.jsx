const STEPS = [
    { id: 1, label: 'Upload' },
    { id: 2, label: 'Transcribe' },
    { id: 3, label: 'Segment' },
    { id: 4, label: 'Generate' },
];

export default function Stepper({ currentStep }) {
    return (
        <div
            style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '20px 0',
            }}
        >
            {STEPS.map((step, index) => {
                const isDone = currentStep > step.id;
                const isActive = currentStep === step.id;
                const isLast = index === STEPS.length - 1;

                return (
                    <div
                        key={step.id}
                        style={{ display: 'flex', alignItems: 'center' }}
                    >
                        {/* Step circle + label */}
                        <div
                            style={{
                                display: 'flex',
                                flexDirection: 'column',
                                alignItems: 'center',
                                gap: '6px',
                            }}
                        >
                            <div
                                style={{
                                    width: '34px',
                                    height: '34px',
                                    borderRadius: '50%',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    fontSize: '13px',
                                    fontWeight: 600,
                                    transition: 'all 0.2s',
                                    backgroundColor: isDone
                                        ? '#2C7BE5'
                                        : isActive
                                            ? '#EFF6FF'
                                            : '#F3F4F6',
                                    border: isDone
                                        ? '2px solid #2C7BE5'
                                        : isActive
                                            ? '2px solid #2C7BE5'
                                            : '2px solid #D1D5DB',
                                    color: isDone
                                        ? '#FFFFFF'
                                        : isActive
                                            ? '#2C7BE5'
                                            : '#9CA3AF',
                                }}
                            >
                                {isDone ? (
                                    <svg width="14" height="14" viewBox="0 0 20 20" fill="currentColor">
                                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414L8.414 15 3.293 9.879a1 1 0 011.414-1.414L8.414 12.172l6.879-6.879a1 1 0 011.414 0z" clipRule="evenodd" />
                                    </svg>
                                ) : (
                                    step.id
                                )}
                            </div>
                            <span
                                style={{
                                    fontSize: '11px',
                                    fontWeight: isActive ? 600 : 400,
                                    color: isActive ? '#2C7BE5' : isDone ? '#6B7280' : '#9CA3AF',
                                    letterSpacing: '0.3px',
                                    textTransform: 'uppercase',
                                }}
                            >
                                {step.label}
                            </span>
                        </div>

                        {/* Connector line */}
                        {!isLast && (
                            <div
                                style={{
                                    width: '64px',
                                    height: '2px',
                                    backgroundColor: isDone ? '#2C7BE5' : '#E5E7EB',
                                    margin: '0 4px',
                                    marginBottom: '20px',
                                    transition: 'background-color 0.3s',
                                }}
                            />
                        )}
                    </div>
                );
            })}
        </div>
    );
}
