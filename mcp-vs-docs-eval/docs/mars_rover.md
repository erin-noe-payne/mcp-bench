# Mars Rover Photos

Photos from NASA's Mars rovers: Curiosity, Perseverance, Opportunity, Spirit.

## get_mars_rover_photos

Get photos from a specific rover.

### Parameters
- `rover` (string, required): Rover name. Options: `curiosity`, `perseverance`, `opportunity`, `spirit`.
- `sol` (integer, optional): Martian sol (day since landing). Cannot be used with `earth_date`.
- `earth_date` (string, optional): Earth date in YYYY-MM-DD format. Cannot be used with `sol`.
- `camera` (string, optional): Camera abbreviation. If omitted, all cameras returned.

### Camera Options
**Curiosity**: FHAZ (Front Hazard), RHAZ (Rear Hazard), MAST (Mast Cam), CHEMCAM, MAHLI, MARDI, NAVCAM
**Perseverance**: EDL_RUCAM, EDL_RDCAM, EDL_DDCAM, EDL_PUCAM1-3, NAVCAM_LEFT/RIGHT, MCZ_LEFT/RIGHT, FRONT_HAZCAM_LEFT_A/RIGHT_A, REAR_HAZCAM_LEFT/RIGHT, SKYCAM, SHERLOC_WATSON, SUPERCAM_RMI, LCAM

```bash
curl -s "https://api.nasa.gov/mars-photos/api/v1/rovers/curiosity/photos?sol=1000&camera=NAVCAM&api_key=DEMO_KEY"
```

Response:
```json
{"photos": [{"id": 102693, "sol": 1000, "camera": {"name": "NAVCAM", "full_name": "Navigation Camera"}, "img_src": "http://mars.jpl.nasa.gov/...", "earth_date": "2015-05-30", "rover": {"name": "Curiosity", "status": "active"}}]}
```

---

## get_mars_rover_manifest

Get mission manifest for a specific rover (total photos, sols with photos, status).

### Parameters
- `rover` (string, required): Rover name.

```bash
curl -s "https://api.nasa.gov/mars-photos/api/v1/manifests/curiosity?api_key=DEMO_KEY"
```

Response:
```json
{"photo_manifest": {"name": "Curiosity", "landing_date": "2012-08-06", "launch_date": "2011-11-26", "status": "active", "max_sol": 4100, "max_date": "2026-03-10", "total_photos": 695432, "photos": [{"sol": 0, "earth_date": "2012-08-06", "total_photos": 3702, "cameras": ["FHAZ", "RHAZ", "MAST"]}]}}
```
