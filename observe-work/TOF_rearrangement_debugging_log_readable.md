# TOF Rearrangement: What Went Wrong and How We Fixed It

*16–26 Oct 2026 · Nandan Patel*

---

## In short

- **Where we started (23 Oct):** the sort lost about 70% of the atoms it moved.
- **Where we are (25 Oct):** the sort fills the target almost completely.
  - 5×5 target: 98% of sites filled, and 61 of 100 shots were perfect.
  - 6×6 target: 96% of sites filled.
- **What fixed it:**
  - Two bugs caused almost all of the loss: the **frame mismatch** and the **chirp overshoot**.
  - Two new steps raised the fill: the **Y pass** and **eject**.
- **Still open:** loading is lower, and varies more, in the full sequence than in standalone ARTIQ runs.

---

## Words used below

| Term | Meaning |
| --- | --- |
| **Fill** | Fraction of target sites that hold an atom after the sort. |
| **AOD frame / camera frame** | The AOD and the camera number rows and columns differently. AOD (r, c) is camera (c, 10 − r). |
| **Y pass** | Moves atoms vertically between lines, before the normal row-by-row sort. |
| **Eject** | Carries leftover atoms off the edge of the array, so only the target stays loaded. |
| **Round** | One "image → classify → sort" cycle. A shot can now run several rounds. |

---

## Part 1: Why the sort was losing atoms

### 1. Frame mismatch (the main bug)

- **Problem:** The sort read the camera picture as if its rows and columns were the AOD's rows and columns. They aren't, so it grabbed empty traps and swept through full ones.
- **How we found it:**
  - We tested all 8 possible rotations and flips against the data.
  - Only one fitted both runs: **AOD (r, c) = camera (c, 10 − r)**, a transpose plus a Y flip.
  - An earlier test missed the flip because it used the centre line, where 10 − 5 = 5.
- **Fix:**
  - New macro `get_current_row_aod()`, which `sort_rows()` now uses.
  - The target array is now written in AOD frame. On camera it appears as `np.rot90(target, -1)`.
- **Result:** Atoms the sort should leave alone now survive 90–99% of the time.

### 2. Chirp overshoot (atoms landed one site too far)

- **Problem:** Atoms were picked up correctly but dropped one site past their target.
- **Cause:**
  - There was no latency calibration for `TofExperiment`, so the code assumed 4 clock cycles between chirp segments. The real gap is about 90.
  - The frequency keeps sweeping during that gap, so every move ran **34% too long**.
- **Fix:**
  - Added the `computation_latency_cc_TofExperiment` row to both calibration CSVs.
  - `final_tof_sequence.py` now re-checks the latency after every run. It settled at **96 / 97 cycles**.
- **Result:** 19 of 19 moves landed on target in the next run.

### 3. Tone amplitude (a symptom, not a cause)

- Weak X tones (0.03 V) picked nothing up, so atoms stayed put.
- Strong tones (≥ 0.05 V) picked atoms up and then lost them. Bugs 1 and 2 explain where they went.

### 4. Small configuration fixes

- **Stale frequency offsets:** `X_FREQ_OFFSET` and `Y_FREQ_OFFSET` were measured on the old grid. Both are now set to 0.
- **Uneven frequency lists:** the row list had one short step. Both lists are now evenly spaced: 672 kHz steps for X and 675 kHz for Y.
- **Shared amplitude:** in the multitone `configuration.py`, row and column tones used one amplitude. Each now has its own (`row_pulse_amplitude`, `col_pulse_amplitude`).

---

## Part 2: Making the fill better

### 5. Row-by-row sorting hit a ceiling of about 84%

- **Problem:** A target line could only be filled from atoms already in that line.
- **Fix:** Added a **Y pass** (`sort_columns_y()`). It moves atoms between lines first, then the row pass runs.
- **Check:** A simulation of all 2,048 possible column patterns found no crossings and no double occupancy.

### 6. The Y pass first did almost nothing (34% fill)

- **Problem:** All Y tones were assigned to one OPX core, so they played **one after another** instead of together.
- **Fix:** Each Y tone now has its own core in `OPX_CQT.py`.
- **Result:** Fill rose from 51% to 93%. Frame 2 matched the prediction on 98% of sites.

### 7. Leftover atoms outside the target

- **Problem:** About 26 extra atoms per shot stayed outside the target.
- **Fix:**
  - `sort_rows_windowed()` chooses which atoms fill the target, so the leftovers end up outside it.
  - `eject_surplus()` carries the leftovers 2 sites past the edge and releases them there.
  - Both are turned on with `DO_EJECT = True`.
- **Status:** Works in simulation (93% of 5×5 shots come out exact). **Not yet tested with good loading.**

### 8. QUA program too long, and a syntax error

- The eject made the program 3,105 lines long. Running it as a QUA loop cut it to 1,770.
- QUA has no `!=` operator. Write `~(a == b)` instead.

### 9. Multiple sorting rounds

