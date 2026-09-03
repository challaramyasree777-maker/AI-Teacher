import os
import io
import base64
import textwrap
import zipfile
import xml.etree.ElementTree as ET
from html import escape as escape_html
import streamlit as st
import streamlit.components.v1 as components
from gtts import gTTS

from pdf_utils import extract_text_from_pdf
from rag import add_document, search_material

from ai_teacher import (
    generate_lesson,
    evaluate_answer,
    generate_quiz,
    generate_report,
    generate_adaptive_explanation,
    answer_follow_up
)

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TeachAI — Personal AI Teacher",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def html(raw):
    """Render HTML safely — dedent first so Markdown doesn't treat
    indented lines as a code block (this was the 'just text' bug)."""
    st.markdown(textwrap.dedent(raw).strip(), unsafe_allow_html=True)

# ============================================================
# CUSTOM UI (light theme, high-contrast)
# ============================================================

html("""
<style>
:root {
    --ink: #17212b;
    --muted: #617080;
    --paper: #fffdf8;
    --coral: #d6686c;
    --teal: #197f82;
    --gold: #e2ae45;
    --line: #e4ded3;
}
.stApp { background: var(--paper); background-image: linear-gradient(rgba(240, 234, 223, .55) 1px, transparent 1px), linear-gradient(90deg, rgba(240, 234, 223, .55) 1px, transparent 1px); background-size: 36px 36px; }
.stApp header[data-testid="stHeader"] { background: transparent; }
.main { padding-top: 1rem; }
.block-container { max-width: 1200px; padding-top: 1.5rem; }
.stApp, .stApp p, .stApp label { color: var(--ink); }

.app-title { font-family: Georgia, serif; font-size: 2.7rem; font-weight: 800; letter-spacing: 0; margin-bottom: 0.1rem; color: var(--ink); }
.app-subtitle { color: var(--muted); font-size: 1rem; margin-bottom: 1.5rem; }
.app-title::after { content: ""; display: block; width: 54px; height: 5px; margin-top: 8px; border-radius: 3px; background: var(--coral); }

.card { padding: 1.25rem; border-radius: 18px; border: 1px solid #e4e7ec; background: #ffffff; margin-bottom: 1rem; }

.teacher-card {
    text-align: center; padding: 1.5rem; border-radius: 22px;
    border: 1px solid var(--line);
    background: rgba(255, 255, 255, .86);
    margin-bottom: 1rem;
}

.teacher-scene { width: 190px; height: 225px; margin: 0 auto 10px; position: relative; }
.teacher-hair { width: 128px; height: 158px; border-radius: 64px 64px 38px 38px; background: #2f2531; position: absolute; top: 8px; left: 31px; z-index: 1; }
.teacher-hair::after { content: ""; width: 24px; height: 78px; border-radius: 0 0 18px 18px; background: #2f2531; position: absolute; left: 104px; top: 65px; }
.teacher-hair::before { content: ""; width: 48px; height: 20px; border-radius: 50%; background: #2f2531; position: absolute; left: 18px; top: 9px; transform: rotate(-18deg); }
.teacher-head { width: 94px; height: 112px; border-radius: 46% 46% 45% 45%; background: #f2b995; border: 3px solid #5d3441; position: absolute; top: 31px; left: 48px; z-index: 2; }
.teacher-ear { width: 12px; height: 22px; border-radius: 50%; background: #f2b995; border: 2px solid #5d3441; position: absolute; top: 76px; z-index: 2; }
.teacher-ear-left { left: 41px; } .teacher-ear-right { left: 137px; }
.teacher-ear::after { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #e2ae45; position: absolute; left: 1px; top: 18px; }
.teacher-glasses { width: 42px; height: 24px; border: 3px solid #34415f; border-radius: 12px; position: absolute; top: 36px; z-index: 5; }
.teacher-glasses-left { left: 3px; } .teacher-glasses-right { left: 50px; }
.teacher-glasses-bridge { width: 10px; height: 3px; background: #34415f; position: absolute; top: 45px; left: 43px; z-index: 5; }
.teacher-eye-left, .teacher-eye-right { width: 8px; height: 9px; border-radius: 50%; background: #34415f; position: absolute; top: 46px; z-index: 6; }
.teacher-eye-left { left: 20px; } .teacher-eye-right { left: 67px; }
.teacher-smile { width: 25px; height: 13px; border-bottom: 3px solid #a84e61; border-radius: 0 0 18px 18px; position: absolute; top: 74px; left: 31px; z-index: 5; }
.teacher-body { width: 142px; height: 82px; border-radius: 62px 62px 12px 12px; background: #fff; border: 3px solid #34415f; position: absolute; bottom: 2px; left: 24px; z-index: 2; overflow: hidden; }
.teacher-shirt { width: 54px; height: 78px; background: #d6686c; position: absolute; left: 66px; bottom: -2px; clip-path: polygon(50% 0%, 100% 100%, 0% 100%); }
.teacher-neckline { width: 52px; height: 31px; border: 3px solid #34415f; border-top: 0; border-radius: 0 0 28px 28px; position: absolute; left: 42px; top: -3px; background: #f7d8cf; }
.teacher-badge { width: 12px; height: 12px; border-radius: 50%; background: #e2ae45; border: 2px solid #fff; position: absolute; left: 112px; top: 30px; z-index: 3; }
.teacher-arm { width: 62px; height: 20px; background: #f2b995; border: 3px solid #5d3441; border-radius: 20px; position: absolute; right: -2px; bottom: 48px; transform: rotate(-25deg); transform-origin: left center; z-index: 4; animation: teacher-wave 2.5s ease-in-out infinite; }
.teacher-pointer { width: 55px; height: 5px; background: #d6686c; border-radius: 5px; position: absolute; right: -31px; bottom: 15px; transform: rotate(-25deg); }
.teacher-speaking .teacher-head { animation: teacher-breathe 1.6s ease-in-out infinite; transform-origin: 50% 85%; }
.teacher-speaking .teacher-smile { animation: teacher-talk 180ms ease-in-out infinite alternate; transform-origin: center top; }
@keyframes teacher-breathe { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-1px); } }
@keyframes teacher-talk { from { transform: scaleY(.35); } to { transform: scaleY(1.12); } }
@keyframes teacher-wave { 0%, 100% { transform: rotate(-25deg); } 50% { transform: rotate(-8deg); } }

.teacher-name { font-size: 1.2rem; font-weight: 700; margin-top: 8px; color: #1a1a1a; }
.teacher-role { color: #667085; font-size: 0.9rem; }
.teacher-status { margin-top: 10px; font-size: 0.8rem; color: #16803c; font-weight: 600; }

.concept-number { color: #667085; font-size: 0.9rem; font-weight: 600; margin-bottom: 4px; }
.concept-title { font-size: 1.8rem; font-weight: 750; color: #1a1a1a; }
.progress-label { color: #667085; font-size: 0.9rem; margin-bottom: 4px; }
.visual-board { padding: .55rem .85rem; border: 1px solid #b8d8d4; border-left: 6px solid var(--teal); border-radius: 12px; background: #f3fbf8; margin: .8rem 0 .45rem; }
.visual-kicker { color: var(--teal); font-size: .72rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }
.visual-title { color: var(--ink); font-family: Georgia, serif; font-size: 1.22rem; font-weight: 700; margin-top: .2rem; }
.visual-board + div { min-height: 34px; }
.visual-caption { color: var(--muted); font-size: .84rem; margin-top: .5rem; }
.visual-flow { display: flex; align-items: center; justify-content: center; gap: 8px; margin: 1rem 0 .6rem; flex-wrap: wrap; }
.visual-node { padding: .7rem .85rem; border-radius: 10px; background: #fff; border: 1px solid #b8d8d4; color: var(--ink); text-align: center; font-weight: 700; min-width: 86px; }
.visual-node small { display: block; color: var(--muted); font-size: .72rem; font-weight: 400; margin-top: 3px; }
.visual-arrow { color: var(--coral); font-size: 1.35rem; font-weight: 800; }
.visual-compare { display: grid; grid-template-columns: 1fr 1fr; gap: .7rem; margin: 1rem 0 .5rem; }
.visual-lane { padding: .75rem; border-radius: 10px; background: #fff; border: 1px solid #d8dee5; color: var(--ink); }
.visual-lane strong { display: block; margin-bottom: .35rem; }
.visual-lane.narrow { border-top: 5px solid var(--coral); }
.visual-lane.wide { border-top: 5px solid var(--teal); }
.visual-equation { text-align: center; padding: .9rem; margin: .9rem 0 .5rem; border-radius: 10px; background: #fff8e6; border: 1px solid #ead49b; color: #594414; font-family: Georgia, serif; font-size: 1.5rem; font-weight: 700; }
.learning-note { padding: .8rem 1rem; border-left: 4px solid var(--gold); background: #fff8e6; color: #594414; border-radius: 8px; }
.journey { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 12px 0 4px; }
.journey-label { color: #667085; font-size: 0.78rem; font-weight: 700; margin-right: 4px; text-transform: uppercase; letter-spacing: .04em; }
.journey-step { border: 1px solid #d0d5dd; border-radius: 999px; color: #667085; font-size: .78rem; padding: 4px 9px; }
.journey-step.done { background: #e8f5ed; border-color: #a7d8b8; color: #16803c; }
.journey-step.active { background: #fff3d6; border-color: #e2ae45; color: #7a5410; font-weight: 700; }

.adaptive-card { padding: 1.4rem; border-radius: 18px; border: 1px solid #dbe7f7; background: #f8fbff; color: #1a1a1a; }

.report-score { text-align: center; padding: 1.5rem; border-radius: 20px; background: #f8fbff; border: 1px solid #dbe7f7; color: #1a1a1a; }
.report-score-number { font-size: 3rem; font-weight: 800; color: #4c63b6; }

.small-label { color: #667085; font-size: 0.85rem; font-weight: 600; }
.stButton > button { border-radius: 10px; font-weight: 600; }
.stButton > button:not([kind="primary"]) { background: #ffffff; color: var(--ink); border: 1px solid #c8d0d8; }
.stButton > button:not([kind="primary"]):hover { background: #edf7f6; color: var(--ink); border-color: var(--teal); }
[data-testid="stBaseButton-secondary"] { background: #ffffff !important; color: var(--ink) !important; border: 1px solid #c8d0d8 !important; }
[data-testid="stBaseButton-secondary"]:hover { background: #edf7f6 !important; color: var(--ink) !important; border-color: var(--teal) !important; }
.stButton > button[kind="primary"] { background: var(--coral); border-color: var(--coral); }
.stButton > button[kind="primary"]:hover { background: #b9535a; border-color: #b9535a; }
.stFileUploader section { border: 1px dashed #aab8c4; background: rgba(255, 255, 255, .78); }
.stFileUploader section button { background: #ffffff; color: var(--ink); border: 1px solid #c8d0d8; opacity: 1; }
.stFileUploader section button:hover { background: #edf7f6; color: var(--ink); border-color: var(--teal); }
.global-chat-launcher { position: fixed; right: 24px; bottom: 24px; z-index: 1000; }
.global-chat-launcher button { width: 48px; height: 48px; border-radius: 50%; background: var(--teal); color: white; border: 3px solid white; box-shadow: 0 6px 18px rgba(25, 127, 130, .28); }
.global-chat-launcher button:hover { background: #12696c; color: white; }
[data-testid="stPopover"] { position: fixed !important; right: 24px !important; bottom: 24px !important; z-index: 1000 !important; width: 52px !important; height: 52px !important; }
[data-testid="stPopover"] > div { width: 52px !important; height: 52px !important; }
[data-testid="stPopover"] button { width: 52px !important; height: 52px !important; padding: 0 !important; border-radius: 50% !important; background: var(--teal) !important; color: white !important; border: 3px solid white !important; box-shadow: 0 6px 18px rgba(25, 127, 130, .28) !important; }
[data-testid="stPopover"] button:hover { background: #12696c !important; color: white !important; }
[data-testid="stPopoverBody"] { width: min(360px, calc(100vw - 32px)); border: 1px solid #b8d8d4; border-radius: 14px; box-shadow: 0 14px 35px rgba(23, 33, 43, .16); }

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

</style>
""")

# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "screen": "setup", "lesson": None, "current_segment": 0,
    "evaluation": None, "adaptive": None, "adaptive_checked": False,
    "adaptive_evaluation": None, "answers": [], "quiz": None,
    "quiz_answers": {}, "report": None, "language": "English",
    "topic": "", "level": "Beginner", "time_available": "20 minutes",
    "goal": "", "lesson_material_used": False, "show_mic": False,
    "talking_audio": None,
    "follow_up": None, "difficulty_mode": "standard",
    "chat_messages": [],
    "chat_open": False,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# HELPERS
# ============================================================

def reset_to_setup():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value
    st.rerun()

def get_tts_language(language):
    return "hi" if language == "Hindi" else "en"

def create_audio(text, language):
    try:
        buf = io.BytesIO()
        gTTS(text=text, lang=get_tts_language(language), slow=False).write_to_fp(buf)
        buf.seek(0)
        return buf
    except Exception:
        return None

def extract_learning_text(uploaded_file):
    filename = uploaded_file.name.lower()
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    if filename.endswith((".txt", ".md")):
        return uploaded_file.getvalue().decode("utf-8", errors="replace")
    if filename.endswith((".docx", ".pptx")):
        try:
            with zipfile.ZipFile(io.BytesIO(uploaded_file.getvalue())) as archive:
                xml_files = [name for name in archive.namelist() if name.endswith(".xml") and ("document" in name or "slide" in name)]
                text_parts = []
                for name in xml_files:
                    root = ET.fromstring(archive.read(name))
                    text_parts.extend(node.text for node in root.iter() if node.text and node.text.strip())
                return " ".join(text_parts)
        except (zipfile.BadZipFile, ET.ParseError):
            return ""
    return ""

