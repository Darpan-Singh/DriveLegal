# DriveLegal
### AI-Powered Traffic Law & Challan Assistant
**National Road Safety Hackathon 2026 | CoERS, IIT Madras**

---

## What It Does

DriveLegal provides **location-specific, accurate traffic law information** for India and the world through three key features:

| Feature | Description |
|---|---|
| 🤖 **AI Chatbot** | Natural-language Q&A on traffic laws, fines, penalties, documents |
| 🧮 **Challan Calculator** | Exact fine calculator by state, vehicle type, and offence history |
| 📚 **Laws Explorer** | Searchable MV Act 2019 database with speed limits and all violations |
| 🌍 **Global Laws** | Traffic rules for India, USA, UK, UAE, Singapore, Australia, Germany, Canada |

---

## Evaluation Criteria Coverage

| Criterion | How We Address It |
|---|---|
| Legal accuracy | Full MV (Amendment) Act 2019 — all sections, correct fine amounts, imprisonment terms |
| Challan calculator | State-specific overrides for 10 Indian states, repeat-offender logic |
| Information integration | 8 countries with BAC limits, speed rules, emergency numbers |
| UI & accessibility | Dark-mode React app, mobile-responsive, keyboard-accessible, offline support |

---

## Quick Start

### Step 1 — Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
# Server runs at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```
Or double-click **`start_backend.bat`**

### Step 2 — Frontend
```bash
cd frontend
npm install
npm run dev
# App runs at http://localhost:5173
```
Or double-click **`start_frontend.bat`**

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS |
| Backend | Python 3.10+, FastAPI, Uvicorn |
| AI/NLP | Rule-based NLP engine (offline, no API key needed) |
| Data | JSON — MV Act 2019, state-specific fines, global laws |
| Offline | localStorage caching, browser online/offline detection |

---

## Project Structure

```
DriveLegal/
├── backend/
│   ├── main.py              # FastAPI app + chatbot engine
│   ├── requirements.txt
│   └── data/
│       ├── violations.json  # MV Act 2019 violations + speed limits
│       ├── state_fines.json # State-specific overrides for 10 states
│       └── global_laws.json # Traffic laws for 8 countries
├── frontend/
│   └── src/
│       ├── App.jsx
│       └── components/
│           ├── Header.jsx          # Location detection via Nominatim
│           ├── ChatBot.jsx         # Chat UI with typing indicators
│           ├── ChallanCalculator.jsx
│           ├── LawsExplorer.jsx    # Searchable laws DB
│           └── GlobalLaws.jsx      # International comparison
├── start_backend.bat
├── start_frontend.bat
└── README.md
```

---

## Key Features

- **Geo-fenced lookup** — detects city/state via browser GPS + Nominatim reverse geocoding
- **Smart chatbot** — keyword + intent detection, entity extraction (state, vehicle type)
- **Offline support** — API responses cached in localStorage, offline banner shown
- **State overrides** — Delhi, Maharashtra, Karnataka, Tamil Nadu, Telangana, Gujarat, Rajasthan, West Bengal, Punjab, Kerala
- **Global BAC comparison** — visual bar chart comparing alcohol limits across countries
- **E-Challan payment link** — direct link to parivahan.gov.in for online payment

---

## Packages Used

**Backend:**
- `fastapi==0.111.0` — Web framework
- `uvicorn[standard]==0.29.0` — ASGI server
- `pydantic==2.7.1` — Data validation

**Frontend:**
- `react@18` + `react-dom@18` — UI library
- `vite@5` — Build tool
- `tailwindcss@3` — Utility CSS framework
- `react-markdown@9` — Markdown rendering in chat
- `lucide-react@0.395` — Icon set

---

## Assumptions

1. Internet access is used only for reverse geocoding (Nominatim, free/open) and e-challan payment link. Core features work offline.
2. Fine amounts are based on the Motor Vehicles (Amendment) Act, 2019 as notified by MORTH. States that have notified higher fines are reflected in `state_fines.json`.
3. Global laws are simplified summaries for awareness; official local regulations should be consulted for legal proceedings.
4. BAC limit for India: 30mg per 100ml blood (not 0.03% — Indian law quotes mg/100ml directly).
5. The chatbot uses rule-based NLP (no LLM API required), ensuring 100% offline and cost-free operation.

---

## Presentation Slide Outline (7 slides)

1. **Welcome** — Team intro, problem statement
2. **The Problem** — Road accident statistics, compliance gap in India
3. **Our Solution** — DriveLegal: what it does, who it's for
4. **Key Features** — Chatbot, Calculator, Laws DB, Global view
5. **Tech Architecture** — Diagram of frontend ↔ FastAPI ↔ data flow
6. **Demo Screenshots** — UI walkthrough
7. **Thank You** — Hackathon impact, future roadmap

---

*Built for CoERS National Road Safety Hackathon 2026 | IIT Madras*
