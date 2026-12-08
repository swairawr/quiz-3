import streamlit as st
import sympy as sp

from .diferensiabilitas import periksa
from .ui_umum import isi_state
from .validasi import InputTidakValid

PRESET_POTONGAN = {
    "Uji 1: f(x)": ("x^2", "2x - 1", "1"),
    "Uji 2: g(x)": ("x^2", "3x - 2", "1"),
}


def menu_diferensiabilitas():
    st.subheader("Pemeriksaan Diferensiabilitas Fungsi Potongan")

    for kolom, (label, (p1, p2, pa)) in zip(st.columns(2), PRESET_POTONGAN.items()):
        kolom.button(label, on_click=isi_state, kwargs={"f1": p1, "f2": p2, "a": pa},
                     use_container_width=True)

    teks_f1 = st.text_input("Cabang kiri f1(x), untuk x < a", key="f1")
    teks_f2 = st.text_input("Cabang kanan f2(x), untuk x ≥ a", key="f2")
    teks_a = st.text_input("Titik sambung a", key="a")
    if not (teks_f1.strip() and teks_f2.strip() and teks_a.strip()):
        st.info("Lengkapi ketiga input, atau pilih salah satu contoh.")
        return

    try:
        r = periksa(teks_f1, teks_f2, teks_a)
    except InputTidakValid as err:
        st.error(str(err))
        return

    L = sp.latex
    f1, f2, a = r["f1"], r["f2"], r["a"]
    st.latex(rf"f(x) = \begin{{cases}} {L(f1)}, & x < {L(a)} \\ "
             rf"{L(f2)}, & x \geq {L(a)} \end{{cases}}")

    st.markdown("#### 1. Nilai fungsi di titik sambung")
    st.latex(rf"f({L(a)}) = f_2({L(a)}) = {L(r['fa'])}")

    st.markdown("#### 2. Limit dan kekontinuan")
    st.latex(rf"\lim_{{x \to {L(a)}^-}} f_1(x) = {L(r['lim_kiri'])}")
    st.latex(rf"\lim_{{x \to {L(a)}^+}} f_2(x) = {L(r['lim_kanan'])}")
    if r["kontinu"]:
        st.success("Limit kiri = limit kanan = f(a), sehingga f kontinu di titik sambung.")
    else:
        st.error("Limit kiri ≠ limit kanan, sehingga f tidak kontinu di titik sambung.")

    st.markdown("#### 3. Turunan kiri dan turunan kanan")
    st.write("Turunan tiap cabang:")
    st.latex(rf"f_1'(x) = {L(r['df1'])}, \qquad f_2'(x) = {L(r['df2'])}")
    st.write("Berdasarkan definisi turunan sepihak:")
    for tanda, nama, cabang in (("-", "kiri", "f_1"), ("+", "kanan", "f_2")):
        st.latex(
            rf"f'_{tanda}({L(a)}) = \lim_{{h \to 0^{tanda}}} "
            rf"\frac{{{cabang}({L(a)}+h) - f({L(a)})}}{{h}} = "
            rf"\lim_{{h \to 0^{tanda}}} \left({L(r['kuosien_' + nama])}\right) = {L(r['d_' + nama])}"
        )
    if not r["kontinu"]:
        st.caption("Karena f melompat, turunan kiri tidak sama dengan nilai f1'(a); "
                   "hasil bagi selisihnya menuju tak hingga.")

    st.markdown("#### 4. Kesimpulan")
    titik = f"x = {a}"
    if not r["kontinu"]:
        st.error(f"**Tidak Diferensiabel** di {titik} karena tidak kontinu.")
    elif r["diferensiabel"]:
        st.success(f"**Diferensiabel** di {titik}: turunan kiri = turunan kanan = {r['d_kiri']}.")
        st.latex(rf"f'({L(a)}) = {L(r['d_kiri'])}")
    else:
        st.error(f"**Tidak Diferensiabel** di {titik} meskipun kontinu, karena turunan kiri = "
                 f"{r['d_kiri']} dan turunan kanan = {r['d_kanan']}.")
