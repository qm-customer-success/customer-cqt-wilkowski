# %%
from __future__ import annotations

from shared import capture_frames, default_output_dir, parse_capture_args


def main() -> None:
    args = parse_capture_args(__doc__, default_output_dir(__file__))
    capture_frames(
        camera=args.camera,
        target=args.target,
        output_dir=args.output_dir,
        n_frames=args.frames,
        interval=args.interval,
    )


if __name__ == "__main__":
    main()
