# AI Agents

[![Python](https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/streamlit-apps-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

A collection of small Python agents for health and fitness, medical imaging, wound assessment, patient intake, and a real-estate example, plus a basic OpenAI Agents SDK sketch.

## Overview

Each folder is a standalone demo: a Streamlit app or a short script that talks to an LLM. Most Streamlit apps take a Google AI / Gemini key through `st.text_input`. `patient_intake/patient_ai.py` reads `GOOGLE_API_KEY` from the environment. `openai_agents_sdk/v1_basic_agent.py` loads a `.env` and uses the OpenAI Agents SDK (`gpt-4o-mini`). This repo does **not** include a third-party Deepskin clone, virtual environments, or any clinical datasets.

These apps are prototypes for general information only.

## Features

- `AI_health_fitness/health_agent.py` — Streamlit fitness and dietary plan assistant (Gemini key in the UI)
- `AI_medicalImagingAgent/ai_agent.py` — Streamlit medical-imaging assistant (Gemini key in the UI)
- `AI_wound_agent/woundAgent.py` — Streamlit wound-assessment assistant (Gemini key in the UI)
- `AI_real_estate_agent/real_estate_agent.py` — Streamlit property-finding demo (Gemini and Firecrawl keys in the UI)
- `patient_intake/patient_ai.py` — CLI-style intake sketch using `GOOGLE_API_KEY`
- `openai_agents_sdk/v1_basic_agent.py` — minimal OpenAI Agents SDK example

## Tech stack

Python, Streamlit, `python-dotenv`, Google Gemini / `google-generativeai` for the health and imaging demos, Firecrawl for the real-estate demo, and the OpenAI Agents SDK for the basic sketch.

## Project structure

```
.
├── AI_health_fitness/health_agent.py
├── AI_medicalImagingAgent/ai_agent.py
├── AI_wound_agent/woundAgent.py
├── AI_real_estate_agent/real_estate_agent.py
├── patient_intake/patient_ai.py
└── openai_agents_sdk/v1_basic_agent.py
```

## Setup

**Prerequisites:** Python 3 and the API key required by the demo you are running (a Google AI / Gemini key for most apps; an OpenAI key for `v1_basic_agent.py`; a Firecrawl key as well for the real-estate demo).

```bash
git clone https://github.com/puneetgani/AI_Agents.git
cd AI_Agents
python -m venv .venv
source .venv/bin/activate
pip install streamlit python-dotenv google-generativeai
# Add any other imports used by the specific script you run (for example, the OpenAI Agents SDK or Firecrawl).
```

If a script reads the environment, copy `.env.example` to `.env` and fill in the placeholders:

```bash
cp .env.example .env
```

```bash
GOOGLE_API_KEY=your_google_api_key_here
# For openai_agents_sdk/v1_basic_agent.py:
OPENAI_API_KEY=your_openai_api_key_here
```

Otherwise paste the key into the Streamlit text field when the app starts. Do not commit `.env` files or keys.

## Usage

```bash
streamlit run AI_health_fitness/health_agent.py
streamlit run AI_medicalImagingAgent/ai_agent.py
streamlit run AI_wound_agent/woundAgent.py
streamlit run AI_real_estate_agent/real_estate_agent.py
python patient_intake/patient_ai.py
python openai_agents_sdk/v1_basic_agent.py
```

## Data & models

No patient records, model weights, or API keys are included. You provide credentials and any input files at run time.

## Disclaimer

This project is for education and demonstration only. It is **not** a medical device and is **not for clinical use**. It does not provide professional medical advice.


Created by [Puneet Gani](https://github.com/puneetgani).
