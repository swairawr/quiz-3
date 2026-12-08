import sympy as sp

from .konfigurasi import x
from .validasi import baca_input, cek_derajat, klasifikasi


def langkah_pangkat(ekspresi: sp.Expr):
    """
    Menurunkan polinomial suku demi suku dengan aturan pangkat.
    Mengembalikan (turunan, daftar_baris_latex).
    """
    p = sp.expand(ekspresi)
    baris, total = [], sp.Integer(0)
    for suku in p.as_ordered_terms():
        koef, n = suku.as_coeff_exponent(x)
        if n == 0:
            hasil = sp.Integer(0)
            baris.append(rf"\frac{{d}}{{dx}}\left({sp.latex(suku)}\right) = 0"
                         r"\quad\text{(konstanta)}")
        else:
            hasil = koef * n * x ** (n - 1)
            baris.append(
                rf"\frac{{d}}{{dx}}\left({sp.latex(suku)}\right) = "
                rf"\left({sp.latex(koef)}\right)({n})\,x^{{{n}-1}} = {sp.latex(hasil)}"
            )
        total += hasil
    return sp.expand(total), baris


def akar_real(v: sp.Expr):
    """Akar-akar real penyebut, yaitu titik yang dikeluarkan dari domain."""
    return sorted(sp.solveset(v, x, domain=sp.S.Reals), key=lambda r: float(r))


def turunkan(teks: str) -> dict:
    """Fungsi utama menu 1: validasi, deteksi bentuk, dan hitung turunan."""
    pohon, kode = baca_input(teks)
    jenis, u, v = klasifikasi(pohon, kode)

    if jenis == "pangkat":
        cek_derajat(u, "f(x)")
        turunan, _ = langkah_pangkat(u)
        return {"jenis": jenis, "u": u, "v": None, "f": u,
                "turunan": turunan, "turunan_latex": sp.latex(turunan), "dikecualikan": []}

    cek_derajat(u, "u(x)")
    cek_derajat(v, "v(x)")
    du, _ = langkah_pangkat(u)
    dv, _ = langkah_pangkat(v)

    if jenis == "kali":
        turunan = sp.expand(du * v + u * dv)
        return {"jenis": jenis, "u": u, "v": v, "du": du, "dv": dv,
                "f": sp.Mul(u, v, evaluate=False),
                "turunan": turunan, "turunan_latex": sp.latex(turunan), "dikecualikan": []}

    pembilang = sp.expand(du * v - u * dv)
    turunan = sp.cancel(pembilang / v ** 2)
    atas, bawah = sp.fraction(turunan)
    if bawah == 1:
        turunan_latex = sp.latex(atas)
    else:
        turunan_latex = rf"\frac{{{sp.latex(sp.expand(atas))}}}{{{sp.latex(sp.factor(bawah))}}}"
    return {"jenis": jenis, "u": u, "v": v, "du": du, "dv": dv, "pembilang": pembilang,
            "turunan": turunan, "turunan_latex": turunan_latex,
            # Domain diambil dari v ASLI, walaupun nanti ada faktor yang tercoret
            "dikecualikan": akar_real(v)}
