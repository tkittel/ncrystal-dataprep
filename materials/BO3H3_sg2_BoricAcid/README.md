# BO3H3_sg2_BoricAcid

A quick fix (see `docs/process.md`): the structure at room temperature,
its uij, and the header. The VDOS curves are kept: the dynamics are left
for a full pass.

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
  of the Bragg cross sections 3.5% (0.5 to 6 Aa, 293K). Total cross
  sections per atom change by less than 0.5% (B absorption and H
  incoherent scattering dominate).
- **uij added for all sites**, from the betas of Craven and Sabine, H with
  those of D: all atoms move 2.4 to 3.2 times more normal to the layers
  than in them. Whether to keep them, and for H, is a question in
  `open.json` (see Structure).
- **Header**: title (sassolite, P-1), loss of water from about 373K
  (Lonappan 1955) instead of "exists until 444K" (the melting point), the
  references with volumes and pages, the compatible entries checked again
  (COD 9014010 and 7134159 removed, see below), and a note that the VDOS
  curves are too stiff, with numbers.
- **VDOS curves unchanged**, but too stiff: msd at 293K B 0.0185, O
  0.0236, H 0.0348 Aa^2, 0.45, 0.45 and 0.58 of the measured B 0.041, O
  0.053, D 0.060 Aa^2 (Craven and Sabine). So Bragg cross sections at
  293K are 2.1 (1 Aa) to 1.26 (3 Aa) times too high. The calorimetry of
  Johnston and Kerr (1950) gives Cv 11 to 13% below Cp from 100 to 300K
  and 30% below at 20K, and phonon energies 14% (100K) to 15% (298K) lower
  from the entropy. There is no other phonon calculation (no phonondb
  entry, no Materials Project phonons for mp-23791 or for the 3T polymorph
  mp-759069).

## Review of the existing file

At 293.15K, all with the dynamics of the proposed file:

| Source | V [Aa^3] | Density | B-O, O-H [Aa] | Bragg, mean diff. to proposed |
| --- | --- | --- | --- | --- |
| proposed (Zachariasen 1954 cell, Craven 1966 positions) | 274.07 | 1.4985 | 1.366, 0.973 | |
| NCrystal 4.4.6 (Gajhede 1986, 105K, COD 9007675) | 262.90 | 1.5622 | 1.369, 0.960 | 3.50% |
| COD 9007675 (same, O1 Uiso fixed, with its uij) | 262.90 | 1.5622 | 1.369, 0.960 | 3.00% |
| COD 7134159 (X-ray, 167(90)K, H riding) | 263.17 | 1.5606 | 1.368, 0.826 | 10.99% |
| COD 9014010 (Zachariasen 1934, all z=1/4) | 273.62 | 1.5010 | 1.355, 1.351 | 11.85% |
| mp-23791 (relaxed) | 249.23 | 1.6479 | 1.369, 0.994 | 4.33% |

![Structures compared](results/plots/structures.svg)

