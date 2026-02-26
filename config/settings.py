"""
Configuration settings for AI Travel Planner
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys - loaded from .env (never hardcode keys here!)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")

# Gemini Model Config
GEMINI_MODEL = "gemini-3-flash-preview"
GEMINI_MAX_TOKENS = 8192
GEMINI_TEMPERATURE = 0.7

# HuggingFace Models
HF_SENTIMENT_MODEL = "cardiffnlp/twitter-roberta-base-sentiment-latest"
HF_SUMMARIZER_MODEL = "facebook/bart-large-cnn"

# App Config
APP_TITLE = "🎒 AI Travel Planner for Students"
APP_ICON = "✈️"
APP_THEME = "dark"

# Budget Categories (USD per day)
BUDGET_CATEGORIES = {
    "Ultra Budget": {"min": 10, "max": 30, "emoji": "🪙"},
    "Budget": {"min": 30, "max": 60, "emoji": "💰"},
    "Moderate": {"min": 60, "max": 100, "emoji": "💳"},
    "Comfortable": {"min": 100, "max": 150, "emoji": "💎"},
}

# Travel Styles
TRAVEL_STYLES = [
    "Adventure & Outdoors",
    "Cultural & Historical",
    "Food & Culinary",
    "Relaxation & Leisure",
    "Budget Backpacking",
    "Photography & Sightseeing",
    "Nightlife & Social",
    "Academic & Museum Hopping",
]

# Trip Durations
TRIP_DURATIONS = [1, 2, 3, 4, 5, 7, 10, 14]

# Popular Student Destinations
POPULAR_DESTINATIONS = [
    "Bangkok, Thailand",
    "Bali, Indonesia",
    "Prague, Czech Republic",
    "Lisbon, Portugal",
    "Budapest, Hungary",
    "Chiang Mai, Thailand",
    "Vietnam (Ho Chi Minh + Hanoi)",
    "Morocco",
    "Peru (Machu Picchu)",
    "Japan (Tokyo + Kyoto)",
    "Spain (Barcelona + Madrid)",
    "Greece (Athens + Santorini)",
    "Mexico City, Mexico",
    "Colombia (Medellin + Cartagena)",
    "Georgia (Tbilisi)",
]

# Map Config
DEFAULT_MAP_ZOOM = 10
MAP_STYLE = "OpenStreetMap"