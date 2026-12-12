import json
import re
import streamlit as st
from modules.ai_router import generate_content

st.set_page_config(page_title="FaktaMotion AI Studio", page_icon="🎬", layout="wide")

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

st.markdown("""
<style>
.block-container {padding-top:1.5rem; max-width:1300px;}
.hero {padding:30px; border-radius:18px; background:linear-gradient(120deg,#101b35,#263d67); color:white; margin-bottom:22px;}
.hero h1 {font-size:2.3rem; margin:0;}
.hero p {opacity:.9; margin-top:8px;}
.stProgress {margin-bottom:12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎬 FaktaMotion AI Studio</h1>
<p>Complete AI Animation Production Studio<br>
Viral Hook Engine · Script Analyzer · Character Lock · Motion Director</p>
</div>
""", unsafe_allow_html=True)

if "production" not in st.session_state:
    st.session_state.production = None


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("⚙️ Pengaturan Studio")
    st.subheader("🤖 AI Provider")
    provider = st.selectbox("Pilih AI", ["Gemini", "OpenAI", "Claude"])
    api_key = st.text_input(KEY_LABELS[provider], type="password")
    model = st.text_input("Nama Model", value=MODEL_DEFAULTS[provider])
    st.caption(f"Provider aktif: {provider}")
    st.divider()

    st.subheader("🎨 Pengaturan Visual")
    st.selectbox(
        "Gaya visual JIKAVERSE",
        ["Animasi 2D minimalis — IDENTITAS CHANNEL"],
        disabled=True
    )
    visual_style = "Animasi 2D minimalis, clean line art, karakter sederhana dan ekspresif, warna pastel hangat, gerakan halus, komposisi bersih. Dilarang berubah menjadi 3D, anime, atau fotorealistis."
    st.caption("Identitas visual dikunci agar semua video JIKAVERSE konsisten.")
    aspect = st.selectbox("Format video", [
        "Vertikal 9:16", "Horizontal 16:9", "Persegi 1:1"
    ])

    st.divider()
    st.subheader("⏱️ Durasi Produksi")
    duration_mode = st.selectbox("Jenis video", [
        "YouTube Shorts (30 detik)", "YouTube Shorts (45 detik)",
        "YouTube Shorts (60 detik)", "Video pendek (1–3 menit)",
        "Video menengah (3–5 menit)", "Video panjang (8–10 menit)",
        "Dokumenter (15–20 menit)", "Atur sendiri"
    ])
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
            "Durasi (detik)", min_value=15, max_value=1200,
            value=60, step=15
        )
    else:
        duration_seconds = duration_options[duration_mode]
    st.caption(
        f"Target: {duration_seconds // 60} menit {duration_seconds % 60} detik"
    )
    st.divider()
    scenes = st.slider("Jumlah adegan", 3, 60, 6)
    st.caption("Untuk video panjang, produksi sebaiknya dibagi menjadi beberapa bagian.")


# ---------------- HELPERS ----------------
def seconds_to_text(seconds):
    seconds = int(seconds)
    minutes, remaining = divmod(seconds, 60)
    if minutes == 0:
        return f"{remaining} detik"
    if remaining == 0:
        return f"{minutes} menit"
    return f"{minutes} menit {remaining} detik"


def timestamp(seconds):
    minutes, remaining = divmod(int(seconds), 60)
    return f"{minutes:02d}:{remaining:02d}"


def extract_json(raw):
    raw = (raw or "").strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.I)
    raw = re.sub(r"\s*```$", "", raw)
    start, end = raw.find("{"), raw.rfind("}")
    if start >= 0 and end > start:
        raw = raw[start:end + 1]
    return json.loads(raw)


def safe_list(value):
    return value if isinstance(value, list) else []


def safe_dict(value):
    return value if isinstance(value, dict) else {}


def score_value(value):
    try:
        return max(0, min(100, int(float(value))))
    except (TypeError, ValueError):
        return 0


