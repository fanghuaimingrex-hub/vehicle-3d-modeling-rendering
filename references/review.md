# Compare, ask, then refine

Count every successful vehicle HTML build, including draft exports. Opening a saved file, taking comparison screenshots or changing the viewing angle does not create another render. A failed validation that produces no HTML consumes no round. Keep the same job folder, inputs, reports and versioned files across sessions. Recover missing history before resuming. With an instruction-only host, retain the same numbered record and limit even if the CLI cannot run.

## Mandatory check after every render

1. Open the new HTML offline. In Exterior, press 1, 2, 3 and 4 for the front, rear, vehicle left and vehicle right. Compare each with its corresponding original still, side by side locally at a common scale. Use wheel centers, tire contacts and the roof line for alignment. Keep aspect ratio fixed. Check body outline, track and wheelbase proportions, overhangs, glazing, door gaps, lights, grille and wheels. Note which differences may result from perspective or occlusion.
2. Use keys 5 and 6 plus free orbit. Compare at least two intermediate views with the walkaround. Cite actual video timestamps. Check curvature, wheel arches, pillars, mirrors and depth. Inspect the prior round at the same views if available. State what improved, what regressed and what remains uncertain.
3. Review interior and structural geometry against opened diagrams, distinguishing direct matches from substitutes. Run the [acceptance checks](contract.md#acceptance). Do not infer hidden fidelity from an exterior match. Use observable differences and normalized measurements when available. Never invent a realism percentage.
4. Save comparison.json next to that round's build.json. Copy htmlSha256 from build.json. Include nonempty strings front, rear, left, right, orbit, internals and interaction with actual findings. Set verdict to one of the values below. Run the report command and give the user a concise localized comparison, the current HTML and the round count. Include side-by-side images where the host supports private local previews.
   - **sufficient** when the characteristic shapes agree, no material correctable discrepancy remains and interaction checks pass. Deliver and stop.
   - **refine** when there is an observable, correctable issue. Include difference and nextStep strings describing the mismatch, its evidence and the targeted change.
   - **blocked** when missing evidence, viewing capability or required tools prevent evaluation or responsible improvement. Record difference and nextStep. Explain what is missing. Never claim a pass. If the missing evidence becomes available, complete the review on the same saved render first.

~~~sh
python3 scripts/vehicle.py report JOB
~~~

## One approval per additional render

When verdict is refine and the current round is below five, ask a concrete question in the user's language. For example:

> Round 2 of 5. The left rear arch sits too high relative to the wheel center in the left photo and the video at 00:09. I can lower the arch and keep the verified wheelbase. Would you like me to render round 3 of 5?

Use the actual findings. Wait. Silence, a prior approval, generic encouragement before the comparison, and an automatic loop never authorize the next round. If declined, deliver the best reviewed version and stop. If approved, change only the documented issues, preserve verified features and run one build. The flag is the number just reviewed, never the upcoming number. For instance, only after approval following round 2:

~~~sh
python3 scripts/vehicle.py build JOB JOB/vehicle-03.html --approved-after 2
~~~

Compare the new result again. **After round 5**, complete and report the comparison, select the best reviewed HTML with reasons, list remaining mismatches and stop. Do not offer another render. Keep all prior versions private and recoverable.