def render_talking_avatar(audio_bytes):
    audio_url = "data:audio/mp3;base64," + base64.b64encode(audio_bytes).decode("ascii")
    components.html(f"""
    <style>
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; font-family: sans-serif; background: transparent; }}
        .avatar-card {{ text-align: center; color: #1a1a1a; }}
        .avatar-scene {{ width: 190px; height: 225px; margin: 0 auto 8px; position: relative; }}
        .hair {{ width: 128px; height: 158px; border-radius: 64px 64px 38px 38px; background: #2f2531; position: absolute; top: 8px; left: 31px; z-index: 1; }}
        .hair::before {{ content: ""; width: 48px; height: 20px; border-radius: 50%; background: #2f2531; position: absolute; left: 18px; top: 9px; transform: rotate(-18deg); }}
        .hair::after {{ content: ""; width: 24px; height: 78px; border-radius: 0 0 18px 18px; background: #2f2531; position: absolute; left: 104px; top: 65px; }}
        .head {{ width: 94px; height: 112px; border-radius: 46% 46% 45% 45%; background: #f2b995; border: 3px solid #5d3441; position: absolute; top: 31px; left: 48px; z-index: 2; }}
        .ear {{ width: 12px; height: 22px; border-radius: 50%; background: #f2b995; border: 2px solid #5d3441; position: absolute; top: 76px; z-index: 2; }}
        .ear-left {{ left: 41px; }} .ear-right {{ left: 137px; }}
        .ear::after {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: #e2ae45; position: absolute; left: 1px; top: 18px; }}
        .glasses {{ width: 42px; height: 24px; border: 3px solid #34415f; border-radius: 12px; position: absolute; top: 36px; z-index: 5; }}
        .glasses-left {{ left: 3px; }} .glasses-right {{ left: 50px; }}
        .glasses-bridge {{ width: 10px; height: 3px; background: #34415f; position: absolute; top: 45px; left: 43px; z-index: 5; }}
        .eye {{ width: 8px; height: 9px; border-radius: 50%; background: #34415f; position: absolute; top: 46px; z-index: 6; }}
        .eye-left {{ left: 20px; }} .eye-right {{ left: 67px; }}
        .mouth {{ width: 25px; height: 13px; border-bottom: 3px solid #a84e61; border-radius: 0 0 18px 18px; position: absolute; top: 74px; left: 31px; z-index: 5; }}
        .talking .head {{ animation: breathe 1.6s ease-in-out infinite; transform-origin: 50% 85%; }}
        .talking .mouth {{ animation: talk 180ms ease-in-out infinite alternate; transform-origin: center top; }}
        .body {{ width: 142px; height: 82px; border-radius: 62px 62px 12px 12px; background: #fff; border: 3px solid #34415f; position: absolute; bottom: 2px; left: 24px; z-index: 2; overflow: hidden; }}
        .shirt {{ width: 54px; height: 78px; background: #d6686c; position: absolute; left: 66px; bottom: -2px; clip-path: polygon(50% 0%, 100% 100%, 0% 100%); }}
        .neckline {{ width: 52px; height: 31px; border: 3px solid #34415f; border-top: 0; border-radius: 0 0 28px 28px; position: absolute; left: 42px; top: -3px; background: #f7d8cf; }}
        .badge {{ width: 12px; height: 12px; border-radius: 50%; background: #e2ae45; border: 2px solid #fff; position: absolute; left: 112px; top: 30px; z-index: 3; }}
        .arm {{ width: 62px; height: 20px; background: #f2b995; border: 3px solid #5d3441; border-radius: 20px; position: absolute; right: -2px; bottom: 48px; transform: rotate(-25deg); transform-origin: left center; z-index: 4; }}
        .pointer {{ width: 55px; height: 5px; background: #d6686c; border-radius: 5px; position: absolute; right: -31px; bottom: 15px; transform: rotate(-25deg); }}
        @keyframes talk {{ from {{ transform: scaleY(.35); }} to {{ transform: scaleY(1.12); }} }}
        @keyframes breathe {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-1px); }} }}
        .name {{ font-size: 1.1rem; font-weight: 700; }}
        .status {{ color: #16803c; font-size: .8rem; font-weight: 600; margin: 5px 0 8px; }}
        audio {{ width: 100%; max-width: 260px; height: 36px; }}
    </style>
    <div class="avatar-card" id="avatar">
        <div class="avatar-scene">
            <div class="hair"></div>
            <div class="ear ear-left"></div><div class="ear ear-right"></div>
            <div class="head"><div class="eye eye-left"></div><div class="eye eye-right"></div><div class="glasses glasses-left"></div><div class="glasses glasses-right"></div><div class="glasses-bridge"></div><div class="mouth"></div></div>
            <div class="body"><div class="shirt"></div><div class="neckline"></div><div class="badge"></div></div>
            <div class="arm"><div class="pointer"></div></div>
        </div>
        <div class="name">TeachAI Teacher</div>
        <div class="status" id="status">Ready to teach</div>
        <audio id="audio" controls autoplay src="{audio_url}"></audio>
    </div>
    <script>
        const audio = document.getElementById("audio");
        const avatar = document.getElementById("avatar");
        const status = document.getElementById("status");
        function setTalking(talking) {{
            avatar.classList.toggle("talking", talking);
            status.textContent = talking ? "Speaking..." : "Ready to teach";
        }}
        audio.addEventListener("play", () => setTalking(true));
        audio.addEventListener("pause", () => setTalking(false));
        audio.addEventListener("ended", () => setTalking(false));
    </script>
    """, height=315, scrolling=False)

