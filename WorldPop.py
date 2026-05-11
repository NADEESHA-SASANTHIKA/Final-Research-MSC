import ee
import geemap

# Initialize with your Project ID
PROJECT_ID = 'project-23581fef-4d18-46b0-9fc'
ee.Initialize(project=PROJECT_ID)

# 1. Define Sri Lanka boundary
sri_lanka = ee.FeatureCollection("USDOS/LSIB_SIMPLE/2017") \
    .filter(ee.Filter.eq('country_na', 'Sri Lanka'))

# 2. Load WorldPop (Use 2020 as it is the most stable high-res version)
# If you need more recent, 2020 is the official latest for the 'GP' collection
dataset = ee.ImageCollection("WorldPop/GP/100m/pop") \
    .filter(ee.Filter.eq('country', 'LKA')) \
    .filter(ee.Filter.eq('year', 2020))

# Check if the dataset is empty
if dataset.size().getInfo() == 0:
    print("Error: No data found for the selected year. Reverting to 2020.")
    worldpop = ee.ImageCollection("WorldPop/GP/100m/pop") \
        .filter(ee.Filter.eq('country', 'LKA')) \
        .filter(ee.Filter.eq('year', 2020)) \
        .first() \
        .clip(sri_lanka)
else:
    worldpop = dataset.first().clip(sri_lanka)

# 3. Export as a GeoTIFF
print("Downloading WorldPop Population Density Map for Sri Lanka...")
try:
    geemap.ee_export_image(
        worldpop, 
        filename='sri_lanka_population_2020.tif', 
        scale=100, 
        region=sri_lanka.geometry()
    )
    print("Download Complete!")
except Exception as e:
    print(f"Export failed: {e}")

# 4. Analysis Check
colombo_pt = ee.Geometry.Point([79.8612, 6.9271])
pop_info = worldpop.reduceRegion(
    reducer=ee.Reducer.sum(),
    geometry=colombo_pt.buffer(1000), 
    scale=100
).get('population')

if pop_info:
    print(f"Estimated people within 1km of Colombo Center: {int(pop_info.getInfo())}")