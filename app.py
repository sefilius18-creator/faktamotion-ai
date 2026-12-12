import json
import re
import streamlit as st

from modules.ai_router import generate_content


# =====================================================
# CONFIGURATION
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
# CSS
# =====================================================

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    max-width: 1300px;
}

.hero {
    padding: 30px;
    border-radius: 18px;
    background: linear-gradient(120deg,#101b35,#263d67);
    color: white;
    margin-bottom: 22px;
}

.hero h1 {
    font-size: 2.3rem;
    margin: 0;
}

.hero p {
    opacity: .9;
    margin-top: 8px;
}

.metric-card {
    padding: 18px;
    border-radius: 14px;
    background: rgba(120,130,150,.10);
    margin-bottom: 10px;
}

.small-note {
    font-size: .85rem;
    color: #888;
}

.stProgress {
    margin-bottom: 12px;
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
    Viral Hook Engine · Script Analyzer · Character Lock · Motion Director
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
        type="password"
    )

    model = st.text_input(
        "Nama Model",
        value=MODEL_DEFAULTS[provider]
    )

    st.caption(f"Provider aktif: {provider}")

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
        f"Target: {duration_seconds // 60} menit "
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
        "Untuk video panjang, produksi sebaiknya dibagi menjadi beberapa bagian."
    )


# =====================================================
# HELPERS
# =====================================================

def seconds_to_text(seconds):

    minutes = int(seconds) // 60
    remaining = int(seconds) % 60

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

    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    end = text.rfind("}")

    if start >= 0 and end > start:
        text = text[start:end + 1]

    return json.loads(text)


def safe_list(value):
    return value if isinstance(value, list) else []


def safe_dict(value):
    return value if isinstance(value, dict) else {}


def score_value(value):

    try:
        return max(0, min(100, int(value)))
    except (TypeError, ValueError):
        return 0


def timestamp(seconds):

    seconds = int(seconds)
    minutes = seconds // 60
    remaining = seconds % 60

    return f"{minutes:02d}:{remaining:02d}"


def prepare_production(data, duration):

    data = safe_dict(data)

    data.setdefault("hook", "")
    data.setdefault("narration", "")
    data.setdefault("characters", [])
    data.setdefault("scenes", [])
    data.setdefault("hashtags", [])
    data.setdefault("caption", "")

    scenes_data = safe_list(data["scenes"])

    # Character identity lock
    characters = safe_list(data["characters"])

    for character in characters:

        character = safe_dict(character)

        identity = "\n".join([
            str(character.get("description", "")),
            str(character.get("visual_identity", "")),
            str(character.get("clothing", ""))
        ])

        character["locked_identity"] = identity.strip()

    # Scene preparation
    for index, scene in enumerate(scenes_data):

        scene = safe_dict(scene)

        scene.setdefault("scene", index + 1)
        scene.setdefault("duration_seconds", 0)
        scene.setdefault("voiceover", "")
        scene.setdefault("visual", "")
        scene.setdefault("character_action", "")
        scene.setdefault("facial_expression", "")
        scene.setdefault("camera_movement", "")
        scene.setdefault("image_prompt", "")
        scene.setdefault("video_prompt", "")

        scene.setdefault("motion_director", {})
        scene.setdefault("continuity_notes", "")

        scene["scene"] = index + 1

        scene["start_time"] = timestamp(
            sum(
                int(safe_dict(s).get("duration_seconds", 0) or 0)
                for s in scenes_data[:index]
            )
        )

        scene["end_time"] = timestamp(
            sum(
                int(safe_dict(s).get("duration_seconds", 0) or 0)
                for s in scenes_data[:index + 1]
            )
        )

        scene["duration_text"] = seconds_to_text(
            scene.get("duration_seconds", 0) or 0
        )

    data["characters"] = characters
    data["scenes"] = scenes_data

    data.setdefault("hook_options", [])
    data.setdefault("selected_hook", data["hook"])

    data.setdefault("quality_analysis", {})
    data.setdefault("production_notes", [])

    data["target_duration_seconds"] = duration

    return data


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

        result = extract_json(response or "")

        if not isinstance(result, dict):
            raise ValueError("Format hasil AI tidak sesuai.")

        return result

    except json.JSONDecodeError:

        st.error(
            "AI menghasilkan JSON yang tidak valid. Coba generate ulang."
        )

        return None

    except Exception as e:

        st.error(f"Gagal menghubungi {provider}: {e}")

        st.info(
            "Periksa API Key, nama model, kuota API, dan konfigurasi."
        )

        return None


