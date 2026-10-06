# %%
from __future__ import annotations

from shared import (
    DataConfig,
    capture_frames,
    classify_frames,
    default_output_dir,
    parse_capture_args,
    plot_frames,
    save_frames,
)


def main() -> None:
    args = parse_capture_args(__doc__, default_output_dir(__file__))
    frames = capture_frames(
        camera=args.camera,
        target=args.opc,
        n_frames=args.frames,
        interval=args.interval,
    )
    occupancies = classify_frames(frames, DataConfig["calibration_bundle_dir"])
    save_frames(frames, args.output_dir)
    plot_frames(
        frames,
        output_dir=args.output_dir,
        occupancies=occupancies,
        classifier_dir=DataConfig["calibration_bundle_dir"],
        camera=args.camera,
    )


if __name__ == "__main__":
    main()
