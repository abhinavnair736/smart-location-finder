"""Streamlit web application for Smart Location Finder and Distance Analyzer."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.analyzer import (
    build_folium_map,
    calculate_distance_between,
    find_nearest_locations,
    load_locations,
    save_interactive_map,
    search_locations,
)

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "data" / "bengaluru_bus_stations.csv"
OUTPUT_HTML = PROJECT_ROOT / "output" / "bengaluru_bus_stations_map.html"

BENGALURU_LANDMARKS = {
    "Custom Coordinates": None,
    "Vidhana Soudha (12.9797, 77.5912)": (12.9797, 77.5912),
    "MG Road Metro Station (12.9756, 77.6066)": (12.9756, 77.6066),
    "Lalbagh Botanical Garden (12.9507, 77.5848)": (12.9507, 77.5848),
    "Bengaluru City Railway Station (12.9781, 77.5697)": (12.9781, 77.5697),
    "Kempegowda International Airport (13.1986, 77.7066)": (13.1986, 77.7066),
}


@st.cache_data
def get_dataset() -> pd.DataFrame:
    """Load and cache the Bengaluru bus stations dataset."""
    return load_locations(DATA_FILE)


def render_folium(fmap, height: int = 520) -> None:
    """Render a Folium map cleanly inside Streamlit."""
    st.iframe(fmap._repr_html_(), width="stretch", height=height)


def format_station_label(row: pd.Series) -> str:
    """Format a readable dropdown label for a station."""
    return f"{row['Location Name']} ({row['Location ID']})"


def main() -> None:
    st.set_page_config(
        page_title="Smart Location Finder & Distance Analyzer",
        page_icon="🚌",
        layout="wide",
    )

    st.markdown(
        """
        <style>
        .main-header {
            padding: 1rem 1.25rem;
            border-radius: 0.75rem;
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
            color: #f8fafc;
            margin-bottom: 1rem;
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.75rem;
            font-weight: 700;
            color: #ffffff;
        }
        .main-header p {
            margin: 0.35rem 0 0 0;
            font-size: 0.95rem;
            color: #cbd5e1;
        }
        .metric-card {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 0.65rem;
            padding: 0.85rem 1rem;
        }
        .metric-label {
            font-size: 0.78rem;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .metric-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #0f172a;
            margin-top: 0.15rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    df = get_dataset()

    # Ensure standalone HTML map file is available on disk
    if not OUTPUT_HTML.exists():
        base_map = build_folium_map(df)
        save_interactive_map(base_map, OUTPUT_HTML)

    st.markdown(
        """
        <div class="main-header">
            <h1>🚌 Smart Location Finder and Distance Analyzer</h1>
            <p>Bengaluru Bus Stations &amp; BMTC/KSRTC Transit Hubs &bull; Python, Pandas, Math (Haversine) &amp; Folium</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar
    with st.sidebar:
        st.header("Project Details")
        st.markdown("**Category:** Bus Stations")
        st.markdown("**Region:** Bengaluru, Karnataka")
        st.markdown(f"**Total Locations:** {len(df)}")
        st.markdown("**Distance Formula:** Haversine (`R = 6,371 km`)")

        st.divider()
        st.subheader("Export & Submission Files")
        if st.button("Regenerate Standalone HTML Map", width="stretch"):
            refreshed_map = build_folium_map(df)
            save_interactive_map(refreshed_map, OUTPUT_HTML)
            st.success("Updated output/bengaluru_bus_stations_map.html")

        if OUTPUT_HTML.exists():
            st.download_button(
                label="Download Interactive Map (.html)",
                data=OUTPUT_HTML.read_bytes(),
                file_name="bengaluru_bus_stations_map.html",
                mime="text/html",
                width="stretch",
            )

        st.download_button(
            label="Download Dataset (.csv)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="bengaluru_bus_stations.csv",
            mime="text/csv",
            width="stretch",
        )

        st.download_button(
            label="Download Dataset (.json)",
            data=df.to_json(orient="records", indent=2).encode("utf-8"),
            file_name="bengaluru_bus_stations.json",
            mime="application/json",
            width="stretch",
        )

    # Top summary metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"<div class='metric-card'><div class='metric-label'>Category</div><div class='metric-value'>Bus Stations</div></div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"<div class='metric-card'><div class='metric-label'>Locations Collected</div><div class='metric-value'>{len(df)} Hubs</div></div>",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            "<div class='metric-card'><div class='metric-label'>District / City</div><div class='metric-value'>Bengaluru</div></div>",
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            "<div class='metric-card'><div class='metric-label'>Distance Method</div><div class='metric-value'>Haversine (km)</div></div>",
            unsafe_allow_html=True,
        )

    st.write("")

    tab_map, tab_search, tab_distance, tab_nearest, tab_data = st.tabs(
        [
            "🗺️ Interactive Map",
            "🔍 Location Search",
            "📏 Distance Calculator",
            "📍 Nearest 5 Finder",
            "📋 Dataset (25 Stations)",
        ]
    )

    # Tab 1: Interactive Map
    with tab_map:
        st.subheader("Interactive Bus Stations Map of Bengaluru")
        st.caption(
            "Click any marker to view the station name, Location ID, full address, and geographical coordinates."
        )
        full_map = build_folium_map(df)
        render_folium(full_map, height=560)

    # Tab 2: Location Search
    with tab_search:
        st.subheader("Search Bus Stations by Name")
        query = st.text_input(
            "Enter full or partial bus station name",
            placeholder="e.g., Majestic, TTMC, Whitefield, Shivajinagar, Hebbal...",
        )
        matches = search_locations(df, query)

        if matches.empty:
            st.warning(f"No bus stations matched '{query}'. Try a broader term like 'TTMC' or 'Bus Stand'.")
        else:
            st.success(f"Found {len(matches)} matching bus station(s).")
            col_list, col_map = st.columns([1.05, 1.15], gap="large")
            with col_list:
                for _, row in matches.iterrows():
                    with st.container(border=True):
                        st.markdown(f"**{row['Location Name']}** `{row['Location ID']}`")
                        st.caption(f"Category: {row['Category']}")
                        st.write(f"**Address:** {row['Full Address']}")
                        st.write(
                            f"**Coordinates:** `{float(row['Latitude']):.5f}° N, {float(row['Longitude']):.5f}° E`"
                        )
            with col_map:
                matched_ids = matches["Location ID"].tolist() if query.strip() else []
                search_map = build_folium_map(df, highlighted_ids=matched_ids)
                render_folium(search_map, height=500)

    # Tab 3: Distance Calculation
    with tab_distance:
        st.subheader("Calculate Haversine Distance Between Two Bus Stations")
        station_labels = [format_station_label(row) for _, row in df.iterrows()]
        label_to_id = {
            format_station_label(row): str(row["Location ID"]) for _, row in df.iterrows()
        }

        col_a, col_b = st.columns(2)
        with col_a:
            choice_a = st.selectbox("Select First Bus Station", station_labels, index=0)
        with col_b:
            default_b = 6 if len(station_labels) > 6 else 1
            choice_b = st.selectbox("Select Second Bus Station", station_labels, index=default_b)

        id_a = label_to_id[choice_a]
        id_b = label_to_id[choice_b]
        station_a, station_b, dist_km = calculate_distance_between(df, id_a, id_b)

        if id_a == id_b:
            st.info("You selected the same bus station for both inputs. Distance is `0.00 km`.")

        m1, m2, m3 = st.columns(3)
        m1.metric("Haversine Distance", f"{dist_km:.2f} km")
        m2.metric("Distance in Metres", f"{dist_km * 1000:,.0f} m")
        m3.metric("Origin → Destination", f"{station_a['Location ID']} → {station_b['Location ID']}")

        d1, d2 = st.columns(2)
        with d1:
            with st.container(border=True):
                st.markdown(f"**Origin:** {station_a['Location Name']} (`{station_a['Location ID']}`)")
                st.write(station_a["Full Address"])
                st.caption(f"Lat: {float(station_a['Latitude']):.5f}, Lon: {float(station_a['Longitude']):.5f}")
        with d2:
            with st.container(border=True):
                st.markdown(f"**Destination:** {station_b['Location Name']} (`{station_b['Location ID']}`)")
                st.write(station_b["Full Address"])
                st.caption(f"Lat: {float(station_b['Latitude']):.5f}, Lon: {float(station_b['Longitude']):.5f}")

        pair_map = build_folium_map(df, pair_ids=(id_a, id_b))
        render_folium(pair_map, height=480)

    # Tab 4: Nearest 5 Location Finder
    with tab_nearest:
        st.subheader("Find the 5 Nearest Bus Stations")
        input_mode = st.radio(
            "Choose starting point method",
            ["Select a Bus Station from dataset", "Enter Geographical Coordinates (or Landmark)"],
            horizontal=True,
        )

        station_labels = [format_station_label(row) for _, row in df.iterrows()]
        label_to_row = {format_station_label(row): row for _, row in df.iterrows()}

        exclude_id = None
        if input_mode == "Select a Bus Station from dataset":
            selected_start = st.selectbox(
                "Starting Bus Station",
                station_labels,
                index=0,
                key="nearest_start_station",
            )
            start_row = label_to_row[selected_start]
            start_lat = float(start_row["Latitude"])
            start_lon = float(start_row["Longitude"])
            start_label = str(start_row["Location Name"])
            exclude_id = str(start_row["Location ID"])
        else:
            c_preset, c_lat, c_lon = st.columns([1.4, 1, 1])
            with c_preset:
                landmark = st.selectbox(
                    "Quick Landmark Preset (optional)",
                    list(BENGALURU_LANDMARKS.keys()),
                    index=1,
                )
            preset_coords = BENGALURU_LANDMARKS[landmark]
            default_lat = preset_coords[0] if preset_coords else 12.9716
            default_lon = preset_coords[1] if preset_coords else 77.5946

            with c_lat:
                start_lat = st.number_input(
                    "Starting Latitude",
                    min_value=-90.0,
                    max_value=90.0,
                    value=float(default_lat),
                    format="%.5f",
                )
            with c_lon:
                start_lon = st.number_input(
                    "Starting Longitude",
                    min_value=-180.0,
                    max_value=180.0,
                    value=float(default_lon),
                    format="%.5f",
                )
            start_label = landmark if preset_coords else f"Custom ({start_lat:.5f}, {start_lon:.5f})"

        nearest_df = find_nearest_locations(
            df,
            start_lat=start_lat,
            start_lon=start_lon,
            top_n=5,
            exclude_id=exclude_id,
        )

        st.markdown(f"**Top 5 Nearest Bus Stations from `{start_label}`** (sorted ascending by Haversine distance):")
        display_cols = [
            "Rank",
            "Location ID",
            "Location Name",
            "Distance (km)",
            "Full Address",
            "Latitude",
            "Longitude",
        ]
        st.dataframe(
            nearest_df[display_cols],
            width="stretch",
            hide_index=True,
        )

        nearest_map = build_folium_map(
            df,
            nearest_df=nearest_df,
            start_point=(start_lat, start_lon, start_label),
        )
        render_folium(nearest_map, height=500)

    # Tab 5: Full Dataset
    with tab_data:
        st.subheader("Collected Real-World Dataset (Bengaluru Bus Stations)")
        st.caption(f"Source file: `{DATA_FILE.relative_to(PROJECT_ROOT)}` ({len(df)} records)")
        st.dataframe(df, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
