import { useRef } from 'react';

const ALLOWED = ['.wav', '.mp3', '.m4a', '.flac', '.ogg', '.webm', '.mp4', '.mpeg'];
const ACCEPT = ALLOWED.join(',') + ',video/mp4,video/mpeg';

export default function UploadCard({ onFileSelect, disabled, selectedFile }) {
    const inputRef = useRef(null);

    const handleChange = (e) => {
        const file = e.target.files?.[0];
        if (file) onFileSelect(file);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        if (disabled) return;
        const file = e.dataTransfer.files?.[0];
        if (file) onFileSelect(file);
    };

    const handleDragOver = (e) => {
        e.preventDefault();
    };

    return (
        <div
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onClick={() => !disabled && inputRef.current?.click()}
            style={{
                border: '2px dashed',
                borderColor: disabled ? '#E5E7EB' : selectedFile ? '#2C7BE5' : '#D1D5DB',
                borderRadius: '8px',
                padding: '40px 24px',
                textAlign: 'center',
                backgroundColor: selectedFile ? '#F0F7FF' : '#FAFAFA',
                cursor: disabled ? 'not-allowed' : 'pointer',
                opacity: disabled ? 0.7 : 1,
                transition: 'all 0.2s',
            }}
        >
            <input
                ref={inputRef}
                type="file"
                accept={ACCEPT}
                style={{ display: 'none' }}
                onChange={handleChange}
                disabled={disabled}
            />

            {/* Icon */}
            <div style={{ marginBottom: '12px' }}>
                <svg
                    width="40"
                    height="40"
                    viewBox="0 0 24 24"
                    fill="none"
                    style={{ margin: '0 auto', display: 'block' }}
                >
                    <path
                        d="M9 19V13m0 0L7 15m2-2l2 2m5-7v7a2 2 0 01-2 2H7a2 2 0 01-2-2V7a2 2 0 012-2h4l2 2h4a2 2 0 012 2z"
                        stroke={selectedFile ? '#2C7BE5' : '#9CA3AF'}
                        strokeWidth="1.5"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    />
                </svg>
            </div>

            {selectedFile ? (
                <>
                    <p style={{ margin: 0, fontWeight: 600, fontSize: '14px', color: '#2C7BE5' }}>
                        {selectedFile.name}
                    </p>
                    <p style={{ margin: '4px 0 0', fontSize: '12px', color: '#6B7280' }}>
                        {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB · Click to change
                    </p>
                </>
            ) : (
                <>
                    <p style={{ margin: 0, fontWeight: 500, fontSize: '14px', color: '#374151' }}>
                        Drag & drop audio file, or{' '}
                        <span style={{ color: '#2C7BE5', textDecoration: 'underline' }}>browse</span>
                    </p>
                    <p style={{ margin: '6px 0 0', fontSize: '12px', color: '#9CA3AF' }}>
                        Accepted: WAV · MP3 · M4A · FLAC · OGG · WebM · MP4 · MPEG · Max 25 MB
                    </p>
                </>
            )}
        </div>
    );
}
