# KOH_sg4_PotassiumHydroxide

A quick fix (see `docs/process.md`): cell, positions, uij and header.

## Summary

Changes of `results/KOH_sg4_PotassiumHydroxide.ncmat` against
KOH_sg4_PotassiumHydroxide.ncmat of NCrystal 4.4.6:

- **Cell**: the measured cell at 294K of Jacobs et al. 1985 (single
  crystal X-ray, a=3.957(5), b=3.995(1), c=5.742(2) Aa, beta=103.93(8))
  instead of the DFT cell of mp-626716 (3.909, 3.977, 5.507 Aa,
  beta=109.98). Volume +9.5%, density from 2.3153 to 2.1150 g/cm3,
  so cross sections per volume 8.7% lower. First Bragg edges from 10.352
  ((001)), 7.348 and 7.280 Aa to 11.146, 7.681 ((100)) and 7.184 Aa
  ((10-1)).
- **Positions**: K and O of Jacobs et al. (K 0.1718, 1/4, 0.2876, O
  0.3194, 1/4, 0.7699) instead of the DFT positions. H half occupied on
  each side of the mirror plane through K and O, as in the neutron study
  of KOD by Mach et al. 1987, at their O-D vector from O (O-H 0.964 Aa).
  The space group is P2_1/m (`11:b`, `@ATOMOCCUPANCIES H 1/2`) instead
  of P2_1 (`4:b`), so the file name no longer gives the space group
  (proposal for FILE_NAMES.md: KOH_sg11_PotassiumHydroxide.ncmat). O-O
  3.346 Aa (DFT positions: 2.916 in the DFT cell, 3.059 in the measured
  one). The Bragg cross sections change by 25.6% on average (0.5 to 12
  Aa) against NCrystal 4.4.6: 20.5% from the positions alone.
- **uij** added for K, O and H: shapes of K and O measured by Jacobs et
  al. at 294K, of H at 293K from the PBEsol phonons of phonondb
  (mp-626716). They change the Bragg cross sections by 0.48% on average
  (0.37% against the DFT shapes of phonondb for K and O).
- **Header**: title with P2_1/m, phase range 227 to 517K (was 0 to
  500K) with the phases below and above, structure reference (Jacobs et
  al.) with DOI and temperature, the H positions and their source, the
  thermal expansion (volume +6.2% from 227 to 498K), the dead phonondb
  address replaced, OCLIMAX authors fixed (no Kolesnikov), the
  Materials Project address (mp-626716, with its volume), a note on the
  space group in the file name, notes on the measured msd and heat
  capacity (Cv above Cp from 20 to 77K), six references. The claim that
  the structure is compatible with Ibers et al. 1960 is replaced by the
  measured structure.
- VDOS curves unchanged (same numbers, reformatted by `NCMATComposer`).
  Total cross sections per atom change by +0.2% at 1 and 4 Aa (293.15K)
  apart from the Bragg edges.

Diff of the data lines against NCrystal 4.4.6: `@CELL` (lengths 3.957
3.995 5.742, beta 103.93), `@SPACEGROUP` 11:b (was 4:b), `@ATOMSITES` (K
.1718 1/4 .2876, O .3194 1/4 .7699, H .4274 .1799 .9313, all with uij),
`@ATOMOCCUPANCIES H 1/2` (new), VDOS numbers unchanged.

## Review of the existing file

The file of NCrystal 4.4.6 was mp-626716 as converted by
NCrystal.cifutils, said to be "compatible with" Ibers et al. 1960. It is
not, beyond the space group of Ibers et al.:

| Source | a | b | c [Aa] | beta | V [Aa^3] | Density |
| --- | --- | --- | --- | --- | --- | --- |
| Jacobs et al. 1985 (single crystal X-ray, 294K) | 3.957 | 3.995 | 5.742 | 103.93 | 88.10 | 2.115 |
| Jacobs et al. 1985, Table 4 (Guinier, 298K) | 3.954 | 4.000 | 5.756 | 103.55 | 88.50 | 2.105 |
| Ibers et al. 1960 (X-ray, RT) | 3.95 | 4.00 | 5.73 | 103.6 | 88.00 | 2.117 |
| Mach et al. 1987 (KOD, neutrons, 300K) | 3.965 | 3.999 | 5.728 | 104.23 | | |
| NCrystal 4.4.6 (mp-626716, DFT) |
 3.909 | 3.977 | 5.507 | 109.98 | 80.48 | 2.315 |

Phases (Gurvich et al. 1997, Table 1 and section 2.1): P2_1/a with
antiferroelectric order of H below 226.7K, P2_1/m from 226.7 to 517K
(beta-KOH, this phase), cubic Fm-3m from 517K to the melting point at
679K. So "0 to 500K" was wrong at both ends.

