# KI Buch-Designer

Ein kleines Tool, mit dem du Rohtext einfügst und automatisch in ein buchähnliches Design umwandelst.

## Features

- Buchähnliche Live-Darstellung im Browser (Cover + Kapitelseiten)
- Versteckte/erweiterte Optionen:
  - automatische Kapitel-Einteilung (mit KI, falls API-Key gesetzt)
  - automatische Übersetzung in beliebige Sprachen (mit KI)
- Fallback ohne API: heuristische Kapitelaufteilung
- Download des erzeugten Kapiteltexts
- KI- oder Standardvorschläge für zusätzliche Premium-Features

## Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Optional: OpenAI aktivieren

```bash
export OPENAI_API_KEY="dein_key"
# optional:
export OPENAI_MODEL="gpt-4.1-mini"
```

Ohne `OPENAI_API_KEY` läuft das Tool weiterhin, nur mit lokalem Fallback.
