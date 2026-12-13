# HfO2_sg14_HafniumOxide

## Summary

- **Cell and citation replaced**: the old file cited Whittle et al. 2006
  (COD 1528988), a study of cesium tungstate pyrochlores in which HfO2 is
  a by-phase. Its positions are those of the X-ray powder refinement of
  Hann et al. 1985 (to the 3 digits quoted by Zhao and Vanderbilt 2002),
  with a cell whose b is 0.26% longer than in other work. The new file
  has the single-crystal cell of Ruh and Corfield 1970 (COD 9013470):
  a=5.1156, b=5.1722, c=5.2948 Aa, beta=99.18 (P2_1/c, 14:b1), which
  equals Hann's within 0.08%, with the same positions as before. Density
  from 10.1034 to 10.1090 g/cm3 (Robie and Hemingway 1995: 10.110).
  Bragg cross sections change by 0.36% on average.
- **uij added** for all 3 sites (Hf anisotropy 0.13, O1 1.20, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-352).
- **Header**: phase range (to about 2050K, where it turns tetragonal; was
  "0 to 1400 K"), note on the absorption of Hf, compatible entries, dead
  phonondb address, tool name and OCLIMAX authors fixed.
- VDOS curves unchanged. They are 2% too stiff against the measured
  entropy (the current phonondb curves 4.5%).
- **For the maintainer**: the positions. Ruh and Corfield's own positions
  put O1 0.11 Aa away from Hann's, and those of DFT (phonondb) put it 0.05
  Aa away, in the same direction. Hann's positions are used; see
  Structure.

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Hf-O [Aa] | Bragg, mean diff. to the new file without uij |
| --- | --- | --- | --- | --- | --- |
| new file without uij (Ruh's cell, Hann's positions) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.030-2.251 | |
| COD 1528988 (Whittle et al. 2006), old file | 5.118 5.1857 5.2841 99.352 | 138.38 | 10.103 | 2.034-2.248 | 0.36% |
| COD 9013470 (Ruh and Corfield 1970, single crystal) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.032-2.253 | 1.75% |
| Ruh's cell, positions of phonondb | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.041-2.242 | 0.70% |
| COD 4001331 (Henderson et al. 2007) | 5.1501 5.1852 5.3418 98.948 | 140.91 | 9.922 | 1.981-2.257 | 2.65% |
| mp-352 (relaxed) | 5.0942 5.1506 5.2762 99.559 | 136.52 | 10.241 | 2.030-2.238 | 1.45% |
| phonondb mp-352 (PBEsol) | 5.0773 5.1571 5.2453 99.641 | 135.40 | | | |
| new file | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.030-2.251 | 0.26% |

Hann et al. 1985 (as quoted in Table I of Zhao and Vanderbilt 2002):
a=5.117, b=5.175, c=5.291 Aa, beta=99.22, Hf (0.276, 0.040, 0.208), O1
(0.074, 0.332, 0.347), O2 (0.449, 0.758, 0.480). COD 1528988 has the same
positions with one more digit, so Whittle et al. apparently took them
from the literature and refined only the cell of their by-phase. COD
4001331 is again a by-phase (of Bi2Hf2O7), with a 1.9% larger cell; it
is not listed as compatible.

The old phase range "0 to 1400 K" has no clear basis: monoclinic HfO2
turns tetragonal at about 2050K on heating (Wang et al. 2006 give an
equilibrium temperature of 2052K for the martensitic transition).

## Sources

- COD 9013470: R. Ruh, P. W. R. Corfield, J. Am. Ceram. Soc. 53, 126
  (1970), single crystal. Cell used; one overall Uiso (0.0057 Aa^2).
- COD 1528988: K. R. Whittle et al., J. Solid State Chem. 179, 512
  (2006). Old file; positions used.
- R. E. Hann, P. R. Suitch, J. L. Pentecost, J. Am. Ceram. Soc. 68,
  C-285 (1985): not read (PAPERS_WANTED.md); values from Zhao and
  Vanderbilt 2002.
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
  resonances; Vertebny et al. 1975 measured Hf isotopes in oxide form) and
  for `72-HF-CMP` and `8-O-CMP` (none).

## Structure

