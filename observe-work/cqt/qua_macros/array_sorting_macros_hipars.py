"""HiPARS plans in the camera (classifier) frame; the CQT AOD is rotated against it (see get_current_row_aod).

Self-check: ``python cqt/qua_macros/array_sorting_macros_hipars.py``
"""


def aod_half_steps(row_half_step, col_half_step, n):
    """Camera half-steps (row, col) -> AOD half-steps (X, Y) on an n x n grid. Works on ints and QUA ints."""
    return row_half_step, 2 * (n - 1) - col_half_step


if __name__ == "__main__":
    n = 21
    for r in range(n):       # AOD Y index
        for c in range(n):   # AOD X index
            camera_row, camera_col = divmod(c * n + (n - 1 - r), n)   # the site get_current_row_aod reads
            assert aod_half_steps(2 * camera_row, 2 * camera_col, n) == (2 * c, 2 * r)
    print("ok")
