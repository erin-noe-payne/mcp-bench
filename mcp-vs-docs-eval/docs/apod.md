# APOD — Astronomy Picture of the Day

## get_astronomy_picture_of_day

Get NASA's astronomy picture of the day.

### Parameters
- `date` (string, optional): Date in YYYY-MM-DD format. Default: today.
- `count` (integer, optional): Return this many random images. Cannot be used with `date`.
- `thumbs` (boolean, optional): Return thumbnail URL for video APODs. Default: false.

### Example
```bash
curl -s "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY"
```

### Example (random images)
```bash
curl -s "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY&count=3"
```

### Example Response
```json
{
  "date": "2026-03-11",
  "title": "The Milky Way over Spanish Peaks",
  "explanation": "Why are these mountains so colorful?...",
  "url": "https://apod.nasa.gov/apod/image/2603/SpanishPeaks.jpg",
  "media_type": "image",
  "copyright": "John Doe"
}
```
