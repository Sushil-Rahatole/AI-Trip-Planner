"""
UI Components - Reusable Streamlit UI components for the travel planner
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Optional
import pandas as pd


def render_header():
    """Render the app header with gradient styling"""
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    ">
        <h1 style="color: white; font-size: 2.5rem; margin: 0; font-weight: 700;">
            🎒 AI Travel Planner for Students
        </h1>
        <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; margin: 0.5rem 0 0 0;">
            ✨ Powered by Gemini AI + HuggingFace • Budget-Smart • Student-First
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_metric_card(title: str, value: str, subtitle: str = "", color: str = "#667eea", icon: str = ""):
    """Render a styled metric card"""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {color}22, {color}11);
        border: 1px solid {color}44;
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 4px 15px {color}22;
    ">
        <div style="font-size: 1.8rem;">{icon}</div>
        <h3 style="color: {color}; margin: 0.3rem 0; font-size: 1.5rem; font-weight: 700;">{value}</h3>
        <p style="color: #ccc; margin: 0; font-size: 0.85rem; font-weight: 600;">{title}</p>
        <p style="color: #aaa; margin: 0; font-size: 0.75rem;">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def render_day_card(day_data: Dict, day_num: int):
    """Render a complete day itinerary card"""
    theme = day_data.get("theme", f"Day {day_num}")
    day_total = day_data.get("day_total", 0)

    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7",
              "#DDA0DD", "#98D8C8", "#F7DC6F"]
    color = colors[(day_num - 1) % len(colors)]

    with st.expander(f"📅 Day {day_num}: {theme} | 💰 ${day_total:.0f}", expanded=(day_num == 1)):

        # Time periods
        periods = {
            "morning": ("🌅", "Morning"),
            "afternoon": ("☀️", "Afternoon"),
            "evening": ("🌙", "Evening")
        }

        period_cols = st.columns(3)
        for idx, (period, (emoji, label)) in enumerate(periods.items()):
            period_data = day_data.get(period, {})
            if period_data:
                with period_cols[idx]:
                    st.markdown(f"""
                    <div style="
                        background: {color}15;
                        border-left: 4px solid {color};
                        border-radius: 8px;
                        padding: 1rem;
                        height: 100%;
                    ">
                        <h4 style="color: {color}; margin: 0;">{emoji} {label}</h4>
                        <h5 style="margin: 0.3rem 0; color: #333;">{period_data.get('activity', '')}</h5>
                        <p style="font-size: 0.8rem; color: #666; margin: 0.2rem 0;">
                            📍 {period_data.get('location', '')}
                        </p>
                        <p style="font-size: 0.8rem; color: #888; margin: 0.2rem 0;">
                            ⏱️ {period_data.get('duration', '')} | 💰 ${period_data.get('cost', 0)}
                        </p>
                        <p style="font-size: 0.78rem; margin: 0.3rem 0; color: #555;">
                            {period_data.get('description', '')[:120]}...
                        </p>
                        <p style="font-size: 0.75rem; color: #27ae60; margin: 0;">
                            💡 {period_data.get('tips', '')}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")

        # Meals & logistics
        meal_col, acc_col, transport_col = st.columns(3)

        with meal_col:
            st.markdown("**🍽️ Meals**")
            meals = day_data.get("meals", {})
            for meal_type, meal_info in meals.items():
                if meal_info:
                    st.markdown(f"""
                    <div style="font-size: 0.8rem; padding: 0.2rem 0; color: #ffffff;">
                        <b>{meal_type.title()}:</b> {meal_info.get('name', '')} 
                        <span style="color: #4ECDC4;">${meal_info.get('cost', 0)}</span>
                    </div>
                    """, unsafe_allow_html=True)

        with acc_col:
            st.markdown("**🏨 Accommodation**")
            acc = day_data.get("accommodation", {})
            if acc:
                st.markdown(f"""
                <div style="font-size: 0.85rem; color: #ffffff;">
                    <b>{acc.get('name', 'TBD')}</b><br>
                    <span style="color: #aaa;">{acc.get('type', '')}</span><br>
                    <span style="color: #4ECDC4;">${acc.get('cost_per_night', 0)}/night</span>
                </div>
                """, unsafe_allow_html=True)

        with transport_col:
            st.markdown("**🚌 Transport**")
            transport = day_data.get("transport", {})
            if transport:
                st.markdown(f"""
                <div style="font-size: 0.85rem; color: #ffffff;">
                    {transport.get('description', '')}<br>
                    <span style="color: #4ECDC4;">${transport.get('cost', 0)}</span>
                </div>
                """, unsafe_allow_html=True)


