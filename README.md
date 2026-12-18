# Vehicle 3D Modeling Rendering

**English** · [简体中文](README.zh-CN.md)
**Author** · weymy

Build an interactive, self-contained 3D vehicle viewer that opens from disk. An agent reviews a 15-second walkaround and four photographs, researches parts for the requested vehicle, authors a 3D model and checks each render against the originals. The final deliverable is a single HTML file with embedded WebGL geometry, controls, source notes and documented gaps.

**What is automated?** The local tools check media, validate evidence records, compile geometry and enforce a maximum of five builds per job. The agent or a human must examine the actual images, read the sources, construct the geometry and judge the result. Running a command on five files alone cannot reconstruct a vehicle. No external rendering service or desktop modeling application is required.

## Copy and send

> Please install this skill for me: https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering

An agent with GitHub access and skill installation tools can act on this request. Ask it to inspect the files, keep the supporting directories, avoid overwriting an existing version and confirm discovery. Then start a new chat and send “Use Vehicle 3D Modeling Rendering to create my interactive car viewer.” For manual setup, see [installation by platform](#install-and-start).

## What you can explore

- **Exterior and driving** · Orbit, zoom, inspect six fixed views and watch a vehicle on a moving road. Tagged wheels rotate with distance. Click the body to stop, a modeled door or tailgate to operate it, a tagged lamp to flash it, or the road to resume. Lighting and motion are illustrative.
- **Cabin, structure and mechanical parts** · Inspect the available layers individually. Structural colors distinguish groups. The source notes identify substitutions and missing systems. Disabled views have no supplied geometry.
- **Assembly** · Double-click the exterior to clear the vehicle, assemble from rear to front on the moving road and spread to 180%. The background softens. Double-click again to bring the parts back without repeating the introduction. Optional synthesized assembly sounds start muted.
- **Part inspection** · Hold a component in the expanded view for its name, identifier, evidence grade and available CNY price. Dragging dismisses the card and leaves a brief, silent color trail. Release to keep the part in place. Reset restores the layout. No collision simulation is needed.
- **Scope** · The model depends on authored geometry, motion tags and available evidence. Use it for visualization. Fitment, hidden structures, material strength, repair procedures and crash performance require independent verification.

## Install and start

Download [the source ZIP](https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering/archive/refs/heads/main.zip) and extract it, or run:

~~~sh
git clone https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering.git
cd vehicle-3d-modeling-rendering
~~~

For a folder install, name the folder `vehicle-3d-modeling-rendering` without a branch suffix. SKILL.md must be directly inside it. Keep scripts, references and assets together. If a version is already installed, check its location before updating. Avoid duplicate copies.

**For ZIP import or chat attachments**, run `python3 scripts/package_skill.py` at the repository root (Windows users can try `py -3 scripts/package_skill.py`). The dist folder will contain a ZIP with SKILL.md at its root and a single Markdown file with the instructions and runtime. To make a ZIP without Python, select SKILL.md, scripts, assets and references inside the extracted project and compress the selection without a parent directory. GitHub's source ZIP has an extra enclosing folder.

### Codex

1. Copy the complete skill folder into `~/.agents/skills/` for your user, or `.agents/skills/` under the target project. For example, the installed entry point can be `~/.agents/skills/vehicle-3d-modeling-rendering/SKILL.md`. On Windows, start at your user directory instead of ~.
2. Start a new session. In the CLI or IDE, open `/skills` or type `$` and choose the skill.
3. Send `$vehicle-3d-modeling-rendering Start a vehicle reconstruction.` Confirm the first response asks for the walkaround alone. [Codex skill locations and invocation](https://developers.openai.com/codex/skills/).

### WorkBuddy

1. Prepare the upload ZIP above. In the sidebar open **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**.
2. Choose the ZIP. In **已安装**, verify the skill is enabled. Check the package structure if import fails.
3. Start a conversation, select the installed skill or request it by name. Confirm media access, browsing and local commands are available for the intended steps. [WorkBuddy skill guide](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market).

### Doubao

- **Ordinary chat** · If your version accepts files, attach the generated Markdown and paste the prompt below. Alternatively, paste the SKILL.md text and supply supporting files as needed. This is session guidance. A text-only chat cannot independently check footage or compile the HTML.
- **Doubao Open Platform** · Developers with access can create a skill in the console, choose the intended distribution scope, upload the root-level ZIP and follow validation, configuration and review. Check platform requirements before submission. Distribution is a separate decision. [Doubao skill integration guide](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide).

### Claude Code and Gemini CLI

- **Claude Code** · Copy the folder into `~/.claude/skills/` for the current user or `.claude/skills/` for one project. Start a fresh session and enter `/vehicle-3d-modeling-rendering`. [Claude Code skills](https://code.claude.com/docs/en/skills).
- **Gemini CLI** · Copy the folder into `~/.gemini/skills/` or the project's `.gemini/skills/`. Restart the CLI and ask it to use Vehicle 3D Modeling Rendering. If the shared `~/.agents/skills/` directory is already discovered, skip the duplicate installation. [Gemini CLI skills](https://geminicli.com/docs/cli/skills/).
- **Gemini chat and other hosts** · Use the Markdown attachment and portable prompt where supported. See [host handoff](references/hosts.md) for partial capabilities.

These instructions describe integration paths. Product edition, permissions and account capabilities determine whether native import, vision, browsing, command execution and file delivery work. Check the first request before sharing any media. Keep originals in a user-approved environment.

### Portable prompt

> Follow the attached SKILL.md and its references. Speak my language. Start by asking only for one continuous 15-second video circling my parked vehicle. Then collect four straight-on photographs and the vehicle identity in order. Research internal parts for that variant, document substitutes and preserve gaps. Build a single offline interactive HTML. Compare each render to the originals and show me the differences. Wait for my explicit approval before each refinement. Stop after at most five renders including the first. If a tool is unavailable, state what needs to run locally.

## Capture checklist

Supply the stages in order. If everything arrives together, validate in the same order. The agent should request only missing or invalid material.

| Stage | Required input | Checks |
| --- | --- | --- |
| 1 | One continuous **15-second, 360° walkaround** | Park in a clear safe area. Start at the front, circle the car once and finish at the front. Keep a steady height and the full body in frame. Avoid cuts, zooms, filters, obstruction and motion blur. MP4 or MOV preferred. |
| 2 | Four separate original photos | Straight front, straight rear, full left and full right. Left and right are relative to an occupant facing forward. Center the camera square to each face, with the wheels visible. No collages, mirrored copies, video frames or three-quarter substitutes. Use JPEG, PNG or WebP. |
| 3 | Brand, model and four-digit model year | For example, Volvo S90 B5 Inscription 2025. Include trim, market and powertrain when known. Resolve ambiguous variants before claiming fitment. |

The timing tolerance is half a frame, capped at 50 ms. Duplicate decoded photographs are rejected. File checks cannot certify a full orbit, actual direction or matching identity. Visual review is mandatory. Avoid identifiable bystanders, plates, private locations and unnecessary metadata. Use only media and model assets you are authorized to process.

## Parts and provenance

The agent opens manufacturer or dealer catalogs, diagrams and technical documents using the verified public vehicle identity. It checks production ranges, markets, engines, equipment and left/right applicability per assembly.

| Evidence grade | What the viewer may show |
| --- | --- |
| Exact | Documented applicability to the selected vehicle. Show an OEM number only with a traceable item record. |
| Related | A documented related variant or shared platform, with the donor, difference and rationale disclosed. |
| Generic | A documented analogous assembly with matching architecture. Its layout is illustrative. |
| Unresolved | Omit unsupported geometry and describe the gap. Never invent parts, counts or prices. |

When supported, the card shows a dated quote converted to CNY using a documented exchange rate. A local model ID does not identify an orderable part. Unknown prices remain unavailable. A complete inventory requires row-by-row reconciliation with a matching parts list. See [research rules](references/research.md).

## Local build

You need Python 3.8+ with its standard library, FFmpeg and ffprobe on PATH, and a modern browser with WebGL 2 and gzip DecompressionStream. Use a private directory outside this checkout for each vehicle. Replace JOB below with its path. Use your local Python launcher.

1. Add media and identity to intake.json incrementally. Run the matching command at each stage.
2. After visual review, save review.json using the fingerprint from check. Research and author evidence.json and geometry.json using the [file contract](references/contract.md). The agent creates these files. The vehicle owner supplies the required capture and identity.
3. Build the first HTML, inspect it offline and save rounds/01/comparison.json. Run report.

~~~sh
python3 scripts/vehicle.py video JOB
python3 scripts/vehicle.py photos JOB
python3 scripts/vehicle.py check JOB
python3 scripts/vehicle.py build JOB JOB/vehicle-01.html
python3 scripts/vehicle.py report JOB
~~~

## Realism review and the five-render limit

Press 1–4 in Exterior to check the four original photographs and 5–6 for diagonal views against timestamped video frames. Compare proportions, wheel centers, glazing, lighting outlines, curves and any model-specific features. Inspect internal evidence and test interactions. Record improvements and regressions against the previous version. Provide observable findings without invented accuracy scores.

- **Sufficient** · Deliver the reviewed HTML and disclose limitations.
- **Needs refinement** · Show the specific difference and proposed fix. Ask before changing anything. Wait for explicit approval for exactly one further build.
- **Blocked** · Explain the missing evidence or tool. Never treat absent evidence as a match.
- **Fifth render** · Complete its comparison and stop. Deliver the best reviewed version and remaining gaps. The first build counts, leaving at most four approved refinements.

Only after the user approves the comparison for round 1, for example, refine the model and run:

~~~sh
python3 scripts/vehicle.py build JOB JOB/vehicle-02.html --approved-after 1
~~~

Keep one job folder and its rounds directory across sessions and agents. The CLI rejects missing comparisons, mismatched approval numbers and a sixth build. The operator must obtain real consent. A local flag cannot authenticate a conversation. See [review procedure](references/review.md).

## Troubleshooting and verification

| Symptom | Action |
| --- | --- |
| Invalid media or timing | Check the video track, orientations and coverage. Reshoot the affected input without padding or looping. |
| Stale fingerprint | Recheck the changed inputs, repeat visual review and reconcile the evidence and geometry. Preserve the render history. |
| Access to a catalog fails | Try other accessible sources, record coverage and follow the fallback rules. |
| Missing tools or blank viewer | Check Python, FFmpeg, ffprobe, browser GPU support and gzip support. Run the [handoff](references/hosts.md) if necessary. |
| A component or interaction is missing | Check evidence IDs, geometry, layer membership and role tags. Do not insert unverified substitutes. |

Maintainers can run these offline checks from the repository root:

~~~sh
python3 -m unittest discover -s tests -v
python3 tests/test_vehicle.py --demo
~~~

The optional demo generates a small synthetic fixture as demo.html. Its geometry, placeholder citations and synthetic media serve only to test the pipeline. It is unrelated to the fidelity of a real reconstruction. Inspect the final HTML for private notes, source URLs and asset rights before sharing it. The skill never publishes the viewer automatically.
