"""
Budget Calculator Module - Student-focused budget planning utilities
"""
from typing import Dict, List, Optional
import json


class BudgetCalculator:
    """Handles all budget calculations and analysis for student travel"""

    # Exchange rates vs USD (approximate, for demo)
    CURRENCY_RATES = {
        "USD": 1.0,
        "EUR": 0.92,
        "GBP": 0.79,
        "JPY": 149.5,
        "THB": 35.2,
        "IDR": 15600,
        "CZK": 22.5,
        "HUF": 365,
        "MXN": 17.2,
        "BRL": 4.97,
    }

    def calculate_trip_budget(self, itinerary: Dict) -> Dict:
        """Calculate comprehensive budget breakdown from itinerary"""
        if not itinerary or "_status" not in itinerary:
            return {}

        daily_costs = []
        breakdown = {
            "activities": 0,
            "food": 0,
            "accommodation": 0,
            "transport": 0,
        }

        for day in itinerary.get("daily_itinerary", []):
            day_total = day.get("day_total", 0)
            daily_costs.append(day_total)

            # Aggregate by category
            for period in ["morning", "afternoon", "evening"]:
                breakdown["activities"] += day.get(period, {}).get("cost", 0)

            meals = day.get("meals", {})
            for meal in ["breakfast", "lunch", "dinner"]:
                breakdown["food"] += meals.get(meal, {}).get("cost", 0)

            breakdown["accommodation"] += day.get("accommodation", {}).get("cost_per_night", 0)
            breakdown["transport"] += day.get("transport", {}).get("cost", 0)

        total = sum(daily_costs)
        trip_summary = itinerary.get("trip_summary", {})
        ai_estimate = trip_summary.get("total_estimated_cost", total)

        return {
            "total": total or ai_estimate,
            "daily_average": total / len(daily_costs) if daily_costs else 0,
            "daily_costs": daily_costs,
            "breakdown": breakdown,
            "breakdown_percentages": {
                k: round((v / total * 100), 1) if total > 0 else 0
                for k, v in breakdown.items()
            },
            "savings_vs_average": self._calculate_savings(total, len(daily_costs)),
        }

    def _calculate_savings(self, student_total: float, days: int) -> Dict:
        """Compare student budget vs average tourist spend"""
        # Average tourist spends ~$150/day, student ~$60/day
        avg_tourist = 150 * days
        savings = avg_tourist - student_total
        return {
            "average_tourist_cost": avg_tourist,
            "student_savings": max(0, savings),
            "savings_percentage": round((savings / avg_tourist * 100), 1) if avg_tourist > 0 else 0
        }

    def generate_budget_chart_data(self, budget_breakdown: Dict) -> Dict:
        """Prepare data for Plotly charts"""
        if not budget_breakdown:
            return {}

        breakdown = budget_breakdown.get("breakdown", {})
        labels = [k.title() for k in breakdown.keys()]
        values = list(breakdown.values())
        colors = ["#4ECDC4", "#FF6B6B", "#45B7D1", "#96CEB4"]

        return {
            "pie": {"labels": labels, "values": values, "colors": colors},
            "bar": {
                "x": list(range(1, len(budget_breakdown.get("daily_costs", [])) + 1)),
                "y": budget_breakdown.get("daily_costs", []),
                "labels": [f"Day {i+1}" for i in range(len(budget_breakdown.get("daily_costs", [])))]
            }
        }

    def suggest_savings_tips(self, destination: str, budget: float) -> List[str]:
        """Generate budget-specific saving tips"""
        tips = [
            f"🎒 Book hostels instead of hotels to save 60-70%",
            f"🍜 Eat at local markets and street food stalls",
            f"🚌 Use public transport (buses, metro) over taxis",
            f"🎓 Always ask for student discounts with your ID",
            f"📅 Travel during shoulder season for lower prices",
            f"🏧 Use multi-currency cards to avoid forex fees",
            f"🎪 Look for free walking tours and museum free days",
            f"🛒 Shop at local supermarkets for snacks & breakfast",
            f"📱 Use free WiFi at cafes and hostels",
            f"🤝 Join travel Facebook groups for local tips",
        ]

        if budget < 40:
            tips.insert(0, "🌟 Pro tip: Couchsurfing can make accommodation FREE!")
            tips.insert(1, "🍳 Stay in hostels with kitchen access to cook meals")

        return tips[:7]  # Return top 7 tips

    def calculate_per_person_cost(self, total: float, num_travelers: int) -> Dict:
        """Calculate cost per person with group savings"""
        per_person = total / num_travelers
        group_savings_pct = {1: 0, 2: 8, 3: 12, 4: 15}.get(num_travelers, 15)

        return {
            "total_group": total,
            "per_person": per_person,
            "group_savings_pct": group_savings_pct,
            "savings_message": f"Traveling in a group of {num_travelers} saves ~{group_savings_pct}% vs solo!"
        }

    def estimate_flight_budget(self, budget_per_day: float, duration: int) -> Dict:
        """Estimate flight budget allocation"""
        total_budget = budget_per_day * duration
        recommended_flight_pct = 0.25  # Spend max 25% of total on flights

        return {
            "max_flight_budget": round(total_budget * recommended_flight_pct, 0),
            "recommended_booking_ahead": "6-8 weeks for international, 3-4 weeks for domestic",
            "tips": [
                "Use Google Flights to track price changes",
                "Set fare alerts on Skyscanner",
                "Consider budget airlines for short distances",
                "Book Tuesday/Wednesday for cheapest fares",
                "Use incognito mode when searching flights"
            ]
        }