def render_budget_charts(budget_data: Dict, chart_data: Dict):
    """Render Plotly budget visualization charts"""
    if not budget_data or not chart_data:
        return

    col1, col2 = st.columns(2)

    with col1:
        # Pie chart - budget breakdown
        pie_data = chart_data.get("pie", {})
        if pie_data.get("values") and any(v > 0 for v in pie_data["values"]):
            fig_pie = go.Figure(data=[go.Pie(
                labels=pie_data.get("labels", []),
                values=pie_data.get("values", []),
                hole=0.4,
                marker_colors=pie_data.get("colors", []),
                textinfo="label+percent",
                hovertemplate="<b>%{label}</b><br>$%{value:.0f}<br>%{percent}<extra></extra>"
            )])
            fig_pie.update_layout(
                title="💰 Budget Breakdown",
                showlegend=True,
                height=320,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#333"}
            )
            st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        # Bar chart - daily costs
        bar_data = chart_data.get("bar", {})
        if bar_data.get("y"):
            fig_bar = go.Figure(data=[go.Bar(
                x=bar_data.get("labels", []),
                y=bar_data.get("y", []),
                marker_color="#667eea",
                text=[f"${v:.0f}" for v in bar_data.get("y", [])],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>$%{y:.0f}<extra></extra>"
            )])
            fig_bar.update_layout(
                title="📅 Daily Spending",
                xaxis_title="Day",
                yaxis_title="Cost ($)",
                height=320,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis={"gridcolor": "#eee"},
                font={"color": "#333"}
            )
            st.plotly_chart(fig_bar, use_container_width=True)


def render_tips_grid(tips: List[str], title: str, emoji: str = "💡", color: str = "#4ECDC4"):
    """Render a grid of tips/cards"""
    st.markdown(f"### {emoji} {title}")
    cols = st.columns(2)
    for i, tip in enumerate(tips):
        with cols[i % 2]:
            st.markdown(f"""
            <div style="
                background: {color}22;
                border: 1px solid {color}55;
                border-radius: 10px;
                padding: 0.8rem;
                margin: 0.3rem 0;
                font-size: 0.85rem;
                color: #ffffff;
            ">{tip}</div>
            """, unsafe_allow_html=True)


def render_trip_summary_banner(trip_summary: Dict):
    """Render a banner with key trip info"""
    if not trip_summary:
        return

    cols = st.columns(4)
    info_items = [
        ("🕐 Best Time", trip_summary.get("best_time_to_visit", "N/A"), "#667eea"),
        ("💱 Currency", trip_summary.get("currency", "N/A"), "#4ECDC4"),
        ("🗣️ Language", trip_summary.get("language", "N/A"), "#45B7D1"),
        ("📋 Visa", trip_summary.get("visa_info", "Check Embassy"), "#96CEB4"),
    ]

    for col, (label, value, color) in zip(cols, info_items):
        with col:
            st.markdown(f"""
            <div style="
                background: {color}15;
                border: 1px solid {color}44;
                border-radius: 10px;
                padding: 0.8rem;
                text-align: center;
            ">
                <p style="margin: 0; font-size: 0.75rem; color: #aaa;">{label}</p>
                <p style="margin: 0; font-size: 0.85rem; font-weight: 600; color: {color};">{value[:30] if isinstance(value, str) else value}</p>
            </div>
            """, unsafe_allow_html=True)


def render_packing_list(items: List[str]):
    """Render interactive packing checklist"""
    st.markdown("### 🧳 Packing List")
    cols = st.columns(3)
    for i, item in enumerate(items):
        with cols[i % 3]:
            st.checkbox(item, key=f"pack_{i}_{item}")


def render_sentiment_result(sentiment_data: Dict):
    """Render sentiment analysis result"""
    color = sentiment_data.get("color", "#gray")
    emoji = sentiment_data.get("emoji", "🤔")
    sentiment = sentiment_data.get("sentiment", "Unknown")
    confidence = sentiment_data.get("confidence", 0)

    st.markdown(f"""
    <div style="
        background: {color}22;
        border: 2px solid {color};
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        margin: 0.5rem 0;
    ">
        <span style="font-size: 2rem;">{emoji}</span>
        <h3 style="color: {color}; margin: 0.2rem 0;">{sentiment}</h3>
        <p style="color: #666; margin: 0;">Confidence: {confidence}%</p>
    </div>
    """, unsafe_allow_html=True)