/**
 * TypeScript interfaces for LegalDoc AI.
 * Mirrors the backend Django models and API responses.
 */

// --------------------------------------------------------------------------- //
// Document Types
// --------------------------------------------------------------------------- //

export interface QuestionField {
    id: string;
    label: string;
    type: 'text' | 'textarea' | 'select' | 'date' | 'number' | 'boolean';
    required?: boolean;
    placeholder?: string;
    options?: string[];
    help_text?: string;
}

export interface QuestionsSchema {
    steps: {
        id: string;
        title: string;
        questions: QuestionField[];
    }[];
}

export interface DocumentType {
    id: number;
    name: string;
    slug: string;
    description: string;
    price: string;
    applicable_law: string;
    is_active: boolean;
}

export interface DocumentTypeDetail extends DocumentType {
    questions_schema: QuestionsSchema;
}

// --------------------------------------------------------------------------- //
// Document Requests
// --------------------------------------------------------------------------- //

export type RequestStatus =
    | 'draft'
    | 'pending'
    | 'paid'
    | 'generating'
    | 'completed'
    | 'failed';

export interface DocumentRequest {
    id: number;
    document_type: DocumentType;
    email: string;
    session_key: string;
    status: RequestStatus;
    answers: Record<string, unknown>;
    payment_intent_id: string;
    has_generated_document?: boolean;
    download_token?: string;
    created_at: string;
    updated_at: string;
}

export interface DocumentRequestStatus {
    id: number;
    status: RequestStatus;
    updated_at: string;
}

// --------------------------------------------------------------------------- //
// Payments
// --------------------------------------------------------------------------- //

export interface PaymentIntentResponse {
    client_secret: string;
    payment_intent_id: string;
    amount: number;
    currency: string;
}

export interface PayDunyaInvoiceResponse {
    invoice_url: string;
    token: string;
    amount: number;
    currency: string;
}

// --------------------------------------------------------------------------- //
// API Response wrapper
// --------------------------------------------------------------------------- //

export interface ApiResponse<T> {
    data: T;
    error?: Record<string, string | string[]>;
}

export interface ApiListResponse<T> {
    count: number;
    next: string | null;
    previous: string | null;
    results: T[];
}
