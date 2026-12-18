"""Local intake gate and offline HTML builder. Python 3.8+."""
import argparse
import base64
import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

from geometry import bake

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ("front", "rear", "left", "right")
LAYERS = ("exterior", "cabin", "frame", "mechanical")
GRADES = ("exact", "related", "generic")
ROLES = ("fixed", "wheel", "hinge", "drl", "headlight", "indicator", "brake")
MAX_ROUNDS = 5


def require(ok, message):
    if not ok:
        raise ValueError(message)


def field(obj, key):
    value = obj.get(key) if isinstance(obj, dict) else None
    require(isinstance(value, str) and value.strip() and
            value.strip().lower() not in {"unknown", "tbd", "n/a", "?", "todo"},
            "Missing or invalid " + key)
    return value.strip()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run(cmd):
    result = subprocess.run(cmd, capture_output=True)
    require(result.returncode == 0, Path(cmd[0]).name + " failed. " +
            (result.stderr or result.stdout).decode(errors="replace")[-600:])
    return result.stdout


def media(job, name, video):
    path = (job / name).resolve()
    require(job.resolve() in path.parents and path.is_file(), "Missing local file in job folder")
    info = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "V:0",
                           "-count_frames", "-show_streams", "-show_format",
                           "-of", "json", str(path)]))
    require(info["streams"], "No visual stream")
    stream = info["streams"][0]
    count = int(stream.get("nb_read_frames", 0))
    image = info["format"]["format_name"] in {
        "image2", "jpeg_pipe", "png_pipe", "webp_pipe", "bmp_pipe", "tiff_pipe", "jpegls_pipe"}
    if video:
        require(not image and count > 1, "Expected a 15-second walkaround video")
        seconds = float(stream.get("duration") or 0)
        if not seconds:
            frames = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "V:0",
                                     "-show_frames", "-show_entries",
                                     "frame=best_effort_timestamp_time,duration_time,pkt_duration_time",
                                     "-of", "json", str(path)]))["frames"]
            last = frames[-1]
            seconds = (float(last["best_effort_timestamp_time"])
                       - float(frames[0]["best_effort_timestamp_time"])
                       + float(last.get("duration_time") or last.get("pkt_duration_time") or 0))
        tolerance = min(.05, seconds / count / 2) + 1e-6
        require(math.isfinite(seconds) and abs(seconds - 15) <= tolerance,
                f"Expected 15 seconds of video, measured {seconds:g} s. Ask for a new clip.")
        digest = hashlib.sha256()
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1048576), b""):
                digest.update(block)
        return digest.hexdigest()
    require(image and count == 1, "Expected a single still image (JPEG, PNG or WebP)")
    rgb = run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
               "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    require(rgb, "Image did not decode")
    return hashlib.sha256(rgb).hexdigest()


def check(job):
    data = read(job / "intake.json")
    hashes = {}
    for key in ("video", *VIEWS):
        try:
            hashes[key] = media(job, field(data, key), key == "video")
            require(len(set(hashes.values())) == len(hashes), "Duplicate photo")
        except (KeyError, ValueError, OSError) as err:
            raise ValueError(f"{key}: {err}") from err
    vehicle = {k: field(data, k) for k in ("brand", "model", "year")}
    require(re.fullmatch(r"[12][0-9]{3}", vehicle["year"]) and
            int(vehicle["year"]) >= 1885,
            "Use a valid four-digit model year")
    for k in ("trim", "market", "powertrain"):
        if data.get(k):
            vehicle[k] = field(data, k)
    key = json.dumps([hashes, vehicle], sort_keys=True, ensure_ascii=False).encode()
    return vehicle, hashlib.sha256(key).hexdigest()


def web_ref(row):
    url = urlsplit(field(row, "url"))
    require(url.scheme in ("https", "http") and url.hostname and not url.username
            and not url.password, "Provide a public source URL without credentials")
    require(datetime.date.fromisoformat(field(row, "accessed")) <= datetime.date.today(),
            "Access date cannot be in the future")
    field(row, "finding")