Space group and H. Ibers et al. chose P2_1 (H ordered along the zigzag
chains of O) on infrared evidence, and did not locate H (positions of K
and O only, within 0.003 of those of Jacobs et al.). Jacobs et al. refined KOH in P2_1/m (X-rays, H not located).
Mach et al. 1987 (neutron powder diffraction of KOD at 300K, read) find
D half occupied on 4f, on either side of the mirror plane (R=5.6%). The
ordered model P2_1 gives R=7.9% and B(D)=5.3(7) Aa^2, and O-O 3.43(6) Aa
makes a hydrogen bond unlikely. Infrared and Raman spectra need a centre
of symmetry. Gurvich et al. 1997 give P2_1/m too. So the file is
P2_1/m, and H ordered as in Ibers et al. is shown as a candidate
(`output/KOH_sg4_PotassiumHydroxide_ordered.ncmat`, Bragg 3.1% different
on average).

H position. Mach et al. give O (0.332, 1/4, 0.754) and D (0.441, 0.180,
0.916) in their cell (O-D 0.97(2) Aa, D-O-D 34 degrees). O of KOD is
0.06 Aa away from O of Jacobs et al. (O-O 3.45 in KOD against 3.35 Aa
in KOH: deuteration lengthens such bonds). The D coordinates in the cell
of Jacobs et al. would give O-H 0.905 Aa, so H is placed at the
Cartesian O-D vector of Mach et al. from O of Jacobs et al.: (0.4274,
0.1799, 0.9313), O-H 0.964 Aa, O-H...O 2.464 Aa, H-H 0.560 Aa (the two
half occupied positions).

Distances (Aa):

| Structure | K-O | O-O | O-H |
| --- | --- | --- | --- |
| `results/` (Jacobs et al., H of Mach et al.) | 2.689, 2.751 (2), 2.911 (2), 3.164 | 3.346 | 0.964 |
| DFT positions in the same cell | 2.778 to 3.152 | 3.059 | 1.029 |
| NCrystal 4.4.6 | 2.673 to 3.120 | 2.916 | 0.978 |
| Mach et al. (KOD, Table 4) | 2.57, 2.83 (4), 3.27 | 3.45 | 0.97 |

## Sources

- H. Jacobs, J. Kockelkorn and Th. Tacke, Z. Anorg. Allg. Chem. 531
  (1985) 119, https://doi.org/10.1002/zaac.19855311217 (read): Table 2
  (cell at 294K, MoKa, R=0.047), Table 3 (positions, U of K and O, the
  positions of Ibers et al. for comparison), Table 4 (cell from 108 to
  498K). Typed into `scripts/produce.py` and `scripts/plots.py`, checked
  against the page image.
- B. Mach, H. Jacobs and W. Schaefer, Z. Anorg. Allg. Chem. 553 (1987)
  187, https://doi.org/10.1002/zaac.19875531022 (read): Table 3 (KOD at
  300K: cell, positions, B of K, O and D), Table 4 (distances), the
  comparison with P2_1.
- J. A. Ibers, J. Kumamoto and R. G. Snyder, J. Chem. Phys. 33 (1960)
  1164, https://doi.org/10.1063/1.1731351 (read): cell, positions of K
  and O, P2_1 from infrared spectra.
- M. A. White, A. Perrott, D. Britten and M. J. M. van Oort, J. Chem.
  Phys. 89 (1988) 4346, https://doi.org/10.1063/1.454819 (read): Table I,
  Cp of KOH in units of R (129 points, 17 to 342K, typed into
  `scripts/plots.py` and checked against the page image), sample with
  2.8 mass% carbonate, accuracy within 1%.
- L. V. Gurvich et al., J. Phys. Chem. Ref. Data 26 (1997) 1031,
  https://doi.org/10.1063/1.555996: phases and temperatures, entropy at
  100, 200 and 298.15K (Table 10). Its Table 2 of the data of White et
  al. has 73.27K for the point at 72.27K, and a point (226.70K, 78.15
  J/(K mol)) not in Table I of White et al. (UPSTREAM_ERRORS.md).
- T. J. Bastow, M. M. Elcombe and C. J. Howard, Solid State Commun. 59
  (1986) 257, https://doi.org/10.1016/0038-1098(86)90403-5: the low
  temperature phase.
- mp-626716 (positions compared) and mp-642817 (low temperature phase,
  compared), CC BY 4.0.
