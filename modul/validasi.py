import ast
import re

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, rationalize, standard_transformations

from .konfigurasi import (
    DERAJAT_MAKS,
    DIGIT_MAKS,
    NAMA_TRANSENDEN,
    PANGKAT_MAKS,
    PANJANG_MAKS,
    x,
)


class InputTidakValid(Exception):
    """Kesalahan input yang pesannya aman ditampilkan kepada pengguna."""


def normalisasi(teks: str) -> str:
    """
    Memeriksa input dengan daftar putih (whitelist) lalu mengubahnya ke bentuk
    baku, misalnya '2x^2' menjadi '2*x**2'.

    Pemeriksaan ini WAJIB dilakukan sebelum parse_expr, karena parse_expr
    sendiri memakai eval di dalamnya.
    """
    teks = (teks or "").strip()
    if not teks:
        raise InputTidakValid("Input masih kosong.")
    if len(teks) > PANJANG_MAKS:
        raise InputTidakValid(f"Input terlalu panjang (maksimal {PANJANG_MAKS} karakter).")

    teks = re.sub(r"^\s*[fg]\s*\(\s*x\s*\)\s*=", "", teks)

    for lama, baru in {"−": "-", "–": "-", "×": "*", "·": "*", "÷": "/",
                       "²": "^2", "³": "^3", "X": "x"}.items():
        teks = teks.replace(lama, baru)

    for kata in re.findall(r"[A-Za-z]+", teks):
        if set(kata) == {"x"}:
            continue
        k = kata.lower()
        if k == "sqrt":
            raise InputTidakValid("Fungsi akar tidak didukung; hanya fungsi aljabar polinomial.")
        if any(nama in k for nama in NAMA_TRANSENDEN) or k == "e":
            raise InputTidakValid(f"Fungsi transenden '{kata}' tidak didukung.")
        raise InputTidakValid(f"'{kata}' tidak dikenali. Satu-satunya variabel adalah x.")

    pola = re.compile(r"\s+|[0-9]+(?:\.[0-9]+)?|\*\*|[x+\-*/^()]")
    token, posisi = [], 0
    while posisi < len(teks):
        cocok = pola.match(teks, posisi)
        if not cocok:
            raise InputTidakValid(f"Karakter '{teks[posisi]}' tidak diizinkan.")
        if not cocok.group().isspace():
            token.append(cocok.group())
        posisi = cocok.end()

    hasil, sebelumnya = [], ""
    for t in token:
        angka = t[0].isdigit()
        if angka and len(t.replace(".", "")) > DIGIT_MAKS:
            raise InputTidakValid("Bilangan terlalu besar.")
        selesai_nilai = sebelumnya == ")" or sebelumnya == "x" or sebelumnya[:1].isdigit()
        if selesai_nilai and angka:
            raise InputTidakValid(
                f"Penulisan '{sebelumnya} {t}' ambigu. Gunakan ^ untuk pangkat atau * untuk kali."
            )
        if selesai_nilai and t in ("x", "("):
            hasil.append("*")
        hasil.append("**" if t == "^" else t)
        sebelumnya = t
    return "".join(hasil)


def ke_sympy(kode: str) -> sp.Expr:
    """Mengubah teks yang SUDAH divalidasi menjadi ekspresi SymPy."""
    ruang_nama = {  # tidak ada builtins; hanya yang dibutuhkan parser
        "__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float,
        "Rational": sp.Rational, "Symbol": sp.Symbol,
    }
    return parse_expr(
        kode,
        local_dict={"x": x},
        global_dict=ruang_nama,
        transformations=standard_transformations + (rationalize,),  # 0.5 -> 1/2
    )


def nilai_node(node: ast.AST, kode: str) -> sp.Expr:
    """Ekspresi SymPy untuk satu bagian (node) dari input."""
    return ke_sympy(ast.get_source_segment(kode, node))


def konstan(ekspresi: sp.Expr) -> bool:
    """True jika ekspresi tidak bergantung pada x."""
    return not sp.cancel(ekspresi).has(x)


def baca_input(teks: str):
    """Validasi lengkap. Mengembalikan (pohon_sintaks, kode_baku)."""
    kode = normalisasi(teks)
    try:
        pohon = ast.parse(kode, mode="eval").body
    except (SyntaxError, RecursionError):
        raise InputTidakValid("Sintaks tidak valid. Periksa tanda kurung dan operator.")

    diizinkan = (ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
                 ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.UAdd, ast.USub)
    if not all(isinstance(n, diizinkan) for n in ast.walk(pohon)):
        raise InputTidakValid("Sintaks tidak valid. Periksa tanda kurung dan operator.")

    for node in ast.walk(pohon):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            e = node.right
            if not (isinstance(e, ast.Constant) and type(e.value) is int
                    and 0 <= e.value <= PANGKAT_MAKS):
                raise InputTidakValid(f"Pangkat harus bilangan bulat 0 sampai {PANGKAT_MAKS}.")
            if any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow)
                   for n in ast.walk(node.left)):
                raise InputTidakValid("Pangkat bertingkat tidak didukung.")

    for node in reversed(list(ast.walk(pohon))):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):  # noqa: SIM102
            if sp.cancel(nilai_node(node.right, kode)) == 0:
                raise InputTidakValid(
                    "Penyebut bernilai nol. Pembagian dengan nol tidak terdefinisi."
                )
    return pohon, kode


