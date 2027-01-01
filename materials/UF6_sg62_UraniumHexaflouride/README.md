# UF6_sg62_UraniumHexaflouride

Full review (see `docs/process.md`) of UF6_sg62_UraniumHexaflouride.ncmat,
a molecular crystal (Pnma, Z=4, 28 atoms per cell) of UF6 octahedra.
`results/UF6_sg62_UraniumHexaflouride.ncmat` is the file of NCrystal 4.4.6,
unchanged. A candidate with the measured uij and a corrected header is in
`output/UF6_sg62_UraniumHexaflouride.ncmat`, proposed in `open.json`. The
validation page (`results/datalib/`) is written for that candidate.

## Summary

- **Structure**: correct. The cell and positions are those of the single
  crystal neutron study of Levy, Taylor and Wilson (1976) at 293K (COD
  1008004), V 461.99 Aa^3, U-F 1.978-1.989 Aa. The header lacks the
  journal and DOI, which the candidate adds.
- **uij**: none in the file, although the F sites are strongly anisotropic
  (Levy 1976: anisotropy 0.52 to 0.61, rms displacements 0.18-0.19 Aa
  along the U-F bond and 0.24-0.26 Aa across it). The U site is close to
  isotropic (0.077). The candidate adds the uij of all five sites, from
  Table 3 of Levy 1976. Bragg cross sections change by -1.3% on average at
  293K (-4.9 to +4.3%), the total by -1.0% (0.5-12 Aa).
- **VDOS**: from an earlier version (2018) of the PBEsol phonon
  calculation of phonondb for mp-2275, processed with OCLIMAX. That
  calculation is unstable (268 imaginary modes on a 9x9x15 mesh) and was
  made at a cell 3.8% larger in volume than measured at 293K. Even so the
  curves give msd at 293K of 0.0373 (U) and 0.0577 Aa^2 (F), +6% and +7%
  from the Ueq of Levy 1976, and a harmonic entropy 1.3% above the
  measured one at 298.16K (Brickwedde et al. 1948). But the curves start
  at 3.0 meV, and the E^2 extension of NCrystal below that gives 67% (U)
  and 34% (F) of these msd: the calculated curves above 3.0 meV give only
  36% (U) and 71% (F) of the Ueq. So the agreement rests on an assumed
  part of the curves, which no measurement here tests, more than on the
  calculation. The phonondb entry retrieved 2026-12-29 (same method,
  processed with phonopy here) is worse: msd +51% and +41%, entropy
  +5.1%. No published force constants or measured phonon spectra of UF6
  were found. So the curves of the file are kept.
- **Low temperatures**: no candidate fits. The crystal contracts by 7% in
  volume from 293 to 77K and its lattice modes stiffen: the harmonic Cv of
  the file exceeds the measured Cp below 100K (+31% at 20K, +8% at 50K),
  and its msd at 77K (U 0.0100, F 0.0171 Aa^2) is below the isotropic B of
  the powder study of Levy et al. (1983) at 77K (as Ueq: U 0.0194, F
  0.0256 Aa^2), which is probably raised by systematic errors (see
  Dynamics). The Raman lattice modes at 77K (28.4 to 103.2 cm^-1,
  Bernstein and Meredith 1977) are 31-38% above the Raman active lattice
  modes of phonondb (20.6 to 79.0 cm^-1). The header of the candidate says
  so.
- **Header errors** fixed in the candidate: the phonondb URL is dead (new
  MDR URL, version 2018-04-17 named), OCLIMAX is credited to Cheng and
  Ramirez-Cuesta only (the file adds Kolesnikov), COD 1522029 is no longer
  listed as compatible (see Review), the phase line gives the sublimation
  point and the triple point, and the uij and the quality of the VDOS are
  described with numbers.
- **Element data**: the total cross section of natural uranium in EXFOR
  from 0.1 to 2.2 eV (21070.003, 12386.002, 30636.002) is 0.997, 0.969
  and 0.985 of free U atoms in NCrystal. F was checked in the triage
  (10778.002 +0.8%, 21660.016 +0.4%). No measured cross sections of UF6
  exist in EXFOR.

## Review of the existing file

At 293.15K, all with the dynamics of the file:

