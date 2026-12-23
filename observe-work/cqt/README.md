# CQT experiments

CQT's experiments on top of the shared code in `observe-work/` (`shared.py`, `qua_macros/`, `amplitude_*.py`). They use the same environment as the examples; set it up as in `../README.md`.

Run everything from `observe-work/`. Each script selects CQT's hardware itself (`CURRENT_ENV = "CQT"`), so no `.env` is needed. For shared scripts such as `amplitude_calibration.py`, set it on the command line.

```bash
uv run python cqt/final_tof_sequence.py
CURRENT_ENV=CQT uv run python amplitude_validation.py
```

| Path | Role |
| --- | --- |
| `final_tof_sequence.py` | Full TOF rearrangement with ARTIQ. `USE_ARTIQ = False` is a bench test without ARTIQ, never for real data |
| `final_tof_sequence_hipars.py` | One HiPARS parallel plan per shot between 2 images: no rounds, rebalance or eject. Tone counts and volts are at the top; `tof_list` needs 2 entries |
| `aod_slm_transfer_test.py` | SLM to AOD pickup scan: AOD frequencies that best overlap the SLM traps |
| `aod_slm_alignment_loop.py`, `aod_phase_search.py` | Repeat that scan to correct every site, or to find X-tone phases |
| `aod_move_test.py` | AOD transport test: load, move, image again |
| `optical_pumping_sequence.py` | Image, optical pumping, image |
| `aod_const_on.py`, `artiq_test_2.py` | Hold constant tones; ARTIQ trigger handshake |
| `modules/`, `impl/`, `qua_macros/` | quarc contracts, their QUA, and CQT-only macros |
| `../configuration/` | `OPX_CQT.py` and the `*_CQT*` files: data config, camera ROI, AOD amplitude CSVs. `configuration_artiq.py` is for `artiq_test_2.py` only |
| `cqt_naa.py` | Path of CQT's `cqt-naa` ARTIQ repository on the lab PC, and the function that starts a sequence from it |
| `analysis/`, `docs/` | Offline analysis scripts, debugging log |

The sequence timing and shot count come from `tof_tweezer_sequence.yaml` in `cqt-naa`, so most scripts only start on the lab PC.
