# observe-work

Host scripts for a tweezer-array experiment: camera capture and atom classification through quarc-observe, and row-by-row sorting on the OPX with frequency-dependent AOD amplitude compensation.

QUA programs live in `app/` and are built with `quarc`. The numbered scripts in `examples/` are the host side: they set `configuration/DATA_CONFIG.json`, deploy a module, and save plots under `data/`.

## Setup

Python 3.11–3.14. Dependencies are in `pyproject.toml`. `quarc-observe` is installed from the wheel in `../observe/wheels`. `quarc` comes from the Quantum Machines index.

```bash
uv sync
```

The Observe C++ handler ships inside the `quarc-observe` wheel. `quarc.toml` pulls it in with `configs = ["quarc_observe", "app"]` (plus `"cqt"` in the CQT repo).

`quarc build` writes generated code into `.quarc/build/`. Do not edit that tree. Implementations under `app/impl/` are written once and then left for you to change.

Scripts select machines with `--opx` and `--opc`. Those names are [quarc targets](https://quarc.quantum-machines.co/latest/reference/cli/quarc-target/). Add each cluster once, then pass the name on the command line. The shared defaults are `--opx opx` and `--opc local`.

```bash
quarc target add opx --kind qm --host <opx-host> --cluster <cluster> --default-for qua
quarc target add local --kind local --default-for python
quarc target list
```

## Layout

| Path | Role |
| --- | --- |
| `examples/` | Numbered host scripts, in the order below, and `interactive_demo.py` |
| `cqt/` | CQT's experiments and hardware configuration (CQT repo only), see `cqt/README.md` |
| `amplitude_*.py` | Measure, fit, and check the AOD compensation polynomials |
| `app/` | Quarc package: module contracts in `modules/`, QUA in `impl/` |
| `configuration/` | OPX config (`opx.py`), `DATA_CONFIG.json`, `TELEDYNE_CONFIG.json`, amplitude CSVs. `CURRENT_ENV` picks the hardware: `QM` (default) or `CQT` |
| `qua_macros/` | Minimal-jerk chirps, row-sorting helpers, external trigger |
| `shared.py` | Capture arguments, frame I/O, classifier calibration, plot helpers |
| `readout_analysis.py` | Detector ADC traces, spectrograms, and the sorting figure |
| `calibration_bundle/` | Classifier bundle and calibration frames (`synthetic_*/`, `01b_*/`). Copied to the Observe host on every deploy |
| `data/` | Per-run figures and debug QUA, one folder per run |

## Script order

Camera scripts take an optional camera name, `mock` (default) or `teledyne`, plus `--opc` and `--opx`. Figures and frames for a run go to `data/YYYYMMDD/HHMMSS_<script>/`. The bundle and its calibration frames live in `calibration_bundle/`, and `DATA_CONFIG.json` records them as paths relative to this directory.

1. `00a_setup_data_config.py` writes the grid, target occupation, and column/row intermediate frequencies into `configuration/DATA_CONFIG.json`.
2. `00b_generate_synthetic_frame.py` builds fake fluorescence images matching that grid when no camera frames are available. `01a_capture_camera_frame.py` grabs real frames.
3. `00c_calibrate_atom_classifier.py` fits the classifier on frames already on disk. `01b_calibrate_atom_classifier_capture_camera_frame.py` captures, then fits. Both record `calibration_bundle_dir` in `DATA_CONFIG.json`.
4. `01c_classify_capture_camera_frame.py` captures one or more frames and classifies them with that bundle.
5. `02a_occupation_transfer.py` runs `ReadoutExperiment`: a camera frame, the QUA readout, then another frame.
6. `03a_end_to_end_sorting_no_planner.py` runs `SortingExperiment`: a frame, row-by-row left compression with minimal-jerk chirps, then a second frame. Loopback readout is on by default. `--trigger_mode` is `0` (start immediately), `1` (wait for an external trigger), or `2` (pulse the digital output wired to that trigger). `03b` to `03f` are variants of it: row-local planner, sorting planner, HiPARS, ejecting excess atoms, and changing the target.

```bash
uv run python examples/00a_setup_data_config.py
uv run python examples/01a_capture_camera_frame.py teledyne --opc opc
uv run python examples/03a_end_to_end_sorting_no_planner.py --opx opx --opc opc
```

## OPX loopback

`configuration/opx.py` wires one OPX1000 controller (`con1`), LF FEM slot 5. The X tweezers and the detector measurement share analog output 1, so a splitter can send that tone to the X AOD and back into analog input 1. Y tweezers leave on analog output 8. With `--trigger_mode 2`, digital output 2 pulses Ext Trig 2.

```mermaid
flowchart LR
  subgraph fem ["OPX1000 con1 · LF FEM slot 5"]
    aoX["AO 1 · X tweezers"]
    aoY["AO 8 · Y tweezers"]
    ai["AI 1 · detector"]
    do["DO 2"]
    ext["Ext Trig 2"]
  end
  split["splitter"]
  aodX["X AOD"]
  aodY["Y AOD"]
  aoX --> split
  split --> aodX
  split --> ai
  aoY --> aodY
  do -.->|trigger mode 2| ext
```

With loopback on, `03a` saves a sorting figure: one spectrogram and max-hold trace per row, plus initial, target, and final occupation. The dotted max-hold curve is the X compensation polynomial, scaled by one affine fit pooled across every occupied tone bin.

## Amplitude compensation

The AOD response is measured per axis, fit to a polynomial, and played back inside the chirp so the tone amplitude stays flat.

```bash
uv run python amplitude_acquisition.py x   # or y
uv run python amplitude_calibration.py x   # re-fit an existing CSV
uv run python amplitude_validation.py
```

`amplitude_acquisition.py` sweeps one tweezer across the band, writes `configuration/{axis}_amplitude_data.csv`, and calls the fit. Coefficients land in `configuration/{axis}_amplitude_calibration_coefs.csv` (`center`, `coefs`, and a `computation_latency_cc_<script>` row). The latency row is the processor gap for that script; a missing row uses 4 clock cycles.

`amplitude_validation.py` evaluates both polynomials on the configured X intermediate-frequency span and checks that the multiplier stays in `[0, 2]`. Y is evaluated on that same span because a single Y tweezer would otherwise collapse the check to one tone.
