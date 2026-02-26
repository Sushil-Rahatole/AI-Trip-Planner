# 🎒 AI Travel Planner for Students

A full-stack AI-powered travel planning application built for students with limited budgets. Integrates Google Gemini AI, HuggingFace NLP models, and interactive maps to generate personalized, budget-friendly travel itineraries.

---

## ✨ Features

| Feature | Description | Powered By |
|---------|-------------|------------|
| 🤖 AI Itinerary | Personalized day-by-day plans with activities, meals, accommodation | Google Gemini |
| 🗺️ Interactive Maps | Color-coded route maps with clickable attraction markers | Folium + OpenStreetMap |
| 💰 Budget Tracker | Breakdown charts, student vs tourist savings, per-person costs | Python + Plotly |
| 😊 Sentiment Analysis | Analyze hotel/destination reviews | HuggingFace (RoBERTa) |
| 📝 Text Summarizer | Summarize long destination descriptions | HuggingFace (BART) |
| 🎯 Travel Style Classifier | Classify your travel personality | HuggingFace (BART-MNLI) |
| 💬 AI Chat | Real-time Q&A with your travel advisor | Google Gemini |
| 🧳 Packing Checklist | Interactive packing list with checkboxes | Streamlit |

---

## 🛠️ Tech Stack

```
ai_travel_planner/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── config/
│   ├── __init__.py
│   └── settings.py                 # All configuration constants
│
├── modules/
│   ├── __init__.py
│   ├── gemini_module.py            # Google Gemini AI integration
│   ├── huggingface_module.py       # HuggingFace NLP models
│   └── map_module.py               # Folium map generation
│
└── utils/
    ├── __init__.py
    ├── budget_calculator.py        # Budget logic & calculations
    └── ui_components.py            # Reusable Streamlit components
```

---

## 🚀 Setup & Run

### 1. Clone / download the project
```bash
cd ai_travel_planner
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get free API keys

**Google Gemini (Required):**
- Go to https://makersuite.google.com/app/apikey
- Create a free API key (Gemini 1.5 Flash is free)

**HuggingFace (Optional — for NLP features):**
- Go to https://huggingface.co/settings/tokens
- Create a free "Read" token

### 4. Run the app
```bash
streamlit run app.py
```

### 5. Enter your API keys in the sidebar and plan your trip!

---

## 📐 Architecture

```
User Input (Sidebar)
        │
        ▼
┌───────────────────────┐
│    app.py (Orchestrator)│
└───────────┬───────────┘
            │
    ┌───────┼───────┐──────────────┐
    ▼       ▼       ▼              ▼
┌───────┐ ┌────┐ ┌──────┐  ┌───────────┐
│Gemini │ │ HF │ │ Map  │  │  Budget   │
│Module │ │NLP │ │Module│  │Calculator │
└───┬───┘ └─┬──┘ └──┬───┘  └─────┬─────┘
    │        │       │             │
    ▼        ▼       ▼             ▼
  JSON   Sentiment  Folium      Charts
Itinerary Analysis   Map       (Plotly)
    │
    └────────────────────────────────────▶ Streamlit UI Tabs
                                           (Overview | Itinerary | Map |
                                            Budget | Essentials | AI Tools | Chat)
```

---

## 💡 Module Descriptions

### `modules/gemini_module.py` — `GeminiTravelAI`
- `generate_itinerary()` — Core function: sends structured prompt to Gemini, parses JSON response
- `generate_destination_insights()` — Quick destination facts
- `chat_with_planner()` — Conversational travel Q&A

### `modules/huggingface_module.py` — `HuggingFaceNLP`
- `analyze_review_sentiment()` — Cardiff RoBERTa sentiment model
- `summarize_destination()` — BART large summarization
- `classify_travel_interest()` — BART MNLI zero-shot classification

### `modules/map_module.py` — `TravelMapGenerator`
- `geocode_destination()` — Free Nominatim geocoding
- `create_itinerary_map()` — Day-by-day color-coded Folium map
- `create_destination_overview_map()` — Overview with attraction markers

### `utils/budget_calculator.py` — `BudgetCalculator`
- `calculate_trip_budget()` — Aggregates costs from itinerary JSON
- `generate_budget_chart_data()` — Prepares Plotly chart data
- `calculate_per_person_cost()` — Group travel savings
- `estimate_flight_budget()` — Flight cost guidance

### `utils/ui_components.py`
- Reusable, styled Streamlit components
- Day cards, metric cards, chart renderers, tip grids

---

## 🎓 Student-Focused Features

- **Budget Categories:** Ultra Budget → Comfortable ($10–$150/day)
- **Savings Comparison:** Shows how much you save vs average tourist
- **Group Travel Calculator:** Cost per person with group discount estimates
- **Student Discounts:** AI-generated discount suggestions per destination
- **Free Activities:** Curated free things to do at every destination
- **Hostel Finder Tips:** Accommodation recommendations for every budget

---

## 📝 Notes

- The app uses **Gemini 1.5 Flash** (free tier, 15 req/min)
- Maps use **OpenStreetMap** (completely free, no API key needed)
- Geocoding uses **Nominatim** (free, rate-limited to 1 req/sec)
- HuggingFace models may take 20-30s to load on first request (cold start)
