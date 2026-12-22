import numpy as np
import matplotlib.pyplot as plt

# Occupancy maps from final_tof_sequence.py: (num_shots, 11, 11) of 0/1 (1 = atom), not camera frames.
run_dir = 'data_local/20261020/112648_final_tof_sequence'
before = np.load(f'{run_dir}/atom_location.npy')
after = np.load(f'{run_dir}/atom_location_after_sort.npy')
shot = 0  # which single shot to show

fig, ax = plt.subplots(2, 3, figsize=(13, 8))
panels = [
    (before.mean(0), 'loading probability, before sort', 'viridis', 0, 1),
    (after.mean(0), 'loading probability, after sort', 'viridis', 0, 1),
    (after.mean(0) - before.mean(0), 'after - before', 'RdBu', -1, 1),
    (before[shot], f'shot {shot}, before sort', 'gray', 0, 1),
    (after[shot], f'shot {shot}, after sort', 'gray', 0, 1),
    (after[shot].astype(int) - before[shot], f'shot {shot}, after - before', 'RdBu', -1, 1),
]
for a, (img, title, cmap, vmin, vmax) in zip(ax.ravel(), panels):
    im = a.imshow(img, cmap=cmap, vmin=vmin, vmax=vmax)
    a.set_title(title)
    a.set_xlabel('column')
    a.set_ylabel('row')
    fig.colorbar(im, ax=a, fraction=0.046)

print(f'{len(before)} shots; atoms per shot: before {before.sum((1, 2)).mean():.1f}, after {after.sum((1, 2)).mean():.1f}')
fig.tight_layout()
fig.savefig(f'{run_dir}/occupancy.png', dpi=100)
print(f'saved {run_dir}/occupancy.png')
plt.show()
