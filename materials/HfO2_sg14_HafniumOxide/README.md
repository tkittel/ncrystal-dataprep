# HfO2_sg14_HafniumOxide

## Summary

- **Cell, positions and citation replaced**: the old file cited Whittle
  et al. 2006 (COD 1528988), a study of cesium tungstate pyrochlores in
  which HfO2 is a by-phase. Its positions are those of the X-ray powder
  refinement of Hann et al. 1985, with a cell whose b is 0.26% longer than
  in other work. The new file has the single-crystal cell of Ruh and
  Corfield 1970 (COD 9013470): a=5.1156, b=5.1722, c=5.2948 Aa,
  beta=99.18 (P2_1/c, 14:b1), which equals Hann's within 0.08%, and the
  positions of the combined neutron and synchrotron X-ray refinement of
  Pathak et al. 2020 at 295K (O1 0.045 Aa from Hann's). Density from
  10.1034 to 10.1090 g/cm3 (Robie and Hemingway 1995: 10.110). Bragg cross
  sections change by 1.1% on average (0.71% from the positions alone).
- **uij added** for all 3 sites (Hf anisotropy 0.13, O1 1.20, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-352).
- **Header**: phase range (to about 2050K, where it turns tetragonal,
  instead of "0 to 1400 K"), note on the absorption of Hf, compatible
  entries, dead phonondb address, tool name and OCLIMAX authors fixed.
- VDOS curves unchanged. They are 2% too stiff against the measured
  entropy (the curves of phonondb mp-352 on NIMS MDR 4.5%). The Rietveld Uiso of Pathak
  et al. are 1.5-2.2 times their msd, but too scattered to decide.
- **For the maintainer**: the cell. Pathak et al. give a cell with a 0.2%
  smaller volume than Ruh, Hann and Adams (who agree within 0.05%). Ruh's
  is kept. With Pathak's the Bragg cross sections would change by 0.28%.
  See Structure.

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Hf-O [Aa] | Bragg, mean diff. to the new file without uij |
| --- | --- | --- | --- | --- | --- |
| new file without uij (Ruh's cell, Pathak's positions) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.021-2.236 | |
| COD 1528988 (Whittle et al. 2006), old file | 5.118 5.1857 5.2841 99.352 | 138.38 | 10.103 | 2.034-2.248 | 0.99% |
| Ruh's cell, Hann's positions | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.030-2.251 | 0.71% |
| Pathak et al. 2020 (cell and positions) | 5.11447 5.16819 5.29000 99.2109 | 138.03 | 10.129 | 2.020-2.234 | 0.28% |
| COD 9013470 (Ruh and Corfield 1970, single crystal) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.032-2.253 | 2.02% |
| Ruh's cell, positions of phonondb | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.041-2.242 | 0.98% |
| COD 4001331 (Henderson et al. 2007) | 5.1501 5.1852 5.3418 98.948 | 140.91 | 9.922 | 1.981-2.257 | 2.44% |
| mp-352 (relaxed) | 5.0942 5.1506 5.2762 99.559 | 136.52 | 10.241 | 2.030-2.238 | 1.56% |
| phonondb mp-352 (PBEsol) | 5.0773 5.1571 5.2453 99.641 | 135.40 | | | |
| new file | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.021-2.236 | 0.26% |

Hann et al. 1985 (as quoted in Table 1 of Pathak et al. 2020):
a=5.1170, b=5.1754, c=5.2915 Aa, beta=99.216, Hf (0.2755, 0.0397,
0.2080), O1 (0.0742, 0.3316, 0.3467), O2 (0.4487, 0.7581, 0.4801). COD
1528988 has the same positions, so Whittle et al. apparently took them
from the literature and refined only the cell of their by-phase. COD
4001331 is again a by-phase (of Bi2Hf2O7), with a 1.9% larger cell. It
is not listed as compatible.

The old phase range "0 to 1400 K" has no clear basis: monoclinic HfO2
turns tetragonal at about 2050K on heating (Wang et al. 2006 give an
equilibrium temperature of 2052K for the martensitic transition).

## Sources

- COD 9013470: R. Ruh, P. W. R. Corfield, J. Am. Ceram. Soc. 53, 126
  (1970), single crystal. Cell used. One overall Uiso (0.0057 Aa^2).
- S. Pathak et al., Acta Cryst. C 76, 1034 (2020): Rietveld refinements
  at 295K of synchrotron X-ray (0.5007 Aa) and neutron (1.48 Aa) powder
  data, separately and combined (Table 2). Positions of the combined
  refinement used. Uiso per site, compared. Its cell (from the
  synchrotron data) is compared. Hf occupancy 0.9979(17) (Zr impurity),
  ignored.
- COD 1528988: K. R. Whittle et al., J. Solid State Chem. 179, 512
  (2006). Old file, compared.
- R. E. Hann, P. R. Suitch, J. L. Pentecost, J. Am. Ceram. Soc. 68,
  C-285 (1985): not read, values from Table 1 of
  Pathak et al. 2020 (and Zhao and Vanderbilt 2002). Compared.
- COD 4001331: S. J. Henderson et al., Chem. Mater. 19, 1712 (2007).
  Compared.
- mp-352 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-352 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/cf4daeab-4022-461b-927b-d8a2b08666d9.
  Mesh 17x17x15, no imaginary modes. Same setting as the CIF entries
  (checked by the positions).
- Robie and Hemingway 1995: S at 298.15K (59.3 J/(K mol)) and molar
  volume (20.82 cm3). NIST-JANAF has no HfO2 table.
- EXFOR: total cross sections of natural Hf metal, Joki et al. 1961
  (11635007, 0.04-3.5 eV) and Moore 1961 (12083004, 0.6 meV-0.14 eV),
  for the absorption. No HfO2 data: searched (all processes, all
  energies) for `HFO2|HF-O2|HAFNI` (210 subentries, Hf isotopes and
  resonances. Vertebny et al. 1975 measured Hf isotopes in oxide form) and
  for `72-HF-CMP` and `8-O-CMP` (none).

## Structure

Ruh's cell with the positions of the combined refinement of Pathak et
al. 2020 (Hf 0.27490 0.04019 0.20838, O1 0.0670 0.3273 0.3428, O2
0.4512 0.7558 0.4840):

![Structures compared](results/plots/structures.svg)

The sets of positions differ mostly for O1 (in Ruh's cell):

| Positions | Hf | O1 | O2 (distance to Pathak's combined, Aa) |
| --- | --- | --- | --- |
| Pathak et al. 2020, neutron only | 0.003 | 0.005 | 0.005 |
| Hann et al. 1985 (X-ray powder) | 0.005 | 0.045 | 0.025 |
| phonondb (PBEsol) | 0.019 | 0.060 | 0.028 |
| Ruh and Corfield 1970 | 0.008 | 0.119 | 0.054 |

Pathak's O positions come from neutron data (uncertainties about 0.002
Aa, against about 0.01 Aa for Hann's X-ray powder data), and its neutron
and combined refinements agree within 0.005 Aa. They are therefore used.
Hann's O1 is off along +a, +b and +c (0.037, 0.022, 0.021 Aa), DFT's
mainly along +b (0.023, 0.054, -0.013 Aa). The DFT offset is in the
direction found for ZrO2 against the neutron data of Howard et al. 1988
(see ZrO2_sg14_Zirconia), but Hann's positions are not the neutron ones
either (O1 0.045 Aa off, DFT 0.060 Aa).

The cell is kept: Ruh's (138.30 Aa^3), Hann's (138.32) and that of the
synchrotron powder data of Adams et al. 1991 (138.36, Table 1 of Pathak
et al.) agree within 0.05% in volume, while Pathak's is 0.2% smaller
(138.03), with a, b, c shorter by 0.02, 0.08 and 0.09%. Pathak et al.
quote 138.00(16) Aa^3 of Al-Khatatbeh et al. 2010 in support, and 138.04
for Ruh and Corfield (whose cell gives 138.30). With Pathak's
cell and positions, the Bragg cross sections would change by 0.28% and
the density by +0.2% (10.129 g/cm3).

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Hf | 0.00239 0.00251 0.00273 | 0.13 |
| O1 | 0.00300 0.00387 0.00954 | 1.20 |
| O2 | 0.00345 0.00432 0.00441 | 0.24 |

They change the Bragg cross section by 0.26% on average.
`compare.check_uij` (d>0.8 Aa, 513 hkl) agrees to 1e-13. Negating the
off-diagonal uij of O gives deviations of 0.86.

## Dynamics

| | old file | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Hf at 293K [Aa^2] | 0.00296 | 0.00263 | 0.00255 | | 0.0066 (Uiso, 295K) |
| msd O at 293K [Aa^2] | 0.00527 | 0.00485 | 0.00476 | | 0.0087 (mean Uiso, 295K) |
| mean energy Hf, O [meV] | 20.3, 57.3 | 21.1, 58.1 | | | |
| S at 298.15K [J/(K mol atoms)] | 19.23 | 18.65 | | 18.69 | 19.77 (R&H) |

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

Against the entropy of Robie and Hemingway the curves of the file are 2.1%
too stiff, those of the phonondb mp-352 entry on NIMS MDR 4.5%. No measured heat
capacity table was found. Measured displacements at 295K are only Uiso
from Rietveld refinements of a strongly absorbing powder (Pathak et al.
2020, Table 2): combined Hf 0.0066(2), O1 0.0099(4), O2 0.0074(3) Aa^2,
neutron only Hf 0.0063(21), O1 0.0090(5), O2 0.0073(4) Aa^2. These are
2.1-2.2 (Hf) and 1.5-1.6 (O) times the msd of the file, and larger still
than those of phonondb. Their synchrotron values (Hf 0.0049(7)) and those
of earlier X-ray work (Hann: Hf 0.0006, O 0.005-0.010, Ruh: one overall
0.0057 Aa^2) scatter widely, so they do not decide between the curves.
The curves of the file are kept, and
`output/HfO2_sg14_HafniumOxide_phonondb.ncmat` has the phonondb curves
instead, for comparison (not proposed).

## Validation

No measured cross sections of HfO2 (EXFOR). Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Hf absorbs strongly (104.1 barn at 2200 m/s, against 9.9 barn free
scattering). NCrystal's 1/v absorption agrees with the total cross
section of Hf metal of Joki et al. within 4% from 0.04 to 0.1 eV, but the
measured values are 17% higher at 0.2 eV, 29% at 0.3 eV and 52% at 0.4
eV, in the wing of the 1.1 eV resonance of 177Hf. Moore's data are 7-13% below both. The header
notes this. The absorption physics is unchanged.

![Absorption](results/plots/absorption.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the entropy against S(298.15K) of Robie and
Hemingway 1995 (shown as calculated), of the msd of Hf and O against the
Uiso of Pathak et al. 2020 at 295K (combined refinement, and the neutron
refinement on request, with uncertainties, O the mean of O1 and O2), and
of the phonon spectra, with the phonondb variant
(`output/HfO2_sg14_HafniumOxide_phonondb.ncmat`) as an extra data file,
and the summary of `results/summary.md`. Not shown: the overall Uiso of
Ruh and Corfield (one constrained value for all atoms), and the total
cross sections of Hf metal (no data of the oxide).

## Open issues

- Cell of Ruh and Corfield (used) or of Pathak et al. 2020 (0.2% smaller
  volume), see Structure: for the maintainer.
- Hann et al. 1985 not read. Its positions are taken from COD 1528988 and
  checked against Table 1 of Pathak et al. 2020.
- At 77K and 20K NCrystal warns that the uij shape of O (O1:
  largest/smallest msd 3.17 at 293K) is only reproduced up to 2.77 and
  2.2 by the VDOS: the shapes are
  for 293K. Harmless, as for Y2SiO5.
- No heat capacity data were compared (only S at 298.15K).

## References

- R. Ruh, P. W. R. Corfield, J. Am. Ceram. Soc. 53, 126 (1970),
  https://doi.org/10.1111/j.1151-2916.1970.tb12052.x, COD 9013470.
- R. E. Hann, P. R. Suitch, J. L. Pentecost, J. Am. Ceram. Soc. 68, C-285
  (1985), https://doi.org/10.1111/j.1151-2916.1985.tb11534.x
- X. Zhao, D. Vanderbilt, Phys. Rev. B 65, 233106 (2002),
  https://doi.org/10.1103/PhysRevB.65.233106
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528988.
- S. J. Henderson et al., Chem. Mater. 19, 1712 (2007),
  https://doi.org/10.1021/cm062864a, COD 4001331.
- S. Pathak, P. Das, T. Das, G. Mandal, B. Joseph, M. Sahu, S. D. Kaushik,
  V. Siruguri, Acta Cryst. C 76, 1034 (2020),
  https://doi.org/10.1107/S2053229620013960
- D. M. Adams, S. Leonard, D. R. Russell, R. J. Cernik, J. Phys. Chem.
  Solids 52, 1181 (1991), https://doi.org/10.1016/0022-3697(91)90052-2,
  as quoted in Table 1 of Pathak et al. 2020.
- Y. Al-Khatatbeh et al., Phys. Rev. B 82, 144106 (2010),
  https://doi.org/10.1103/PhysRevB.82.144106, as quoted by Pathak et al.
  2020.
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131
- E. G. Joki, J. E. Evans, R. R. Smith, Nucl. Sci. Eng. 11, 298 (1961),
  https://doi.org/10.13182/NSE61-A26007, EXFOR 11635007.
- W. E. Moore, Bull. Am. Phys. Soc. 6, 70 (1961), EXFOR 12083004.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-352,
  https://mdr.nims.go.jp/datasets/cf4daeab-4022-461b-927b-d8a2b08666d9
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
