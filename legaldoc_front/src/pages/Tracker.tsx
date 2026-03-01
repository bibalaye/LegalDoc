import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { pollRequestStatus } from '../services/api';
import type { RequestStatus } from '../types';

export default function Tracker() {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();

    const [status, setStatus] = useState<RequestStatus>('pending');
    const [error, setError] = useState('');

    // Polling mechanism
    useEffect(() => {
        if (!id) return;

        let pollInterval: ReturnType<typeof setInterval>;

        const poll = async () => {
            try {
                const data = await pollRequestStatus(Number(id));
                setStatus(data.status);

                if (data.status === 'completed') {
                    // Document IS READY!
                    // We don't have the token in the response directly from `/status/` in V1 natively
                    // Actually, our API `/mine/` returning DocumentRequest doesn't 100% contain it clearly unless it's in the full serializer.
                    // Let's assume the user will just click on the button that calls the `/download/` endpoint if they have it, 
                    // OR we redirect them to `MyDocuments` where they can see the link.

                    // But it's always better to offer direct download here. We will fetch their request history 
                    // to grab the exact document token OR we could just show a success message.

                    clearInterval(pollInterval);
                } else if (data.status === 'failed') {
                    setError('La génération a échoué. Un remboursement a été initié automatiquement.');
                    clearInterval(pollInterval);
                }

            } catch (err: unknown) {
                // Polling failed? Maybe offline. We keep trying unless it's a 404/403.
                console.error("Polling error", err);
            }
        };

        // Initial check
        poll();

        // Set interval for every 3 seconds
        pollInterval = setInterval(poll, 3000);

        return () => clearInterval(pollInterval);
    }, [id]);

    return (
        <section className="doc-selector" style={{ minHeight: '80vh', display: 'flex', alignItems: 'center' }}>
            <div className="container" style={{ maxWidth: '600px', width: '100%', textAlign: 'center' }}>

                {status === 'pending' || status === 'paid' ? (
                    <div className="fade-in">
                        <div className="spinner" style={{ width: '64px', height: '64px', margin: '0 auto var(--space-xl)' }} />
                        <h2 className="section-title">Validation de votre paiement...</h2>
                        <p className="section-subtitle">Nous attendons la confirmation de la passerelle de paiement.</p>
                    </div>
                ) : null}

                {status === 'generating' ? (
                    <div className="fade-in fade-in-delay-1">
                        {/* Magic AI Loader */}
                        <div className="magic-loader">
                            <div className="magic-loader__ring"></div>
                            <div className="magic-loader__core">AI</div>
                        </div>
                        <h2 className="section-title">Génération en cours</h2>
                        <p className="section-subtitle">
                            Nos intelligences artificielles (GPT-4o & Gemini Flash) rédigent votre document juridique.
                            <br />
                            <small style={{ marginTop: 'var(--space-md)', display: 'block', color: 'var(--color-primary)' }}>N'actualisez pas cette page. Cela prend généralement 1 à 2 minutes.</small>
                        </p>

                        <ProgressBarVisual />
                    </div>
                ) : null}

                {status === 'completed' ? (
                    <div className="fade-in card" style={{ borderColor: 'var(--color-success)' }}>
                        <div style={{ fontSize: '4rem', marginBottom: 'var(--space-md)' }}>✅</div>
                        <h2 className="section-title" style={{ color: 'var(--color-success)' }}>Document finalisé !</h2>
                        <p className="section-subtitle">
                            Votre document a été généré avec succès. Vous pouvez le retrouver dans votre espace.
                        </p>
                        <button
                            className="btn btn--primary btn--lg"
                            onClick={() => navigate('/my-documents')}
                            style={{ marginTop: 'var(--space-lg)', width: '100%' }}
                        >
                            Accéder à mes documents
                        </button>
                    </div>
                ) : null}

                {status === 'failed' || error ? (
                    <div className="fade-in card" style={{ borderColor: 'var(--color-error)' }}>
                        <div style={{ fontSize: '3rem', marginBottom: 'var(--space-md)' }}>❌</div>
                        <h2 className="section-title" style={{ color: 'var(--color-error)' }}>Erreur de génération</h2>
                        <p className="section-subtitle" style={{ color: 'var(--color-text)' }}>
                            {error || "Une erreur inattendue s'est produite."}
                        </p>
                        <button
                            className="btn btn--outline"
                            onClick={() => navigate('/documents')}
                            style={{ marginTop: 'var(--space-lg)', width: '100%' }}
                        >
                            Retourner à l'accueil
                        </button>
                    </div>
                ) : null}

            </div>
        </section>
    );
}

// Very simple visual loader specifically for the AI tracker
function ProgressBarVisual() {
    const [progress, setProgress] = useState(0);

    useEffect(() => {
        // Fake progress bar that stops at 90%
        const interval = setInterval(() => {
            setProgress(p => (p < 90 ? p + 5 : p));
        }, 1500);
        return () => clearInterval(interval);
    }, []);

    return (
        <div style={{ width: '100%', height: '8px', background: 'var(--color-border)', borderRadius: '10px', marginTop: 'var(--space-2xl)', overflow: 'hidden' }}>
            <div style={{ height: '100%', background: 'linear-gradient(90deg, var(--color-primary), var(--color-accent))', width: `${progress}%`, transition: 'width 0.5s ease' }} />
        </div>
    );
}
