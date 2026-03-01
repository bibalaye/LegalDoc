"""
PDF generator for LegalDoc AI.

Uses WeasyPrint to convert HTML → PDF.
The HTML is rendered from Django templates with the AI-generated content.
"""

import re
import logging
from io import BytesIO
import xml.sax.saxutils as saxutils
from django.utils import timezone

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Cleans text from problematic Unicode characters that cause 'squares' (■) in PDF.
    - Replaces non-breaking spaces/hyphens with standard ones.
    - Normalizes typographic quotes and dashes.
    """
    if not text:
        return ""
    
    replacements = {
        "\u00a0": " ",    # Non-breaking space
        "\u202f": " ",    # Narrow non-breaking space
        "\u2011": "-",    # Non-breaking hyphen
        "\u2013": "-",    # En dash
        "\u2014": "-",    # Em dash
        "\u2018": "'",    # Left single quote
        "\u2019": "'",    # Right single quote
        "\u201c": '"',    # Left double quote
        "\u201d": '"',    # Right double quote
        "\u2022": "-",    # Bullet point -> dash is safer for Times-Roman if bullet is missing
        "\xad": "",       # Soft hyphen
        "\u200b": "",     # Zero width space
        "■": "",          # Common square symbols
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    
    return text.strip()

def generate_pdf(
    ai_content: str,
    doc_type_name: str,
    reference: str,
    doc_type_slug: str = "",
) -> bytes:
    """
    Generate an ultra-professional legal PDF (World-Class Level).
    - Horizontal Parties Layout
    - Title Deduplication
    - Premium Typography (Helvetica Headings, Times Body)
    - Full Unicode cleaning
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle, KeepTogether
    from reportlab.lib.units import cm
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
    from reportlab.lib import colors

    buffer = BytesIO()
    
    # 1. Page Template
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4,
        leftMargin=2.5*cm,
        rightMargin=2.5*cm,
        topMargin=2.5*cm,
        bottomMargin=2.5*cm
    )
    
    styles = getSampleStyleSheet()
    
    # --- Ultra-Premium Styles ---
    # We will use Helvetica for headers (modern look) and Times for body (classic readability)
    
    title_style = ParagraphStyle(
        'LegalTitle',
        parent=styles['Heading1'],
        fontSize=18,
        fontName='Helvetica-Bold',
        spaceAfter=15,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#112233'),
        textTransform='uppercase',
        leading=22
    )

    info_style = ParagraphStyle(
        'LegalInfo',
        parent=styles['BodyText'],
        fontSize=9,
        fontName='Helvetica',
        textColor=colors.HexColor('#666666'),
        alignment=TA_RIGHT
    )
    
    header_style = ParagraphStyle(
        'LegalHeader',
        parent=styles['Heading2'],
        fontSize=13,
        fontName='Helvetica-Bold',
        spaceBefore=20,
        spaceAfter=12,
        textColor=colors.HexColor('#112233'),
        textTransform='uppercase',
        leading=16
    )
    
    article_style = ParagraphStyle(
        'LegalArticle',
        parent=styles['Heading3'],
        fontSize=12,
        fontName='Helvetica-Bold',
        spaceBefore=18,
        spaceAfter=12,
        backColor=colors.HexColor('#f4f5f7'),
        borderPadding=(6, 10, 6, 10),
        leading=16,
        textColor=colors.HexColor('#112233')
    )
    
    body_style = ParagraphStyle(
        'LegalBody',
        parent=styles['BodyText'],
        fontSize=11.5,
        fontName='Times-Roman',
        leading=18,          
        alignment=TA_JUSTIFY, 
        spaceAfter=10,
        textColor=colors.HexColor('#1a1a1a')
    )

    party_box_style = ParagraphStyle(
        'PartyBox',
        parent=body_style,
        fontSize=10.5,
        leading=15,
        alignment=TA_LEFT,
        spaceAfter=4
    )

    sig_title_style = ParagraphStyle(
        'SigTitle',
        parent=styles['BodyText'],
        fontSize=11,
        fontName='Helvetica-Bold',
        spaceAfter=5
    )

    story = []
    
    # --- Parsing Content ---
    raw_lines = ai_content.split('\n')
    cleaned_lines = [clean_text(line) for line in raw_lines]
    
    # Extract Title (avoid redundancy)
    main_title = doc_type_name.upper()
    for i in range(min(10, len(cleaned_lines))):
        line = cleaned_lines[i]
        if line.startswith('###') or (line.isupper() and 5 < len(line) < 100):
            main_title = line.lstrip('#').strip()
            cleaned_lines[i] = "" # remove from body
            break
            
    # Detect Signatures block at the end
    sig_start_idx = len(cleaned_lines)
    sig_keywords = [
        "fait à", "signé à", "signatures", "le prestataire", "le client", "le vendeur", "l'acheteur",
        "le divulgateur", "le bénéficiaire", "l'auteur", "le cessionnaire", "l'employeur", "le salarié",
        "le bailleur", "le preneur", "la partie", "pour le", "pour la"
    ]
    for i, line in enumerate(cleaned_lines):
        txt = line.strip().lower()
        if not txt: continue
        if i > len(cleaned_lines) * 0.7:
            if any(k in txt for k in sig_keywords):
                sig_start_idx = i
                break
                
    main_lines = cleaned_lines[:sig_start_idx]

    # Detect Parties block at the beginning
    parties_start = -1
    parties_end = -1
    for i in range(min(30, len(main_lines))):
        txt = main_lines[i].lower()
        if "entre les soussignés" in txt or "entre :" in txt or "entre les parties" in txt:
            parties_start = i
            break
            
    if parties_start != -1:
        for i in range(parties_start + 1, len(main_lines)):
            txt = main_lines[i].lower()
            if any(k in txt for k in ["il a été convenu", "préambule", "article 1", "ceci exposé", "étant préalablement exposé", "--"]):
                parties_end = i
                break

    # --- Build Document ---
    
    # Ribbon / Ref Header
    ref_text = f"RÉF: {reference} | DATE: {timezone.now().strftime('%d/%m/%Y')}"
    story.append(Paragraph(saxutils.escape(ref_text), info_style))
    story.append(Spacer(1, 20))
    
    # Title
    story.append(Paragraph(saxutils.escape(main_title), title_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#112233'), spaceAfter=25))

    # Process Body
    i = 0
    while i < len(main_lines):
        # If we are at the parties block, render it as a side-by-side table
        if i == parties_start and parties_end != -1:
            story.append(Paragraph(saxutils.escape(main_lines[i]), body_style))
            
            p_lines = [l.strip() for l in main_lines[parties_start+1:parties_end] if l.strip()]
            
            # Smart split
            split_idx = len(p_lines) // 2
            for j, p_line in enumerate(p_lines):
                if j > 0 and (p_line == "ET" or "D'UNE PART" in p_lines[j-1].upper() or (p_line.isupper() and j > 1)):
                    split_idx = j
                    if p_line == "ET":
                        p_lines[j] = ""
                    break
                    
            p1_lines = [l for l in p_lines[:split_idx] if l]
            p2_lines = [l for l in p_lines[split_idx:] if l]
            
            # Format boxes
            def render_party_box(lines):
                box = []
                for idx, l in enumerate(lines):
                    l_safe = saxutils.escape(l)
                    l_safe = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', l_safe)
                    if idx == 0 or l.isupper():
                        box.append(Paragraph(f"<b>{l_safe}</b>", party_box_style))
                    else:
                        box.append(Paragraph(l_safe, party_box_style))
                return box
                
            col_w = (A4[0] - 5*cm - 1*cm) / 2 # A4 width - margins - gap
            
            parties_table = Table(
                [[render_party_box(p1_lines), render_party_box(p2_lines)]], 
                colWidths=[col_w, col_w]
            )
            parties_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#fafafa')),
                ('BOX', (0,0), (0,0), 0.5, colors.HexColor('#d0d0d0')),
                ('BOX', (1,0), (1,0), 0.5, colors.HexColor('#d0d0d0')),
                ('PADDING', (0,0), (-1,-1), 12),
            ]))
            
            story.append(Spacer(1, 10))
            story.append(parties_table)
            story.append(Spacer(1, 15))
            
            i = parties_end
            continue
            
        text = main_lines[i]
        i += 1
        
        if not text:
            story.append(Spacer(1, 4))
            continue
            
        text = saxutils.escape(text)
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        
        if text.startswith('--'):
            story.append(Spacer(1, 8))
            story.append(HRFlowable(width="20%", thickness=0.5, color=colors.HexColor('#aaaaaa'), align='CENTER', spaceAfter=15))
        elif text.startswith('###') or (text.isupper() and 3 < len(text) < 60):
            story.append(Paragraph(text.lstrip('#').strip(), header_style))
        elif text.lower().startswith('article'):
            story.append(Paragraph(text, article_style))
        else:
            story.append(Paragraph(text, body_style))

    # --- Signature Section ---
    story.append(Spacer(1, 40))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#112233'), spaceAfter=20))
    
    place_line = "Fait à ........................................, le ........................................"
    for line in cleaned_lines[sig_start_idx:]:
        low = line.lower()
        if "fait à" in low or ("le " in low and any(c in line for c in "_.")):
            place_line = saxutils.escape(line)
            break
            
    story.append(Paragraph(place_line, body_style))
    story.append(Spacer(1, 20))
    
    doc_slug = doc_type_slug.lower() if doc_type_slug else ""
    if "nda" in doc_slug or "confidential" in doc_slug:
        role_1, role_2 = "LA PARTIE DIVULGATRICE", "LA PARTIE RÉCEPTRICE"
    elif "cession" in doc_slug or "droit" in doc_slug:
        role_1, role_2 = "L'AUTEUR (CÉDANT)", "LE CESSIONNAIRE"
    elif "travail" in doc_slug or "cdd" in doc_slug or "cdi" in doc_slug:
        role_1, role_2 = "L'EMPLOYEUR", "LE SALARIÉ"
    elif "vente" in doc_slug or "achat" in doc_slug:
        role_1, role_2 = "LE VENDEUR", "L'ACHETEUR"
    elif "bail" in doc_slug or "location" in doc_slug:
        role_1, role_2 = "LE BAILLEUR", "LE PRENEUR"
    else:
        role_1, role_2 = "LE PRESTATAIRE", "LE CLIENT"

    sig_data = [
        [Paragraph(f"<b>{role_1}</b>", sig_title_style), Paragraph(f"<b>{role_2}</b>", sig_title_style)],
        [Spacer(1, 45), Spacer(1, 45)], 
        [Paragraph("Nom / Qualité : ....................................", body_style), 
         Paragraph("Nom / Qualité : ....................................", body_style)],
        [Paragraph("<i>(Signature précédée de \"Lu et Approuvé\")</i>", info_style), 
         Paragraph("<i>(Signature précédée de \"Lu et Approuvé\")</i>", info_style)]
    ]
    
    col_w = (A4[0] - 5*cm) / 2
    sig_table = Table(sig_data, colWidths=[col_w, col_w])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 15),
    ]))
    
    # Use KeepTogether so signatures don't split across pages
    story.append(KeepTogether(sig_table))

    # --- Footer ---
    def premium_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#888888'))
        footer_text = f"Réf: {reference} | Page {doc.page}"
        canvas.drawCentredString(A4[0]/2.0, 1.5*cm, footer_text)
        canvas.restoreState()

    doc.build(story, onFirstPage=premium_footer, onLaterPages=premium_footer)
    
    pdf_bytes = buffer.getvalue()
    buffer.close()

    logger.info("World-Class Legal PDF generated — %d bytes, ref=%s", len(pdf_bytes), reference)
    return pdf_bytes
