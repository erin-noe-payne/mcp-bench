# Exoplanet Archive

Query NASA's Exoplanet Archive database. Note: This API uses a different base URL than api.nasa.gov and does NOT require an API key.

## get_exoplanet_data

### Parameters
- `query` (string, optional): Filter using Exoplanet Archive syntax. Example: `pl_orbper > 300 and pl_rade < 2`
- `table` (string, optional): Database table. Options: `exoplanets` (confirmed planets), `cumulative` (Kepler Objects of Interest), `koi`, `tce`. Default: `exoplanets`.
- `format` (string, optional): Output format. Options: `json`, `csv`, `xml`, `ipac`. Default: `json`.

```bash
curl -s "https://exoplanetarchive.ipac.caltech.edu/cgi-bin/nstedAPI/nph-nstedAPI?table=exoplanets&format=json&where=pl_hostname+like+'TRAPPIST'"
```

Response: Array of exoplanet records with fields like `pl_name`, `pl_hostname`, `pl_orbper` (orbital period), `pl_rade` (radius in Earth radii), `pl_bmasse` (mass in Earth masses), `pl_eqt` (equilibrium temperature), `disc_year`, `discoverymethod`.

### Common Queries
- Habitable zone planets: `pl_orbper > 100 and pl_rade < 2`
- TRAPPIST-1 system: `pl_hostname like 'TRAPPIST'`
- Recent discoveries: `disc_year > 2024`
- Earth-like: `pl_rade > 0.8 and pl_rade < 1.5 and pl_eqt > 200 and pl_eqt < 350`