Ruh's cell with Hann's positions (Hf 0.2755 0.0397 0.208, O1 0.0742
0.3316 0.3467, O2 0.4487 0.7581 0.4801, as in COD 1528988):

![Structures compared](results/plots/structures.svg)

The three sets of positions differ mostly for O1:

| Positions | Hf | O1 | O2 (distance to Hann's, Aa) |
| --- | --- | --- | --- |
| Ruh and Corfield 1970 | 0.008 | 0.107 | 0.070 |
| phonondb (PBEsol) | 0.018 | 0.047 | 0.010 |

For ZrO2 (isostructural, see ZrO2_sg14_Zirconia) the phonondb positions
differ from the neutron refinement of Howard et al. 1988 in the same way
(0.021, 0.037 and 0.009 Aa, O1 shifted along +y and -z as here), so the
DFT offset looks systematic, and Hann's positions agree with what neutron
data give for ZrO2. Ruh's single-crystal study (one overall displacement
parameter) puts O1 further out along the same direction. Hann's positions
are therefore used. A modern refinement with neutron data (Pathak et al.
2020, PAPERS_WANTED.md) would settle this; with the positions of phonondb
the Bragg cross sections would change by 0.7%.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Hf | 0.00239 0.00251 0.00273 | 0.13 |
| O1 | 0.00300 0.00387 0.00954 | 1.20 |
| O2 | 0.00345 0.00432 0.00441 | 0.24 |

They change the Bragg cross section by 0.26% on average.
`compare.check_uij` (d>0.8 Aa, 540 hkl) agrees to 1e-12; negating the
off-diagonal uij of O gives deviations of 2e2.

## Dynamics

| | old file | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Hf at 293K [Aa^2] | 0.00296 | 0.00263 | 0.00255 | | |
| msd O at 293K [Aa^2] | 0.00527 | 0.00485 | 0.00476 | | |
| mean energy Hf, O [meV] | 20.3, 57.3 | 21.1, 58.1 | | | |
| S at 298.15K [J/(K mol atoms)] | 19.23 | 18.65 | | 18.69 | 19.77 (R&H) |

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

Against the entropy of Robie and Hemingway the curves of the file are 2.1%
too stiff, those of the current phonondb entry 4.5%. No measured heat
capacity table or displacements per site were found (Ruh and Corfield
give one Uiso of 0.0057 Aa^2 for all atoms). The curves of the file are
kept; `output/HfO2_sg14_HafniumOxide.ncmat` has the phonondb curves
instead, for comparison.

## Validation

No measured cross sections of HfO2 (EXFOR). Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Hf absorbs strongly (104.1 barn at 2200 m/s, against 9.9 barn free
scattering). NCrystal's 1/v absorption agrees with the total cross
section of Hf metal of Joki et al. within 4% from 0.04 to 0.1 eV, but is
17% low at 0.2 eV, 29% at 0.3 eV and 52% at 0.4 eV, in the wing of the
1.1 eV resonance of 177Hf. Moore's data are 7-13% below both. The header
notes this; the absorption physics is unchanged.

![Absorption](results/plots/absorption.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the phonondb VDOS
curves.

## Open issues

- Positions of Hann et al. (used) or of DFT, see Structure: for the
  maintainer, ideally with Pathak et al. 2020.
- Hann et al. 1985 not read; its positions are taken from COD 1528988 and
  checked against Zhao and Vanderbilt 2002.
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
- X. Zhao, D. Vanderbilt, Phys. Rev. B 65, 233106 (2002).
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528988.
- S. J. Henderson et al., Chem. Mater. 19, 1712 (2007), COD 4001331.
- S. Pathak et al., Acta Cryst. C 76, 1034 (2020),
  https://doi.org/10.1107/S2053229620013960 (not read).
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995).
- E. G. Joki, J. E. Evans, R. R. Smith, Nucl. Sci. Eng. 11, 298 (1961),
  EXFOR 11635007.
- W. E. Moore, Bull. Am. Phys. Soc. 6, 70 (1961), EXFOR 12083004.
- A. Togo, phonondb, mp-352,
  https://mdr.nims.go.jp/datasets/cf4daeab-4022-461b-927b-d8a2b08666d9
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