- Each extra image in `tof_list` (in `tof_tweezer_sequence.yaml`) adds one sorting round.
- Leftover atoms are kept as a reservoir until the last round, then ejected.
- **Status:** Built, but **not yet run with atoms.**

### 10. New plots

Each run folder now contains:

- `loading_before_after.png`: average loading per site before and after the sort, with the target outlined.
- `best_shot.png`: raw frames from the best-filled shot, with the target outlined in red.

---

## Part 3: Run and setup problems

| Problem | Cause | Fix |
| --- | --- | --- |
| OPX `DEADLINE_EXCEEDED` (24 Oct) | ARTIQ was set to 1000 shots and the OPX to 10, so each waited for the other. | Keep `num_shots` matched, and clear the ARTIQ queue before a run. |
| 200 ms dead time between shots | `SHOT_GAP_CYCLES` was larger than needed. | Cut to 10 ms. A 100-shot run had no missed triggers. |
| QOP compiler crash on `03a` (16 Oct) | Unknown. The cluster gateway went unhealthy. | The cluster was reset. **Cause not confirmed.** |
| MOT `tof` run finished instantly (26 Oct) | An old revert had deleted `t = 0.0`, so the kernel didn't compile. | Restored the line. |
| Camera on another PC | That PC timed out on this PC's firewall, and the Ximea driver isn't installed here. | Use `tof_run.py --no-camera`: this PC only sends the trigger. |
| One run with out-of-sync triggers (26 Oct) | A standalone ARTIQ run was still in the queue. | Check that the queue is empty before starting. |

---

## Part 4: Loading is worse in the full sequence (open)

**What we know:**

- Part of the gap comes from how loading is measured, not from the atoms:

  | Same 80 shots, measured with… | Loading |
  | --- | --- |
  | Observe classifier, all sites (full-sequence number) | 0.42 |
  | Photon-count threshold, all sites | 0.49 |
  | Only the good sites (standalone filter) | 0.58 |

- Camera columns 0–2 load poorly in both modes.
- The first shot of each run loads slightly less than later shots.
- On 26 Oct, PGC at **318.7 MHz** gave empty frames in the full sequence, while **316.7 MHz** gave 45–60 atoms.
- Some identical runs still drop sharply. At 18:23 on 26 Oct, one run loaded 8 atoms while the runs either side loaded about 55.

**Not the cause:** trap warm-up. The first shot after 15 hours off loaded 62 atoms.

---

## Results so far

| Date | Setup | Target | Fill before → after | Perfect shots |
| --- | --- | --- | --- | --- |
| 23 Oct 18:55 | before the fixes | 5×5 | most atoms lost | – |
| 23 Oct 20:27 | frame and latency fixed, 1 tone | 5×5 | 19/19 moves on target | – |
| 25 Oct 17:21–17:27 | row pass only | 5×5 | 0.43–0.49 → 0.83–0.88 | – |
| 25 Oct 17:48 | + Y pass | 5×5 | 0.51 → 0.93 | 3 / 10 |
| **25 Oct 18:05** | **+ Y pass** | **5×5** | **0.55 → 0.98** | **61 / 100** |
| 25 Oct 18:11 | + Y pass | 6×6 | 0.54 → 0.96 | 3 / 10 |

**Best possible with current loading (simulated, about 48 atoms per shot):**

| Target | Fill | Shots that come out exact |
| --- | --- | --- |
| 5×5 | 0.99 | 93% |
| 6×6 | 0.96 | 34% |
| 7×7 | 0.85 | 2% (not enough atoms) |

---

## Next steps

1. **PGC:** run 318.7 MHz between two 316.7 MHz runs. This tells us whether it is really dark with the OPX trigger.
2. **Fair loading comparison:** measure standalone loading with the same Observe classifier, for example with `DO_SORT = False`.
3. **Loading drops:** find out why identical runs sometimes load far fewer atoms.
4. **Eject:** test it with good loading. Frame 2 should show only the target.
5. **Multi-round:** first run with atoms. Does a second round beat the cost of one more image?
6. **Camera orientation:** confirm directly that X 0, Y 0 lights camera row 0, column 10.
7. **Housekeeping:**
   - Open the firewall to the camera PC.
   - Update the stale ARTIQ dry tests.
   - Check that the `y pass done` and `row pass done` timing logs appear in new runs.

---

## Quick reference: where to change things

| To change… | Edit |
| --- | --- |
| Target array, tweezer frequencies | `configuration/DATA_CONFIG_CQT.json` (AOD frame) |
| Number of X/Y tones, tone amplitudes | `configuration/OPX_CQT.py` |
| Turn the Y pass or eject on or off | `DO_Y_PASS`, `DO_EJECT`, `EJECT_SITES` in `app/impl/tof_experiment.py` |
| Number of sorting rounds | Number of entries in `tof_list` in `tof_tweezer_sequence.yaml` |
| Gap between shots | `TofExperiment.SHOT_GAP_CYCLES` in `final_tof_sequence.py` |
| Run the sequence | `python final_tof_sequence.py` |

**Rule to remember:** the tones on one port times their amplitude must stay under **0.49 V**.
