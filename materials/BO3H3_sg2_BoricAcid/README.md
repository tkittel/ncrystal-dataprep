# BO3H3_sg2_BoricAcid

A quick fix (see `docs/process.md`): the structure at room temperature,
and the header. The VDOS curves are kept, and H gets no uij: the dynamics
are left for a full pass.

## Summary

Changes of `results/BO3H3_sg2_BoricAcid.ncmat` against
BO3H3_sg2_BoricAcid.ncmat of NCrystal 4.4.6:

- **Structure at room temperature** instead of at 105K: the cell of
  Zachariasen (1954, X-ray) and the positions of Craven and Sabine (1966,
  neutron, D3(11B)O3, D taken as H), in their setting. NCrystal 4.4.6 has
  the cell of Gajhede et al. (1986, X-ray, 105K, COD 9007675) with
  permuted axes: V 262.90 against 274.07 Aa^3, so the density drops by
  4.1% (1.5622 to 1.4985 g/cm3), and so do all macroscopic cross
  sections. Wu et al. (2022) measured V 273.4 Aa^3 at 296K (0.25% less).
- **Bragg edges**: the layer reflection (strongest) moves from 3.067 to
  3.182 Aa (+3.8%), the first edge from 6.13 to 6.36 Aa. Mean difference
  of the Bragg cross sections 2.6% (0.5 to 6 Aa, 293K). Cross sections
  per atom change by less than 0.4% (B absorption and H incoherent
  scattering dominate).
- **uij added for B and O** (6 of 14 sites), from the betas of Craven and
  Sabine: they move 2.4 to 3.2 times more normal to the layers than in
  them. H has no uij, as in NCrystal 4.4.6. Whether to keep them is a
  question in `open.json`.
- **Header**: title (sassolite, P-1), loss of water from about 373K
  (Lonappan 1955) instead of "exists until 444K" (the melting point), the
  references with volumes and pages, the compatible entries checked again
  (COD 9014010 and 7134159 removed, see below), and a note that the VDOS
  curves are too stiff, with numbers.
- **VDOS curves unchanged**, but too stiff: msd at 293K B 0.0185, O
  0.0236, H 0.0348 Aa^2, 0.45, 0.45 and 0.58 of the measured B 0.041, O
  0.053, D 0.060 Aa^2 (Craven and Sabine). The JANAF entropy implies
  phonon energies 3% (100K) to 7% (298K) lower. There is no other phonon
  calculation (no phonondb entry, no Materials Project phonons for
  mp-23791 or for the 3T polymorph mp-759069).

## Review of the existing file

At 293.15K, all with the dynamics of the proposed file:

| Source | V [Aa^3] | Density | B-O, O-H [Aa] | Bragg, mean diff. to proposed |
| --- | --- | --- | --- | --- |
| proposed (Zachariasen 1954 cell, Craven 1966 positions) | 274.07 | 1.4985 | 1.366, 0.973 | |
| NCrystal 4.4.6 (Gajhede 1986, 105K, COD 9007675) | 262.90 | 1.5622 | 1.369, 0.960 | 2.61% |
| COD 9007675 (same, O1 Uiso fixed, with its uij) | 262.90 | 1.5622 | 1.369, 0.960 | 1.74% |
| COD 7134159 (X-ray, 167(90)K, H riding) | 263.17 | 1.5606 | 1.368, 0.826 | 9.42% |
| COD 9014010 (Zachariasen 1934, all z=1/4) | 273.62 | 1.5010 | 1.355, 1.351 | 12.87% |
| mp-23791 (relaxed) | 249.23 | 1.6479 | 1.369, 0.994 | 3.75% |

![Structures compared](results/plots/structures.svg)

- NCrystal 4.4.6 has the 105K structure, 4.1% denser than at room
  temperature. The difference is thermal expansion, almost all normal to
  the layers: Lonappan (1955) measured principal expansion coefficients of
  255.9, 10.83 and -3.67 x 10^-6/K (30-80 C), the largest 8 deg 16' from
  c*, a volume coefficient of 2.6 x 10^-4/K, consistent with the mean of
  2.2 x 10^-4/K between 105K and room temperature. The layer spacing grows
  from 3.067 to 3.182 Aa (+3.8%). No sign of a phase change. Wu et al.
  (2022) give c 6.347 Aa at 100K and 6.574 Aa at 296K.
- NCrystal 4.4.6 used the axes of COD 9007675 cyclically permuted
  (a=6.3472 Aa). The proposed file is in the setting of Zachariasen and of
  COD 9007675.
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
  100 C (p. 10), so the header gives about 373K.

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
- Z. Wu et al., Angew. Chem. Int. Ed. 61, e202200599 (2022),
  https://doi.org/10.1002/anie.202200599: X-ray at 100 and 296K (Table S2
  and checkCIF reports of the supporting information: cell at 296K a
  7.032, b 7.045, c 6.5737 Aa, alpha 92.51, beta 101.19, gamma 119.814
  deg, V 273.4 Aa^3). Displacements from the triage.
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

