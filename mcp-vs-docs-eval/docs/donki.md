# DONKI — Space Weather Database

All DONKI endpoints accept optional `startDate` and `endDate` parameters in YYYY-MM-DD format. Default: 30 days before today to today.

## get_coronal_mass_ejection

Get coronal mass ejection (CME) data.

```bash
curl -s "https://api.nasa.gov/DONKI/CME?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of CME events with `activityID`, `startTime`, `sourceLocation`, `note`, `link`, and `cmeAnalyses` (speed, type, time21_5).

---

## get_geomagnetic_storm

Get geomagnetic storm (GST) data.

```bash
curl -s "https://api.nasa.gov/DONKI/GST?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of GST events with `gstID`, `startTime`, `allKpIndex` (observedTime, kpIndex), and `linkedEvents`.

---

## get_solar_flare

Get solar flare (FLR) data.

```bash
curl -s "https://api.nasa.gov/DONKI/FLR?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of flare events with `flrID`, `beginTime`, `peakTime`, `endTime`, `classType` (e.g., M1.2, X2.1), `sourceLocation`, and `linkedEvents`.

---

## get_solar_energetic_particle

Get solar energetic particle (SEP) data.

```bash
curl -s "https://api.nasa.gov/DONKI/SEP?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of SEP events with `sepID`, `eventTime`, and `linkedEvents`.

---

## get_magnetopause_crossing

Get magnetopause crossing (MPC) data.

```bash
curl -s "https://api.nasa.gov/DONKI/MPC?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of MPC events with `mpcID`, `eventTime`, and `linkedEvents`.

---

## get_radiation_belt_enhancement

Get radiation belt enhancement (RBE) data.

```bash
curl -s "https://api.nasa.gov/DONKI/RBE?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of RBE events with `rbeID`, `eventTime`, and `linkedEvents`.

---

## get_hight_speed_stream

Get high speed stream (HSS) data.

```bash
curl -s "https://api.nasa.gov/DONKI/HSS?startDate=2026-02-09&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of HSS events with `hssID`, `eventTime`, and `linkedEvents`.

---

## get_wsa_enlil_simulation

Get WSA+Enlil solar wind simulation data. Default window: 7 days.

```bash
curl -s "https://api.nasa.gov/DONKI/WSAEnlilSimulations?startDate=2026-03-04&endDate=2026-03-11&api_key=DEMO_KEY"
```

Response: Array of simulations with `simulationID`, `modelCompletionTime`, and `impactList` (location, arrivalTime).

---

## get_notifications

Get DONKI notification messages.

### Parameters
- `startDate` (string, optional): Default: 7 days ago.
- `endDate` (string, optional): Default: today.
- `type` (string, optional): Filter by type. Options: `all`, `FLR`, `SEP`, `CME`, `IPS`, `MPC`, `GST`, `RBE`, `report`. Default: `all`.

```bash
curl -s "https://api.nasa.gov/DONKI/notifications?startDate=2026-03-04&endDate=2026-03-11&type=CME&api_key=DEMO_KEY"
```

Response: Array of notifications with `messageID`, `messageType`, `messageIssueTime`, `messageHeader`, `messageBody`.