def prepare_production(data, duration):
    data = safe_dict(data)
    defaults = {
        "hook": "", "selected_hook": "", "narration": "",
        "characters": [], "scenes": [], "hashtags": [],
        "caption": "", "hook_options": [], "quality_analysis": {},
        "production_notes": []
    }
    for key, value in defaults.items():
        data.setdefault(key, value)
    if not data["selected_hook"]:
        data["selected_hook"] = data["hook"]

    for character in safe_list(data["characters"]):
        if not isinstance(character, dict):
            continue
        identity = "\n".join(filter(None, [
            str(character.get("description", "")),
            str(character.get("visual_identity", "")),
            str(character.get("clothing", ""))
        ]))
        character["locked_identity"] = (
            str(character.get("locked_identity", "")).strip() or identity
        )

    elapsed = 0
    scenes_list = safe_list(data["scenes"])
    for index, scene in enumerate(scenes_list):
        if not isinstance(scene, dict):
            scenes_list[index] = {}
            scene = scenes_list[index]
        try:
            seconds = max(0, int(scene.get("duration_seconds", 0) or 0))
        except (TypeError, ValueError):
            seconds = 0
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
        scene["duration_seconds"] = seconds
        scene["start_time"] = timestamp(elapsed)
        elapsed += seconds
        scene["end_time"] = timestamp(elapsed)
        scene["duration_text"] = seconds_to_text(seconds)

    data["scenes"] = scenes_list
    data["target_duration_seconds"] = duration

    # A single visual bible is shared by every scene in this production.
    bible = safe_dict(data.get("visual_bible"))
    # Clean common model-generated noise before locking the visual bible.
    for _key in ("location", "time_of_day", "background", "lighting", "color_palette", "visual_style"):
        if isinstance(bible.get(_key), str):
            bible[_key] = re.sub(r"\b2rina-style\b", "minimalist", bible[_key], flags=re.I)
            bible[_key] = re.sub(r"\s+", " ", bible[_key]).strip()
    bible.setdefault("location", "Satu kamar kerja sederhana yang sama di seluruh adegan")
    bible.setdefault("time_of_day", "Sore hari pada satu momen waktu yang tetap")
    bible.setdefault("background", "Meja kayu, laptop, ponsel, kursi, rak sederhana, dan lampu meja; tata letak tetap")
    bible.setdefault("lighting", "Pencahayaan pastel hangat yang konsisten dari awal sampai akhir; tidak berubah menjadi pagi atau malam")
    bible.setdefault("color_palette", "Pastel hangat, krem, beige, abu-abu lembut, navy, aksen warna secukupnya")
    bible.setdefault("visual_style", "2D minimalis dengan clean line art, bentuk sederhana, ekspresi jelas, tanpa tekstur 3D")
    bible.setdefault("continuity_rules", [
        "Gunakan satu lokasi, satu waktu, dan satu kondisi pencahayaan yang sama pada semua adegan.",
        "Tetapkan peta ruang: posisi furnitur utama tidak berpindah dan orientasi ruangan tidak terbalik.",
        "Pertahankan arah layar/kamera dan garis pandang; jangan mirror atau flip layout.",
        "Perubahan posisi karakter harus berkesinambungan dari adegan sebelumnya.",
        "Jangan mengubah desain karakter, pakaian, warna, proporsi, atau aksesori.",
        "Gerakan kamera sederhana dan halus; hindari fast spin, whip pan, dan zoom ekstrem.",
        "Jangan menambahkan karakter, objek utama, tulisan, atau logo yang tidak diminta."
    ])
    data["visual_bible"] = bible

    style_lock = (
        "JIKAVERSE VISUAL STYLE LOCK: minimalist 2D animation, clean simple line art, "
        "warm pastel color palette, flat 2D illustration, expressive readable poses, "
        "subtle smooth animation. Absolutely no 3D, no photorealism, no anime, "
        "no style switching. "
    )
    location_lock = (
        f"MASTER LOCATION: {bible.get('location')}. "
        f"TIME: {bible.get('time_of_day')}. "
        f"FIXED BACKGROUND: {bible.get('background')}. "
        f"LIGHTING: {bible.get('lighting')}. "
        f"COLOR PALETTE: {bible.get('color_palette')}. "
        "Keep the same room layout, furniture positions, and environment in every scene. "
    )
    continuity_lock = (
        "MASTER SCENE CONTINUITY LOCK: Treat every clip as consecutive shots from ONE "
        "continuous 2D animated film. Keep the exact same room geometry, furniture map, "
        "object scale, wall and window positions, and background orientation. Never mirror, "
        "flip, rearrange, replace, or relocate set pieces. TIME LOCK: one fixed moment of "
        "the day for the entire video; no time-lapse or progression from afternoon to "
        "sunset/night/morning. LIGHTING LOCK: identical light direction, warmth, exposure, "
        "and shadow softness in every clip. CAMERA AXIS LOCK: maintain the same room "
        "screen direction and spatial geography; only change shot size or use a subtle "
        "push-in/pan when specified. CHARACTER CONTINUITY: preserve exact identity, outfit, "
        "body proportions, and screen direction. Character position may change only as "
        "explicitly described. No teleporting, prop changes, or extra characters. Gentle "
        "camera only; no fast spin, whip pan, or extreme zoom. "
    )

    character_lock = " ".join(
        str(c.get("locked_identity", "")).strip()
        for c in safe_list(data.get("characters"))
        if isinstance(c, dict) and str(c.get("locked_identity", "")).strip()
    )

    # Rebuild every Google Flow prompt from canonical app data. Never trust
    # pre-existing AI lock blocks: they may contradict the storyboard or character.
    previous_scene_state = "The character begins at the opening position defined by this storyboard."
    validation = {
        "character_lock": bool(character_lock),
        "scene_count": len(scenes_list),
        "storyboard_driven_prompts": True,
        "fixed_visual_bible": all(bool(str(bible.get(k, "")).strip()) for k in (
            "location", "time_of_day", "background", "lighting", "color_palette", "visual_style"
        )),
        "duration_seconds": sum(int(x.get("duration_seconds", 0) or 0) for x in scenes_list),
        "warnings": []
    }
    if not character_lock:
        validation["warnings"].append("Character Lock kosong; karakter tidak dapat dikunci secara spesifik.")
    if not scenes_list:
        validation["warnings"].append("Storyboard belum memiliki adegan.")

    for scene_index, scene in enumerate(scenes_list):
        scene_number = scene_index + 1
        visual = str(scene.get("visual", "")).strip()
        action = str(scene.get("character_action", "")).strip()
        expression = str(scene.get("facial_expression", "")).strip()
        camera = str(scene.get("camera_movement", "")).strip()
        notes = str(scene.get("continuity_notes", "")).strip()
        motion = safe_dict(scene.get("motion_director"))
        body = str(motion.get("body_movement", "")).strip()
        hands = str(motion.get("hand_movement", "")).strip()
        angle = str(motion.get("camera_angle", "")).strip()
        seconds = int(scene.get("duration_seconds", 0) or 0)

        scene_anchor = (
            f"SCENE SPATIAL ANCHOR — SCENE {scene_number}. "
            f"Storyboard visual: {visual or 'Follow the described character action.'} "
            f"Exact character action: {action or 'Use a restrained natural action consistent with the visual.'} "
            f"Facial expression: {expression or 'Natural, subtle expression.'} "
            f"Camera: {camera or 'Stable medium shot.'} "
            f"Continuity note: {notes or 'Preserve spatial and prop continuity.'} "
            f"Previous scene ending state: {previous_scene_state} "
            "Do not substitute, reorder, or invent a different action or location."
        )
        scene["continuity_anchor"] = scene_anchor

        prompt_parts = [
            "Create one standalone clip for a minimalist 2D animated film.",
            f"CLIP: Scene {scene_number}; duration exactly {seconds} seconds; aspect ratio {data.get('aspect_ratio', 'vertical 9:16')}.",
            f"JIKAVERSE VISUAL STYLE LOCK: {bible.get('visual_style')}. Clean line art, flat 2D illustration, warm pastel colors. No 3D, photorealism, anime, style switching, text, subtitles, watermark, or logo.",
            f"MASTER LOCATION LOCK: {bible.get('location')}. TIME LOCK: {bible.get('time_of_day')}. FIXED BACKGROUND: {bible.get('background')}. LIGHTING LOCK: {bible.get('lighting')}. COLOR PALETTE: {bible.get('color_palette')}.",
            "MASTER SCENE CONTINUITY LOCK: Keep identical room geometry, furniture positions, object scale, wall/window positions, background orientation, light direction, warmth, exposure, and shadow softness. Never mirror, flip, rearrange, or relocate the set. Maintain the same camera geography and screen direction. No teleporting, prop changes, extra characters, or sudden scene changes.",
        ]
        if character_lock:
            prompt_parts.append("CHARACTER IDENTITY LOCK — sole canonical design; reproduce exactly, without redesign: " + character_lock)
        prompt_parts.extend([
            scene_anchor,
            f"ACTION TO ANIMATE: {action or visual or 'Animate the storyboard pose naturally.'}",
            f"VISUAL COMPOSITION: {visual or 'Show the storyboard action clearly in the established room.'}",
            f"BODY MOVEMENT: {body or action or 'Subtle natural movement.'} HAND MOVEMENT: {hands or 'Natural hand movement only when required by the action.'}",
            f"FACIAL ANIMATION: {expression or 'Subtle readable expression consistent with the action.'}",
            f"CAMERA: {angle or 'Medium shot'}. {camera or 'Static camera with a gentle push-in only if needed.'} Camera movement must be slow and restrained.",
            f"SCENE CONTINUITY: {notes or 'End in a physically plausible position that can connect to the next storyboard scene.'}",
            "Avoid facial distortion, extra fingers, malformed hands, body deformation, flicker, inconsistent clothing, and inconsistent character proportions. No voice-over text or dialogue captions.",
        ])
        scene["video_prompt"] = "\n\n".join(prompt_parts)
        previous_scene_state = (
            f"At the end of Scene {scene_number}, character/props are in this state: "
            f"{action or visual or 'the described pose'}. The next clip must begin from this state unless its storyboard explicitly describes a transition."
        )

    data["production_validation"] = validation

    quality = safe_dict(data["quality_analysis"])
    quality.setdefault("recommended_revision", "")
    quality.setdefault("scene_analysis", [])
    data["quality_analysis"] = quality
    return data


