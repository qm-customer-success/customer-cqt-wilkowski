# %%
#! %load_ext autoreload
#! %autoreload 2
"""End-to-end row-by-row atom sorting: minimal-jerk chirps + camera frames before/after.

Everything in `20260915_amp_mod_sorting/04_arb_tone_MJ_row_sort.py` (row-by-row
left-compression sort via `play_minimal_jerk_chirp`, detector-ADC loopback, sorting
spectrograms, computation-latency check) now runs as the `SortingExperiment` quarc module
(`app/impl/sorting_experiment.py`), plus a camera frame captured before and after the sort --
the same way `02a_occupation_transfer.py` brackets `ReadoutExperiment` with two frames.
"""

import argparse
import sys

import numpy as np
import quarc
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig, ThresholdConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (
    CURRENT_DIR,
    DataConfig,
    calibration_patch_size,
    camera_config,
    capture_frames_async,
    classify_frames,
    default_output_dir,
    fetch_job_result,
    parse_capture_args,
    plot_sorting_camera_frames,
    print_frame_timing,
    print_qua_timing,
)


def _sorting_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--loopback_readout",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="acquire the multitone signal by loopback to the input",
    )
    parser.add_argument(
        "--trigger_mode",
        type=int,
        choices=(0, 1, 2),
        default=0,
        help="0: start immediately. 1: block on Ext Trig. 2: pulse the digital output cabled to Ext Trig.",
    )


args = parse_capture_args(__doc__, default_output_dir(__file__), configure=_sorting_args)

root = CURRENT_DIR
args.output_dir.mkdir(parents=True, exist_ok=True)

# `quarc.build` only lowers contracts already registered, and `app.impl.*` imports the
# `generated.*` it writes, so register `app`, build, then import the implementation.
quarc.discover("app")
quarc.build(root)
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / ".quarc" / "build"))

from app.impl.sorting_experiment import SortingExperiment

SortingExperiment.CHECK_READOUT_WITH_LOOPBACK = args.loopback_readout
SortingExperiment.TRIGGER_MODE = args.trigger_mode
SortingExperiment.ATOM_TARGET_LOCATION = DataConfig["atom_target_location"]
SortingExperiment.TWEEZER_COLUMN_LOCATION = DataConfig["tweezer_column_location"]
SortingExperiment.TWEEZER_ROW_LOCATION = DataConfig["tweezer_row_location"]

assert len(DataConfig["tweezer_column_location"]) == DataConfig["grid_cols"]
assert len(DataConfig["tweezer_row_location"]) == DataConfig["grid_rows"]
assert np.shape(DataConfig["atom_target_location"]) == (DataConfig["grid_cols"], DataConfig["grid_rows"])

from amplitude_calibration import check_tweezer_computation_latency
from configuration import all_tweezer_elements, segment_length, x_tweezer_max_amplitude
from qua_macros.array_sorting_macros import print_2d, python_row_compression_final
from readout_analysis import (
    DEFAULT_TIME_SCALE,
    adc_traces_to_volts,
    if_axis_limits,
    plot_atom_sorting_results,
    save_atom_sorting_plot_data,
)

# Target and tweezer frequencies are the DataConfig values the QUA program is built from.
# The initial occupation is the camera capture, so it is only known after the job.
plan = SortingExperiment.build_sort_plan()
x_amp_calibration, y_amp_calibration = SortingExperiment.load_amp_calibration()

print("Atom target matrix:")
print_2d(plan.atom_target_list)

# classifier_cfg = ThresholdConfig(calibration_dir=DataConfig["calibration_bundle_dir"])
patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)
observe = quarc.module(
    Observe,
    target=args.opc,
    transport={
        ObserveInterface: quarc.Transport.OPNIC,
        FrameTransferInterface: quarc.Transport.GRPC,
    },
    config=ObserveModuleConfig(
        camera_config=camera_config(args.camera),
        classifier_config=classifier_cfg,
        planner_config=ConditionalLoadConfig(),
        enable_latency_tracking=True,
        capture_last_frame=True,
    ),
)
experiment = quarc.module(SortingExperiment, observe=observe, target=args.opx)

