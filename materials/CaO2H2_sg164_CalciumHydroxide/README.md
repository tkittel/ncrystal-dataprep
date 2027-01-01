# CaO2H2_sg164_CalciumHydroxide

## Summary

- **Structure unchanged** (Desgranges et al. 1993, COD 1001768, neutron:
  a=3.589, c=4.911 Aa, O z=0.7663, H z=0.5744, H on the 3-fold axis).
- **uij added** for all sites, as measured (same entry: one H site, room
  temperature, i.e. 300K): H strongly flattened (U11 0.051, U33 0.0157
  Aa^2), anisotropy Ca 1.35, O 0.27, H 0.90. Mean difference of the Bragg
  cross sections to the old file 5.6% (293K), mainly from H.
- **Header**: title typo fixed ("Ca(HO)2" -> Ca(OH)2, portlandite), phase
  range corrected ("0 to 853K" -> decomposes into CaO and water vapour at
  about 790K under 1 bar of water vapour, NIST-JANAF), all authors and the
  DOI of the reference added, dead phonondb address replaced, OCLIMAX
  authors fixed, a note that the VDOS curves are much too soft (msd at
  293K, and their rise from 80 to 300K, against the measured ones).
- **VDOS curves unchanged** (policy of this batch), but badly wrong: msd at
  293K H 0.193, O 0.0197, Ca 0.0152 Aa^2 against Ueq 0.039-0.041, 0.009-0.010
  and 0.008-0.011 (neutron), i.e. 4.7-4.9x for H (6.6x the Ueq of one site
  when H is split over three sites). The JANAF entropy implies phonon
  energies 8-27% higher (100-700K). From 80 to 300K the msd of the curves
  grow 10x (H) and 2.3-2.4x (O, Ca) as much as the measured Ueq of
  Desgranges et al. 1993, from 133 to 293K 9x (H) those of Busing and
  Levy 1957. INS at 20K (Baddour-Hadjean et al. 1995) shows no H modes
  between the acoustic ones and 30.6 meV, where the curves have 8% of
  the H weight. The Ueq of Ca and O have no static part, so the
  curves give 2.1x the measured msd.
- **Rise from 308 to 583K** (Xu et al. 2007, neutron powder diffraction
  on Ca(OD)2): the Uiso grow by 4.0 (Ca), 5.0 (O) and 8.3-10.3 (D)
  1e-5 Aa^2/K, the msd of the old curves by 5.0, 6.3 and 61 (H). The
  classical rise does not depend on the mass, so D tests the H curves:
  they rise 6-7x too fast. The P-3m1 calculations fit Ca and O but rise
  3-4x too fast for H, the C2 curves 1.4-1.5x too slowly for all three.
- **Nothing proposed**: all phonon calculations found are unstable. Of
  them, only the C2 calculation of phonondb is near the measured
  displacements (msd at 300K 0.74-1.24x the Ueq, rise from 80 to 300K
  0.70-1.24x), but its cell is 10% too small and its entropy too low. A
  stable calculation (e.g. with van der Waals corrections, at the measured
  cell) or measured INS data are needed.

## Review of the existing file

At 293.15K, all with the dynamics of the new file:

| Source | a, c [Aa] | V [Aa^3] | Density | Ca-O, O-H [Aa] | Bragg, mean diff. to COD 1001768 |
| --- | --- | --- | --- | --- | --- |
| COD 1001768 (Desgranges 1993, neutron), new file | 3.589 4.911 | 54.78 | 2.2458 | 2.369, 0.942 | |
| old file (same structure, no uij) | 3.589 4.911 | 54.78 | 2.2458 | 2.369, 0.942 | 5.64% |
| COD 1008781 (Busing and Levy 1957, neutron) | 3.5918 4.9063 | 54.82 | 2.2445 | 2.371, 0.936 | 0.77% |
| COD 1000045 (Busing and Levy 1957) | 3.5862 4.8801 | 54.35 | 2.2636 | 2.366, 0.944 | 5.67% (no uij) |
| COD 1529752 (Chaix-Pluchery 1987) | 3.5956 4.928 | 55.18 | 2.2299 | 2.375, 0.941 | 6.34% (no uij) |
| COD 9000113 (Henderson 1962, 298K) | 3.5925 4.905 | 54.82 | 2.2442 | 2.368, 0.907 | 7.44% (no uij) |
| COD 7020138 (Nielsen 2012, 298K) | 3.5925 4.9082 | 54.86 | 2.2428 | 2.420, 0.842 | 11.26% |
| mp-23879 (relaxed, 3x larger cell, H off the axis) | 6.214 4.8088 | 107.18 | 2.2958 | 2.369, 0.966 | 5.31% |

