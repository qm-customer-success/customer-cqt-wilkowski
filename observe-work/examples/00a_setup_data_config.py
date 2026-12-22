# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import matplotlib.pyplot as plt
import numpy as np

from shared import DataConfig

GRID_ROWS = 11
GRID_COLS = 21

atom_padding = 7
atom_target_row = np.pad([1] * (GRID_COLS - atom_padding * 2), atom_padding, "constant", constant_values=0)
ATOM_TARGET_LOCATION = np.tile(atom_target_row, (GRID_ROWS, 1)).tolist()

# Static sites where excess atoms are parked instead of ejected (columns beside the target).
# Must be disjoint from the target and inside the imaged grid. All zeros means eject everything.
RESERVOIR_WIDTH = 2
atom_reservoir_row = np.zeros(GRID_COLS, dtype=int)
atom_reservoir_row[:RESERVOIR_WIDTH] = 1
atom_reservoir_row[-RESERVOIR_WIDTH:] = 1
ATOM_RESERVOIR_LOCATION = np.tile(atom_reservoir_row, (GRID_ROWS, 1)).tolist()
assert not (np.array(ATOM_TARGET_LOCATION) & np.array(ATOM_RESERVOIR_LOCATION)).any()

# Frequency of each column and row the tweezers address. Spacing may be non-uniform;
# linspace is the uniform case.
IF_START = 80e6
IF_STOP = 120e6
TWEEZER_COLUMN_LOCATION = np.linspace(IF_START, IF_STOP, GRID_COLS).astype(int).tolist()
TWEEZER_ROW_LOCATION = np.linspace(IF_START, IF_STOP, GRID_ROWS).astype(int).tolist()

DataConfig["grid_rows"] = GRID_ROWS
DataConfig["grid_cols"] = GRID_COLS
DataConfig["atom_target_location"] = ATOM_TARGET_LOCATION
DataConfig["atom_reservoir_location"] = ATOM_RESERVOIR_LOCATION
DataConfig["tweezer_column_location"] = TWEEZER_COLUMN_LOCATION
DataConfig["tweezer_row_location"] = TWEEZER_ROW_LOCATION
DataConfig.save()

plt.pcolormesh(
    np.array(ATOM_TARGET_LOCATION) + 0.4 * np.array(ATOM_RESERVOIR_LOCATION),  # white target, grey reservoir
    cmap="binary_r",
    edgecolors="gray",
    linewidth=0.5,
    vmin=0,
    vmax=1,
)
ax = plt.gca()
ax.set_aspect("equal")
ax.invert_yaxis()
ax.set_xticks(np.arange(GRID_COLS) + 0.5)
ax.set_xticklabels([f"{freq / 1e6:.1f}" for freq in TWEEZER_COLUMN_LOCATION], rotation=45, ha="right")
ax.set_yticks(np.arange(GRID_ROWS) + 0.5)
ax.set_yticklabels([f"{freq / 1e6:.1f}" for freq in TWEEZER_ROW_LOCATION])
ax.set_xlabel("Column IF (MHz)")
ax.set_ylabel("Row IF (MHz)")
ax.set_title("Atom target (white) and reservoir (grey) location")
plt.tight_layout()
plt.show()
