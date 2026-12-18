"""Offline tests. All media and catalog entries are synthetic and temporary."""
from pathlib import Path
import copy
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import vehicle
from geometry import bake


def write(job, name, data):
    (job / (name + ".json")).write_text(json.dumps(data), encoding="utf-8")


def clip(path, seconds):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=96x64:rate=10", "-t", str(seconds),
                    "-c:v", "mpeg4", str(path)], check=True)


def fixture(job):
    clip(job / "orbit.mp4", 15)
    intake = dict(brand="Test", model="Sample", year="2025", video="orbit.mp4")
    for view, color in zip(vehicle.VIEWS, ["red", "green", "blue", "gray"]):
        name = view + ".png"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                        "color=" + color + ":s=64x64", "-frames:v", "1", str(job / name)], check=True)
        intake[view] = name
    write(job, "intake", intake)
    car, token = vehicle.check(job)
    review = dict.fromkeys(["continuousOrbit", "sameVehicle", "identity", *vehicle.VIEWS], True)
    write(job, "review", dict(review, fingerprint=token, observations="Synthetic pipeline test only"))
    ref = dict(url="https://example.org/fixture", accessed="2026-01-01", finding="Synthetic data")
    evidence = dict(fingerprint=token, searches=[dict(ref, vehicle=car, query="fixture")],
                    sources={"test": dict(ref, grade="generic", donor="Test", reason="Test")},
                    gaps=[], parts={})
    units = {}

    def part(key, layer, shape, **kw):
        units[key] = [shape]
        evidence["parts"][key] = dict(name=key, layer=layer, source="test", **kw)

    def box(x, y, z, a, b, c, color="#d4e0eb"):
        return dict(kind="box", center=[x, y, z], size=[a, b, c], color=color)

    part("shell", "exterior", box(0, 0, .66, 4, 1.6, .58), offset=[0, 0, .1])
    part("roof", "exterior", dict(kind="loft", color="#536779", closed=True, caps=True,
         sections=[[[x, -w, .95], [x, w, .95], [x, w-.1, z], [x, .1-w, z]]
                   for x, w, z in [(-1.55, .72, .96), (-.9, .72, 1.49), (.52, .72, 1.49), (1.2, .72, .96)]]),
         offset=[0, 0, .75])
    part("seat", "cabin", box(0, 0, 1, .5, .7, .44, "#ab7952"), offset=[-.1, .7, .1])
    part("rail", "frame", box(0, 0, .32, 3, .25, .18, "#ee391d"), offset=[0, .2, -.32])
    part("motor", "mechanical", box(1, 0, .64, .5, .5, .5, "#2a7972"), offset=[1, -.6, .4])
    for x in (-1.3, 1.3):
        for y in (-.84, .84):
            part("wheel"+str(len(units)), "exterior", dict(kind="cylinder", start=[x, y-.11, .36],
                 end=[x, y+.11, .36], radius=.36, color="#212732"),
                 pivot=[x, y, .36], radius=.36, role="wheel", offset=[x*.45, y*.82, -.17])
    write(job, "evidence", evidence)
    write(job, "geometry", dict(fingerprint=token, units=units))
    return intake, evidence, car, token


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.inputs, cls.doc, cls.car, cls.token = fixture(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_order(self):
        for data, error in [({}, "video"), (dict(video="orbit.mp4"), "front"),
                            (dict(self.inputs, right="left.png"), "Duplicate"),
                            (dict(self.inputs, year="25"), "year")]:
            write(self.root, "intake", data)
            with self.assertRaisesRegex(ValueError, error):
                vehicle.check(self.root)
        write(self.root, "intake", self.inputs)

    def test_duration_and_type(self):
        for seconds in (14.9, 15.1):
            name = str(seconds) + ".mp4"
            clip(self.root / name, seconds)
            with self.assertRaisesRegex(ValueError, "15 seconds"):
                vehicle.media(self.root, name, True)
        with self.assertRaises(ValueError):
            vehicle.media(self.root, "front.png", True)
        with self.assertRaises(ValueError):
            vehicle.media(self.root, "orbit.mp4", False)

    def test_false_fitment(self):
        for error in ("source", "searches", "grade", "price", "vehicle", "review"):
            d = copy.deepcopy(self.doc)
            if error == "source":
                d["parts"]["motor"]["source"] = "capture"
            elif error == "searches":
                d["searches"] = []
            elif error == "grade":
                d["sources"]["test"]["grade"] = "made-up"
            elif error == "price":
                d["parts"]["motor"]["number"] = "EX-01"
            elif error == "vehicle":
                d["sources"]["test"].update(grade="exact", vehicle=dict(self.car, year="2024"))
            else:
                d["fingerprint"] = "different"
            with self.assertRaises(ValueError, msg=error):
                vehicle.validate(d, self.car, self.token)

    def test_unreviewed_or_stale_job(self):
        with tempfile.TemporaryDirectory() as temp:
            job = Path(temp)
            original = vehicle.read(self.root / "review.json")
            for review in (dict(original, continuousOrbit=False), dict(original, fingerprint="stale")):
                write(job, "review", review)
                with self.assertRaises(ValueError):
                    vehicle.package(job, job / "bad.html", self.car, self.token)
            write(job, "review", original)
            write(job, "evidence", self.doc)
            geo = vehicle.read(self.root / "geometry.json")
            geo["units"].pop("motor")
            write(job, "geometry", geo)
            with self.assertRaisesRegex(ValueError, "mismatch"):
                vehicle.package(job, job / "bad.html", self.car, self.token)
            self.assertFalse((job / "bad.html").exists())

    def test_quote_requires_rate(self):
        doc = copy.deepcopy(self.doc)
        doc["sources"]["test"].update(grade="exact", vehicle=self.car)
        quote = dict(url="https://example.org/quote", accessed="2025-01-01",
                     finding="test item", currency="USD", cnyPerUnit=7, amount=3)
        doc["parts"]["motor"].update(number="TEST", callout="1", quote=quote)
        with self.assertRaises(ValueError):
            vehicle.validate(doc, self.car, self.token)
        quote["fx"] = dict(url="https://example.org/fx", finding="test rate", accessed="2025-01-01")
        vehicle.validate(doc, self.car, self.token)

    def test_mesh(self):
        tri = dict(kind="mesh", vertices=[[0,0,0],[1,0,0],[0,1,0]], faces=[[0,1,2]], color="#abcdef")
        index, raw = bake({"a":[tri], "b":[tri]})
        self.assertEqual((len(raw), index["b"]["first"]), (120, 3))
        with self.assertRaises(ValueError):
            bake({"a":[dict(tri, faces=[[1,2,3]])]})

    def test_review_and_five_round_limit(self):
        with tempfile.TemporaryDirectory() as td:
            job = Path(td)
            for name in ("geometry", "review", "evidence"):
                write(job, name, vehicle.read(self.root / (name+".json")))
            def render(i, approved=None):
                vehicle.package(job, job / f"v{i}.html", self.car, self.token, approved)
            with self.assertRaises(ValueError):
                render(1, 1)
            render(1)
            for i in range(1, 6):
                folder = job / "rounds" / f"{i:02d}"
                record = vehicle.read(folder / "build.json")
                with self.assertRaises((ValueError, FileNotFoundError)):
                    render(i+1, i)
                report = dict.fromkeys([*vehicle.VIEWS, "orbit", "internals", "interaction"], "Test observation")
                report.update(verdict="refine", htmlSha256="stale", difference="Test gap", nextStep="Test edit")
                write(folder, "comparison", report)
                with self.assertRaisesRegex(ValueError, "actual exported"):
                    vehicle.comparison(folder)
                report["htmlSha256"] = record["htmlSha256"]
                write(folder, "comparison", dict(report, verdict="sufficient"))
                with self.assertRaises(ValueError):
                    render(i+1, i)
                write(folder, "comparison", report)
                self.assertEqual(vehicle.comparison(folder)["verdict"], "refine")
                for bad in (None, i-1, i+1):
                    with self.assertRaises(ValueError):
                        render(i+1, bad)
                if i < 5:
                    render(i+1, i)
            with self.assertRaisesRegex(ValueError, "Five renders"):
                render(6, 5)
            self.assertEqual(len(list(job.glob("*.html"))), 5)

    def test_build(self):
        dest = self.root / "viewer.html"
        vehicle.package(self.root, dest, self.car, self.token)
        text = dest.read_text(encoding="utf-8")
        for private in ("__MANIFEST__", "__GEOMETRY__", self.token, "orbit.mp4", str(self.root)):
            self.assertNotIn(private, text)
        with self.assertRaises((ValueError, FileNotFoundError)):
            vehicle.package(self.root, dest, self.car, self.token)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--demo":
        with tempfile.TemporaryDirectory() as td:
            job = Path(td)
            _, _, car, token = fixture(job)
            vehicle.package(job, Path("demo.html"), car, token)
    else:
        unittest.main()
