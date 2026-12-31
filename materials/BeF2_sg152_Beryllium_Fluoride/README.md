# BeF2_sg152_Beryllium_Fluoride

## Summary

- **uij added** for Be (anisotropy 0.40) and F (1.10), shapes at 293K
  from phonondb (PBEsol phonons of mp-15951). Bragg cross sections change
  by 1.9% on average, and agree better with COD 4324085 with its measured
  uij (0.44% instead of 1.49%).
- Sites listed at the representative positions of COD 4324085, Be
  (.47,0,1/3) and F (.4164,.2671,.21312), instead of the equivalent
  (0,.47,2/3) and (.1493,.7329,.45355). Cell and structure unchanged.
- Header: phase range 0 to 500K (alpha to high-quartz transition,
  NIST-JANAF) instead of 0 to 827K, structure at 100K stated, the calculated
  structure COD 1537223 (with a stray "other") and mp-15951 removed from
  the compatible structures, full reference, dead phonondb address
  replaced, tool name dropped, OCLIMAX reference fixed.
- VDOS curves unchanged (checked against phonondb, NIST-JANAF and the
  neutron Ueq at ambient temperature of Wright et al. 1988: Be 0.0121, F
  0.0224 Aa^2, against msd 0.0137 and 0.0235 Aa^2 of the file at 293K).
  The X-ray displacements at 100K of COD 4324085 (2.7 times the msd) are
  too large.
- uij of Wright et al. 1988 (with the sign of U13, U23 of F corrected)
  give Bragg cross sections within 0.22% of the phonondb shapes, which are
  kept. Header: ambient neutron structure and Ueq.
- Decision for the maintainer: the 100K cell (Open issues).
- The file name has an underscore (listed in FILE_NAMES.md).

## Review of the existing file

All points of the review are confirmed:

- The compatible list had a stray "other" after COD 1537223, which is a
  calculated structure (Lacks and Gordon, Phys. Rev. B 48, 2889 (1993),
  "Crystal-structure calculations with distorted ions", a=4.688 Aa, 1.1%
  smaller): Bragg cross sections 4.2% from COD 4324085. mp-15951 (a=4.667
  Aa, 1.5% smaller) is 4.9% off. Neither is listed. The header notes
  the DFT cell.
- The structure (Ghalsasi and Ghalsasi 2011, COD 4324085, single crystal
  X-ray, R=0.019) is at 100K, which the header did not say. The header states it.
- The measured displacements at 100K (Ueq Be 0.0173, F 0.0263 Aa^2) are
  2.7 and 2.8 times the msd of the file at 100K (0.0065, 0.0094 Aa^2).
  Resolved by the neutron data of Wright et al. 1988 (see Dynamics): the
  X-ray values are too large.

Phase range: NIST-JANAF (table Be-019, scanned 4th edition) has the low
(alpha) to high quartz transition at 500K and melting at 825K. The file
describes the alpha form, so 0 to 500K (the 827K of NCrystal 4.4.6 was close to the
melting point of the high form).

## Sources

- COD 4324085, 1537223 (CC0), mp-15951 structure and phonon DOS (CC BY
  4.0, Materials Project).
- phonondb mp-15951 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f6e6320b-bd90-4fa5-aa66-d94c4c99d73b
- A. F. Wright, A. N. Fitch, A. C. Wright, J. Solid State Chem. 73, 298
  (1988), Table I: neutron powder diffraction (D1A, ILL, Rietveld, sample
  devitrified from glass), alpha form at ambient temperature: a=4.7329(1),
  c=5.1788(1) Aa in P3_221 (the enantiomorph, equivalent for powders),
  positions and uij of Be and F, R1 2.08%. Transcribed into
  `scripts/plots.py`.
