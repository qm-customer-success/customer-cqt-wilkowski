# TOF Rearrangement Debugging Log, 16–26 Oct 2026

Oct 30, 2026 · @Nandan Patel

## Summary

AOD rearrangement in the full TOF sequence now fills the target and empties the rest of the array. On 25 Oct the best shots filled 25 of 25 sites (5×5) and 36 of 36 (6×6). The sort now runs a Y pass, a row pass and an eject step, and can repeat over several imaging rounds. On 23 Oct at 18:55 it kept only 23% of the atoms it touched.

Two bugs caused almost all of the early loss on 23 Oct, and both are fixed:

- **Frame mismatch.** The sort read the camera occupancy as if the AOD rows and columns matched the classifier grid. They don't: the hardware is transposed and flipped in one axis. The sort was grabbing empty traps and sweeping through full ones.
- **Chirp overshoot.** `TofExperiment` had no chirp latency calibration, so every move ran about 34% too long and dropped the atom one site past its target.

From 24 to 26 Oct the work moved from fixing moves to filling better. That brought an OPX–ARTIQ deadlock, Y tones that ran one after another on a shared core, and a broken MOT TOF kernel. Loading is still lower and less stable in the full sequence than in standalone ARTIQ runs; that one is open.

## All issues at a glance

Newest first. Numbers refer to the detailed entries under Bugs and fixes.