| Source | V [Aa^3] | Density | U-F [Aa] | Bragg, rms diff. to the file |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (COD 1008004, Levy 1976, 293K) | 461.99 | 5.0611 | 1.978-1.989 | |
| candidate (same, uij of Levy 1976) | 461.99 | 5.0611 | 1.978-1.989 | 3.2% |
| COD 1522029 (Taylor and Wilson 1975, powder, 293K) | 461.89 | 5.0622 | 1.865-1.993 | 17.6% |
| COD 1008211 (Levy 1983, powder, 77K) | 430.73 | 5.4283 | 1.990-2.050 | 26.5% |
| mp-2275 (relaxed) | 426.44 | 5.4829 | 2.007-2.018 | 27.2% |

![Structures compared](results/plots/structures.svg)

- The structure is that of Levy 1976 (COD 1008004), in the cell of Hoard
  and Stroupe which they used. The density 5.061 g/cm3 agrees with the
  measured density of the solid, 5.09 g/cm3 at 20.7 C and 5.06 at 25 C
  (survey of DeWitt 1960, OSTI).
- COD 1522029 is the powder refinement of Taylor and Wilson (1975) at
  293K. Its U-F distances spread from 1.865 to 1.993 Aa. The authors
  themselves report preferred orientation in this data set and rate it
  below their 193K refinement. It is not an error of COD, but it is not
  compatible with the file (Bragg 17.6% rms) and is dropped from the
  header.
- COD 1008211 (77K) and mp-2275 differ by the cell: V 430.7 and 426.4
  Aa^3, 7% and 8% below 293K. Taylor and Wilson give 454.2 Aa^3 at 193K.
  The phonondb calculation was made at 479.69 Aa^3 (+3.8% on 293K), a
  PBEsol relaxation which differs from that of mp-2275 in the Materials
  Project.
- Header: "this phase exists from 0 to 329.6K" is right (sublimation at
  1 atm, 56.5 C), the triple point is at 337.2K and 1.5 atm (Brickwedde
  1948). The structure reference lacks journal and DOI, reference [2] is
  the dead URL
  http://phonondb.mtl.kyoto-u.ac.jp/ph20180417/d002/mp-2275.html, and
  OCLIMAX is credited to three authors.
- No uij, although the triage (phonondb) and Levy 1976 both show strongly
  anisotropic F sites.

## Sources

- J. H. Levy, J. C. Taylor, P. W. Wilson, J. Chem. Soc. Dalton Trans.
  1976, 219, https://doi.org/10.1039/DT9760000219, COD 1008004: single
  crystal neutron diffraction at 293K, absorption and isotropic extinction
  corrected. Positions and anisotropic thermal parameters (beta x 10^4) in
  Table 3 (p. 221), U_ij = beta_ij a_i a_j / (2 pi^2) in the orthorhombic
  cell (the cell of Hoard and Stroupe, used by the authors). Rms
  amplitudes along the principal axes and their angles with the cell
  edges in Table 6 (p. 223), rigid-body analysis (translation about 0.035
  Aa^2, libration about 4.5 deg). Both tables are transcribed into
  `scripts/fetch.py` and checked twice against the page. Two slips in the
  paper: the angles of Table 6 belong to a site equivalent to that of
  Table 3 (they match its betas only with beta12 and beta13 negated, see
  Structure), and R and R' are swapped between the abstract (R 0.090, R'
  0.094) and the text on p. 221.
- J. C. Taylor, P. W. Wilson, J. Solid State Chem. 14, 378 (1975),
  https://doi.org/10.1016/0022-4596(75)90059-6, COD 1522029: neutron
  powder diffraction at 293 and 193K, cells in Table I (p. 379),
  positions and one overall B in Table II (p. 380, the unit of B printed
  as Aa instead of Aa^2).
- J. H. Levy, J. C. Taylor, A. B. Waugh, J. Fluorine Chem. 23, 29 (1983),
  https://doi.org/10.1016/S0022-1139(00)81276-2, COD 1008211: neutron
  powder diffraction at 77K (profile refinement with a correction for
  preferred orientation), isotropic B of U and F (one for all F) in Table
  4(b), p. 32.
- F. G. Brickwedde, H. J. Hoge, R. B. Scott, J. Chem. Phys. 16, 429
  (1948), https://doi.org/10.1063/1.1746914: adiabatic calorimetry from
  14K to above the triple point, Table III (p. 435) gives the heat
  capacity under the saturated vapour, enthalpy and entropy from 20K to
  370K, accuracy about 1%, in international joules (converted with
  4.1840/4.1833). Transcribed into `scripts/fetch.py` up to the triple
  point (68 rows) and checked: the entropy agrees with the integral of
  Csat/T within the rounding (0.1 J/(K mol)), the enthalpy within 3 J per
  step, and T(S-S0) with the product of its columns. Csat(215K) = 141.31
  breaks the smoothness of the table (about 141.6 would be smooth) but
  H-H0 supports it, so it is used as printed. S(20K) = 8.2 J/(K mol) is
  0.18 below the value of the extrapolation formula of the authors
  (3R[D(73/T)+E(110/T)], which gives 8.38), with C(20K) and H(20K)
  agreeing.
