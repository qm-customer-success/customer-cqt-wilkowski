# %%
#! %load_ext autoreload
#! %autoreload 2
"""End-to-end 2D parallel atom sorting using the HiPARS external Observe planner.

Observe runs `sortParallelCpp` (`hipars_plugin/`) to plan multi-tone parallel 2D moves
with `.5` interstitial channel routing; every dedicated OPX1000 tweezer core parses its
own half-step tone coordinate simultaneously in O(1) and plays synchronized multi-submove
minimal-jerk chirps, bracketed by before/after camera frames.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import argparse

import numpy as np
import quarc
from quarc_observe import ExternalPlannerConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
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
    plot_hipars_moves,
    plot_sorting_camera_frames,
    print_frame_timing,
    print_qua_timing,
)

MOVES_PER_FIG = 10


def _fmt_coords(vals: list[float]) -> str:
    return "[" + ",".join(f"{v:g}" for v in vals) + "]"


def _hipars_args(parser: argparse.ArgumentParser) -> None:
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


args = parse_capture_args(__doc__, default_output_dir(__file__), configure=_hipars_args)

root = CURRENT_DIR
args.output_dir.mkdir(parents=True, exist_ok=True)

from app.modules.sorting_experiment import SortingExperimentConfig
from hipars_plugin.params import HiparsPlannerParams, decode_hipars_actions, encode_target_mask

quarc.build(root)
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / ".quarc" / "build"))

from app.impl.sorting_experiment import SortingExperiment

from amplitude_calibration import check_tweezer_computation_latency
from configuration import (
    NUM_X_TWEEZERS,
    NUM_Y_TWEEZERS,
    all_tweezer_elements,
    segment_length,
    x_tweezer_max_amplitude,
)
from readout_analysis import (
    DEFAULT_TIME_SCALE,
    adc_traces_to_volts,
    if_axis_limits,
    plot_atom_sorting_results,
    save_atom_sorting_plot_data,
)

plan = SortingExperiment.build_sort_plan()
x_amp_calibration, y_amp_calibration = SortingExperiment.load_amp_calibration()

patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)
hipars_params = HiparsPlannerParams(
    grid_rows=plan.nb_of_rows,
    grid_cols=plan.nb_of_cols,
    target_mask=encode_target_mask(plan.atom_target_list),
    aod_row_limit=NUM_Y_TWEEZERS,
    aod_col_limit=NUM_X_TWEEZERS,
)

observe = quarc.module(
    Observe,
    target=args.opc,
    transport={
        ObserveInterface: quarc.Transport.OPNIC,
        FrameTransferInterface: quarc.Transport.GRPC,
    },
    config=ObserveModuleConfig(
        camera_config=camera_config(args.camera),
        calibration_bundle="calibration_bundle",
        classifier_config=classifier_cfg,
        planner_config=ExternalPlannerConfig.with_params(
            "libhipars_planner.so",
            hipars_params,
            source="hipars_plugin",
        ),
        max_queued_actions=hipars_params.max_action_ints,
        enable_latency_tracking=True,
        capture_last_frame=True,
    ),
)
experiment = quarc.module(
    SortingExperiment,
    observe=observe,
    target=args.opx,
    config=SortingExperimentConfig(
        check_readout_with_loopback=args.loopback_readout,
        trigger_mode=args.trigger_mode,
        planner_mode="hipars",
    ),
)

fig_dir = args.output_dir
print(f"Saving collection to {fig_dir}")
debug_path = fig_dir / f"{SortingExperiment.__name__}_debug.py"
data_path = fig_dir / "sorting.npz"
camera_fig_path = fig_dir / "camera_before_after.png"

debug_path.write_text(quarc.render(experiment, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True)))
print(f"Saved QUA debug script to {debug_path}")

waiting_for_external = args.trigger_mode == 1
job = quarc.run(
    experiment.run,
    root=root,
    debug=quarc.Debug(level=quarc.INFO, timing=True),
    timeouts=quarc.timeouts(unary_call=None if waiting_for_external else 120),
)
try:
    frames = capture_frames_async(job, count=2)
    job.wait(timeout=float("inf") if waiting_for_external else 180)
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    frame_init, frame_final = frames.result(timeout=90)
    print_frame_timing(root, save_path=fig_dir / "latency.png")
    print_qua_timing(job)
finally:
    job.stop()

occ_mat_init = classify_frames(frame_init, DataConfig["calibration_bundle_dir"])
occ_mat_final = classify_frames(frame_final, DataConfig["calibration_bundle_dir"])
plot_sorting_camera_frames(frame_init, frame_final, occ_mat_init, occ_mat_final, save_path=camera_fig_path)

stream_names = ["moves", *(f"t_{element}" for element in all_tweezer_elements)]
if args.loopback_readout:
    stream_names.append("raw_data")
captured = fetch_job_result(
    job,
    SortingExperiment.__name__,
    quarc.target(args.opx),
    stream_names,
)

moves_flat = np.asarray(captured["moves"]["value"]).astype(int).reshape(-1)
moves = decode_hipars_actions(moves_flat)
moves_path = fig_dir / "moves.npy"
np.save(moves_path, moves_flat)
n_submoves = sum(len(m) - 1 for m in moves)
print(f"Executed {len(moves)} HiPARS parallel moves ({n_submoves} submoves, saved raw stream to {moves_path})")

if args.loopback_readout and n_submoves > 0:
    spec_start, spec_stop = if_axis_limits(plan.column_IFs)
    rows = adc_traces_to_volts(captured["raw_data"]["value"])
    labels = [
        f"Move {m_idx} ({s_idx + 1}/{len(steps) - 1}): "
        f"r{_fmt_coords(steps[s_idx][0])}->{_fmt_coords(steps[s_idx + 1][0])}, "
        f"c{_fmt_coords(steps[s_idx][1])}->{_fmt_coords(steps[s_idx + 1][1])}"
        for m_idx, steps in enumerate(moves, start=1)
        for s_idx in range(len(steps) - 1)
    ]
    for page, start in enumerate(range(0, len(rows), MOVES_PER_FIG), start=1):
        chunk_rows = rows[start : start + MOVES_PER_FIG]
        chunk_labels = labels[start : start + MOVES_PER_FIG]
        results = {
            "mode": "execution",
            "waveform": np.asarray(chunk_rows[-1], dtype=float),
            "Fs": 1e9,
            "start_freq": float(spec_start),
            "stop_freq": float(spec_stop),
            "time_scale": DEFAULT_TIME_SCALE,
            "rows": chunk_rows,
        }
        plot_atom_sorting_results(
            results,
            column_IFs=plan.column_IFs,
            row_IFs=plan.row_IFs,
            row_labels=chunk_labels,
            max_hold_calibration=x_amp_calibration,
            max_hold_base_amplitude=x_tweezer_max_amplitude,
            save_path=fig_dir / f"sorting_{page:02d}.png",
            show=False,
        )
    save_atom_sorting_plot_data(
        data_path,
        rows,
        column_IFs=plan.column_IFs,
        row_IFs=plan.row_IFs,
        extra={"mode": "execution", "Fs": 1e9, "moves_flat": moves_flat},
    )

print("Done")

check_tweezer_computation_latency(
    None,
    all_tweezer_elements,
    segment_length,
    x_amp_calibration,
    y_amp_calibration,
    tolerance_cc=10,
    file_name=SortingExperiment.__name__,
    save_path=fig_dir / "segment_latency_check.png",
    streams=captured,
)

plot_hipars_moves(
    frame_init,
    occ_mat_init,
    moves,
    plan.atom_target_list,
    DataConfig["calibration_bundle_dir"],
    save_path=fig_dir / "sorting_moves.png",
)

# %%