# ---------------- AI ----------------
def ask_ai(prompt):
    try:
        raw = generate_content(
            prompt=prompt, provider=provider,
            model=model.strip(), api_key=api_key
        )
        result = extract_json(raw or "")
        if not isinstance(result, dict):
            raise ValueError("Format hasil AI tidak sesuai.")
        return result
    except json.JSONDecodeError:
        st.error("AI menghasilkan JSON tidak valid. Silakan coba lagi.")
    except Exception as error:
        st.error(f"Gagal menghubungi {provider}: {error}")
        st.info("Periksa API Key, nama model, kuota API, dan konfigurasi.")
    return None


# ---------------- PRODUCTION PROMPT ----------------
def build_prompt(topic, category, angle, duration, scene_count, style, aspect_ratio):
    duration_text = seconds_to_text(duration)
    return f"""
You are an expert animation director, viral content strategist,
Indonesian screenwriter, storyboard artist, character designer,
and AI video prompt engineer.

TOPIC: {topic}
CATEGORY: {category}
STYLE: {angle}
TARGET DURATION: {duration_text} ({duration} seconds)
EXACT SCENE COUNT: {scene_count}
VISUAL STYLE: {style}
ASPECT RATIO: {aspect_ratio}

JIKAVERSE BRAND LOCK — NON-NEGOTIABLE:
The channel's permanent visual identity is MINIMALIST 2D ANIMATION.
Use clean line art, simple shapes, warm pastel colors, expressive faces,
flat 2D illustration, and subtle smooth movement.
Never use 3D, photorealism, anime, mixed styles, or style changes.
Create ONE master location for this story (for this topic, a simple cozy
workspace/bedroom is preferred). Define its exact layout, furniture,
background objects, time of day, lighting, and color palette in visual_bible.
Every scene must remain in this same location with the same layout and props.
Choose ONE fixed moment of the day and ONE fixed lighting condition; never describe
light or time as progressing (for example, no afternoon turning into sunset).
Define a stable spatial map for the main furniture and window. Keep camera screen
direction consistent; never mirror or flip the room. For each scene specify the
character starting position, movement, ending position, and props touched. The next
scene must begin from a physically plausible continuation of the previous scene.
Only change framing, character pose, expression, and small story-relevant actions.
Do not switch between desk, sofa, kitchen, outdoor, or another room unless
the story explicitly requires it.

CAMERA RULES:
Prefer static shot, gentle pan, or slow push-in. Avoid fast spin,
whip pan, extreme zoom, sudden cuts, and physically impossible movement.

LANGUAGE REGISTER LOCK:
Preserve the user's chosen conversational register throughout narration
and recommended_revision. If the style is casual and uses "lu", "gue",
or "nggak", do not silently change it to formal "kamu/Anda".
Keep pronouns and slang consistent from beginning to end.

FACTUALITY:
Use natural Indonesian. Do not invent scientific, medical, historical,
or statistical facts. Mark uncertain claims carefully. Scores are
editorial estimates, not predictions of views or virality.

FEATURE 1 — VIRAL HOOK:
Create exactly 5 hooks with different techniques:
curiosity gap, unexpected contradiction, relatable experience,
emotional trigger, challenging question.
Each has text, technique, score 0-100, reason.
Choose the strongest as selected_hook. Keep it suitable for first 1-3 seconds.

FEATURE 2 — SCRIPT QUALITY ANALYZER:
Analyze the completed narration. Score 0-100:
hook_strength, curiosity, emotional_connection, storytelling,
pacing, clarity, ending_strength, plus overall_score.
Provide at least 3 specific strengths, 3 weaknesses, 3 actionable
improvements, and retention_risks identifying exact scenes or sentences.

SCENE ANALYSIS:
For EVERY scene, create an entry with scene_number, problem,
retention_risk, improvement.

AUTOMATIC SCRIPT REWRITER:
You MUST fill recommended_revision with the COMPLETE improved
Indonesian voice-over narration. It must NOT be empty.
Start with selected_hook EXACTLY. Preserve topic and message.
Improve weak sentences, transitions, curiosity, and emotional connection.
Create a memorable ending. Fit target duration. No commentary or notes:
only the narration text.

FEATURE 3 — CHARACTER LOCK:
For every character include name, age_visual, description, face_shape,
hairstyle, eye_details, body_proportions, clothing, clothing_colors,
accessories, visual_identity, personality, locked_identity.
Write locked_identity in detailed English. Keep face, hair, clothes,
proportions, accessories, and colors identical in all scenes.
Include relevant identity in every image_prompt and video_prompt.

FEATURE 4 — MOTION DIRECTOR:
Every scene includes movement_type, body_movement, hand_movement,
facial_animation, camera_angle, camera_movement, camera_speed,
background_motion, lighting, transition_in, transition_out,
continuity_notes. Motion must be natural and physically possible.

Every video_prompt describes action, facial/body/hand movement,
camera angle and movement, lighting, environment, atmosphere,
continuity, and clip duration. Include a SCENE SPATIAL ANCHOR: character start
position, action, end position, props touched, and plausible continuity from the
previous scene. State that time, lighting, room layout, and camera geography are
fixed throughout the production; never mirror the room. Append:
"Preserve the exact original character design, face, hairstyle,
clothing, body proportions, and color palette. Do not redesign the
character. Avoid facial distortion, extra fingers, body deformation,
flickering, or sudden scene changes."

STORY:
Strong opening using selected_hook. Build curiosity gradually.
Every scene advances the story. Avoid repetition and unsupported claims.
Divide narration naturally; do not cut sentences mid-way.
Natural Indonesian voice-over pacing. Total scene duration approximately
{duration} seconds. Exactly {scene_count} scenes.

IMAGE PROMPTS:
English. Every prompt MUST independently include the complete locked
character identity (when the character appears), exact master location,
fixed background/layout, time of day, lighting, color palette,
composition, camera angle, minimalist 2D style, and aspect ratio.
No text, subtitles, watermarks, or random extra characters.

GOOGLE FLOW:
English, self-contained prompts for separate clips. Every prompt MUST
repeat the full character identity (when present) and the complete master
location/background/time/style lock. Include exact action, body and hand
movement, facial expression, gentle camera direction, lighting, atmosphere,
duration, and continuity. Never write "same as previous scene"; each prompt
must stand alone. No voice-over text inside the video prompt.

Return valid JSON only, no markdown, with this structure:
{{
 "title":"","hook":"","selected_hook":"","category":"",
 "duration":"{duration_text}","caption":"","hashtags":[],
 "visual_bible":{{"location":"","time_of_day":"","background":"",
   "lighting":"","color_palette":"","visual_style":"",
   "continuity_rules":[]}},
 "hook_options":[{{"text":"","technique":"","score":0,"reason":""}}],
 "quality_analysis":{{
   "overall_score":0,"hook_strength":0,"curiosity":0,
   "emotional_connection":0,"storytelling":0,"pacing":0,
   "clarity":0,"ending_strength":0,
   "strengths":[],"weaknesses":[],"improvements":[],
   "retention_risks":[],
   "scene_analysis":[{{"scene_number":1,"problem":"",
     "retention_risk":"","improvement":""}}],
   "recommended_revision":""
 }},
 "characters":[{{"name":"","age_visual":"","description":"",
   "face_shape":"","hairstyle":"","eye_details":"",
   "body_proportions":"","clothing":"","clothing_colors":"",
   "accessories":"","visual_identity":"","personality":"",
   "locked_identity":""}}],
 "narration":"","production_notes":[],
 "scenes":[{{"scene":1,"seconds":"","duration_seconds":0,
   "voiceover":"","visual":"","character_action":"",
   "facial_expression":"","camera_movement":"","image_prompt":"",
   "video_prompt":"","motion_director":{{
     "movement_type":"","body_movement":"","hand_movement":"",
     "facial_animation":"","camera_angle":"","camera_movement":"",
     "camera_speed":"","background_motion":"","lighting":"",
     "transition_in":"","transition_out":""
   }},"continuity_notes":""}}]
}}
Exactly 5 hook_options and exactly {scene_count} scenes.
scene_analysis must contain one entry per scene.
recommended_revision must contain the complete revised narration.
"""


