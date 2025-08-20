import streamlit as st
import pandas as pd
import altair as alt
from streamlit_carousel import carousel

def home_component():
    
    # --- Carousel instead of single logo ---
    carousel_images = [
        dict(
            title="", # No title
            text="", # No text
            img="logo_1.png",
        ),
        dict(
            title="",
            text="",
            img="log_2.png",
        ),
        dict(
            title="",
            text="",
            img="log_3.png",
        ),
    ]
    carousel(items=carousel_images, controls=True, indicators=True, interval=3000)

    st.title("Welcome to PhishDefender.ai 🛡️")
    st.markdown("Your primary shield against online scams and phishing attempts.")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.header("What We Do")
        st.write(
            """
            **PhishDefender.ai** leverages the power of advanced Large Language Models (LLMs) to provide you with two core services:
            
            - **Scam Detection:** Instantly analyze suspicious emails, text messages, or any other text for signs of phishing or fraudulent activity.
            - **Scam Education:** Sharpen your detection skills with our interactive quiz, featuring real-world scam scenarios.
            
            Our mission is to empower you with the tools and knowledge to navigate the digital world safely.
            """
        )
        # You can replace "logo_1.png" with your desired image file.
        st.image("home_1.png", caption="Visualize our detection process.")


    with col2:
        st.header("Why It Matters")
        st.write(
            """
            In an era of increasing digital communication, scams are becoming more sophisticated and harder to spot. Phishing attacks can lead to:
            
            - **Financial Loss:** Scammers can trick you into revealing bank details or making fraudulent payments.
            - **Identity Theft:** Your personal information can be stolen and used for malicious purposes.
            - **Malware Infection:** Clicking a malicious link can install harmful software on your device.
            
            Being vigilant and educated is your best defense.
            """
        )
        # You can replace "logo_1.png" with your desired image file.
        st.image("home_2.png", caption="Understand the impact of scams.")

    st.markdown("---")
    st.info("Navigate using the sidebar to get started with **Detection** or **Education**.")