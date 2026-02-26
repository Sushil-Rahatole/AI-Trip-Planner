"""
Gemini AI Module - Handles all AI-powered itinerary generation
Uses Google Gemini Free API with retry logic and model fallback
"""
import google.generativeai as genai
import json
import re
import time
from typing import Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import GEMINI_MODEL, GEMINI_MAX_TOKENS, GEMINI_TEMPERATURE

# Fallback model chain (best free quota → capable)
FALLBACK_MODELS = [
    "gemini-2.5-flash-lite-preview-06-17",  # 15 RPM, 1000 RPD — best free quota
    "gemini-2.5-flash",                      # 10 RPM, 500 RPD
    "gemini-2.5-pro",                        # 5 RPM, 100 RPD
]

MAX_RETRIES = 3
RETRY_DELAY = 12  # seconds to wait between retries (free tier resets every 60s)


class GeminiTravelAI:
    """Handles AI-powered travel planning using Google Gemini"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._configure_client()

    def _configure_client(self):
        """Configure the Gemini client"""
        genai.configure(api_key=self.api_key)
        self.current_model = GEMINI_MODEL
        self.model = self._build_model(self.current_model)

    def _build_model(self, model_name: str):
        """Build a GenerativeModel instance"""
        return genai.GenerativeModel(
            model_name=model_name,
            generation_config={
                "temperature": GEMINI_TEMPERATURE,
                "max_output_tokens": GEMINI_MAX_TOKENS,
            }
        )

    def _call_with_retry(self, prompt: str) -> str:
        """
        Call Gemini with automatic retry + model fallback on 429 errors.
        Tries each model in FALLBACK_MODELS before giving up.
        """
        for model_name in FALLBACK_MODELS:
            model = self._build_model(model_name)
            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    response = model.generate_content(prompt)
                    self.current_model = model_name  # track what worked
                    return response.text
                except Exception as e:
                    err = str(e)
                    is_quota = "429" in err or "quota" in err.lower() or "rate" in err.lower()
                    is_not_found = "404" in err or "not found" in err.lower()

                    if is_not_found:
                        # Model unavailable — skip to next model immediately
                        break

                    if is_quota and attempt < MAX_RETRIES:
                        wait = RETRY_DELAY * attempt
                        print(f"[Gemini] 429 on {model_name}, attempt {attempt}/{MAX_RETRIES}. Waiting {wait}s...")
                        time.sleep(wait)
                        continue

                    if not is_quota:
                        # Non-quota error — raise immediately
                        raise

                    # Exhausted retries for this model
                    print(f"[Gemini] Exhausted retries for {model_name}, trying next model...")
                    break

        raise Exception(
            "All Gemini models exhausted quota. "
            "Your free tier daily limit (RPD) may be used up. "
            "Try again after midnight Pacific Time, or create a new Google Cloud project for a fresh quota."
        )

    def generate_itinerary(
        self,
        destination: str,
        duration: int,
        budget_per_day: float,
        travel_style: list,
        interests: str,
        num_travelers: int = 1,
        dietary_preferences: str = "No restrictions",
        accommodation_type: str = "Hostel",
    ) -> dict:
        """Generate a complete travel itinerary"""
        prompt = self._build_itinerary_prompt(
            destination, duration, budget_per_day, travel_style,
            interests, num_travelers, dietary_preferences, accommodation_type
        )
        try:
            text = self._call_with_retry(prompt)
            return self._parse_itinerary_response(text, destination, duration, budget_per_day)
        except Exception as e:
            return {"error": str(e), "_status": "error"}

    def _build_itinerary_prompt(self, destination, duration, budget_per_day, travel_style,
                                 interests, num_travelers, dietary, accommodation):
        """Build a structured prompt for itinerary generation"""
        styles_str = ", ".join(travel_style) if travel_style else "General Tourism"
        return f"""You are an expert student travel planner. Create a detailed, budget-friendly travel itinerary.

**Trip Details:**
- Destination: {destination}
- Duration: {duration} days
- Budget: ${budget_per_day}/day per person (${budget_per_day * num_travelers}/day total for {num_travelers} traveler(s))
- Travel Style: {styles_str}
- Special Interests: {interests if interests else 'General sightseeing'}
- Dietary Preferences: {dietary}
- Accommodation: {accommodation}