# ---------------- INPUT ----------------
st.subheader("1. 💡 Ide Konten")
col1, col2 = st.columns([2, 1])
with col1:
    topic = st.text_input(
        "Judul atau ide awal",
        placeholder="Contoh: Kenapa kita mengantuk saat bersama orang yang nyaman?"
    )
with col2:
    category = st.selectbox("Kategori konten", [
        "Campuran fakta kehidupan", "Psikologi sehari-hari",
        "Hubungan", "Kebiasaan manusia", "Motivasi",
        "Fakta sosial", "Teknologi", "Edukasi", "Dokumenter"
    ])
angle = st.selectbox("Gaya penyampaian", [
    "Relatable dan emosional", "Mengejutkan tetapi masuk akal",
    "Hangat dan menenangkan", "Misterius dan bikin penasaran",
    "Lucu dan ringan", "Dokumenter informatif", "Storytelling cinematic"
])

st.divider()
if st.button("✨ GENERATE PAKET PRODUKSI", type="primary", use_container_width=True):
    if not topic.strip():
        st.warning("Masukkan ide konten terlebih dahulu.")
    elif not model.strip():
        st.warning("Nama model AI belum diisi.")
    else:
        prompt = build_prompt(
            topic, category, angle, duration_seconds,
            scenes, visual_style, aspect
        )
        with st.spinner(f"{provider} sedang membuat paket produksi lengkap..."):
            result = ask_ai(prompt)
        if result:
            st.session_state.production = prepare_production(
                result, duration_seconds
            )
            st.success("Paket produksi berhasil dibuat!")
            st.rerun()


