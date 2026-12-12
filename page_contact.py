
import streamlit as st
import re
from datetime import datetime

from modules import theme

st.set_page_config(
    page_title="Contactez Nous",
    page_icon="&#9993;",
    layout="wide"
)

theme.inject_css()

st.markdown("""

<style>
/* ==========================================
   CONTACT PAGE — PROFESSIONAL SAAS DESIGN
========================================== */

.block-container {
    max-width: 1040px;
    padding-top: 3rem;
    padding-bottom: 3.5rem;
}

/* HEADER */

.contact-header {
    position: relative;
    overflow: hidden;
    isolation: isolate;
    margin-bottom: 28px;
    padding: 46px 48px;
    background: linear-gradient(115deg, #181A20 0%, #20252D 100%);
    border: 1px solid #303640;
    border-radius: 14px;
}

.contact-header::before {
    content: "";
    position: absolute;
    z-index: -1;
    width: 340px;
    height: 340px;
    right: -110px;
    top: -210px;
    border: 1px solid rgba(240,185,11,.16);
    border-radius: 50%;
    box-shadow:
        0 0 0 35px rgba(240,185,11,.025),
        0 0 0 75px rgba(240,185,11,.018);
}

.contact-header::after {
    content: "";
    position: absolute;
    width: 3px;
    height: 65px;
    left: 0;
    top: 48px;
    background: #F0B90B;
    border-radius: 0 4px 4px 0;
}

.contact-kicker {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 16px;
    color: #F0B90B;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.contact-kicker::before {
    content: "";
    width: 19px;
    height: 1px;
    background: #F0B90B;
}

.contact-header h1 {
    margin: 0 0 13px;
    color: #F5F5F5;
    font-size: clamp(2rem, 5vw, 2.8rem);
    font-weight: 650;
    letter-spacing: -1.4px;
    line-height: 1.12;
}

.contact-header p {
    max-width: 570px;
    margin: 0;
    color: #929AA7;
    font-size: .96rem;
    line-height: 1.8;
}

/* FORM CONTAINER */

[data-testid="stForm"] {
    padding: 34px 36px 28px;
    background: #181A20;
    border: 1px solid #303640;
    border-radius: 14px;
    box-shadow: 0 8px 30px rgba(0,0,0,.12);
}

/* FORM HEADINGS */

[data-testid="stForm"] [data-testid="stMarkdownContainer"] h2 {
    margin: 0 0 8px;
    color: #EAECEF;
    font-size: 1.3rem;
    font-weight: 650;
    letter-spacing: -.4px;
}

[data-testid="stForm"] [data-testid="stMarkdownContainer"] h3 {
    margin-bottom: 16px;
    color: #EAECEF;
    font-size: 1.05rem;
    font-weight: 600;
}

/* LABELS */

[data-testid="stForm"] label,
[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
    color: #B7BDC6 !important;
    font-size: .84rem;
    font-weight: 550;
    letter-spacing: .1px;
}

/* INPUTS */

[data-testid="stForm"] [data-baseweb="input"] > div,
[data-testid="stForm"] [data-baseweb="textarea"] > div,
[data-testid="stForm"] [data-baseweb="select"] > div {
    min-height: 45px;
    background: #101318;
    border: 1px solid #303640;
    border-radius: 8px;
    transition: border-color .2s ease, box-shadow .2s ease;
}

[data-testid="stForm"] [data-baseweb="input"] > div:hover,
[data-testid="stForm"] [data-baseweb="textarea"] > div:hover,
[data-testid="stForm"] [data-baseweb="select"] > div:hover {
    border-color: #59616D;
}

[data-testid="stForm"] [data-baseweb="input"] > div:focus-within,
[data-testid="stForm"] [data-baseweb="textarea"] > div:focus-within,
[data-testid="stForm"] [data-baseweb="select"] > div:focus-within {
    border-color: #F0B90B;
    box-shadow: 0 0 0 2px rgba(240,185,11,.10);
}

[data-testid="stForm"] input,
[data-testid="stForm"] textarea {
    color: #EAECEF !important;
    font-size: .91rem;
}

[data-testid="stForm"] input::placeholder,
[data-testid="stForm"] textarea::placeholder {
    color: #626B78 !important;
}

/* SELECT */

[data-testid="stForm"] [data-baseweb="select"] {
    color: #EAECEF;
}

/* CHECKBOX */

[data-testid="stForm"] [data-testid="stCheckbox"] label {
    color: #929AA7 !important;
    font-size: .83rem;
}

/* SUBMIT BUTTON */

div[data-testid="stFormSubmitButton"] > button {
    width: 100%;
    min-height: 49px;
    margin-top: 12px;
    background: #F0B90B;
    color: #181A20;
    border: 1px solid #F0B90B;
    border-radius: 8px;
    font-size: .91rem;
    font-weight: 700;
    transition: all .2s ease;
}

div[data-testid="stFormSubmitButton"] > button p {
    color: #181A20 !important;
    font-weight: 700;
}

div[data-testid="stFormSubmitButton"] > button:hover {
    background: #FCD535;
    border-color: #FCD535;
    box-shadow: 0 5px 18px rgba(240,185,11,.16);
    transform: translateY(-1px);
}

div[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(0);
}

/* CONTACT INFORMATION */

.contact-info {
    display: flex;
    align-items: center;
    gap: 15px;
    margin-top: 18px;
    padding: 19px 21px;
    background: #181A20;
    border: 1px solid #303640;
    border-radius: 11px;
    transition: border-color .2s ease;
}

.contact-info:hover {
    border-color: rgba(240,185,11,.45);
}

.contact-info .icon {
    width: 42px;
    height: 42px;
    flex: 0 0 42px;
    display: grid;
    place-items: center;
    background: rgba(240,185,11,.12);
    border: 1px solid rgba(240,185,11,.22);
    border-radius: 9px;
    color: #F0B90B;
    font-size: 1.1rem;
}

.contact-info strong {
    display: block;
    margin-bottom: 4px;
    color: #EAECEF;
    font-size: .9rem;
    font-weight: 650;
}

.contact-info span {
    color: #929AA7;
    font-size: .84rem;
    line-height: 1.5;
}

/* STREAMLIT MESSAGES */

[data-testid="stAlert"] {
    border-radius: 9px;
}

/* DIVIDERS */

[data-testid="stForm"] hr {
    border-color: #303640;
}

/* MOBILE */

@media (max-width: 640px) {

    .block-container {
        padding: 1.5rem .8rem 2rem;
    }

    .contact-header {
        padding: 34px 25px;
        border-radius: 11px;
    }

    .contact-header::after {
        top: 35px;
    }

    .contact-header h1 {
        font-size: 2rem;
    }

    [data-testid="stForm"] {
        padding: 24px 19px 21px;
        border-radius: 11px;
    }

    .contact-info {
        padding: 16px;
    }
}
</style>

""", unsafe_allow_html=True)


