"""Core geographical analysis and Folium mapping utilities.

Implements dataset loading (CSV/JSON via Pandas), Haversine distance
calculation (via Python's math module), location search, nearest-5 finder,
and interactive Folium map generation.
"""

from __future__ import annotations

import html
import math
from pathlib import Path
from typing import Iterable, Optional

import folium
import pandas as pd

EARTH_RADIUS_KM = 6371.0

REQUIRED_COLUMNS = [
    "Location ID",
    "Location Name",
    "Category",
    "Full Address",
    "Latitude",
    "Longitude",
]


def load_locations(data_path: Path | str) -> pd.DataFrame:
    """Load bus station dataset from a CSV or JSON file and validate schema."""
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix == ".json":
        df = pd.read_json(path)
    else:
        raise ValueError(f"Unsupported dataset format '{suffix}'. Use .csv or .json.")

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")

    df = df.copy()
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="raise")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="raise")
    return df


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometres using the Haversine formula."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_KM * c


def search_locations(df: pd.DataFrame, query: str) -> pd.DataFrame:
    """Filter locations by case-insensitive substring match on Location Name."""
    cleaned = query.strip()
    if not cleaned:
        return df.copy()

    mask = df["Location Name"].astype(str).str.contains(cleaned, case=False, na=False, regex=False)
    return df.loc[mask].copy().reset_index(drop=True)


def calculate_distance_between(
    df: pd.DataFrame,
    location_id_a: str,
    location_id_b: str,
) -> tuple[pd.Series, pd.Series, float]:
    """Return both location rows and the Haversine distance in kilometres."""
    row_a = df.loc[df["Location ID"] == location_id_a]
    row_b = df.loc[df["Location ID"] == location_id_b]
    if row_a.empty or row_b.empty:
        raise ValueError("Both selected Location IDs must exist in the dataset.")

    station_a = row_a.iloc[0]
    station_b = row_b.iloc[0]
    distance_km = haversine_distance(
        float(station_a["Latitude"]),
        float(station_a["Longitude"]),
        float(station_b["Latitude"]),
        float(station_b["Longitude"]),
    )
    return station_a, station_b, distance_km


def find_nearest_locations(
    df: pd.DataFrame,
    start_lat: float,
    start_lon: float,
    top_n: int = 5,
    exclude_id: Optional[str] = None,
) -> pd.DataFrame:
    """Return the top_n nearest locations sorted in ascending order of distance."""
    candidates = df.copy()
    if exclude_id is not None:
        candidates = candidates.loc[candidates["Location ID"] != exclude_id].copy()

    candidates["Distance (km)"] = [
        round(haversine_distance(start_lat, start_lon, float(lat), float(lon)), 3)
        for lat, lon in zip(candidates["Latitude"], candidates["Longitude"])
    ]
    nearest = candidates.sort_values(by="Distance (km)", ascending=True).head(top_n).copy()
    nearest.insert(0, "Rank", range(1, len(nearest) + 1))
    return nearest.reset_index(drop=True)


def _format_popup_html(row: pd.Series, extra_note: str = "") -> str:
    """Build clean HTML content for a Folium marker popup."""
    name = html.escape(str(row["Location Name"]))
    loc_id = html.escape(str(row["Location ID"]))
    category = html.escape(str(row["Category"]))
    address = html.escape(str(row["Full Address"]))
    lat = float(row["Latitude"])
    lon = float(row["Longitude"])
    note_html = f"<div style='margin-top:6px;color:#b45309;font-weight:600;'>{html.escape(extra_note)}</div>" if extra_note else ""

    return (
        "<div style='font-family:system-ui,sans-serif;min-width:220px;line-height:1.45;'>"
        f"<div style='font-size:14px;font-weight:700;color:#0f172a;'>{name}</div>"
        f"<div style='font-size:11px;color:#475569;margin-bottom:4px;'>{loc_id} &bull; {category}</div>"
        f"<div style='font-size:12px;color:#334155;'>{address}</div>"
        f"<div style='font-size:11px;color:#64748b;margin-top:4px;'>Coords: {lat:.5f}, {lon:.5f}</div>"
        f"{note_html}"
        "</div>"
    )


