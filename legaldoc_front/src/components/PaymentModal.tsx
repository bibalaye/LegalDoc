import { useState } from 'react';
import {
    useStripe,
    useElements,
    PaymentElement,
} from '@stripe/react-stripe-js';

interface PaymentModalProps {
    onSuccess: () => void;
    price: string;
}

export default function PaymentModal({ onSuccess, price }: PaymentModalProps) {
    const stripe = useStripe();
    const elements = useElements();
    const [loading, setLoading] = useState(false);
    const [errorMsg, setErrorMsg] = useState('');

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!stripe || !elements) {
            return;
        }

        setLoading(true);
        setErrorMsg('');

        const { error, paymentIntent } = await stripe.confirmPayment({
            elements,
            confirmParams: {
                // Stripe requires a return_url, but since we are doing `redirect: "if_required"`,
                // it may not navigate away if it's a simple card payment. 
                // We will handle the completion logic manually without a hard redirect if possible.
                return_url: window.location.origin + '/tracker/redirect', // Placeholder
            },
            redirect: "if_required"
        });

        if (error) {
            setErrorMsg(error.message || 'Une erreur est survenue lors du paiement.');
            setLoading(false);
        } else if (paymentIntent && paymentIntent.status === 'succeeded') {
            // Payment successful!
            onSuccess();
        } else {
            setErrorMsg("Paiement non finalisé, veuillez réessayer.");
            setLoading(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="fade-in">
            <PaymentElement />

            {errorMsg && (
                <div className="form-error" style={{ marginTop: 'var(--space-md)' }}>
                    {errorMsg}
                </div>
            )}

            <button
                type="submit"
                disabled={!stripe || loading}
                className="btn btn--primary btn--lg"
                style={{ width: '100%', marginTop: 'var(--space-xl)' }}
            >
                {loading ? 'Traitement en cours...' : `Payer ${price} €`}
            </button>
        </form>
    );
}
