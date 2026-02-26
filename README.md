# 🎒 AI Travel Planner for Students

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=for-the-badge&logo=streamlit)
![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-orange?style=for-the-badge&logo=google)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Inference_API-yellow?style=for-the-badge&logo=huggingface)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**An AI-powered, full-stack travel planning web application built specifically for students with limited budgets.**

*Enter your destination, budget, and travel style — get a complete day-by-day itinerary, interactive maps, budget breakdown, and AI chat advisor in seconds.*

</div>

---

## 📋 Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Keys Setup](#api-keys-setup)
- [Usage](#usage)
- [Screenshots](#screenshots)
- [Algorithm](#algorithm)
- [Future Scope](#future-scope)
- [Author](#author)

---

## 📖 About the Project

Planning trips is often time-consuming and expensive, especially for students with limited budgets. Existing travel apps provide generic, one-size-fits-all suggestions that ignore individual financial constraints and preferences.

**AI Travel Planner for Students** solves this by combining **Generative AI**, **NLP models**, and **interactive maps** into a single, free-to-run web application. It generates personalized itineraries tailored to the student's exact budget, travel style, and group size — all within seconds.

> Built as part of the Summer Internship Project — Academic Year 2025-26
> Smt. Kashibai Navale College of Engineering, Department of Computer Engineering

---

## ✨ Features

### 🤖 AI Itinerary Generation
- Uses **Google Gemini 2.5 Flash** to generate complete day-by-day travel plans
- Each day includes morning, afternoon & evening activities with meals, accommodation, and transport
- Structured JSON output with auto-repair for truncated responses
- Retry logic with model fallback chain (Flash Lite → Flash → Pro)

### 🗺️ Interactive Maps
- Color-coded day-wise route maps using **Folium** and **OpenStreetMap**
- Clickable markers for each activity with popup details
- Polyline route connections between locations
- Minimap and fullscreen controls — completely free, no API key needed

### 💰 Student Budget Tracker
- Supports 4 budget tiers: Ultra Budget ($10–30/day) to Comfortable ($100–150/day)
- **Plotly** pie charts (by category) and bar charts (by day)
- Group travel savings calculator — traveling with 2–4 friends cuts costs by 8–15%
- Flight budget guidance and student vs average tourist savings comparison

### 🤗 HuggingFace NLP Tools
- **Sentiment Analysis** — Cardiff RoBERTa model analyzes hotel/destination reviews
- **Text Summarizer** — BART large CNN condenses long destination guides into 2–3 sentences
- **Travel Style Classifier** — BART-MNLI zero-shot classifies travel interests into top 3 styles

### 💬 AI Chat Advisor
- Real-time **Gemini-powered** conversational Q&A
- Context-aware responses about the generated trip
- Pre-built quick-question buttons for common queries

### 🧳 Smart Essentials
- Auto-generated packing checklist based on destination and duration
- Safety tips and emergency contact numbers for every destination
- Student discount suggestions and free activities list

---

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| **Language** | Python 3.10+ |
| **Web Framework** | Streamlit |
| **Generative AI** | Google Gemini 2.5 Flash (`google-generativeai`) |
| **NLP / ML** | HuggingFace Inference API |
| **Maps** | Folium + OpenStreetMap + Nominatim |
| **Data Visualization** | Plotly |
| **HTTP Requests** | Requests |
| **Environment** | python-dotenv |
| **Version Control** | Git / GitHub |

> ✅ All APIs used are **free-tier** — zero cost to run

---

## 🏗️ System Architecture

```
User Input (Streamlit Sidebar)
        │
        ▼
┌─────────────────────┐
│  Presentation Layer  │  ← app.py (7 Tabs UI)
└─────────┬───────────┘
          │
┌─────────▼───────────┐
│    Module Layer      │  ← gemini_module.py
│                      │     huggingface_module.py
│                      │     map_module.py
└─────────┬───────────┘
          │
┌─────────▼───────────┐
│    Utility Layer     │  ← budget_calculator.py
│                      │     ui_components.py
└─────────┬───────────┘
          │
┌─────────▼───────────┐
│    Config Layer      │  ← settings.py + .env
└─────────────────────┘
          │
          ▼
   Output (7 Tabs):
   Overview | Itinerary | Map | Budget | Essentials | AI Tools | Chat
```

---

## 📁 Project Structure

```
ai-travel-planner-students/
│
├── app.py                        # Main Streamlit app — 7-tab interface
├── requirements.txt              # All dependencies
├── .env                          # API keys (gitignored)
├── .env.example                  # Template for collaborators
├── .gitignore                    # Excludes .env, __pycache__, venv
├── README.md                     # Project documentation
│
├── config/
│   └── settings.py               # Constants, model names, budget tiers
│
├── modules/
│   ├── gemini_module.py          # GeminiTravelAI — itinerary + chat
│   ├── huggingface_module.py     # HuggingFaceNLP — sentiment, summarizer, classifier
│   └── map_module.py             # TravelMapGenerator — Folium maps + geocoding
│
└── utils/
    ├── budget_calculator.py      # BudgetCalculator — cost breakdown + charts
    └── ui_components.py          # Reusable Streamlit UI components
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- pip package manager
- Google Gemini API key (free)
- HuggingFace API key (free)

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/your-username/ai-travel-planner-students.git
cd ai-travel-planner-students
```

**2. Create a virtual environment (recommended)**
```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Configure API keys**
```bash
cp .env.example .env
# Open .env and add your API keys
```

**5. Run the application**
```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 🔑 API Keys Setup

### Google Gemini API (Free)
1. Visit [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **Create API Key**
4. Copy and paste into `.env` as `GEMINI_API_KEY=your_key_here`

### HuggingFace API (Free)
1. Visit [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Sign up / Log in
3. Click **New Token** → Select **Read** role
4. Copy and paste into `.env` as `HUGGINGFACE_API_KEY=hf_your_key_here`

### .env File Format
```env
GEMINI_API_KEY=AIzaSy...
HUGGINGFACE_API_KEY=hf_...
```

> ⚠️ Never share your `.env` file or commit it to GitHub. It is already added to `.gitignore`.

---

## 📖 Usage

1. **Open the app** at `localhost:8501`
2. **Fill the sidebar** — enter destination, select budget tier, trip duration, travel style, and group size
3. **Click Generate** — Gemini AI creates your full itinerary in under 30 seconds
4. **Explore the 7 tabs:**

| Tab | Content |
|---|---|
| 📊 Overview | Budget charts, savings summary, free activities, must-try foods |
| 📅 Itinerary | Day-by-day expandable cards with all activities |
| 🗺️ Map | Interactive color-coded route map |
| 💰 Budget | Detailed cost breakdown, group savings, flight guidance |
| 🧳 Essentials | Packing checklist, safety tips, emergency contacts |
| 🤗 AI Tools | Sentiment analysis, summarizer, travel style classifier |
| 💬 Chat | Ask anything about your trip to the AI advisor |


## ⚙️ Algorithm

```
START
  │
  ├─ Step 1: Collect user input (destination, budget, duration, style, group)
  │
  ├─ Step 2: Build structured prompt with all parameters
  │
  ├─ Step 3: Call Gemini API → retry on 429 → fallback to next model if needed
  │
  ├─ Step 4: Parse JSON response
  │           ├─ Success → proceed
  │           └─ Fail → auto-repair truncated brackets → salvage partial data
  │
  ├─ Step 5: Geocode locations via Nominatim → render Folium map
  │
  ├─ Step 6: Aggregate costs → compute per-person and group savings
  │
  ├─ Step 7: (On demand) Run HuggingFace NLP models
  │
  └─ Step 8: Render output across 7 Streamlit tabs
END
```

---

## 🔭 Future Scope

- ✈️ **Flight Search API** — Skyscanner/Amadeus integration for real-time flight prices
- 🏨 **Hotel Booking API** — Booking.com/MakeMyTrip for direct accommodation suggestions
- 🔐 **User Authentication** — Login, signup, and personal trip history
- 🌍 **Multi-City Planning** — Connect multiple destinations in one optimized itinerary
- 🌤️ **Real-Time Weather** — Adjust activities based on live weather forecast
- 📱 **Mobile PWA** — Progressive Web App for on-the-go planning
- 👥 **Collaborative Planning** — Multiple users plan and edit the same trip together
- 💱 **Currency Converter** — Auto-convert budget to local currency

---

## 📦 Dependencies

```txt
streamlit
google-generativeai
requests
folium
plotly
pandas
python-dotenv
```

Install all with:
```bash
pip install -r requirements.txt
```

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

⭐ **Star this repo if you found it helpful!**

Made with ❤️ for students who love to travel smart

</div>