# ---------------- DISPLAY ----------------
data = st.session_state.production

if data:
    st.divider()
    st.subheader("2. 🎬 Hasil Produksi")
    st.title(data.get("title", "Hasil Produksi"))
    st.info(f"Target durasi: {data.get('duration', '-')}")
    scenes_data = safe_list(data.get("scenes"))
    hooks_data = safe_list(data.get("hook_options"))
    characters_data = safe_list(data.get("characters"))
    quality = safe_dict(data.get("quality_analysis"))
    overall = score_value(quality.get("overall_score", 0))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Script Quality", f"{overall}/100")
    c2.metric("Jumlah Hook", len(hooks_data))
    c3.metric("Jumlah Karakter", len(characters_data))
    c4.metric("Jumlah Adegan", len(scenes_data))

    tabs = st.tabs([
        "🚀 Viral Hook", "📊 Script Analyzer", "📝 Naskah",
        "🔒 Character Lock", "🎞️ Storyboard", "🎥 Motion Director",
        "🖼️ Image Prompts", "🎬 Google Flow", "📲 Caption", "📦 Export"
    ])

    # 1. HOOKS
    with tabs[0]:
        st.subheader("🚀 Viral Hook Engine")
        st.caption("Skor adalah estimasi editorial, bukan jaminan viral.")
        selected_hook = data.get("selected_hook") or data.get("hook", "")
        st.success("🏆 Rekomendasi Hook Terbaik")
        st.markdown(f"### {selected_hook}")
        for index, hook in enumerate(hooks_data):
            hook = safe_dict(hook)
            with st.expander(f"Hook {index + 1} — {hook.get('technique', 'Strategi hook')}"):
                st.write(hook.get("text", ""))
                score = score_value(hook.get("score", 0))
                st.metric("Hook Score", f"{score}/100")
                st.progress(score / 100)
                st.write(hook.get("reason", ""))
        if st.button("Gunakan hook rekomendasi"):
            data["hook"] = selected_hook
            data["selected_hook"] = selected_hook
            st.session_state.production = data
            st.success("Hook utama diperbarui.")

    # 2. SCRIPT ANALYZER
    with tabs[1]:
        st.subheader("📊 Script Quality Analyzer")
        st.metric("Overall Quality Score", f"{overall}/100")
        st.progress(overall / 100)

        metrics = [
            ("Hook Strength", "hook_strength"),
            ("Curiosity", "curiosity"),
            ("Emotional Connection", "emotional_connection"),
            ("Storytelling", "storytelling"), ("Pacing", "pacing"),
            ("Clarity", "clarity"), ("Ending Strength", "ending_strength")
        ]
        for label, key in metrics:
            score = score_value(quality.get(key, 0))
            st.write(f"**{label}: {score}/100**")
            st.progress(score / 100)

        left, right = st.columns(2)
        with left:
            st.markdown("### ✅ Kekuatan")
            for item in safe_list(quality.get("strengths")):
                st.write(f"• {item}")
            st.markdown("### ⚠️ Kelemahan")
            for item in safe_list(quality.get("weaknesses")):
                st.write(f"• {item}")
        with right:
            st.markdown("### 💡 Saran Perbaikan")
            for item in safe_list(quality.get("improvements")):
                st.write(f"• {item}")
            st.markdown("### 📉 Risiko Retensi")
            for index, item in enumerate(safe_list(quality.get("retention_risks")), 1):
                if isinstance(item, dict):
                    scene_no = item.get("scene_number", item.get("scene", "-"))
                    risk = item.get("risk", item.get("retention_risk", ""))
                    mitigation = item.get("mitigation", item.get("improvement", ""))
                    st.markdown(f"**Risiko {index} — Adegan {scene_no}**")
                    st.write(risk or "Risiko belum dijelaskan.")
                    if mitigation:
                        st.caption(f"Mitigasi: {mitigation}")
                else:
                    st.write(f"• {item}")

        st.divider()
        st.markdown("### 🔍 Analisis Setiap Adegan")
        scene_analysis = safe_list(quality.get("scene_analysis"))
        if scene_analysis:
            for item in scene_analysis:
                item = safe_dict(item)
                with st.expander(f"Adegan {item.get('scene_number', '-')}"):
                    st.markdown("**Masalah**")
                    st.write(item.get("problem", "-"))
                    st.markdown("**Risiko Retensi**")
                    st.write(item.get("retention_risk", "-"))
                    st.markdown("**Saran Perbaikan**")
                    st.write(item.get("improvement", "-"))
        else:
            st.info("Analisis per adegan belum tersedia pada produksi lama. Generate ulang untuk mendapatkannya.")

        st.divider()
        st.markdown("### ✍️ Naskah Hasil Revisi AI")
        revision = str(quality.get("recommended_revision", "") or "").strip()
        if revision:
            st.text_area(
                "Naskah revisi", revision, height=350,
                key="recommended_revision_display"
            )
            st.download_button(
                "⬇️ Download Naskah Revisi", revision,
                file_name="faktamotion_naskah_revisi.txt",
                mime="text/plain"
            )
        else:
            st.warning("Naskah revisi belum tersedia. Tekan tombol di bawah.")

        if st.button(
            "✨ BUAT / ULANGI REVISI NASKAH OTOMATIS",
            type="primary", use_container_width=True
        ):
            revision_prompt = f"""
You are a professional Indonesian video scriptwriter.
Return valid JSON only: {{"recommended_revision":"..."}}

TOPIC: {data.get('title', '')}
TARGET DURATION: {data.get('duration', '')}
STYLE: {angle}
SELECTED HOOK: {data.get('selected_hook') or data.get('hook', '')}

ORIGINAL NARRATION:
{data.get('narration', '')}

WEAKNESSES:
{json.dumps(quality.get('weaknesses', []), ensure_ascii=False)}
IMPROVEMENTS:
{json.dumps(quality.get('improvements', []), ensure_ascii=False)}
RETENTION RISKS:
{json.dumps(quality.get('retention_risks', []), ensure_ascii=False)}

Write the complete improved narration in natural Indonesian.
Start with the selected hook exactly. Preserve the topic and message.
Preserve the original speaking register and pronouns. If the original
uses "lu/gue/nggak", keep that style; do not switch to "kamu/Anda".
Improve weak sections and transitions. Create a memorable ending.
Fit target duration. Do not invent facts. No commentary, labels, or notes.
"""
            with st.spinner("AI sedang menulis ulang naskah..."):
                revised_result = ask_ai(revision_prompt)
            if revised_result:
                revised_text = str(revised_result.get("recommended_revision", "")).strip()
                if revised_text:
                    quality["recommended_revision"] = revised_text
                    data["quality_analysis"] = quality
                    st.session_state.production = data
                    st.success("Naskah revisi berhasil dibuat!")
                    st.rerun()
                else:
                    st.error("AI mengembalikan hasil kosong. Silakan coba lagi.")

    # 3. SCRIPT
    with tabs[2]:
        st.subheader("📝 Naskah Produksi")
        st.markdown("### 🎣 Hook")
        st.write(data.get("hook", ""))
        st.markdown("### 🎙️ Narasi Lengkap")
        st.text_area("Voice-over", data.get("narration", ""), height=350, key="narration_display")

    # 4. CHARACTER LOCK
    with tabs[3]:
        st.subheader("🔒 Character Consistency Lock")
        st.info("Identitas visual menjadi acuan karakter untuk seluruh adegan.")
        for index, character in enumerate(characters_data):
            character = safe_dict(character)
            with st.expander(f"🔐 {character.get('name', 'Karakter')}", expanded=True):
                st.markdown("### Visual Identity")
                st.write(character.get("visual_identity", ""))
                st.markdown("### Locked Identity")
                st.text_area(
                    "Identitas karakter terkunci",
                    character.get("locked_identity", ""),
                    height=180, key=f"locked_{index}"
                )
                for label, key in [
                    ("Usia visual", "age_visual"), ("Deskripsi", "description"),
                    ("Bentuk wajah", "face_shape"), ("Rambut", "hairstyle"),
                    ("Mata", "eye_details"), ("Proporsi tubuh", "body_proportions"),
                    ("Pakaian", "clothing"), ("Warna pakaian", "clothing_colors"),
                    ("Aksesori", "accessories"), ("Kepribadian", "personality")
                ]:
                    st.markdown(f"**{label}**")
                    st.write(character.get(key, ""))

    # 5. STORYBOARD
    with tabs[4]:
        st.subheader("🎞️ Storyboard Studio")
        total_seconds = 0
        for scene in scenes_data:
            scene = safe_dict(scene)
            total_seconds += int(scene.get("duration_seconds", 0) or 0)
            title = f"Adegan {scene.get('scene')} | {scene.get('start_time', '')}–{scene.get('end_time', '')}"
            with st.expander(title):
                st.write(f"Durasi: {scene.get('duration_text', '-')}")
                for label, key in [
                    ("Voice-over", "voiceover"), ("Visual", "visual"),
                    ("Character Action", "character_action"),
                    ("Facial Expression", "facial_expression"),
                    ("Camera Movement", "camera_movement"),
                    ("Continuity Notes", "continuity_notes")
                ]:
                    st.markdown(f"**{label}**")
                    st.write(scene.get(key, ""))
        st.divider()
        st.metric("Total Durasi Adegan", seconds_to_text(total_seconds))
        target = data.get("target_duration_seconds", 0)
        if target and total_seconds != target:
            st.warning(f"Durasi adegan berbeda {abs(total_seconds-target)} detik dari target.")
        else:
            st.success("Durasi adegan sesuai target.")

    # 6. MOTION DIRECTOR
    with tabs[5]:
        st.subheader("🎥 Scene Motion Director")
        motion_fields = [
            ("Movement Type", "movement_type"), ("Body Movement", "body_movement"),
            ("Hand Movement", "hand_movement"), ("Facial Animation", "facial_animation"),
            ("Camera Angle", "camera_angle"), ("Camera Movement", "camera_movement"),
            ("Camera Speed", "camera_speed"), ("Background Motion", "background_motion"),
            ("Lighting", "lighting"), ("Transition In", "transition_in"),
            ("Transition Out", "transition_out")
        ]
        for scene in scenes_data:
            scene = safe_dict(scene)
            motion = safe_dict(scene.get("motion_director"))
            with st.expander(f"Motion Direction — Scene {scene.get('scene')}"):
                for label, key in motion_fields:
                    st.markdown(f"**{label}**")
                    st.write(motion.get(key, ""))
                st.markdown("**Continuity Notes**")
                st.write(scene.get("continuity_notes", ""))

    # 7. IMAGE PROMPTS
    with tabs[6]:
        st.subheader("🖼️ Image Prompts")
        for scene in scenes_data:
            st.text_area(
                f"Image Prompt — Scene {scene.get('scene')}",
                scene.get("image_prompt", ""), height=220,
                key=f"image_{scene.get('scene')}"
            )

    # 8. GOOGLE FLOW
    with tabs[7]:
        st.subheader("🎬 Google Flow Video Prompts")
        st.info("Setiap prompt dibuat mandiri. Identitas visual, karakter, dan lokasi dikunci untuk seluruh klip.")
        bible = safe_dict(data.get("visual_bible"))

        # Clean common model-generated noise before displaying the visual bible.
        for _key in ("location", "time_of_day", "background", "lighting", "color_palette", "visual_style"):
            if isinstance(bible.get(_key), str):
                bible[_key] = re.sub(r"\b2rina-style\b", "minimalist", bible[_key], flags=re.I)
                bible[_key] = re.sub(r"\s+", " ", bible[_key]).strip()

        with st.expander("🎨 Visual Bible — Acuan Konsistensi Semua Adegan", expanded=True):
            st.markdown(f"**Gaya visual:** {bible.get('visual_style', 'Animasi 2D minimalis')}")
            st.markdown(f"**Lokasi tetap:** {bible.get('location', '-')}")
            st.markdown(f"**Waktu:** {bible.get('time_of_day', '-')}")
            st.markdown(f"**Latar tetap:** {bible.get('background', '-')}")
            st.markdown(f"**Pencahayaan:** {bible.get('lighting', '-')}")
            st.markdown(f"**Palet warna:** {bible.get('color_palette', '-')}")
            st.markdown("### 🔐 Master Scene Continuity Lock")
            st.write("Satu waktu dan pencahayaan tetap, peta furnitur tetap, arah kamera tidak dibalik, serta posisi karakter berlanjut secara logis antarscene.")
            for rule in safe_list(bible.get("continuity_rules")):
                st.write(f"• {rule}")

        validation = safe_dict(data.get("production_validation"))
        st.markdown("### ✅ Production Validator")
        checks = [
            ("Character Lock tersedia", validation.get("character_lock", False)),
            ("Prompt dibangun ulang dari storyboard", validation.get("storyboard_driven_prompts", False)),
            ("Visual Bible lengkap", validation.get("fixed_visual_bible", False)),
            ("Durasi adegan", validation.get("duration_seconds", 0) == data.get("target_duration_seconds", 0)),
        ]
        for label, passed in checks:
            st.write(("✅ " if passed else "⚠️ ") + label)
        for warning in safe_list(validation.get("warnings")):
            st.warning(warning)
        st.caption("Validator memeriksa struktur prompt. Hasil visual akhir tetap perlu diuji di Google Flow.")

        # Scene numbers are normalized in prepare_production, so widget keys are unique.
        for index, scene in enumerate(scenes_data, start=1):
            scene = safe_dict(scene)
            scene_number = scene.get("scene", index)
            with st.expander(f"Google Flow — Scene {scene_number}"):
                st.write(f"Durasi: {scene.get('duration_text', '-')}")
                with st.expander("📍 Scene Spatial Anchor"):
                    st.write(scene.get("continuity_anchor", "Belum tersedia."))
                st.text_area(
                    "Video Prompt", scene.get("video_prompt", ""),
                    height=300, key=f"video_prompt_scene_{index}"
                )

    # 9. CAPTION
    with tabs[8]:
        st.subheader("📲 Caption Studio")
        st.text_area("Caption", data.get("caption", ""), height=150, key="caption_display")
        st.markdown("### Hashtags")
        st.write(" ".join(safe_list(data.get("hashtags"))))

    # 10. EXPORT
    with tabs[9]:
        st.subheader("📦 Export Production Package")
        json_data = json.dumps(data, ensure_ascii=False, indent=2)
        st.download_button(
            "⬇️ Download Full Production JSON", json_data,
            file_name="faktamotion_full_production.json",
            mime="application/json", use_container_width=True
        )
        st.success("Paket mencakup hook, analisis, Visual Bible, karakter, storyboard, motion direction, image prompts, dan video prompts.")
        st.download_button(
            "⬇️ Download Narration TXT", data.get("narration", ""),
            file_name="faktamotion_narration.txt", mime="text/plain",
            use_container_width=True
        )
        revision = str(quality.get("recommended_revision", "") or "").strip()
        if revision:
            st.download_button(
                "⬇️ Download Revised Narration TXT", revision,
                file_name="faktamotion_revised_narration.txt",
                mime="text/plain", use_container_width=True
            )
        flow_text = "\n\n".join([
            f"SCENE {scene.get('scene')}:\n{scene.get('video_prompt', '')}"
            for scene in scenes_data
        ])
        st.download_button(
            "⬇️ Download Google Flow Prompts TXT", flow_text,
            file_name="faktamotion_google_flow_prompts.txt",
            mime="text/plain", use_container_width=True
        )
        st.caption("Pembuatan gambar, video, dan audio tetap dilakukan melalui layanan generator masing-masing.")

    st.divider()
    if st.button("🗑️ Hapus hasil produksi"):
        st.session_state.production = None
        st.rerun()


with st.expander("📌 Panduan FaktaMotion AI Studio"):
    st.markdown("""
1. **Ide Konten** — masukkan topik video.
2. **Viral Hook Engine** — evaluasi lima pilihan hook.
3. **Script Analyzer** — periksa skor, kelemahan, risiko retensi,
   analisis per adegan, dan naskah revisi otomatis.
4. **Character Lock** — jaga konsistensi identitas karakter.
5. **Storyboard** — periksa alur visual dan durasi.
6. **Motion Director** — gunakan arahan gerakan.
7. **Image Prompts** — buat gambar referensi.
8. **Google Flow** — buat klip animasi.
9. **CapCut** — gabungkan klip, narasi, musik, dan subtitle.
10. **Publish** — unggah ke YouTube, TikTok, atau Reels.

Skor AI adalah estimasi editorial, bukan jaminan viralitas.
FaktaMotion menyusun paket produksi; pembuatan gambar, video, dan audio
dilakukan melalui layanan generator masing-masing.
""")
