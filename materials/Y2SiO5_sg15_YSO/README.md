# Y2SiO5_sg15_YSO

## Summary

- **Cell replaced**: the old file had an early DFT (PBE) cell of mp-3520,
  4.4% too large in volume. The new file has the measured cell of Maksimov
  et al. 1970 (COD 1542007): a=14.402, b=6.721, c=10.410 Aa,
  beta=122.201 (C2/c, 15:b1). Density from 4.267 to 4.454 g/cm3
  (literature 4.44-4.45). Bragg edges about 1.2% shorter in wavelength
  (first edge, (200), from 12.333 to 12.187 Aa).
- **Positions** from the PBEsol phonon calculation of phonondb (mp-3520),
  rounded to 4 decimals. With them the Bragg cross sections agree with
  COD 1542007 within 0.56% on average (old file 2.76%).
- **uij added** for all 8 sites (monoclinic, all sites anisotropic: 0.44 to
  1.51), shapes at 293K from the same phonondb calculation.
- Header: phase notes (X2 form, metastable at room temperature), the
  wrong "also compatible" entries replaced, dead phonondb address, tool
  name and OCLIMAX authors fixed.
- VDOS curves unchanged (the current phonondb curves give 20-25% smaller
  msd: a decision for the maintainer, see Dynamics). The only measured
  heat capacity (Sun et al. 2009, from 473K) can not tell them apart.

## Review of the existing file

The old file was the MP structure of 2018 (PBE relaxation, V=890.0 Aa^3,
density 4.267), listed as compatible with COD 1001838 and COD 1542007.
Neither agrees with it:

| Source | V [Aa^3] | Density | Si-O [Aa] | Y-O shortest | Bragg, mean diff. to COD 1542007 |
| --- | --- | --- | --- | --- | --- |
| COD 1542007 (Maksimov et al. 1970) | 852.7 | 4.454 | 1.623-1.655 | 2.152 | |
| COD 1001838 (Michel et al. 1967) | 885.3 | 4.290 | 1.505-1.726 | 2.062 | 4.16% |
| old file (mp-3520, 2018 PBE) | 890.0 | 4.267 | 1.634-1.663 | 2.224 | 2.76% |
| mp-3520 (current) | 858.4 | 4.424 | 1.616-1.646 | 2.207 | 0.88% |
| phonondb mp-3520 (PBEsol) | 847.6 | 4.481 | | | |
| new file | 852.7 | 4.454 | 1.623-1.657 | 2.198 | 1.08% (0.56% without uij) |

COD 1001838 (R=0.114) has a 3.8% larger cell and implausible Si-O
distances (1.505 and 1.726 Aa). That is likely the paper itself, not an
error of COD, so it is not listed in UPSTREAM_ERRORS.md. It is dropped
from the header. mp-3520 (current relaxation) is kept as compatible.

The phase range 0 to 2343K is kept. The literature melting points range
from about 1950 to 2070C (2343K is 2070C), see Open issues.

## Sources

- COD 1542007: B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V.
  Belov, Kristallografiya 15, 926 (1970), in setting I2/a (a=10.41,
  b=6.721, c=12.49 Aa, beta=102.65). Cell used.
