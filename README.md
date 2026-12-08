# Kalkulator Turunan dan Diferensiabilitas Fungsi

## Instalasi (Python 3.9 atau lebih baru)

```bash
python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate
pip install -r requirements.txt
```

## Menjalankan

```bash
streamlit run app.py
```

Browser akan terbuka di http://localhost:8501. Jika perintah `streamlit` tidak dikenali,
gunakan `python -m streamlit run app.py`.

## Cara menulis fungsi
- Pangkat: `x^2` atau `x**2`
- Perkalian: `2x`, `(2x+1)(x-3)`
- Pecahan: `(x+1)/(x-2)` (pakai kurung pada pembilang dan penyebut)

## Batasan
- Menu turunan: polinomial derajat maksimal 2, hasil kali dua polinomial, atau hasil bagi
  dua polinomial (masing-masing derajat maksimal 2).
- Menu diferensiabilitas: setiap cabang harus linear atau kuadrat.
