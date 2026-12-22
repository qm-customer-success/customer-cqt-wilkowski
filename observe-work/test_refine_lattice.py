"""Run with: python test_refine_lattice.py"""

import numpy as np

from shared import refine_lattice, select_grid

a_row, a_col = np.array([12.6, 3.1]), np.array([-3.1, 12.6])
center = np.array([200.0, 200.0])
ij = np.indices((21, 21)).reshape(2, -1).T - 10
sites = center + ij @ np.array([a_row, a_col])

# Steps 16% / 8% too long, as compute_lattice_vectors can return them.
steps = refine_lattice(sites, center, 1.16 * a_row, 1.08 * a_col)
np.testing.assert_allclose(steps, [a_row, a_col], atol=1e-6)
np.testing.assert_allclose(select_grid(sites, center, *steps, n_rows=21, n_cols=21), sites, atol=0.51)

# Too few peaks to fit: the steps come back unchanged.
np.testing.assert_allclose(refine_lattice(sites[:1], center, a_row, a_col), [a_row, a_col])
print("OK")