**Return ONLY valid JSON** in this exact format:
{{
  "trip_summary": {{
    "destination": "{destination}",
    "duration": {duration},
    "total_estimated_cost": <number>,
    "budget_per_day": {budget_per_day},
    "best_time_to_visit": "<string>",
    "visa_info": "<string>",
    "currency": "<string>",
    "language": "<string>",
    "emergency_contacts": "<string>"
  }},
  "daily_itinerary": [
    {{
      "day": 1,
      "theme": "<day theme>",
      "morning": {{
        "activity": "<activity name>",
        "description": "<2-3 sentence description>",
        "location": "<specific place name>",
        "cost": <number>,
        "duration": "<duration>",
        "tips": "<student tip>"
      }},
      "afternoon": {{
        "activity": "<activity name>",
        "description": "<2-3 sentence description>",
        "location": "<specific place name>",
        "cost": <number>,
        "duration": "<duration>",
        "tips": "<student tip>"
      }},
      "evening": {{
        "activity": "<activity name>",
        "description": "<2-3 sentence description>",
        "location": "<specific place name>",
        "cost": <number>,
        "duration": "<duration>",
        "tips": "<student tip>"
      }},
      "meals": {{
        "breakfast": {{"name": "<place>", "cost": <number>, "description": "<brief>"}},
        "lunch": {{"name": "<place>", "cost": <number>, "description": "<brief>"}},
        "dinner": {{"name": "<place>", "cost": <number>, "description": "<brief>"}}
      }},
      "accommodation": {{"name": "<place>", "type": "{accommodation}", "cost_per_night": <number>}},
      "transport": {{"description": "<transport for the day>", "cost": <number>}},
      "day_total": <number>
    }}
  ],
  "packing_list": ["<item1>", "<item2>", "<item3>"],
  "money_saving_tips": ["<tip1>", "<tip2>", "<tip3>", "<tip4>", "<tip5>"],
  "student_discounts": ["<discount1>", "<discount2>", "<discount3>"],
  "safety_tips": ["<tip1>", "<tip2>", "<tip3>"],
  "must_try_foods": ["<food1>", "<food2>", "<food3>"],
  "free_activities": ["<activity1>", "<activity2>", "<activity3>"]
}}

