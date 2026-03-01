/**
 * Centralized API client for LegalDoc AI.
 *
 * All HTTP calls to the backend go through this module.
 * Never call fetch() directly from components.
 */

import type {
    ApiResponse,
    DocumentRequest,
    DocumentRequestStatus,
    DocumentTypeDetail,
    DocumentType,
    PaymentIntentResponse,
    PayDunyaInvoiceResponse,
} from '../types';

const API_BASE = '/api';

// --------------------------------------------------------------------------- //
// Generic fetch wrapper
// --------------------------------------------------------------------------- //

async function apiFetch<T>(
    path: string,
    options: RequestInit = {}
): Promise<T> {
    const url = `${API_BASE}${path}`;

    const res = await fetch(url, {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
        ...options,
    });

    if (!res.ok) {
        const errorBody = await res.json().catch(() => ({}));
        const error = new Error(
            errorBody?.error?.detail || `API Error: ${res.status}`
        ) as Error & { status: number; body: unknown };
        error.status = res.status;
        error.body = errorBody;
        throw error;
    }

    return res.json();
}

// --------------------------------------------------------------------------- //
// Session key management
// --------------------------------------------------------------------------- //

const SESSION_KEY_STORAGE = 'legaldoc_session_key';

export function getSessionKey(): string {
    let key = localStorage.getItem(SESSION_KEY_STORAGE);
    if (!key) {
        key = crypto.randomUUID();
        localStorage.setItem(SESSION_KEY_STORAGE, key);
    }
    return key;
}

// --------------------------------------------------------------------------- //
// Documents API
// --------------------------------------------------------------------------- //

/** GET /api/documents/types/ — List all active document types */
export async function fetchDocumentTypes(): Promise<DocumentType[]> {
    return apiFetch<DocumentType[]>('/documents/types/');
}

/** GET /api/documents/types/:slug/ — Get document type detail with schema */
export async function fetchDocumentTypeDetail(
    slug: string
): Promise<DocumentTypeDetail> {
    return apiFetch<DocumentTypeDetail>(`/documents/types/${slug}/`);
}

/** POST /api/documents/requests/ — Submit wizard answers */
export async function createDocumentRequest(
    documentTypeSlug: string,
    email: string,
    answers: Record<string, unknown>
): Promise<DocumentRequest> {
    const res = await apiFetch<ApiResponse<DocumentRequest>>(
        '/documents/requests/',
        {
            method: 'POST',
            body: JSON.stringify({
                document_type_slug: documentTypeSlug,
                email,
                session_key: getSessionKey(),
                answers,
            }),
        }
    );
    return res.data;
}

/** GET /api/documents/requests/:id/status/ — Poll request status */
export async function pollRequestStatus(
    requestId: number
): Promise<DocumentRequestStatus> {
    const res = await apiFetch<ApiResponse<DocumentRequestStatus>>(
        `/documents/requests/${requestId}/status/?session_key=${getSessionKey()}`
    );
    return res.data;
}

/** GET /api/documents/requests/mine/ — Get user's request history */
export async function fetchMyRequests(): Promise<DocumentRequest[]> {
    const res = await apiFetch<ApiResponse<DocumentRequest[]>>(
        `/documents/requests/mine/?session_key=${getSessionKey()}`
    );
    return res.data;
}

// --------------------------------------------------------------------------- //
// Payments API
// --------------------------------------------------------------------------- //

/** POST /api/payments/create-intent/ — Create Stripe PaymentIntent */
export async function createPaymentIntent(
    documentRequestId: number
): Promise<PaymentIntentResponse> {
    const res = await apiFetch<ApiResponse<PaymentIntentResponse>>(
        '/payments/create-intent/',
        {
            method: 'POST',
            body: JSON.stringify({
                document_request_id: documentRequestId,
                session_key: getSessionKey(),
            }),
        }
    );
    return res.data;
}

/** POST /api/payments/create-invoice/ — Create PayDunya invoice */
export async function createPayDunyaInvoice(
    documentRequestId: number
): Promise<PayDunyaInvoiceResponse> {
    const res = await apiFetch<ApiResponse<PayDunyaInvoiceResponse>>(
        '/payments/create-invoice/',
        {
            method: 'POST',
            body: JSON.stringify({
                document_request_id: documentRequestId,
                session_key: getSessionKey(),
            }),
        }
    );
    return res.data;
}

// --------------------------------------------------------------------------- //
// Dev & Testing Methods (Session S8/S9)
// --------------------------------------------------------------------------- //

/** POST /api/documents/requests/:id/generate/ — DEV ONLY, trigger generation */
export async function triggerTestGeneration(id: number): Promise<void> {
    await apiFetch(`/documents/requests/${id}/generate/`, {
        method: 'POST',
        body: JSON.stringify({
            session_key: getSessionKey(),
        }),
    });
}