- E. R. Bernstein, G. R. Meredith, Chem. Phys. 24, 289 (1977),
  https://doi.org/10.1016/0301-0104(77)85089-1: Raman spectrum of a UF6
  crystal at 77K (Table 4, p. 293, 48 lines, transcribed and checked
  twice), with 7 lattice lines below 120 cm^-1, nu6 145.8-163.3, nu4
  175.3-191.6, nu5 206.7-226.1, nu2 510.8-534.4 and nu1 663.96 cm^-1.
- NIST Chemistry WebBook, vibrational frequencies of gaseous UF6
  (Shimanouchi), fetched by `scripts/fetch.py`: nu1 667, nu2 533, nu3
  626, nu4 186, nu5 202, nu6 142 cm^-1. Used for an upper bound of the
  harmonic Cv (internal modes plus 6R).
- phonondb (A. Togo), mp-2275, PBEsol, 1x2x2 supercell, version
  retrieved 2026-12-29 from https://mdr.nims.go.jp/datasets/40b2b146-d7c4-4e4a-ae1c-9ab536c801a4.
  The Materials Project has no phonons for mp-2275.
- EXFOR: total cross sections of natural U (21070.003, 12386.002,
  30636.002). Searches for UF6 (as UF6, U-F6, HEXAFLUOR, compounds of U
  and of F) found only an absorption measurement of U-235 in UF6
  (12441.003), not usable here.
- J. W. DeWitt, Uranium hexafluoride: a survey of the physico-chemical
  properties, GAT-280 (1960), OSTI: solid densities.
- Not found: inelastic neutron scattering on UF6, other low temperature
  calorimetry, published force constants or phonon calculations of the
  crystal, NIST-JANAF tables of uranium compounds.

## Structure

The cell and positions of the file are those of Levy 1976 (Table 3), with
z+1 for F(1) and F(4) as in COD 1008004. The candidate keeps them.

**uij** from Table 3 of Levy 1976, each rounded to the significant digits
of its beta. `review.check_uij` (d>0.5 Aa, 5899 hkl) reproduces the
structure factors with the uij as written to 1.3e-13, and with U11 and U33
of F swapped the deviation is 3.8, so the setting is right. The rms
amplitudes along the principal axes agree with Table 6 of the
publication within 0.0008 Aa. The orientation: with the betas of Table 3
as printed and the positions of Table 3 (those of the file), the smallest
axis of each F lies 0.3 to 1.0 deg from its U-F bond, with rms 0.182 to
0.190 Aa along it (Table 7 of the paper: within 1 deg, 0.182 to 0.190
Aa). The angles of Table 6 belong to an equivalent site (beta12 and
beta13 negated) and are not used. The uij of phonopy point the same way
(last column):

| Site | anisotropy (Levy 1976) | rms along the axes [Aa] | anisotropy (phonopy) | smallest axes, angle |
| --- | --- | --- | --- | --- |
| U | 0.077 | 0.183, 0.188, 0.190 | 0.315 | (isotropic) |
| F(1) | 0.523 | 0.190, 0.250, 0.254 | 0.259 | 6 deg |
| F(2) | 0.565 | 0.182, 0.244, 0.250 | 0.276 | 3 deg |
| F(3) | 0.563 | 0.188, 0.239, 0.255 | 0.534 | 10 deg |
| F(4) | 0.608 | 0.187, 0.253, 0.263 | 0.589 | 6 deg |

The smallest axis of each F lies along its U-F bond, in both the
measurement and the phonopy uij of phonondb (within 3-10 deg). phonopy
gets the anisotropy of F(3) and F(4) right but halves that of F(1) and
F(2), and makes U anisotropic (0.315), driven by the soft and imaginary
modes. The measured shapes are used. The U site is just above the
threshold of 0.05: its uij change Bragg cross sections by at most 0.11%
(0.02% on average, against an isotropic U) but are kept,
as the rule of `docs/process.md` asks (a question in `open.json`).

