# CaO2H2_sg164_CalciumHydroxide

## Summary

- **Structure unchanged** (Desgranges et al. 1993, COD 1001768, neutron:
  a=3.589, c=4.911 Aa, O z=0.7663, H z=0.5744, H on the 3-fold axis).
- **uij added** for all sites, as measured (same entry): H strongly
  flattened (U11 0.051, U33 0.0157 Aa^2), anisotropy Ca 1.35, O 0.27, H
  0.90. Mean difference of the Bragg cross sections to the old file 5.1%
  (293K), mainly from H.
- **Header**: title typo fixed ("Ca(HO)2" -> Ca(OH)2, portlandite), phase
  range corrected ("0 to 853K" -> decomposes into CaO and water vapour at
  about 790K under 1 bar of water vapour, NIST-JANAF), all authors and the
  DOI of the reference added, dead phonondb address replaced, OCLIMAX
  authors fixed, a note that the VDOS curves are much too soft.
- **VDOS curves unchanged** (policy of this batch), but badly wrong: msd at
  293K H 0.193, O 0.0197, Ca 0.0152 Aa^2 against Ueq 0.039-0.041, 0.009-0.010
  and 0.008-0.011 (neutron), i.e. 4.7-4.9x for H; the JANAF entropy implies
  phonon energies 7-10% higher (100-700K).
- **Nothing proposed**: all phonon calculations found are unstable. A stable
  calculation (e.g. with van der Waals corrections, at the measured cell)
  or measured INS data are needed.

## Review of the existing file

At 293.15K, all with the dynamics of the new file:

| Source | a, c [Aa] | V [Aa^3] | Density | Ca-O, O-H [Aa] | Bragg, mean diff. to COD 1001768 |
| --- | --- | --- | --- | --- | --- |
| COD 1001768 (Desgranges 1993, neutron), new file | 3.589 4.911 | 54.78 | 2.2458 | 2.369, 0.942 | |
| old file (same structure, no uij) | 3.589 4.911 | 54.78 | 2.2458 | 2.369, 0.942 | 5.05% |
| COD 1008781 (Busing and Levy 1957, neutron) | 3.5918 4.9063 | 54.82 | 2.2445 | 2.371, 0.936 | 0.78% |
| COD 1000045 (Busing and Levy 1957) | 3.5862 4.8801 | 54.35 | 2.2636 | 2.366, 0.944 | 5.09% (no uij) |
| COD 1529752 (Chaix-Pluchery 1987) | 3.5956 4.928 | 55.18 | 2.2299 | 2.375, 0.941 | 5.74% (no uij) |
| COD 9000113 (Henderson 1962, 298K) | 3.5925 4.905 | 54.82 | 2.2442 | 2.368, 0.907 | 6.64% (no uij) |
| COD 7020138 (Nielsen 2012, 298K) | 3.5925 4.9082 | 54.86 | 2.2428 | 2.420, 0.842 | 10.09% |
| mp-23879 (relaxed, 3x larger cell, H off the axis) | 6.214 4.8088 | 107.18 | 2.2958 | 2.369, 0.966 | 4.85% |

![Structures compared](results/plots/structures.svg)

The structure is kept: it is a neutron refinement, and agrees with
Busing and Levy (also neutron) within 0.8% once both have their uij. The
entries without uij differ by about 5%, mostly as the strong anisotropy
of H is missing. The compatible entries are kept as they were (COD
1000045, 1008781, 1529752, mp-23879). COD 7020138 (O-H 0.84 Aa) and
9000113 (an NMR study) are not listed. COD 1001787 (same paper, H split
over three sites) is not compared: its H uij do not obey the site
symmetry of the listed position (`UPSTREAM_ERRORS.md`).

Review findings, checked:

- H msd 0.193 Aa^2 at 293K: confirmed (0.1934); Ueq 0.039 (Desgranges)
  and 0.041 (Busing and Levy), so 4.7-4.9x. O and Ca are 2.0-2.2x and
  1.4-2.0x.
- Unstable DFT: confirmed for all calculations found (below).
- Typo "Ca(HO)2": fixed.
- The phase range "0 to 853K" is not supported by NIST-JANAF: from tables
  Ca-020, Ca-027 and H-064, the Gibbs energy of Ca(OH)2 -> CaO + H2O(g)
  (1 bar) is zero at 794K (`review.decomposition_temperature`). Under lower
  water vapour pressures it decomposes at lower temperatures.

## Sources

