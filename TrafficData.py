import osmnx as ox
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box
import warnings
warnings.filterwarnings("ignore")


# 1. Download Sri Lanka boundary automatically

print("Downloading Sri Lanka boundary...")
url = "https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_admin_0_countries.zip"
world = gpd.read_file(url)
sri_lanka = world[world["NAME"] == "Sri Lanka"].copy()
sri_lanka = sri_lanka.to_crs("EPSG:4326")
print(f"  Boundary loaded. CRS: {sri_lanka.crs}")


# 2. Create 1km x 1km grid over Sri Lanka bbox

print("Creating 1km x 1km grid...")

# At Sri Lanka's latitude (~8°N):
# 1 degree latitude  ≈ 111.0 km
# 1 degree longitude ≈ 110.0 km  (111 * cos(8°))
lat_step = 1 / 111.0
lon_step = 1 / 110.0

# Sri Lanka bounding box
min_lon, max_lon = 79.5, 82.0
min_lat, max_lat = 5.9,  9.9

cells = []
lat = min_lat
while lat < max_lat:
    lon = min_lon
    while lon < max_lon:
        cells.append(box(lon, lat, lon + lon_step, lat + lat_step))
        lon += lon_step
    lat += lat_step

grid = gpd.GeoDataFrame(geometry=cells, crs="EPSG:4326")
print(f"  Total cells before clipping: {len(grid)}")


# 3. Clip grid to Sri Lanka boundary

print("Clipping grid to Sri Lanka boundary...")
sl_union = sri_lanka.geometry.union_all()
grid_clipped = grid[grid.intersects(sl_union)].copy()
grid_clipped = grid_clipped.reset_index(drop=True)
grid_clipped["cell_id"] = grid_clipped.index
print(f"  Cells after clipping: {len(grid_clipped)}")


# 4. Download OSM road network for Sri Lanka

print("Downloading OSM road network for Sri Lanka (this may take a few minutes)...")
G = ox.graph_from_place("Sri Lanka", network_type="drive")
roads = ox.graph_to_gdfs(G, nodes=False, edges=True)
roads = roads.reset_index()
print(f"  Road segments downloaded: {len(roads)}")


# 5. Reproject to metric CRS for accurate length

print("Reprojecting to UTM (EPSG:32644)...")
roads_proj = roads.to_crs("EPSG:32644")
grid_proj  = grid_clipped.to_crs("EPSG:32644")


# 6. Spatial join: total road length per cell

print("Running spatial join (road length per grid cell)...")
joined = gpd.sjoin(roads_proj[["geometry", "length"]], grid_proj[["geometry", "cell_id"]],
                   how="left", predicate="intersects")

road_length_per_cell = joined.groupby("index_right")["length"].sum()
grid_clipped["road_length_m"] = grid_clipped.index.map(road_length_per_cell).fillna(0)


# 7. Compute road density (m of road per km²)

# Each cell is approximately 1 km², so road_length_m ≈ road density
grid_clipped["road_density_m_per_km2"] = grid_clipped["road_length_m"]

# Normalize to a 0–1 traffic intensity proxy
max_density = grid_clipped["road_density_m_per_km2"].max()
if max_density > 0:
    grid_clipped["traffic_intensity"] = grid_clipped["road_density_m_per_km2"] / max_density
else:
    grid_clipped["traffic_intensity"] = 0


# 8. Add centroid coordinates

grid_clipped["centroid_lon"] = grid_clipped.geometry.centroid.x
grid_clipped["centroid_lat"] = grid_clipped.geometry.centroid.y


# 9. Export results

print("Exporting results...")

# GeoJSON (keeps geometry — open in QGIS)
grid_clipped.to_file("sri_lanka_traffic_grid.geojson", driver="GeoJSON")
print("  Saved: sri_lanka_traffic_grid.geojson")

# CSV (flat table — open in Excel)
csv_cols = ["cell_id", "centroid_lat", "centroid_lon",
            "road_length_m", "road_density_m_per_km2", "traffic_intensity"]
grid_clipped[csv_cols].to_csv("sri_lanka_traffic_grid.csv", index=False)
print("  Saved: sri_lanka_traffic_grid.csv")


# 10. Quick summary

print("\n── Summary ──────────────────────────────")
print(f"  Total grid cells        : {len(grid_clipped)}")
print(f"  Cells with roads        : {(grid_clipped['road_length_m'] > 0).sum()}")
print(f"  Max road length in cell : {grid_clipped['road_length_m'].max():.0f} m")
print(f"  Avg road length in cell : {grid_clipped['road_length_m'].mean():.0f} m")
print("─────────────────────────────────────────")
print("Done! Open the .geojson file in QGIS to visualize the traffic grid.")