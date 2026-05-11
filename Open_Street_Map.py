import osmnx as ox
import pandas as pd
import geopandas as gpd

# Define the area of interest
place_name = "Sri Lanka"

def extract_osm_data(tags, filename):
    print(f"Downloading {filename}...")
    try:
        # 1. Fetch features
        gdf = ox.features_from_place(place_name, tags)
        
        # 2. FIX CENTROID ACCURACY: Project to UTM, get centroid, then back to Lat/Lon
        # This resolves the UserWarning you received
        gdf_projected = gdf.to_crs(epsg=32644) # UTM Zone 44N covers Sri Lanka
        gdf['longitude'] = gdf_projected.geometry.centroid.to_crs(epsg=4326).x
        gdf['latitude'] = gdf_projected.geometry.centroid.to_crs(epsg=4326).y
        
        # 3. Clean and Save
        cols_to_keep = ['name', 'latitude', 'longitude'] + list(tags.keys())
        existing_cols = [c for c in cols_to_keep if c in gdf.columns]
        
        df = pd.DataFrame(gdf[existing_cols].drop(columns='geometry', errors='ignore'))
        df.to_csv(filename, index=False)
        print(f"Saved {len(df)} rows to {filename}")
    except Exception as e:
        print(f"Error downloading {filename}: {e}")

# --- [Layers 1, 2, and 3 are already downloaded, but you can re-run for accuracy] ---
# (I'll skip to the Road Network fix)

# --- 4. ROAD NETWORK FIX (For Tire Sales / Heavy Vehicles) ---
print("Downloading Road Network (Major Roads for Heavy Vehicles)...")
try:
    # Use custom_filter instead of the outdated 'infrastructure' keyword
    cf = '["highway"~"motorway|trunk|primary"]'
    roads = ox.graph_from_place(place_name, network_type='drive', custom_filter=cf)
    
    # Convert graph to GeoDataFrames
    nodes, edges = ox.graph_to_gdfs(roads)
    
    # Save the major roads
    # This is critical for your Tire analysis (Port access & Heavy vehicle routes)
    edges_df = pd.DataFrame(edges.drop(columns='geometry', errors='ignore'))
    edges_df.to_csv('sri_lanka_major_roads.csv', index=False)
    print("Major roads saved to sri_lanka_major_roads.csv")
except Exception as e:
    print(f"Error downloading roads: {e}")