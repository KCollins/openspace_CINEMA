# Listen to the PSWS station map

[PSWS Map.ipynb](PSWS%20Map.ipynb) exports the station locations as
[GeoJSON](psws_stations_openspace.geojson). To hear that snapshot, run
these commands from the repository root with Python 3.10 or later.

```sh
python -m pip install 'music>=2.5,<3'
python PSWS/sonify_stations.py station-scan
```

Open `station-scan/stations.wav` in a stereo player. Each quarter second
introduces one station, starting at the westernmost longitude. Equal time
slots keep nearby stations distinct. The gaps between tones carry no
information about distance.

- Longitude sets the stereo direction. The prime meridian is straight
  ahead. West is left and east is right, with ±180° at the two ears.
- Latitude sets pitch. The equator is 440 Hz, the North Pole 880 Hz and
  the South Pole 220 Hz. A higher tone means a station farther north.
- `stations.json` lists each start time in seconds, station name, status,
  coordinates and frequency so you can match a tone to a map point.

To filter by the status stored in the snapshot, run
`python PSWS/sonify_stations.py online-scan --online-only`. Use a new
output directory for each run. The script works offline and synthesizes
tones from coordinates. It does not play radio recordings or query live
station status.
