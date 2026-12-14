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
from modules import theme


BASE_DIR = Path(__file__).resolve().parent
CONFIGURATION_IMAGE_PATH = BASE_DIR / "configuration.png"
REPORT_IMAGE_PATH = BASE_DIR / "rapport.webp"
CALENDAR_ICON_PATH = BASE_DIR / "calendar.png"
NBRE_CHAR_ICON_PATH = BASE_DIR / "nbre-chars.png"
REPORT_ICON_PATH = BASE_DIR / "word-rap.png"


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


theme.inject_css()

st.markdown("""
<style>
    .analysis-hero {
        display: flex;
        align-items: center;
        gap: 18px;
        margin: 8px 0 22px;
        padding: 24px 28px;
        background: linear-gradient(115deg, #181A20 0%, #20252D 100%);
        border: 1px solid #2B3139;
        border-radius: 12px;
    }
    .analysis-hero-mark {
        display: grid;
        width: 48px;
        height: 48px;
        flex: 0 0 48px;
        place-items: center;
        border-radius: 10px;
        background: #F0B90B;
        color: #0B0E11;
        font-size: 1.4rem;
        font-weight: 700;
    }
    .analysis-hero h1 {
        margin: 0;
        color: #EAECEF;
        font-size: clamp(1.6rem, 3vw, 2.2rem);
        line-height: 1.2;
    }
    .analysis-hero p {
        margin: 5px 0 0;
        color: #848E9C;
        font-size: 0.95rem;
    }
    [data-testid="stExpander"] {
        overflow: hidden;
        background: #181A20;
        border: 1px solid #2B3139;
        border-radius: 10px;
        color: #000000;
    }
    [data-testid="stExpander"] summary {
        color: #000000;
        font-weight: 600;
    }
    [data-testid="stTextArea"] label,
    [data-testid="stTextArea"] [data-testid="stWidgetLabel"],
    [data-testid="stTextArea"] [data-testid="stWidgetLabel"] p {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextArea"] textarea:disabled {
        background-color: #000000 !important;
        border-color: #2B3139;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        opacity: 1;
    }
    textarea[aria-label="Contenu du document"]:disabled {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 700 !important;
        opacity: 1;
    }
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
        color: #F0B90B !important;
    }
    [data-testid="stImage"] img {
        border-radius: 8px;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #181A20;
        border: 1px solid #2B3139;
        border-radius: 10px;
    }
    @media (max-width: 640px) {
        .analysis-hero { padding: 20px; }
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
dans les marchés de l'or et de l'argent l'analyse doit etre professionnelle 
et constructives concentrer sur les derivées les points d'infelexion ainsi que les 
condition geopolitiques qui peut faire un impact sur le prix de marché.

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


st.markdown(
    """
    <div class="analysis-hero">
        <div class="analysis-hero-mark">◆</div>
        <div>
            <h1>Analyse approfondie</h1>
            <p>Marchés de l’or et de l’argent · Rapport, graphiques et analyse IA</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)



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
    st.image(str(REPORT_ICON_PATH), width=36)

with col2:
    st.metric("Nombre de caractères", f"{len(texte_rapport):,}")
    st.image(str(NBRE_CHAR_ICON_PATH), width=36)

with col3:
    
    st.metric("Date", datetime.datetime.now().strftime("%d/%m/%Y"))
    st.image(str(CALENDAR_ICON_PATH), width=36)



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
                "Le délai d'attente est dépassé !"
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

    with st.container(border=True):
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
