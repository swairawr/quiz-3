import sympy as sp

from .konfigurasi import h, x
from .validasi import parse_polinomial_cabang, parse_titik


def periksa(teks_f1: str, teks_f2: str, teks_a: str) -> dict:
    """
    f(x) = f1(x) untuk x < a, dan f2(x) untuk x >= a.

    Turunan sepihak dihitung dari DEFINISI:
        f'(a) = lim_{h->0} (f(a+h) - f(a)) / h
    dengan f(a) = f2(a). Jika f melompat di a, turunan kirinya tak hingga,
    walaupun f1'(a) bernilai hingga.
    """
    f1 = parse_polinomial_cabang(teks_f1, "Cabang kiri f1(x)")
    f2 = parse_polinomial_cabang(teks_f2, "Cabang kanan f2(x)")
    a = parse_titik(teks_a)

    fa = f2.subs(x, a)
    lim_kiri = sp.limit(f1, x, a, "-")
    lim_kanan = sp.limit(f2, x, a, "+")
    kontinu = bool(lim_kiri.is_finite and lim_kanan.is_finite
                   and sp.simplify(lim_kiri - lim_kanan) == 0
                   and sp.simplify(lim_kanan - fa) == 0)

    kuosien_kiri = sp.cancel((f1.subs(x, a + h) - fa) / h)
    kuosien_kanan = sp.cancel((f2.subs(x, a + h) - fa) / h)
    d_kiri = sp.limit(kuosien_kiri, h, 0, "-")
    d_kanan = sp.limit(kuosien_kanan, h, 0, "+")

    diferensiabel = bool(kontinu and d_kiri.is_finite and d_kanan.is_finite
                         and sp.simplify(d_kiri - d_kanan) == 0)

    return {"f1": f1, "f2": f2, "a": a, "fa": fa,
            "lim_kiri": lim_kiri, "lim_kanan": lim_kanan, "kontinu": kontinu,
            "df1": sp.diff(f1, x), "df2": sp.diff(f2, x),
            "kuosien_kiri": kuosien_kiri, "kuosien_kanan": kuosien_kanan,
            "d_kiri": d_kiri, "d_kanan": d_kanan, "diferensiabel": diferensiabel}
