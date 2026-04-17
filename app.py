import json
import os
import re
from dataclasses import dataclass
from typing import List

import streamlit as st

try:
    from openai import OpenAI
except Exception:  # package optional at import-time during linting
    OpenAI = None


@dataclass
class Chapter:
    title: str
    content: str


def get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    return OpenAI(api_key=api_key)


def naive_chapter_split(text: str, max_words: int = 220) -> List[Chapter]:
    words = text.split()
    if not words:
        return []

    chunks = []
    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i : i + max_words])
        chunks.append(chunk)

    return [Chapter(title=f"Kapitel {idx + 1}", content=chunk) for idx, chunk in enumerate(chunks)]


def ai_chapter_split(text: str, language: str = "Deutsch") -> List[Chapter]:
    client = get_openai_client()
    if client is None:
        return naive_chapter_split(text)

    prompt = f"""
Teile den folgenden Text sinnvoll in Kapitel ein.
Gib NUR valides JSON zurück im Format:
{{"chapters":[{{"title":"...","content":"..."}}]}}

Anforderungen:
- Sprache: {language}
- Prägnante Kapitelüberschriften
- Keine Halluzinationen, nur den gegebenen Text umstrukturieren

TEXT:
{text}
"""

    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt,
            temperature=0.2,
        )
        raw = response.output_text.strip()
        data = json.loads(raw)
        chapters = data.get("chapters", [])
        parsed = [
            Chapter(
                title=str(item.get("title", "Kapitel")),
                content=str(item.get("content", "")).strip(),
            )
            for item in chapters
            if str(item.get("content", "")).strip()
        ]
        return parsed or naive_chapter_split(text)
    except Exception:
        return naive_chapter_split(text)


def ai_translate(text: str, target_language: str) -> str:
    client = get_openai_client()
    if client is None:
        return text

    prompt = (
        f"Übersetze den folgenden Text idiomatisch und natürlich nach {target_language}. "
        "Behalte Struktur und Absätze bei. Gib nur die Übersetzung zurück.\n\n"
        f"TEXT:\n{text}"
    )

    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt,
            temperature=0.1,
        )
        return response.output_text.strip() or text
    except Exception:
        return text


def ai_feature_suggestions(text: str) -> List[str]:
    client = get_openai_client()
    if client is None:
        return [
            "Automatische Charakter- und Ortsliste inkl. Glossar.",
            "Stilanalyse (Tempo, Satzlänge, Lesbarkeit) mit Optimierungsvorschlägen.",
            "Mehrere Buch-Layouts: Roman, Sachbuch, Kinderbuch, Dark-Mode-E-Reader.",
            "Export nach PDF/EPUB/DOCX inklusive Kapitelverzeichnis.",
            "Plot-Lücken-Scanner: erkennt mögliche Logikbrüche.",
        ]

    prompt = (
        "Du bist Produktdesigner für Schreibtools. "
        "Erstelle 6 kurze Feature-Vorschläge für ein KI-Buchdesign-Tool. "
        "Fokus auf Mehrwert. Gib nur eine nummerierte Liste.\n\n"
        f"Ausgangstext:\n{text[:3000]}"
    )

    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt,
            temperature=0.8,
        )
        raw = response.output_text
        lines = [re.sub(r"^\s*\d+[\).:-]?\s*", "", l).strip() for l in raw.splitlines()]
        return [l for l in lines if l][:6]
    except Exception:
        return [
            "Automatische Charakter- und Ortsliste inkl. Glossar.",
            "Stilanalyse (Tempo, Satzlänge, Lesbarkeit) mit Optimierungsvorschlägen.",
            "Mehrere Buch-Layouts: Roman, Sachbuch, Kinderbuch, Dark-Mode-E-Reader.",
            "Export nach PDF/EPUB/DOCX inklusive Kapitelverzeichnis.",
            "Plot-Lücken-Scanner: erkennt mögliche Logikbrüche.",
        ]


def build_book_html(title: str, author: str, chapters: List[Chapter]) -> str:
    chapter_blocks = "".join(
        f"""
        <section class='chapter'>
            <h2>{chapter.title}</h2>
            <p>{chapter.content.replace(chr(10), '<br><br>')}</p>
        </section>
        """
        for chapter in chapters
    )

    return f"""
    <div class="book-wrapper">
        <article class="book">
            <header class="cover">
                <div class="author">{author}</div>
                <h1>{title}</h1>
                <div class="subtitle">KI-gestaltete Buchansicht</div>
            </header>
            {chapter_blocks}
        </article>
    </div>
    """


