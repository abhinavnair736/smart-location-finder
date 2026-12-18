# Smart Location Finder and Distance Analyzer

A Python web application built with **Streamlit**, **Pandas**, **Math**, and **Folium** for exploring real-world **Bus Stations** across **Bengaluru, Karnataka**.

## Assignment Requirements Covered
- **Single Category:** `Bus Stations` (25 real-world BMTC & KSRTC bus stations / TTMCs in Bengaluru)
- **Dataset (`data/bengaluru_bus_stations.csv`):** Includes `Location ID`, `Location Name`, `Category`, `Full Address`, `Latitude`, and `Longitude`
- **A. Location Search:** Case-insensitive search by station name displaying full address, coordinates, and highlighted map markers
- **B. Distance Calculation:** Select any two bus stations and compute exact great-circle distance in kilometres using the Haversine formula (`math` module, `R = 6371.0 km`)
- **C. Nearest Location Finder:** Provide a starting bus station or custom geographical coordinates (or Bengaluru landmark preset) and display the 5 nearest bus stations in ascending order of distance
- **D. Interactive Map:** Folium interactive map with clickable markers showing station names, IDs, addresses, coordinates, and downloadable standalone HTML output (`output/bengaluru_bus_stations_map.html`)

## Project Structure
```text
smart-location-finder/
├── .vscode/
│   ├── launch.json                     # VS Code F5 run configs (Streamlit + HTML map)
│   └── settings.json                   # VS Code Python & unittest settings
├── app.py                              # Streamlit web application
├── generate_map.py                     # Standalone script to export Folium HTML map
├── requirements.txt                    # Python dependencies
├── data/
│   └── bengaluru_bus_stations.csv      # 25 Bengaluru bus stations dataset
├── output/
│   └── bengaluru_bus_stations_map.html # Generated Folium interactive map
├── tests/
│   └── test_analyzer.py                # Unit tests
└── src/
    ├── __init__.py
    └── analyzer.py                     # Pandas loader, Haversine math, search, nearest-5, Folium map builder
```

## Run in VS Code

1. Extract `smart-location-finder.zip` and open the `smart-location-finder` folder in **VS Code** (`File -> Open Folder`).
2. Open the VS Code integrated terminal (`Ctrl + ~`) and set up the virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Run the web app either by pressing **`F5`** (choose **Run Streamlit Web App**) or from the terminal:

```powershell
streamlit run app.py
```

4. To regenerate the standalone HTML map file or run tests:

```powershell
python generate_map.py
python -m unittest discover -s tests -v
```

## Host a Public Live Link (Free on Streamlit Community Cloud)

1. Push this folder to a GitHub repository.
2. Visit [share.streamlit.io](https://share.streamlit.io/), sign in with GitHub, click **New app**, select your repository, and set the main file path to `app.py`.
3. Click **Deploy** to get a permanent public `https://...streamlit.app` URL.