def render_teacher():
    html("""
    <div class="teacher-card">
        <div class="teacher-scene">
            <div class="teacher-hair"></div>
            <div class="teacher-ear teacher-ear-left"></div>
            <div class="teacher-ear teacher-ear-right"></div>
            <div class="teacher-head">
                <div class="teacher-eye-left"></div>
                <div class="teacher-eye-right"></div>
                <div class="teacher-glasses teacher-glasses-left"></div>
                <div class="teacher-glasses teacher-glasses-right"></div>
                <div class="teacher-glasses-bridge"></div>
                <div class="teacher-smile"></div>
            </div>
            <div class="teacher-body"><div class="teacher-shirt"></div><div class="teacher-neckline"></div><div class="teacher-badge"></div></div>
            <div class="teacher-arm"><div class="teacher-pointer"></div></div>
        </div>
        <div class="teacher-name">TeachAI Teacher</div>
        <div class="teacher-role">Your personal adaptive AI educator</div>
        <div class="teacher-status">● Ready to teach</div>
    </div>
    """)

def safe_get(data, key, default=""):
    return data.get(key, default) if isinstance(data, dict) else default

def render_visual_explanation(segment, topic):
    visual_type = safe_get(segment, "visual_type", "text").lower()
    visual_text = safe_get(segment, "visual", "A visual explanation will appear here.")
    concept = safe_get(segment, "concept", topic)
    safe_concept = escape_html(str(concept))

    with st.container(border=True):
        st.markdown('<div class="visual-kicker">Teacher board · visual reasoning</div>', unsafe_allow_html=True)
        st.markdown('<div class="visual-title">The idea, drawn out</div>', unsafe_allow_html=True)
        st.caption("Focus: " + str(concept))
        if visual_type == "formula":
            if "ohm" in (concept + " " + topic).lower():
                st.markdown('<div class="visual-equation">V = I × R</div>', unsafe_allow_html=True)
                st.caption("Voltage = current x resistance. Rearrange the equation to find the missing value.")
                st.bar_chart({"Voltage": [1, 2, 3, 4, 5], "Current (R=1)": [1, 2, 3, 4, 5], "Current (R=2)": [.5, 1, 1.5, 2, 2.5]}, height=260)
            else:
                st.markdown('<div class="visual-equation">Key relationship</div>', unsafe_allow_html=True)
                st.info(visual_text)
        elif visual_type == "graph":
            st.line_chart({"Illustrative relationship": [18, 34, 48, 67, 82]}, height=260)
        elif visual_type == "process":
            st.markdown(f'<div class="visual-flow"><div class="visual-node">Start<small>{safe_concept}</small></div><div class="visual-arrow">→</div><div class="visual-node">Change<small>process</small></div><div class="visual-arrow">→</div><div class="visual-node">Result<small>outcome</small></div></div>', unsafe_allow_html=True)
            st.caption(visual_text)
        elif visual_type == "comparison":
            st.markdown(f'<div class="visual-compare"><div class="visual-lane narrow"><strong>Before</strong>{safe_concept}</div><div class="visual-lane wide"><strong>After</strong>{escape_html(str(visual_text))}</div></div>', unsafe_allow_html=True)
        elif visual_type == "code":
            st.code(visual_text, language="python")
        elif visual_type == "timeline":
            st.markdown(f'<div class="visual-flow"><div class="visual-node">Before</div><div class="visual-arrow">→</div><div class="visual-node">{safe_concept}</div><div class="visual-arrow">→</div><div class="visual-node">After</div></div>', unsafe_allow_html=True)
        elif visual_type == "diagram":
            st.markdown(f'<div class="visual-flow"><div class="visual-node">Cause<small>what starts it</small></div><div class="visual-arrow">→</div><div class="visual-node">{safe_concept}<small>main idea</small></div><div class="visual-arrow">→</div><div class="visual-node">Effect<small>what changes</small></div></div>', unsafe_allow_html=True)
            st.caption(visual_text)
        else:
            st.info(visual_text)

