import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import ProgressBar from '../components/ProgressBar';
import WizardStep from '../components/WizardStep';
import { fetchDocumentTypeDetail, createDocumentRequest } from '../services/api';
import type { DocumentTypeDetail } from '../types';

export default function Wizard() {
    const { slug } = useParams<{ slug: string }>();
    const navigate = useNavigate();

    const [docType, setDocType] = useState<DocumentTypeDetail | null>(null);
    const [currentStep, setCurrentStep] = useState(0);
    const [answers, setAnswers] = useState<Record<string, unknown>>({});
    const [email, setEmail] = useState('');
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState('');

    // Load document type schema
    useEffect(() => {
        if (!slug) return;
        fetchDocumentTypeDetail(slug)
            .then((data) => {
                setDocType(data);
                setLoading(false);
            })
            .catch((err) => {
                setError(err.message || 'Document type introuvable');
                setLoading(false);
            });
    }, [slug]);

    if (loading) {
        return (
            <div className="loading" style={{ minHeight: '60vh' }}>
                <div className="spinner" />
                <span>Chargement du formulaire...</span>
            </div>
        );
    }

    if (error || !docType) {
        return (
            <div className="wizard">
                <div style={{ textAlign: 'center', color: 'var(--color-error)', padding: 'var(--space-3xl)' }}>
                    <h2>Erreur</h2>
                    <p>{error || 'Type de document introuvable.'}</p>
                    <button className="btn btn--primary" onClick={() => navigate('/documents')} style={{ marginTop: 'var(--space-xl)' }}>
                        ← Retour aux documents
                    </button>
                </div>
            </div>
        );
    }

    const steps = docType.questions_schema.steps;
    const totalSteps = steps.length + 1; // +1 for the final email step
    const isEmailStep = currentStep === steps.length;
    const currentFields = isEmailStep ? [] : (steps[currentStep]?.questions || []);
    const stepTitles = [...steps.map((s) => s.title), "Vos coordonnées"];

    const handleAnswer = (key: string, value: unknown) => {
        setAnswers((prev) => ({ ...prev, [key]: value }));
    };

    const canProceed = () => {
        if (isEmailStep) {
            return !!email && email.includes('@');
        }
        const requiredFields = currentFields.filter((f) => f.required);
        return requiredFields.every((f) => {
            const val = answers[f.id];
            if (val === undefined || val === null || val === '') return false;
            return true;
        });
    };

    const handleNext = () => {
        if (currentStep < totalSteps - 1) {
            setCurrentStep((s) => s + 1);
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    };

    const handleBack = () => {
        if (currentStep > 0) {
            setCurrentStep((s) => s - 1);
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    };

    const handleSubmit = async () => {
        if (!email || !email.includes('@')) {
            setError('Veuillez entrer une adresse email valide.');
            return;
        }

        setSubmitting(true);
        setError('');

        try {
            const request = await createDocumentRequest(
                docType.slug,
                email,
                answers
            );

            // Navigate to a confirmation/payment page (Session S8/S9)
            navigate(`/confirmation/${request.id}`, { state: { request, docType } });
        } catch (err: unknown) {
            const errorMsg = err instanceof Error ? err.message : 'Erreur lors de la soumission';
            setError(errorMsg);
            setSubmitting(false);
        }
    };

    return (
        <div className="wizard">
            {/* Header */}
            <div className="wizard__header">
                <div className="wizard__type-badge">
                    📄 {docType.name}
                </div>
                <h1 className="wizard__step-title">
                    {stepTitles[currentStep]}
                </h1>
            </div>

            {/* Progress */}
            <ProgressBar
                currentStep={currentStep}
                totalSteps={totalSteps}
                stepTitles={stepTitles}
            />

            {/* Fields */}
            <div>
                {currentFields.map((field) => (
                    <WizardStep
                        key={field.id}
                        field={field}
                        value={answers[field.id]}
                        onChange={handleAnswer}
                    />
                ))}
            </div>

            {/* Email on last step */}
            {isEmailStep && (
                <div className="form-group fade-in">
                    <label className="form-label" htmlFor="input-email">
                        Votre adresse email <span className="required">*</span>
                    </label>
                    <input
                        id="input-email"
                        type="email"
                        className="form-input"
                        placeholder="votre@email.com"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                    <p className="form-help">
                        Nous vous enverrons le lien de téléchargement à cette adresse.
                    </p>
                </div>
            )}

            {/* Error */}
            {error && (
                <div className="form-error" style={{ textAlign: 'center', marginBottom: 'var(--space-md)' }}>
                    {error}
                </div>
            )}

            {/* Actions */}
            <div className="wizard__actions">
                <button
                    className="btn btn--outline"
                    onClick={currentStep === 0 ? () => navigate('/documents') : handleBack}
                >
                    {currentStep === 0 ? '← Documents' : '← Précédent'}
                </button>

                {isEmailStep ? (
                    <button
                        className="btn btn--accent btn--lg"
                        onClick={handleSubmit}
                        disabled={!canProceed() || submitting}
                    >
                        {submitting ? 'Envoi en cours...' : `Générer — ${docType.price} €`}
                    </button>
                ) : (
                    <button
                        className="btn btn--primary"
                        onClick={handleNext}
                        disabled={!canProceed()}
                    >
                        Suivant →
                    </button>
                )}
            </div>
        </div>
    );
}
