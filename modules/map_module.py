"""
Map Module - Interactive maps using Folium + OpenStreetMap (Free)
Provides: Destination maps, route visualization, location markers
"""
import folium
from folium import plugins
import requests
from typing import Optional, List, Dict, Tuple
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_MAP_ZOOM


class TravelMapGenerator:
    """Generates interactive travel maps using free OpenStreetMap"""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

    # Marker colors by activity type
    MARKER_COLORS = {
        "morning": "orange",
        "afternoon": "blue",
        "evening": "purple",
        "food": "red",
        "accommodation": "green",
        "transport": "gray",
        "default": "blue"
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "AITravelPlannerStudents/1.0 (educational project)"
        })

    def geocode_location(self, location: str, country_hint: str = "") -> Optional[Tuple[float, float]]:
        """Get coordinates for a location using Nominatim (free)"""
        query = f"{location}, {country_hint}" if country_hint else location
        params = {
            "q": query,
            "format": "json",
            "limit": 1,
        }
        try:
            response = self.session.get(self.NOMINATIM_URL, params=params, timeout=10)
            data = response.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
        except Exception:
            pass
        return None

    def geocode_destination(self, destination: str) -> Optional[Tuple[float, float]]:
        """Geocode a destination city"""
        return self.geocode_location(destination)

    def create_destination_overview_map(
        self,
        destination: str,
        coords: Tuple[float, float],
        attractions: List[Dict] = None,
        zoom: int = DEFAULT_MAP_ZOOM
    ) -> folium.Map:
        """Create an overview map of the destination"""
        m = folium.Map(
            location=coords,
            zoom_start=zoom,
            tiles="OpenStreetMap"
        )

        # Add destination marker
        folium.Marker(
            location=coords,
            popup=folium.Popup(f"<b>📍 {destination}</b>", max_width=200),
            tooltip=destination,
            icon=folium.Icon(color="red", icon="star", prefix="fa")
        ).add_to(m)

        # Add attractions if provided
        if attractions:
            for i, attraction in enumerate(attractions):
                if attraction.get("coords"):
                    folium.CircleMarker(
                        location=attraction["coords"],
                        radius=8,
                        color=self.MARKER_COLORS.get(attraction.get("type", "default"), "blue"),
                        fill=True,
                        fill_opacity=0.7,
                        popup=folium.Popup(
                            f"<b>{attraction.get('name', 'Location')}</b><br>{attraction.get('description', '')}",
                            max_width=250
                        ),
                        tooltip=attraction.get("name", "Location")
                    ).add_to(m)

        # Add fullscreen button
        plugins.Fullscreen().add_to(m)

        # Add minimap
        minimap = plugins.MiniMap(toggle_display=True)
        m.add_child(minimap)

        return m

    def create_itinerary_map(
        self,
        destination: str,
        daily_itinerary: List[Dict],
        base_coords: Tuple[float, float]
    ) -> folium.Map:
        """Create a day-by-day itinerary map with color-coded markers"""
        m = folium.Map(
            location=base_coords,
            zoom_start=DEFAULT_MAP_ZOOM,
            tiles="CartoDB positron"
        )

        # Color palette for days
        day_colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4",
            "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F",
            "#BB8FCE", "#82E0AA", "#F0B27A", "#AEB6BF",
            "#85C1E9", "#F1948A"
        ]

        feature_groups = []

        for day_idx, day_data in enumerate(daily_itinerary):
            day_num = day_data.get("day", day_idx + 1)
            color = day_colors[day_idx % len(day_colors)]

            fg = folium.FeatureGroup(name=f"Day {day_num}: {day_data.get('theme', '')}")
            locations_for_day = []

            # Process each time period
            for period in ["morning", "afternoon", "evening"]:
                period_data = day_data.get(period, {})
                if not period_data:
                    continue

                location_name = period_data.get("location", "")
                if not location_name:
                    continue

                # Try to geocode
                coords = self.geocode_location(location_name, destination)
                if not coords:
                    coords = base_coords  # Fallback to city center

                period_emoji = {"morning": "🌅", "afternoon": "☀️", "evening": "🌙"}

                popup_html = f"""
                <div style='font-family: Arial; min-width: 200px;'>
                    <h4 style='color: {color}; margin: 0;'>{period_emoji.get(period, '')} Day {day_num} - {period.title()}</h4>
                    <b>{period_data.get('activity', '')}</b><br>
                    <small>📍 {location_name}</small><br>
                    <small>⏱️ {period_data.get('duration', '')}</small><br>
                    <small>💰 ${period_data.get('cost', 0)}</small><br>
                    <hr style='margin: 5px 0;'>
                    <p style='font-size: 11px; margin: 0;'>{period_data.get('description', '')[:100]}...</p>
                </div>
                """

                folium.CircleMarker(
                    location=coords,
                    radius=10,
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.8,
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=f"Day {day_num}: {period_data.get('activity', '')}"
                ).add_to(fg)

                locations_for_day.append(coords)

            # Draw route line for the day
            if len(locations_for_day) > 1:
                folium.PolyLine(
                    locations=locations_for_day,
                    color=color,
                    weight=3,
                    opacity=0.6,
                    dash_array="10 5"
                ).add_to(fg)

            fg.add_to(m)
            feature_groups.append(fg)

        # Layer control
        folium.LayerControl(collapsed=False).add_to(m)
        plugins.Fullscreen().add_to(m)

        return m

    def create_budget_heatmap(
        self,
        destination: str,
        base_coords: Tuple[float, float],
        budget_zones: List[Dict] = None
    ) -> folium.Map:
        """Create a map showing budget zones"""
        m = folium.Map(location=base_coords, zoom_start=DEFAULT_MAP_ZOOM - 1)

        if budget_zones:
            heat_data = []
            for zone in budget_zones:
                if zone.get("coords"):
                    weight = 1.0 - (zone.get("avg_cost", 50) / 100)  # Cheaper = hotter
                    heat_data.append([zone["coords"][0], zone["coords"][1], max(0.1, weight)])

            if heat_data:
                plugins.HeatMap(heat_data, name="Budget Zones", radius=25).add_to(m)

        plugins.Fullscreen().add_to(m)
        return m

    def map_to_html(self, folium_map: folium.Map) -> str:
        """Convert folium map to HTML string for Streamlit"""
        return folium_map._repr_html_()
