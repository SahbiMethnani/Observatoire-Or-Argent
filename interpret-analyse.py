
import datetime
import requests
import tomllib
import streamlit as st

from docx import Document




st.set_page_config(
    page_title="Gold & Silver Analyzer",
    page_icon="📊",
    layout="wide"
)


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
    with open("config.toml", "rb") as config_file:
        config = tomllib.load(config_file)

    API_KEY = config["gemini"]["api_key"]
    MODEL = config["gemini"]["model"]

except Exception as e:
    st.error(f"Erreur de configuration : {e}")
    st.stop()




def lire_document_word(file_path):

    doc = Document(file_path)

    contenu = []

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

    return "\n".join(contenu)



def analyser_rapport(texte_rapport):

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
- Présente une analyse claire et détaillée.
- Les recommandations doivent être prudentes.
- Ne prétends pas garantir les évolutions futures.
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    }

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": demande_modele
                    }
                ]
            }
        ],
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
    '<div class="title-style">📊 Gold & Silver Analyzer</div>',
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

    st.title("⚙️ Configuration")

    st.success(f"Modèle Gemini : {MODEL}")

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


file_path = "rapport_or_argent.docx"

try:

    texte_rapport = lire_document_word(file_path)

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



st.subheader("📄 Rapport source")

with st.expander("Afficher le contenu du rapport", expanded=True):

    st.text_area(
        "Contenu du document",
        value=texte_rapport,
        height=350,
        disabled=True
    )




st.divider()

st.subheader("Analyse intelligente")

if st.button("Lancer l'analyse du marché", type="primary"):

    with st.spinner(
        "Gemini analyse actuellement le rapport... Veuillez patienter."
    ):

        try:

            texte_reponse = analyser_rapport(texte_rapport)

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
