import streamlit as st
from component.mainfeature import main_feature
from component.subfeature1 import sub_feature
from component.homefeature import home_component

def config():
    st.set_page_config(
        page_title="PhishDefender.ai - Scam Analyzer",
        page_icon="🛡️",
        layout="wide"
    )

def main():
    config()

    st.sidebar.title("PhishDefender.ai 🛡️")
    st.sidebar.markdown("---")
    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Detection", "Education"]
    )
    st.sidebar.markdown("---")
    st.sidebar.info(
        "This app is powered by Large Language Models to help you stay safe online."
    )

    if page == "Home":
        home_component()
    elif page == "Detection":
        main_feature()
    elif page == "Education":
        sub_feature()

if __name__ == "__main__":
    main()