def vector(value, label):
    require(isinstance(value, list) and len(value) == 3 and
            all(type(x) in (float, int) and math.isfinite(x) for x in value),
            "Expected three finite numbers for " + label)


def validate(data, vehicle, fingerprint):
    require(data.get("fingerprint") == fingerprint, "Review changed inputs and update evidence")
    searches = data.get("searches")
    require(isinstance(searches, list) and searches, "Research the requested vehicle first")
    for row in searches:
        web_ref(row)
        require(row.get("vehicle") == vehicle, "Search record must target the requested vehicle")
        field(row, "query")
    sources = data.get("sources")
    require(isinstance(sources, dict) and sources, "Missing sources")
    for sid, src in sources.items():
        web_ref(src)
        grade = field(src, "grade")
        require(grade in GRADES, "Invalid applicability for " + sid)
        if grade == "exact":
            require(src.get("vehicle") == vehicle, "Exact fitment mismatch for " + sid)
        else:
            field(src, "donor")
            field(src, "reason")
    parts = data.get("parts")
    require(isinstance(parts, dict) and 0 < len(parts) < 16777215, "Missing or invalid parts")
    for pid, p in parts.items():
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", pid), "Invalid part ID")
        field(p, "name")
        layer = field(p, "layer")
        require(layer in LAYERS, "Invalid layer for " + pid)
        sid = field(p, "source")
        if sid == "capture":
            require(layer == "exterior", "Internal parts require a documented web source")
            field(p, "observation")
        else:
            require(sid in sources, "Unknown source for " + pid)
        if "number" in p or "quote" in p:
            require(sid in sources and sources[sid]["grade"] == "exact",
                    "A proxy cannot carry an OEM number or price")
            field(p, "number")
            field(p, "callout")
        if "quote" in p:
            quote = p["quote"]
            web_ref(quote)
            for k in ("amount", "cnyPerUnit"):
                v = quote.get(k)
                require(type(v) in (float, int) and math.isfinite(v) and v > 0,
                        "Invalid quote " + k)
            require(re.fullmatch("[A-Z]{3}", field(quote, "currency")), "Invalid currency")
            if quote["currency"] == "CNY":
                require(quote["cnyPerUnit"] == 1, "Invalid CNY rate")
            else:
                web_ref(quote.get("fx", {}))
        if "offset" in p:
            vector(p["offset"], "exploded offset")
        role = p.get("role", "fixed")
        require(role in ROLES, "Invalid role")
        if role in ("wheel", "hinge"):
            vector(p.get("pivot"), "pivot")
            value = p.get("radius" if role == "wheel" else "angle")
            require(type(value) in (int, float) and math.isfinite(value) and
                    (value > 0 if role == "wheel" else 0 < abs(value) <= 150),
                    "Invalid wheel radius or hinge angle")
            if role == "hinge":
                require(p.get("axis") in ("x", "y", "z"), "Invalid hinge axis")
                field(p, "group")
    require(any(p["layer"] == "exterior" for p in parts.values()), "No exterior geometry")
    gaps = data.get("gaps")
    require(isinstance(gaps, list) and all(isinstance(g, str) and g.strip() for g in gaps),
            "List unresolved systems in gaps")
    for layer in LAYERS[1:]:
        require(any(p["layer"] == layer for p in parts.values()) or
                any(g.startswith(layer + ":") for g in gaps), "Document missing " + layer)


def history(job):
    folder = job / "rounds"
    if not folder.exists():
        return []
    rounds = sorted(p for p in folder.iterdir() if p.name.isdigit())
    require([p.name for p in rounds] == [f"{i:02d}" for i in range(1, len(rounds)+1)],
            "Incomplete round history. Recover the original records.")
    return rounds


def comparison(folder):
    record = read(folder / "build.json")
    report = read(folder / "comparison.json")
    require(report.get("htmlSha256") == record["htmlSha256"], "Review the actual exported HTML")
    for key in (*VIEWS, "orbit", "internals", "interaction"):
        field(report, key)
    verdict = field(report, "verdict")
    require(verdict in ("sufficient", "refine", "blocked"), "Invalid comparison verdict")
    if verdict != "sufficient":
        field(report, "difference")
        field(report, "nextStep")
    return report