- COD 1001838: Michel et al., C. R. Acad. Sci. Paris B 264, 397 (1967).
  Compared only.
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009): Cp of a
  sintered polycrystal (98% dense, 3 mol% LiYO2 added), laser flash
  against graphite, about 470 to 1170K. The points are only in Fig. 4.
  The fit Eq. (4), Cp = 177.48 + 29.68e-3 T - 59.2e5 T^-2 J/(mol K), is
  compared. No uncertainties given.
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021): DFT (PBE) cell, 3.3% too large, no positions. Its Table
  2 quotes the single-crystal cell of O'Bryan et al. 1988 (a=14.37,
  b=6.71, c=10.40 Aa, beta=122.19, V=848.65 Aa^3, 0.5% below the cell
  used), not used (O'Bryan et al. not read).
- mp-3520 (CC BY 4.0), CIF and phonon DOS (pheasy).
- phonondb mp-3520 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b.
  Mesh 15x15x9, 8 slightly imaginary modes (lowest -0.224 THz), ignored.
- EXFOR: no data. Searched for Y2SiO5, YSO, yttrium silicate,
  orthosilicate, Y and Si compound targets (only SiC and Er2O3 found).

## Structure

The Maksimov cell with the phonondb positions. The 15:b1 setting (C 1 2/c
1) is that of the old file. Positions of the old file in the Maksimov
cell would also do (0.76%), but give too short Si-O distances (mean 1.624
Aa against 1.635 measured). The phonondb positions give 1.642:

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Y1 | 0.00424 0.00496 0.00705 | 0.52 |
| Y2 | 0.00408 0.00501 0.00883 | 0.80 |
| Si | 0.00359 0.00512 0.00571 | 0.44 |
| O1 | 0.00487 0.00634 0.00847 | 0.55 |
| O2 | 0.00444 0.00774 0.02119 | 1.51 |
| O3 | 0.00489 0.00850 0.01038 | 0.69 |
| O4 | 0.00575 0.00759 0.01634 | 1.07 |
| O5 | 0.00445 0.00804 0.01380 | 1.07 |

The uij change the Bragg cross section by 0.59% on average:

![uij compared](results/plots/uij.svg)

They belong to the listed positions: `compare.check_uij` (structure
factors of NCrystal against a sum over all 64 atoms with the uij
transformed by the operations of spglib, d>0.8 Aa, 1651 hkl) agrees to
3e-12. Negating the off-diagonal uij of O gives deviations of 1.4e3.

## Dynamics

The curves of the file (phonondb of 2018, PBE, with OCLIMAX, by K. Ramic)
have nearly the same shape as those of the current phonondb entry
(PBEsol), but a little more weight below about 15 meV:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00701 | 0.00569 | 0.00569 Aa^2 | 22.17 | 23.30 meV |
| Si | 0.00598 | 0.00481 | 0.00481 Aa^2 | 70.21 | 71.68 meV |
| O | 0.01072 | 0.00883 | 0.00885 Aa^2 | 54.65 | 55.90 meV |

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The file is softer, as expected of the larger PBE cell. No measured
ADPs or neutron spectra of Y2SiO5 were found to decide between them. The
only measured heat capacity starts at 473K (Sun et al. 2009), where the
Cv of the two differ by 0.5% (172.3 and 171.4 J/(K mol Y2SiO5)), and by
0.3% or less above 673K:

![Heat capacity](results/plots/heatcapacity.svg)

Against the fit of Sun et al., both are 4% above Cp at 473K (Cp must
exceed Cv, so the low end of the data is doubtful), within 0.2% at 673K,
and 3 and 5% below at 873 and 1073K (Cp - Cv and anharmonicity).
The curves are kept. `output/Y2SiO5_sg15_YSO.ncmat` has the phonondb
curves instead, for comparison (not proposed). The MP (pheasy) total VDOS
is shown as a third calculation.

## Validation

No measured cross sections (EXFOR) or other data. Old and new file at
293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the phonondb VDOS
curves.

## Open issues

- VDOS curves of the file or of the current phonondb entry (20-25%
  smaller msd at 293K): for the maintainer.
- No modern refinement with positions and displacements, and no heat
  capacity below 470K, were found (see PAPERS_WANTED.md).
- Melting point (2343K) and the X1 to X2 transition (about 1190C) are not
  verified against a primary source. Sun et al. 2009 quote a melting
  point of 1950C (2223K) from Levin et al. 1969, and about 1173K for the
  transition.
- The file name uses an acronym (see FILE_NAMES.md).
- At 20K NCrystal warns that the uij shape of O (O2: largest/smallest msd
  4.78 at 293K) is only reproduced up to 4.07 by the VDOS: the shapes are
  for 293K. Harmless, as for MgD2.

## References

- B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V. Belov,
  Kristallografiya 15, 926 (1970), COD 1542007.
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009),
  https://doi.org/10.1016/j.jeurceramsoc.2008.07.026
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021), https://doi.org/10.1016/j.mechmat.2020.103739
- A. Togo, phonondb, mp-3520,
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