![Structures compared](results/plots/structures.svg)

The structure is kept: it is a neutron refinement, and agrees with
Busing and Levy (also neutron) within 0.8% once both have their uij. The
entries without uij differ by 5.7 to 7.4%, mostly as the strong anisotropy
of H is missing. The compatible entries are kept as they were (COD
1000045, 1008781, 1529752, mp-23879). COD 7020138 (O-H 0.84 Aa) and
9000113 (an NMR study) are not listed. COD 1001787 (same paper, H split
over three sites) is not compared: its H uij do not obey the site
symmetry of the listed position (`UPSTREAM_ERRORS.md`).

Review findings, checked:

- H msd 0.193 Aa^2 at 293K: confirmed (0.1934). Ueq 0.039 (Desgranges,
  300K) and 0.041 (Busing and Levy, 293K), so 4.7-4.9x. O and Ca are
  2.0-2.2x and 1.4-2.0x.
- Unstable DFT: confirmed for all calculations found (below).
- Typo "Ca(HO)2": fixed.
- The phase range "0 to 853K" is not supported by NIST-JANAF: from tables
  Ca-020, Ca-027 and H-064, the Gibbs energy of Ca(OH)2 -> CaO + H2O(g)
  (1 bar) is zero at 794K (`review.decomposition_temperature`). Under lower
  water vapour pressures it decomposes at lower temperatures.

## Sources

- COD 1001768: L. Desgranges, D. Grebille, G. Calvarin, G. Chevrier, N.
  Floquet, J.-C. Niepce, Acta Cryst. B 49, 812 (1993). Single crystal
  neutron diffraction (synthetic crystal, extinction corrected) at room
  temperature ("300 K" in the paper, not given in COD) and 80K. COD 1001768
  is the one-site model at 300K of Table 1, COD 1001787 the split-H model
  at 300K of Table 3. Structure and uij used. Ueq Ca 0.0076,
  O 0.0090, H 0.0392 Aa^2 (300K), 0.0031, 0.0038, 0.0266 (80K).
- L. Desgranges, G. Calvarin, G. Chevrier, Acta Cryst. B 52, 82 (1996),
  Table 5: the cells at 300 and 80K (below).
- COD 1008781: W. R. Busing, H. A. Levy, J. Chem. Phys. 26, 563 (1957),
  https://doi.org/10.1063/1.1743345, single crystal neutron diffraction
  (h0l zone only) at 20C and -140C (293 and 133K, stated in the abstract
  and p. 563): z of O and H and anisotropic B of all sites (Table I, p.
  564, probable errors) and the cells used (Table III, p. 566, in
  `input/`). The cells are not measured there: those of Bunn et al.
  converted from kX, and brought to -140C with the expansion of Megaw, so
  COD 1000045 (the -140C structure) has no measured cell. Ueq Ca 0.0112,
  O 0.0101, H 0.0414 Aa^2 at 293K, Ca 0.0052, O 0.0055, H 0.0314 Aa^2 at
  133K. COD 1008781 is the 293K structure.
- H. Xu, Y. Zhao, S. C. Vogel, L. L. Daemen, D. D. Hickmott, J. Solid
  State Chem. 180, 1519 (2007): time-of-flight neutron powder diffraction
  (HIPPO, LANSCE) on Ca(OD)2 under vacuum at 308K and from 343 to 643K,
  Rietveld refinement with D over three sites and isotropic displacements.
  Cells (Table 2), positions and Uiso (Table 3, in 0.01 Aa^2) and distances
  (Table 4), in `input/`. Used to 583K: CaO appears at 613K (1.2 mol%).
  Misprint: z(D) at 493K is printed 0.4080(3), between 0.4192 (463K) and
  0.4169 (523K), while the distances at 493K follow the trend: about
  0.4180 is meant (not used here).
