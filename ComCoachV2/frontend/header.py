import streamlit as st
from pathlib import Path

def show_logo():
    logo_path = Path("frontend/assets/UNext_logo.png")

    col1, col2 = st.columns([3,1])
    with col1:
        st.title("🎤 ComCoach AI")  
    with col2:
        st.image(str(logo_path), width=150, use_column_width=False)
        st.markdown(
            "<style>button[title='View fullscreen']{display:none;}</style>",
            unsafe_allow_html=True
        )