def lesson_context(lesson, current):
    segments = lesson.get("segments", [])
    segment = segments[current] if current < len(segments) else {}
    return "\n\n".join([
        f"Topic: {lesson.get('title', '')}",
        f"Concept: {safe_get(segment, 'concept')}",
        f"Explanation: {safe_get(segment, 'explanation')}",
        f"Example: {safe_get(segment, 'example')}",
        f"Visual: {safe_get(segment, 'visual')}"
    ])

def render_global_chat():
    with st.popover(":material/chat:", help="Open TeachAI chat"):
        st.markdown("### Ask TeachAI")
        st.caption("Your teacher is available on every screen.")
        for message in st.session_state.chat_messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        question = st.text_input(
            "Your question",
            key="global_chat_question",
            placeholder="Ask a doubt..."
        )
        if st.button("Send", key="global_chat_send", type="primary"):
            if not question.strip():
                st.warning("Write a question first.")
                return

            active_lesson = st.session_state.lesson
            if active_lesson and active_lesson.get("segments"):
                current = max(0, min(
                    st.session_state.current_segment,
                    len(active_lesson["segments"]) - 1
                ))
                context = lesson_context(active_lesson, current)
            else:
                context = f"Topic: {st.session_state.topic or 'general learning'}\nNo lesson has started yet."

            st.session_state.chat_messages.append({"role": "user", "content": question})
            with st.spinner("TeachAI is thinking..."):
                try:
                    response = answer_follow_up(question, context, st.session_state.language)
                    answer_text = safe_get(response, "answer", "I need a little more context to answer that well.")
                    check_question = safe_get(response, "check_question", "What is the key idea in your own words?")
                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": answer_text + "\n\nQuick check: " + check_question
                    })
                    st.rerun()
                except Exception as e:
                    st.error("The teacher chat is temporarily unavailable.")
                    st.code(str(e))

def load_showcase_lesson():
    st.session_state.topic = "Ohm's Law"
    st.session_state.level = "Beginner"
    st.session_state.language = "English"
    st.session_state.time_available = "20 minutes"
    st.session_state.goal = "Understand voltage, current, and resistance with a practical example"
    st.session_state.lesson = {
        "title": "Ohm's Law: how a circuit behaves",
        "segments": [
            {"concept": "Voltage is the push", "explanation": "Voltage is the electrical push that moves charge through a circuit.", "example": "A battery provides the push that makes a small lamp glow.", "visual": "Battery push moves charge through a circuit.", "visual_type": "diagram", "question": "What does voltage provide in a circuit?", "expected_answer": "Voltage provides the push or energy that moves charge."},
            {"concept": "Current is the flow", "explanation": "Current measures how much electric charge flows past a point each second.", "example": "A brighter lamp usually needs more current flowing through it.", "visual": "Current is the rate of charge flow.", "visual_type": "process", "question": "What does current measure?", "expected_answer": "Current measures the flow of electric charge per second."},
            {"concept": "Resistance opposes flow", "explanation": "Resistance makes it harder for charge to flow, like a narrow pipe slows water.", "example": "A longer or thinner wire generally offers more resistance.", "visual": "More resistance makes the path harder for charge to travel.", "visual_type": "comparison", "question": "What happens to current when resistance increases and voltage stays the same?", "expected_answer": "Current decreases."},
            {"concept": "Ohm's Law connects them", "explanation": "Ohm's Law links voltage, current, and resistance: voltage equals current multiplied by resistance.", "example": "With 6 volts and 2 ohms of resistance, current is 3 amps.", "visual": "V = I x R; rearrange it to find the missing quantity.", "visual_type": "formula", "question": "If voltage is 6 volts and resistance is 2 ohms, what is the current?", "expected_answer": "The current is 3 amps."}
        ]
    }
    st.session_state.current_segment = 0
    st.session_state.evaluation = None
    st.session_state.adaptive = None
    st.session_state.adaptive_checked = False
    st.session_state.adaptive_evaluation = None
    st.session_state.answers = []
    st.session_state.quiz = None
    st.session_state.quiz_answers = {}
    st.session_state.report = None
    st.session_state.talking_audio = None
    st.session_state.follow_up = None
    st.session_state.chat_messages = []
    st.session_state.chat_open = False
    st.session_state.difficulty_mode = "standard"
    st.session_state.screen = "lesson"
    st.rerun()

def move_to_segment(index):
    lesson = st.session_state.lesson
    if lesson is None:
        return
    total = len(lesson.get("segments", []))
    if total == 0:
        return
    index = max(0, min(index, total - 1))
    st.session_state.current_segment = index
    st.session_state.evaluation = None
    st.session_state.adaptive = None
    st.session_state.adaptive_checked = False
    st.session_state.adaptive_evaluation = None
    st.session_state.show_mic = False
    st.session_state.talking_audio = None
    st.session_state.follow_up = None
    st.session_state.chat_messages = []
    st.session_state.chat_open = False
    st.session_state.difficulty_mode = "standard"
    st.rerun()

# ============================================================
# HEADER
# ============================================================

html('<div class="app-title">🎓 TeachAI</div>')
html('<div class="app-subtitle">A personal AI teacher that understands, explains, questions, evaluates and adapts.</div>')
render_global_chat()

# ============================================================
# SETUP SCREEN
# ============================================================

