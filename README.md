# FaktaMotion AI — Starter MVP

Aplikasi Streamlit untuk membuat paket produksi video pendek:
- ide/judul, naskah voice-over
- deskripsi karakter konsisten
- storyboard
- prompt gambar per adegan
- prompt video per adegan
- caption dan hashtag
- ekspor JSON

## Jalankan lokal
1. Install Python 3.10+
2. `pip install -r requirements.txt`
3. `streamlit run app.py`
4. Masukkan Gemini API Key di sidebar.

## Deploy ke Streamlit Community Cloud
1. Upload `app.py` dan `requirements.txt` ke repository GitHub.
2. Buat aplikasi baru di Streamlit Community Cloud.
3. Pada App settings > Secrets, tambahkan:
   `GEMINI_API_KEY = "API_KEY_MILIKMU"`
4. Deploy.

## Catatan API
Aplikasi menggunakan model `gemini-3.5-flash-lite` sebagai nilai awal. Ketersediaan model dan kuota gratis bergantung pada akun/proyek dan dapat berubah. Periksa AI Studio Rate Limits. Jika model tidak tersedia, ganti nama model pada sidebar ke model yang tersedia di proyekmu.

Jangan commit API key ke GitHub. Jangan kirim API key melalui chat.
