import streamlit as st
import sympy as sp

from .turunan import langkah_pangkat, turunkan
from .ui_umum import isi_state
from .validasi import InputTidakValid

PRESET_TURUNAN = {
    "Uji 1: Pangkat": "4x^2 + 3x - 2",
    "Uji 2: Hasil kali": "(2x + 1)(x - 3)",
    "Uji 3: Hasil bagi": "(x + 1)/(x - 2)",
}


def tampilkan_aturan_pangkat(nama: str, ekspresi: sp.Expr):
    """Menampilkan penurunan satu polinomial, misalnya u(x)."""
    turunan, baris = langkah_pangkat(ekspresi)
    if sp.expand(ekspresi) != ekspresi:
        st.write("Jabarkan terlebih dahulu:")
        st.latex(rf"{nama}(x) = {sp.latex(ekspresi)} = {sp.latex(sp.expand(ekspresi))}")
    for b in baris:
        st.latex(b)
    st.latex(rf"{nama}'(x) = {sp.latex(turunan)}")


def menu_turunan():
    st.subheader("Turunan Fungsi Aljabar")
    st.caption("Contoh penulisan: 4x^2 + 3x - 2, (2x+1)(x-3), (x+1)/(x-2)")

    for kolom, (label, isi) in zip(st.columns(3), PRESET_TURUNAN.items()):
        kolom.button(label, on_click=isi_state, kwargs={"fungsi": isi},
                     use_container_width=True)

    teks = st.text_input("Masukkan f(x)", key="fungsi")
    if not teks.strip():
        st.info("Ketik fungsi lalu tekan Enter, atau pilih salah satu contoh.")
        return

    try:
        r = turunkan(teks)
    except InputTidakValid as err:
        st.error(str(err))
        return

    u, v = r["u"], r["v"]
    st.markdown("#### Fungsi yang dibaca")
    if r["jenis"] == "bagi":
        st.latex(rf"f(x) = \frac{{{sp.latex(u)}}}{{{sp.latex(v)}}}")
        if r["dikecualikan"]:
            titik = ", ".join(rf"x \neq {sp.latex(t)}" for t in r["dikecualikan"])
            st.warning("Syarat domain v(x) ≠ 0. Fungsi dan turunannya tidak terdefinisi "
                       "pada titik berikut:")
            st.latex(titik)
        else:
            st.success("v(x) tidak pernah nol untuk x real, sehingga domainnya semua bilangan real.")
    elif r["jenis"] == "kali":
        st.latex(rf"f(x) = \left({sp.latex(u)}\right)\left({sp.latex(v)}\right)")
    else:
        st.latex(rf"f(x) = {sp.latex(u)}")

    st.markdown("#### Langkah penyelesaian")
    if r["jenis"] == "pangkat":
        st.write("**Aturan yang digunakan: Aturan Pangkat**")
        st.latex(r"\frac{d}{dx}\left(x^n\right) = n x^{n-1}")
        tampilkan_aturan_pangkat("f", u)
    else:
        if r["jenis"] == "kali":
            st.write("**Aturan yang digunakan: Aturan Hasil Kali**")
            st.latex(r"(uv)' = u'v + uv'")
        else:
            st.write("**Aturan yang digunakan: Aturan Hasil Bagi**")
            st.latex(r"\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}, \quad v(x) \neq 0")

        st.write("**1. Identifikasi u dan v**")
        st.latex(rf"u(x) = {sp.latex(u)}, \qquad v(x) = {sp.latex(v)}")

        st.write("**2. Turunkan u dan v dengan aturan pangkat**")
        tampilkan_aturan_pangkat("u", u)
        tampilkan_aturan_pangkat("v", v)

        # Fungsi bantu: memberi kurung pada tiap faktor saat substitusi
        k = lambda e: rf"\left({sp.latex(e)}\right)"
        du, dv = r["du"], r["dv"]
        st.write("**3. Substitusikan ke rumus**")
        if r["jenis"] == "kali":
            st.latex(rf"f'(x) = {k(du)}{k(v)} + {k(u)}{k(dv)}")
            st.write("**4. Sederhanakan**")
            st.latex(rf"f'(x) = {k(sp.expand(du * v))} + {k(sp.expand(u * dv))}")
        else:
            st.latex(rf"f'(x) = \frac{{{k(du)}{k(v)} - {k(u)}{k(dv)}}}{{{k(v)}^2}}")
            st.write("**4. Sederhanakan**")
            st.latex(rf"f'(x) = \frac{{{k(sp.expand(du * v))} - {k(sp.expand(u * dv))}}}"
                     rf"{{{k(v)}^2}}")
            st.latex(rf"f'(x) = \frac{{{sp.latex(r['pembilang'])}}}{{{k(v)}^2}}")

    st.markdown("#### Hasil akhir")
    syarat = ""
    if r["dikecualikan"]:
        syarat = r", \quad " + ", ".join(rf"x \neq {sp.latex(t)}" for t in r["dikecualikan"])
    st.latex(rf"\boxed{{f'(x) = {r['turunan_latex']}}}{syarat}")