- COD 1000045, 1529752, 9000113, 7020138: compared only.
- mp-23879 (CC BY 4.0): CIF, and the force constants of its phonons
  (pheasy, with the Born charges and dielectric tensor of the same
  calculation): P-3m1 with H on the 3-fold axis, at the relaxed cell
  a=3.562, c=4.739 Aa (52.07 Aa^3, 5% below the measured volume). 754
  imaginary modes on a 27x27x17 mesh (lowest -2.71 THz), imaginary at K
  (-1.6 THz) and A (-2.8 THz). The Materials Project has recalculated
  them: the force constants fetched before 2026-12-30 were of the three
  times larger relaxed cell of the CIF, with H off the axis, and had 32
  imaginary modes (lowest -0.95 THz). The recalculation, not the Born
  charges, makes the difference: without the Born charges the same force
  constants have 748 imaginary modes (lowest -2.60 THz), and msd from
  phonopy (same cut, see Dynamics) within 1.2% of those with them.
- phonondb mp-23879 (P-3m1, A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f5b9281b-dded-4072-9be7-00e15e28beb5.
  1246 imaginary modes (lowest -3.74 THz).
- phonondb mp-626644 (C2, H off the axis):
  https://mdr.nims.go.jp/datasets/5b9a8d57-0582-41cf-8eab-46698beb0ff2.
  1288 imaginary modes (lowest -3.59 THz), volume 49.6 Aa^3 per formula
  unit against 54.8 measured.
- NIST-JANAF tables Ca-020 (Ca(OH)2), Ca-027 (CaO), H-064 (H2O gas).
- R. Baddour-Hadjean, F. Fillaux, N. Floquet, S. Belushkin, I.
  Natkaniec, L. Desgranges and D. Grebille, "Inelastic neutron scattering
  study of proton dynamics in Ca(OH)2 at 20 K", Chem. Phys. 197 (1995)
  81, https://doi.org/10.1016/0301-0104(95)00155-H: INS at 20K of a powder
  (30 to 4000 cm-1) and an oriented crystal (30 to 12000 cm-1), NERA-PR
  and TFXA. Band positions in Table 2 (p. 85, in `input/`, with infrared
  bands at 300K and Raman bands at 300 and 13K from the literature), the
  spectra only in figures. The authors find that the intensities do not follow a harmonic
  model (p. 85), so the spectra are no VDOS.

All phonopy analyses symmetrise the force constants first (without, the
thermal displacements fail) and leave out the imaginary modes.

## Structure

**uij** (Aa^2, CIF convention, U11 U22 U33 U12, U13=U23=0) of COD 1001768:

| Site | uij | Anisotropy |
| --- | --- | --- |
| Ca (1a, -3m.) | 0.0042 0.0042 0.0145 0.0021 | 1.35 |
| O (2d, 3m.) | 0.0082 0.0082 0.0106 0.0041 | 0.27 |
| H (2d, 3m.) | 0.051 0.051 0.0157 0.0255 | 0.90 |

`compare.check_uij` (d>0.5 Aa, 852 hkl) agrees to 1.3e-13. With U11 and
U33 of H swapped the deviation is 10.

These are the uij of Table 1 (one H site, 300K) of Desgranges et al. 1993.
At 80K the same model gives u11, u33 of Ca 0.0016, 0.0062, O 0.0032,
0.0049, H 0.0346, 0.0107 Aa^2. With H split over three sites (x,2x,z)
(occupancy 1/3, 0.30 Aa apart, x 0.3606, z -0.4238 at 300K), Table 3 gives
for H U11 0.0353, U22 0.0374, U33 0.0162, U12 0.0187, U13 0.0025, U23
0.0050 Aa^2 at 300K (U22=2U12 and U23=2U13 by the site symmetry: COD
1001787 has U22=U11 and U23=-U13), and U11 0.0204, U33 0.0113, U12 0.0136,
U13 0.0014 at 80K. Ca and O change little with that model. The paper can
not tell whether the three sites are occupied statically or dynamically.
The file keeps the one-site model (as do all entries compared).

Cells: a 3.589(8), c 4.911(14) Aa at 300K (the file), 3.583(9), 4.894(15)
at 80K (Desgranges et al. 1996, Table 5).

## Dynamics

| | old file | phonondb P-3m1 | phonondb C2 | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd H at 293K [Aa^2] | 0.193 | 0.102 | 0.029 | 0.098 | 0.039, 0.041 |
| msd O at 293K [Aa^2] | 0.0197 | 0.0129 | 0.0109 | 0.0133 | 0.0090, 0.0101 |
| msd Ca at 293K [Aa^2] | 0.0152 | 0.0108 | 0.0086 | 0.0110 | 0.0076, 0.0112 |
| phonon energies from S, 100-700K | +6.6 to +9.8% | -1.6 to +3.1% | -1.9 to -16.5% | -2.0 to +2.2% | |

(Calculations: msd from phonopy, leaving out the modes below 0.3 THz for
the two P-3m1 calculations, below 0.05 THz for C2: with phonopy 4.15 the
thermal displacements of the P-3m1 calculations fail with a lower cut.
The msd depend much on it: phonondb P-3m1 gives H 0.114 Aa^2 with the cut
at 0.05 THz in phonopy 4.14. The data files with their curves give H
0.109, 0.029 and 0.109 Aa^2. Measured: Ueq of Desgranges 1993 at 300K and of
Busing and Levy 1957 at 293K.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves start at 5.0 meV, and 71% of their H msd comes from below
10 meV: they include the soft (partly unstable) H librations of the
calculation. The P-3m1 calculations of phonondb and MP match the
entropy better, but still give 2.8x the measured H msd, and leave out many
imaginary modes. The C2 cell of phonondb is 10% too small and too stiff.
None is good enough to replace the old curves. `output/` has data files
with the three sets of curves, shown as extra data files on the validation
page.

Desgranges et al. 1993 measured at 80 and 300K (Ueq in Aa^2, msd of the
data files with the curves, from `plots.py`):

| | 80K | 300K | rise |
| --- | --- | --- | --- |
| measured Ca, O, H (one site) | 0.0031, 0.0038, 0.0266 | 0.0076, 0.0090, 0.0392 | 0.0045, 0.0052, 0.0126 |
| measured H (one of three split sites) | 0.0189 | 0.0294 | 0.0105 |
| old file | 0.0051, 0.0075, 0.0709 | 0.0155, 0.0201, 0.1976 | 0.0104, 0.0126, 0.1267 |
| phonondb P-3m1 | 0.0041, 0.0058, 0.0468 | 0.0119, 0.0138, 0.1108 | 0.0078, 0.0080, 0.0640 |
| phonondb C2 | 0.0033, 0.0050, 0.0203 | 0.0089, 0.0112, 0.0291 | 0.0056, 0.0062, 0.0088 |
| MP | 0.0043, 0.0060, 0.0472 | 0.0126, 0.0146, 0.1116 | 0.0083, 0.0086, 0.0644 |

Busing and Levy 1957 measured at 133 and 293K (Ueq from their Table I, in
Aa^2, rise with its probable error from those of B, msd of the data
files):

| | 133K | 293K | rise |
| --- | --- | --- | --- |
| measured Ca, O, H (one site) | 0.0052, 0.0055, 0.0314 | 0.0112, 0.0101, 0.0414 | 0.0060(8), 0.0046(6), 0.0100(14) |
| old file | 0.0074, 0.0102, 0.0996 | 0.0152, 0.0197, 0.1934 | 0.0077, 0.0095, 0.0938 |
| phonondb P-3m1 | 0.0058, 0.0074, 0.0606 | 0.0116, 0.0135, 0.1086 | 0.0058, 0.0061, 0.0480 |
| phonondb C2 | 0.0045, 0.0062, 0.0219 | 0.0087, 0.0110, 0.0287 | 0.0042, 0.0048, 0.0068 |
| MP | 0.0061, 0.0077, 0.0611 | 0.0123, 0.0143, 0.1094 | 0.0062, 0.0065, 0.0483 |

The rise of H confirms that of Desgranges et al.: the old curves give 9x
the measured rise, the P-3m1 calculations 5x, the C2 one 0.7x. For Ca and
O the old curves give 1.3x and 2.1x, the P-3m1 calculations 1.0-1.4x.
Their Ueq of Ca and O at 293K are 47% and 12% above those of Desgranges
et al. at 300K (possible causes: other crystals, extinction, the h0l zone
only).
Desgranges et al. quote the 133K values as at 130K (their Table 1, the
same within rounding).

INS at 20K (Baddour-Hadjean et al. 1995, Table 2, p. 85, cm-1 converted to
meV): acoustic maxima of the density of states at 6.9 and 11.8 meV
(56 and 95 cm-1), lattice modes from 30.6 to 46.1 meV (247 to 372
cm-1), OH bending (librations) at 69.4 (Eu) and 84.3 meV (Eg) (560 and
680 cm-1), OH stretch at 458.5 meV (3698 cm-1). No band lies between the
acoustic maxima and 30.6 meV. Peaks of the H curves below 120 meV and
their weight below 20 meV (with the E^2 part below the grid, from
`scripts/plots.py`):

| | H peaks [meV] | H weight below 20 meV |
| --- | --- | --- |
| old file | 38, 69, 90 | 8.1% |
| phonondb P-3m1 | 22, 38, 69, 89 | 5.5% |
| phonondb C2 | 39.5, 64.5, 82, 95.5 | 0.8% |
| MP | 27, 38, 62, 90, 97.5 | 3.6% |

The P-3m1 calculations have H modes at 22 and 27 meV, below the lowest
measured lattice mode, and all but C2 put several percent of the H
weight below 20 meV, where the spectrum has only acoustic modes: the soft
H modes that inflate their msd. The spectrum cannot
test the curves beyond that (no harmonic intensities, no generalised
DOS).

The rise from 80 to 300K is free of temperature-independent parts (static
disorder, some systematic errors). For each set of curves, `plots.py`
finds the factor s on all phonon energies and the temperature-independent
part u0 for which u0 plus the msd of the scaled curves gives the Ueq at
both temperatures:

| | Ca: s, u0 | O: s, u0 | H one site: s, u0 | H split: s, u0 |
| --- | --- | --- | --- | --- |
| old file | 1.48, 0.0004 | 1.48, -0.0005 | 2.88, 0.0102 | 3.12, 0.0039 |
| phonondb P-3m1 | 1.29, 0.0003 | 1.21, -0.0007 | 2.06, 0.0081 | 2.23, 0.0020 |
| phonondb C2 | 1.10, 0.0003 | 1.07, -0.0008 | 0.86, 0.0028 | 0.93, -0.0031 |
| MP | 1.33, 0.0004 | 1.24, -0.0007 | 2.08, 0.0083 | 2.25, 0.0022 |

Whatever the curves, Ca and O have no static part (|u0| below 0.001), and
a dynamic msd at 300K of 0.0073 (Ca) and 0.0095-0.0098 (O): the old curves
give 2.1x that (energies to be scaled by 1.48). The dynamic msd of H at
300K is 0.026-0.037, depending on the curves and the H model, against
0.198 of the old curves (5-8x). The C2 curves come closest in every
respect, but they are too stiff for the entropy (by 8 to 18%, 100-700K),
and come from a cell 10% too small.

### Rise of the displacements from 308 to 583K

Xu et al. 2007 refined Uiso of Ca, O and D from neutron powder data of
Ca(OD)2 (D over three sites). Their rise with temperature is free of
temperature-independent parts, and at these temperatures it is nearly
classical. Harmonic msd in the classical limit depend on the force
constants only, not on the masses, so with the same force constants for
OH and OD the rise of D tests the H curves. Quantum effects lower the
slope of the H curves by 2% (old file) to 17% (C2) against the classical
one, and less for the heavier D, so the slope of D should lie between the
two. Scaling with 1/m, as for the zero-point motion, does not apply to the
rise. D is taken as one of the three sites, and as one site (the Uiso plus
(D-D)^2/9, the spread of the sites about the 3-fold axis, from Table 4).
Slopes of straight lines through the 10 temperatures from 308 to 583K
(1e-5 Aa^2/K, msd of the data files with the curves, from
`scripts/plots.py`):

| | Ca | O | H [classical] | measured/curves: Ca, O, D |
| --- | --- | --- | --- | --- |
| measured (Uiso, D) | 4.01 | 5.02 | 8.29 (one of three sites), 10.31 (as one site) | |
| old file | 5.00 | 6.31 | 61.4 [62.3] | 0.80, 0.80, 0.14-0.17 |
| phonondb P-3m1 | 3.80 | 4.21 | 32.5 [33.7] | 1.06, 1.19, 0.25-0.31 |
| phonondb C2 | 2.80 | 3.35 | 5.62 [6.73] | 1.43, 1.50, 1.47-1.53 |
| MP | 4.02 | 4.46 | 32.8 [33.9] | 1.00, 1.12, 0.25-0.30 |

![Rise of the msd from 308K](results/plots/msd_rise.svg)

From 308 to 583K the cell volume grows by 2.1% (Table 2). The measured
rise includes the softening by expansion and other anharmonic terms,
which harmonic curves leave out, so right harmonic curves give
measured/curves at or above 1. For Ca and O these ratios are 1.8-1.9x
those of the rise from 80 to 300K of Desgranges et al. 1993, for every set
of curves: the anharmonic part is large, or the powder Uiso rise faster
than the single crystal Ueq. The Uiso of Ca alone rises by 0.0032 Aa^2
from 308 to 343K: fitted from 343K, its slope is 3.61e-5 Aa^2/K (0.72x the
old curves). Even so, the old curves rise faster than measured for all
three elements, and for H 6-7x as fast: they are too soft, as the single
crystal data show. The P-3m1 calculations fit Ca and O within the
anharmonic margin, but rise 3-4x too fast for H. The C2 curves rise
1.4-1.5x too slowly for all three, as expected from a cell 10% too small.
No set fits all three, so these data confirm the finding without settling
a replacement.

## Validation

No measured total cross sections compared. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 300K) and entropy (to
700K) against NIST-JANAF Ca-020, of the msd of each element against the
Ueq of Desgranges et al. 1993 at 80 and 300K (one H site, the model of the
uij of the file, with the Ueq of one of the split H sites in the comment)
and of Busing and Levy 1957 at 133 and 293K (on request), with the rise
of the Uiso of Xu et al. 2007 from 308 to 583K in the comments, and of the
phonon spectra, with
the three sets of curves of `output/` (phonondb P-3m1 and C2, Materials
Project) as extra data files, and the summary of `results/summary.md`.

## Open issues

- New dynamics needed: a stable phonon calculation. The INS band
  positions of Baddour-Hadjean et al. 1995 (20K) can test one: lattice
  modes from 30.6 meV, H librations at 69.4 and 84.3 meV. No measured
  VDOS was found.

## References

- L. Desgranges, D. Grebille, G. Calvarin, G. Chevrier, N. Floquet, J.-C.
  Niepce, Acta Cryst. B 49, 812 (1993),
  https://doi.org/10.1107/S0108768193003556, COD 1001768.
- L. Desgranges, G. Calvarin, G. Chevrier, Acta Cryst. B 52, 82 (1996),
  https://doi.org/10.1107/S0108768195008275
- W. R. Busing, H. A. Levy, J. Chem. Phys. 26, 563 (1957),
  https://doi.org/10.1063/1.1743345, COD 1008781.
- H. Xu, Y. Zhao, S. C. Vogel, L. L. Daemen, D. D. Hickmott, J. Solid
  State Chem. 180 (2007) 1519, https://doi.org/10.1016/j.jssc.2007.03.004
- R. Baddour-Hadjean et al., Chem. Phys. 197 (1995) 81,
  https://doi.org/10.1016/0301-0104(95)00155-H
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), tables
  Ca-020, Ca-027, H-064.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23879,
  https://mdr.nims.go.jp/datasets/f5b9281b-dded-4072-9be7-00e15e28beb5
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