if st.session_state.screen == "setup":

    st.markdown("## Create Your Personalized Lesson")
    st.markdown("Tell your teacher what you want to learn, who you are, and how much time you have.")

    col1, col2 = st.columns([1.4, 1])

    with col1:
        topic = st.text_input(
            "What do you want to learn?",
            value=st.session_state.topic or "Ohm's Law",
            placeholder="Example: Newton's Laws, Python loops, Biology..."
        )
        uploaded_file = st.file_uploader(
            "Learning material (optional)", type=["pdf", "docx", "pptx", "txt", "md"],
            help="Upload a textbook chapter, notes, presentation, paper, TXT, Markdown, DOCX, PPTX, or PDF."
        )
        level = st.selectbox(
            "Your level", ["Beginner", "Intermediate", "Advanced"],
            index=["Beginner", "Intermediate", "Advanced"].index(st.session_state.level)
        )

    with col2:
        language = st.selectbox(
            "Teaching language", ["English", "Hindi", "Hinglish"],
            index=["English", "Hindi", "Hinglish"].index(st.session_state.language)
        )
        time_available = st.selectbox(
            "Available learning time", ["5 minutes", "20 minutes", "60 minutes"],
            index=["5 minutes", "20 minutes", "60 minutes"].index(st.session_state.time_available)
        )
        goal = st.text_input(
            "Learning goal",
            value=st.session_state.goal or "Understand the concept with simple examples",
            placeholder="What should you be able to do after this lesson?"
        )

    st.divider()
    st.markdown("### Your lesson will include")

    fc = st.columns(4)
    with fc[0]: st.markdown("🧠 **Personalized**"); st.caption("Adapts to your level")
    with fc[1]: st.markdown("💬 **Interactive**"); st.caption("Questions during teaching")
    with fc[2]: st.markdown("🔄 **Adaptive**"); st.caption("Re-explains when needed")
    with fc[3]: st.markdown("📊 **Feedback**"); st.caption("Score + learning report")

    st.divider()

    if st.button("Preview a prepared lesson", help="Instant local showcase for testing the teaching experience without an AI request."):
        load_showcase_lesson()

    if st.button("🚀 Start My Personalized Lesson", type="primary", use_container_width=True):
        if not topic.strip() and uploaded_file is None:
            st.warning("Please enter a topic or upload a learning material.")
        else:
            st.session_state.topic = topic
            st.session_state.level = level
            st.session_state.language = language
            st.session_state.time_available = time_available
            st.session_state.goal = goal

            with st.spinner("🧠 Your AI teacher is planning the lesson..."):
                try:
                    material = ""
                    st.session_state.lesson_material_used = False
                    if uploaded_file is not None:
                        material = extract_learning_text(uploaded_file)
                        if material and material.strip():
                            add_document(material)
                            search_topic = topic.strip() if topic.strip() else "main concepts"
                            material = search_material(search_topic)
                            st.session_state.lesson_material_used = True

                    lesson = generate_lesson(
                        topic=topic, level=level, language=language,
                        time_available=time_available, goal=goal, material=material
                    )

                    if not lesson or not lesson.get("segments"):
                        st.error("The AI teacher could not create a lesson. Please try again with a simpler topic.")
                    else:
                        st.session_state.lesson = lesson
                        st.session_state.current_segment = 0
                        st.session_state.evaluation = None
                        st.session_state.adaptive = None
                        st.session_state.adaptive_checked = False
                        st.session_state.adaptive_evaluation = None
                        st.session_state.answers = []
                        st.session_state.quiz = None
                        st.session_state.quiz_answers = {}
                        st.session_state.report = None
                        st.session_state.show_mic = False
                        st.session_state.talking_audio = None
                        st.session_state.follow_up = None
                        st.session_state.difficulty_mode = "standard"
                        st.session_state.screen = "lesson"
                        st.rerun()

                except Exception as e:
                    st.error("The lesson could not be generated.")
                    st.code(str(e))

# ============================================================
# LESSON SCREEN
# ============================================================

