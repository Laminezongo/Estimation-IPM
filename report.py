# report.py
# ------------------------------------------------------------
# Génération d'un rapport Word pour l'application IPM
# ------------------------------------------------------------

import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from datetime import datetime

REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

LOGO_PATH = "logo.PNG"  # logo placé dans le même dossier que app.py et report.py

def generate_docx_report(
    id_enquete: str,
    horodatage: str,
    env_inputs: dict,
    insects: list,
    retained: dict,
    ipm_days: float,
    ipm_hours: float,
    add_pred: float,
    add_bounds: float,  # float unique
    r2_global: float
) -> str:
    doc = Document()

    # --- Ajouter le logo dans l'en-tête ---
    section = doc.sections[0]
    header = section.header
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    if os.path.exists(LOGO_PATH):
        run = paragraph.add_run()
        run.add_picture(LOGO_PATH, width=Inches(1.8))
    else:
        paragraph.add_run("(Logo non trouvé)")

    # --- Titre principal ---
    title = doc.add_heading(f"Rapport d'estimation IPM - Enquête {id_enquete}", 0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    doc.add_paragraph(f"Horodatage : {horodatage}")

    # Variables environnementales
    doc.add_heading("1) Variables environnementales et informations supplémentaires", level=1)
    table_env = doc.add_table(rows=1, cols=2)
    table_env.style = "Light List"
    hdr_cells = table_env.rows[0].cells
    hdr_cells[0].text = "Variable"
    hdr_cells[1].text = "Valeur"
    for key, val in env_inputs.items():
        row_cells = table_env.add_row().cells
        row_cells[0].text = key
        row_cells[1].text = str(val)

    # Insectes observés
    doc.add_heading("2) Insectes observés", level=1)
    table_insect = doc.add_table(rows=1, cols=3)
    table_insect.style = "Light List"
    hdr_cells = table_insect.rows[0].cells
    hdr_cells[0].text = "Espèce"
    hdr_cells[1].text = "Stade"
    hdr_cells[2].text = "Retenu pour prédiction"
    for ins in insects:
        row_cells = table_insect.add_row().cells
        row_cells[0].text = ins["espece"]
        row_cells[1].text = ins["stade"]
        row_cells[2].text = "Oui" if (ins["espece"] == retained["espece"] and ins["stade"] == retained["stade"]) else "Non"

    # Estimation IPM
    doc.add_heading("3) Estimation IPM", level=1)
    doc.add_paragraph(f"Insecte retenu : {retained['espece']} ({retained['stade']})")
    doc.add_paragraph(f"IPM estimé : {ipm_days:.2f} jours ≈ {ipm_hours:.0f} heures")
    doc.add_paragraph(f"ADD prévisionnelle : {add_pred:.2f} °C.jours")
    doc.add_paragraph(f"ADD biologique : {add_bounds:.2f} °C.jours")
    doc.add_paragraph(f"Score global du modèle (R²) : {r2_global:.2f}")

    # Informations supplémentaires sur le corps
    doc.add_heading("4) Informations supplémentaires sur le corps", level=1)
    doc.add_paragraph(f"Sexe : {env_inputs.get('Sexe', 'N/A')}")
    doc.add_paragraph(f"Zone de découverte : {env_inputs.get('Zone', 'N/A')}")
    doc.add_paragraph(f"Âge approximatif : {env_inputs.get('Âge', 'N/A')} ans")

    # Sauvegarde
    filename = f"Rapport_IPM_{id_enquete}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    report_path = os.path.join(REPORTS_DIR, filename)
    doc.save(report_path)

    return report_path

