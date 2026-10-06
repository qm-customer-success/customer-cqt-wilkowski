# %%
import matplotlib.pyplot as plt
import numpy as np
from shared import DataConfig

GRID_ROWS = 8
GRID_COLS = 10

atom_padding = 2
atom_target_row = np.pad([1] * (GRID_COLS - atom_padding * 2), atom_padding, "constant", constant_values=0)
ATOM_TARGET_LOCATION = np.tile(atom_target_row, (GRID_ROWS, 1)).tolist()

DataConfig["grid_rows"] = GRID_ROWS
DataConfig["grid_cols"] = GRID_COLS
DataConfig["atom_target_location"] = ATOM_TARGET_LOCATION
DataConfig.save()

plt.pcolormesh(
    ATOM_TARGET_LOCATION,
    cmap="binary_r",
    edgecolors="gray",
    linewidth=0.5,
    vmin=0,
    vmax=1,
)
plt.gca().set_aspect("equal")
plt.gca().invert_yaxis()
plt.title("Atom target location")
plt.show()
