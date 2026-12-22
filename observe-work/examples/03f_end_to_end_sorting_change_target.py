# %%
#! %load_ext autoreload
#! %autoreload 2
"""Change the HiPARS target without rebuilding the planner: sort into "CQT", then into "QM".

`target_mask` is the path of a target file, so `hipars_params` is identical for both runs. Only the file
contents change (`write_target_file`), and the plugin re-reads it on its next planning cycle. Excess atoms
go to the reservoir (the two columns at each end) and the overflow is ejected, as in `03e`.

The target file lives in `calibration_bundle/` and is copied to the Observe machine on each deploy.
The mock camera does not move atoms, so the final frame is unchanged. The sort is checked by simulating the
executed moves on the initial occupation instead.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import numpy as np
import quarc
from quarc_observe import ExternalPlannerConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.config import CALIBRATION_BUNDLE_PROJECT_DIR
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

WORDS = ("CQT", "QM")
# 5 rows tall, one line per grid row. M is 5 wide so it stays legible, the others 3.
FONT = {
    "C": """
        .####
        #....
        #....
        #....
        .####
    """,
    "Q": """
        .###.
        #...#
        #...#
        #..#.
        .##.#
    """,
    "T": """
        #####
        ..#..
        ..#..
        ..#..
        ..#..
    """,
    "M": """
        #...#
        ##.##
        #.#.#
        #...#
        #...#
    """,
}


def text_target(text: str, rows: int, cols: int) -> np.ndarray:
    """Boolean target of `text` centred on a `rows x cols` grid, glyphs one column apart."""
    glyphs = [np.array([[c == "#" for c in row] for row in FONT[ch].split()]) for ch in text]
    img = np.concatenate([np.pad(g, ((0, 0), (0, 1))) for g in glyphs], axis=1)[:, :-1]
    assert img.shape[0] <= rows and img.shape[1] <= cols, f"{text!r} does not fit a {rows}x{cols} grid"
    target = np.zeros((rows, cols), dtype=bool)
    r0, c0 = (rows - img.shape[0]) // 2, (cols - img.shape[1]) // 2
    target[r0 : r0 + img.shape[0], c0 : c0 + img.shape[1]] = img
    return target


args = parse_capture_args(__doc__, default_output_dir(__file__))

root = CURRENT_DIR
args.output_dir.mkdir(parents=True, exist_ok=True)

from app.modules.sorting_experiment import SortingExperimentConfig
from hipars_plugin.params import (
    HiparsPlannerParams,
    decode_hipars_actions,
    encode_target_mask,
    simulate_hipars_moves,
    write_target_file,
)

quarc.build(root)
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / ".quarc" / "build"))

from app.impl.sorting_experiment import SortingExperiment
from configuration import NUM_X_TWEEZERS, NUM_Y_TWEEZERS

# HiPARS segfaults on a non-rectangular target when it may pick several rows at once.
assert NUM_Y_TWEEZERS == 1, "text targets need a single Y tweezer (aod_row_limit == 1)"

plan = SortingExperiment.build_sort_plan()
shape = (plan.nb_of_rows, plan.nb_of_cols)
targets = {word: text_target(word, *shape) for word in WORDS}
# reservoir = np.array(DataConfig["atom_reservoir_location"], dtype=bool)  # two columns at each end, set by 00a
reservoir = np.zeros(shape, dtype=bool)
reservoir[:, :2] = 1
reservoir[:, -2:] = 1
assert not (reservoir & np.any(list(targets.values()), axis=0)).any(), "a word overlaps the reservoir columns"

# The bundle is copied to the Observe machine on every deploy, so the planner reads the target from there.
# Writing it here triggers a redeploy and rebuild of Observe, which is why each word is its own run.
target_path = CURRENT_DIR / "calibration_bundle" / "observe_target.txt"
planner_target_path = f"project_dirs/{CALIBRATION_BUNDLE_PROJECT_DIR}/observe_target.txt"  # relative to the deploy root
write_target_file(target_path, targets[WORDS[0]])

patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)
hipars_params = HiparsPlannerParams(
    grid_rows=plan.nb_of_rows,
    grid_cols=plan.nb_of_cols,
    target_mask=planner_target_path,
    aod_row_limit=NUM_Y_TWEEZERS,
    aod_col_limit=NUM_X_TWEEZERS,
    eject_excess=True,
    reservoir_mask=encode_target_mask(reservoir),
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
    config=SortingExperimentConfig(check_readout_with_loopback=False, trigger_mode=0, planner_mode="hipars"),
)

print(f"Saving collection to {args.output_dir}")
debug_path = args.output_dir / f"{SortingExperiment.__name__}_debug.py"
debug_path.write_text(quarc.render(experiment, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True)))
print(f"Saved QUA debug script to {debug_path}")

results = []
for word in WORDS:
    target = targets[word]
    write_target_file(target_path, target)  # the only thing that changes between the runs
    out_dir = args.output_dir / word
    out_dir.mkdir(exist_ok=True)

    job = quarc.run(
        experiment.run,
        root=root,
        debug=quarc.Debug(level=quarc.INFO, timing=True),
        timeouts=quarc.timeouts(unary_call=120),
    )
    try:
        frames = capture_frames_async(job, count=2)
        job.wait(timeout=180)
        if job.status.trigger_error:
            raise RuntimeError(job.status.trigger_error)
        frame_init, frame_final = frames.result(timeout=90)
        print_frame_timing(root, save_path=out_dir / "latency.png")
        print_qua_timing(job, save_path=out_dir / "qua_timing.json")
    finally:
        job.stop()

    occ_init = classify_frames(frame_init, DataConfig["calibration_bundle_dir"])
    occ_final = classify_frames(frame_final, DataConfig["calibration_bundle_dir"])
    if occ_init.size != target.size:
        raise ValueError(f"classifier returned {occ_init.size} sites, the grid has {target.size}: check DATA_CONFIG")
    occ_init, occ_final = occ_init.reshape(shape), occ_final.reshape(shape)
    plot_sorting_camera_frames(
        frame_init, frame_final, occ_init, occ_final, save_path=out_dir / "camera_before_after.png"
    )

    captured = fetch_job_result(job, SortingExperiment.__name__, quarc.target(args.opx), ["moves"])
    moves_flat = np.asarray(captured["moves"]["value"]).astype(int).reshape(-1)
    np.save(out_dir / "moves.npy", moves_flat)
    moves = decode_hipars_actions(moves_flat)
    if not moves and int(occ_init.sum()) > int(target.sum()):
        raise RuntimeError(
            f"{word}: planner returned no moves; check the Observe log for 'hipars:' errors and that {planner_target_path} exists in the deploy"
        )
    predicted, _ = simulate_hipars_moves(occ_init, moves)
    predicted = predicted.astype(bool)
    print(
        f"{word}: {len(moves)} moves, target filled {int((predicted & target).sum())} of {int(target.sum())}, "
        f"excess left outside the reservoir {int((predicted & ~target & ~reservoir).sum())}"
    )
    results.append((word, frame_init, occ_init, moves, target, out_dir))

for word, frame_init, occ_init, moves, target, out_dir in results:
    plot_hipars_moves(
        frame_init,
        occ_init,
        moves,
        target,
        DataConfig["calibration_bundle_dir"],
        save_path=out_dir / "sorting_moves.png",
    )

# %%
