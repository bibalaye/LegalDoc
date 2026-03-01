interface ProgressBarProps {
    currentStep: number;
    totalSteps: number;
    stepTitles: string[];
}

export default function ProgressBar({
    currentStep,
    totalSteps,
    stepTitles,
}: ProgressBarProps) {
    return (
        <div>
            <div className="progress" role="progressbar" aria-valuenow={currentStep + 1} aria-valuemin={1} aria-valuemax={totalSteps}>
                {Array.from({ length: totalSteps }, (_, i) => (
                    <div
                        key={i}
                        className={`progress__step ${i < currentStep
                                ? 'progress__step--completed'
                                : i === currentStep
                                    ? 'progress__step--active'
                                    : ''
                            }`}
                    />
                ))}
            </div>
            <div className="progress__label">
                Étape {currentStep + 1} sur {totalSteps} — {stepTitles[currentStep]}
            </div>
        </div>
    );
}
