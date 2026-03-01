"""
Management command to seed the 6 V1 document types.

Usage:
    python manage.py seed_document_types
"""

import json

from django.core.management.base import BaseCommand

from documents.models import DocumentType


DOCUMENT_TYPES = [
    {
        "name": "Contrat de prestation de services",
        "slug": "contrat_prestation",
        "description": "Contrat professionnel entre un prestataire et un client, couvrant les obligations, la rémunération, la confidentialité et la propriété intellectuelle.",
        "applicable_law": DocumentType.LAW_BOTH,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "parties",
                    "title": "Les parties concernées",
                    "questions": [
                        {"id": "prestataire_nom", "label": "Votre nom complet ou raison sociale", "type": "text", "required": True, "placeholder": "Ex: Jean Dupont ou SARL TechAfrica"},
                        {"id": "prestataire_adresse", "label": "Votre adresse complète", "type": "text", "required": True},
                        {"id": "client_nom", "label": "Nom complet ou raison sociale du client", "type": "text", "required": True},
                        {"id": "client_adresse", "label": "Adresse du client", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "mission",
                    "title": "La mission",
                    "questions": [
                        {"id": "description_mission", "label": "Décrivez la prestation en quelques lignes", "type": "textarea", "required": True, "placeholder": "Ex: Développement d'une application web de gestion..."},
                        {"id": "duree", "label": "Durée de la mission", "type": "select", "options": ["Moins d'1 mois", "1 à 3 mois", "3 à 6 mois", "Plus de 6 mois", "Durée indéterminée"]},
                        {"id": "date_debut", "label": "Date de début", "type": "date", "required": True},
                    ],
                },
                {
                    "id": "financier",
                    "title": "Aspects financiers",
                    "questions": [
                        {"id": "montant", "label": "Montant total de la prestation (€ ou FCFA)", "type": "number", "required": True},
                        {"id": "modalite_paiement", "label": "Modalités de paiement", "type": "select", "options": ["100% à la signature", "50% à la signature, 50% à la livraison", "30% acompte, 70% à la livraison", "Mensuel", "À la livraison uniquement"]},
                        {"id": "devise", "label": "Devise", "type": "select", "options": ["EUR (€)", "FCFA (XOF)", "FCFA (XAF)", "MAD", "USD"]},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit français", "Droit OHADA", "Droit sénégalais", "Droit ivoirien", "Droit camerounais", "Droit marocain"], "required": True},
                        {"id": "confidentialite", "label": "Clause de confidentialité ?", "type": "boolean", "default": True},
                        {"id": "propriete_intellectuelle", "label": "Qui détient la propriété intellectuelle du livrable ?", "type": "select", "options": ["Le client (cession totale)", "Le prestataire (licence d'utilisation)", "Les deux parties"]},
                    ],
                },
            ]
        },
    },
    {
        "name": "Non-Disclosure Agreement (NDA)",
        "slug": "nda",
        "description": "Accord de non-divulgation pour protéger les informations confidentielles échangées entre deux parties.",
        "applicable_law": DocumentType.LAW_BOTH,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "parties",
                    "title": "Les parties",
                    "questions": [
                        {"id": "partie_divulgatrice_nom", "label": "Nom de la partie divulgatrice", "type": "text", "required": True},
                        {"id": "partie_divulgatrice_adresse", "label": "Adresse de la partie divulgatrice", "type": "text", "required": True},
                        {"id": "partie_receptrice_nom", "label": "Nom de la partie réceptrice", "type": "text", "required": True},
                        {"id": "partie_receptrice_adresse", "label": "Adresse de la partie réceptrice", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "objet",
                    "title": "Objet de la confidentialité",
                    "questions": [
                        {"id": "objet_nda", "label": "Décrivez l'objet de la confidentialité", "type": "textarea", "required": True, "placeholder": "Ex: Discussion autour d'un projet de partenariat technologique..."},
                        {"id": "type_nda", "label": "Type de NDA", "type": "select", "options": ["Unilatéral (une seule partie divulgue)", "Bilatéral (les deux parties divulguent)"], "required": True},
                    ],
                },
                {
                    "id": "duree",
                    "title": "Durée et conditions",
                    "questions": [
                        {"id": "duree_confidentialite", "label": "Durée de l'obligation de confidentialité", "type": "select", "options": ["1 an", "2 ans", "3 ans", "5 ans", "Illimitée"], "required": True},
                        {"id": "penalite", "label": "Montant de la pénalité en cas de violation (optionnel)", "type": "number", "required": False},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit français", "Droit OHADA", "Droit sénégalais", "Droit ivoirien", "Droit camerounais", "Droit marocain"], "required": True},
                    ],
                },
            ]
        },
    },
    {
        "name": "Contrat de travail freelance",
        "slug": "contrat_freelance",
        "description": "Contrat encadrant une collaboration freelance, définissant les missions, la rémunération et les conditions de travail.",
        "applicable_law": DocumentType.LAW_OHADA,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "parties",
                    "title": "Les parties",
                    "questions": [
                        {"id": "freelance_nom", "label": "Nom complet du freelance", "type": "text", "required": True},
                        {"id": "freelance_adresse", "label": "Adresse du freelance", "type": "text", "required": True},
                        {"id": "freelance_specialite", "label": "Spécialité / métier", "type": "text", "required": True, "placeholder": "Ex: Développeur web, Designer graphique..."},
                        {"id": "entreprise_nom", "label": "Nom de l'entreprise cliente", "type": "text", "required": True},
                        {"id": "entreprise_adresse", "label": "Adresse de l'entreprise", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "mission",
                    "title": "La mission",
                    "questions": [
                        {"id": "description_mission", "label": "Description de la mission", "type": "textarea", "required": True},
                        {"id": "livrables", "label": "Livrables attendus", "type": "textarea", "required": True, "placeholder": "Ex: Maquettes Figma, Code source, Documentation..."},
                        {"id": "duree", "label": "Durée de la mission", "type": "select", "options": ["Moins d'1 mois", "1 à 3 mois", "3 à 6 mois", "Plus de 6 mois"]},
                        {"id": "date_debut", "label": "Date de début", "type": "date", "required": True},
                    ],
                },
                {
                    "id": "financier",
                    "title": "Rémunération",
                    "questions": [
                        {"id": "montant", "label": "Montant de la rémunération", "type": "number", "required": True},
                        {"id": "devise", "label": "Devise", "type": "select", "options": ["EUR (€)", "FCFA (XOF)", "FCFA (XAF)", "USD"]},
                        {"id": "modalite_paiement", "label": "Modalités de paiement", "type": "select", "options": ["100% à la livraison", "50/50", "30% acompte + 70% livraison", "Mensuel"]},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit OHADA", "Droit sénégalais", "Droit ivoirien", "Droit camerounais"], "required": True},
                        {"id": "propriete_intellectuelle", "label": "Propriété intellectuelle des livrables", "type": "select", "options": ["Cession totale au client", "Licence d'utilisation", "Propriété partagée"]},
                        {"id": "non_concurrence", "label": "Clause de non-concurrence ?", "type": "boolean", "default": False},
                    ],
                },
            ]
        },
    },
    {
        "name": "Conditions Générales de Vente (CGV)",
        "slug": "cgv",
        "description": "Conditions générales de vente pour une activité e-commerce ou de services, conformes au droit de la consommation.",
        "applicable_law": DocumentType.LAW_UEMOA,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "entreprise",
                    "title": "Votre entreprise",
                    "questions": [
                        {"id": "entreprise_nom", "label": "Nom de votre entreprise", "type": "text", "required": True},
                        {"id": "entreprise_adresse", "label": "Adresse du siège social", "type": "text", "required": True},
                        {"id": "entreprise_siren", "label": "SIREN / RCCM / numéro d'immatriculation", "type": "text", "required": True},
                        {"id": "site_web", "label": "URL de votre site web (si applicable)", "type": "text", "required": False},
                    ],
                },
                {
                    "id": "activite",
                    "title": "Votre activité",
                    "questions": [
                        {"id": "type_activite", "label": "Type d'activité", "type": "select", "options": ["Vente de produits physiques", "Vente de produits numériques", "Prestation de services", "Mixte (produits + services)"], "required": True},
                        {"id": "description_activite", "label": "Décrivez votre activité en quelques lignes", "type": "textarea", "required": True},
                    ],
                },
                {
                    "id": "conditions",
                    "title": "Conditions commerciales",
                    "questions": [
                        {"id": "devise", "label": "Devise", "type": "select", "options": ["EUR (€)", "FCFA (XOF)", "FCFA (XAF)", "USD"]},
                        {"id": "moyens_paiement", "label": "Moyens de paiement acceptés", "type": "text", "required": True, "placeholder": "Ex: Carte bancaire, Wave, Orange Money, Virement..."},
                        {"id": "delai_livraison", "label": "Délai de livraison moyen", "type": "text", "required": False, "placeholder": "Ex: 3 à 5 jours ouvrés"},
                        {"id": "droit_retractation", "label": "Droit de rétractation (14 jours) ?", "type": "boolean", "default": True},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit français", "Droit OHADA / UEMOA", "Droit sénégalais", "Droit ivoirien"], "required": True},
                        {"id": "tribunal_competent", "label": "Tribunal compétent (ville)", "type": "text", "required": True, "placeholder": "Ex: Paris, Dakar, Abidjan..."},
                    ],
                },
            ]
        },
    },
    {
        "name": "Mise en demeure de paiement",
        "slug": "mise_en_demeure",
        "description": "Lettre formelle de mise en demeure exigeant le paiement d'une somme due, étape préalable à toute action judiciaire.",
        "applicable_law": DocumentType.LAW_BOTH,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "creancier",
                    "title": "Le créancier (vous)",
                    "questions": [
                        {"id": "creancier_nom", "label": "Votre nom ou raison sociale", "type": "text", "required": True},
                        {"id": "creancier_adresse", "label": "Votre adresse complète", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "debiteur",
                    "title": "Le débiteur",
                    "questions": [
                        {"id": "debiteur_nom", "label": "Nom ou raison sociale du débiteur", "type": "text", "required": True},
                        {"id": "debiteur_adresse", "label": "Adresse du débiteur", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "creance",
                    "title": "La créance",
                    "questions": [
                        {"id": "montant_du", "label": "Montant dû", "type": "number", "required": True},
                        {"id": "devise", "label": "Devise", "type": "select", "options": ["EUR (€)", "FCFA (XOF)", "FCFA (XAF)", "USD"]},
                        {"id": "objet_creance", "label": "Objet de la créance (facture, prestation, etc.)", "type": "textarea", "required": True, "placeholder": "Ex: Facture n°2024-042 du 15/01/2024 pour prestation de conseil..."},
                        {"id": "date_echeance", "label": "Date d'échéance initiale du paiement", "type": "date", "required": True},
                        {"id": "delai_reponse", "label": "Délai accordé pour le paiement", "type": "select", "options": ["8 jours", "15 jours", "30 jours"], "required": True},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit français", "Droit OHADA", "Droit sénégalais", "Droit ivoirien", "Droit camerounais"], "required": True},
                    ],
                },
            ]
        },
    },
    {
        "name": "Contrat de cession de droits d'auteur",
        "slug": "cession_droits",
        "description": "Contrat de cession ou de licence de droits d'auteur sur une œuvre (logo, texte, code, design, musique, etc.).",
        "applicable_law": DocumentType.LAW_BOTH,
        "price": "4.90",
        "questions_schema": {
            "steps": [
                {
                    "id": "parties",
                    "title": "Les parties",
                    "questions": [
                        {"id": "auteur_nom", "label": "Nom de l'auteur / créateur", "type": "text", "required": True},
                        {"id": "auteur_adresse", "label": "Adresse de l'auteur", "type": "text", "required": True},
                        {"id": "cessionnaire_nom", "label": "Nom du cessionnaire (bénéficiaire)", "type": "text", "required": True},
                        {"id": "cessionnaire_adresse", "label": "Adresse du cessionnaire", "type": "text", "required": True},
                    ],
                },
                {
                    "id": "oeuvre",
                    "title": "L'œuvre concernée",
                    "questions": [
                        {"id": "description_oeuvre", "label": "Description de l'œuvre", "type": "textarea", "required": True, "placeholder": "Ex: Logo de la marque XYZ, design réalisé en janvier 2024..."},
                        {"id": "type_oeuvre", "label": "Type d'œuvre", "type": "select", "options": ["Logo / Design graphique", "Code source / Logiciel", "Texte / Contenu rédactionnel", "Photographie", "Musique / Audio", "Vidéo", "Autre"], "required": True},
                    ],
                },
                {
                    "id": "cession",
                    "title": "Conditions de la cession",
                    "questions": [
                        {"id": "type_cession", "label": "Type de cession", "type": "select", "options": ["Cession totale (tous les droits)", "Licence exclusive", "Licence non-exclusive"], "required": True},
                        {"id": "duree_cession", "label": "Durée de la cession", "type": "select", "options": ["Durée de vie des droits d'auteur", "5 ans", "10 ans", "Autre (à préciser)"]},
                        {"id": "territoire", "label": "Territoire concerné", "type": "select", "options": ["Monde entier", "France", "Afrique", "Europe", "Autre (à préciser)"]},
                        {"id": "prix_cession", "label": "Prix de la cession", "type": "number", "required": True},
                        {"id": "devise", "label": "Devise", "type": "select", "options": ["EUR (€)", "FCFA (XOF)", "FCFA (XAF)", "USD"]},
                    ],
                },
                {
                    "id": "juridique",
                    "title": "Cadre juridique",
                    "questions": [
                        {"id": "droit_applicable", "label": "Droit applicable", "type": "select", "options": ["Droit français", "Droit OHADA", "Droit sénégalais", "Droit ivoirien", "Droit camerounais"], "required": True},
                        {"id": "droit_moral", "label": "L'auteur conserve son droit moral ?", "type": "boolean", "default": True},
                    ],
                },
            ]
        },
    },
]


class Command(BaseCommand):
    help = "Seed the 6 V1 document types into the database."

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for doc_data in DOCUMENT_TYPES:
            obj, created = DocumentType.objects.update_or_create(
                slug=doc_data["slug"],
                defaults=doc_data,
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"  ✅ Created: {obj.name}"))
            else:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f"  🔄 Updated: {obj.name}"))

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Done! {created_count} created, {updated_count} updated."
            )
        )
