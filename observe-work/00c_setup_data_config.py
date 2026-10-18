# %%
import matplotlib.pyplot as plt
import numpy as np
from shared import DataConfig

GRID_ROWS = 11
GRID_COLS = 11

atom_padding = 2
atom_target_row = np.pad([1] * (GRID_COLS - atom_padding * 2), atom_padding, "constant", constant_values=0)
ATOM_TARGET_LOCATION = np.tile(atom_target_row, (GRID_ROWS, 1)).tolist()

# Frequency of each column and row the tweezers address. Spacing may be non-uniform;
# linspace is the uniform case.
IF_START_ROW = 6686e4
IF_STOP_ROW = IF_START_ROW + GRID_ROWS * 75e4
IF_START_COL = 6574e4
IF_STOP_COL = IF_START_COL + GRID_COLS * 75e4
TWEEZER_COLUMN_LOCATION = np.linspace(IF_START_COL, IF_STOP_COL, GRID_COLS).astype(int).tolist()
TWEEZER_ROW_LOCATION = np.linspace(IF_START_ROW, IF_STOP_ROW, GRID_ROWS).astype(int).tolist()

DataConfig["grid_rows"] = GRID_ROWS
DataConfig["grid_cols"] = GRID_COLS
DataConfig["atom_target_location"] = ATOM_TARGET_LOCATION
DataConfig["tweezer_column_location"] = TWEEZER_COLUMN_LOCATION
DataConfig["tweezer_row_location"] = TWEEZER_ROW_LOCATION
DataConfig.save()

plt.pcolormesh(
    ATOM_TARGET_LOCATION,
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
ax.set_title("Atom target location")
plt.tight_layout()
plt.show()
