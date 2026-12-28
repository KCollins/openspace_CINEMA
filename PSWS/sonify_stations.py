"""Render the PSWS station map as a west-to-east stereo scan."""

import argparse
import json
from pathlib import Path

import music
import numpy as np

MAP = Path(__file__).with_name("psws_stations_openspace.geojson")
RATE = 44100
SLOT = RATE // 4


def render(features):
    stations = []
    for feature in features:
        point = feature["geometry"]
        props = feature["properties"]
        if point["type"] != "Point":
            raise ValueError(f"Expected a station point for {props['name']}")
        lon, lat = point["coordinates"][:2]
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError(f"Invalid coordinates for {props['name']}")
        stations.append((lon, lat, props["name"], props["status"]))

    if not stations:
        raise ValueError("No matching stations in the map")

    audio = np.zeros((2, len(stations) * SLOT))
    cues = []
    for index, (lon, lat, name, status) in enumerate(sorted(stations)):
        hz = 440 * 2 ** (lat / 90)
        tone = music.bandlimited_note(hz, duration=0.2, sample_rate=RATE)
        tone = music.adsr(sonic_vector=tone, attack_ms=8, release_ms=60,
                          sample_rate=RATE)
        # localize measures angles from the right ear, with 90 straight ahead.
        stereo = music.localize(tone, theta=90 - lon / 2, distance=0.3,
                                sample_rate=RATE)
        start = index * SLOT
        # A fixed slot leaves room for the delayed ear without shifting later cues.
        audio[:, start:start + stereo.shape[1]] = 0.25 * stereo
        cues.append({
            "start_s": start / RATE,
            "name": name,
            "status": status,
            "longitude": lon,
            "latitude": lat,
            "frequency_hz": hz,
        })
    return audio, cues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for WAV and cues")
    parser.add_argument("--online-only", action="store_true",
                        help="include only stations marked Online in the snapshot")
    args = parser.parse_args()
    features = json.loads(MAP.read_text(encoding="utf-8"))["features"]
    if args.online_only:
        features = [f for f in features if f["properties"]["status"] == "Online"]
    audio, cues = render(features)
    args.output.mkdir(parents=True)
    music.write_wav_stereo(audio, str(args.output / "stations.wav"),
                           sample_rate=RATE, normalize=False)
    (args.output / "stations.json").write_text(
        json.dumps(cues, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