elif st.session_state.screen == "lesson":

    lesson = st.session_state.lesson
    if not lesson:
        st.session_state.screen = "setup"
        st.rerun()

    segments = lesson.get("segments", [])
    if not segments:
        st.error("No lesson segments were generated.")
        st.button("← Back to Setup", on_click=reset_to_setup)
        st.stop()

    current = max(0, min(st.session_state.current_segment, len(segments) - 1))
    st.session_state.current_segment = current
    segment = segments[current]
    total_segments = len(segments)

    nav1, nav2, nav3 = st.columns([1, 5, 1])
    with nav1:
        if st.button("← Home"):
            st.session_state.screen = "setup"
            st.rerun()
    with nav2:
        html(f'<div class="progress-label">Lesson progress · Concept {current + 1} of {total_segments}</div>')
        st.progress((current + 1) / total_segments)
    with nav3:
        if st.button("Restart"):
            reset_to_setup()

    st.divider()

    html(f'<div class="concept-number">CONCEPT {current + 1} / {total_segments}</div>')
    html(f'<div class="concept-title">{safe_get(segment, "concept", "Lesson Concept")}</div>')
    st.caption(f"Teaching in {st.session_state.language} · {st.session_state.level} level · {st.session_state.time_available}")
    mode_labels = {"support": "Support mode", "standard": "Practice mode", "stretch": "Challenge mode"}
    st.caption("Teacher mode: " + mode_labels.get(st.session_state.difficulty_mode, "Practice mode"))
    journey = ["Plan", "Explain", "Demonstrate", "Question", "Evaluate", "Adapt"]
    completed_steps = 2 if st.session_state.evaluation is None else (5 if st.session_state.adaptive else 4)
    journey_markup = " ".join(
        f'<span class="journey-step {"active" if i == completed_steps else "done" if i < completed_steps else ""}">{step}</span>'
        for i, step in enumerate(journey)
    )
    html(f'<div class="journey"><span class="journey-label">Teaching journey</span>{journey_markup}</div>')

    st.divider()

    col_teacher, col_content = st.columns([1, 2.2])

    with col_teacher:
        if st.session_state.talking_audio:
            render_talking_avatar(st.session_state.talking_audio)
        else:
            render_teacher()
        if st.button("🔊 Hear Teacher", use_container_width=True):
            audio = create_audio(segment.get("explanation", ""), st.session_state.language)
            if audio:
                st.session_state.talking_audio = audio.getvalue()
                st.rerun()
            else:
                st.warning("Voice generation is temporarily unavailable.")

    with col_content:
        st.markdown("### Explanation")
        st.write(safe_get(segment, "explanation", "The teacher has not generated an explanation yet."))

        st.markdown("### 💡 Example")
        st.info(safe_get(segment, "example", "No example was generated."))

        render_visual_explanation(segment, st.session_state.topic)

    st.divider()
    st.markdown("### 🧠 Check Your Understanding")
    st.write(safe_get(segment, "question", "Explain this concept in your own words."))

    answer = st.text_area("Your answer", key=f"answer_{current}", placeholder="Type your answer here...")

    st.caption("Prefer speaking? Click the button below only when you want to record.")
    if st.button("🎤 Answer by Voice"):
        st.session_state.show_mic = not st.session_state.show_mic
        st.rerun()

    if st.session_state.show_mic:
        try:
            recorded_audio = st.audio_input("Record your answer", key=f"mic_{current}")
            if recorded_audio is not None:
                st.audio(recorded_audio)
                st.info("Your recording is captured. For this prototype, type the answer in the answer box so the AI can evaluate it.")
        except AttributeError:
            st.warning("Voice input needs a newer Streamlit version — run: pip install --upgrade streamlit. Typing your answer works fine for now.")

    if st.button("✓ Check My Answer", type="primary"):
        if not answer.strip():
            st.warning("Please type an answer before checking it.")
        else:
            with st.spinner("👩‍🏫 Your teacher is evaluating your understanding..."):
                try:
                    question_text = safe_get(segment, "question", "Explain this concept in your own words.")
                    expected_answer = safe_get(segment, "expected_answer", "")
                    evaluation = evaluate_answer(question_text, answer, expected_answer)
                    st.session_state.evaluation = evaluation
                    st.session_state.answers.append({"concept": safe_get(segment, "concept", "Lesson concept"), "answer": answer, "evaluation": evaluation})

                    if evaluation.get("status") == "correct":
                        st.session_state.difficulty_mode = "stretch"
                    elif evaluation.get("status") == "partially_correct":
                        st.session_state.difficulty_mode = "standard"
                    else:
                        st.session_state.difficulty_mode = "support"

                    if evaluation["status"] == "correct":
                        st.rerun()
                    elif evaluation["status"] == "partially_correct":
                        st.rerun()
                    else:
                        st.error("🔴 Not quite. Let's look at this concept another way.")
                        with st.spinner("👩‍🏫 Creating a different explanation..."):
                            adaptive = generate_adaptive_explanation(
                                safe_get(segment, "concept", "Lesson concept"), answer, evaluation,
                                st.session_state.language, expected_answer
                            )
                        st.session_state.adaptive = adaptive
                        st.session_state.adaptive_checked = False
                        st.session_state.adaptive_evaluation = None
                        st.rerun()

                except Exception as e:
                    st.error("The answer could not be evaluated.")
                    st.code(str(e))

    if st.session_state.evaluation and st.session_state.adaptive is None:
        evaluation = st.session_state.evaluation
        status = evaluation.get("status", "")
        feedback = evaluation.get("feedback", "")

        if status == "correct":
            st.success("🟢 Your teacher confirms that you understood this concept.")
            if feedback:
                st.info(feedback)
        elif status == "partially_correct":
            st.warning("🟡 Partially correct. Review the feedback before continuing.")
            if feedback:
                st.info(feedback)
            if st.button("Try another explanation", key=f"partial_adapt_{current}"):
                with st.spinner("👩‍🏫 Creating another explanation..."):
                    try:
                        st.session_state.adaptive = generate_adaptive_explanation(
                            safe_get(segment, "concept", "Lesson concept"),
                            st.session_state.get(f"answer_{current}", answer),
                            evaluation,
                            st.session_state.language,
                            safe_get(segment, "expected_answer", "")
                        )
                        st.session_state.adaptive_checked = False
                        st.session_state.adaptive_evaluation = None
                        st.rerun()
                    except Exception as e:
                        st.error("The alternative explanation could not be created.")
                        st.code(str(e))

    if st.session_state.adaptive:
        adaptive = st.session_state.adaptive
        st.divider()
        html('<div class="adaptive-card">')
        st.markdown("### 🔄 Let's try another way")
        st.write(safe_get(adaptive, "explanation", "Let's look at this concept from another angle."))

        analogy = safe_get(adaptive, "analogy", "")
        if analogy:
            st.success("🪄 Analogy: " + analogy)

        example = safe_get(adaptive, "example", "")
        if example:
            st.info("💡 Example: " + example)

        st.markdown("### 🔁 Quick Check")
        check_question = safe_get(adaptive, "check_question", "Explain the concept in your own words.")
        st.write(check_question)

        adaptive_answer = st.text_area(
            "Your answer to the re-check", key=f"adaptive_answer_{current}",
            placeholder="Try answering the new question..."
        )

        if st.button("✓ Check My New Answer", type="primary"):
            if not adaptive_answer.strip():
                st.warning("Please enter an answer before checking.")
            else:
                with st.spinner("👩‍🏫 Your teacher is checking your new answer..."):
                    try:
                        adaptive_evaluation = evaluate_answer(
                            check_question,
                            adaptive_answer,
                            safe_get(adaptive, "expected_answer", safe_get(segment, "expected_answer", ""))
                        )
                        st.session_state.adaptive_evaluation = adaptive_evaluation
                        st.session_state.adaptive_checked = (adaptive_evaluation["status"] == "correct")
                        st.rerun()
                    except Exception as e:
                        st.error("The follow-up answer could not be checked.")
                        st.code(str(e))

        if st.session_state.adaptive_evaluation:
            ae = st.session_state.adaptive_evaluation
            status = ae.get("status", "")
            feedback = ae.get("feedback", "")
            st.markdown("---")

            if status == "correct":
                st.success("🎉 Excellent! Your teacher can see that the new explanation helped you understand the idea.")
                if feedback:
                    st.info(feedback)
                st.success("You can continue to the next concept.")
            elif status == "partially_correct":
                st.warning("🟡 You're getting closer!")
                if feedback:
                    st.write(feedback)
                st.info("Take another look at the explanation and example, then try again.")
            else:
                st.error("🔴 Not quite yet — that's okay.")
                if feedback:
                    st.write(feedback)
                st.info("Your teacher has identified that this concept needs more practice. Review the explanation above before moving forward.")

        html('</div>')

    st.divider()
    nav_left, nav_mid, nav_right = st.columns([1, 2, 1])

    with nav_left:
        if current > 0:
            if st.button("← Previous Concept", use_container_width=True):
                move_to_segment(current - 1)

    with nav_mid:
        st.caption("You can revisit previous concepts at any time.")

    with nav_right:
        # FIX: don't let "Next" unlock on a wrong answer that hasn't been resolved yet
        first_eval = st.session_state.evaluation
        resolved_wrong = (
            first_eval is not None
            and first_eval.get("status") != "correct"
            and not st.session_state.adaptive_checked
        )
        can_continue = st.session_state.evaluation is not None and not resolved_wrong

        if current < total_segments - 1:
            if st.button("Next Concept →", disabled=not can_continue, use_container_width=True):
                move_to_segment(current + 1)
        else:
            if st.button("Finish Lesson →", disabled=not can_continue, type="primary", use_container_width=True):
                lesson_text = "\n".join([safe_get(s, "explanation", "") for s in segments])
                with st.spinner("📝 Your teacher is preparing the final assessment..."):
                    try:
                        st.session_state.quiz = generate_quiz(lesson["title"], lesson_text, st.session_state.language)
                        st.session_state.quiz_answers = {}
                        st.session_state.screen = "quiz"
                        st.rerun()
                    except Exception as e:
                        st.error("The final assessment could not be generated.")
                        st.code(str(e))

