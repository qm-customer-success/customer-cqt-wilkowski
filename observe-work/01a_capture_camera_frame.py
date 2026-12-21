# %%
from __future__ import annotations

from shared import capture_frames, default_output_dir, parse_capture_args, plot_frames, save_frames

args = parse_capture_args(__doc__, default_output_dir(__file__))
frames = capture_frames(
    camera=args.camera,
    target=args.opc,
    n_frames=args.frames,
    interval=args.interval,
)
save_frames(frames, args.output_dir)
plot_frames(frames, output_dir=args.output_dir, camera=args.camera)