Effect of the uij (candidate against the file, 0.5-12 Aa): Bragg -1.28%
on average at 293K (-4.94 to +4.28%), -0.35% at 77K. Scattering without
Bragg -0.2%, total -1.02% at 293K and -0.44% at 77K. NCrystal reproduces
the shapes without warning at 20, 77 and 293K.

## Dynamics

Candidates, all against the measurements:

| | file (phonondb 2018, OCLIMAX) | phonondb retrieved 2026-12-29 (phonopy) |
| --- | --- | --- |
| msd U, 293K [Aa^2] (Levy 1976: 0.0351(7)) | 0.0373 (+6%) | 0.0529 (+51%) |
| msd F, 293K [Aa^2] (Levy 1976: 0.0538(6)) | 0.0577 (+7%) | 0.0760 (+41%) |
| msd U, 77K (Levy 1983: 0.0194, powder) | 0.0100 | 0.0141 |
| msd F, 77K (Levy 1983: 0.0256, powder) | 0.0171 | 0.0219 |
| Cv/Cp-1, 20K | +30.9% | +50.5% |
| Cv/Cp-1, 50K | +8.3% | +12.7% |
| Cv/Cp-1, 100K | +0.2% | +1.8% |
| Cv/Cp-1, 200K | -6.2% | -5.5% |
| Cv/Cp-1, 298.16K | -12.2% | -11.9% |
| S/S_meas-1, 20K | +54.1% | +98.3% |
| S/S_meas-1, 100K | +12.4% | +21.0% |
| S/S_meas-1, 200K | +5.0% | +9.9% |
| S/S_meas-1, 298.16K | +1.3% | +5.1% |
| Raman active lattice modes, zone centre [cm^-1] (77K: 28.4-103.2) | (same calculation) | 20.6-79.0 |
| grid starts at [meV] | 3.0 | 2.0 |
| msd at 293K from the E^2 extension below it, U and F | 67%, 34% | 50%, 34% |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![Heat capacity and its harmonic bound](results/plots/heatcapacity_bound.svg)

![msd](results/plots/msd.svg)

![Lattice modes at the zone centre](results/plots/zone_centre.svg)

- **Same force constants?** The curves of the file and of the phonondb
  entry retrieved 2026-12-29 (phonopy, 80x80x80 mesh, imaginary modes left out) agree
  for F (largest difference of the cumulative curves above 5 meV: 0.032).
  For U they differ more (0.177), in the lowest peak (about 4 meV), which
  is broader in the file. So the file comes from the same calculation,
  and its treatment of the soft and imaginary modes (by OCLIMAX, at an
  earlier version of the entry) made it stiffer.
- **Below the grid**: the file starts its grid at 3.0 meV, where the U
  curve is at 71% of its lowest peak (about 3.5 meV). NCrystal extends it
  as E^2 down to 0, which puts 16.8% of the U modes (1.1% of the F modes)
  below 3.0 meV, and these carry 67% of the msd of U and 34% of that of F
  at 293K (msd weighs modes as coth(E/2kT)/E). Without them the curves
  give U 0.0125 and F 0.0380 Aa^2, 36% and 71% of the Ueq of Levy 1976.
  With them the msd are 6% and 7% above the Ueq: the agreement holds if
  the assumed part is about right (it would be exact with that part 9%
  smaller for U and 20% smaller for F), and it is no test of the
  calculated curves. The E^2 law is not checked by any measurement here
  (the lowest Raman line, 28.4 cm^-1 or 3.5 meV at 77K, is above the
  grid start). In the phonopy curve of the same calculation (phonondb
  entry retrieved 2026-12-29, imaginary modes left out), the density at
  1.5, 2 and 2.5 meV is 1.28, 1.15 and 1.15 times (U) and 1.35, 1.21 and
  1.17 times (F) an E^2 law through its value at 3 meV, so the extension
  does not overstate what the calculation has there. The same tail gives
  35% of the Cv of U at 20K, part of the excess of Cv over Cp at low
  temperatures. The grid of the data file made from phonondb starts at
  2.0 meV (below that the broadening of the curve, 0.08 THz or 0.33 meV,
  and the imaginary modes left out distort it): its E^2 extension gives
  50% (U) and 34% (F) of its msd at 293K (74% and 49% below 3 meV). That
  file is far from the Ueq either way.
- **phonopy msd** of phonondb at 293K: U 0.0620, F 0.0866 Aa^2 with all
  modes above 0.05 THz, U 0.0429, F 0.0677 with modes above 0.2 THz. The
  data file made from its VDOS gives U 0.0529, F 0.0760. All far above
  the measured Ueq.
