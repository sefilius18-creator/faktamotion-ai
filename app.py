import json
import re
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="FaktaMotion AI", page_icon="🎬", layout="wide")

MODEL = "gemini-3.5-flash-lite"

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1150px;}
.hero {padding: 1.4rem; border-radius: 18px; background: linear-gradient(120deg,#101b35,#263d67); color:white; margin-bottom:1rem;}
.hero h1 {margin:0; font-size:2.1rem;}
.hero p {margin:.4rem 0 0 0; opacity:.9;}
.small-note {font-size:.85rem; color: #777;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🎬 FaktaMotion AI</h1><p>Studio produksi konten animasi fakta, psikologi, kehidupan, dan hubungan.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Pengaturan")
    api_key = st.text_input("Gemini API Key", type="password", help="Masukkan API key milikmu. Jangan bagikan kepada siapa pun.")
    model = st.text_input("Model Gemini", value=MODEL)
    st.caption("API key hanya digunakan saat sesi aplikasi berjalan. Untuk deployment, simpan di Streamlit Secrets.")
    st.divider()
    st.subheader("Gaya visual")
    visual_style = st.selectbox("Pilih gaya", [
        "Animasi 2D minimalis, karakter sederhana, sinematik",
        "Kartun 2D lucu dan ekspresif",
        "Ilustrasi 2D editorial dengan tekstur lembut",
        "Animasi 3D stylized, bukan fotorealistis"
    ])
    aspect = st.selectbox("Format", ["Vertikal 9:16", "Horizontal 16:9", "Persegi 1:1"])
    duration = st.selectbox("Durasi target", ["30 detik", "45 detik", "60 detik"])
    scenes = st.selectbox("Jumlah adegan", [5, 6, 7, 8], index=1)

def get_client():
    key = api_key.strip()
    if not key:
        try:
            key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            return None
    if not key:
        return None
    return genai.Client(api_key=key)

def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        text = text[start:end+1]
    return json.loads(text)

def ask_gemini(prompt):
    client = get_client()
    if client is None:
        st.error("Masukkan Gemini API Key di sidebar atau tambahkan GEMINI_API_KEY di Streamlit Secrets.")
        return None
    try:
        response = client.models.generate_content(
            model=model.strip(),
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.8,
                response_mime_type="application/json"
            )
        )
        return extract_json(response.text or "")
    except Exception as e:
        st.error(f"Gagal menghubungi Gemini: {e}")
        st.info("Periksa API key, akses model, kuota, dan status Free Tier pada Google AI Studio.")
        return None

def build_prompt(topic, category, angle, duration, scenes, visual_style, aspect):
    return f"""
Kamu adalah penulis dan sutradara konten animasi pendek berbahasa Indonesia.
Buat satu paket produksi video yang orisinal, menarik sejak 2 detik pertama, mudah dipahami,
tidak membuat klaim ilmiah berlebihan, dan tidak meniru kalimat/konten akun tertentu.

TOPIK/JUDUL: {topic}
KATEGORI: {category}
SUDUT CERITA: {angle}
DURASI: {duration}
JUMLAH ADEGAN: {scenes}
GAYA VISUAL: {visual_style}
FORMAT: {aspect}

PENTING:
- Narasi bahasa Indonesia yang natural, bukan bahasa baku kaku.
- Cocok untuk voice-over video pendek.
- Hook kuat pada 1-3 detik pertama.
- Setiap adegan punya aksi visual yang jelas dan sederhana.
- Jaga karakter, pakaian, proporsi, palet warna, dan lokasi tetap konsisten jika muncul kembali.
- Jangan menampilkan teks atau subtitle di dalam gambar; subtitle ditambahkan saat editing.
- Prompt gambar dan video ditulis dalam bahasa Inggris agar mudah dipakai di generator visual.
- Video prompt harus menyebut gerakan kamera, gerakan karakter, suasana, durasi klip, dan larangan perubahan desain karakter.
- Hindari klaim medis/psikologis yang mutlak. Gunakan bahasa seperti "bisa", "sering", atau "pada sebagian orang" bila perlu.

Keluarkan JSON valid dengan struktur:
{{
 "title": "judul final",
 "hook": "kalimat pembuka",
 "caption": "caption singkat",
 "hashtags": ["#..."],
 "duration": "{duration}",
 "characters": [
   {{"name":"...", "description":"deskripsi rinci karakter yang konsisten"}}
 ],
 "narration": "narasi lengkap",
 "scenes": [
   {{
    "scene": 1,
    "seconds": "0-6",
    "voiceover": "bagian narasi untuk adegan ini",
    "visual": "apa yang terlihat di layar",
    "image_prompt": "detailed English image prompt",
    "video_prompt": "detailed English image-to-video prompt"
   }}
 ]
}}
Pastikan jumlah scenes tepat {scenes}. Jangan menambahkan markdown di luar JSON.
"""

st.subheader("1. Buat paket konten")
col1, col2 = st.columns([2,1])
with col1:
    topic = st.text_input("Judul atau ide awal", placeholder="Contoh: Kenapa kita mengantuk saat bersama orang yang nyaman?")
    category = st.selectbox("Kategori", ["Campuran fakta kehidupan", "Psikologi sehari-hari", "Hubungan", "Kebiasaan manusia", "Motivasi", "Fakta sosial"])
with col2:
    angle = st.selectbox("Gaya penyampaian", ["Relatable dan emosional", "Mengejutkan tetapi masuk akal", "Hangat dan menenangkan", "Misterius dan bikin penasaran", "Lucu dan ringan"])

if st.button("✨ Generate Paket Produksi", type="primary", use_container_width=True):
    if not topic.strip():
        st.warning("Masukkan judul atau ide konten terlebih dahulu.")
    else:
        with st.spinner("Gemini sedang menyusun naskah, karakter, storyboard, dan prompt..."):
            data = ask_gemini(build_prompt(topic, category, angle, duration, scenes, visual_style, aspect))
        if data:
            st.session_state["production"] = data
            st.success("Paket produksi berhasil dibuat.")

data = st.session_state.get("production")
if data:
    st.divider()
    st.subheader("2. Hasil produksi")
    st.title(data.get("title", ""))
    tabs = st.tabs(["📝 Naskah", "🧍 Karakter", "🎞️ Storyboard", "🖼️ Prompt Gambar", "🎥 Prompt Video", "📲 Caption"])
    with tabs[0]:
        st.markdown("**Hook**")
        st.write(data.get("hook", ""))
        st.markdown("**Narasi lengkap**")
        st.text_area("Voice-over", data.get("narration", ""), height=250)
    with tabs[1]:
        for c in data.get("characters", []):
            st.markdown(f"**{c.get('name','Karakter')}**")
            st.write(c.get("description", ""))
    with tabs[2]:
        for s in data.get("scenes", []):
            with st.expander(f"Adegan {s.get('scene')} · {s.get('seconds')}"):
                st.markdown("**Narasi**")
                st.write(s.get("voiceover", ""))
                st.markdown("**Visual**")
                st.write(s.get("visual", ""))
    with tabs[3]:
        for s in data.get("scenes", []):
            st.markdown(f"**Adegan {s.get('scene')}**")
            st.text_area(f"Prompt gambar {s.get('scene')}", s.get("image_prompt", ""), height=130, key=f"img_{s.get('scene')}")
    with tabs[4]:
        for s in data.get("scenes", []):
            st.markdown(f"**Adegan {s.get('scene')}**")
            st.text_area(f"Prompt video {s.get('scene')}", s.get("video_prompt", ""), height=150, key=f"vid_{s.get('scene')}")
    with tabs[5]:
        st.write(data.get("caption", ""))
        st.write(" ".join(data.get("hashtags", [])))
    st.download_button(
        "⬇️ Download seluruh paket (JSON)",
        data=json.dumps(data, ensure_ascii=False, indent=2),
        file_name="faktamotion_production.json",
        mime="application/json",
        use_container_width=True
    )
    st.caption("Catatan: versi awal ini membuat naskah dan prompt visual. File gambar/video dibuat di layanan generator terpisah, lalu dirangkai di editor video.")

with st.expander("📌 Cara kerja versi awal"):
    st.markdown("""
    1. Masukkan API key Gemini pada sidebar.
    2. Isi ide/judul, kategori, dan gaya penyampaian.
    3. Tekan **Generate Paket Produksi**.
    4. Salin prompt gambar ke layanan pembuat gambar AI.
    5. Gunakan gambar tersebut di Google Flow dengan prompt video.
    6. Gabungkan klip, narasi, dan subtitle di CapCut.

    **Privasi:** jangan pernah memasukkan API key ke kolom publik, screenshot, atau repositori GitHub.
    """)