**uij** of B and O from the betas with U_ij = b_ij / (2 pi^2 a*_i
a*_j). Table 3 gives the form exp(-(b11 h^2 + .. + b12 hk + ..)), but only
the usual form, with 2 b12 hk etc., reproduces the rms amplitudes of Table
6 (within 0.006 Aa, the other one makes the middle axis 0.03-0.05 Aa too
large). The tilts of the largest axis to c* agree within 5 deg, except for
O(2) (20 deg against 7). `compare.check_uij` (d>0.5 Aa, 3956 hkl) agrees
to 3e-13, and with U11 and U33 swapped the deviation is 160.

| Craven and Sabine (Aa^2) | Ueq | in the layers | normal (U33) |
| --- | --- | --- | --- |
| B | 0.0410 | 0.0278 | 0.0674 |
| O | 0.0528 | 0.0304 | 0.0977 |
| D | 0.0599 | 0.0348 | 0.1102 |

In the layers this agrees with the X-ray U of Zachariasen (0.030). Wu et
al. (2022, 296K) give the same shapes (B 0.80, O 1.34 to 1.50 in
`matutils.anisotropy`, triage) with Ueq about 20% smaller (B 0.033, O
0.043 Aa^2). The D sites are as anisotropic as the O ones, but H gets no
uij: the dynamics of H are left for a full pass.

## Dynamics

The VDOS curves (digitised from Fig. 9 of Bezerra da Silva et al.) are
from DFT at the relaxed cell, V 256.4 Aa^3: 2.5% below the 105K cell and
6.5% below the room temperature one, mostly in the layer spacing (3.07
against 3.18 Aa). msd of the curves (isotropic) over the measured ones,
with the curves scaled per direction by the measured shapes, as NCrystal
does with uij:

| measured | T [K] | B mean, in, normal | O mean, in, normal | H (D) |
| --- | --- | --- | --- | --- |
| Gajhede 1986, X-ray | 105 | 0.80, 0.74, 0.85 | 0.77, 0.72, 0.80 | |
| COD 7134159, X-ray | 167(90) | 0.78, 0.66, 0.91 | 0.79, 0.79, 0.78 | |
| Craven 1966, neutron | about 293 | 0.45 | 0.45 | 0.58 |
| Wu 2022, X-ray (triage) | 296 | 0.56 | 0.56 | |
| Wu 2022, X-ray (triage) | 100 | 0.43 | 0.45 | |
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
- The measured low temperature msd disagree: Wu et al. at 100K give B
  0.018 and O 0.021 Aa^2, 1.7 to 1.8 times Gajhede et al. at 105K. With
  Gajhede the msd grow by a factor 4 to room temperature, more than the
  2.8 of a harmonic solid, while Wu's own ratio is 1.8 to 2.1. So the
  curves are too stiff at all temperatures if Wu is right, and the
  stiffness grows with temperature if Gajhede is. Craven and Sabine report
  systematic errors (R 0.13, no extinction correction), and give 20% more
  than Wu at room temperature.
- A better VDOS needs DFT with van der Waals interactions (28 atoms with
  H) at the room temperature cell, or a quasi-harmonic calculation. No
  existing alternative was found.

## Validation

No measured total cross sections: EXFOR has none for boric acid (searched
for H3BO3, BO3H3, H(3)BO(3), B(OH)3 and BORIC, total cross sections below
100 eV), and absorption by 10B dominates natural boric acid. NCrystal 4.4.6
and the proposed file at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

On the validation page (`results/datalib/`): the Ueq of B, O and D of
Craven and Sabine, and the heat capacity and entropy of NIST-JANAF table
B-056 from 100 to 400K (an evaluation, so marked as calculated).

Missing: the Ueq of Wu et al. at 100 and 296K (their CIFs, CCDC 2122545
and 2122546, are not in the folder), and the TOSCA spectrum of Parker
(2015, open data), which shows mostly H. The calorimetry of Johnston and
Kerr (1950) behind JANAF below room temperature would replace the
evaluation in a full pass.

## Open issues

- Decision: keep the uij of B and O (`open.json`).
- Decision: keep the VDOS curves in the quick fix (`open.json`). They are
  too stiff, by a factor 2 in msd at room temperature. A new calculation
  (DFT with dispersion corrections at the 293K cell) would settle it.
- The low temperature displacements of Gajhede et al. and Wu et al.
  disagree by a factor 1.7 to 1.8.