# ============================================================
# QUIZ SCREEN
# ============================================================

elif st.session_state.screen == "quiz":

    st.markdown("## 📝 Final Assessment")
    st.caption("Let's check how well you understood the lesson.")

    lesson = st.session_state.lesson
    quiz = st.session_state.quiz

    if not quiz:
        st.error("No quiz is available.")
        if st.button("← Return to Lesson"):
            st.session_state.screen = "lesson"
            st.rerun()
        st.stop()

    questions = quiz.get("questions", [])
    st.progress(0.75)
    st.markdown(f"**{len(questions)} questions · {st.session_state.language}**")
    st.divider()

    for i, question in enumerate(questions):
        st.markdown(f"### Question {i + 1}")
        st.write(question.get("question", ""))
        st.session_state.quiz_answers[i] = st.text_area(
            "Your answer", value=st.session_state.quiz_answers.get(i, ""),
            key=f"final_quiz_{i}", placeholder="Write your answer..."
        )
        st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back to Lesson", use_container_width=True):
            st.session_state.screen = "lesson"
            st.rerun()
    with col2:
        if st.button("📊 Generate My Learning Report", type="primary", use_container_width=True):
            quiz_answers = [
                {
                    "question": q.get("question", ""),
                    "expected": q.get("answer", ""),
                    "student": st.session_state.quiz_answers.get(i, "")
                }
                for i, q in enumerate(questions)
            ]
            with st.spinner("🧠 Analyzing your learning..."):
                try:
                    report = generate_report(lesson["title"], quiz_answers)
                    st.session_state.report = report
                    st.session_state.screen = "report"
                    st.rerun()
                except Exception as e:
                    st.error("The learning report could not be generated.")
                    st.code(str(e))

# ============================================================
# REPORT SCREEN
# ============================================================

elif st.session_state.screen == "report":

    report = st.session_state.report
    if not report:
        st.error("No learning report is available.")
        if st.button("← Start Again"):
            reset_to_setup()
        st.stop()

    st.markdown("## 📊 Your Learning Report")
    st.caption("Your teacher analyzed your performance and created a personalized next step.")
    st.progress(1.0)

    score = report.get("score", 0)
    html(f"""
    <div class="report-score">
        <div class="small-label">LEARNING SCORE</div>
        <div class="report-score-number">{score}%</div>
        <div>Based on your final assessment</div>
    </div>
    """)

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✅ Strong Areas")
        strengths = report.get("strengths", [])
        if strengths:
            for item in strengths:
                st.write("• " + str(item))
        else:
            st.caption("No strong areas were listed.")

    with col2:
        st.markdown("### 📌 Needs Improvement")
        weak_areas = report.get("weak_areas", [])
        if weak_areas:
            for item in weak_areas:
                st.write("• " + str(item))
        else:
            st.caption("No major weak areas were identified.")

    st.divider()
    st.markdown("### 🧠 Misconceptions Detected")
    misconceptions = report.get("misconceptions", [])
    if misconceptions:
        for item in misconceptions:
            st.warning(str(item))
    else:
        st.success("No major misconceptions were detected.")

    st.markdown("### 📚 Recommended Revision")
    st.info(report.get("recommendation", "Continue practicing the concepts from this lesson."))

    st.markdown("### ➡️ Suggested Next Topic")
    st.success(report.get("next_topic", "Continue practicing this topic."))

    st.divider()
    st.markdown("### What would you like to do next?")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔁 Start Another Lesson", type="primary", use_container_width=True):
            reset_to_setup()

    with col2:
        if st.button("📖 Revisit This Lesson", use_container_width=True):
            st.session_state.screen = "lesson"
            st.session_state.current_segment = 0
            st.session_state.evaluation = None
            st.session_state.adaptive = None
            st.session_state.adaptive_checked = False
            st.session_state.adaptive_evaluation = None
            st.rerun()

    st.divider()
    st.caption("TeachAI · Understand → Plan → Explain → Question → Evaluate → Adapt")