def permit(job, approved_after):
    rounds = history(job)
    count = len(rounds)
    require(count < MAX_ROUNDS, "Five renders reached. Report residual gaps and stop.")
    if count:
        report = comparison(rounds[-1])
        require(report["verdict"] == "refine", "No actionable refinement in the last comparison")
        require(approved_after == count,
                f"Stop. Ask the user for permission to refine round {count} before continuing.")
    else:
        require(approved_after is None, "Initial render needs no continuation flag")
    return job / "rounds" / f"{count+1:02d}"


def package(job, out, vehicle, fingerprint, approved_after=None):
    folder = permit(job, approved_after)
    review = read(job / "review.json")
    require(review.get("fingerprint") == fingerprint, "Missing or stale visual review")
    for key in ("continuousOrbit", "sameVehicle", "front", "rear", "left", "right", "identity"):
        require(review.get(key) is True, "Visual review required for " + key)
    field(review, "observations")
    data = read(job / "evidence.json")
    validate(data, vehicle, fingerprint)
    require(out.suffix.lower() == ".html" and not out.exists(), "Choose a new .html output path")
    geometry = read(job / "geometry.json")
    require(geometry.get("fingerprint") == fingerprint, "Geometry belongs to another capture")
    require(isinstance(geometry["units"], dict), "Expected a map of geometry units")
    diff = set(geometry["units"]) ^ set(data["parts"])
    require(not diff, "Mesh/evidence mismatch: " + ", ".join(sorted(diff)[:10]))
    meshes, raw = bake(geometry["units"])
    for axis in range(3):
        require(max(m["high"][axis] for m in meshes.values()) >
                min(m["low"][axis] for m in meshes.values()), "Vehicle must span three dimensions")
    payload = dict(round=int(folder.name), vehicle=vehicle, parts=data["parts"], sources=data["sources"],
                   gaps=data["gaps"], meshes=meshes)
    encoded = json.dumps(payload, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    binary = base64.b64encode(gzip.compress(raw, compresslevel=5, mtime=0)).decode()
    html = (ROOT / "assets" / "viewer.html").read_text(encoding="utf-8")
    html = html.replace("__GEOMETRY__", binary).replace("__MANIFEST__", encoded)
    # Reserve this round exclusively. Competing processes cannot consume one approval twice.
    folder.mkdir(parents=True, exist_ok=False)
    content = html.encode("utf-8")
    try:
        with out.open("xb") as f:
            f.write(content)
    except OSError:
        folder.rmdir()
        raise
    record = dict(file=out.name, htmlSha256=hashlib.sha256(content).hexdigest(),
                  fingerprint=fingerprint, approvedAfter=approved_after)
    (folder / "build.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"Packed {len(meshes)} units into {out}")
    print(f"Round {folder.name}/05. Compare with originals and save {folder / 'comparison.json'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["video", "photos", "check", "build", "report"])
    parser.add_argument("job", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--approved-after", type=int,
                        help="Previous round number. Use once after explicit user approval.")
    args = parser.parse_args()
    job = args.job.resolve()
    if args.action == "report":
        rounds = history(job)
        require(rounds, "No render to compare")
        report = comparison(rounds[-1])
        count = len(rounds)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if count == MAX_ROUNDS:
            print("Five renders reached. Deliver the best reviewed version and stop.")
        elif report["verdict"] == "refine":
            print(f"Ask the user whether to render round {count+1}/5. Wait for a reply.")
        else:
            print("Stop and report the result.")
        return
    if args.action in ("video", "photos"):
        intake = read(job / "intake.json")
        media(job, field(intake, "video"), True)
        if args.action == "photos":
            values = [media(job, field(intake, k), False) for k in VIEWS]
            require(len(set(values)) == 4, "Four distinct photos required")
        print("Media format passed. Inspect the actual views before proceeding.")
        return
    car, token = check(job)
    if args.action == "check":
        print(json.dumps({"vehicle": car, "fingerprint": token}, ensure_ascii=False))
    else:
        require(args.output, "Specify the output HTML path")
        package(job, args.output, car, token, args.approved_after)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"Stopped: {exc}")