- COD 1001768: L. Desgranges, D. Grebille, G. Calvarin, G. Chevrier, N.
  Floquet, J.-C. Niepce, Acta Cryst. B 49, 812 (1993). Neutron (from COD
  2101033, an entry of the same paper). Temperature not given in COD.
  Structure and uij used. Ueq Ca 0.0076, O 0.0090, H 0.0392 Aa^2.
- COD 1008781: W. R. Busing, H. A. Levy, J. Chem. Phys. 26, 563 (1957),
  neutron, anisotropic B. Ueq Ca 0.0112, O 0.0101, H 0.0413 Aa^2.
- COD 1000045, 1529752, 9000113, 7020138: compared only.
- mp-23879 (CC BY 4.0): CIF, and force constants (pheasy, PBE): 32
  imaginary modes (lowest -0.95 THz), soft modes at 2.7 meV (K) and 3.7
  meV (A).
- phonondb mp-23879 (P-3m1, A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f5b9281b-dded-4072-9be7-00e15e28beb5.
  1246 imaginary modes (lowest -3.74 THz).
- phonondb mp-626644 (C2, H off the axis):
  https://mdr.nims.go.jp/datasets/5b9a8d57-0582-41cf-8eab-46698beb0ff2.
  1288 imaginary modes (lowest -3.59 THz), volume 49.6 Aa^3 per formula
  unit against 54.8 measured.
- NIST-JANAF tables Ca-020 (Ca(OH)2), Ca-027 (CaO), H-064 (H2O gas).

All phonopy analyses symmetrise the force constants first (without, the
thermal displacements fail) and leave out the imaginary modes.

## Structure

**uij** (Aa^2, CIF convention, U11 U22 U33 U12, U13=U23=0) of COD 1001768:

| Site | uij | Anisotropy |
| --- | --- | --- |
| Ca (1a, -3m.) | 0.0042 0.0042 0.0145 0.0021 | 1.35 |
| O (2d, 3m.) | 0.0082 0.0082 0.0106 0.0041 | 0.27 |
| H (2d, 3m.) | 0.051 0.051 0.0157 0.0255 | 0.90 |

`compare.check_uij` (d>0.5 Aa, 918 hkl) agrees to 3e-13; with U11 and
U33 of H swapped the deviation is 3.7.

## Dynamics

| | old file | phonondb P-3m1 | phonondb C2 | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd H at 293K [Aa^2] | 0.193 | 0.114 | 0.029 | 0.140 | 0.039, 0.041 |
| msd O at 293K [Aa^2] | 0.0197 | 0.0132 | 0.0109 | 0.0158 | 0.0090, 0.0101 |
| msd Ca at 293K [Aa^2] | 0.0152 | 0.0113 | 0.0086 | 0.0147 | 0.0076, 0.0112 |
| phonon energies from S, 100-700K | +6.6 to +9.8% | -1.6 to +3.1% | -1.9 to -16.5% | -1.0 to +3.0% | |

(Measured: Ueq of Desgranges 1993 and Busing and Levy 1957, plotted at
293K as their temperatures are not given in COD.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves start at 5.0 meV, and 71% of their H msd comes from below
10 meV: they include the soft (partly unstable) H librations of the
calculation. The current P-3m1 calculations of phonondb and MP match the
entropy better, but still give 3x the measured H msd, and leave out many
imaginary modes. The C2 cell of phonondb is 10% too small and too stiff.
None is good enough to replace the old curves. `output/` has data files
with the three sets of curves, for the comparisons only.

## Validation

No measured total cross sections compared. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity (Ca-020).

## Open issues

- New dynamics needed: a stable phonon calculation, or INS data (e.g. a
  measured VDOS) to validate one (`PAPERS_WANTED.md`).
- The temperatures of the Desgranges 1993 entries (COD 1001768, 1001787)
  are not given in COD, and the paper was not read (`PAPERS_WANTED.md`).

## References

- L. Desgranges, D. Grebille, G. Calvarin, G. Chevrier, N. Floquet, J.-C.
  Niepce, Acta Cryst. B 49, 812 (1993),
  https://doi.org/10.1107/S0108768193003556, COD 1001768.
- W. R. Busing, H. A. Levy, J. Chem. Phys. 26, 563 (1957), COD 1008781.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), tables
  Ca-020, Ca-027, H-064.
- A. Togo, phonondb, mp-23879,
  https://mdr.nims.go.jp/datasets/f5b9281b-dded-4072-9be7-00e15e28beb5
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
