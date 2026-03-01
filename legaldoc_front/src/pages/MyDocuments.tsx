import { useEffect, useState } from 'react';
import { fetchMyRequests } from '../services/api';
import type { DocumentRequest } from '../types';

export default function MyDocuments() {
    const [requests, setRequests] = useState<DocumentRequest[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchMyRequests()
            .then((data) => {
                setRequests(data);
                setLoading(false);
            })
            .catch((err) => {
                setError(err.message || "Impossible de charger l'historique.");
                setLoading(false);
            });
    }, []);

    const getStatusBadge = (status: DocumentRequest['status']) => {
        switch (status) {
            case 'completed':
                return <span style={{ color: 'var(--color-success)', fontWeight: 'bold' }}>✅ Terminé</span>;
            case 'failed':
                return <span style={{ color: 'var(--color-error)', fontWeight: 'bold' }}>❌ Échec (Remboursé)</span>;
            case 'generating':
                return <span style={{ color: 'var(--color-accent)', fontWeight: 'bold' }}>⚡ En cours de génération</span>;
            case 'paid':
                return <span style={{ color: 'var(--color-primary-light)', fontWeight: 'bold' }}>⏳ Payé, en attente</span>;
            default:
                return <span style={{ color: 'var(--color-text-muted)' }}>🕒 Brouillon / En attente de paiement</span>;
        }
    };

    const handleDownload = (token?: string) => {
        if (!token) {
            alert("Le jeton de téléchargement est manquant. Veuillez contacter le support.");
            return;
        }

        const downloadUrl = `/api/documents/download/${token}/`;
        window.open(downloadUrl, '_blank');
    };

    return (
        <section className="doc-selector" style={{ minHeight: '80vh' }}>
            <div className="container">
                <h1 className="section-title fade-in">Mes documents</h1>
                <p className="section-subtitle fade-in fade-in-delay-1">
                    L'historique des documents liés à cette session de navigation.
                </p>

                {loading && (
                    <div className="loading" style={{ marginTop: 'var(--space-2xl)' }}>
                        <div className="spinner" />
                        <span>Chargement...</span>
                    </div>
                )}

                {error && (
                    <div className="form-error" style={{ textAlign: 'center', marginTop: 'var(--space-xl)' }}>
                        {error}
                    </div>
                )}

                {!loading && !error && requests.length === 0 && (
                    <div className="card fade-in" style={{ textAlign: 'center', padding: 'var(--space-3xl)' }}>
                        <div style={{ fontSize: '3rem', marginBottom: 'var(--space-md)' }}>📭</div>
                        <h3>Aucun document</h3>
                        <p style={{ color: 'var(--color-text-muted)', marginTop: 'var(--space-sm)' }}>
                            Vous n'avez pas encore généré de document sur cet appareil.
                        </p>
                        <a href="/documents" className="btn btn--primary" style={{ marginTop: 'var(--space-lg)' }}>
                            Créer un document
                        </a>
                    </div>
                )}

                {!loading && requests.length > 0 && (
                    <div style={{ display: 'grid', gap: 'var(--space-lg)', marginTop: 'var(--space-2xl)' }}>
                        {requests.map((req, i) => (
                            <div key={req.id} className={`card fade-in fade-in-delay-${(i % 4) + 1}`} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap' }}>
                                <div>
                                    <h3 style={{ color: 'var(--color-primary-dark)' }}>{req.document_type.name}</h3>
                                    <div style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)', marginTop: 'var(--space-xs)' }}>
                                        Demande n°{req.id} — Date : {new Date(req.created_at).toLocaleDateString()}
                                    </div>
                                </div>

                                <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-xl)' }}>
                                    <div>{getStatusBadge(req.status)}</div>

                                    {req.status === 'completed' && (
                                        <button className="btn btn--outline btn--sm" onClick={() => handleDownload(req.download_token)}>
                                            📄 Télécharger
                                        </button>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>
                )}

            </div>
        </section>
    );
}
