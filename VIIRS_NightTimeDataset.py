import ee
import geemap
import os

# 1. AUTHENTICATE AND INITIALIZE

PROJECT_ID = 'project-23581fef-4d18-46b0-9fc'

try:
    # Attempt to initialize
    ee.Initialize(project=PROJECT_ID)
    print(f"Successfully initialized Earth Engine with project: {PROJECT_ID}")
except Exception as e:

    print("Authentication required. Please follow the URL in the terminal...")
    ee.Authenticate()
    ee.Initialize(project=PROJECT_ID)

# 2. DEFINE SRI LANKA BOUNDARY
sri_lanka = ee.FeatureCollection("USDOS/LSIB_SIMPLE/2017") \
    .filter(ee.Filter.eq('country_na', 'Sri Lanka'))

# 3. FETCH VIIRS NIGHTTIME LIGHT DATA (2024)
# 'avg_rad' represents the light intensity
viirs_2024 = ee.ImageCollection("NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG") \
    .filterDate('2024-01-01', '2024-12-31') \
    .select('avg_rad') \
    .median() \
    .clip(sri_lanka)

# 4. DOWNLOAD THE DATA LOCALLY

output_filename = 'sri_lanka_ntl_2024.tif'
print(f"Downloading {output_filename} to your current folder...")

geemap.ee_export_image(
    viirs_2024, 
    filename=output_filename, 
    scale=500, # 500 meter resolution
    region=sri_lanka.geometry()
)

print("Download Complete! You can now analyze this file in Python.")

# 5. SAMPLE CHECK (Colombo)

colombo_pt = ee.Geometry.Point([79.8612, 6.9271])
sample = viirs_2024.sample(colombo_pt, 500).first().get('avg_rad').getInfo()
print(f"Radiance value at Colombo: {sample}")

import rasterio
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

# 1. Load the downloaded .tif file
file_path = 'sri_lanka_ntl_2024.tif'

with rasterio.open(file_path) as src:
    # Read the first band (Radiance values)
    ntl_data = src.read(1)
    
    # Replace any negative values (noise) with 0 for better plotting
    ntl_data[ntl_data < 0] = 0

# 2. Visualize the Map
plt.figure(figsize=(10, 12))


plt.imshow(ntl_data, cmap='inferno', norm=LogNorm(vmin=0.1, vmax=ntl_data.max()))

# 3. Add Details
plt.colorbar(label='Radiance Intensity (Log Scale)', fraction=0.046, pad=0.04)
plt.title('Sri Lanka Nighttime Light Intensity (2024)', fontsize=15)
plt.axis('off') # Remove latitude/longitude axis for a cleaner look

# 4. Save and Show
plt.savefig('sri_lanka_ntl_map.png', dpi=300, bbox_inches='tight')
print("Map visualization saved as 'sri_lanka_ntl_map.png'")
plt.show()