# =====================================================
# MASTER PRODUCTION PROMPT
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
You are an expert animation film director,
viral short-form content strategist,
professional screenwriter, storyboard artist,
character designer, and AI video prompt engineer.

Create a complete professional animation production package.

TOPIC:
{topic}

CATEGORY:
{category}

STORYTELLING STYLE:
{angle}

TARGET DURATION:
{duration_text}

EXACT SCENE COUNT:
{scenes}

VISUAL STYLE:
{visual_style}

VIDEO FORMAT:
{aspect}


================================================
FEATURE 1: VIRAL HOOK ENGINE
================================================

Generate exactly 5 different hook alternatives.

Each hook must use a different psychological approach:

1. Curiosity gap.
2. Unexpected fact or contradiction.
3. Relatable everyday experience.
4. Emotional trigger.
5. Challenging question.

For every hook provide:

- text
- technique
- score from 0 to 100
- reason

Choose the strongest hook as selected_hook.

The hook must be short, natural, and suitable
for the first 1-3 seconds.

Do not promise that any hook will go viral.
Scores represent editorial estimates, not actual platform predictions.


================================================
FEATURE 2: SCRIPT QUALITY ANALYZER
================================================

Analyze the completed narration.

Provide scores from 0 to 100 for:

- hook_strength
- curiosity
- emotional_connection
- storytelling
- pacing
- clarity
- ending_strength

Calculate overall_score as a reasonable weighted
assessment of the above dimensions.

Also provide:

- strengths: list of strengths
- weaknesses: list of weaknesses
- improvements: specific improvement suggestions
- retention_risks: parts where viewers may lose interest
- recommended_revision: improved narration if necessary

Do not invent scientific facts.
Do not claim the scores predict actual views.


================================================
FEATURE 3: CHARACTER CONSISTENCY LOCK
================================================

Create detailed character identities.

For every character define:

- name
- age_visual
- description
- face_shape
- hairstyle
- eye_details
- body_proportions
- clothing
- clothing_colors
- accessories
- visual_identity
- personality

Create a detailed locked_identity in English.

This identity must remain identical in every scene.

Every image_prompt and video_prompt must include
the relevant character identity.

Do not randomly change:

- Face
- Hairstyle
- Clothing
- Body proportions
- Accessories
- Color palette

If multiple characters exist, distinguish their identities clearly.


================================================
FEATURE 4: SCENE MOTION DIRECTOR
================================================

Each scene must contain professional motion direction.

For every scene define:

- movement_type
- body_movement
- hand_movement
- facial_animation
- camera_angle
- camera_movement
- camera_speed
- background_motion
- lighting
- transition_in
- transition_out
- continuity_notes

Movement must feel natural and physically possible.

Avoid static scenes.

Do not use excessive camera movement.

Maintain continuity between adjacent scenes.

Every video prompt must explain:

1. Character movement.
2. Facial expression.
3. Body movement.
4. Hand movement.
5. Camera movement.
6. Camera angle.
7. Lighting.
8. Environment.
9. Atmosphere.
10. Motion continuity.
11. Clip duration.

Add this instruction to every video prompt:

"Preserve the exact original character design,
face, hairstyle, clothing, body proportions,
and color palette. Do not redesign the character.
Avoid facial distortion, extra fingers,
body deformation, flickering, or sudden scene changes."


================================================
STORY AND NARRATION RULES
================================================

