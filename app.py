import json
import re
import streamlit as st

from modules.ai_router import generate_content


# =====================================================
# KONFIGURASI APLIKASI
# =====================================================

st.set_page_config(
    page_title="FaktaMotion AI Studio",
    page_icon="🎬",
    layout="wide"
)

MODEL_DEFAULTS = {
    "Gemini": "gemini-3.5-flash-lite",
    "OpenAI": "gpt-6-luna",
    "Claude": "claude-haiku-5-5"
}

KEY_LABELS = {
    "Gemini": "Gemini API Key",
    "OpenAI": "OpenAI API Key",
    "Claude": "Anthropic API Key"
}


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    max-width: 1250px;
}

.hero {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(120deg,#101b35,#263d67);
    color: white;
    margin-bottom: 20px;
}

.hero h1 {
    font-size: 2.3rem;
    margin: 0;
}

.hero p {
    opacity: .9;
    margin-top: 8px;
}

.section-title {
    font-size: 1.35rem;
    font-weight: 700;
    margin-top: 15px;
}

.small-note {
    font-size: .85rem;
    color: #888;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>🎬 FaktaMotion AI Studio</h1>
    <p>
    Complete AI Animation Production Studio
    <br>
    Create scripts, characters, storyboards,
    image prompts and Google Flow video prompts.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

if "production" not in st.session_state:
    st.session_state.production = None


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.header("⚙️ Pengaturan Studio")

    st.subheader("🤖 AI Provider")

    provider = st.selectbox(
        "Pilih AI",
        ["Gemini", "OpenAI", "Claude"]
    )

    api_key = st.text_input(
        KEY_LABELS[provider],
        type="password",
        help="API Key tidak akan ditampilkan."
    )

    model = st.text_input(
        "Nama Model",
        value=MODEL_DEFAULTS[provider],
        help="Nama model dapat diganti jika diperlukan."
    )

    if provider == "Gemini":
        st.caption("Provider: Google Gemini API")
    elif provider == "OpenAI":
        st.caption("Provider: OpenAI API")
    else:
        st.caption("Provider: Anthropic Claude API")

    st.info(
        "Jika API Key belum tersedia, provider tersebut "
        "belum bisa digunakan. Kamu tetap bisa memakai Gemini."
    )

    st.caption(
        "API Key dapat dimasukkan di sini atau disimpan "
        "melalui Streamlit Secrets."
    )

    st.divider()

    st.subheader("🎨 Pengaturan Visual")

    visual_style = st.selectbox(
        "Gaya visual",
        [
            "Animasi 2D minimalis, karakter sederhana, sinematik",
            "Kartun 2D lucu dan ekspresif",
            "Ilustrasi 2D editorial dengan tekstur lembut",
            "Animasi 3D stylized, bukan fotorealistis",
            "Anime 2D cinematic",
            "Motion graphic modern"
        ]
    )

    aspect = st.selectbox(
        "Format video",
        [
            "Vertikal 9:16",
            "Horizontal 16:9",
            "Persegi 1:1"
        ]
    )

    st.divider()

    st.subheader("⏱️ Durasi Produksi")

    duration_mode = st.selectbox(
        "Jenis video",
        [
            "YouTube Shorts (30 detik)",
            "YouTube Shorts (45 detik)",
            "YouTube Shorts (60 detik)",
            "Video pendek (1–3 menit)",
            "Video menengah (3–5 menit)",
            "Video panjang (8–10 menit)",
            "Dokumenter (15–20 menit)",
            "Atur sendiri"
        ]
    )

    duration_options = {
        "YouTube Shorts (30 detik)": 30,
        "YouTube Shorts (45 detik)": 45,
        "YouTube Shorts (60 detik)": 60,
        "Video pendek (1–3 menit)": 120,
        "Video menengah (3–5 menit)": 300,
        "Video panjang (8–10 menit)": 600,
        "Dokumenter (15–20 menit)": 1200
    }

    if duration_mode == "Atur sendiri":

        duration_seconds = st.number_input(
            "Durasi (detik)",
            min_value=15,
            max_value=1200,
            value=60,
            step=15
        )

    else:
        duration_seconds = duration_options[duration_mode]

    st.caption(
        f"Target durasi: {duration_seconds // 60} menit "
        f"{duration_seconds % 60} detik"
    )

    st.divider()

    scenes = st.slider(
        "Jumlah adegan",
        min_value=3,
        max_value=60,
        value=6
    )

    st.caption(
        "Untuk video panjang, produksi sebaiknya dibagi "
        "menjadi beberapa bagian."
    )


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def seconds_to_text(seconds):

    minutes = seconds // 60
    remaining = seconds % 60

    if minutes == 0:
        return f"{remaining} detik"

    if remaining == 0:
        return f"{minutes} menit"

    return f"{minutes} menit {remaining} detik"


def extract_json(text):

    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    start = text.find("{")
    end = text.rfind("}")

    if start >= 0 and end > start:
        text = text[start:end + 1]

    return json.loads(text)


# =====================================================
# AI ENGINE
# =====================================================

def ask_ai(prompt):

    try:

        response = generate_content(
            prompt=prompt,
            provider=provider,
            model=model.strip(),
            api_key=api_key
        )

        return extract_json(response or "")

    except json.JSONDecodeError:

        st.error(
            "AI menghasilkan jawaban yang bukan JSON valid. "
            "Coba generate ulang."
        )

        return None

    except Exception as e:

        st.error(f"Gagal menghubungi {provider}: {e}")

        st.info(
            "Periksa API Key, nama model, saldo atau kuota API, "
            "dan konfigurasi Streamlit."
        )

        return None


# =====================================================
# PROMPT GENERATOR
# =====================================================

def build_prompt(
    topic,
    category,
    angle,
    duration,
    scenes,
    visual_style,
    aspect
):

    duration_text = seconds_to_text(duration)

    return f"""
Kamu adalah sutradara animasi profesional,
penulis skenario, storyboard artist,
dan ahli produksi video AI.

TUGAS:
Buat paket produksi video lengkap dan orisinal.

TOPIK:
{topic}

KATEGORI:
{category}

GAYA PENYAMPAIAN:
{angle}

DURASI TARGET:
{duration_text}

JUMLAH ADEGAN:
{scenes}

GAYA VISUAL:
{visual_style}

FORMAT:
{aspect}


ATURAN NASKAH:

1. Gunakan bahasa Indonesia natural.
2. Jangan menggunakan kalimat kaku.
3. Buat hook kuat dalam 1-3 detik pertama.
4. Bangun rasa penasaran secara bertahap.
5. Setiap adegan harus memiliki fungsi cerita.
6. Hindari pengulangan informasi.
7. Akhiri dengan ending yang berkesan.
8. Jika relevan, tambahkan pertanyaan untuk komentar.
9. Jangan membuat klaim ilmiah yang tidak berdasar.
10. Sesuaikan panjang narasi dengan durasi target.


ATURAN KARAKTER:

1. Buat deskripsi karakter sedetail mungkin.
2. Tentukan usia visual karakter.
3. Tentukan bentuk wajah dan rambut.
4. Tentukan pakaian.
5. Tentukan warna pakaian.
6. Tentukan proporsi tubuh.
7. Tentukan ciri khas karakter.
8. Pertahankan desain yang sama di seluruh adegan.


ATURAN STORYBOARD:

1. Setiap adegan memiliki aksi visual yang jelas.
2. Hindari karakter diam terlalu lama.
3. Gunakan gerakan tubuh yang natural.
4. Tambahkan ekspresi wajah.
5. Tambahkan gerakan tangan jika diperlukan.
6. Jaga konsistensi lokasi.
7. Jaga konsistensi waktu dan pencahayaan.
8. Setiap adegan harus berhubungan dengan narasi.


ATURAN IMAGE PROMPT:

1. Gunakan bahasa Inggris.
2. Jelaskan karakter secara detail.
3. Jelaskan latar belakang.
4. Jelaskan pencahayaan.
5. Jelaskan komposisi kamera.
6. Pertahankan desain karakter.
7. Jangan menambahkan teks atau subtitle.


ATURAN VIDEO PROMPT GOOGLE FLOW:

Gunakan bahasa Inggris.

Setiap video prompt wajib menjelaskan:

- Character movement.
- Facial expression.
- Body movement.
- Hand movement.
- Camera movement.
- Camera angle.
- Lighting.
- Environment.
- Atmosphere.
- Motion continuity.
- Clip duration.

Tambahkan instruksi:

"Preserve the exact original character design,
face, hairstyle, clothing, body proportions,
and color palette. Do not redesign the character.
Avoid facial distortion, extra fingers,
body deformation, flickering, or sudden scene changes."


ATURAN DURASI:

- Total durasi narasi harus mendekati target.
- Bagi narasi secara proporsional ke setiap adegan.
- Jangan membuat semua adegan memiliki durasi yang sama
  jika kebutuhan cerita berbeda.
- Pastikan urutan waktu tidak bertabrakan.
- Jangan memotong kalimat narasi di tengah adegan.


FORMAT OUTPUT:

Keluarkan JSON valid tanpa markdown.

Struktur:

{{
    "title": "",
    "hook": "",
    "category": "",
    "duration": "{duration_text}",
    "caption": "",
    "hashtags": [],

    "characters": [
        {{
            "name": "",
            "description": "",
            "visual_identity": "",
            "clothing": "",
            "personality": ""
        }}
    ],

    "narration": "",

    "scenes": [
        {{
            "scene": 1,
            "seconds": "",
            "duration_seconds": 0,
            "voiceover": "",
            "visual": "",
            "character_action": "",
            "facial_expression": "",
            "camera_movement": "",
            "image_prompt": "",
            "video_prompt": ""
        }}
    ]
}}

Jumlah adegan HARUS tepat {scenes}.

Pastikan seluruh isi JSON valid.
Jangan menambahkan teks di luar JSON.
"""


# =====================================================
# MAIN INPUT
# =====================================================

st.subheader("1. 💡 Ide Konten")

col1, col2 = st.columns([2, 1])

with col1:

    topic = st.text_input(
        "Judul atau ide awal",
        placeholder="Contoh: Kenapa kita mengantuk saat bersama orang yang nyaman?"
    )

with col2:

    category = st.selectbox(
        "Kategori konten",
        [
            "Campuran fakta kehidupan",
            "Psikologi sehari-hari",
            "Hubungan",
            "Kebiasaan manusia",
            "Motivasi",
            "Fakta sosial",
            "Teknologi",
            "Edukasi",
            "Dokumenter"
        ]
    )

angle = st.selectbox(
    "Gaya penyampaian",
    [
        "Relatable dan emosional",
        "Mengejutkan tetapi masuk akal",
        "Hangat dan menenangkan",
        "Misterius dan bikin penasaran",
        "Lucu dan ringan",
        "Dokumenter informatif",
        "Storytelling cinematic"
    ]
)


# =====================================================
# GENERATE BUTTON
# =====================================================

st.divider()

if st.button(
    "✨ GENERATE PAKET PRODUKSI",
    type="primary",
    use_container_width=True
):

    if not topic.strip():

        st.warning(
            "Masukkan ide konten terlebih dahulu."
        )

    elif not model.strip():

        st.warning(
            "Nama model AI belum diisi."
        )

    else:

        prompt = build_prompt(
            topic,
            category,
            angle,
            duration_seconds,
            scenes,
            visual_style,
            aspect
        )

        with st.spinner(
            f"{provider} sedang membuat paket produksi..."
        ):

            data = ask_ai(prompt)

        if data:

            st.session_state.production = data

            st.success(
                "Paket produksi berhasil dibuat!"
            )

            st.rerun()


# =====================================================
# DISPLAY RESULT
# =====================================================

data = st.session_state.production

if data:

    st.divider()

    st.subheader("2. 🎬 Hasil Produksi")

    st.title(
        data.get("title", "Hasil Produksi")
    )

    st.info(
        f"Durasi target: {data.get('duration', '-')}"
    )

    tabs = st.tabs([
        "📝 Naskah",
        "🧍 Karakter",
        "🎞️ Storyboard",
        "🖼️ Prompt Gambar",
        "🎥 Prompt Video",
        "📲 Caption",
        "📦 Export"
    ])


    # =================================================
    # SCRIPT
    # =================================================

    with tabs[0]:

        st.markdown("### 🎣 Hook")

        st.write(
            data.get("hook", "")
        )

        st.markdown("### 🎙️ Narasi Lengkap")

        st.text_area(
            "Voice-over",
            data.get("narration", ""),
            height=350
        )


    # =================================================
    # CHARACTERS
    # =================================================

    with tabs[1]:

        st.markdown("### 🧍 Character Studio")

        for character in data.get("characters", []):

            with st.expander(
                character.get("name", "Karakter"),
                expanded=True
            ):

                st.write(
                    character.get("description", "")
                )

                st.markdown("**Visual Identity**")

                st.write(
                    character.get("visual_identity", "")
                )

                st.markdown("**Clothing**")

                st.write(
                    character.get("clothing", "")
                )

                st.markdown("**Personality**")

                st.write(
                    character.get("personality", "")
                )


    # =================================================
    # STORYBOARD
    # =================================================

    with tabs[2]:

        st.markdown("### 🎞️ Storyboard Studio")

        for scene in data.get("scenes", []):

            with st.expander(
                f"Adegan {scene.get('scene')} | "
                f"{scene.get('seconds')}"
            ):

                st.markdown("**Voice-over**")

                st.write(
                    scene.get("voiceover", "")
                )

                st.markdown("**Visual**")

                st.write(
                    scene.get("visual", "")
                )

                st.markdown("**Character Action**")

                st.write(
                    scene.get("character_action", "")
                )

                st.markdown("**Facial Expression**")

                st.write(
                    scene.get("facial_expression", "")
                )

                st.markdown("**Camera Movement**")

                st.write(
                    scene.get("camera_movement", "")
                )


    # =================================================
    # IMAGE PROMPTS
    # =================================================

    with tabs[3]:

        st.markdown("### 🖼️ Image Prompts")

        for scene in data.get("scenes", []):

            st.text_area(
                f"Prompt Gambar Adegan {scene.get('scene')}",
                scene.get("image_prompt", ""),
                height=180,
                key=f"image_{scene.get('scene')}"
            )


    # =================================================
    # VIDEO PROMPTS
    # =================================================

    with tabs[4]:

        st.markdown("### 🎥 Google Flow Video Prompts")

        for scene in data.get("scenes", []):

            st.text_area(
                f"Prompt Video Adegan {scene.get('scene')}",
                scene.get("video_prompt", ""),
                height=220,
                key=f"video_{scene.get('scene')}"
            )


    # =================================================
    # CAPTION
    # =================================================

    with tabs[5]:

        st.markdown("### 📲 Caption")

        st.text_area(
            "Caption",
            data.get("caption", ""),
            height=120
        )

        st.markdown("### Hashtags")

        st.write(
            " ".join(data.get("hashtags", []))
        )


    # =================================================
    # EXPORT
    # =================================================

    with tabs[6]:

        st.markdown("### 📦 Download Paket Produksi")

        json_data = json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        )

        st.download_button(
            "⬇️ Download JSON",
            data=json_data,
            file_name="faktamotion_production.json",
            mime="application/json",
            use_container_width=True
        )

        st.success(
            "Semua naskah, karakter, storyboard, "
            "dan prompt tersedia dalam satu file."
        )

        st.caption(
            "File gambar dan video tetap dibuat melalui "
            "generator visual seperti Google Flow."
        )


# =====================================================
# RESET PROJECT
# =====================================================

if data:

    st.divider()

    if st.button(
        "🗑️ Hapus hasil produksi dari sesi"
    ):

        st.session_state.production = None

        st.rerun()


# =====================================================
# GUIDE
# =====================================================

with st.expander("📌 Panduan penggunaan"):

    st.markdown("""
    ### Alur produksi FaktaMotion AI

    **1. Ide Konten**

    Masukkan topik video.

    **2. Pilih AI**

    Pilih Gemini, OpenAI, atau Claude.
    Masukkan API Key provider yang tersedia.

    **3. Generate**

    AI membuat naskah, karakter dan storyboard.

    **4. Character Studio**

    Periksa desain karakter agar konsisten.

    **5. Image Prompt**

    Gunakan prompt untuk membuat gambar karakter
    dan adegan.

    **6. Google Flow**

    Gunakan gambar sebagai referensi dan masukkan
    video prompt untuk membuat animasi.

    **7. Voice-over**

    Gunakan narasi untuk membuat suara AI.

    **8. CapCut**

    Gabungkan klip, suara, musik dan subtitle.

    **9. Publish**

    Upload hasil akhir ke YouTube, TikTok atau Reels.

    ---

    FaktaMotion AI adalah alat penyusun paket produksi.
    Pembuatan gambar, video, dan suara dilakukan melalui
    layanan AI masing-masing.
    """)
