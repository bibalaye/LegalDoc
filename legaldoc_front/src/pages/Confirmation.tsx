import { useState, useEffect } from 'react';
import { useLocation, useNavigate, useParams } from 'react-router-dom';
import { loadStripe } from '@stripe/stripe-js';
import { Elements } from '@stripe/react-stripe-js';
import PaymentModal from '../components/PaymentModal';
import { createPaymentIntent, createPayDunyaInvoice, triggerTestGeneration } from '../services/api';
import type { DocumentRequest, DocumentTypeDetail } from '../types';

// Replace with the actual test/live publishable key (could be moved to .env in future)
const stripePromise = loadStripe('pk_test_placeholder_from_env');

export default function Confirmation() {
    const navigate = useNavigate();
    const location = useLocation();
    const [method, setMethod] = useState<'stripe' | 'paydunya' | null>(null);

    // Stripe state
    const [clientSecret, setClientSecret] = useState('');
    const [stripeLoading, setStripeLoading] = useState(false);
    const [payDunyaLoading, setPayDunyaLoading] = useState(false);
    const [error, setError] = useState('');

    // Fallback to reload state if user refreshes the page
    const request = location.state?.request as DocumentRequest | undefined;
    const docType = location.state?.docType as DocumentTypeDetail | undefined;

    useEffect(() => {
        // Basic protection against direct URL access without state
        if (!request || !docType) {
            navigate('/documents');
        }
    }, [request, docType, navigate]);

    if (!request || !docType) return null;

    const handleSelectStripe = async () => {
        setMethod('stripe');
        setError('');

        // Only create intent if we don't have one loaded
        if (!clientSecret) {
            setStripeLoading(true);
            try {
                const intent = await createPaymentIntent(request.id);
                setClientSecret(intent.client_secret);
                setStripeLoading(false);
            } catch (err: unknown) {
                setError(err instanceof Error ? err.message : 'Erreur Stripe');
                setStripeLoading(false);
                setMethod(null);
            }
        }
    };

    const handleSelectPayDunya = async () => {
        setMethod('paydunya');
        setError('');
        setPayDunyaLoading(true);

        try {
            const invoice = await createPayDunyaInvoice(request.id);
            // HARD Redirect to PayDunya page
            window.location.href = invoice.invoice_url;
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : 'Erreur PayDunya');
            setPayDunyaLoading(false);
            setMethod(null);
        }
    };

    const handleStripeSuccess = () => {
        // The payment is complete and verified by Stripe. 
        // The backend webhook is already running the Celery Task!
        navigate(`/tracker/${request.id}`);
    };

    const handleDevBypass = async () => {
        setMethod('stripe'); // just as a visual flag
        setError('');
        setStripeLoading(true);

        try {
            // Trigger generation directly using our Dev endpoint
            await triggerTestGeneration(request.id);
            navigate(`/tracker/${request.id}`);
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : 'Erreur Bypass DEV');
            setStripeLoading(false);
            setMethod(null);
        }
    };

    return (
        <section className="doc-selector" style={{ minHeight: '80vh' }}>
            <div className="container" style={{ maxWidth: '800px' }}>
                <h1 className="section-title fade-in">Confirmation de commande</h1>
                <p className="section-subtitle fade-in fade-in-delay-1">
                    Votre document est prêt à être rédigé par notre IA juridique.
                </p>

                <div className="card fade-in fade-in-delay-2" style={{ marginBottom: 'var(--space-2xl)' }}>
                    <h3 style={{ marginBottom: 'var(--space-md)', color: 'var(--color-primary-dark)' }}>
                        Récapitulatif
                    </h3>
                    <ul style={{ listStyle: 'none', marginBottom: 'var(--space-md)' }}>
                        <li style={{ padding: 'var(--space-sm) 0', borderBottom: '1px solid var(--color-border)', display: 'flex', justifyContent: 'space-between' }}>
                            <span>Document</span>
                            <strong>{docType.name}</strong>
                        </li>
                        <li style={{ padding: 'var(--space-sm) 0', borderBottom: '1px solid var(--color-border)', display: 'flex', justifyContent: 'space-between' }}>
                            <span>Adresse email</span>
                            <strong>{request.email}</strong>
                        </li>
                        <li style={{ padding: 'var(--space-sm) 0', display: 'flex', justifyContent: 'space-between', fontSize: '1.2rem' }}>
                            <span>Total à régler</span>
                            <strong style={{ color: 'var(--color-accent-dark)' }}>{docType.price} €</strong>
                        </li>
                    </ul>
                </div>

                {error && (
                    <div className="form-error" style={{ textAlign: 'center', marginBottom: 'var(--space-xl)', fontSize: '1rem' }}>
                        {error}
                    </div>
                )}

                {/* Payment Methods */}
                {!method && (
                    <div className="fade-in fade-in-delay-3">
                        <h3 style={{ marginBottom: 'var(--space-md)', textAlign: 'center' }}>
                            Choisissez votre moyen de paiement
                        </h3>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--space-lg)' }}>

                            <div
                                className="card"
                                style={{ cursor: 'pointer', textAlign: 'center', border: '2px solid transparent' }}
                                onClick={handleSelectStripe}
                            >
                                <div style={{ fontSize: '2rem', marginBottom: 'var(--space-md)' }}>💳</div>
                                <h4>Carte Bancaire</h4>
                                <p className="form-help">Paiement sécurisé via Stripe</p>
                            </div>

                            <div
                                className="card"
                                style={{ cursor: 'pointer', textAlign: 'center', border: '2px solid transparent' }}
                                onClick={handleSelectPayDunya}
                            >
                                <div style={{ fontSize: '2rem', marginBottom: 'var(--space-md)' }}>📱</div>
                                <h4>Mobile Money</h4>
                                <p className="form-help">Wave, Orange Money, Free...</p>
                            </div>

                        </div>

                        {/* DEV BYPASS BUTTON */}
                        <div style={{ marginTop: 'var(--space-xl)', textAlign: 'center' }}>
                            <button
                                className="btn btn--outline"
                                style={{ fontSize: '0.8rem', background: 'var(--color-bg-alt)' }}
                                onClick={handleDevBypass}
                            >
                                [DEV] - Simuler un paiement réussi et générer
                            </button>
                        </div>
                    </div>
                )}

                {/* Loading Spinner for PayDunya Redirection */}
                {method === 'paydunya' && payDunyaLoading && (
                    <div className="loading fade-in">
                        <div className="spinner" />
                        <span>Redirection vers PayDunya...</span>
                    </div>
                )}

                {/* Stripe Elements */}
                {method === 'stripe' && (
                    <div className="card fade-in" style={{ marginTop: 'var(--space-xl)' }}>
                        {stripeLoading ? (
                            <div className="loading">
                                <div className="spinner" />
                                <span>Initialisation sécurisée...</span>
                            </div>
                        ) : (
                            clientSecret && (
                                <Elements stripe={stripePromise} options={{ clientSecret }}>
                                    <PaymentModal
                                        price={docType.price}
                                        onSuccess={handleStripeSuccess}
                                    />
                                </Elements>
                            )
                        )}

                        <button
                            className="btn btn--outline"
                            style={{ marginTop: 'var(--space-lg)', width: '100%', borderColor: 'transparent' }}
                            onClick={() => { setMethod(null); setClientSecret(''); }}
                        >
                            ← Changer de méthode
                        </button>
                    </div>
                )}

            </div>
        </section>
    );
}
