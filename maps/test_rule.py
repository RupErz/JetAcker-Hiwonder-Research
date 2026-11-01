# Test the cleaner's rule on the corner maps, where we KNOW which cells are real (in both maps)
# and which are noise (only in one map).
import numpy as np
from scipy import ndimage as ndi
exec(open('compare.py').read().split('# blobs')[0])   # same alignment + classification as compare.py

def isolated_specks(g):
    occ = g == 0; free = g == 254
    lab, n = ndi.label(occ, structure=np.ones((3, 3)))
    sizes = ndi.sum(occ, lab, range(1, n + 1))
    speck = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s <= 2])
    return speck & (ndi.convolve((~speck & ~free).astype(int), np.ones((3, 3)), mode='constant') == 0)

rA = isolated_specks(A) & known
rC = isolated_specks(C) & known
realA = both; realC = occC & near(occA) & known
print('Map A: rule removes %d cells -> %d were noise (only in A), %d were real (in both)'
      % (rA.sum(), (rA & onlyA).sum(), (rA & realA).sum()))
print('       noise cells in A: %d, rule caught %d' % (onlyA.sum(), (rA & onlyA).sum()))
print('Map C: rule removes %d cells -> %d were noise (only in C), %d were real (in both)'
      % (rC.sum(), (rC & onlyC).sum(), (rC & realC).sum()))
print('       noise cells in C: %d, rule caught %d' % (onlyC.sum(), (rC & onlyC).sum()))
