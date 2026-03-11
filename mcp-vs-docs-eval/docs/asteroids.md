# NeoWs — Near Earth Object Web Service

## get_asteroids_feed

Get a list of asteroids based on their closest approach date to Earth.

### Parameters
- `start_date` (string, required): Start date in YYYY-MM-DD format.
- `end_date` (string, optional): End date in YYYY-MM-DD format. Max 7-day window. Default: 7 days after start_date.

### Example
```bash
curl -s "https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-03-04&end_date=2026-03-11&api_key=DEMO_KEY"
```

### Example Response
```json
{"element_count": 42, "near_earth_objects": {"2026-03-04": [{"id": "3542519", "name": "(2010 PK9)", "estimated_diameter": {"kilometers": {"estimated_diameter_min": 0.13, "estimated_diameter_max": 0.29}}, "is_potentially_hazardous_asteroid": false, "close_approach_data": [{"close_approach_date": "2026-03-04", "miss_distance": {"kilometers": "5234567.89"}, "relative_velocity": {"kilometers_per_hour": "45678.9"}}]}]}}
```

---

## get_asteroid_lookup

Look up a specific asteroid by its NASA JPL small-body ID (SPK-ID).

### Parameters
- `asteroid_id` (string, required): Asteroid SPK-ID.

### Example
```bash
curl -s "https://api.nasa.gov/neo/rest/v1/neo/3542519?api_key=DEMO_KEY"
```

### Example Response
```json
{"id": "3542519", "name": "(2010 PK9)", "designation": "2010 PK9", "nasa_jpl_url": "https://ssd.jpl.nasa.gov/...", "absolute_magnitude_h": 21.4, "estimated_diameter": {"kilometers": {"estimated_diameter_min": 0.13, "estimated_diameter_max": 0.29}}, "is_potentially_hazardous_asteroid": false, "orbital_data": {"semi_major_axis": "1.87", "eccentricity": "0.45", "orbital_period": "934.2"}, "close_approach_data": [{"close_approach_date_full": "2026-Mar-04 09:12", "miss_distance": {"kilometers": "5234567.89"}, "relative_velocity": {"kilometers_per_hour": "45678.9"}, "orbiting_body": "Earth"}]}
```

---

## browse_asteroids

Browse the overall asteroid dataset (paginated).

### Parameters
None.

### Example
```bash
curl -s "https://api.nasa.gov/neo/rest/v1/neo/browse?api_key=DEMO_KEY"
```

### Example Response
```json
{"page": {"number": 0, "total_pages": 1234, "total_elements": 34567}, "near_earth_objects": [{"id": "2000001", "name": "1 Ceres", "absolute_magnitude_h": 3.34}]}
```
