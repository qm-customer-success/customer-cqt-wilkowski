# %%
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import quarc
from quarc_observe import (
    ConditionalLoadConfig,
    MatchedFilterConfig,
    Observe,
    ObserveModuleConfig,
    ThresholdConfig,
)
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
    plot_occupation_transfer,
    print_frame_timing,
    print_qua_timing,
)

args = parse_capture_args(__doc__, default_output_dir(__file__))
args = parse_capture_args(
    __doc__,
    default_output_dir(__file__),
    # configure=lambda parser: parser.set_defaults(opx="cs", opc="opc-3"),
)

root = CURRENT_DIR
args.output_dir.mkdir(parents=True, exist_ok=True)

from app.modules.readout_experiment import ReadoutExperimentConfig

quarc.build(root)
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / ".quarc" / "build"))

from app.impl.readout_experiment import ReadoutExperiment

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
        calibration_bundle="calibration_bundle",  # copied to the target on every deploy
        classifier_config=classifier_cfg,
        planner_config=ConditionalLoadConfig(),
        enable_latency_tracking=True,
        capture_last_frame=True,
    ),
)

experiment = quarc.module(
    ReadoutExperiment,
    observe=observe,
    target=args.opx,
    config=ReadoutExperimentConfig(full_array_len=DataConfig["grid_cols"] * DataConfig["grid_rows"]),
)

# run() reads out twice (beginning + end). One Observe, one deploy: the capture
# runs on a background thread, concurrently with job.wait(), not ahead of it.
# Pulling pixels over gRPC is slow enough (observed >30s under concurrent load,
# well past the default unary_call budget) that it needs a raised ceiling.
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
    print_frame_timing(root, save_path=args.output_dir / "latency.png")
    print_qua_timing(job)
finally:
    job.stop()
occ_mat_final = classify_frames(frame_final, DataConfig["calibration_bundle_dir"])

# check the result from OPX
data = fetch_job_result(
    job,
    ReadoutExperiment.__name__,
    quarc.target(args.opx),
    ["atom_location"],
)

# plot the results
plot_occupation_transfer(
    frame_init,
    frame_final,
    data["atom_location"]["value"],
    occ_mat_final,
    save_path=args.output_dir / "occupation_transfer.png",
)
