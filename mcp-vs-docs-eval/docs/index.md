# NASA API Reference

Base URL: `https://api.nasa.gov`
Authentication: Add `api_key=DEMO_KEY` to all requests.

## Available Sub-APIs

- **apod** — Astronomy Picture of the Day. Get NASA's daily astronomy image or video.
- **asteroids** — Near Earth Object Web Service (NeoWs). Search, browse, and look up asteroid data.
- **donki** — Space Weather Database Of Notifications, Knowledge, Information. Solar flares, CMEs, geomagnetic storms, and more.
- **earth** — Landsat 8 satellite imagery and asset availability for any location on Earth.
- **epic** — Earth Polychromatic Imaging Camera. Full-disk Earth images from DSCOVR satellite.
- **exoplanet** — NASA Exoplanet Archive. Query confirmed exoplanets, Kepler Objects of Interest, and more.
- **mars_rover** — Mars Rover Photos. Images from Curiosity, Perseverance, Opportunity, and Spirit rovers.

To use a sub-API, fetch its documentation page: `nasa_docs/{sub_api_name}.md`