1. Write natural Indonesian.
2. Create a strong opening.
3. Build curiosity gradually.
4. Every scene must advance the story.
5. Avoid repetitive information.
6. Use a memorable ending.
7. Include a comment question when appropriate.
8. Do not make unsupported scientific claims.
9. Narration must fit the target duration.
10. Divide narration naturally between scenes.
11. Do not cut sentences in the middle.
12. Each scene must have a clear visual purpose.

Estimate narration duration using natural Indonesian
voice-over pacing.

Total scene durations must add up to approximately
{duration} seconds.

The number of scenes must be exactly {scenes}.


================================================
IMAGE PROMPT RULES
================================================

Write image prompts in English.

Include:

- Exact locked character identity.
- Location.
- Background details.
- Lighting.
- Composition.
- Camera angle.
- Visual style.
- Aspect ratio.

Do not include text, subtitles, watermarks,
or random additional characters.


================================================
GOOGLE FLOW VIDEO PROMPT RULES
================================================

Write video prompts in English.

Prompts must be self-contained.

Each prompt must describe one coherent clip.

Specify duration and action.

Preserve the exact character identity.

Include motion continuity and camera direction.

Do not rely on instructions from previous prompts.


================================================
OUTPUT FORMAT
================================================

Return valid JSON only.
No markdown.
No text outside JSON.

Use exactly this structure:

{{
    "title": "",
    "hook": "",
    "selected_hook": "",
    "category": "",
    "duration": "{duration_text}",
    "caption": "",
    "hashtags": [],

    "hook_options": [
        {{
            "text": "",
            "technique": "",
            "score": 0,
            "reason": ""
        }}
    ],

    "quality_analysis": {{
        "overall_score": 0,
        "hook_strength": 0,
        "curiosity": 0,
        "emotional_connection": 0,
        "storytelling": 0,
        "pacing": 0,
        "clarity": 0,
        "ending_strength": 0,
        "strengths": [],
        "weaknesses": [],
        "improvements": [],
        "retention_risks": [],
        "recommended_revision": ""
    }},

    "characters": [
        {{
            "name": "",
            "age_visual": "",
            "description": "",
            "face_shape": "",
            "hairstyle": "",
            "eye_details": "",
            "body_proportions": "",
            "clothing": "",
            "clothing_colors": "",
            "accessories": "",
            "visual_identity": "",
            "personality": "",
            "locked_identity": ""
        }}
    ],

    "narration": "",

    "production_notes": [],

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
            "video_prompt": "",

            "motion_director": {{
                "movement_type": "",
                "body_movement": "",
                "hand_movement": "",
                "facial_animation": "",
                "camera_angle": "",
                "camera_movement": "",
                "camera_speed": "",
                "background_motion": "",
                "lighting": "",
                "transition_in": "",
                "transition_out": ""
            }},

            "continuity_notes": ""
        }}
    ]
}}