- phonondb (A. Togo, PBEsol, CC BY 4.0): mp-626716
  https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483
  (uij of H used, VDOS compared), its files of 2018-04-17 (source of the
  VDOS curves of the file, as archived at
  https://github.com/WMD-group/phonondb, same force constants), mp-642817

  https://mdr.nims.go.jp/datasets/ad6fbcd4-551a-4424-8329-e8fcbf9c9eba.
- MP phonon DOS (pheasy) of mp-642817 (none exists for mp-626716).
- EXFOR: no thermal data. Searched for KOH, KOD, potassium hydroxide and
  K compound targets: only MeV reactions on KOH and KCl samples.

## Structure

Bragg cross sections at 293.15K of the structures compared, all with the
dynamics of `results/`:

![Structures compared](results/plots/structures.svg)

| Structure | mean difference of Bragg to `results/` (0.5 to 12 Aa) |
| --- | --- |
| without uij | 0.23% |
| H ordered (P2_1) | 3.12% |
| DFT positions in the same cell | 20.5% |
| NCrystal 4.4.6 | 25.6% |
| mp-642817 (low temperature phase) | 23.4% |

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS). K and O: the measured U of Jacobs et al. at 294K (Table 3,
uncertainties 1 to 3%, U12=U23=0 by the site symmetry m), which belong to
the listed positions (same cell, same setting). H: phonopy at 293K on
phonondb mp-626716 (X-rays do not locate H, and Mach et al. give only an
isotropic B of D). Measured shapes rather than DFT ones, because:

- the measurement is of the room temperature phase itself (single
  crystal, R=0.047), with small uncertainties, while phonondb is a
  harmonic calculation of a structure with ordered H, a model of this
  phase which the neutron data reject;
- the DFT shapes differ beyond those uncertainties: as NCrystal scales
  them (Ueq = msd of the VDOS at 294K), U33 of K and O come out 24 and
  31% below the measured values, and O gets its largest displacement
  along a instead of nearly along c (anisotropy, largest/smallest
  principal msd - 1, in the cell of the file: K 0.52 and O 0.58
  measured, 0.29 and 0.35 with the DFT uij);
- Bragg intensities depend on the displacements as measured, static
  disorder included.

| Aa^2, at 294K as NCrystal scales the file | U11 | U22 | U33 | U13 |
| --- | --- | --- | --- | --- |
| K, file (measured shape) | 0.0206 | 0.0188 | 0.0308 | 0.0080 |
| K, with the DFT shape | 0.0231 | 0.0228 | 0.0249 | 0.0088 |
| K, measured | 0.0218(2) | 0.0199(2) | 0.0327(2) | 0.0085(2) |
| O, file (measured shape) | 0.0222 | 0.0241 | 0.0376 | 0.0053 |
| O, with the DFT shape | 0.0337 | 0.0242 | 0.0282 | 0.0098 |
| O, measured | 0.0242(8) | 0.0263(9) | 0.041(1) | 0.0058(8) |

The file is 6% (K) and 8% (O) below the measured values in every
component, as its msd is below the measured Ueq. The uij change the
Bragg cross sections by 0.48% on average, the DFT shapes of K and O
instead of the measured ones by 0.37%.

phonopy at 293K, as msd per principal axis (Aa^2):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| K | 0.01720 0.01728 0.01881 | 0.09 |
| O | 0.01686 0.01972 0.02430 | 0.37 |
| H | 0.02344 0.02631 0.02675 | 0.13 |

The phonondb cell (mp-626716, PBEsol, beta=111.05) is in another
setting: `scripts/phonons.py` maps it onto the DFT positions (rotation
diag(1,-1,1) and an origin shift), and the uij of H are given relative
to the lattice vectors of the phonondb cell. H of phonondb lies on the
side y>1/4, so its tensor is mirrored for the listed H (U12 and U23
negated). Independent structure factors (`check_uij_occupied` in
`scripts/plots.py`, with the occupancy of H, d>0.5 Aa) agree to 7e-14
(P2_1/m, 1288 hkl) and 5e-14 (ordered candidate). Negating U13 gives
deviations of 8.1 and 8.3.

## Dynamics

The VDOS curves of the file were made by K. Ramic with OCLIMAX from the
phonondb files of mp-626716 of its version of 2018-04-17. Those files,
as archived by the WMD group (`input/`, provenance), have the same cell
(80.985 Aa^3) and force constants as the entry of phonondb at NIMS:
phonopy gives the same msd and Cv from both (relative differences below
1e-8, `output/phonons.json`), and their VASP input has GGA = PS, so the
calculation is PBEsol (not PBE). The differences between the curves of
the file and those of phonopy below come from the processing with
OCLIMAX (triage.json: the file has the band structure of phonondb
without NAC, shifted down by about half its 1 meV grid step, with more
weight at low energy).

The curves of the file against those of phonopy on the same
calculation, and the measured displacements at room temperature:

