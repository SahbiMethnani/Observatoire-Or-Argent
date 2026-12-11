
import streamlit as st
import re
from datetime import datetime

from modules import theme

st.set_page_config(
    page_title="Contactez-nous",
    page_icon="&#9993;",
    layout="wide"
)

theme.inject_css()

st.markdown("""
<style>
.block-container {
    max-width: 1080px;
    padding-top: 3.5rem;
    padding-bottom: 3rem;
}
.contact-header {
    position: relative;
    overflow: hidden;
    margin-bottom: 20px;
    padding: 38px 42px 36px;
    background: linear-gradient(135deg, #181A20 0%, #1E2329 100%);
    border: 1px solid #2B3139;
    border-radius: 12px;
}
.contact-header:after {
    content: "";
    position: absolute;
    width: 220px;
    height: 220px;
    right: -90px;
    top: -150px;
    border: 42px solid rgba(240,185,11,.07);
    border-radius: 50%;
}
.contact-kicker {
    color: #F0B90B;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-bottom: 9px;
}
.contact-header h1 {
    margin: 0 0 8px;
    color: #EAECEF;
    font-size: clamp(2rem, 5vw, 3rem);
    line-height: 1.1;
}
.contact-header p {
    max-width: 620px;
    margin: 0;
    color: #848E9C;
    font-size: 1rem;
    line-height: 1.65;
}
[data-testid="stForm"] {
    background: #181A20;
    border: 1px solid #2B3139;
    border-radius: 12px;
    padding: 30px 32px 24px;
}
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stForm"] [data-testid="stMarkdownContainer"] h3 {
    margin-bottom: 18px;
}
[data-testid="stForm"] [data-baseweb="input"] > div,
[data-testid="stForm"] [data-baseweb="textarea"] > div,
[data-testid="stForm"] [data-baseweb="select"] > div {
    background: #0B0E11;
    border-color: #2B3139;
    border-radius: 7px;
}
[data-testid="stForm"] [data-baseweb="input"] > div:focus-within,
[data-testid="stForm"] [data-baseweb="textarea"] > div:focus-within,
[data-testid="stForm"] [data-baseweb="select"] > div:focus-within {
    border-color: #F0B90B;
    box-shadow: 0 0 0 1px #F0B90B;
}
[data-testid="stForm"] input,
[data-testid="stForm"] textarea {
    color: #EAECEF;
}
[data-testid="stForm"] input::placeholder,
[data-testid="stForm"] textarea::placeholder {
    color: #848E9C;
}
[data-testid="stForm"] label,
[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
    color: #B7BDC6 !important;
    font-size: 0.86rem;
    font-weight: 500;
}
[data-testid="stForm"] [data-testid="stCheckbox"] label {
    color: #848E9C !important;
}
div[data-testid="stFormSubmitButton"] > button {
    width: 100%;
    min-height: 48px;
    margin-top: 6px;
    background: #F0B90B;
    color: #181A20;
    border: none;
    border-radius: 7px;
    font-weight: 700;
}
div[data-testid="stFormSubmitButton"] > button p {
    color: #181A20;
    font-weight: 700;
}
div[data-testid="stFormSubmitButton"] > button:hover {
    background: #FCD535;
    color: #181A20;
}
div[data-testid="stFormSubmitButton"] > button:hover p {
    color: #181A20;
}
.contact-info {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-top: 16px;
    padding: 18px 20px;
    background: rgba(240,185,11,.055);
    border: 1px solid rgba(240,185,11,.18);
    border-radius: 10px;
    color: #B7BDC6;
}
.contact-info .icon {
    width: 38px;
    height: 38px;
    flex: 0 0 38px;
    display: grid;
    place-items: center;
    background: #F0B90B;
    border-radius: 8px;
    color: #181A20;
    font-size: 1.05rem;
}
.contact-info strong {
    display: block;
    color: #EAECEF;
    margin-bottom: 2px;
}
@media (max-width: 640px) {
    .block-container { padding: 1.5rem 0.5rem 2rem; }
    .contact-header { padding: 28px 24px; }
    [data-testid="stForm"] { padding: 22px 18px 18px; }
}
</style>
""", unsafe_allow_html=True)


# En-tête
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
            st.error("Veuillez remplir tous les champs obligatoires.")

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
