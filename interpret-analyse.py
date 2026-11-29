
import base64
import datetime
from pathlib import Path
from typing import Any

import requests
import tomllib
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from docx import Document

from modules.gemini_models import lister_modeles, modele_accepte_images


BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "logo.png"
CONFIGURATION_IMAGE_PATH = BASE_DIR / "configuration.png"
REPORT_IMAGE_PATH = BASE_DIR / "rapport.webp"


def load_api_key() -> str:
    try:
        return st.secrets["gemini"]["api_key"]
    except (StreamlitSecretNotFoundError, KeyError, TypeError):
        pass

    try:
        return st.secrets["GEMINI_API_KEY"]
    except (StreamlitSecretNotFoundError, KeyError, TypeError):
        pass

    config_path = BASE_DIR / "config.toml"
    if not config_path.exists():
        raise FileNotFoundError(
            "Configurez gemini.api_key ou GEMINI_API_KEY dans les secrets "
            "Streamlit."
        )

    with config_path.open("rb") as config_file:
        config = tomllib.load(config_file)
    try:
        return config["gemini"]["api_key"]
    except (KeyError, TypeError) as error:
        raise ValueError(
            "La clé gemini.api_key est absente de config.toml."
        ) from error


st.set_page_config(
    page_title="Gold & Silver Analyzer report",
    page_icon=str(LOGO_PATH),
    layout="wide"
)

if st.button("Retour à l'application principale"):
    st.switch_page("app.py")