def ada_pembagian_variabel(node: ast.AST, kode: str) -> bool:
    """True jika di dalam node ada pembagian oleh ekspresi yang memuat x."""
    return any(
        isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)
        and not konstan(nilai_node(n.right, kode))
        for n in ast.walk(node)
    )


def cek_derajat(ekspresi: sp.Expr, nama: str) -> None:
    """Menolak polinomial berderajat lebih dari 2."""
    p = sp.expand(ekspresi)
    if p.has(x) and sp.degree(p, x) > DERAJAT_MAKS:
        raise InputTidakValid(
            f"{nama} berderajat {sp.degree(p, x)}. Derajat maksimal adalah {DERAJAT_MAKS}."
        )


def klasifikasi(node: ast.AST, kode: str):
    """
    Mendeteksi bentuk fungsi dari struktur yang diketik pengguna.
    Mengembalikan (jenis, u, v) dengan jenis 'pangkat', 'kali', atau 'bagi'.
    """
    if isinstance(node, ast.UnaryOp):
        jenis, u, v = klasifikasi(node.operand, kode)
        return jenis, (-u if isinstance(node.op, ast.USub) else u), v

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        penyebut = nilai_node(node.right, kode)
        if konstan(penyebut):  # misal (x+1)(x-3)/2
            jenis, u, v = klasifikasi(node.left, kode)
            return jenis, u / sp.cancel(penyebut), v
        if ada_pembagian_variabel(node.left, kode) or ada_pembagian_variabel(node.right, kode):
            raise InputTidakValid("Pecahan bertingkat tidak didukung.")
        return "bagi", nilai_node(node.left, kode), penyebut

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        faktor, tumpukan = [], [node]
        while tumpukan:
            n = tumpukan.pop()
            if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
                tumpukan += [n.right, n.left]
            else:
                faktor.append(n)

        pengali, variabel = sp.Integer(1), []
        for f in faktor:
            if not ada_pembagian_variabel(f, kode) and konstan(nilai_node(f, kode)):
                pengali *= sp.cancel(nilai_node(f, kode))
            else:
                variabel.append(f)

        if any(ada_pembagian_variabel(f, kode) for f in variabel):
            if len(variabel) != 1:
                raise InputTidakValid("Tulis fungsi rasional sebagai satu pecahan u(x)/v(x).")
            jenis, u, v = klasifikasi(variabel[0], kode)
            return jenis, pengali * u, v
        if len(variabel) > 2:
            raise InputTidakValid("Hanya hasil kali DUA polinomial yang didukung.")
        if len(variabel) == 2:
            return "kali", pengali * nilai_node(variabel[0], kode), nilai_node(variabel[1], kode)

    if ada_pembagian_variabel(node, kode):
        raise InputTidakValid(
            "Tulis fungsi rasional sebagai satu pecahan dengan kurung, misalnya (x+1)/(x-2)."
        )
    return "pangkat", nilai_node(node, kode), None


def parse_polinomial_cabang(teks: str, nama: str) -> sp.Expr:
    """Input cabang fungsi potongan: harus polinomial linear atau kuadrat."""
    try:
        pohon, kode = baca_input(teks)
        if ada_pembagian_variabel(pohon, kode):
            raise InputTidakValid("Harus polinomial, bukan fungsi rasional.")
        p = sp.expand(nilai_node(pohon, kode))
        if not p.has(x) or sp.degree(p, x) > DERAJAT_MAKS:
            raise InputTidakValid("Harus polinomial linear (derajat 1) atau kuadrat (derajat 2).")
        return p
    except InputTidakValid as err:
        raise InputTidakValid(f"{nama}: {err}")


def parse_titik(teks: str) -> sp.Expr:
    """Titik sambung a: bilangan, boleh negatif, desimal, atau pecahan."""
    try:
        pohon, kode = baca_input(teks)
        if "x" in kode:
            raise InputTidakValid("Harus berupa bilangan.")
        return sp.cancel(nilai_node(pohon, kode))
    except InputTidakValid as err:
        raise InputTidakValid(f"Titik a: {err}")
