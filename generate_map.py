"""Standalone script to generate the Folium interactive HTML map output."""

from pathlib import Path

from src.analyzer import build_folium_map, load_locations, save_interactive_map

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "data" / "bengaluru_bus_stations.csv"
OUTPUT_HTML = PROJECT_ROOT / "output" / "bengaluru_bus_stations_map.html"


def main() -> None:
    df = load_locations(DATA_FILE)
    fmap = build_folium_map(df)
    saved_path = save_interactive_map(fmap, OUTPUT_HTML)
    print(f"Loaded {len(df)} locations from {DATA_FILE}")
    print(f"Interactive map saved to {saved_path}")


if __name__ == "__main__":
    main()
