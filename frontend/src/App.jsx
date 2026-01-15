import React, { useState } from 'react';
import { Sparkles, Youtube, ArrowRight, Loader2, Play } from 'lucide-react';

function App() {
    const [url, setUrl] = useState('');
    const [status, setStatus] = useState('idle'); // idle, processing, completed, error
    const [result, setResult] = useState(null);

    const handleProcess = async () => {
        if (!url) return;
        setStatus('processing');
        try {
            const response = await fetch('/api/process-video', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });

            if (!response.ok) throw new Error('Processing failed');

            const data = await response.json();

            setStatus('completed');
            setResult({
                videoUrl: data.videoUrl,
                title: data.title
            });

        } catch (e) {
            console.error(e);
            setStatus('error');
        }
    };

    return (
        <div className="container" style={{ maxWidth: '1200px', margin: '0 auto', padding: '2rem' }}>
            {/* Header */}
            <header className="animate-fade-in" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{ background: 'linear-gradient(135deg, var(--primary), var(--accent))', padding: '8px', borderRadius: '8px' }}>
                        <Sparkles size={24} color="white" />
                    </div>
                    <h1 style={{ fontSize: '1.5rem', fontWeight: 'bold', letterSpacing: '-0.02em' }}>SmartClip</h1>
                </div>
                <nav>
                    <a href="#" style={{ color: 'var(--text-muted)', textDecoration: 'none', marginRight: '20px' }}>Features</a>
                    <a href="#" style={{ color: 'var(--text-muted)', textDecoration: 'none' }}>About</a>
                </nav>
            </header>

            {/* Main Content */}
            <main style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', minHeight: '60vh' }}>

                {status === 'idle' && (
                    <div className="animate-fade-in" style={{ maxWidth: '700px', width: '100%' }}>
                        <h2 style={{ fontSize: '3.5rem', lineHeight: '1.1', marginBottom: '1.5rem', fontWeight: '800' }}>
                            Turn Long Videos into <br />
                            <span className="gradient-text">Viral Shorts</span> Instantly
                        </h2>
                        <p style={{ color: 'var(--text-muted)', fontSize: '1.25rem', marginBottom: '3rem' }}>
                            Paste a YouTube link and let our AI find the most engaging moments to create a vertical clip ready for TikTok & Reels.
                        </p>

                        <div className="glass-panel" style={{ padding: '10px', display: 'flex', gap: '10px', alignItems: 'center' }}>
                            <div style={{ padding: '0 15px', color: '#ff0000' }}>
                                <Youtube size={24} />
                            </div>
                            <input
                                type="text"
                                placeholder="Paste YouTube URL here..."
                                value={url}
                                onChange={(e) => setUrl(e.target.value)}
                                style={{
                                    flex: 1,
                                    background: 'transparent',
                                    border: 'none',
                                    color: 'white',
                                    fontSize: '1.1rem',
                                    outline: 'none',
                                    padding: '10px'
                                }}
                            />
                            <button
                                onClick={handleProcess}
                                style={{
                                    background: 'var(--primary)',
                                    color: 'white',
                                    border: 'none',
                                    padding: '12px 24px',
                                    borderRadius: '8px',
                                    fontWeight: '600',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '8px'
                                }}
                            >
                                Generate <ArrowRight size={18} />
                            </button>
                        </div>
                    </div>
                )}

                {status === 'processing' && (
                    <div className="animate-fade-in">
                        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center' }}>
                            <Loader2 size={48} className="spin" style={{ color: 'var(--accent)', animation: 'spin 1s linear infinite' }} />
                            <h3 style={{ marginTop: '20px', fontSize: '1.5rem' }}>Analyzing Content...</h3>
                            <p style={{ color: 'var(--text-muted)' }}>Our AI is watching the video to find the best parts.</p>
                            <style>{`
                  @keyframes spin { 100% { transform: rotate(360deg); } }
                `}</style>
                        </div>
                    </div>
                )}

                {status === 'completed' && (
                    <div className="animate-fade-in" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '40px', width: '100%', maxWidth: '900px', textAlign: 'left' }}>
                        <div className="glass-panel" style={{ padding: '0', aspectRatio: '9/16', overflow: 'hidden', background: '#000', borderRadius: '12px' }}>
                            <video
                                src={result?.videoUrl}
                                controls
                                autoPlay
                                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                            />
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                            <h3 style={{ fontSize: '2rem', marginBottom: '1rem' }}>{result?.title || 'Your Clip is Ready!'}</h3>
                            <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>
                                We found a highly engaging segment.
                            </p>
                            <a
                                href={result?.videoUrl}
                                download
                                style={{
                                    background: 'white',
                                    color: 'black',
                                    textDecoration: 'none',
                                    padding: '14px 28px',
                                    borderRadius: '8px',
                                    fontWeight: '600',
                                    fontSize: '1.1rem',
                                    width: 'fit-content',
                                    display: 'inline-block'
                                }}
                            >
                                Download Video
                            </a>
                        </div>
                    </div>
                )}

                {status === 'error' && (
                    <div className="animate-fade-in">
                        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center', borderColor: '#ff4444' }}>
                            <h3 style={{ fontSize: '1.5rem', marginBottom: '1rem', color: '#ff4444' }}>Oops! Something went wrong.</h3>
                            <p style={{ color: 'var(--text-muted)', marginBottom: '20px' }}>
                                We couldn't process the video. Please check the URL and try again.
                            </p>
                            <button
                                onClick={() => setStatus('idle')}
                                style={{
                                    background: 'var(--primary)',
                                    color: 'white',
                                    border: 'none',
                                    padding: '10px 20px',
                                    borderRadius: '8px',
                                    cursor: 'pointer'
                                }}
                            >
                                Try Again
                            </button>
                        </div>
                    </div>
                )}
            </main>
        </div>
    )
}

export default App