| msd at 294K [Aa^2] | file (OCLIMAX) | phonopy curve | phonopy | Jacobs et al. Ueq (X-ray, KOH) | Mach et al. B/8pi^2 (neutrons, KOD) |
| --- | --- | --- | --- | --- | --- |
| K | 0.0231 | 0.0184 | 0.0178 | 0.0245 | 0.0266(63) |
| O | 0.0283 | 0.0209 | 0.0203 | 0.0308 | 0.0304(76) |
| H | 0.0355 | 0.0261 | 0.0255 | | 0.0329(89) (D) |

Mean energies: file K 14.80, O 30.38, H 201.44 meV, phonopy 15.82,
33.87, 203.69 meV. The low temperature structure (phonondb mp-642817)
gives nearly the same msd as mp-626716 (H 0.0253 Aa^2).

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

Heat capacity (White et al. 1988) and entropy (Gurvich et al. 1997):

![Heat capacity and entropy](results/plots/thermo.svg)

- The Cv of the file is above the measured Cp from 20 to 77K (+45% at
  28.6K, +11% at 48K, +2.6% at 72K), which a harmonic Cv can not be: its
  lowest phonon energies are too low. It is within 8% of Cp from 53 to
  140K. The phonopy curves are above Cp only from 27 to 44K (+15% at
  28.6K, +0.3% at 43.6K), closer than the file from 25 to 64K, and 4 to
  12% below from 68 to 150K. The independent calorimetry of Stull et al.
  1970 (triage.json) agrees: the file +8% and phonopy -4% at 50K.
- Both are 26 to 28% low above the transition at 227K: the reorientation
  and hopping of OH (and Cp-Cv) are not in a harmonic model.
- Entropy at 100, 200 and 298.15K: file 25.26, 53.23, 72.56, phonopy
  22.53, 49.59, 68.60, evaluated 24.07, 54.94, 81.25 J/(K mol).

So the msd of the file is about 1.4 times that of phonopy on the same
force constants, and within 8% of the measured values, but its heat
capacity shows that its low energy part is too soft. As a quick fix
does not re-evaluate the dynamics, the curves are kept (question in
`open.json`), and `output/KOH_sg4_PotassiumHydroxide_phonondb.ncmat` (the
phonopy curves) is shown on the validation page on request.


## Validation

On the validation page (`results/datalib/`):

- heat capacity of White et al. 1988 (Table I, converted from units of
  R) and the entropy of Gurvich et al. 1997 (an evaluation, shown as
  calculated), both per mol of KOH (divide_by 3).
- msd at 300K of K, O and D in KOD (Mach et al. 1987).
- uij of K and O at 294K (Jacobs et al. 1985), three plots (diagonal
  components of K, of O, and U13 of both).
- the VDOS (no measured spectrum).
- the ordered candidate and the phonondb curves as extra data files.

Missing: any neutron cross section of KOH (none in EXFOR), and so no
test of the Bragg edges or of the H disorder on the validation page:
the comparison of the structures above stays in this README.

Total cross sections of the files of NCrystal 4.4.6 and of `results/` at
293.15 and 450K:

![Cross sections](results/plots/xs.svg)

## Open issues

- The file name gives SG 4 for a file of SG 11 (proposal for
  FILE_NAMES.md: KOH_sg11_PotassiumHydroxide.ncmat). `@ATOMOCCUPANCIES`
  is new in the standard library (question in `open.json`).
- VDOS: the curves of the file are kept (msd within 8% of the measured
  ones), though their Cv is above the measured Cp from 20 to 77K
  (question in `open.json`). Neither they nor the phonopy curves fit the
  heat capacity near room temperature, where OH reorients.
- The uij of H are relative to the lattice vectors of the phonondb cell
  (beta=111.05), used in the cell of the file (beta=103.93), which
  changes their anisotropy from 0.13 to 0.26. H has no measured uij, and
  the uij change Bragg little (all of them together by 0.48%).

## References

- H. Jacobs, J. Kockelkorn and Th. Tacke, Z. Anorg. Allg. Chem. 531
  (1985) 119, https://doi.org/10.1002/zaac.19855311217
- B. Mach, H. Jacobs and W. Schaefer, Z. Anorg. Allg. Chem. 553 (1987)
  187, https://doi.org/10.1002/zaac.19875531022
- J. A. Ibers, J. Kumamoto and R. G. Snyder, J. Chem. Phys. 33 (1960)
  1164, https://doi.org/10.1063/1.1731351
- M. A. White, A. Perrott, D. Britten and M. J. M. van Oort, J. Chem.
  Phys. 89 (1988) 4346, https://doi.org/10.1063/1.454819
- L. V. Gurvich et al., J. Phys. Chem. Ref. Data 26 (1997) 1031,
  https://doi.org/10.1063/1.555996
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-626716,
  https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483,
  and its version of 2018-04-17 as archived by the WMD group,
  https://github.com/WMD-group/phonondb

- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16
  (2020) 5212, https://doi.org/10.1021/acs.jctc.0c00569