- NIST-JANAF table Be-019 (BeF2, crystal and liquid), Cp per mol of BeF2.
  Cp below 300K is from the adiabatic calorimetry of Taylor and Gardner
  (8 to 300K) on quartz-type crystals.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'BEF2|BE-F2|BE F2|BERYLLIUM.?FLUOR|FLUORIDE.*BERYL'`,
  `'4-BE-CMP'`. None on BeF2.

## Structure

Alpha-quartz type (P3_121), Be 3a (.47,0,1/3), F 6c (.4164,.2671,.21312),
a=4.739, c=5.1875 Aa at 100K, density 2.3211 g/cm3. Bragg cross sections
of the structures compared (CIF files with their own uij shapes, where
given, and the dynamics of the data file):

| Entry | a [Aa] | c [Aa] | Mean difference to COD 4324085 |
| --- | --- | --- | --- |
| BeF2_sg152_Beryllium_Fluoride.ncmat (uij) | 4.739 | 5.1875 | 0.44% |
| NCrystal 4.4.6 (no uij) | 4.739 | 5.1875 | 1.49% |
| COD 1537223 (Lacks and Gordon 1993, calculated) | 4.688 | 5.185 | 4.23% |
| mp-15951 (DFT) | 4.667 | 5.183 | 4.91% |
| Wright et al. 1988 (neutron, ambient) | 4.7329 | 5.1788 | not compared |

![Structures compared](results/plots/structures.svg)

The ambient neutron cell of Wright et al. is 0.13% (a) and 0.17% (c)
smaller than the 100K X-ray cell, while alpha-quartz types expand on
heating: probably a difference of calibration (their wavelength was
calibrated with Ni). Its positions, moved to the setting of the file (z to
1/3-z), are Be x=0.4706 and F (0.4158, 0.2672, 0.2127), within 0.0006 of
the file. The 100K cell is kept (a decision for the maintainer).

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 19x19x15,
phonondb rotated by 180 degrees about c and shifted, mapped with
`phonons.match_setting`):

| Site | U11 | U22 | U33 | U12 | U13 | U23 | Anisotropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Be | 0.01347 | 0.009927 | 0.01177 | 0.0049635 | 0.0002762 | 0.0005524 | 0.40 |
| F | 0.02812 | 0.01961 | 0.02044 | 0.01634 | 0.005848 | 0.008294 | 1.10 |

For Be (site symmetry 2) U12=U22/2 and U13=U23/2 are kept exact after
rounding. The measured uij at 100K (COD 4324085) have similar shapes:
principal axes within 8 degrees for F and 15 degrees for Be (whose
measured uij are nearly isotropic), largest/smallest msd 2.5 (F) and 1.3
(Be) against 3.3 and 1.5 for phonondb. The uij change Bragg cross
sections by 1.9% on average (plot below).

The neutron uij of Wright et al. at ambient temperature, compared with
those of the file (principal msd in Aa^2, `compare_wright` in
`scripts/plots.py`):

| Site | Wright 1988 | file (phonondb) | axes apart |
| --- | --- | --- | --- |
| Be | 0.0078 0.0122 0.0164 (anisotropy 0.71) | 0.0098 0.0119 0.0147 (0.40) | 65, 65, 0 degrees |
| F | 0.0101 0.0205 0.0366 (1.18) | 0.0100 0.0195 0.0328 (1.10) | 21, 20, 11 degrees |

For F they agree well, once the signs of U13 and U23 are corrected: the
printed +0.0058 and +0.0088 Aa^2 have the opposite signs of those of the
O of SiO2 in the same table, and of COD 4324085 and phonondb moved to that
setting (`UPSTREAM_ERRORS.md`, also for the swapped labels of U12 and U13
of Be). For Be (axis 2 along
a shared), Wright et al. find the smallest displacement along c, phonondb
an intermediate one. With the uij of Wright et al. the Bragg cross
sections differ from those of the file by 0.22% on average (2.34% with
the printed signs of F, more than without uij):

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 920 hkl) with an independent sum over all atoms with
transformed uij: they agree to 3e-14. Negating the off-diagonal uij of F
gives deviations of 20.

## Dynamics

The VDOS curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic)
agree with those of the phonondb entry (retrieved 2026-12-13). The file is
a little softer:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Be | 0.01370 | 0.01255 | 0.01212 Aa^2 | 86.11 | 86.46 meV |
| F | 0.02351 | 0.02127 | 0.02077 Aa^2 | 40.49 | 40.59 meV |

Measured Ueq at ambient temperature (Wright et al. 1988, neutron): Be
0.0121, F 0.0224 Aa^2. The file is 13% (Be) and 5% (F) above, the
phonondb curves 4% above and 5% below.

The phonondb entry has 6 slightly imaginary frequencies on the
mesh (lowest -0.21 THz, out of 19x19x15x27 modes): phonopy skips them for
msd and uij, and they fall below the energy grid of the curves.

![VDOS](results/plots/vdos.svg)

The X-ray Ueq at 100K are 2.7-2.8 times the msd of both curves, and
larger than the neutron ones at ambient temperature, so they are not
thermal displacements (X-ray values of light atoms are often too large):

![msd](results/plots/msd.svg)

The VDOS curves are kept, and
`output/BeF2_sg152_Beryllium_Fluoride_phonondb.ncmat` has the phonondb
curves instead, for comparison. The measurements favour
the phonondb curves: the msd of Be of the file is 13% (3.9 sigma) above
the neutron Ueq (Wright et al. 1988, 0.0121(4) Aa^2), that of phonondb
4% above, and the JANAF entropy at 298.15K is exceeded by 1.9% (file) and
1.4% (phonondb), uncertainty 0.3%.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
3), up to the transition at 500K. At 100, 200 and 298K the file is +3.2%,
-0.5% and -2.8% off, the phonondb curves +2.9%, -0.6% and -3.0%:

![Heat capacity](results/plots/heatcapacity.svg)

No measured cross sections (EXFOR). The files of NCrystal 4.4.6 and
`results/` at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF Be-019
up to 300K (where Cp - Cv exceeds the differences between the candidates)
and of the entropy up to the transition at 500K, of the msd (Ueq) and uij
of Be and F against Wright et al. 1988 (ambient temperature taken as 293K,
without U13 and U23 of F, whose printed signs are wrong, and without the
X-ray values at 100K, which are not thermal displacements), and of the
phonon spectra, with the phonondb variant as an extra data file, and the
summary of `results/summary.md`.

## Open issues

- The cell is at 100K. The ambient neutron cell of Wright et al. 1988
  (a=4.7329, c=5.1788 Aa) is smaller, probably a calibration difference.
  Keep the 100K cell (as in the file), or use the ambient one (Bragg edges 0.13-0.17%
  shorter)? A decision for the maintainer.
- The file name has an underscore (FILE_NAMES.md).

## References

- P. Ghalsasi, P. S. Ghalsasi, Inorg. Chem. 50, 86 (2011),
  https://doi.org/10.1021/ic101248g
- D. J. Lacks, R. G. Gordon, Phys. Rev. B 48, 2889 (1993),
  https://doi.org/10.1103/PhysRevB.48.2889, COD 1537223.
- A. F. Wright, A. N. Fitch, A. C. Wright, J. Solid State Chem. 73, 298
  (1988), https://doi.org/10.1016/0022-4596(88)90113-2
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-15951,
  https://mdr.nims.go.jp/datasets/f6e6320b-bd90-4fa5-aa66-d94c4c99d73b
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem. Ref.
  Data Monograph 9 (1998), table Be-019, https://doi.org/10.18434/T42S31
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569 (OCLIMAX)