- NCrystal 4.4.6 has the 105K structure, 4.3% denser than at room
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
  Both give Bragg cross sections 11-12% off and are not listed as
  compatible (NCrystal 4.4.6 listed them). COD 9007675 and mp-23791 are kept.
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
- COD 7134159 (S. Das, K. Yadava, C. M. Reddy and S. Saha, Chem. Commun.
  61, 17649 (2025), https://doi.org/10.1039/d4cc05586a): X-ray, uij of B
  and O.
- COD 9014010 (Zachariasen 1934), mp-23791 (CC BY 4.0).
- Z. Wu et al., Angew. Chem. Int. Ed. 61, e202200599 (2022),
  https://doi.org/10.1002/anie.202200599 (open access, CC BY 4.0): X-ray
  at 100K (Cu Ka, R 0.043) and 296K (Mo Ka, R 0.047), H riding, no
  extinction correction. Their CIF files (supporting information, fetched
  from the open access collection of PubMed Central) are in `input/`:
  cell at 296K a 7.032, b 7.045, c 6.5737 Aa, alpha 92.51, beta 101.19,
  gamma 119.814 deg, V 273.4 Aa^3.
- H. L. Johnston and E. C. Kerr, J. Am. Chem. Soc. 72, 4733 (1950),
  https://doi.org/10.1021/ja01166a107: heat capacity of boric acid from
  16.7 to 301K (Table I, 51 points, p. 4736) and the entropy from it
  (Table II), transcribed into `scripts/fetch.py`, checked twice against
  the page image, and checked for consistency: the entropy of Table II
  agrees with the integral of its Cp/T within 0.8% from 50K (0.25% at
  300K), and Table II Cp agrees with Table I within 0.3% from 50K. The
  point at 217.01K is 3% above its neighbours (as printed). They see a broad excess of
  heat capacity from about 20 to 150K, which they relate to disorder of
  the hydrogen bonds, and discuss a disorder entropy of 0.69 cal/(K mol)
  that would be missing if frozen in.
- M. A. Lonappan, Proc. Indian Acad. Sci. A 42, 10 (1955),
  https://doi.org/10.1007/BF03053556: thermal expansion tensor.
- M. Bezerra da Silva et al., J. Phys. Chem. A 122, 1312 (2018),
  https://doi.org/10.1021/acs.jpca.7b10083: source of the VDOS curves
  (CASTEP, PBE with Tkatchenko-Scheffler dispersion, DFPT at the relaxed
  cell, V 256.4 Aa^3 from its Table 1), and measured IR and Raman bands
  (Table 2).
- NIST-JANAF table B-056 (H3BO3, crystal) is not used: up to 300K it
  reproduces Table II of Johnston and Kerr (Cp 35.92, 58.74, 81.34 and S
  88.74 J/(K mol) at 100, 200, 298.15K, their values times 4.184), and
  above it is an extrapolation past the loss of water near 373K.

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
to 3e-13, and with U11 and U33 swapped the deviation is 220.

| Craven and Sabine (Aa^2) | Ueq | in the layers | normal (U33) |
| --- | --- | --- | --- |
| B | 0.0410 | 0.0278 | 0.0674 |
| O | 0.0528 | 0.0304 | 0.0977 |
| D | 0.0599 | 0.0348 | 0.1102 |

In the layers this agrees with the X-ray U of Zachariasen (0.030). Wu et
al. (2022, 296K) give the same shapes (B 0.80, O 1.34 to 1.50 in
`matutils.anisotropy`, triage) with Ueq 19% smaller (B 0.0332, O 0.0426
Aa^2).

**uij of H.** The D sites are as anisotropic as the O ones (1.16 to 1.69),
far above `matutils.ANISO_THRESHOLD`, so H gets uij too: those of D. At
room temperature the displacements of both are dominated by the motion of
whole molecules, which does not depend on the mass of H. The O-H modes
(above 80 meV) give H 0.012 Aa^2 of its msd at 293K in the VDOS of the
file, and D about 1/sqrt(2) of that, so H has about 0.004 Aa^2 more than
D, against 0.035 and 0.110 Aa^2 in and normal to the layers: the ratio of
the two changes by less than 10%. Against H without uij (the curves of
the file in both cases), the uij of H raise Bragg cross sections by 1.3
to 2.8%, and change the scattering without Bragg by -0.7% (0.5 Aa) to
+1.2% (1 Aa) at 293K, -0.6 to +2.4% at 20K. NCrystal warns at 20 and 77K
that the shape of H can not be fully reproduced in inelastic scattering
(largest over smallest msd 3.26 at 20K and 4.13 at 77K instead of 4.68),
not at 293K: at low temperature the msd of H is mostly the zero point
motion of the O-H modes, closer to isotropic. Ca(OH)2 (for Ca) has the
same warning at 20K. Keeping the uij of H, of B and O only, or none is a
question in `open.json`.

## Dynamics

The VDOS curves (digitised from Fig. 9 of Bezerra da Silva et al.) are
from DFT at the relaxed cell, V 256.4 Aa^3: 2.5% below the 105K cell and
6.5% below the room temperature one, mostly in the layer spacing (3.07
against 3.18 Aa). msd of the curves (isotropic) over the measured ones,
with the curves scaled per direction by the measured shapes, as NCrystal
does with uij:

| measured | T [K] | B mean, in, normal | O mean, in, normal | H (D) |
| --- | --- | --- | --- | --- |
| Wu 2022, X-ray | 100 | 0.42, 0.31, 0.59 | 0.45, 0.36, 0.53 | |
| Gajhede 1986, X-ray | 105 | 0.80, 0.74, 0.85 | 0.77, 0.72, 0.80 | |
| COD 7134159, X-ray | 167(90) | 0.78, 0.66, 0.91 | 0.79, 0.79, 0.78 | |
| Craven 1966, neutron | about 293 | 0.45 | 0.45 | 0.58 |
| Wu 2022, X-ray | 296 | 0.56, 0.50, 0.62 | 0.56, 0.59, 0.54 | |
| Zachariasen 1954, X-ray, in the layers | about 293 | 0.42 | 0.45 | |

Measured Ueq (Aa^2): Wu 100K B 0.0183, O 0.0211, Gajhede 105K B 0.0101,
O 0.0128, COD 7134159 B 0.0146, O 0.0181, Craven B 0.0410, O 0.0528, D
0.0599, Wu 296K B 0.0332, O 0.0426.

![msd in the layers and normal to them](results/plots/msd_layers.svg)

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![VDOS](results/plots/vdos.svg)

- At low temperature the curves give about 0.8 of the measured msd of B
  and O, in both directions. At room temperature only 0.45, so the
  difference grows with temperature, as the layers move apart.
- Against the calorimetry of Johnston and Kerr (Table II), Cv is 30%
  below Cp at 17 and 25K, 17% at 50K, 12% at 100K, 11% at 200K and 13%
  at 298K. Their entropy implies phonon energies 14.4% (100K), 15.0%
  (200K) and 14.9% (298K) lower than those of the curves. Above 100K part
  of the deficit is Cp-Cv, large here with the strong expansion. Below
  50K Cp-Cv is negligible, so the curves lack low energy modes (Cv at T
  comes mostly from phonons below a few kT), unless the excess of 20 to
  150K that Johnston and Kerr relate to disorder of the hydrogen bonds is
  not vibrational.
- The measured low temperature msd disagree: Wu et al. at 100K give B
  0.018 and O 0.021 Aa^2, 1.8 and 1.65 times Gajhede et al. at 105K. With
  Gajhede the msd grow by a factor 4 to room temperature, more than the
  2.8 of a harmonic solid, while Wu's own ratio is 1.8 to 2.0. So the
  curves are too stiff at all temperatures if Wu is right, and the
  stiffness grows with temperature if Gajhede is. The low temperature
  heat capacity, 30% above the curves at 20K, favours softer low energy
  modes, as Wu. Gajhede et al. used a multipole refinement, Wu et al. a
  spherical atom one with H riding, which can put bonding density into
  the displacements. Craven and Sabine report systematic errors (R 0.13,
  no extinction correction), and give 24% more than Wu at room
  temperature.
- **Effect on Bragg scattering.** With the curves scaled in energy (B and
  O by 0.66, H by 0.73) so that their msd at 293K are those of Craven and
  Sabine, the Bragg cross section at 293K is lower by a factor 2.08 at 1
  Aa, 1.53 at 2 Aa, 1.26 at 3 Aa, 1.15 at 4 Aa and 1.09 at 6 Aa, and the
  layer reflection (d 3.18 Aa) by 1.23. With the msd of Wu et al. at
  296K (H as Craven) the factors are about 1.8 at 1 Aa and 1.2 at 3 Aa.
  The total cross section with absorption changes by less than 2% (10B
  absorption dominates).
- A better VDOS needs DFT with van der Waals interactions (28 atoms with
  H) at the room temperature cell, or a quasi-harmonic calculation. No
  existing alternative was found.

## Validation

No measured total cross sections: EXFOR has none for boric acid (searched
for H3BO3, BO3H3, H(3)BO(3), B(OH)3 and BORIC, total cross sections below
100 eV), and absorption by 10B dominates natural boric acid. NCrystal 4.4.6
and the proposed file at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

On the validation page (`results/datalib/`):

- msd: the Ueq of B, O and D of Craven and Sabine (room temperature), of
  B and O of Wu et al. (100 and 296K) and of Gajhede et al. (105K), and on
  request of COD 7134159 (temperature doubtful, see above). 8 series
  shown, with `max_shown`. The comment gives the ratios, the effect on
  Bragg cross sections, and the anisotropy (per-axis msd are only in the
  README plot below, as the website has no plot for them).
- heat capacity: Table I of Johnston and Kerr, 16.7 to 301K.
- entropy: Table II of Johnston and Kerr, 17 to 300K.
- phonon spectra: no data.

Missing: the TOSCA spectrum of Parker (2015, open data), which shows
mostly H. No measured total cross section (see above): the summary says
so, as the website shows no cross section plot without data.

## Open issues

- Decision: keep the uij of all atoms, H with those of D (`open.json`).
- Decision: keep the VDOS curves in the quick fix (`open.json`). They are
  too stiff, by a factor 2 in msd at room temperature. A new calculation
  (DFT with dispersion corrections at the 293K cell) would settle it.
- The low temperature displacements of Gajhede et al. and Wu et al.
  disagree by a factor 1.65 to 1.8.
