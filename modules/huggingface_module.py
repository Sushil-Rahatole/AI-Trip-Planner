"""
HuggingFace Module - NLP features using free HuggingFace models
Provides: Sentiment analysis, text summarization, destination embeddings
"""
import requests
import json
from typing import Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import HF_SENTIMENT_MODEL, HF_SUMMARIZER_MODEL


class HuggingFaceNLP:
    """Handles NLP tasks using HuggingFace Inference API"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {"Authorization": f"Bearer {api_key}"}
        self.base_url = "https://api-inference.huggingface.co/models"

    def _query_api(self, model: str, payload: dict) -> dict:
        """Make a request to HuggingFace Inference API"""
        url = f"{self.base_url}/{model}"
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            return {"error": "Request timed out. Model may be loading, try again."}
        except requests.exceptions.HTTPError as e:
            return {"error": f"HTTP Error: {str(e)}"}
        except Exception as e:
            return {"error": str(e)}

    def analyze_review_sentiment(self, review_text: str) -> dict:
        """Analyze sentiment of travel reviews"""
        result = self._query_api(
            HF_SENTIMENT_MODEL,
            {"inputs": review_text[:512]}  # Model has token limit
        )

        if isinstance(result, list) and len(result) > 0:
            if isinstance(result[0], list):
                scores = result[0]
            else:
                scores = result

            # Find dominant sentiment
            if scores:
                best = max(scores, key=lambda x: x.get('score', 0))
                label_map = {
                    'LABEL_0': ('Negative', '😞', '#FF6B6B'),
                    'LABEL_1': ('Neutral', '😐', '#FFE66D'),
                    'LABEL_2': ('Positive', '😊', '#4ECDC4'),
                    'negative': ('Negative', '😞', '#FF6B6B'),
                    'neutral': ('Neutral', '😐', '#FFE66D'),
                    'positive': ('Positive', '😊', '#4ECDC4'),
                }
                label_key = best.get('label', '').lower()
                sentiment_info = label_map.get(label_key, label_map.get(best.get('label', ''), ('Unknown', '🤔', '#gray')))
                return {
                    "sentiment": sentiment_info[0],
                    "emoji": sentiment_info[1],
                    "color": sentiment_info[2],
                    "confidence": round(best.get('score', 0) * 100, 1),
                    "all_scores": scores
                }

        return {"sentiment": "Unknown", "emoji": "🤔", "color": "#gray", "confidence": 0, "error": str(result)}

    def summarize_destination(self, text: str, max_length: int = 150) -> str:
        """Summarize long destination descriptions"""
        if len(text.split()) < 50:
            return text  # Too short to summarize

        result = self._query_api(
            HF_SUMMARIZER_MODEL,
            {
                "inputs": text[:1024],
                "parameters": {
                    "max_length": max_length,
                    "min_length": 50,
                    "do_sample": False
                }
            }
        )

        if isinstance(result, list) and result:
            return result[0].get("summary_text", text[:200] + "...")
        elif isinstance(result, dict) and "error" in result:
            # Model loading - return truncated original
            return text[:300] + "..."
        return text[:200] + "..."

    def classify_travel_interest(self, user_description: str) -> dict:
        """Classify user's travel interests using zero-shot classification"""
        labels = [
            "adventure travel",
            "cultural tourism",
            "food tourism",
            "beach vacation",
            "city sightseeing",
            "budget backpacking",
            "nature exploration",
            "historical sites"
        ]

        result = self._query_api(
            "facebook/bart-large-mnli",
            {
                "inputs": user_description,
                "parameters": {"candidate_labels": labels}
            }
        )

        if isinstance(result, dict) and "labels" in result:
            top_3 = list(zip(result["labels"][:3], result["scores"][:3]))
            return {
                "top_interests": [
                    {"label": label, "score": round(score * 100, 1)}
                    for label, score in top_3
                ],
                "primary_interest": result["labels"][0] if result["labels"] else "general travel"
            }

        return {
            "top_interests": [{"label": "general travel", "score": 100}],
            "primary_interest": "general travel"
        }

    def get_sentiment_badge(self, text: str) -> str:
        """Get a quick sentiment badge for display"""
        result = self.analyze_review_sentiment(text)
        return f"{result['emoji']} {result['sentiment']} ({result['confidence']}%)"
