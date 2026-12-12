import runpy
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent


def application_principale():
    runpy.run_path(str(ROOT / "application_principale.py"), run_name="__main__")


def analyse_profonde():
    runpy.run_path(str(ROOT / "interpret-analyse.py"), run_name="__main__")


def contact():
    runpy.run_path(str(ROOT / "page_contact.py"), run_name="__main__")


st.set_page_config(
    page_title="Observatoire Or & Argent",
    page_icon="◆",
    layout="wide",
)

pages = [
    st.Page(application_principale, title="Application Principale", icon=":material/home:", default=True),
    st.Page(analyse_profonde, title="Interpret Analyse Profond", icon=":material/analytics:"),
    st.Page(contact, title="Contact", icon=":material/mail:"),
]

page = st.navigation(pages, position="sidebar")
page.run()
