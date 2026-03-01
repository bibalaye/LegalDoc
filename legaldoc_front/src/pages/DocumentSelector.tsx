import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import DocumentCard from '../components/DocumentCard';
import { fetchDocumentTypes } from '../services/api';
import type { DocumentType } from '../types';

export default function DocumentSelector() {
    const navigate = useNavigate();
    const [docTypes, setDocTypes] = useState<DocumentType[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchDocumentTypes()
            .then((types) => {
                setDocTypes(types);
                setLoading(false);
            })
            .catch((err) => {
                setError(err.message || 'Erreur de chargement');
                setLoading(false);
            });
    }, []);

    const handleSelect = (slug: string) => {
        navigate(`/wizard/${slug}`);
    };

    return (
        <section className="doc-selector">
            <div className="container">
                <h1 className="section-title fade-in">Choisissez votre document</h1>
                <p className="section-subtitle fade-in fade-in-delay-1">
                    Sélectionnez le type de document juridique que vous souhaitez générer.
                    Nos modèles IA s'adaptent à vos besoins.
                </p>

                {loading && (
                    <div className="loading">
                        <div className="spinner" />
                        <span>Chargement des documents...</span>
                    </div>
                )}

                {error && (
                    <div style={{ textAlign: 'center', color: 'var(--color-error)', padding: 'var(--space-2xl)' }}>
                        {error}
                    </div>
                )}

                {!loading && !error && (
                    <div className="doc-grid">
                        {docTypes.map((doc, i) => (
                            <div key={doc.id} className={`fade-in fade-in-delay-${(i % 4) + 1}`}>
                                <DocumentCard doc={doc} onClick={handleSelect} />
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </section>
    );
}
