# Earth — Landsat 8 Satellite Imagery

## get_earth_imagery

Get satellite imagery from Landsat 8 for a specific location.

### Parameters
- `lat` (float, required): Latitude.
- `lon` (float, required): Longitude.
- `date` (string, optional): Date in YYYY-MM-DD format. Default: most recent available.
- `dim` (float, optional): Width/height of image in degrees. Default: 0.025 (~2.7 km).

```bash
curl -s "https://api.nasa.gov/planetary/earth/imagery?lat=37.7749&lon=-122.4194&date=2026-02-15&api_key=DEMO_KEY"
```

Response: Either JSON metadata with image URL, or the image binary directly (check Content-Type).

```json
{"date": "2026-02-15T18:04:22", "id": "LC08_L1TP_...", "url": "https://api.nasa.gov/...", "cloud_score": null}
```

---

## get_earth_assets

Check what Landsat 8 imagery is available for a location and date.

### Parameters
- `lat` (float, required): Latitude.
- `lon` (float, required): Longitude.
- `date` (string, required): Date in YYYY-MM-DD format.
- `dim` (float, optional): Width/height in degrees. Default: 0.025.

```bash
curl -s "https://api.nasa.gov/planetary/earth/assets?lat=37.7749&lon=-122.4194&date=2026-02-15&api_key=DEMO_KEY"
```

Response:
```json
{"id": "LC08_L1TP_...", "date": "2026-02-15T18:04:22", "dataset": "Landsat 8"}
```
