# app.py
# ------------------------------------------------------------
# Application Streamlit - Estimation de l'IPM (version adaptée au pipeline)
# ------------------------------------------------------------

import os
import streamlit as st
import pandas as pd
import joblib
from datetime import datetime
from utils import compute_add_pred, choose_oldest_insect, build_feature_row, SEXES, ZONES, ESPECES_DOMINANTES, STADES_INSECTE
from report import generate_docx_report
from sheets import get_gsheet_client, append_observations_rows, save_local_csv_fallback

# --------------------------------------------------
# Chargement du pipeline
# --------------------------------------------------
@st.cache_resource
def load_pipeline():
    model_path = "meilleur_modele.pkl"
    if not os.path.exists(model_path):
        st.error("Modèle non trouvé. Placez 'meilleur_modele.pkl' dans le répertoire.")
        return None
    return joblib.load(model_path)

pipeline = load_pipeline()

# -----------------------------
# CSS personnalisé
# -----------------------------
def inject_css():
    st.markdown("""
    <style>
    body { font-family: 'Segoe UI', sans-serif; background-color: #f8f9fa; }
    .main { background-color: #ffffff; padding: 20px; border-radius: 15px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
    h1 { color: #2c3e50; text-align: center; font-weight: bold; }
    h2, h3 { color: #34495e; }
    .stButton>button, .stDownloadButton>button {
        border-radius: 10px; padding: 10px 20px; font-weight: bold; transition: 0.3s;
    }
    .stButton>button { background-color: #2c3e50; color: white; }
    .stButton>button:hover { background-color: #1abc9c; color: white; }
    .stDownloadButton>button { background-color: #1abc9c; color: white; }
    .stDownloadButton>button:hover { background-color: #16a085; }
    </style>""", unsafe_allow_html=True)

inject_css()

# -----------------------------
# Titre
# -----------------------------
st.title("Estimation de l’intervalle post-mortem")

# -----------------------------
# Variables environnementales
# -----------------------------
st.subheader("1️⃣ Observations environnementales")
col1, col2 = st.columns(2)
with col1:
    saison = st.selectbox("Saison", ["Saison pluvieuse", "Saison sèche et froide", "Saison sèche et chaude"])
    emplacement = st.selectbox("Emplacement", ["Milieu_fermé", "Air_libre", "Milieu_aquatique", "Inhumé"])
    stade_decomposition = st.selectbox("Stade de décomposition",
                                       ["frais", "gonflement", "décomposition active", "décomposition avancée", "squelettisation"])
    sexe = st.selectbox("Sexe du corps", SEXES)
    zone = st.selectbox("Zone de découverte", ZONES)
with col2:
    temperature = st.number_input("Température (°C)", min_value=0.0, max_value=50.0, step=0.1)
    humidite = st.number_input("Humidité (%)", min_value=0.0, max_value=100.0, step=0.1)
    ensoleillement = st.number_input("Ensoleillement (minutes)", min_value=0.0, max_value=600.0, step=1.0)
    pluviometrie = st.number_input("Pluviométrie (mm)", min_value=0.0, max_value=500.0, step=0.1)
    age = st.number_input("Âge du corps (ans)", min_value=0.0, max_value=100.0, step=1.0)

# -----------------------------
# Variables entomologiques
# -----------------------------
st.subheader("2️⃣ Observations entomologiques")
n_insectes = st.number_input("Nombre d'espèces observées", min_value=1, max_value=5, value=1, step=1)
insects = []
for i in range(n_insectes):
    st.markdown(f"**Insecte {i+1}**")
    espece = st.selectbox(f"Espèce {i+1}", ESPECES_DOMINANTES, key=f"espece_{i}")
    stade = st.selectbox(f"Stade {i+1}", STADES_INSECTE, key=f"stade_{i}")
    insects.append({"espece": espece, "stade": stade})

# -----------------------------
# Boutons
# -----------------------------
col_reset, col_predict = st.columns([1,2])
with col_reset:
    if st.button("Réinitialiser"):
        st.experimental_rerun()
with col_predict:
    predict_button = st.button("Estimer l'IPM")

# -----------------------------
# Logique de prédiction
# -----------------------------
if predict_button:
    if pipeline is None:
        st.error("Modèle indisponible.")
    else:
        # Choix insecte le plus avancé
        retained = choose_oldest_insect(insects)

        # Calcul ADD
        add_pred, add_effectif = compute_add_pred(retained["espece"], retained["stade"])

        # Construction DataFrame aligné au pipeline
        input_row = {
            "Sexe": sexe,
            "Âge": age,
            "Zone": zone,
            "Espèce_dominante": retained["espece"],
            "Stade_insecte": retained["stade"],
            "ADD": add_pred,
            "ADD_effectif": add_effectif,
            "Saison": saison,
            "Emplacement": emplacement,
            "Stade_decomposition": stade_decomposition,
            "Température": temperature,
            "Humidité": humidite,
            "Ensoleillement": ensoleillement,
            "Pluviométrie": pluviometrie,
        }
        input_data = pd.DataFrame([input_row])

        # Prédiction IPM
        y_pred = pipeline.predict(input_data)[0]
        ipm_days = y_pred
        ipm_hours = y_pred * 24

        # Affichage
        st.success(f"Valeur estimé de l'IPM : **{ipm_days:.2f} jours** (~ {ipm_hours:.0f} heures)")
        st.info(f"Insecte retenu : {retained['espece']} ({retained['stade']})")

        # -----------------------------
        # Sauvegarde des résultats
        # -----------------------------
        horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        id_enquete = f"ENQ_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        row_to_save = {
            **input_row,
            "ID_enquete": id_enquete,
            "Horodatage": horodatage,
            "IPM_jours": ipm_days,
            "IPM_heures": ipm_hours,
        }

        worksheet = get_gsheet_client()
        if worksheet:
            append_observations_rows(worksheet, [row_to_save])
        else:
            save_local_csv_fallback([row_to_save])

        # -----------------------------
        # Rapport Word
        # -----------------------------
        report_path = generate_docx_report(
            id_enquete=id_enquete,
            horodatage=horodatage,
            env_inputs={
                "Saison": saison,
                "Emplacement": emplacement,
                "Stade_decomposition": stade_decomposition,
                "Sexe": sexe,
                "Zone": zone,
                "Âge": age,
                "Température": temperature,
                "Humidité": humidite,
                "Ensoleillement": ensoleillement,
                "Pluviométrie": pluviometrie,
            },
            insects=insects,
            retained=retained,
            ipm_days=ipm_days,
            ipm_hours=ipm_hours,
            add_pred=add_pred,
            add_bounds=add_effectif,
            r2_global=0.93
        )

        with open(report_path, "rb") as f:
            st.download_button(
                label="Télécharger le rapport Word",
                data=f,
                file_name=os.path.basename(report_path),
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
