# BO3H3_sg2_BoricAcid

## Summary

- **Structure replaced** by a room temperature one: the cell of Zachariasen
  (1954, X-ray, room temperature) and the positions of Craven and Sabine
  (1966, neutron, D3(11B)O3, D taken as H), in their setting. The old file
  had the cell of Gajhede et al. (1986, X-ray, 105K): V 262.90 against
  274.07 Aa^3, so the density drops by 4.1% (1.5622 to 1.4985 g/cm3).
  Mean difference of the Bragg cross sections to the old file 3.5% (293K).
- **uij added** for all 14 sites, from the betas of Craven and Sabine (the
  D ones for H). All sites move 2.4-3.2 times more normal to the layers
  than in them.
- **Header**: title (sassolite), both references, the compatible entries
  checked again (COD 9014010 and 7134159 removed, see below), and a note
  that the VDOS curves are too stiff, with numbers.
- **VDOS curves unchanged** (policy of this batch), but too stiff: msd at
  293K B 0.0185, O 0.0236, H 0.0348 Aa^2, i.e. 0.45, 0.45 and 0.58 of the
  measured B 0.041, O 0.053, D 0.060 Aa^2. At 105K they are 0.77-0.80 of
  the X-ray values. The JANAF entropy implies phonon energies 3% (100K) to
  7% (298K) lower than the curves.
- **Nothing proposed**: there is no other phonon calculation (no phonondb
  entry, no Materials Project phonons for mp-23791 or for the 3T polymorph
  mp-759069).

## Review of the existing file

At 293.15K, all with the dynamics of the new file:

| Source | V [Aa^3] | Density | B-O, O-H [Aa] | Bragg, mean diff. to new file |
| --- | --- | --- | --- | --- |
| new file (Zachariasen 1954 cell, Craven 1966 positions) | 274.07 | 1.4985 | 1.366, 0.973 | |
| old file (Gajhede 1986, 105K, COD 9007675) | 262.90 | 1.5622 | 1.369, 0.960 | 3.50% |
| COD 9007675 (same, O1 Uiso fixed, with its uij) | 262.90 | 1.5622 | 1.369, 0.960 | 3.00% |
| COD 7134159 (X-ray, 167(90)K, H riding) | 263.17 | 1.5606 | 1.368, 0.826 | 10.99% |
| COD 9014010 (Zachariasen 1934, all z=1/4) | 273.62 | 1.5010 | 1.355, 1.351 | 11.85% |
| mp-23791 (relaxed) | 249.23 | 1.6479 | 1.369, 0.994 | 4.33% |

![Structures compared](results/plots/structures.svg)

- The old file is the 105K structure, 4.1% denser than at room
  temperature. The difference is thermal expansion, almost all normal to
  the layers: Lonappan (1955) measured principal expansion coefficients of
  255.9, 10.83 and -3.67 x 10^-6/K (30-80 C), the largest 8 deg 16' from
  c*, a volume coefficient of 2.6 x 10^-4/K, consistent with the mean of
  2.2 x 10^-4/K between 105K and room temperature. The layer spacing grows
  from 3.067 to 3.182 Aa (+3.8%). No sign of a phase change.
- The old file used the axes of COD 9007675 cyclically permuted (a=6.3472
  Aa). The new one is in the setting of Zachariasen and of COD 9007675.
- COD 9007675 gives O1 a Uiso of 0.123, ten times its Ueq from the uij
  (0.0128): a typo for 0.0123, fixed by `plots.py` for the comparison.
- COD 9014010 (Zachariasen 1934) has idealised positions (all z=1/4) and H
  placed 1.35 Aa from O. COD 7134159 has X-ray H positions (O-H 0.83 Aa).
  Both give Bragg cross sections 11-12% off and are no longer listed as
  compatible. COD 9007675 and mp-23791 are kept.
- COD 7134159 gives 167(90)K, but its volume equals that at 105K (it would
  be about 1.5% larger at 167K with the expansion above), so it was
  probably measured nearer 105K.
- The phase range "until 444K" is the melting point. Lonappan (1955)
  notes that boric acid turns into metaboric acid on heating at about
  373K. Kept for now (open issue).

## Sources

- W. H. Zachariasen, Acta Cryst. 7, 305 (1954),
  https://doi.org/10.1107/S0365110X54000886. Single crystal X-ray (hk0,
  hk1), room temperature. Cell (p. 306): a 7.039(2), b 7.053, c 6.578 Aa,
  alpha 92.58(2), beta 101.17, gamma 119.83 deg. One B = 2.37 Aa^2 for B
  and O (U = 0.030 Aa^2, in the layers only, p. 309). X-ray H positions.
- B. M. Craven and T. M. Sabine, Acta Cryst. 20, 214 (1966),
  https://doi.org/10.1107/S0365110X66000446. Single crystal neutron
  diffraction on D3BO3 (99% 11B, D/H 93%), temperature not given
  (presumably room temperature), refined in Zachariasen's cell. Positions
  and betas of all atoms: Table 3, rms amplitudes: Table 6. Deuteration
  changes d001 by -0.04% only (Table 1), so the cell of H3BO3 stands.
- M. Gajhede, S. Larsen, S. Rettrup, Acta Cryst. B 42, 545 (1986),
  https://doi.org/10.1107/S0108768186097720, COD 9007675: X-ray at 105K,
  uij of B and O.
