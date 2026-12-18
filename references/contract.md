# Local job contract

Use UTF-8 JSON. Run commands from the installed skill directory. Keep the job directory separate from tracked source. Paths are relative to the job. Never embed private identifiers in public fields.

## Intake and visual review

Start intake.json with just the video field. Add four photos after the first gate, then the identity fields after the second gate. The following example shows all mandatory fields and a trim.

~~~json
{
  "video": "walkaround.mp4",
  "front": "front.jpg",
  "rear": "rear.jpg",
  "left": "left.jpg",
  "right": "right.jpg",
  "brand": "Volvo",
  "model": "S90",
  "year": "2025",
  "trim": "智雅豪华"
}
~~~

Use a local video with a measurable video-stream duration, preferably MP4 or MOV. The timing check allows half a frame at most, capped at 50 milliseconds for timestamp rounding. Supply four individual stills in JPEG, PNG or WebP format. Make local lossless conversions when necessary. Keep the original direction and aspect ratio. Brand, model and four-digit model year are strings. Omit unknown optional trim, market or powertrain. Never convert a local trim into a presumed foreign equivalent.

The check command prints a normalized vehicle object and a fingerprint of the identity, video and decoded photos. Reuse both exactly. review.json must contain that fingerprint, boolean fields continuousOrbit, sameVehicle, front, rear, left, right and identity, and a nonempty observations string. Record the actual sequence of angles with timestamps, a distinguishing feature on each side, the visible proportions and any uncertainty. Mark each check true only after review. For local inspection, a useful secondary aid is a sequence of frames:

~~~sh
ffmpeg -n -i JOB/walkaround.mp4 -vf fps=3 JOB/frame-%03d.png
~~~

Use the video itself for detecting edits and confirming the last frame. Do not replace the requested still photographs with video frames.

## Research ledger

Write evidence.json with these fields. The build embeds source records, display parts and gaps. Keep search logs and private observations local.

| Field | Content |
| --- | --- |
| fingerprint | Current check result |
| searches | Nonempty array of page records with query and the checked vehicle object. Include exact searches even when no match was found. |
| sources | Object keyed by short reference IDs. Each value is a page record with a grade. Use a separate ID per applicability finding. |
| parts | Object keyed by stable unique ASCII assembly IDs using letters, digits, underscores or hyphens. Each ID maps to exactly one geometry unit. |
| gaps | Array of unresolved items or an empty array if reconciled. Prefix missing layers with "cabin:", "frame:" or "mechanical:" followed by the reason. |

A page record contains url (public HTTP/S), accessed (YYYY-MM-DD), and finding (what that specific page supports). Exact sources add grade "exact" and the checked vehicle object as vehicle. Related and generic sources add grade "related" or "generic", the documented donor and a reason explaining the substitution. Follow [the research method](research.md). The validator checks structure and identity agreement. Reading each actual page remains essential.

Each display part needs name, layer and source. Allowed layers are exterior, cabin, frame and mechanical. Link source to a source ID. Only visible exterior features can use the literal source "capture" with a specific observation. If a part has a verified number, supply number as a string and callout as its diagram position or listing reference. A verified optional quote is a page record with numeric amount, currency (three uppercase letters), numeric cnyPerUnit and, for non-CNY prices, an fx page record. Set cnyPerUnit to 1 for CNY. Omit unavailable fields.

Use these optional fields to control motion.

| Field | Meaning |
| --- | --- |
| offset | [x,y,z] displacement in metres at 100% spread. The viewer reaches 180%. Separate adjacent parts in 3D around their installed locations. |
| role | fixed by default. Other choices are wheel, hinge, drl, headlight, indicator and brake. |
| pivot, radius | For a rolling wheel, supply the axle center and tire rolling radius in metres. Assign the same pivot and radius to rim, tire, hub and rotating hardware. Leave fixed calipers stationary. |
| pivot, axis, angle, group | For a hinge, supply a point on its axis, x/y/z axis name, signed opening angle in degrees, and shared closure ID. Use the same hinge for glass, handle and door trim. Test tailgate direction and each door independently. |

## Geometry

Write geometry.json with the current fingerprint and a units object. Each key is a part ID. Each value is a nonempty array of colored shapes. Coordinates use metres, +X forward, +Y vehicle left, +Z up, ground at Z=0. Use a local generation script for repeated curves, fasteners and wheel details. Supply actual geometry for all visible surfaces, including reverse faces of opened closures. The renderer shades solid surfaces using face normals.

1. Establish a defensible scale from an applicable dimension sheet or user measurement. Fit axle positions, wheel diameter, track, roof line, overhangs and glazing to the four photos. Use video angles to refine sections and resolve occlusion. Document approximations. Do not guess metric dimensions when scale is missing.
2. Sample matching transverse sections at changes in curvature. Split at arches, seams and movable boundaries. Build curved panels from dense loft grids or indexed triangles. Keep lamp outlines, grille, pillars, wheel spokes and interior details separate. Use gaps and actual openings for moving doors. A single solid box behind them would obscure the cabin.
3. Build the cabin and structural members from supported layouts. Use separate colors for pillars, roof braces, sills, crossmembers, floor and bumper beams. Place documented components relative to their mounting points. Use offsets radiating around the appropriate subsystem. Leave the ground plane visible.
4. Assign IDs to each separately movable part. Generate entries from the same ID list for both files. Inspect the exploded result from oblique views. Adjust offsets for readability and coverage at full expansion.

Each shape takes a six-digit hex color and one of the following forms. These are syntax illustrations only.

~~~json
[
  {"kind":"box","color":"#60758c","center":[0,0,0.3],"size":[0.4,0.2,0.1]},
  {"kind":"cylinder","color":"#454951","start":[0,0,0.3],"end":[0,0.1,0.3],"radius":0.05,"segments":32},
  {"kind":"loft","color":"#e8edf2","sections":[[[0,-0.4,0.5],[0,0,0.6],[0,0.4,0.5]],[[1,-0.3,0.4],[1,0,0.5],[1,0.3,0.4]]]},
  {"kind":"mesh","color":"#374553","vertices":[[0,0,0],[1,0,0],[0,1,0]],"faces":[[0,1,2]]}
]
~~~

Mesh faces are zero-based triangles. Loft sections need equal counts in matching order. For a closed perimeter use closed=true without repeating the first point. Set caps=true only for convex closed ends. Use indexed triangles for concave cutouts.

## Acceptance

[Compare and record each round](review.md) before any further rendering.

- Load from disk with network disabled. Confirm geometry draws, zoom and orbit work, and each supported layer is visible. Compare all four orthogonal views and at least two intermediate views against the capture.
- Confirm the road moves backward and rolling wheels turn consistently. Check daytime running lights, flashes, gentle stop on vehicle click, hinges at rest and restart on road click. Test only roles modeled for this vehicle.
- Double-click the exterior. The vehicle clears, assembles rear to front on the moving road and opens to 180%. Verify framing and background softness. Confirm another double-click returns to driving without replaying the introduction.
- Hold a part to see the iridescent information card. Verify source grade, identifier and CNY conversion. Drag to dismiss the card, move the part silently and see a brief color trail. Release to keep it still. Check reset.
- Inspect the source and gap list. Explain all approximations and unavailable fields. Do not deliver the generic test fixture to a customer.