Make ALL costs realistic and budget-friendly for students. Return ONLY the JSON, no markdown, no explanation."""

    def _parse_itinerary_response(self, text: str, destination: str, duration: int, budget: float) -> dict:
        """Parse and validate the JSON response from Gemini — handles truncation gracefully"""
        # Clean markdown fences
        text = text.strip()
        text = re.sub(r'^```(?:json)?\n?', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n?```$', '', text, flags=re.MULTILINE)
        text = text.strip()

        # ── Attempt 1: clean parse
        try:
            data = json.loads(text)
            data["_status"] = "success"
            return data
        except json.JSONDecodeError:
            pass

        # ── Attempt 2: fix truncation by closing all open brackets/braces
        fixed = self._close_truncated_json(text)
        try:
            data = json.loads(fixed)
            data["_status"] = "success"
            return data
        except json.JSONDecodeError:
            pass

        # ── Attempt 3: extract largest {...} block and fix it
        json_match = re.search(r'\{.*', text, re.DOTALL)
        if json_match:
            fixed2 = self._close_truncated_json(json_match.group())
            try:
                data = json.loads(fixed2)
                data["_status"] = "success"
                return data
            except json.JSONDecodeError:
                pass

        # ── Attempt 4: extract whatever partial data we can
        partial = self._extract_partial_data(text, destination, duration, budget)
        if partial:
            partial["_status"] = "partial"
            return partial

        return {
            "_status": "parse_error",
            "raw_response": text[:3000],
            "error": "Could not parse AI response as JSON"
        }

    def _close_truncated_json(self, text: str) -> str:
        """Auto-close any unclosed JSON brackets and braces from a truncated response"""
        # Remove trailing incomplete key-value (e.g. `"key": ` with no value)
        text = re.sub(r',\s*"[^"]*"\s*:\s*$', '', text.rstrip())
        text = re.sub(r',\s*$', '', text.rstrip())

        # Count unclosed brackets and braces
        stack = []
        in_string = False
        escape_next = False
        for ch in text:
            if escape_next:
                escape_next = False
                continue
            if ch == '\\' and in_string:
                escape_next = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch in '{[':
                stack.append('}' if ch == '{' else ']')
            elif ch in '}]':
                if stack and stack[-1] == ch:
                    stack.pop()

        # Close string if left open
        if in_string:
            text += '"'

        # Close all unclosed brackets in reverse order
        text += ''.join(reversed(stack))
        return text

    def _extract_partial_data(self, text: str, destination: str, duration: int, budget: float) -> dict:
        """Extract whatever fields we can from a partially valid JSON string"""
        result = {
            "trip_summary": {
                "destination": destination,
                "duration": duration,
                "total_estimated_cost": budget * duration,
                "budget_per_day": budget,
                "best_time_to_visit": "Check local travel guides",
                "visa_info": "Check your country's embassy website",
                "currency": "Local currency",
                "language": "Local language",
                "emergency_contacts": "112 (International Emergency)"
            },
            "daily_itinerary": [],
            "packing_list": ["Passport", "Travel insurance", "Comfortable shoes", "Power bank", "Reusable water bottle"],
            "money_saving_tips": ["Book accommodation in advance", "Use public transport", "Eat at local markets", "Get a student discount card", "Travel during shoulder season"],
            "student_discounts": ["Show student ID at museums", "Look for hostel group deals", "Use student travel apps"],
            "safety_tips": ["Keep copies of documents", "Use hotel safe for valuables", "Stay aware of surroundings"],
            "must_try_foods": ["Local street food", "Traditional dishes", "Market snacks"],
            "free_activities": ["Walking tours", "Public parks", "Free museum days"]
        }

        # Try to salvage trip_summary fields from text
        for field in ["best_time_to_visit", "visa_info", "currency", "language", "emergency_contacts"]:
            match = re.search(rf'"{field}"\s*:\s*"([^"]+)"', text)
            if match:
                result["trip_summary"][field] = match.group(1)

        # Try to salvage any complete day objects
        day_pattern = re.finditer(r'\{\s*"day"\s*:\s*(\d+).*?"day_total"\s*:\s*(\d+(?:\.\d+)?)\s*\}', text, re.DOTALL)
        for m in day_pattern:
            try:
                day_data = json.loads(self._close_truncated_json(m.group()))
                result["daily_itinerary"].append(day_data)
            except:
                pass

        return result if result["trip_summary"]["currency"] != "Local currency" or result["daily_itinerary"] else None

    def generate_destination_insights(self, destination: str) -> list:
        """Generate quick insights about a destination"""
        prompt = f"""Give 5 quick, exciting student-friendly facts about {destination} as a travel destination.
Format: Return a JSON array of 5 strings. Each string should be one interesting fact.
Focus on: budget tips, hidden gems, student life, local culture, safety.
Return ONLY the JSON array."""
        try:
            text = self._call_with_retry(prompt)
            text = re.sub(r'^```(?:json)?\n?', '', text.strip(), flags=re.MULTILINE)
            text = re.sub(r'\n?```$', '', text, flags=re.MULTILINE)
            return json.loads(text.strip())
        except:
            return [
                f"✈️ {destination} is a popular travel destination",
                "💰 Many budget options available for students",
                "🎒 Great backpacking community",
                "📸 Lots of photo opportunities",
                "🍜 Amazing local food scene"
            ]

    def chat_with_planner(self, message: str, context: dict = None) -> str:
        """Chat interface for travel Q&A"""
        system_context = """You are a friendly, knowledgeable student travel advisor.
You specialize in budget travel, student discounts, safety tips, and insider knowledge.
Keep responses concise, practical, and student-friendly."""

        context_str = f"\nUser's planned trip: {json.dumps(context, indent=2)}" if context else ""
        prompt = f"{system_context}{context_str}\n\nUser question: {message}\n\nProvide a helpful, concise answer:"

        try:
            return self._call_with_retry(prompt)
        except Exception as e:
            return f"⚠️ {str(e)}"