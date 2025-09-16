# utils.py
# ------------------------------------------------------------
# Utilitaires pour l'application IPM
# ------------------------------------------------------------

from typing import Dict, List, Tuple

# -----------------------------
# Listes / constantes UI
# -----------------------------
STADES_INSECTE: List[str] = ["Larve 1", "Larve 2", "Larve 3", "Pupe"]

ESPECES_DOMINANTES: List[str] = [
    "Chrysomia_putoria", "Lucilia_sericata", "Lucilia_cuprina", "Chrysomya_albiceps",
    "Chrysomya_megacephala", "Chrysomya_marginalis", "Sarcophaga_carnaria",
    "Sarcophaga_africana", "Musca_domestica", "Dermestes_maculatus"
]

CLIMATS: List[str] = ["Saison pluvieuse", "Saison sèche et froide", "Saison sèche et chaude"]
EMPLACEMENTS: List[str] = ["Milieu_fermé", "Air_libre", "Milieu_aquatique", "Inhumé"]
STADES_DECOMP: List[str] = ["frais", "gonflement", "décomposition active", "décomposition avancée", "squelettisation"]
SEXES: List[str] = ["Féminin", "Masculin"]
ZONES: List[str] = ["Rural", "Urbain"]

# --------------------------------------
# Hiérarchie des stades (du plus jeune au plus vieux)
# -------------------------------------
STAGE_RANK: Dict[str, int] = {"Larve 1": 1, "Larve 2": 2, "Larve 3": 3, "Pupe": 4}

# Priorité fixe des espèces (en dernier recours si égalité stricte)
ESPECES_PRIORITY: Dict[str, int] = {
    "Chrysomya_putoria": 10,
    "Lucilia_sericata": 9,
    "Lucilia_cuprina": 8,
    "Chrysomya_albiceps": 7,
    "Chrysomya_megacephala": 6,
    "Chrysomya_marginalis": 5,
    "Sarcophaga_carnaria": 4,
    "Sarcophaga_africana": 3,
    "Musca_domestica": 2,
    "Dermestes_maculatus": 1
}

# -----------------------------
# ADD_EFFECTIF : bornes biologiques (float)
# -----------------------------
ADD_EFFECTIF: Dict[str, Dict[str, float]] = {
    'Chrysomia_putoria': {'Larve 1': 155, 'Larve 2': 182, 'Larve 3': 205, 'Pupe': 315},
    'Lucilia_sericata': {'Larve 1': 148, 'Larve 2': 175, 'Larve 3': 198, 'Pupe': 305},
    'Lucilia_cuprina': {'Larve 1': 152, 'Larve 2': 180, 'Larve 3': 202, 'Pupe': 310},
    'Chrysomya_albiceps': {'Larve 1': 160, 'Larve 2': 185, 'Larve 3': 208, 'Pupe': 320},
    'Chrysomya_megacephala': {'Larve 1': 158, 'Larve 2': 183, 'Larve 3': 206, 'Pupe': 318},
    'Chrysomya_marginalis': {'Larve 1': 162, 'Larve 2': 188, 'Larve 3': 212, 'Pupe': 325},
    'Sarcophaga_carnaria': {'Larve 1': 168, 'Larve 2': 192, 'Larve 3': 218, 'Pupe': 335},
    'Sarcophaga_africana': {'Larve 1': 165, 'Larve 2': 190, 'Larve 3': 215, 'Pupe': 330},
    'Musca_domestica': {'Larve 1': 145, 'Larve 2': 170, 'Larve 3': 195, 'Pupe': 300},
    'Dermestes_maculatus': {'Larve 1': 175, 'Larve 2': 200, 'Larve 3': 225, 'Pupe': 350}
}

# -----------------------------
# ADD pré-calculé par espèce/stade
# -----------------------------
ADD_PRECALC: Dict[str, Dict[str, float]] = {
    'Chrysomia_putoria': {'Larve 1': 100, 'Larve 2': 140, 'Larve 3': 165, 'Pupe': 250},
    'Lucilia_sericata': {'Larve 1': 95, 'Larve 2': 135, 'Larve 3': 160, 'Pupe': 240},
    'Lucilia_cuprina': {'Larve 1': 98, 'Larve 2': 138, 'Larve 3': 163, 'Pupe': 245},
    'Chrysomya_albiceps': {'Larve 1': 105, 'Larve 2': 145, 'Larve 3': 170, 'Pupe': 255},
    'Chrysomya_megacephala': {'Larve 1': 102, 'Larve 2': 142, 'Larve 3': 167, 'Pupe': 252},
    'Chrysomya_marginalis': {'Larve 1': 108, 'Larve 2': 148, 'Larve 3': 173, 'Pupe': 258},
    'Sarcophaga_carnaria': {'Larve 1': 115, 'Larve 2': 155, 'Larve 3': 180, 'Pupe': 265},
    'Sarcophaga_africana': {'Larve 1': 112, 'Larve 2': 152, 'Larve 3': 177, 'Pupe': 262},
    'Musca_domestica': {'Larve 1': 90, 'Larve 2': 130, 'Larve 3': 155, 'Pupe': 235},
    'Dermestes_maculatus': {'Larve 1': 120, 'Larve 2': 160, 'Larve 3': 185, 'Pupe': 270}
}

# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------
def choose_oldest_insect(insects: List[dict]) -> dict:
    """
    Retourne l'insecte le plus avancé selon :
    1) Stade de développement
    2) ADD_EFFECTIF (float)
    3) Priorité de l'espèce (en dernier recours)
    """
    def key_fn(item):
        rank = STAGE_RANK.get(item["stade"], 0)
        add_hi = ADD_EFFECTIF.get(item["espece"], {}).get(item["stade"], 0)
        esp_priority = ESPECES_PRIORITY.get(item["espece"], 0)
        return (rank, add_hi, esp_priority)

    return max(insects, key=key_fn)

def compute_add_pred(espece: str, stade: str) -> Tuple[float, float]:
    """Retourne ADD pré-calculé et ADD_EFFECTIF"""
    add_pred = ADD_PRECALC[espece][stade]
    add_effectif = ADD_EFFECTIF[espece][stade]
    return add_pred, add_effectif

def build_feature_row(env_inputs: dict, retained: dict) -> dict:
    """Construit le dictionnaire complet de features pour le pipeline"""
    add_pred, add_effectif = compute_add_pred(retained["espece"], retained["stade"])
    row = {
        "Espèce_dominante": retained["espece"],
        "Stade_insecte": retained["stade"],
        "Température": env_inputs.get("temperature"),
        "Humidité": env_inputs.get("humidite"),
        "Ensoleillement": env_inputs.get("ensoleillement"),
        "Pluviométrie": env_inputs.get("pluviometrie"),
        "Saison": env_inputs.get("saison"),
        "Emplacement": env_inputs.get("emplacement"),
        "Stade_decomposition": env_inputs.get("stade_decomp"),
        "Sexe": env_inputs.get("sexe"),
        "Zone": env_inputs.get("zone"),
        "Âge": env_inputs.get("age"),
        "ADD": add_pred,
        "ADD_effectif": add_effectif
    }
    return row
