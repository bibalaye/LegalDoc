"""
AI prompts for legal document generation — LegalDoc AI.

Each document type has a dedicated prompt template.
The `build_prompt()` function assembles the final prompt from:
  - SYSTEM_PROMPT_BASE (common instructions)
  - Document-specific template
  - User answers from the wizard
"""

from django.utils.translation import gettext_lazy as _

# --------------------------------------------------------------------------- #
# System prompt (common to all document types)
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT_BASE = """Tu es un juriste expert en droit des affaires, spécialisé en droit OHADA \
et droit français. Tu génères des documents juridiques professionnels, \
précis et conformes aux textes en vigueur.

RÈGLES STRICTES :
- Utilise un langage juridique professionnel mais clair
- Inclus toutes les clauses essentielles et protectrices
- Adapte les mentions légales au droit indiqué
- Format : document complet prêt à signer
- N'invente aucune donnée — utilise uniquement les informations fournies
- Structure : en-tête → préambule → articles numérotés → signatures
- Langue : français professionnel
- Ne génère PAS de markdown, seulement du texte brut structuré
"""

# --------------------------------------------------------------------------- #
# Document-specific prompts
# --------------------------------------------------------------------------- #

PROMPTS = {
    "contrat_prestation": """
{system}

Génère un CONTRAT DE PRESTATION DE SERVICES complet basé sur ces informations :

PRESTATAIRE : {prestataire_nom}, {prestataire_adresse}
CLIENT : {client_nom}, {client_adresse}
MISSION : {description_mission}
DURÉE : {duree} — Début le {date_debut}
MONTANT : {montant} {devise}
PAIEMENT : {modalite_paiement}
DROIT APPLICABLE : {droit_applicable}
CONFIDENTIALITÉ : {confidentialite}
PROPRIÉTÉ INTELLECTUELLE : {propriete_intellectuelle}

Le contrat doit inclure obligatoirement :
1. Identification complète des parties
2. Objet du contrat
3. Obligations du prestataire
4. Obligations du client
5. Conditions financières détaillées
6. Délais et pénalités de retard
7. Propriété intellectuelle
8. Confidentialité (si demandée)
9. Résiliation
10. Responsabilités et limitations
11. Règlement des litiges
12. Signatures avec date et lieu

Génère le document complet maintenant.
""",

    "nda": """
{system}

Génère un ACCORD DE NON-DIVULGATION (NDA) complet basé sur ces informations :

PARTIE DIVULGATRICE : {partie_divulgatrice_nom}, {partie_divulgatrice_adresse}
PARTIE RÉCEPTRICE : {partie_receptrice_nom}, {partie_receptrice_adresse}
OBJET : {objet_nda}
TYPE : {type_nda}
DURÉE DE CONFIDENTIALITÉ : {duree_confidentialite}
PÉNALITÉ EN CAS DE VIOLATION : {penalite}
DROIT APPLICABLE : {droit_applicable}

Le NDA doit inclure obligatoirement :
1. Identification des parties
2. Définition des informations confidentielles
3. Obligations de la partie réceptrice
4. Exclusions de la confidentialité
5. Durée de l'obligation
6. Pénalités en cas de violation
7. Restitution des documents
8. Loi applicable et juridiction
9. Signatures avec date et lieu

Génère le document complet maintenant.
""",

    "contrat_freelance": """
{system}

Génère un CONTRAT DE TRAVAIL FREELANCE complet basé sur ces informations :

FREELANCE : {freelance_nom}, {freelance_adresse}
SPÉCIALITÉ : {freelance_specialite}
ENTREPRISE CLIENTE : {entreprise_nom}, {entreprise_adresse}
MISSION : {description_mission}
LIVRABLES : {livrables}
DURÉE : {duree} — Début le {date_debut}
RÉMUNÉRATION : {montant} {devise}
MODALITÉS DE PAIEMENT : {modalite_paiement}
DROIT APPLICABLE : {droit_applicable}
PROPRIÉTÉ INTELLECTUELLE : {propriete_intellectuelle}
CLAUSE DE NON-CONCURRENCE : {non_concurrence}

Le contrat doit inclure obligatoirement :
1. Identification des parties
2. Objet du contrat et nature de la collaboration
3. Description détaillée de la mission et des livrables
4. Conditions financières (montant, échéances, facturation)
5. Indépendance du freelance (absence de lien de subordination)
6. Propriété intellectuelle des livrables
7. Confidentialité
8. Non-concurrence (si applicable)
9. Durée et résiliation
10. Responsabilités et assurances
11. Loi applicable et juridiction
12. Signatures avec date et lieu

Génère le document complet maintenant.
""",

    "cgv": """
{system}

Génère des CONDITIONS GÉNÉRALES DE VENTE (CGV) complètes basées sur ces informations :

ENTREPRISE : {entreprise_nom}, {entreprise_adresse}
IMMATRICULATION : {entreprise_siren}
SITE WEB : {site_web}
TYPE D'ACTIVITÉ : {type_activite}
DESCRIPTION : {description_activite}
DEVISE : {devise}
MOYENS DE PAIEMENT : {moyens_paiement}
DÉLAI DE LIVRAISON : {delai_livraison}
DROIT DE RÉTRACTATION : {droit_retractation}
DROIT APPLICABLE : {droit_applicable}
TRIBUNAL COMPÉTENT : {tribunal_competent}

Les CGV doivent inclure obligatoirement :
1. Préambule et définitions
2. Objet
3. Prix et modalités de paiement
4. Commandes et validation
5. Livraison (délais, frais, risques)
6. Droit de rétractation (si applicable)
7. Garanties légales
8. Responsabilité
9. Données personnelles (mention RGPD)
10. Propriété intellectuelle
11. Réclamations et médiation
12. Loi applicable et tribunal compétent
13. Date d'entrée en vigueur

Génère le document complet maintenant.
""",

    "mise_en_demeure": """
{system}

Génère une MISE EN DEMEURE DE PAIEMENT complète basée sur ces informations :

CRÉANCIER : {creancier_nom}, {creancier_adresse}
DÉBITEUR : {debiteur_nom}, {debiteur_adresse}
MONTANT DÛ : {montant_du} {devise}
OBJET DE LA CRÉANCE : {objet_creance}
DATE D'ÉCHÉANCE INITIALE : {date_echeance}
DÉLAI ACCORDÉ : {delai_reponse}
DROIT APPLICABLE : {droit_applicable}

La mise en demeure doit inclure obligatoirement :
1. En-tête formel (expéditeur, destinataire, date, objet)
2. Rappel des faits (contrat, facture, prestation)
3. Rappel de l'obligation de paiement
4. Montant exact dû avec détail
5. Mise en demeure formelle avec délai précis
6. Mention des intérêts de retard applicables
7. Mention des suites judiciaires en cas de non-paiement
8. Formule de politesse formelle
9. Signature

Génère le document complet maintenant.
""",

    "cession_droits": """
{system}

Génère un CONTRAT DE CESSION DE DROITS D'AUTEUR complet basé sur ces informations :

AUTEUR : {auteur_nom}, {auteur_adresse}
CESSIONNAIRE : {cessionnaire_nom}, {cessionnaire_adresse}
ŒUVRE : {description_oeuvre}
TYPE D'ŒUVRE : {type_oeuvre}
TYPE DE CESSION : {type_cession}
DURÉE : {duree_cession}
TERRITOIRE : {territoire}
PRIX DE CESSION : {prix_cession} {devise}
DROIT APPLICABLE : {droit_applicable}
CONSERVATION DU DROIT MORAL : {droit_moral}

Le contrat doit inclure obligatoirement :
1. Identification des parties
2. Objet de la cession
3. Description précise de l'œuvre
4. Étendue des droits cédés (reproduction, représentation, adaptation)
5. Durée de la cession
6. Territoire concerné
7. Prix et modalités de paiement
8. Garanties de l'auteur (originalité, absence de contrefaçon)
9. Droit moral de l'auteur
10. Résiliation
11. Loi applicable et juridiction
12. Signatures avec date et lieu

Génère le document complet maintenant.
""",
}


