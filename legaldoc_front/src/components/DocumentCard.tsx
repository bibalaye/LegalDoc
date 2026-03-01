import type { DocumentType } from '../types';

const DOC_ICONS: Record<string, string> = {
    contrat_prestation: '📄',
    nda: '🔒',
    contrat_freelance: '💼',
    cgv: '📋',
    mise_en_demeure: '⚖️',
    cession_droits: '©️',
};

interface DocumentCardProps {
    doc: DocumentType;
    onClick: (slug: string) => void;
}

export default function DocumentCard({ doc, onClick }: DocumentCardProps) {
    return (
        <div
            className="card doc-card"
            onClick={() => onClick(doc.slug)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => e.key === 'Enter' && onClick(doc.slug)}
            id={`doc-card-${doc.slug}`}
        >
            <div className="doc-card__header">
                <div className="doc-card__icon">
                    {DOC_ICONS[doc.slug] || '📄'}
                </div>
                <div>
                    <div className="doc-card__name">{doc.name}</div>
                    <div className="doc-card__law">{doc.applicable_law}</div>
                </div>
            </div>

            <p className="doc-card__desc">{doc.description}</p>

            <div className="doc-card__footer">
                <span className="doc-card__price">{doc.price} €</span>
                <span className="doc-card__cta">
                    Créer →
                </span>
            </div>
        </div>
    );
}
