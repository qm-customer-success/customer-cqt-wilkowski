"""CQT variant of the row-sorting macros: occupancy in the camera frame, targets in the AOD frame."""

from qm.qua import *


def get_current_row_aod(
    this_row,
    nb_of_cols,
    current_location_full,
    target_location_full,
    target_frequencies_full,
):
    """Like get_current_row, but the occupancy comes from the camera (classifier) frame:
    AOD (Y index r, X index c) sits at classifier site (row c, column nb_of_cols - 1 - r),
    found from the 23 Oct sort-loss pattern. Target arrays stay in AOD frame. Square grid only.
    """
    current_location = declare(int, size=nb_of_cols)
    target_location = declare(int, size=nb_of_cols)
    target_frequencies = declare(int, size=nb_of_cols)
    freq_count = declare(int)
    assign(freq_count, 0)
    col = declare(int)
    with for_(col, 0, col < nb_of_cols, col + 1):
        assign(current_location[col], current_location_full[col * nb_of_cols + (nb_of_cols - 1 - this_row)])
        assign(target_location[col], target_location_full[this_row * nb_of_cols + col])
        with if_(~(target_frequencies_full[this_row * nb_of_cols + col] == 0)):
            assign(
                target_frequencies[freq_count],
                target_frequencies_full[this_row * nb_of_cols + col],
            )
            assign(freq_count, freq_count + 1)
    return current_location, target_location, target_frequencies
