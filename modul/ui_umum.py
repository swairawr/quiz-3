import streamlit as st


def isi_state(**nilai):
    """Callback tombol preset: mengisi kotak input."""
    st.session_state.update(nilai)
