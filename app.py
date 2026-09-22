

import csv
import io
import json
import re
import string
from collections import Counter
from datetime import datetime, timezone

import streamlit as st
from langdetect import DetectorFactory, detect_langs

# Deterministic results on every run
DetectorFactory.seed = 0

st.set_page_config(
    page_title="Language Detection & Analysis Engine",
    layout="wide",
    initial_sidebar_state="expanded",
)

 
# Styling


st.markdown(
    """
    <style>
        html, body, [class*="css"] {
            font-family: "Inter", "Segoe UI", system-ui, sans-serif;
        }
        .stApp { background-color: #f8fafc; }
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }
        .block-container { padding-top: 2.2rem; max-width: 1200px; }

        .app-kicker {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #2563eb;
            margin-bottom: 0.3rem;
        }
        .app-title {
            font-size: 2.1rem;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.15;
            margin-bottom: 0.4rem;
        }
        .app-subtitle {
            font-size: 0.98rem;
            color: #64748b;
            margin-bottom: 1.6rem;
        }

        .result-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
        }
        .card-label {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #64748b;
            margin-bottom: 0.45rem;
        }
        .card-value {
            font-size: 2.2rem;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.2;
        }
        .card-meta {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.5rem;
            margin-top: 0.9rem;
        }
        .chip {
            background: #f1f5f9;
            border: 1px solid #e2e8f0;
            color: #334155;
            font-size: 0.8rem;
            font-weight: 600;
            padding: 0.25rem 0.7rem;
            border-radius: 9999px;
        }
        .chip code { background: none; padding: 0; color: #1d4ed8; font-weight: 700; }

        .badge {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            padding: 0.28rem 0.7rem;
            border-radius: 9999px;
        }
        .badge-high { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }
        .badge-moderate { background: #fef3c7; color: #92400e; border: 1px solid #fde68a; }
        .badge-low { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; }

        .section-label {
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #475569;
            margin: 1.4rem 0 0.5rem 0;
        }

        .cand-row {
            display: flex;
            align-items: baseline;
            gap: 0.5rem;
            margin: 0.55rem 0 0.1rem 0;
        }
        .cand-name { font-weight: 600; color: #0f172a; font-size: 0.92rem; }
        .cand-code { color: #94a3b8; font-size: 0.78rem; }
        .cand-prob {
            margin-left: auto;
            color: #1d4ed8;
            font-weight: 700;
            font-size: 0.85rem;
            font-variant-numeric: tabular-nums;
        }

        .script-pill {
            display: inline-block;
            background: #f1f5f9;
            border: 1px solid #e2e8f0;
            color: #334155;
            font-size: 0.8rem;
            font-weight: 600;
            padding: 0.3rem 0.8rem;
            border-radius: 9999px;
            margin: 0 0.4rem 0.4rem 0;
        }
        .script-pill span { color: #2563eb; font-weight: 700; }

        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 0.85rem 1rem;
        }
        div[data-testid="stMetricLabel"] p {
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #64748b;
        }
        div[data-testid="stMetricValue"] { color: #0f172a; font-weight: 700; }

        div[data-testid="stButton"] button { border-radius: 8px; font-weight: 600; }
        div[data-testid="stButton"] button[kind="primary"] {
            background-color: #2563eb;
            border-color: #2563eb;
        }

        .stExpander details, div[data-testid="stExpander"] details {
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            background: #ffffff;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# 
# Constants
# 

LANGUAGES = {
    "af": "Afrikaans", "ar": "Arabic", "bg": "Bulgarian", "bn": "Bengali",
    "ca": "Catalan", "cs": "Czech", "cy": "Welsh", "da": "Danish", "de": "German",
    "el": "Greek", "en": "English", "es": "Spanish", "et": "Estonian",
    "fa": "Persian", "fi": "Finnish", "fr": "French", "gu": "Gujarati",
    "he": "Hebrew", "hi": "Hindi", "hr": "Croatian", "hu": "Hungarian",
    "id": "Indonesian", "it": "Italian", "ja": "Japanese", "kn": "Kannada",
    "ko": "Korean", "lt": "Lithuanian", "lv": "Latvian", "mk": "Macedonian",
    "ml": "Malayalam", "mr": "Marathi", "ne": "Nepali", "nl": "Dutch",
    "no": "Norwegian", "pa": "Punjabi", "pl": "Polish", "pt": "Portuguese",
    "ro": "Romanian", "ru": "Russian", "sk": "Slovak", "sl": "Slovenian",
    "so": "Somali", "sq": "Albanian", "sv": "Swedish", "sw": "Swahili",
    "ta": "Tamil", "te": "Telugu", "th": "Thai", "tl": "Tagalog",
    "tr": "Turkish", "uk": "Ukrainian", "ur": "Urdu", "vi": "Vietnamese",
    "zh-cn": "Chinese (Simplified)", "zh-tw": "Chinese (Traditional)",
}

PRESET_PLACEHOLDER = "Select a sample text"

PRESETS = {
    PRESET_PLACEHOLDER: "",
    "English": (
        "Streamlit is an open-source Python library that makes it easy to create "
        "and share beautiful, custom web apps for machine learning and data science. "
        "Developers prefer it because a full interactive dashboard can be built in "
        "a few dozen lines of code."
    ),
    "Spanish": (
        "Streamlit es una biblioteca de Python de código abierto que facilita la "
        "creación y el intercambio de aplicaciones web personalizadas. Es muy popular "
        "entre los científicos de datos porque permite construir interfaces "
        "interactivas sin experiencia en desarrollo frontend."
    ),
    "French": (
        "Streamlit est une bibliothèque Python open source qui permet de créer et de "
        "partager facilement de superbes applications web personnalisées. Elle est "
        "très appréciée des data scientists car elle permet de construire des "
        "interfaces interactives sans expérience du frontend."
    ),
    "German": (
        "Streamlit ist eine Open-Source-Python-Bibliothek, mit der sich benutzerdefinierte "
        "Web-Apps für maschinelles Lernen und Datenwissenschaft einfach erstellen und "
        "teilen lassen. Sie ist bei Datenwissenschaftlern beliebt, weil sie interaktive "
        "Oberflächen ohne Frontend-Erfahrung ermöglicht."
    ),
    "Portuguese": (
        "Streamlit é uma biblioteca Python de código aberto que facilita a criação e o "
        "compartilhamento de aplicativos web personalizados. Ela é muito popular entre "
        "cientistas de dados porque permite construir interfaces interativas sem "
        "experiência em desenvolvimento frontend."
    ),
    "Italian": (
        "Streamlit è una libreria Python open source che semplifica la creazione e la "
        "condivisione di applicazioni web personalizzate. È molto apprezzata dagli "
        "analisti di dati perché consente di costruire interfacce interattive senza "
        "esperienza di sviluppo frontend."
    ),
    "Dutch": (
        "Streamlit is een open-source Python-bibliotheek waarmee je eenvoudig prachtige, "
        "aangepaste webapps maakt en deelt. De bibliotheek is populair onder "
        "data-analisten omdat interactieve interfaces mogelijk zijn zonder "
        "frontend-ervaring."
    ),
    "Russian": (
        "Streamlit — это Python-библиотека с открытым исходным кодом, которая упрощает "
        "создание и обмен пользовательскими веб-приложениями. Она популярна среди "
        "специалистов по данным, потому что позволяет создавать интерактивные "
        "интерфейсы без опыта фронтенд-разработки."
    ),
    "Polish": (
        "Streamlit to biblioteka języka Python o otwartym kodzie, która ułatwia tworzenie "
        "i udostępnianie niestandardowych aplikacji internetowych. Jest popularna wśród "
        "analityków danych, ponieważ pozwala budować interaktywne interfejsy bez "
        "doświadczenia w frontendzie."
    ),
    "Turkish": (
        "Streamlit, makine öğrenmesi ve veri bilimi için özel web uygulamaları oluşturmayı "
        "ve paylaşmayı kolaylaştıran açık kaynaklı bir Python kütüphanesidir. Veri "
        "analistleri arasında popülerdir çünkü ön uç deneyimi olmadan etkileşimli "
        "arayüzler oluşturmayı sağlar."
    ),
    "Arabic": (
        "Streamlit هي مكتبة بايثون مفتوحة المصدر تسهّل إنشاء تطبيقات ويب مخصصة ومشاركتها. "
        "وهي شائعة بين علماء البيانات لأنها تتيح بناء واجهات تفاعلية دون خبرة في تطوير "
        "الواجهات الأمامية."
    ),
    "Hebrew": (
        "Streamlit היא ספריית פייתון בקוד פתוח שמקלה על יצירה ושיתוף של אפליקציות ווב "
        "מותאמות אישית. הספרייה פופולרית בקרב מדעני נתונים כי היא מאפשרת לבנות ממשקים "
        "אינטראקטיביים ללא ניסיון בפיתוח צד לקוח."
    ),
    "Hindi": (
        "Streamlit एक ओपन-सोर्स पायथन लाइब्रेरी है जो मशीन लर्निंग और डेटा विज्ञान के लिए "
        "सुंदर कस्टम वेब ऐप्स बनाना और साझा करना आसान बनाती है। यह डेटा वैज्ञानिकों के बीच "
        "लोकप्रिय है क्योंकि इससे बिना फ्रंटएंड अनुभव के इंटरैक्टिव इंटरफेस बनाए जा सकते हैं।"
    ),
    "Japanese": (
        "Streamlitは、機械学習やデータサイエンスのための美しいカスタムWebアプリを簡単に作成して共有できる"
        "オープンソースのPythonライブラリです。フロントエンドの経験がなくても対話的なインターフェースを"
        "構築できるため、データサイエンティストの間で人気があります。"
    ),
    "Korean": (
        "Streamlit은 머신 러닝과 데이터 과학을 위한 맞춤형 웹 앱을 쉽게 만들고 공유할 수 있는 "
        "오픈 소스 파이썬 라이브러리입니다. 프런트엔드 경험 없이도 대화형 인터페이스를 구축할 수 "
        "있어 데이터 과학자들 사이에서 인기가 높습니다."
    ),
    "Chinese (Simplified)": (
        "Streamlit 是一个开源 Python 库，可以轻松为机器学习和数据科学创建和共享精美的自定义 Web 应用。"
        "由于无需前端经验即可构建交互式界面，它在数据科学家中非常流行。"
    ),
    "Thai": (
        "Streamlit เป็นไลบรารี Python แบบโอเพนซอร์สที่ช่วยให้การสร้างและแชร์เว็บแอปแบบกำหนดเอง "
        "สำหรับการเรียนรู้ของเครื่องและวิทยาศาสตร์ข้อมูลเป็นเรื่องง่าย ไลบรารีนี้ได้รับความนิยม "
        "เพราะสามารถสร้างอินเทอร์เฟซแบบโต้ตอบได้โดยไม่ต้องมีประสบการณ์ด้านฟรอนต์เอนด์"
    ),
    "Vietnamese": (
        "Streamlit là thư viện Python mã nguồn mở giúp dễ dàng tạo và chia sẻ các ứng dụng "
        "web tùy chỉnh cho máy học và khoa học dữ liệu. Thư viện này phổ biến trong giới "
        "phân tích dữ liệu vì cho phép xây dựng giao diện tương tác mà không cần kinh "
        "nghiệm phát triển giao diện người dùng."
    ),
    "Mixed (multi-language demo)": (
        "This sentence is written in English. Esta frase está escrita en español. "
        "Dieser Satz ist auf Deutsch geschrieben. この文は日本語で書かれています。"
        "هذه الجملة مكتوبة باللغة العربية."
    ),
}

SCRIPT_PATTERNS = {
    "Latin": r"[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]",
    "Cyrillic": r"[\u0400-\u04FF]",
    "Greek": r"[\u0370-\u03FF\u1F00-\u1FFF]",
    "Arabic": r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]",
    "Hebrew": r"[\u0590-\u05FF]",
    "Devanagari": r"[\u0900-\u097F]",
    "Bengali": r"[\u0980-\u09FF]",
    "Tamil": r"[\u0B80-\u0BFF]",
    "Telugu": r"[\u0C00-\u0C7F]",
    "Thai": r"[\u0E00-\u0E7F]",
    "Korean": r"[\uAC00-\uD7AF\u1100-\u11FF]",
    "Japanese kana": r"[\u3040-\u30FF]",
    "Han": r"[\u4E00-\u9FFF\u3400-\u4DBF]",
}
SCRIPT_COMPILED = {name: re.compile(pattern) for name, pattern in SCRIPT_PATTERNS.items()}

# Split on sentence punctuation followed by whitespace, on CJK/Devanagari
# terminators even without whitespace, and on newlines.
SENTENCE_SPLIT = re.compile(r"(?<=[.!?…。！？।॥])\s+|(?<=[。！？।॥])|\n+")

# 
# Cached analysis functions
# 


@st.cache_data(show_spinner=False)
def detect_languages(text):
    """Return a ranked list of (code, probability) tuples, or [] if undetectable."""
    try:
        return [(pred.lang, float(pred.prob)) for pred in detect_langs(text)]
    except Exception:
        return []


@st.cache_data(show_spinner=False)
def compute_statistics(text):
    """Return word, character, sentence, and readability statistics."""
    tokens = [word.strip(string.punctuation + "…—–") for word in text.split()]
    words = [token for token in tokens if token]
    word_count = len(words)
    unique_words = len(set(words))
    sentence_parts = [part for part in SENTENCE_SPLIT.split(text) if part.strip()]
    return {
        "words": word_count,
        "unique_words": unique_words,
        "lexical_diversity": round(unique_words / word_count * 100, 1) if word_count else 0.0,
        "characters": len(text),
        "characters_no_spaces": len("".join(text.split())),
        "sentences": len(sentence_parts) if word_count else 0,
        "reading_seconds": int(round(word_count / 200 * 60)),
        "top_words": Counter(w.lower() for w in words if len(w) >= 3).most_common(5),
    }


@st.cache_data(show_spinner=False)
def script_profile(text):
    """Return [(script_name, count, share)] ranked by character count."""
    counts = {name: len(pattern.findall(text)) for name, pattern in SCRIPT_COMPILED.items()}
    total = sum(counts.values())
    if not total:
        return []
    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    return [(name, count, count / total) for name, count in ranked if count > 0]


@st.cache_data(show_spinner=False)
def analyze_segments(text):
    """Detect the language of each sentence or line independently."""
    parts = [part.strip() for part in SENTENCE_SPLIT.split(text)]
    rows = []
    for index, segment in enumerate(parts, start=1):
        if len(segment) < 3:
            continue
        predictions = detect_languages(segment)
        if not predictions:
            continue
        code, probability = predictions[0]
        rows.append(
            {
                "#": index,
                "Segment": segment[:80] + "..." if len(segment) > 80 else segment,
                "Language": LANGUAGES.get(code, "Unknown"),
                "Code": code,
                "Confidence": f"{probability * 100:.1f}%",
            }
        )
    return rows


# 
# Helpers
# 


def format_duration(seconds):
    seconds = max(int(seconds), 0)
    if seconds < 60:
        return f"{seconds}s"
    minutes, remaining = divmod(seconds, 60)
    return f"{minutes}m {remaining:02d}s"


def reliability_of(probability):
    if probability >= 0.90:
        return "High", "badge-high"
    if probability >= 0.65:
        return "Moderate", "badge-moderate"
    return "Low", "badge-low"


def candidates_csv(predictions):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["rank", "language", "iso_code", "probability"])
    for rank, (code, probability) in enumerate(predictions, start=1):
        writer.writerow([rank, LANGUAGES.get(code, "Unknown"), code, f"{probability:.4f}"])
    return buffer.getvalue()


def build_report(text, predictions, stats, segments, reliability_label):
    primary = None
    if predictions:
        code, probability = predictions[0]
        primary = {
            "language": LANGUAGES.get(code, "Unknown"),
            "code": code,
            "confidence": round(probability, 4),
        }
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "primary_language": primary,
        "reliability": reliability_label,
        "candidates": [
            {
                "rank": rank,
                "code": code,
                "language": LANGUAGES.get(code, "Unknown"),
                "probability": round(prob, 4),
            }
            for rank, (code, prob) in enumerate(predictions, start=1)
        ],
        "statistics": stats,
        "segments": segments,
        "text_preview": text[:300] + ("..." if len(text) > 300 else ""),
    }


def clear_all():
    st.session_state.text_input = ""
    st.session_state.loaded_preset = None
    st.session_state.upload_fingerprint = None
    st.session_state.result_cache = None
    st.session_state.preset_select = PRESET_PLACEHOLDER


 
# Session state
 

for key, default in (
    ("text_input", ""),
    ("loaded_preset", None),
    ("upload_fingerprint", None),
    ("result_cache", None),
):
    st.session_state.setdefault(key, default)

 
# Sidebar: controls


with st.sidebar:
    st.markdown("### Engine controls")
    st.caption("Configure detection behavior and review text statistics.")

    mode = st.radio(
        "Detection mode",
        ["Real-time", "Manual"],
        horizontal=True,
        help=(
            "Real-time analyzes the text on every keystroke. Manual waits for the "
            "button click and keeps the last result stable while you edit."
        ),
    )

    with st.expander("Detection options"):
        top_n = st.slider("Candidates to display", min_value=2, max_value=8, value=5)
        run_segments = st.checkbox("Per-sentence breakdown", value=True)

    st.divider()
    st.markdown("##### Sample texts")
    selected_preset = st.selectbox(
        "Sample text",
        list(PRESETS.keys()),
        key="preset_select",
        label_visibility="collapsed",
    )
    if selected_preset != PRESET_PLACEHOLDER and st.session_state.loaded_preset != selected_preset:
        st.session_state.loaded_preset = selected_preset
        st.session_state.text_input = PRESETS[selected_preset]

    uploaded = st.file_uploader("Or upload a text file", type=["txt", "md", "log"])
    if uploaded is None:
        st.session_state.upload_fingerprint = None
    else:
        fingerprint = f"{uploaded.name}|{uploaded.size}"
        if st.session_state.upload_fingerprint != fingerprint:
            st.session_state.upload_fingerprint = fingerprint
            st.session_state.text_input = uploaded.getvalue().decode("utf-8", errors="replace")

    st.button("Clear input", on_click=clear_all, use_container_width=True)

    with st.expander("How to use"):
        st.markdown(
            "1. Paste text, load a sample, or upload a file.\n\n"
            "2. Read the primary language, confidence, and reliability badge.\n\n"
            "3. Inspect candidate scores, per-sentence shifts, and the script profile.\n\n"
            "4. Export the analysis as JSON or CSV."
        )

 
# Header
 

st.markdown('<div class="app-kicker">Text intelligence workspace</div>', unsafe_allow_html=True)
st.markdown('<div class="app-title">Language Detection Engine</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-subtitle">Identify the language of any text with ranked confidence '
    "scoring, per-sentence analysis, script profiling, and exportable reports.</div>",
    unsafe_allow_html=True,
)

 
# Input column


col_input, col_results = st.columns([1.05, 0.95], gap="large")

with col_input:
    st.subheader("Text input")
    text = st.text_area(
        "Text to analyze",
        key="text_input",
        height=280,
        placeholder=(
            "Type or paste text here. Longer samples (50+ characters) produce "
            "more reliable results."
        ),
    )
    run_clicked = False
    if mode == "Manual":
        run_clicked = st.button("Run detection analysis", type="primary", use_container_width=True)

 
# Detection (cached; stable results in Manual mode via session cache)


normalized = text.strip()

if normalized:
    if mode == "Real-time" or run_clicked:
        predictions = detect_languages(normalized)
        st.session_state.result_cache = {"text": normalized, "predictions": predictions}
    else:
        cache = st.session_state.result_cache
        predictions = cache["predictions"] if cache and cache["text"] == normalized else None
else:
    predictions = None

 
# Results column
 

with col_results:
    st.subheader("Analysis results")

    if not normalized:
        st.info("Enter text on the left, load a sample, or upload a file to begin.")
    elif predictions is None:
        st.info("Press 'Run detection analysis' to analyze the current text.")
    elif not predictions:
        st.error("The text could not be recognized. Try a longer or more coherent sample.")
    else:
        primary_code, primary_prob = predictions[0]
        primary_name = LANGUAGES.get(primary_code, "Unknown")
        reliability_label, reliability_class = reliability_of(primary_prob)
        stats = compute_statistics(normalized)

        st.markdown(
            f"""
            <div class="result-card">
                <div class="card-label">Primary detected language</div>
                <div class="card-value">{primary_name}</div>
                <div class="card-meta">
                    <span class="chip">ISO <code>{primary_code}</code></span>
                    <span class="chip">Confidence {primary_prob * 100:.1f}%</span>
                    <span class="badge {reliability_class}">{reliability_label} reliability</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if len(predictions) >= 2 and primary_prob - predictions[1][1] < 0.15:
            runner_code = predictions[1][0]
            st.warning(
                f"Close call: {LANGUAGES.get(runner_code, runner_code)} trails by only "
                f"{(primary_prob - predictions[1][1]) * 100:.1f} percentage points. "
                "Longer input improves separation."
            )
        if primary_prob < 0.65:
            st.warning("Confidence is low. Check for mixed languages or add more text.")

        st.markdown('<div class="section-label">Candidate breakdown</div>', unsafe_allow_html=True)
        shown = predictions[:top_n]
        for cand_code, cand_prob in shown:
            cand_name = LANGUAGES.get(cand_code, "Unknown")
            st.markdown(
                f'<div class="cand-row"><span class="cand-name">{cand_name}</span>'
                f'<span class="cand-code">{cand_code}</span>'
                f'<span class="cand-prob">{cand_prob * 100:.2f}%</span></div>',
                unsafe_allow_html=True,
            )
            st.progress(min(max(cand_prob, 0.0), 1.0))
        hidden = len(predictions) - len(shown)
        if hidden > 0:
            st.caption(
                f"{hidden} lower-probability candidates omitted. Raise the slider in "
                "the sidebar to show more."
            )

        segment_rows = analyze_segments(normalized)
        if run_segments:
            st.markdown('<div class="section-label">Per-sentence breakdown</div>', unsafe_allow_html=True)
            if len(segment_rows) >= 2:
                st.dataframe(
                    segment_rows,
                    hide_index=True,
                    use_container_width=True,
                    column_config={
                        "#": st.column_config.NumberColumn(width="small"),
                        "Segment": st.column_config.TextColumn(width="large"),
                        "Language": st.column_config.TextColumn(width="small"),
                        "Code": st.column_config.TextColumn(width="small"),
                        "Confidence": st.column_config.TextColumn(width="small"),
                    },
                )
            else:
                st.caption("Add at least two sentences or lines to see per-sentence shifts.")

        scripts = script_profile(normalized)
        if scripts:
            st.markdown('<div class="section-label">Script profile</div>', unsafe_allow_html=True)
            pills = "".join(
                f'<span class="script-pill">{name} <span>{share * 100:.0f}%</span></span>'
                for name, _count, share in scripts
            )
            st.markdown(f"<div>{pills}</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-label">Export</div>', unsafe_allow_html=True)
        report = build_report(normalized, predictions, stats, segment_rows, reliability_label)
        export_json, export_csv = st.columns(2)
        export_json.download_button(
            "Download JSON report",
            data=json.dumps(report, indent=2, ensure_ascii=False),
            file_name="language_report.json",
            mime="application/json",
            use_container_width=True,
        )
        export_csv.download_button(
            "Download candidates CSV",
            data=candidates_csv(predictions),
            file_name="language_candidates.csv",
            mime="text/csv",
            use_container_width=True,
        )

 
# Sidebar: text statistics (computed on cached function; cheap on every rerun)


if normalized:
    sidebar_stats = compute_statistics(normalized)
    with st.sidebar:
        st.divider()
        st.markdown("##### Text statistics")
        stat_left, stat_right = st.columns(2)
        with stat_left:
            st.metric("Words", sidebar_stats["words"])
            st.metric("Unique words", sidebar_stats["unique_words"])
            st.metric("Sentences", sidebar_stats["sentences"])
        with stat_right:
            st.metric("Characters", sidebar_stats["characters"])
            st.metric("Lexical diversity", f'{sidebar_stats["lexical_diversity"]}%')
            st.metric("Reading time", format_duration(sidebar_stats["reading_seconds"]))
        if sidebar_stats["top_words"]:
            with st.expander("Most frequent words"):
                peak = sidebar_stats["top_words"][0][1]
                for word, count in sidebar_stats["top_words"]:
                    st.markdown(
                        f'<div class="cand-row"><span class="cand-name">{word}</span>'
                        f'<span class="cand-prob">{count}</span></div>',
                        unsafe_allow_html=True,
                    )
                    st.progress(min(count / peak, 1.0))

st.caption(
    "Engine: langdetect · 55 languages supported · Results are probabilistic; "
    "verify critical classifications manually."
)