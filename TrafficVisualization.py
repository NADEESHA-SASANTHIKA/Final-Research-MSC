import geopandas as gpd
import folium
from folium.plugins import HeatMap

# ─────────────────────────────────────────────
# Load the saved grid (no need to re-run everything)

print("Loading saved grid...")
grid_clipped = gpd.read_file("sri_lanka_traffic_grid.geojson")
sri_lanka_boundary = grid_clipped.dissolve()  # used for boundary outline
print(f"  Loaded {len(grid_clipped)} grid cells")


# Option 1 — Static map (matplotlib)

import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(16, 10))

grid_clipped.plot(
    column="road_length_m",
    cmap="YlOrRd",
    linewidth=0.1,
    edgecolor="gray",
    legend=True,
    legend_kwds={"label": "Road Length (m)", "shrink": 0.6},
    ax=axes[0],
    missing_kwds={"color": "lightgrey"}
)
sri_lanka_boundary.boundary.plot(ax=axes[0], color="black", linewidth=1.2)
axes[0].set_title("Road Length per 1km² Cell\n(Sri Lanka)", fontsize=13, fontweight="bold")
axes[0].set_xlabel("Longitude")
axes[0].set_ylabel("Latitude")
axes[0].set_facecolor("#d0e8f5")

grid_clipped.plot(
    column="traffic_intensity",
    cmap="RdYlGn_r",
    linewidth=0.1,
    edgecolor="gray",
    legend=True,
    legend_kwds={"label": "Traffic Intensity (0=low, 1=high)", "shrink": 0.6},
    ax=axes[1],
    missing_kwds={"color": "lightgrey"}
)
sri_lanka_boundary.boundary.plot(ax=axes[1], color="black", linewidth=1.2)
axes[1].set_title("Traffic Intensity per 1km² Cell\n(Sri Lanka)", fontsize=13, fontweight="bold")
axes[1].set_xlabel("Longitude")
axes[1].set_ylabel("Latitude")
axes[1].set_facecolor("#d0e8f5")

plt.suptitle("Sri Lanka — 1km × 1km Traffic Grid", fontsize=15, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("sri_lanka_traffic_grid.png", dpi=150, bbox_inches="tight")
print("Saved: sri_lanka_traffic_grid.png")
plt.show()


# Option 2 — Interactive map (folium)

print("Generating interactive map...")

m = folium.Map(location=[7.9, 80.7], zoom_start=8, tiles="CartoDB positron")

folium.Choropleth(
    geo_data=grid_clipped.__geo_interface__,
    data=grid_clipped[["cell_id", "traffic_intensity"]],
    columns=["cell_id", "traffic_intensity"],
    key_on="feature.properties.cell_id",
    fill_color="YlOrRd",
    fill_opacity=0.6,
    line_opacity=0.1,
    legend_name="Traffic Intensity (0 = low, 1 = high)",
    name="Traffic Intensity"
).add_to(m)

heat_data = [
    [row["centroid_lat"], row["centroid_lon"], row["traffic_intensity"]]
    for _, row in grid_clipped[grid_clipped["traffic_intensity"] > 0].iterrows()
]
HeatMap(heat_data, radius=10, blur=12, name="Heatmap").add_to(m)

folium.LayerControl().add_to(m)
m.save("sri_lanka_traffic_map.html")
print("Saved: sri_lanka_traffic_map.html")
print("Open sri_lanka_traffic_map.html in your browser!")


import folium
from folium.plugins import HeatMap

print("Generating interactive map...")

# Base map centred on Sri Lanka
m = folium.Map(location=[7.9, 80.7], zoom_start=8, tiles="CartoDB positron")

# Choropleth layer — traffic intensity per cell
folium.Choropleth(
    geo_data=grid_clipped.__geo_interface__,
    data=grid_clipped[["cell_id", "traffic_intensity"]],
    columns=["cell_id", "traffic_intensity"],
    key_on="feature.properties.cell_id",
    fill_color="YlOrRd",
    fill_opacity=0.6,
    line_opacity=0.1,
    legend_name="Traffic Intensity (0 = low, 1 = high)",
    name="Traffic Intensity"
).add_to(m)

# Heatmap layer using centroids
heat_data = [
    [row["centroid_lat"], row["centroid_lon"], row["traffic_intensity"]]
    for _, row in grid_clipped[grid_clipped["traffic_intensity"] > 0].iterrows()
]
HeatMap(heat_data, radius=10, blur=12, name="Heatmap").add_to(m)

folium.LayerControl().add_to(m)

m.save("sri_lanka_traffic_map.html")
print("  Saved: sri_lanka_traffic_map.html")
print("  Open this file in any browser to explore interactively!")