fig_dir = args.output_dir
print(f"Saving collection to {fig_dir}")
debug_path = fig_dir / f"{SortingExperiment.__name__}_debug.py"
fig_path = fig_dir / "sorting.png"
data_path = fig_dir / "sorting.npz"
camera_fig_path = fig_dir / "camera_before_after.png"

debug_path.write_text(quarc.render(experiment, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True)))
print(f"Saved QUA debug script to {debug_path}")

# run() captures two frames (before + after the sort). One Observe, one deploy: the capture
# runs on a background thread, concurrently with job.wait(), not ahead of it.
# Mode 1 blocks on an external edge for as long as it takes. Leave the call unbounded
# so interrupting the kernel is the cancel. Other modes finish on their own.
waiting_for_external = args.trigger_mode == 1
job = quarc.run(
    experiment.run,
    root=root,
    debug=quarc.Debug(level=quarc.INFO, timing=True),
    timeouts=quarc.timeouts(unary_call=None if waiting_for_external else 120),
)
try:
    frames = capture_frames_async(job, count=2)
    # job.wait's timeout is a float ceiling. Mode 1 has no ceiling; interrupt to cancel.
    job.wait(timeout=float("inf") if waiting_for_external else 180)
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    frame_init, frame_final = frames.result(timeout=90)
    print_frame_timing(root)
    print_qua_timing(job)
finally:
    job.stop()

# classify + plot the camera frames (before/after), like 02a_occupation_transfer.py
occ_mat_init = classify_frames(frame_init, DataConfig["calibration_bundle_dir"])
occ_mat_final = classify_frames(frame_final, DataConfig["calibration_bundle_dir"])
plot_sorting_camera_frames(frame_init, frame_final, occ_mat_init, occ_mat_final, save_path=camera_fig_path)

# One fetch: occupation, detector ADC (when looped back), and chirp timestamps.
stream_names = ["atom_location", *(f"t_{element}" for element in all_tweezer_elements)]
if SortingExperiment.CHECK_READOUT_WITH_LOOPBACK:
    stream_names.append("raw_data")
captured = fetch_job_result(
    job,
    SortingExperiment.__name__,
    quarc.target(args.opx),
    stream_names,
)
atom_location_flat = np.asarray(captured["atom_location"]["value"]).astype(int).reshape(-1)
if atom_location_flat.size != plan.array_len:
    raise RuntimeError(f"captured atom_location has {atom_location_flat.size} sites, expected {plan.array_len}")
atom_location_list = atom_location_flat.reshape(plan.nb_of_rows, plan.nb_of_cols).tolist()
atom_final_list = python_row_compression_final(atom_location_list, plan.atom_target_list, plan.total_number_of_tweezers)
print("Captured occupation matrix:")
print_2d(atom_location_list)
print("Expected final occupation matrix:")
print_2d(atom_final_list)

if SortingExperiment.CHECK_READOUT_WITH_LOOPBACK:
    spec_start, spec_stop = if_axis_limits(plan.column_IFs)
    rows = adc_traces_to_volts(captured["raw_data"]["value"])
    results = {
        "mode": "execution",
        "waveform": np.asarray(rows[-1], dtype=float),
        "Fs": 1e9,
        "start_freq": float(spec_start),
        "stop_freq": float(spec_stop),
        "time_scale": DEFAULT_TIME_SCALE,
        "rows": rows,
        "raw": captured["raw_data"]["value"],
    }
    _plot_kwargs = dict(
        column_IFs=plan.column_IFs,
        row_IFs=plan.row_IFs,
        atom_location_list=atom_location_list,
        atom_target_list=plan.atom_target_list,
        atom_final_list=atom_final_list,
        target_frequencies_full_python=plan.target_frequencies_full,
    )
    plot_atom_sorting_results(
        results,
        max_hold_calibration=x_amp_calibration,
        max_hold_base_amplitude=x_tweezer_max_amplitude,
        save_path=fig_path,
        **_plot_kwargs,
    )
    save_atom_sorting_plot_data(
        data_path,
        results["rows"],
        extra={"mode": results["mode"], "Fs": results["Fs"]},
        **_plot_kwargs,
    )

print("Done")

check_tweezer_computation_latency(
    None,
    all_tweezer_elements,
    segment_length,
    x_amp_calibration,
    y_amp_calibration,
    tolerance_cc=5,
    file_name=SortingExperiment.__name__,
    streams=captured,
)

# %%