| Date | Issue | Fix | Status |
| --- | --- | --- | --- |
| 26 Oct | Full sequence saw no atoms at PGC 318.7 MHz, though standalone runs looked good (#19) | Not fixed. Full sequence loads 45–60 atoms at 316.7 MHz | Open |
| 26 Oct | One full-sequence run overlapped a standalone 1000-shot ARTIQ run, so triggers were out of sync (#19) | Make sure no standalone run is queued before starting | Procedure |
| 26 Oct | MOT `tof` sequence ended in under 1 s without running (#18) | Restored `t = 0.0` in the kernel, lost in revert 5eafa9f | Fixed |
| 26 Oct | Camera on another PC: WinError 10060, missing Ximea driver here (#17) | Added `tof_run.py --no-camera`: this PC only fires the trigger | Workaround |
| 26 Oct | Only one sorting round per shot (#16) | Multi-round sort: one round per extra image in `tof_list` | Done, untested with atoms |
| 25 Oct | 26 surplus atoms per shot left outside the target (#14) | Windowed row pass plus eject step | Done |
| 25 Oct | Eject doubled the QUA program to 3,105 lines (#15) | Moved sides and rounds into a QUA loop: 1,770 lines | Done |
| 25 Oct | Y pass slow (1.4 ms per tone) and filled only 0.34 (#13) | Each Y tone given its own OPX core | Fixed |
| 25 Oct | Row-by-row sort capped at 0.84 fill (#12) | Added a Y pass that fills target lines from other lines | Done |
| 25 Oct | Frequency lists not evenly spaced after manual edits (#5) | Respaced: 672 kHz (X) and 675 kHz (Y) | Fixed |
| 24 Oct | Loading lower in full sequence than standalone (#11) | Explained mostly by analysis differences | Partly explained |
| 24 Oct | 200 ms dead time between shots (#10) | `SHOT_GAP_CYCLES` cut to 10 ms | Done |
| 24 Oct | OPX `DEADLINE_EXCEEDED`: OPX and ARTIQ waiting for each other (#9) | Keep `num_shots` in sync, clear the ARTIQ queue | Procedure |
| 23 Oct | Chirp overshoot of about one site (#4) | Added latency calibration, auto-corrected to 96/97 cycles | Fixed |
| 23 Oct | Sort read the camera grid in the wrong frame (#2) | `get_current_row_aod()`: AOD (r, c) is camera (c, 10 − r) | Fixed |
| 23 Oct | Sort lost about 70% of the atoms it touched (#1) | Caused by #2 and #4 | Fixed |
| 23 Oct | Stale X/Y frequency offsets (#3) | Set to 0 | Fixed |
| 23 Oct | Row and column tones shared one amplitude in the multitone config (#6) | Separate row and column amplitudes | Fixed |
| 16 Oct | `03a` sorting program crashed the QOP compiler (`StatusCode.INTERNAL`) (#8) | Cluster gateway needed a reset; cause not confirmed | Unresolved |

## How the TOF rearrangement sequence works

One run is 10 shots. In each shot the OPX images the array, sorts it with the AOD, and images it again. The code lives in four places:

| File | What it holds |
| --- | --- |
| `final_tof_sequence.py` | Host script: builds and deploys the program, starts ARTIQ, saves data and plots |
| `app/modules/tof_experiment.py` | Contract only: one QUA module with entry point `run()` that uses `Observe` |
| `app/impl/tof_experiment.py` | The QUA code: shot loop, `sort_rows()`, single-move tests, sort plan |
| `configuration/DATA_CONFIG_CQT.json` | Target array and tweezer frequencies (`tweezer_column_location` drives X, `tweezer_row_location` drives Y) |

One shot, step by step (steps 1–7 run on the OPX in `TofExperiment.run()`, step 8 on the PC in `final_tof_sequence.py`):

1. **Go pulse:** OPX triggers ARTIQ: MOT load, PGC, TOF.
2. **Image 1:** ARTIQ trigger 1, camera exposes.
3. **Classify:** Observe on the OPC finds the occupancy, in camera frame.
4. **Sort (AOD):** Y pass, then row pass, eject surplus atoms.
5. **Image 2:** ARTIQ trigger 2, shot done.
6. **Classify again:** after-sort occupancy, streamed to the host.
7. **Shot gap:** 10 ms, then step 1 (10 shots per run).
8. **After the run:** plots, saves `.npy`, latency check.

The camera and the AOD use different frames. AOD position (Y line r, X tone c) appears on camera at classifier site (row c, column 10 − r). The occupancy comes from the camera, so `sort_rows()` converts it when it reads each line, and the target is written in AOD frame.

## Bugs and fixes

Each entry gives the symptom, the evidence that found the cause, and the change. Code changes only added lines; replaced lines were kept as comments.

### 1. The sort lost about 70% of the atoms it touched

**Symptom.** At 18:55, 41 atoms per shot before the sort became 12 after. Only 23% of atoms stayed on their site, and almost none appeared at a target.

**Evidence.** Survival tracked `X_TONE_AMPLITUDE` across the day's runs:

| X tone amplitude (V) | Survival of loaded atoms |
| --- | --- |
| 0.03 | 0.99 to 1.00 |
| 0.04 | 0.63 |
| 0.05 | 0.28 to 0.49 |
| 0.06 to 0.07 | 0.23 to 0.32 |

At 0.03 V the AOD was too weak to pick anything up, so atoms stayed in the static traps. At 0.05 V and above it picked atoms up and dropped them between traps. The amplitude was not the bug: it only showed that strong tones grab atoms. Bugs 2 and 4 explain where the atoms went.

### 2. Frame mismatch between the AOD and the camera

**Symptom.** `sort_rows()` treated classifier row r as the line under Y tone r, and classifier column c as X tone c. The 22 Oct note already said X and Y were transposed, but only the single-move test methods used `TRANSPOSED`. `sort_rows` ignored it.

**Evidence.** For each of 8 possible orientations, we predicted which sites the sort touched and compared survival of touched and untouched atoms. One mapping fit both runs (18:38 and 18:55):

| Mapping, AOD (r, c) to camera | Touched atoms survive | Untouched atoms survive |
| --- | --- | --- |
| identity (r, c), what the code assumed | 0.24 to 0.30 | 0.13 to 0.39 |
| transpose (c, r), the 22 Oct note | 0.13 to 0.19 | 0.60 to 0.63 |
| **transpose + flip Y (c, 10 − r)** | **0.06 to 0.11** | **0.82 to 0.91** |

So X tone index c is classifier row c, and Y tone index r is classifier column 10 − r. The 22 Oct test missed the Y flip because it used line 5, the centre, where 10 − 5 = 5.

**Fix.** A new macro `get_current_row_aod()` in `qua_macros/array_sorting_macros.py` reads the occupancy at classifier index `col * 11 + (10 - row)`. `sort_rows()` in `app/impl/tof_experiment.py` now calls it. The original `get_current_row()` is unchanged, because `sorting_experiment.py` still uses it. The target in `DATA_CONFIG_CQT.json` is now in AOD frame, and on camera it appears as `np.rot90(target, -1)`.

**Check.** After the fix, atoms the sort should not touch survived at 0.90 to 0.99 on every run, as well as in a no-sort run.

### 3. Stale frequency offsets

`X_FREQ_OFFSET = -270 kHz` and `Y_FREQ_OFFSET = -170 kHz` were measured on 22 Oct against the old grid (X 65.95 to 72.81 MHz in 710 kHz steps, Y 67.05 to 73.84 MHz in 700 kHz steps). The grid was re-tuned on camera on 23 Oct (X 68.80 to 75.51 MHz in 671 kHz steps, Y 71.47 to 78.19 MHz in 672 kHz steps). The old offsets no longer applied, so both were set to 0. `sort_rows` never used them anyway.

### 4. Chirp overshoot of about one site

**Symptom.** After the frame fix, the pickup was right but atoms arrived one site too far, in the direction of travel. With single-tone moves to X = 3, moves from X = 0 or 1 landed at X = 4, moves from X = 4 to 7 landed at X = 2, and +1 moves were lost between traps.

**Cause.** The amplitude calibration CSVs had no `computation_latency_cc_TofExperiment` row, so the loader fell back to `MIN_WAIT = 4` clock cycles. Each 1 µs chirp segment was played for 246 cycles, but the real processing gap between segments is about 90 cycles. With `continue_chirp=True` the frequency keeps sweeping during the gap, so each segment really lasted about 336 cycles instead of 250. That is a 34% longer sweep, which matches the observed overshoot.

**Fix.**

- Added `computation_latency_cc_TofExperiment` to `configuration/x_amplitude_calibration_coefs.csv` (90) and `y_amplitude_calibration_coefs.csv` (91), copied from `SortingExperiment`, which uses the same chirp macro.
- `final_tof_sequence.py` now runs `check_tweezer_computation_latency` after every sort run. It reads the chirp timestamps and writes the corrected value back. After the first run it corrected the latency to **96 / 97** cycles, and the next run left it unchanged.

### 5. Non-uniform row frequency list

The 18:55 run used a `tweezer_row_location` with nine 679 kHz steps and a final 609 kHz step, because the last value was 78.19 MHz instead of 78.26 MHz. The list was re-entered with uniform 672 kHz steps.

### 6. Row and column tones shared one amplitude

In `20260729_opx_opnic_deployment/configuration.py`, every row and column waveform used `chirp_pulse_amplitude`. With 6 column tones and 1 row tone on separate ports, the single row tone could not be raised without pushing the column port past its 0.49 V limit. Added `row_pulse_amplitude` and `col_pulse_amplitude`, with their own constant and ramp waveforms. Both default to `chirp_pulse_amplitude`, so nothing changes until they are edited.

### 7. No picture of the sort's effect

`final_tof_sequence.py` now saves `loading_before_after.png` in each run folder. It shows the loading probability per site before and after the sort, in camera orientation, with the target outlined in red. It also prints the expected target in camera frame.

### 8. QOP compiler crash on the 03a sorting program (16 Oct)

**Symptom.** `03a_end_to_end_sorting.py` failed after 103 s with `Encountered connection error from QOP ... StatusCode.INTERNAL`, raised during `compile`, before anything ran. `--trigger_mode 3` only removed the client timeout, so it looked like a long hang.

**What we found.** Right after the failure, the cluster gateway refused every request (`Gateway health is not good enough to answer`) for at least 5 minutes, so the planned compile-only tests could not run. The prime suspect was two digital-only trigger elements sharing an analog tweezer's core (`"core": y_tweezer_elements[0]`).

**Status.** The cluster needed a reset. The cause was never confirmed.

### 9. OPX `DEADLINE_EXCEEDED`: OPX and ARTIQ deadlocked (24 Oct)

**Symptom.** `quarc.run` failed with `StatusCode.DEADLINE_EXCEEDED` after the 162 s budget (10 × 4.2 s + 120 s).

**Cause.** ARTIQ RID 541 was submitted with `wait_for_opx: True` but `num_shots: 1000`, left over from a standalone run. The OPX stopped after its 10 shots while ARTIQ kept waiting. RID 542 then timed out after exactly 30 s (`trigger_timeout`), and the OPX waited for a trigger that never came.

**Fix.** Procedure: the OPX reads `num_shots` when `final_tof_sequence.py` imports `TofExperiment`, and ARTIQ reads it again at submit. Don't edit the yaml while a run starts, and clear any queued ARTIQ run first.

### 10. 200 ms dead time between shots (24 Oct)

`SHOT_GAP_CYCLES` added 200 ms between shots, originally to give the host time to pull frames. Within a shot, frames 260 ms apart were already pulled fine, so the gap was not needed. It was set to 10 ms in `final_tof_sequence.py`. Runs at 16:00–16:04 on 24 Oct, including 100 shots, completed with no missed triggers.

### 11. Lower loading in the full sequence than standalone (24 Oct)

The same frames give different numbers depending on how loading is measured:

| Measurement on the same 80 full-sequence shots | Loading |
| --- | --- |
| Observe classifier, all 121 sites (what the full sequence reports) | 0.42 |
| 5×5 ROI photon-count threshold, all sites | 0.49 |
| Only sites with loading ≥ 0.45 (the standalone quality filter) | 0.58 |

- The standalone analysis drops sites below 0.45 loading, SNR < 10 or fidelity < 0.99 (`cqt-naa/experiments/tof_tweezer/config.py`).
- Observe called 8% of site-frames empty that were bright in the ROI.
- Camera columns 0–2 genuinely load less (0.07–0.19) and give dimmer atoms.
- Shot 0 of each run loaded about 0.05 less than later shots.
- Observe exposes for 50 ms (`exposure_us`, edge trigger) while ARTIQ held the trigger for 80 ms at the time.

### 12. Row-by-row sort capped at 0.84 fill (25 Oct)

The row pass took 15 ms of a 1,345 ms shot and reached its ceiling (measured 0.83–0.88, ceiling 0.84–0.88). A target line can only fill from atoms in that same line, while about 47 atoms per shot were loaded for 25 targets. **Fix:** `sort_columns_y()` runs first. For each X column, one X tone holds the column while up to 5 Y tones move atoms, in order, onto the target lines, and the occupancy array is updated for the row pass. Simulated fill for 5×5 rose from 0.84 to 0.99. All 2,048 column patterns were checked: no crossing, no double occupancy.

### 13. Y tones played one after another (25 Oct)

**Symptom.** The first Y-pass runs filled only 0.34 against 0.98 predicted, and the Y pass took exactly 1.40 ms per Y tone, one chirp per tone.

**Cause.** In `OPX_CQT.py` every Y element was given `core = y_tweezer_elements[0]`, harmless with one Y tone. With five, they shared a core and ran in series, so the X tone held each column for the first chirp only.

**Fix.** Each Y tone gets its own core. The Y pass then took 1.4 ms per column, and target fill went from 0.51 to 0.93. Frame 2 matched the predicted occupancy on 98% of sites.

### 14. Surplus atoms outside the target (25 Oct)

About 26 atoms per shot stayed outside the target: 13 left by the Y pass, 14 by the row pass. The algorithm never removed atoms. **Fix:**

- `sort_rows_windowed()` chooses which atoms fill the target so every leftover ends outside the block.
- `eject_surplus()` carries every non-target atom past the array edge (`EJECT_SITES = 2`) and releases it there.

Both are switched by `DO_EJECT`. All line patterns were checked. With ideal moves, frame 2 equals a 5×5 target exactly in 93% of shots.

### 15. QUA program size and syntax (25 Oct)

- Writing out the eject's 2 sides × 2 rounds inlined the chirp macro 24 times (3,105 QUA lines). Running them as a QUA loop brought it to 1,770 lines.
- QUA has no `!=`: the first render failed until it was written as `~(a == b)`.

### 16. Multiple sorting rounds per shot (26 Oct)

Each extra entry in `tof_list` (in `tof_tweezer_sequence.yaml`) now adds one round: image, classify, sort.

- ARTIQ sends the image-ready trigger after every image but the last.
- `TofExperiment.SORT_ROUNDS` is read from the same list.
- Surplus atoms stay as a reservoir until the last round, then are ejected.

With one round, the original shot code runs unchanged.

### 17. Running the MOT TOF with the camera on another PC (26 Oct)

- The Ximea camera is on another PC. From there, the ARTIQ master here timed out (WinError 10060); this PC's firewall (`ufw`) is active.
- Running here failed on `libm3api.so.2`: the Ximea driver is not installed, and the camera is not connected to this PC.
- **Workaround:** `tof_run.py --no-camera`. This PC only runs the sequence, its `ttl_cam` pulses trigger the camera armed on the other PC, and frames stay there.

### 18. MOT `tof` sequence ended at once without running (26 Oct)

RID 576 started and finished within a second. Revert commit `5eafa9f` (6 Oct) had replaced `t = 0.0` in `_one_shot()` with a call to a TTL never created in `build()`, so the kernel could not compile. `t = 0.0` was restored and the stray line kept as a comment. The repo's dry tests fail for unrelated, older reasons.

### 19. Empty frames at PGC 318.7 MHz (26 Oct)

Full-sequence runs at 13:53 and 14:01 (PGC 318.7 MHz, amplitude 0.6 and 0.9) saw 0.3 atoms per image, with genuinely dark frames. At 316.7 MHz from 18:07, the same sequence loaded 45–60 atoms in five runs, but 8–35 in three others. A warm-up of the tweezer trap was ruled out: the 10:11 run, after 15 hours off, loaded 62 atoms on its first shot. The 13:44 run is invalid: it overlapped standalone RID 630 (`wait_for_opx: False`), so its triggers were out of sync. **Open:** see below.

## Results

With both fixes in, every move in the last run landed on its target and no atoms were lost. All runs have 10 shots; times are when each run finished.

| Run (23 Oct) | Code state | X tones | Atoms per shot, before → after | Moves arriving at target |
| --- | --- | --- | --- | --- |
| 20:27:45 | frame fix + latency 96 / 97 cc | 1 | 53.7 → 53.5 | **19 of 19 (100%)** |
| 20:25:22 | frame fix + latency 90 / 91 cc | 1 | 50.7 → 50.1 | 24 of 31 (77%) |
| 20:22:01 | frame fix, latency 4 cc | 1 | 44.9 → 41.7 | 0 of 32 (overshot off the array) |
| 18:55:21 | before both fixes | 5 | 41.1 → 12.2 | almost none (23% of atoms kept) |

In the 20:27:45 run, the first target site of every line went from 62% filled to 100%. The full 5×5 target stayed at 58% filled, because one X tone allows only one move per line.

These numbers come from 19 to 32 moves per run with a single tone. The result is clear but the sample is small.

### Results after the Y pass and eject (25 Oct)

The Y pass took target fill from about 0.85 to 0.93–0.98. The best 100-shot run filled the 5×5 completely in 61 shots. Fill is the fraction of target sites holding an atom, averaged over shots.

| Run (25 Oct) | Sort | Target | Fill before → after | Fully filled shots | Atoms outside target after |
| --- | --- | --- | --- | --- | --- |
| 18:11:05 | Y pass + rows | 6×6 | 0.54 → 0.96 | 3 of 10 | 16.7 |
| 18:05:03 | Y pass + rows | 5×5 | 0.55 → **0.98** | **61 of 100** | 24.6 |
| 17:48:39 | Y pass (cores fixed) + rows | 5×5 | 0.51 → 0.93 | 3 of 10 | 26.0 |
| 17:21–17:27 (3 runs) | rows only | 5×5 | 0.43–0.49 → 0.83–0.88 | – | – |

The runs above still left 17–26 atoms outside the target. The eject step (#14) was added after them and has not yet been measured with good loading. Each run folder now holds `best_shot.png`: the best shot's raw before and after frames, with the target outlined in red.

Simulated limits with today's loading (about 48 atoms per shot) and perfect moves:

| Target | Sites | Fill | Shots matching the target exactly |
| --- | --- | --- | --- |
| 5×5 | 25 | 0.99 | 93% |
| 6×6 | 36 | 0.96 | 34% |
| 7×7 | 49 | 0.85 | 2% |

7×7 is limited by atom number: only 45% of shots load 49 or more atoms.

## Open issues and next steps

- [x] Set `X_TWEEZERS` to the target width (5, 6 and 7 used on 25 Oct), with per-tone amplitude kept so the port sum stays under 0.49 V.
- [ ] Settle PGC for the full sequence: run 318.7 MHz / 0.6 between two 316.7 MHz / 0.9 runs. If it is still dark between two good runs, the setting really behaves differently with the OPX trigger (#19).
- [ ] Measure standalone loading with the same Observe classifier, for example the full sequence with `DO_SORT = False` and a 1 ms shot gap, so both modes are compared like for like (#11).
- [ ] Find what makes loading drop between identical runs (18:23 on 26 Oct: 8 atoms against about 55 either side).
- [ ] Test the eject step with good loading: frame 2 should show only the target. Confirm the AOD and amplifier are fine at the eject frequencies (64.79–79.57 MHz for 5 tones, up to 63.44–80.92 MHz for 7).
- [ ] First multi-round run with atoms. Check the per-image fill printout and whether a second round beats the cost of one more image.
- [ ] Confirm the camera orientation directly: X index 0 with Y index 0 should light camera row 0, column 10.
- [ ] Collision case in the original `assign_tweezers_to_atoms` (still used when `DO_EJECT = False`): an extra atom left on a target collides with the atom moved there.
- [ ] Confirm `y pass done` / `row pass done` appear in the OPX timing printout of new runs; several 25 Oct runs did not log them.
- [ ] Allow the camera PC through this PC's firewall (`sudo ufw allow from <camera-PC-IP> to any port 3250:3251 proto tcp`) if `tof_run.py` should run there (#17).
- [ ] Update the stale ARTIQ dry tests (`test_tof_sequence_dry.py`, `test_sequence_imports.py`) to the current parameters (#18).
- [ ] Optional: a line-balancing Y pass, which would raise exact 6×6 shots from 34% to about 71% (simulated).