# --------------------------------------------------------------------------- #
# Prompt builder
# --------------------------------------------------------------------------- #

def build_prompt(doc_type_slug: str, answers: dict) -> str:
    """
    Build the final AI prompt for a given document type + user answers.

    Args:
        doc_type_slug: The slug of the DocumentType (e.g. "contrat_prestation")
        answers: The validated wizard answers dict

    Returns:
        The complete prompt string ready for the AI model.

    Raises:
        ValueError: If the document type slug is not found in PROMPTS.
    """
    template = PROMPTS.get(doc_type_slug)
    if template is None:
        raise ValueError(
            f"No prompt template found for document type '{doc_type_slug}'. "
            f"Available types: {', '.join(PROMPTS.keys())}"
        )

    # Convert booleans to human-readable French
    formatted_answers = {}
    for key, value in answers.items():
        if isinstance(value, bool):
            formatted_answers[key] = "Oui" if value else "Non"
        elif value is None or value == "":
            formatted_answers[key] = "Non spécifié"
        else:
            formatted_answers[key] = str(value)

    try:
        return template.format(system=SYSTEM_PROMPT_BASE, **formatted_answers)
    except KeyError as e:
        # Missing answer key — fill with placeholder
        missing_key = str(e).strip("'")
        formatted_answers[missing_key] = "Non spécifié"
        return template.format(system=SYSTEM_PROMPT_BASE, **formatted_answers)