Important:
- Exactly 5 hook_options.
- Exactly {scenes} scenes.
- All required keys must exist.
- Keep JSON valid.
- Use empty strings rather than omitting required fields.
"""


# =====================================================
# INPUT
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
# GENERATE
# =====================================================

st.divider()

if st.button(
    "✨ GENERATE PAKET PRODUKSI",
    type="primary",
    use_container_width=True
):

    if not topic.strip():

        st.warning("Masukkan ide konten terlebih dahulu.")

    elif not model.strip():

        st.warning("Nama model AI belum diisi.")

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
            f"{provider} sedang membuat paket produksi lengkap..."
        ):

            result = ask_ai(prompt)

        if result:

            result = prepare_production(
                result,
                duration_seconds
            )

            st.session_state.production = result

            st.success(
                "Paket produksi berhasil dibuat!"
            )

            st.rerun()


# =====================================================
# DISPLAY
# =====================================================

data = st.session_state.production

if data:

    st.divider()

    st.subheader("2. 🎬 Hasil Produksi")

    st.title(data.get("title", "Hasil Produksi"))

    st.info(
        f"Target durasi: {data.get('duration', '-')}"
    )

    scenes_data = safe_list(data.get("scenes"))
    hooks_data = safe_list(data.get("hook_options"))
    characters_data = safe_list(data.get("characters"))

    quality = safe_dict(data.get("quality_analysis"))

    overall = score_value(
        quality.get("overall_score", 0)
    )

    # TOP METRICS

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Script Quality",
        f"{overall}/100"
    )

    c2.metric(
        "Jumlah Hook",
        len(hooks_data)
    )

    c3.metric(
        "Jumlah Karakter",
        len(characters_data)
    )

    c4.metric(
        "Jumlah Adegan",
        len(scenes_data)
    )

    tabs = st.tabs([
        "🚀 Viral Hook",
        "📊 Script Analyzer",
        "📝 Naskah",
        "🔒 Character Lock",
        "🎞️ Storyboard",
        "🎥 Motion Director",
        "🖼️ Image Prompts",
        "🎬 Google Flow",
        "📲 Caption",
        "📦 Export"
    ])


    # =================================================
    # TAB 1: VIRAL HOOK
    # =================================================

    with tabs[0]:

        st.subheader("🚀 Viral Hook Engine")

        st.caption(
            "Skor merupakan estimasi editorial, bukan jaminan viral."
        )

        selected_hook = data.get(
            "selected_hook",
            data.get("hook", "")
        )

        st.success("🏆 Rekomendasi Hook Terbaik")

        st.markdown(f"### {selected_hook}")

        for index, hook in enumerate(hooks_data):

            hook = safe_dict(hook)

            with st.expander(
                f"Hook {index + 1} — "
                f"{hook.get('technique', 'Strategi hook')}"
            ):

                st.write(hook.get("text", ""))

                score = score_value(
                    hook.get("score", 0)
                )

                st.metric(
                    "Hook Score",
                    f"{score}/100"
                )

                st.progress(score / 100)

                st.write(
                    hook.get("reason", "")
                )

        if st.button("Gunakan hook rekomendasi"):

            data["hook"] = selected_hook
            data["selected_hook"] = selected_hook

            st.session_state.production = data

            st.success("Hook utama diperbarui.")


    # =================================================
    # TAB 2: SCRIPT ANALYZER
    # =================================================

    with tabs[1]:

        st.subheader("📊 Script Quality Analyzer")

        st.metric(
            "Overall Quality Score",
            f"{overall}/100"
        )

        st.progress(overall / 100)

        metrics = [
            ("Hook Strength", "hook_strength"),
            ("Curiosity", "curiosity"),
            ("Emotional Connection", "emotional_connection"),
            ("Storytelling", "storytelling"),
            ("Pacing", "pacing"),
            ("Clarity", "clarity"),
            ("Ending Strength", "ending_strength")
        ]

        for label, key in metrics:

            score = score_value(
                quality.get(key, 0)
            )

            st.write(f"**{label}: {score}/100**")

            st.progress(score / 100)

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### ✅ Kekuatan")

            for item in safe_list(
                quality.get("strengths")
            ):
                st.write(f"• {item}")

            st.markdown("### ⚠️ Kelemahan")

            for item in safe_list(
                quality.get("weaknesses")
            ):
                st.write(f"• {item}")

        with col2:

            st.markdown("### 💡 Saran Perbaikan")

            for item in safe_list(
                quality.get("improvements")
            ):
                st.write(f"• {item}")

            st.markdown("### 📉 Risiko Retensi")

            for item in safe_list(
                quality.get("retention_risks")
            ):
                st.write(f"• {item}")

        st.divider()

        st.markdown("### ✍️ Rekomendasi Revisi")

        st.text_area(
            "Naskah hasil rekomendasi AI",
            quality.get("recommended_revision", ""),
            height=250,
            key="recommended_revision_display"
        )


    # =================================================
    # TAB 3: SCRIPT
    # =================================================

    with tabs[2]:

        st.subheader("📝 Naskah Produksi")

        st.markdown("### 🎣 Hook")

        st.write(data.get("hook", ""))

        st.markdown("### 🎙️ Narasi Lengkap")

        st.text_area(
            "Voice-over",
            data.get("narration", ""),
            height=350,
            key="narration_display"
        )


    # =================================================
    # TAB 4: CHARACTER LOCK
    # =================================================

    with tabs[3]:

        st.subheader("🔒 Character Consistency Lock")

        st.info(
            "Identitas visual ini menjadi acuan karakter "
            "untuk seluruh adegan."
        )

        for character in characters_data:

            character = safe_dict(character)

            with st.expander(
                f"🔐 {character.get('name', 'Karakter')}",
                expanded=True
            ):

                st.markdown("### Visual Identity")

                st.write(
                    character.get("visual_identity", "")
                )

                st.markdown("### Locked Identity")

                st.text_area(
                    "Identitas karakter terkunci",
                    character.get("locked_identity", ""),
                    height=180,
                    key=f"locked_{character.get('name', 'character')}"
                )

                details = [
                    ("Usia visual", "age_visual"),
                    ("Deskripsi", "description"),
                    ("Bentuk wajah", "face_shape"),
                    ("Rambut", "hairstyle"),
                    ("Mata", "eye_details"),
                    ("Proporsi tubuh", "body_proportions"),
                    ("Pakaian", "clothing"),
                    ("Warna pakaian", "clothing_colors"),
                    ("Aksesori", "accessories"),
                    ("Kepribadian", "personality")
                ]

                for label, key in details:

                    st.markdown(f"**{label}**")

                    st.write(character.get(key, ""))


    # =================================================
    # TAB 5: STORYBOARD
    # =================================================

    with tabs[4]:

        st.subheader("🎞️ Storyboard Studio")

        total_seconds = 0

        for scene in scenes_data:

            scene = safe_dict(scene)

            duration = int(
                scene.get("duration_seconds", 0) or 0
            )

            total_seconds += duration

            title = (
                f"Adegan {scene.get('scene')} | "
                f"{scene.get('start_time', '')}–"
                f"{scene.get('end_time', '')}"
            )

            with st.expander(title):

                st.write(
                    f"Durasi: {scene.get('duration_text', '-')}"
                )

                st.markdown("**Voice-over**")

                st.write(scene.get("voiceover", ""))

                st.markdown("**Visual**")

                st.write(scene.get("visual", ""))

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

                st.markdown("**Continuity Notes**")

                st.write(
                    scene.get("continuity_notes", "")
                )

        st.divider()

        st.metric(
            "Total Durasi Adegan",
            seconds_to_text(total_seconds)
        )

        target = data.get("target_duration_seconds", 0)

        if target and total_seconds != target:

            difference = total_seconds - target

            st.warning(
                f"Durasi adegan berbeda {abs(difference)} detik "
                "dari target. Periksa kembali pembagian durasi."
            )

        else:

            st.success("Durasi adegan sesuai target.")


    # =================================================
    # TAB 6: MOTION DIRECTOR
    # =================================================

    with tabs[5]:

        st.subheader("🎥 Scene Motion Director")

        for scene in scenes_data:

            scene = safe_dict(scene)

            motion = safe_dict(
                scene.get("motion_director")
            )

            with st.expander(
                f"Motion Direction — Scene {scene.get('scene')}",
                expanded=False
            ):

                fields = [
                    ("Movement Type", "movement_type"),
                    ("Body Movement", "body_movement"),
                    ("Hand Movement", "hand_movement"),
                    ("Facial Animation", "facial_animation"),
                    ("Camera Angle", "camera_angle"),
                    ("Camera Movement", "camera_movement"),
                    ("Camera Speed", "camera_speed"),
                    ("Background Motion", "background_motion"),
                    ("Lighting", "lighting"),
                    ("Transition In", "transition_in"),
                    ("Transition Out", "transition_out")
                ]

                for label, key in fields:

                    st.markdown(f"**{label}**")

                    st.write(motion.get(key, ""))

                st.markdown("**Continuity Notes**")

                st.write(
                    scene.get("continuity_notes", "")
                )


    # =================================================
    # TAB 7: IMAGE PROMPTS
    # =================================================

    with tabs[6]:

        st.subheader("🖼️ Image Prompts")

        for scene in scenes_data:

            st.text_area(
                f"Image Prompt — Scene {scene.get('scene')}",
                scene.get("image_prompt", ""),
                height=220,
                key=f"image_{scene.get('scene')}"
            )


    # =================================================
    # TAB 8: GOOGLE FLOW
    # =================================================

    with tabs[7]:

        st.subheader("🎬 Google Flow Video Prompts")

        st.info(
            "Setiap prompt dibuat mandiri agar dapat "
            "digunakan sebagai klip terpisah."
        )

        for scene in scenes_data:

            with st.expander(
                f"Google Flow — Scene {scene.get('scene')}",
                expanded=False
            ):

                st.write(
                    f"Durasi: {scene.get('duration_text', '-')}"
                )

                st.text_area(
                    "Video Prompt",
                    scene.get("video_prompt", ""),
                    height=300,
                    key=f"video_{scene.get('scene')}"
                )


    # =================================================
    # TAB 9: CAPTION
    # =================================================

    with tabs[8]:

        st.subheader("📲 Caption Studio")

        st.text_area(
            "Caption",
            data.get("caption", ""),
            height=150,
            key="caption_display"
        )

        st.markdown("### Hashtags")

        hashtags = safe_list(
            data.get("hashtags")
        )

        st.write(" ".join(hashtags))


    # =================================================
    # TAB 10: EXPORT
    # =================================================

    with tabs[9]:

        st.subheader("📦 Export Production Package")

        json_data = json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        )

        st.download_button(
            "⬇️ Download Full Production JSON",
            data=json_data,
            file_name="faktamotion_full_production.json",
            mime="application/json",
            use_container_width=True
        )

        st.success(
            "Paket produksi mencakup hook, analisis naskah, "
            "karakter, storyboard, motion direction, "
            "image prompts, dan video prompts."
        )

        st.download_button(
            "⬇️ Download Narration TXT",
            data=data.get("narration", ""),
            file_name="faktamotion_narration.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download Google Flow Prompts TXT",
            data="\n\n".join([
                f"SCENE {scene.get('scene')}:\n"
                f"{scene.get('video_prompt', '')}"
                for scene in scenes_data
            ]),
            file_name="faktamotion_google_flow_prompts.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.caption(
            "Pembuatan gambar, video, dan audio tetap dilakukan "
            "melalui layanan generator masing-masing."
        )


# =====================================================
# RESET
# =====================================================

if data:

    st.divider()

    if st.button("🗑️ Hapus hasil produksi"):

        st.session_state.production = None

        st.rerun()


# =====================================================
# GUIDE
# =====================================================

with st.expander("📌 Panduan FaktaMotion AI Studio"):

    st.markdown("""
    ### Alur produksi

    **1. Ide Konten**

    Masukkan topik video.

    **2. Viral Hook Engine**

    Periksa lima pilihan hook dan pilih yang paling kuat.

    **3. Script Quality Analyzer**

    Periksa kualitas naskah dan risiko penonton meninggalkan video.

    **4. Character Consistency Lock**

    Gunakan identitas karakter yang sama untuk semua gambar.

    **5. Storyboard**

    Periksa alur visual dan durasi setiap adegan.

    **6. Scene Motion Director**

    Gunakan arahan gerakan untuk membuat animasi lebih natural.

    **7. Image Prompts**

    Gunakan untuk membuat gambar referensi.

    **8. Google Flow**

    Masukkan video prompt untuk membuat klip animasi.

    **9. CapCut**

    Gabungkan klip, narasi, musik, dan subtitle.

    **10. Publish**

    Upload hasil akhir ke YouTube, TikTok, atau Reels.

    ---

    Catatan:
    Skor hook dan kualitas adalah penilaian AI,
    bukan jaminan performa atau viralitas.

    FaktaMotion AI Studio menyusun paket produksi.
    Pembuatan gambar, video, dan audio tetap menggunakan
    layanan generator masing-masing.
    """)
