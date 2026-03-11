# EPIC — Earth Polychromatic Imaging Camera

Full-disk Earth images from the DSCOVR satellite at Lagrange point 1.

## get_epic_imagery

Get the most recent EPIC images.

### Parameters
- `collection` (string, optional): `natural` or `enhanced`. Default: `natural`.

```bash
curl -s "https://api.nasa.gov/EPIC/api/natural/images?api_key=DEMO_KEY"
```

Response: Array of image metadata with `identifier`, `date`, `caption`, `image` (base name), and `centroid_coordinates` (lat, lon).

Archive URL pattern: `https://api.nasa.gov/EPIC/archive/{collection}/{YYYY}/{MM}/{DD}/png/{image_name}.png?api_key=DEMO_KEY`

---

## get_epic_imagery_by_date

Get EPIC images for a specific date.

### Parameters
- `date` (string, required): Date in YYYY-MM-DD format.
- `collection` (string, optional): `natural` or `enhanced`. Default: `natural`.

```bash
curl -s "https://api.nasa.gov/EPIC/api/natural/date/2026-02-20?api_key=DEMO_KEY"
```

Response: Same format as get_epic_imagery.

---

## get_epic_dates

Get all available dates for EPIC images.

### Parameters
- `collection` (string, optional): `natural` or `enhanced`. Default: `natural`.

```bash
curl -s "https://api.nasa.gov/EPIC/api/natural/all?api_key=DEMO_KEY"
```

Response: Array of objects with `date` field (e.g., `"2026-02-20 00:31:45"`).