st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    .report-card {
        padding: 20px;
        border-radius: 12px;
        background-color: #1c2330;
        border: 1px solid #303846;
        margin-bottom: 15px;
    }

    .title-style {
        font-size: 32px;
        font-weight: bold;
        color: #D4AF37;
    }

    .subtitle-style {
        color: #B0B8C5;
        font-size: 16px;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 10px;
        height: 50px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


try:
    API_KEY = load_api_key()
except (FileNotFoundError, OSError, tomllib.TOMLDecodeError, ValueError) as e:
    st.error(f"Erreur de configuration : {e}")
    st.stop()


@st.cache_data(ttl=3600)
def charger_modeles_disponibles(api_key: str) -> list[dict[str, Any]]:
    modeles = []
    for model in lister_modeles(api_key):
        methods = model.get("supportedGenerationMethods", [])
        if (
            isinstance(model.get("name"), str)
            and isinstance(methods, list)
            and "generateContent" in methods
            and modele_accepte_images(model)
        ):
            modeles.append(model)
    return modeles


try:
    MODELES_DISPONIBLES = charger_modeles_disponibles(API_KEY)
except (requests.exceptions.RequestException, ValueError) as error:
    st.error(f"Impossible de charger les modèles Gemini : {error}")
    st.stop()

if not MODELES_DISPONIBLES:
    st.error(
        "Aucun modèle Gemini compatible avec generateContent et l'entrée image "
        "n'est disponible."
    )
    st.stop()

MODELES_PAR_NOM = {
    model["name"]: model
    for model in MODELES_DISPONIBLES
}




def lire_document_word(file_path):

    doc = Document(file_path)

    contenu = []
    images = [
        {
            "mime_type": part.content_type,
            "data": part.blob
        }
        for part in doc.part.related_parts.values()
        if part.content_type.startswith("image/")
    ]

    for paragraph in doc.paragraphs:
        texte = paragraph.text.strip()

        if texte:
            contenu.append(texte)

    for table in doc.tables:

        contenu.append("\n--- TABLEAU ---")

        for row in table.rows:

            cellules = []

            for cell in row.cells:
                cellules.append(cell.text.strip())

            ligne = " | ".join(cellules)

            if ligne.strip():
                contenu.append(ligne)

    return "\n".join(contenu), images



def analyser_rapport(texte_rapport, images_rapport, nom_modele):

    date_analyse = datetime.datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    demande_modele = f"""
Tu es un analyste financier expert spécialisé
dans les marchés de l'or et de l'argent.

Analyse le rapport suivant :

{texte_rapport}

Date de l'analyse :
{date_analyse}

Fournis une analyse professionnelle structurée :

# 1. Résumé général du marché

# 2. Analyse de l'évolution du prix de l'or

# 3. Analyse de l'évolution du prix de l'argent

# 4. Tendances et indicateurs importants

# 5. Facteurs économiques et géopolitiques

# 6. Opportunités et risques

# 7. Perspectives à court et moyen terme

# 8. Conclusion et recommandations

Important :
- Utilise uniquement les données disponibles dans le rapport.
- Ne fabrique aucune donnée ni aucun prix.
- Distingue les faits des hypothèses.
- Signale les informations manquantes.
- Analyse les graphiques intégrés au rapport lorsque leurs données sont lisibles.
- Si un graphique est illisible ou ambigu, indique-le sans en déduire de valeur.
- Présente une analyse claire et détaillée.
- Les recommandations doivent être prudentes.
- Ne prétends pas garantir les évolutions futures.
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"{nom_modele}:generateContent"
    )

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    }

    parts = [{"text": demande_modele}]
    for index, image in enumerate(images_rapport, start=1):
        parts.append({"text": f"Image {index} du rapport :"})
        parts.append({
            "inline_data": {
                "mime_type": image["mime_type"],
                "data": base64.b64encode(image["data"]).decode("ascii")
            }
        })

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 4000
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    resultat = response.json()

    try:
        texte_reponse = (
            resultat["candidates"][0]["content"]["parts"][0]["text"]
        )

        return texte_reponse

    except (KeyError, IndexError, TypeError):

        raise Exception(
            f"Réponse Gemini inattendue : {resultat}"
        )


logo_col, title_col = st.columns([0.08, 0.92])
with logo_col:
    st.image(str(LOGO_PATH), width=48)
with title_col:
    st.markdown(
        '<div class="title-style">Gold & Silver Analyzer</div>',
        unsafe_allow_html=True
    )
st.markdown(
    '<div class="subtitle-style">'
    'Analyse intelligente du marché de l’or et de l’argent'
    '</div>',
    unsafe_allow_html=True
)

st.divider()



with st.sidebar:

    config_image_col, config_title_col = st.columns([0.2, 0.8])
    with config_image_col:
        st.image(str(CONFIGURATION_IMAGE_PATH), width=36)
    with config_title_col:
        st.title("Configuration")

    modele_selectionne = st.selectbox(
        "Modèle Gemini pour l'analyse",
        options=list(MODELES_PAR_NOM),
        format_func=lambda name: (
            MODELES_PAR_NOM[name].get("displayName") or name
        )
    )
    st.success(
        f"Modèle sélectionné : "
        f"{MODELES_PAR_NOM[modele_selectionne].get('displayName') or modele_selectionne}"
    )

    st.markdown("---")

    st.markdown("""
    ### Fonctionnalités

    -  **Lecture du rapport Word**
    -  **Analyse de l'or**
    -  **Analyse de l'argent**
    -  **Tendances du marché**
    -  **Risques et opportunités**
    -  **Analyse par intelligence artificielle**
    """)

    st.markdown("---")

    st.caption("Gold & Silver Analyzer")


file_path = BASE_DIR / "rapport_or_argent.docx"

try:

    texte_rapport, images_rapport = lire_document_word(file_path)

except FileNotFoundError:

    st.error(
        f"Le fichier {file_path} est introuvable. "
        "Place le document dans le dossier du projet."
    )

    st.stop()

except Exception as e:

    st.error(f"Erreur de lecture du document : {e}")

    st.stop()




col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Document", "Rapport Word")

with col2:
    st.metric("Nombre de caractères", f"{len(texte_rapport):,}")

with col3:
    st.metric(
        "📅Date",
        datetime.datetime.now().strftime("%d/%m/%Y")
    )



report_image_col, report_title_col = st.columns([0.08, 0.92])
with report_image_col:
    st.image(str(REPORT_IMAGE_PATH), width=42)
with report_title_col:
    st.subheader("Rapport source")

with st.expander("Afficher le contenu du rapport", expanded=True):

    st.text_area(
        "Contenu du document",
        value=texte_rapport,
        height=350,
        disabled=True
    )

    if images_rapport:
        st.markdown("**Images et graphiques du rapport**")
        image_columns = st.columns(2)
        for index, image in enumerate(images_rapport):
            with image_columns[index % len(image_columns)]:
                st.image(
                    image["data"],
                    caption=f"Image {index + 1} du rapport",
                    width=480
                )




st.divider()

st.subheader("Analyse intelligente")

if st.button("Lancer l'analyse du marché", type="primary"):

    with st.spinner(
        "Gemini analyse actuellement le rapport... Veuillez patienter."
    ):

        try:

            texte_reponse = analyser_rapport(
                texte_rapport,
                images_rapport,
                modele_selectionne
            )

            st.session_state["analyse"] = texte_reponse

            st.session_state["date_analyse"] = (
                datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            )

        except requests.exceptions.HTTPError as e:

            st.error("Erreur HTTP lors de l'appel à Gemini.")

            if e.response is not None:
                st.code(e.response.text)

        except requests.exceptions.Timeout:

            st.error(
                "Le délai d'attente est dépassé. "
                "Veuillez réessayer."
            )

        except requests.exceptions.RequestException as e:

            st.error(f"Erreur de connexion : {e}")

        except Exception as e:

            st.error(f"Erreur lors de l'analyse : {e}")


if "analyse" in st.session_state:

    st.divider()

    st.subheader("📈 Résultat de l'analyse")

    st.caption(
        f"Analyse générée le : "
        f"{st.session_state['date_analyse']}"
    )

    st.markdown("---")

    st.markdown(
        st.session_state["analyse"],
        unsafe_allow_html=False
    )

    st.download_button(
        label="Télécharger l'analyse",
        data=st.session_state["analyse"],
        file_name="analyse_or_argent.txt",
        mime="text/plain"
    )

    st.success("Analyse terminée avec succès.")

else:

    st.info(
        "Clique sur le bouton ci-dessus pour générer "
        "l'analyse du rapport."
    )


st.divider()

st.caption(
    "Gold & Silver Analyzer | Analyse assistée par IA | "
    "Les analyses ne constituent pas des conseils financiers."
)