def build_folium_map(
    df: pd.DataFrame,
    highlighted_ids: Optional[Iterable[str]] = None,
    pair_ids: Optional[tuple[str, str]] = None,
    nearest_df: Optional[pd.DataFrame] = None,
    start_point: Optional[tuple[float, float, str]] = None,
) -> folium.Map:
    """Create an interactive Folium map of Bengaluru bus stations with optional overlays."""
    center_lat = float(df["Latitude"].mean())
    center_lon = float(df["Longitude"].mean())

    fmap = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=11,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    highlight_set = set(highlighted_ids or [])
    pair_set = set(pair_ids) if pair_ids else set()
    nearest_lookup: dict[str, tuple[int, float]] = {}
    if nearest_df is not None and not nearest_df.empty:
        for _, nrow in nearest_df.iterrows():
            nearest_lookup[str(nrow["Location ID"])] = (int(nrow["Rank"]), float(nrow["Distance (km)"]))

    for _, row in df.iterrows():
        loc_id = str(row["Location ID"])
        lat = float(row["Latitude"])
        lon = float(row["Longitude"])
        name = str(row["Location Name"])

        extra_note = ""
        color = "blue"
        icon_name = "bus"

        if loc_id in pair_set:
            color = "green"
            icon_name = "flag"
            extra_note = "Selected for Distance Calculation"
        elif loc_id in nearest_lookup:
            rank, dist = nearest_lookup[loc_id]
            color = "orange"
            icon_name = "star"
            extra_note = f"Nearest #{rank} ({dist:.2f} km)"
        elif loc_id in highlight_set:
            color = "cadetblue"
            icon_name = "search"
            extra_note = "Search Match"

        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(_format_popup_html(row, extra_note=extra_note), max_width=290),
            tooltip=name,
            icon=folium.Icon(color=color, icon=icon_name, prefix="fa"),
        ).add_to(fmap)

    if pair_ids and len(pair_ids) == 2:
        station_a, station_b, dist_km = calculate_distance_between(df, pair_ids[0], pair_ids[1])
        coord_a = (float(station_a["Latitude"]), float(station_a["Longitude"]))
        coord_b = (float(station_b["Latitude"]), float(station_b["Longitude"]))
        folium.PolyLine(
            locations=[coord_a, coord_b],
            color="#059669",
            weight=4,
            opacity=0.85,
            dash_array="8",
            tooltip=f"Haversine Distance: {dist_km:.2f} km",
        ).add_to(fmap)
        fmap.fit_bounds([coord_a, coord_b], padding=(45, 45))

    if start_point is not None:
        s_lat, s_lon, s_label = start_point
        folium.Marker(
            location=[s_lat, s_lon],
            popup=folium.Popup(
                f"<b>Starting Point</b><br>{html.escape(s_label)}<br>Coords: {s_lat:.5f}, {s_lon:.5f}",
                max_width=260,
            ),
            tooltip=f"Start: {s_label}",
            icon=folium.Icon(color="red", icon="crosshairs", prefix="fa"),
        ).add_to(fmap)

        bounds = [(s_lat, s_lon)]
        if nearest_df is not None and not nearest_df.empty:
            for _, nrow in nearest_df.iterrows():
                n_coord = (float(nrow["Latitude"]), float(nrow["Longitude"]))
                bounds.append(n_coord)
                folium.PolyLine(
                    locations=[(s_lat, s_lon), n_coord],
                    color="#ea580c",
                    weight=2.5,
                    opacity=0.75,
                    dash_array="5",
                    tooltip=f"#{int(nrow['Rank'])} {nrow['Location Name']}: {float(nrow['Distance (km)']):.2f} km",
                ).add_to(fmap)
        if len(bounds) > 1:
            fmap.fit_bounds(bounds, padding=(40, 40))

    return fmap


def save_interactive_map(fmap: folium.Map, output_path: Path | str) -> Path:
    """Persist the Folium map as a standalone HTML file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fmap.save(str(path))
    return path