- COD 7134159 (Chem. Commun. 61, 17649 (2025),
  https://doi.org/10.1039/d4cc05586a): X-ray, uij of B and O.
- COD 9014010 (Zachariasen 1934), mp-23791 (CC BY 4.0).
- M. A. Lonappan, Proc. Indian Acad. Sci. A 42, 10 (1955),
  https://doi.org/10.1007/BF03053556: thermal expansion tensor.
- M. Bezerra da Silva et al., J. Phys. Chem. A 122, 1312 (2018),
  https://doi.org/10.1021/acs.jpca.7b10083: source of the VDOS curves
  (CASTEP, PBE with Tkatchenko-Scheffler dispersion, DFPT at the relaxed
  cell, V 256.4 Aa^3 from its Table 1), and measured IR and Raman bands
  (Table 2).
- NIST-JANAF table B-056 (H3BO3, crystal).

## Structure

Positions of Craven and Sabine (Table 3, x 10^4) in the cell of
Zachariasen, D taken as H. Checks of the transcription: B-O 1.346-1.388
(mean 1.366), O-D 0.947-1.005 (mean 0.973), D...O mean 1.745 Aa, against
1.367, 0.970 and 1.744 Aa in their Table 4.

**uij** from the betas with U_ij = b_ij / (2 pi^2 a*_i a*_j). Table 3
gives the form exp(-(b11 h^2 + .. + b12 hk + ..)), but only the usual
form, with 2 b12 hk etc., reproduces the rms amplitudes of Table 6 (within
0.006 Aa, the other one makes the middle axis 0.03-0.05 Aa too large).
The tilts of the largest axis to c* agree within 5 deg, except for O(2)
and D(5) (20 and 19 deg against 7 and 5). `compare.check_uij` (d>0.5 Aa,
4571 hkl) agrees to 4e-12, and with U11 and U33 swapped the deviation is
7e4.

| Craven and Sabine (Aa^2) | Ueq | in the layers | normal (U33) |
| --- | --- | --- | --- |
| B | 0.0410 | 0.0278 | 0.0674 |
| O | 0.0528 | 0.0304 | 0.0977 |
| D | 0.0599 | 0.0348 | 0.1102 |

In the layers this agrees with the X-ray U of Zachariasen (0.030).

**H against D.** The external (molecular) modes give H and D nearly the
same msd, but the O-H modes add more zero-point motion for H. Taking the
measured bands of H3BO3 (Bezerra da Silva Table 2: B-O-H bending normal
to the layers 881 cm-1, in the layers 1196 cm-1, O-H stretching 3217
cm-1) as moving H alone, and D at 1/sqrt(2) of the energies, H would have
0.0027 (in the layers) and 0.0047 Aa^2 (normal) more than D at 293K, 6%
more on average (`plots.py`). The shape barely changes, so the D uij are
used for H.

NCrystal warns that the H uij can not be fully reproduced from the VDOS at
20K (largest over smallest principal msd 3.26 instead of 4.68), as the
zero-point motion of the VDOS is isotropic.

## Dynamics

The VDOS curves (digitised from Fig. 9 of Bezerra da Silva et al.) are
from DFT at the relaxed cell, V 256.4 Aa^3: 2.5% below the 105K cell and
6.5% below the room temperature one, mostly in the layer spacing (3.07
against 3.18 Aa). msd of the curves (isotropic) over the measured ones,
with the curves scaled per direction by the uij shapes of the new file, as
NCrystal does:

| measured | T [K] | B mean, in, normal | O mean, in, normal | H (D) |
| --- | --- | --- | --- | --- |
| Gajhede 1986, X-ray | 105 | 0.80, 0.74, 0.85 | 0.77, 0.72, 0.80 | |
| COD 7134159, X-ray | 167(90) | 0.78, 0.66, 0.91 | 0.79, 0.79, 0.78 | |
| Craven 1966, neutron | about 293 | 0.45 | 0.45 | 0.58 |
| Zachariasen 1954, X-ray, in the layers | about 293 | 0.42 | 0.45 | |

![msd in the layers and normal to them](results/plots/msd_layers.svg)

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![VDOS](results/plots/vdos.svg)

- At low temperature the curves give about 0.8 of the measured msd of B
  and O, in both directions. At room temperature only 0.45, so the
  difference grows with temperature, as the layers move apart.
- The JANAF entropy implies phonon energies 3.0% (100K), 5.1% (200K),
  7.0% (298K) and 8.9% (400K) lower than those of the curves, and Cv is
  11-13% below the JANAF Cp (part of it is Cp-Cv, large here with the
  strong expansion).
- The measured msd of B and O grow by a factor 4 from 105K to room
  temperature, more than the 2.8 of a harmonic solid. This needs a strong
  softening of the interlayer modes on expansion, or the old room
  temperature values are too large (Craven and Sabine report systematic
  errors, R 0.13, no extinction correction). In the layers, the two old
  studies agree with each other. Normal to the layers, only Craven and
  Sabine measured.
- A better VDOS needs DFT with van der Waals interactions (28 atoms with
  H) at the room temperature cell, or a quasi-harmonic calculation. No
  existing alternative was found.

## Validation

No measured total cross sections: EXFOR has none for boric acid (searched
for H3BO3, BO3H3, H(3)BO(3), B(OH)3 and BORIC, total cross sections below
100 eV), and absorption by 10B dominates natural boric acid. Old and new
file at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity (B-056).

## Open issues

- Decision: the phase range ("until 444K", the melting point) against
  the conversion to metaboric acid at about 373K noted by Lonappan.
- The VDOS curves stay too stiff, by a factor 2 in msd at room
  temperature. A new calculation (vdW-corrected DFT at the 293K cell, on a
  large machine) or an inelastic neutron spectrum would settle it.
- Room temperature displacements normal to the layers come from one old
  study only. A modern diffraction study at several temperatures would
  show whether the factor 4 between 105K and 293K is real.
