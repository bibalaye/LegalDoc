import type { QuestionField } from '../types';

interface WizardStepProps {
    field: QuestionField;
    value: unknown;
    onChange: (key: string, value: unknown) => void;
}

export default function WizardStep({ field, value, onChange }: WizardStepProps) {
    const handleChange = (val: unknown) => onChange(field.id, val);

    return (
        <div className="form-group fade-in" id={`field-${field.id}`}>
            <label className="form-label" htmlFor={`input-${field.id}`}>
                {field.label}
                {field.required && <span className="required">*</span>}
            </label>

            {field.type === 'text' && (
                <input
                    id={`input-${field.id}`}
                    type="text"
                    className="form-input"
                    placeholder={field.placeholder || ''}
                    value={(value as string) || ''}
                    onChange={(e) => handleChange(e.target.value)}
                    required={field.required}
                />
            )}

            {field.type === 'textarea' && (
                <textarea
                    id={`input-${field.id}`}
                    className="form-textarea"
                    placeholder={field.placeholder || ''}
                    value={(value as string) || ''}
                    onChange={(e) => handleChange(e.target.value)}
                    required={field.required}
                    rows={4}
                />
            )}

            {field.type === 'select' && (
                <select
                    id={`input-${field.id}`}
                    className="form-select"
                    value={(value as string) || ''}
                    onChange={(e) => handleChange(e.target.value)}
                    required={field.required}
                >
                    <option value="">— Sélectionner —</option>
                    {field.options?.map((opt) => (
                        <option key={opt} value={opt}>
                            {opt}
                        </option>
                    ))}
                </select>
            )}

            {field.type === 'date' && (
                <input
                    id={`input-${field.id}`}
                    type="date"
                    className="form-input"
                    value={(value as string) || ''}
                    onChange={(e) => handleChange(e.target.value)}
                    required={field.required}
                />
            )}

            {field.type === 'number' && (
                <input
                    id={`input-${field.id}`}
                    type="number"
                    className="form-input"
                    placeholder={field.placeholder || ''}
                    value={(value as string) || ''}
                    onChange={(e) => handleChange(e.target.value)}
                    required={field.required}
                />
            )}

            {field.type === 'boolean' && (
                <div className="form-checkbox-wrapper">
                    <input
                        id={`input-${field.id}`}
                        type="checkbox"
                        className="form-checkbox"
                        checked={!!value}
                        onChange={(e) => handleChange(e.target.checked)}
                    />
                    <label htmlFor={`input-${field.id}`} style={{ cursor: 'pointer', fontSize: '0.9rem' }}>
                        {field.placeholder || 'Oui'}
                    </label>
                </div>
            )}

            {field.help_text && (
                <p className="form-help">{field.help_text}</p>
            )}
        </div>
    );
}