st.markdown("""
<div class="contact-header">
    <div class="contact-kicker">Support &amp; assistance</div>
    <h1>Contactez-nous</h1>
    <p>Une question, un besoin d'assistance ou une demande de partenariat ? Notre équipe vous répondra dans les meilleurs délais.</p>
</div>
""", unsafe_allow_html=True)


# Formulaire
with st.form("contact_form", clear_on_submit=True):

    st.subheader("Vos informations")

    col1, col2 = st.columns(2)

    with col1:
        nom = st.text_input("Nom complet *", placeholder="Votre nom")

    with col2:
        email = st.text_input("Adresse e-mail *", placeholder="exemple@email.com")

    telephone = st.text_input(
        "Téléphone",
        placeholder="+216 XX XXX XXX"
    )

    sujet = st.selectbox(
        "Sujet de votre demande *",
        [
            "Demande d'information",
            "Demande de devis",
            "Support technique",
            "Partenariat",
            "Réclamation",
            "Autre"
        ]
    )

    message = st.text_area(
        "Votre message *",
        placeholder="Décrivez votre demande...",
        height=150
    )

    consentement = st.checkbox(
        "J'accepte que mes informations soient utilisées pour traiter ma demande."
    )

    submitted = st.form_submit_button("Envoyer le message")

    if submitted:

        if not nom or not email or not message:
            st.warning("Veuillez remplir tous les champs obligatoires.")

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            st.error("Veuillez saisir une adresse e-mail valide.")

        elif not consentement:
            st.warning("Veuillez accepter le traitement de vos informations.")

        else:
            # Enregistrement temporaire dans la session
            if "messages" not in st.session_state:
                st.session_state.messages = []

            demande = {
                "nom": nom,
                "email": email,
                "telephone": telephone,
                "sujet": sujet,
                "message": message,
                "date": datetime.now().strftime("%d/%m/%Y %H:%M")
            }

            st.session_state.messages.append(demande)

            st.success("Votre message a été envoyé avec succès !")
            st.balloons()


st.markdown("""
<div class="contact-info">
    <div class="icon">✉</div>
    <div>
        <strong>Besoin d'aide ?</strong>
        Décrivez votre demande avec précision afin que nous puissions vous orienter rapidement.
    </div>
</div>
""", unsafe_allow_html=True)
