# sheets.py
# ------------------------------------------------------------
# Gestion de Google Sheets pour l'application IPM
# - Connexion
# - Lecture/écriture
# - Fallback CSV local si Google Sheets indisponible
# ------------------------------------------------------------

import os
import pandas as pd
import gspread
from gspread.exceptions import APIError
from google.oauth2.service_account import Credentials

# -----------------------------
# Constantes
# -----------------------------
CREDENTIALS_FILE = "credentials.json"  # ton fichier JSON Google Service Account
SHEET_NAME = "IPM_Observations"        # nom de la feuille Google
WORKSHEET_NAME = "Observations"        # onglet spécifique

# -----------------------------
# Connexion Google Sheets
# -----------------------------
def get_gsheet_client():
    """
    Retourne un client gspread authentifié.
    """
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"Fichier de credentials manquant: {CREDENTIALS_FILE}")
        return None

    try:
        scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=scope)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        print(f"Erreur connexion Google Sheets: {e}")
        return None

# -----------------------------
# Obtenir l'onglet de travail
# -----------------------------
def append_observations_rows(worksheet, rows: list):
    """
    Ajoute plusieurs lignes dans Google Sheets.
    rows: liste de dictionnaires {colonne: valeur}
    """
    if worksheet is None or not rows:
        print("Impossible d’écrire dans Google Sheets (worksheet=None).")
        return

    try:
        # Transformer en liste de listes respectant l'ordre des colonnes
        header = worksheet.row_values(1)
        values = []
        for row in rows:
            values.append([row.get(col, "") for col in header])

        worksheet.append_rows(values, value_input_option="USER_ENTERED")
        print("Lignes ajoutées avec succès dans Google Sheets.")
    except Exception as e:
        print(f"Erreur append_rows: {e}")
        print("Sauvegarde locale activée.")
        save_local_csv_fallback(rows)

# -----------------------------
# Fallback local CSV
# -----------------------------
def save_local_csv_fallback(rows: list, filename="historique_predictions.csv"):
    """
    Sauvegarde localement les observations dans un CSV si Google Sheets indisponible.
    """
    df_new = pd.DataFrame(rows)
    if os.path.exists(filename):
        df_old = pd.read_csv(filename)
        df_concat = pd.concat([df_old, df_new], ignore_index=True)
        # Éviter les doublons si ID_enquete est présent
        if "ID_enquete" in df_concat.columns:
            df_concat.drop_duplicates(subset=["ID_enquete"], inplace=True)
        df_concat.to_csv(filename, index=False)
    else:
        df_new.to_csv(filename, index=False)

