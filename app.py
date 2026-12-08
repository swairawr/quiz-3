import streamlit as st

from modul.ui_diferensiabilitas import menu_diferensiabilitas
from modul.ui_turunan import menu_turunan


def main():
    st.set_page_config(page_title="Kalkulator Turunan", page_icon="📐")
    st.title("Kalkulator Turunan dan Diferensiabilitas Fungsi")
    tab1, tab2 = st.tabs(["Turunan Fungsi Aljabar", "Diferensiabilitas Fungsi Potongan"])
    with tab1:
        menu_turunan()
    with tab2:
        menu_diferensiabilitas()


if __name__ == "__main__":
    main()