- **Heat capacity**: Brickwedde et al. measured from 14K. The harmonic Cv
  of the file is above Cp below 100K. An upper bound of any harmonic Cv is
  that of the internal modes of the gas molecule (WebBook) plus 6R for the
  six external modes of each molecule (three translations, three
  librations). Above 125K the measured Cp exceeds this
  bound by more than the two candidates differ, so the plot of the
  validation page ends there. At 298.16K Cp exceeds the bound by 20.7
  J/(K mol UF6): thermal expansion and anharmonicity, which no VDOS can
  give.
- **Entropy**: the phonon energies from the entropy (bottom panel of the
  thermo plot) show the stiffening on cooling: the measured crystal is
  about 13% stiffer than the curves of the file near 100K, and agrees near
  330K. The crystal is 6% (330K) to 23% (100K) stiffer than the phonondb
  entry retrieved 2026-12-29.
- **Levy 1983 at 77K**: a profile refinement of neutron powder data, one
  B for all F. B(U) 1.53(14) and B(F) 2.02(13) Aa^2, as Ueq 0.0194 and
  0.0256 Aa^2, about half of the 293K values, while harmonic scaling with
  T predicts about a quarter (plus zero point motion, U 0.0100 and F
  0.0171 Aa^2 at 77K from the file). Isotropic B of powder refinements
  often take up absorption and other systematic errors, so they are shown
  on request only.
- **Taylor and Wilson 1975**: neutron powder profile refinements with one
  overall B for all atoms, 3.2(2) Aa^2 at 293K and 1.9(1) Aa^2 at 193K
  (Table II, p. 380), as Ueq 0.0405(25) and 0.0241(13) Aa^2. Averaged
  over a molecule with the weights b^2 of the atoms (scattering lengths
  8.5 and 5.5 fm as used there), the Ueq of Levy 1976 give 0.0485 Aa^2 at
  293K, 16% above the powder value, and the file 0.0519 and 0.0346 Aa^2
  at 293 and 193K (+28% and +44% from the powder values). The ratio of
  the two temperatures, 0.594(49) measured, is 0.667 for the file. One B
  for all atoms, and at 293K a data set with preferred orientation that
  the authors rate below their 193K one, so they are not shown on the
  validation page.
- **Raman**: 7 of the 12 Raman active lattice modes are seen at 77K, from
  28.4 to 103.2 cm^-1 (mean 64.8). The 12 of phonondb lie from 20.6 to
  79.0 cm^-1 (mean 45.9), 23-28% lower at the ends, partly from the cell
  (11% larger than at 77K). Internal modes: the Raman active ones of
  phonondb lie at 133.9-204.7 cm^-1 (bending, measured 145.8-226.1 for
  nu4, nu5 and nu6), 518.4-534.5 (measured nu2 510.8-534.4) and up to
  646.8 cm^-1 (measured nu1 663.96).

Decision (rule of `docs/process.md`): the file is better than phonondb in
every comparison, the curves of the file are kept, and the phonondb
entry retrieved 2026-12-29 is shipped as an extra data file of the validation page.

## Validation

No measured cross sections of UF6. The file of NCrystal 4.4.6 and the
candidate at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the candidate
`output/UF6_sg62_UraniumHexaflouride.ncmat` as the data file:

- heat capacity (to 125K) and entropy (to 337K) against Brickwedde et al.
  1948,
- msd of U and F against the Ueq of Levy 1976 (293K), with the B of Levy
  1983 (77K) on request, and the share of the msd from below the grid,
- uij of each of the five sites against Levy 1976 (293K),
- phonon spectra (no measured spectrum, reason given),
- lattice modes along Gamma-X, Gamma-Y and Gamma-Z: the Raman lines of
  Bernstein and Meredith at the zone centre and the lattice branches of
  phonondb,
- the phonondb entry retrieved 2026-12-29 as an extra data file
  (`UF6_sg62_UraniumHexaflouride_phonondb.ncmat`).

## Open issues

- Whether to deliver the candidate (uij and header, VDOS of the file):
  `open.json`.
- New dynamics would need a stable calculation of the molecular crystal
  at the measured cell (with dispersion corrections), or INS data to
  validate one. Not possible here (no DFT). Such a calculation should
  give the curves down to about 1 meV, as the modes below 3 meV carry
  most of the msd of U.

## References

- A. Togo, I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- The publications listed under Sources.
