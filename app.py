"""
AI Travel Planner for Students - Main Streamlit Application
Tech Stack: Python, HuggingFace, Gemini API, Streamlit
Author: AI Travel Planner Team
"""

import streamlit as st
import streamlit.components.v1 as components
import json
import time
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import (
    APP_TITLE, BUDGET_CATEGORIES, TRAVEL_STYLES,
    TRIP_DURATIONS, POPULAR_DESTINATIONS
)
from modules.gemini_module import GeminiTravelAI
from modules.huggingface_module import HuggingFaceNLP
from modules.map_module import TravelMapGenerator
from utils.budget_calculator import BudgetCalculator
from utils.ui_components import (
    render_header, render_metric_card, render_day_card,
    render_budget_charts, render_tips_grid, render_trip_summary_banner,
    render_packing_list, render_sentiment_result
)

# ──────────────────────────────────────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Travel Planner for Students",
    page_icon="🎒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .main { background-color: #f8f9ff; }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        color: white;
    }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stSlider > div > div { background: #667eea !important; }

    /* Cards */
    .stExpander { border: 1px solid #e0e0ff; border-radius: 12px; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea22, #764ba222);
    }

    /* Progress */
    .stProgress > div > div > div { background: linear-gradient(90deg, #667eea, #764ba2); }

    /* Info/warning boxes */
    .stInfo { border-left: 4px solid #667eea; }

    /* Hide default Streamlit footer */
    footer { visibility: hidden; }

    /* Chat messages */
    .chat-msg {
        padding: 0.8rem 1rem;
        border-radius: 12px;
        margin: 0.4rem 0;
        font-size: 0.9rem;
    }
    .chat-user {
        background: #667eea22;
        border-left: 3px solid #667eea;
    }
    .chat-ai {
        background: #4ECDC422;
        border-left: 3px solid #4ECDC4;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Session State Initialization
# ──────────────────────────────────────────────────────────────────────────────
def init_session_state():
    defaults = {
        "itinerary": None,
        "budget_data": None,
        "map_html": None,
        "destination_coords": None,
        "chat_history": [],
        "api_keys_set": False,
        "current_tab": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


# ──────────────────────────────────────────────────────────────────────────────
# Sidebar - API Keys & Trip Settings
# ──────────────────────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("## 🗺️ Trip Settings")

        # Auto-load API keys from config
        from config.settings import GEMINI_API_KEY, HUGGINGFACE_API_KEY
        gemini_key = GEMINI_API_KEY
        hf_key = HUGGINGFACE_API_KEY

        # Destination
        dest_option = st.radio("Choose destination:", ["Popular Destinations", "Custom"], horizontal=True)
        if dest_option == "Popular Destinations":
            destination = st.selectbox("🌍 Destination", POPULAR_DESTINATIONS)
        else:
            destination = st.text_input("🌍 Enter Destination", placeholder="e.g., Rome, Italy")

        # Duration
        duration = st.select_slider(
            "📅 Trip Duration (days)",
            options=TRIP_DURATIONS,
            value=5
        )

        # Budget
        budget_cat = st.select_slider(
            "💰 Budget Category",
            options=list(BUDGET_CATEGORIES.keys()),
            value="Budget"
        )
        cat_info = BUDGET_CATEGORIES[budget_cat]
        budget_per_day = st.slider(
            f"Daily Budget (USD) {cat_info['emoji']}",
            min_value=cat_info["min"],
            max_value=cat_info["max"],
            value=(cat_info["min"] + cat_info["max"]) // 2
        )

        # Travelers
        num_travelers = st.number_input("👥 Number of Travelers", min_value=1, max_value=10, value=1)

        # Travel Style
        st.markdown("**🎨 Travel Style** (pick multiple)")
        travel_style = []
        style_cols = st.columns(2)
        for i, style in enumerate(TRAVEL_STYLES):
            with style_cols[i % 2]:
                if st.checkbox(style.split(" ")[0] + " " + style.split(" ")[-1], key=f"style_{i}"):
                    travel_style.append(style)

        # Additional options
        st.markdown("---")
        st.markdown("**⚙️ Additional Options**")
        accommodation_type = st.selectbox(
            "🏨 Accommodation",
            ["Hostel", "Budget Hotel", "Airbnb", "Guesthouse", "Camping"]
        )
        dietary = st.selectbox(
            "🍽️ Dietary Preference",
            ["No restrictions", "Vegetarian", "Vegan", "Halal", "Gluten-free"]
        )
        interests = st.text_area(
            "📝 Special Interests",
            placeholder="e.g., photography, street art, local music...",
            height=80
        )

        st.markdown("---")

        # Generate button
        generate_clicked = st.button(
            "🚀 Generate My Itinerary!",
            use_container_width=True,
            type="primary"
        )

        return {
            "gemini_key": gemini_key,
            "hf_key": hf_key,
            "destination": destination,
            "duration": duration,
            "budget_per_day": budget_per_day,
            "budget_category": budget_cat,
            "num_travelers": num_travelers,
            "travel_style": travel_style if travel_style else ["Cultural & Historical"],
            "accommodation_type": accommodation_type,
            "dietary": dietary,
            "interests": interests,
            "generate_clicked": generate_clicked,
        }


# ──────────────────────────────────────────────────────────────────────────────
# Main Generation Logic
# ──────────────────────────────────────────────────────────────────────────────
def generate_travel_plan(settings: dict):
    """Orchestrate itinerary generation across all modules"""
    if not settings["gemini_key"]:
        st.error("❌ Please enter your Google Gemini API key in the sidebar!")
        return

    if not settings["destination"]:
        st.error("❌ Please select or enter a destination!")
        return

    with st.spinner(""):
        # Progress tracking
        progress_bar = st.progress(0)
        status = st.empty()

        # ── Step 1: Initialize AI modules
        status.markdown("🤖 **Initializing AI modules...**")
        progress_bar.progress(10)
        time.sleep(0.3)

        gemini_ai = GeminiTravelAI(settings["gemini_key"])
        map_gen = TravelMapGenerator()
        budget_calc = BudgetCalculator()

        # ── Step 2: Geocode destination
        status.markdown(f"🗺️ **Locating {settings['destination']} on the map...**")
        progress_bar.progress(25)
        coords = map_gen.geocode_destination(settings["destination"])
        if coords:
            st.session_state.destination_coords = coords

        # ── Step 3: Generate itinerary with Gemini
        status.markdown("✨ **Generating your personalized itinerary with Gemini AI...**")
        progress_bar.progress(45)

        itinerary = gemini_ai.generate_itinerary(
            destination=settings["destination"],
            duration=settings["duration"],
            budget_per_day=settings["budget_per_day"],
            travel_style=settings["travel_style"],
            interests=settings["interests"],
            num_travelers=settings["num_travelers"],
            dietary_preferences=settings["dietary"],
            accommodation_type=settings["accommodation_type"],
        )

        if itinerary.get("_status") not in ("success", "partial"):
            st.error(f"❌ Failed to generate itinerary: {itinerary.get('error', 'Unknown error')}")
            if itinerary.get("raw_response"):
                with st.expander("Raw AI Response (debug)"):
                    st.text(itinerary["raw_response"][:2000])
            progress_bar.empty()
            status.empty()
            return

        st.session_state.itinerary = itinerary

        if itinerary.get("_status") == "partial":
            st.warning("⚠️ The AI response was partially truncated. Some details may be incomplete — try regenerating for a full plan.")
        progress_bar.progress(65)

        # ── Step 4: Calculate budget
        status.markdown("💰 **Calculating budget breakdown...**")
        progress_bar.progress(75)
        budget_data = budget_calc.calculate_trip_budget(itinerary)
        st.session_state.budget_data = budget_data

        # ── Step 5: Generate map
        status.markdown("🗺️ **Building interactive map...**")
        progress_bar.progress(85)

        if coords:
            itinerary_map = map_gen.create_itinerary_map(
                destination=settings["destination"],
                daily_itinerary=itinerary.get("daily_itinerary", []),
                base_coords=coords
            )
            st.session_state.map_html = map_gen.map_to_html(itinerary_map)

        progress_bar.progress(100)
        status.markdown("✅ **Your travel plan is ready!**")
        time.sleep(0.5)
        progress_bar.empty()
        status.empty()

        st.success(f"🎉 Your {settings['duration']}-day {settings['destination']} itinerary is ready!")
        st.balloons()


# ──────────────────────────────────────────────────────────────────────────────
# Tab Renderers
# ──────────────────────────────────────────────────────────────────────────────
def tab_overview(itinerary: dict, budget_data: dict, settings: dict):
    """Overview tab with key metrics and summary"""
    trip_summary = itinerary.get("trip_summary", {})

    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total = budget_data.get("total", trip_summary.get("total_estimated_cost", 0))
        render_metric_card("Total Trip Cost", f"${total:.0f}", "All-in estimate", "#667eea", "💰")
    with col2:
        daily_avg = budget_data.get("daily_average", settings.get("budget_per_day", 0))
        render_metric_card("Daily Average", f"${daily_avg:.0f}", "Per person/day", "#4ECDC4", "📅")
    with col3:
        savings = budget_data.get("savings_vs_average", {}).get("student_savings", 0)
        render_metric_card("You Save vs Tourist", f"${savings:.0f}", "vs avg tourist spend", "#45B7D1", "✈️")
    with col4:
        duration = itinerary.get("trip_summary", {}).get("duration", "?")
        render_metric_card("Trip Duration", f"{duration} days", settings.get("destination", ""), "#96CEB4", "🗓️")

    st.markdown("---")

    # Trip info banner
    render_trip_summary_banner(trip_summary)

    st.markdown("---")

    # Budget charts
    budget_calc = BudgetCalculator()
    chart_data = budget_calc.generate_budget_chart_data(budget_data)
    render_budget_charts(budget_data, chart_data)

    st.markdown("---")

    # Quick info cards
    c1, c2 = st.columns(2)

    with c1:
        free_activities = itinerary.get("free_activities", [])
        if free_activities:
            render_tips_grid(free_activities, "Free Activities", "🆓", "#27ae60")

    with c2:
        must_foods = itinerary.get("must_try_foods", [])
        if must_foods:
            render_tips_grid(must_foods, "Must-Try Foods", "🍜", "#e74c3c")

    # Money saving tips
    money_tips = itinerary.get("money_saving_tips", [])
    if money_tips:
        render_tips_grid(money_tips, "Money Saving Tips", "💡", "#f39c12")

    # Student discounts
    discounts = itinerary.get("student_discounts", [])
    if discounts:
        render_tips_grid(discounts, "Student Discounts", "🎓", "#8e44ad")


def tab_itinerary(itinerary: dict):
    """Daily itinerary tab"""
    daily = itinerary.get("daily_itinerary", [])
    if not daily:
        st.info("No itinerary data available.")
        return

    st.markdown(f"### 📅 Your {len(daily)}-Day Itinerary")

    for day_data in daily:
        render_day_card(day_data, day_data.get("day", 0))


def tab_map(map_html: str, destination: str):
    """Interactive map tab"""
    if not map_html:
        st.info("Map not available. Please generate an itinerary first.")
        return

    st.markdown(f"### 🗺️ Interactive Map — {destination}")
    st.markdown("*Color-coded markers show activities by day. Click markers for details.*")

    components.html(map_html, height=600, scrolling=False)


def tab_budget(budget_data: dict, itinerary: dict, settings: dict):
    """Detailed budget analysis tab"""
    st.markdown("### 💰 Budget Deep Dive")

    budget_calc = BudgetCalculator()

    # Per-person breakdown
    total = budget_data.get("total", 0)
    per_person = budget_calc.calculate_per_person_cost(total, settings.get("num_travelers", 1))

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Group Cost", f"${per_person['total_group']:.0f}")
    with col2:
        st.metric("Per Person", f"${per_person['per_person']:.0f}")
    with col3:
        st.metric("Group Savings", f"{per_person['group_savings_pct']}%")

    st.info(f"💡 {per_person['savings_message']}")

    st.markdown("---")

    # Flight budget
    st.markdown("### ✈️ Flight Budget Guidance")
    flight_info = budget_calc.estimate_flight_budget(settings["budget_per_day"], settings["duration"])
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Recommended Max Flight Budget", f"${flight_info['max_flight_budget']:.0f}")
        st.caption(f"📅 Book ahead: {flight_info['recommended_booking_ahead']}")
    with col2:
        render_tips_grid(flight_info["tips"], "Flight Saving Tips", "✈️", "#667eea")

    st.markdown("---")

    # Savings comparison
    savings = budget_data.get("savings_vs_average", {})
    if savings:
        st.markdown("### 🏆 Student vs Average Tourist")
        cols = st.columns(3)
        with cols[0]:
            st.metric("Average Tourist Spends", f"${savings['average_tourist_cost']:.0f}")
        with cols[1]:
            st.metric("Your Trip Costs", f"${total:.0f}", delta=f"-${savings['student_savings']:.0f}")
        with cols[2]:
            st.metric("You Save", f"{savings['savings_percentage']}%")

    # Custom tips
    st.markdown("---")
    extra_tips = budget_calc.suggest_savings_tips(settings.get("destination", ""), settings.get("budget_per_day", 50))
    render_tips_grid(extra_tips, "Pro Budget Tips for Students", "🎓", "#27ae60")


def tab_essentials(itinerary: dict):
    """Packing, safety, and essentials tab"""
    col1, col2 = st.columns(2)

    with col1:
        packing = itinerary.get("packing_list", [])
        if packing:
            render_packing_list(packing)

    with col2:
        safety_tips = itinerary.get("safety_tips", [])
        if safety_tips:
            render_tips_grid(safety_tips, "Safety Tips", "🛡️", "#e74c3c")

        emergency = itinerary.get("trip_summary", {}).get("emergency_contacts", "")
        if emergency:
            st.markdown("### 🆘 Emergency Contacts")
            st.info(emergency)


def tab_nlp_tools(settings: dict, itinerary: dict):
    """HuggingFace NLP tools tab"""
    st.markdown("### 🤖 AI-Powered Travel Tools")
    st.markdown("*Powered by HuggingFace free models*")

    if not settings.get("hf_key"):
        st.warning("⚠️ Enter your HuggingFace API key in the sidebar to use these features.")
        st.markdown("Get your free key at: https://huggingface.co/settings/tokens")
        return

    hf = HuggingFaceNLP(settings["hf_key"])

    tab1, tab2, tab3 = st.tabs(["😊 Review Sentiment", "📝 Summarizer", "🎯 Interest Classifier"])

    with tab1:
        st.markdown("#### Analyze Travel Review Sentiment")
        st.markdown("*Paste a hotel/destination review to analyze its sentiment*")
        review_text = st.text_area(
            "Paste a travel review:",
            placeholder="The hostel was amazing! Great location, friendly staff...",
            height=120
        )
        if st.button("🔍 Analyze Sentiment", key="sentiment_btn"):
            if review_text.strip():
                with st.spinner("Analyzing sentiment..."):
                    result = hf.analyze_review_sentiment(review_text)
                render_sentiment_result(result)
            else:
                st.warning("Please enter some text to analyze.")

    with tab2:
        st.markdown("#### Summarize Destination Info")
        st.markdown("*Paste long destination descriptions to get a quick summary*")
        long_text = st.text_area(
            "Paste destination text:",
            placeholder="Paste a long description of a place...",
            height=150
        )
        if st.button("📝 Summarize", key="summ_btn"):
            if long_text.strip():
                with st.spinner("Summarizing with BART model..."):
                    summary = hf.summarize_destination(long_text)
                st.success("**Summary:**")
                st.write(summary)
            else:
                st.warning("Please enter text to summarize.")

    with tab3:
        st.markdown("#### Discover Your Travel Style")
        st.markdown("*Describe your ideal trip and we'll classify your travel personality*")
        user_desc = st.text_area(
            "Describe your ideal trip:",
            placeholder="I love exploring ancient ruins, trying local food, and meeting other travelers...",
            height=120
        )
        if st.button("🎯 Classify My Style", key="classify_btn"):
            if user_desc.strip():
                with st.spinner("Analyzing your travel personality..."):
                    result = hf.classify_travel_interest(user_desc)
                st.success(f"**Primary Travel Style:** {result.get('primary_interest', '').title()}")
                st.markdown("**Your Top Interests:**")
                for interest in result.get("top_interests", []):
                    st.progress(interest["score"] / 100, text=f"{interest['label'].title()}: {interest['score']}%")
            else:
                st.warning("Please describe your ideal trip.")


def tab_chat(settings: dict, itinerary: dict):
    """AI Chat assistant tab"""
    st.markdown("### 💬 Chat with Your AI Travel Advisor")
    st.markdown("*Ask anything about your trip, destination, or travel in general*")

    if not settings.get("gemini_key"):
        st.warning("⚠️ Gemini API key required for the chat feature.")
        return

    gemini_ai = GeminiTravelAI(settings["gemini_key"])

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="chat-msg chat-user">
                    <b>👤 You:</b> {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-msg chat-ai">
                    <b>🤖 AI Advisor:</b> {msg["content"]}
                </div>
                """, unsafe_allow_html=True)

    # Quick question suggestions
    st.markdown("**Quick Questions:**")
    qcol1, qcol2, qcol3 = st.columns(3)
    quick_questions = [
        "What's the best time to visit?",
        "How to get from airport to city?",
        "What should I avoid eating?",
        "Best student neighborhoods?",
        "SIM card recommendations?",
        "Safety tips for solo travel?",
    ]
    for i, q in enumerate(quick_questions):
        col = [qcol1, qcol2, qcol3][i % 3]
        with col:
            if st.button(q, key=f"quick_q_{i}"):
                # Process quick question
                context = itinerary.get("trip_summary") if itinerary else None
                answer = gemini_ai.chat_with_planner(q, context)
                st.session_state.chat_history.append({"role": "user", "content": q})
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                st.rerun()

    # Custom question input
    user_input = st.chat_input("Ask your travel question...")
    if user_input:
        context = itinerary.get("trip_summary") if itinerary else None
        with st.spinner("Thinking..."):
            answer = gemini_ai.chat_with_planner(user_input, context)
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()


# ──────────────────────────────────────────────────────────────────────────────
# Main App
# ──────────────────────────────────────────────────────────────────────────────
def main():
    init_session_state()
    render_header()

    settings = render_sidebar()

    # Generate itinerary when button clicked
    if settings["generate_clicked"]:
        generate_travel_plan(settings)

    # Main content tabs
    if st.session_state.itinerary:
        itinerary = st.session_state.itinerary
        budget_data = st.session_state.budget_data or {}

        tab_names = [
            "📊 Overview",
            "🗓️ Itinerary",
            "🗺️ Map",
            "💰 Budget",
            "🧳 Essentials",
            "🤖 AI Tools",
            "💬 Chat"
        ]

        tabs = st.tabs(tab_names)

        with tabs[0]:
            tab_overview(itinerary, budget_data, settings)

        with tabs[1]:
            tab_itinerary(itinerary)

        with tabs[2]:
            tab_map(st.session_state.map_html, settings["destination"])

        with tabs[3]:
            tab_budget(budget_data, itinerary, settings)

        with tabs[4]:
            tab_essentials(itinerary)

        with tabs[5]:
            tab_nlp_tools(settings, itinerary)

        with tabs[6]:
            tab_chat(settings, itinerary)

    else:
        # Welcome / landing state
        st.markdown("""
        <div style="
            text-align: center;
            padding: 3rem;
            background: linear-gradient(135deg, #f8f9ff, #e8ecff);
            border-radius: 20px;
            border: 2px dashed #667eea44;
        ">
            <h2 style="color: #667eea;">👈 Set up your trip in the sidebar!</h2>
            <p style="color: #666; font-size: 1.1rem;">
                Fill in your destination, budget, and travel preferences, then hit 
                <b>Generate My Itinerary</b> to get started.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Feature cards
        st.markdown("---")
        st.markdown("### ✨ What You Get")
        f_cols = st.columns(4)
        features = [
            ("🤖", "AI Itinerary", "Personalized day-by-day plans powered by Google Gemini"),
            ("🗺️", "Interactive Maps", "Visualize your trip with color-coded daily routes"),
            ("💰", "Budget Tracker", "Smart budget breakdowns & savings vs average tourist"),
            ("😊", "NLP Tools", "Sentiment analysis & travel style classification via HuggingFace"),
        ]
        for col, (icon, title, desc) in zip(f_cols, features):
            with col:
                st.markdown(f"""
                <div style="
                    background: white;
                    border: 1px solid #e0e0ff;
                    border-radius: 14px;
                    padding: 1.5rem;
                    text-align: center;
                    box-shadow: 0 4px 15px rgba(102,126,234,0.1);
                ">
                    <div style="font-size: 2.5rem;">{icon}</div>
                    <h4 style="color: #667eea; margin: 0.5rem 0;">{title}</h4>
                    <p style="color: #888; font-size: 0.85rem; margin: 0;">{desc}</p>
                </div>
                """, unsafe_allow_html=True)

        # Tech stack
        st.markdown("---")
        st.markdown("### 🛠️ Tech Stack")
        t_cols = st.columns(4)
        tech = [
            ("🐍", "Python", "Core backend logic"),
            ("⚡", "Streamlit", "Interactive web UI"),
            ("✨", "Gemini AI", "Itinerary generation"),
            ("🤗", "HuggingFace", "NLP & ML models"),
        ]
        for col, (icon, name, desc) in zip(t_cols, tech):
            with col:
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; background: #f0f2ff; border-radius: 10px;">
                    <span style="font-size: 1.5rem;">{icon}</span>
                    <b style="display: block; color: #667eea;">{name}</b>
                    <small style="color: #888;">{desc}</small>
                </div>
                """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()