def main():
    st.set_page_config(page_title="Buch-Designer", page_icon="📖", layout="wide")

    st.markdown(
        """
        <style>
        .stApp {background: linear-gradient(160deg, #f4efe6 0%, #e9dcc9 100%);} 
        .book-wrapper {display:flex; justify-content:center; padding:1rem 0 2rem 0;}
        .book {
            width:min(860px, 96%);
            background:#fffaf0;
            border:1px solid #d6c5a8;
            box-shadow:0 12px 30px rgba(60, 40, 20, .20);
            border-radius:10px;
            overflow:hidden;
            font-family: "Georgia", serif;
            line-height:1.7;
            color:#2d2217;
        }
        .cover {
            background: radial-gradient(circle at top left, #6d4c41, #3e2723);
            color:#fdf2e4;
            padding:2.2rem 2rem;
            border-bottom:6px solid #c6a97d;
        }
        .cover h1 {margin:0.1rem 0; font-size:2.1rem; letter-spacing:.5px;}
        .author {font-size:.95rem; opacity:.9; text-transform:uppercase; letter-spacing:1px;}
        .subtitle {font-size:.95rem; opacity:.85;}
        .chapter {padding:1.5rem 2rem; border-bottom:1px dashed #e0d2bd;}
        .chapter h2 {font-size:1.35rem; margin-bottom:.8rem; color:#4f3528;}
        .chapter p {font-size:1.05rem; text-align:justify;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("📖 KI Buch-Designer")
    st.caption("Füge Text ein und erhalte automatisch ein buchähnliches Layout mit optionaler KI-Kapitelstruktur & Übersetzung.")

    col1, col2 = st.columns([1, 1])

    with col1:
        title = st.text_input("Buchtitel", "Mein Manuskript")
        author = st.text_input("Autor", "Unbekannt")
        text = st.text_area("Rohtext", height=300, placeholder="Hier deinen Text einfügen...")

        with st.expander("🔒 Erweiterte (versteckte) Optionen", expanded=False):
            use_ai_chapters = st.checkbox("Automatische Kapitel-Einteilung mit KI", value=True)
            auto_translate = st.checkbox("Automatische Übersetzung", value=False)
            target_language = st.text_input("Zielsprache", "Englisch")
            ui_language = st.selectbox("Ausgabe-Sprache für Kapitelüberschriften", ["Deutsch", "Englisch", "Spanisch"], index=0)

        run = st.button("✨ In Buch-Design verwandeln", type="primary")

    with col2:
        st.subheader("Weitere clevere Features (Vorschläge)")
        suggestions = ai_feature_suggestions(text) if text else [
            "Mehrere Buch-Layouts (Roman/Sachbuch/Kinderbuch)",
            "KI-Lektorat für Stil, Grammatik und Spannungsbogen",
            "Illustrations-Prompts je Kapitel",
            "Figuren-Memory mit Beziehungen und Entwicklung",
            "1-Klick Export nach PDF, EPUB und DOCX",
        ]
        for idea in suggestions:
            st.markdown(f"- {idea}")

    if run:
        if not text.strip():
            st.warning("Bitte zuerst einen Text einfügen.")
            return

        working_text = text.strip()

        if auto_translate:
            working_text = ai_translate(working_text, target_language)
            st.info(f"Text wurde (wenn API aktiv ist) nach **{target_language}** übersetzt.")

        chapters = ai_chapter_split(working_text, language=ui_language) if use_ai_chapters else [Chapter("Kapitel 1", working_text)]
        html = build_book_html(title=title, author=author, chapters=chapters)

        st.subheader("Live-Vorschau")
        st.markdown(html, unsafe_allow_html=True)

        full_text = "\n\n".join(f"{c.title}\n{c.content}" for c in chapters)
        st.download_button(
            "⬇️ Kapiteltext herunterladen",
            data=full_text,
            file_name="buch_kapitel.txt",
            mime="text/plain",
        )


if __name__ == "__main__":
    main()
