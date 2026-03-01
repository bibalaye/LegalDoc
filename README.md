# LegalDoc AI — Générateur de Documents Juridiques

LegalDoc AI est une plateforme moderne permettant de générer des documents juridiques professionnels (contrats, NDA, CGV, etc.) en quelques secondes grâce à l'intelligence artificielle.

## ✨ Fonctionnalités
- **Assistant intelligent** : Questionnaire dynamique (wizard) adapté à chaque type de document.
- **Support Multi-Modèles** : Intégration avec OpenAI (GPT-4o), Google (Gemini), Groq et xAI (Grok).
- **PDF Premium** : Génération de documents au format "World-Class" avec ReportLab (typographie Helvetica/Times, mise en page juridique).
- **Conformité** : Support natif du droit français et du droit OHADA (Sénégal, Côte d'Ivoire, etc.).
- **Paiement** : Intégration prévue avec Stripe et PayDunya.
- **Historique** : Conservation des documents générés par session.

## 🛠️ Stack Technique

### Backend
- **Framework** : Django 6.0 + Django Rest Framework
- **Tâches Asynchrones** : Celery + Redis (pour la génération AI en arrière-plan)
- **Base de données** : SQLite (Développement) / PostgreSQL (Production)
- **Génération PDF** : ReportLab (Moteur principal)

### Frontend
- **Framework** : Vite + React 19
- **Langage** : TypeScript
- **Style** : Vanilla CSS (Design premium & Responsive)
- **Routage** : React Router 7

---

## 🚀 Installation

### 1. Prérequis
- **Python 3.10+**
- **Node.js 18+**
- **Redis server** (nécessaire pour Celery/Redis)

### 2. Configuration du Backend
```bash
cd legaldoc_backend
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_document_types
```

Créez un fichier `.env` à la racine du dossier `legaldoc_backend/` avec vos clés API :
```env
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=votre_cle_secrete
OPENAI_API_KEY=votre_cle_openai
GEMINI_API_KEY=votre_cle_gemini
GROQ_API_KEY=votre_cle_groq
AI_MODEL=gpt-4o  # Options: gpt-4o, gemini-flash, groq, grok
```

### 3. Configuration du Frontend
```bash
cd legaldoc_front
npm install
```

---

## 🚥 Exécution

Pour faire fonctionner l'application complète, vous devez lancer **trois terminaux**.

### Terminal 1 : Backend (API)
```bash
cd legaldoc_backend
python manage.py runserver
```

### Terminal 2 : Celery Worker (Génération AI)
*Assurez-vous que votre serveur Redis est lancé.*
```bash
cd legaldoc_backend
celery -A config worker --loglevel=info
```

### Terminal 3 : Frontend (UI)
```bash
cd legaldoc_front
npm run dev
```

Accédez ensuite à l'application via `http://localhost:5173` (ou le port affiché par Vite).

---

## 🏗️ Architecture du Projet
```
root/
├── legaldoc_backend/      # API Django, Modèles, Services AI, PDF
├── legaldoc_front/        # Interface React, Wizard, Tracker
├── .gitignore             # Configuration Git
└── README.md              # Documentation
```

## 📝 À propos
Développé par **Beye Tech** pour moderniser l'accès aux services juridiques en Afrique et en Europe.
