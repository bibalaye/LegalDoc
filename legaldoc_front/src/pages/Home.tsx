import { Link } from 'react-router-dom';

export default function Home() {
    return (
        <>
            {/* Hero */}
            <section className="hero">
                <div className="container">
                    <div className="hero__content">
                        <div className="hero__badge fade-in">
                            ⚡ Propulsé par l'Intelligence Artificielle
                        </div>

                        <h1 className="hero__title fade-in fade-in-delay-1">
                            Vos documents juridiques <span>en quelques minutes</span>
                        </h1>

                        <p className="hero__subtitle fade-in fade-in-delay-2">
                            Générez des contrats, NDA, CGV et autres documents légaux
                            professionnels grâce à l'IA. Conformes au droit OHADA et français.
                            Prêts à signer.
                        </p>

                        <div className="hero__actions fade-in fade-in-delay-3">
                            <Link to="/documents" className="btn btn--accent btn--lg" id="hero-cta">
                                Créer un document →
                            </Link>
                            <a href="#features" className="btn btn--outline btn--lg" style={{ borderColor: 'rgba(255,255,255,0.3)', color: 'white' }}>
                                En savoir plus
                            </a>
                        </div>

                        <div className="hero__stats fade-in fade-in-delay-4">
                            <div>
                                <div className="hero__stat-number">6</div>
                                <div className="hero__stat-label">Types de documents</div>
                            </div>
                            <div>
                                <div className="hero__stat-number">4,90 €</div>
                                <div className="hero__stat-label">Prix unique</div>
                            </div>
                            <div>
                                <div className="hero__stat-number">&lt; 2 min</div>
                                <div className="hero__stat-label">Temps de génération</div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Features */}
            <section className="features" id="features">
                <div className="container">
                    <h2 className="section-title">Pourquoi LegalDoc AI ?</h2>
                    <p className="section-subtitle">
                        Plus besoin d'attendre un rendez-vous chez l'avocat pour un document standard.
                    </p>

                    <div className="features__grid">
                        <div className="card feature-card fade-in fade-in-delay-1">
                            <div className="feature-card__icon">🤖</div>
                            <h3 className="feature-card__title">IA juridique avancée</h3>
                            <p className="feature-card__desc">
                                GPT-4o et Gemini Flash analysent vos réponses et génèrent
                                un document sur mesure, juridiquement précis.
                            </p>
                        </div>

                        <div className="card feature-card fade-in fade-in-delay-2">
                            <div className="feature-card__icon">⚡</div>
                            <h3 className="feature-card__title">Prêt en 2 minutes</h3>
                            <p className="feature-card__desc">
                                Répondez à quelques questions simples, payez, et recevez
                                votre PDF professionnel prêt à signer.
                            </p>
                        </div>

                        <div className="card feature-card fade-in fade-in-delay-3">
                            <div className="feature-card__icon">🌍</div>
                            <h3 className="feature-card__title">Droit OHADA & français</h3>
                            <p className="feature-card__desc">
                                Documents conformes au droit des affaires OHADA (Afrique)
                                et au droit commercial français.
                            </p>
                        </div>

                        <div className="card feature-card fade-in fade-in-delay-4">
                            <div className="feature-card__icon">💳</div>
                            <h3 className="feature-card__title">Paiement flexible</h3>
                            <p className="feature-card__desc">
                                Carte bancaire via Stripe ou Mobile Money (Wave, Orange Money, MTN)
                                via PayDunya.
                            </p>
                        </div>

                        <div className="card feature-card fade-in fade-in-delay-1">
                            <div className="feature-card__icon">🔒</div>
                            <h3 className="feature-card__title">Sécurisé</h3>
                            <p className="feature-card__desc">
                                Vos données sont chiffrées. Le lien de téléchargement expire
                                automatiquement après 72 heures.
                            </p>
                        </div>

                        <div className="card feature-card fade-in fade-in-delay-2">
                            <div className="feature-card__icon">💰</div>
                            <h3 className="feature-card__title">Satisfait ou remboursé</h3>
                            <p className="feature-card__desc">
                                Si la génération échoue, vous êtes automatiquement remboursé.
                                Aucun risque.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            {/* CTA Final */}
            <section style={{ padding: 'var(--space-3xl) 0', textAlign: 'center', background: 'linear-gradient(135deg, #f8f6f0, #fafbfc)' }}>
                <div className="container">
                    <h2 className="section-title">Prêt à créer votre document ?</h2>
                    <p className="section-subtitle">
                        Choisissez votre type de document et laissez notre IA faire le travail.
                    </p>
                    <Link to="/documents" className="btn btn--primary btn--lg" id="cta-bottom">
                        Commencer maintenant →
                    </Link>
                </div>
            </section>

            {/* Footer */}
            <footer className="footer">
                <div className="container">
                    <p className="footer__text">
                        © 2026 LegalDoc AI — Tous droits réservés.
                        Les documents générés ne constituent pas un conseil juridique.
                    </p>
                </div>
            </footer>
        </>
    );
}
