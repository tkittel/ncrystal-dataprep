# CeO2_sg225_CeriumOxide

A review of CeO2_sg225_CeriumOxide.ncmat of NCrystal 4.4.6. The data file
has no error of its data, so `results/` holds it unchanged. Proposed for
the maintainer to decide (see Dynamics and `open.json`): VDOS curves made
with phonopy from the force constants of the Materials Project
(`output/CeO2_sg225_CeriumOxide.ncmat`, the data file of the validation
page) and, if the curves are kept, a header alone
(`output/CeO2_sg225_CeriumOxide_oclimax.ncmat`).

## Summary

- `results/CeO2_sg225_CeriumOxide.ncmat`: the file of NCrystal 4.4.6 as
  it is. Its structure is right. Its header has errors (phase range,
  OCLIMAX authors, dead address), which are not errors of the data, so a
  quick fix (docs/process.md) does not apply.
- **Proposed VDOS** (`output/CeO2_sg225_CeriumOxide.ncmat`): curves made
  with phonopy from the force constants of the Materials Project
  (mp-20194, pheasy, with their Born charges), with a header following
  docs/ncmat_style.md. Their harmonic Cv is +0.7% from the T^3 law
  measured below 10K (Morrison et al. 2019, Debye temperature 455K, error
  5%), +0.8% at 30K and +4.0% at 102K from Westrum and Beale (1961),
  where the curves of NCrystal 4.4.6 give +23%, +13% and +5.7%. Entropy
  at 298.15K +2.4% from calorimetry (NCrystal 4.4.6 +4.0%). Their Ce
  displacement at 293K is 9% smaller (0.00336 against 0.00371 Aa^2), O
  the same.
- **Alternative**: the phonondb calculation mp-20194 (PBEsol, with Born
  charges, `output/CeO2_sg225_CeriumOxide_phonondb.ncmat`, an extra data
  file of the validation page) gives nearly the same curves: within 0.2%
  in heat capacity above 20K, 0.1% in entropy above 50K and 1.0% in msd.
  It loses on the one check that separates them, the T^3 law: -5.8%,
  beyond the 5% error of Morrison et al. (Debye temperature of Cv at 5K
  464K, proposed 454K, measured 455K). The margin is small: the cross
  sections of the two can not be told apart.
- **Header alone** (`output/CeO2_sg225_CeriumOxide_oclimax.ncmat`, data
  lines of NCrystal 4.4.6 kept as they are): phase range 0 to 3083K
  (melting point of stoichiometric CeO2 selected by Konings et al. 2014)
  instead of 0 to 2670K, with a note on oxygen loss (melting near 2670K in
  argon). Title as agreed in docs/titles.md, structure reference with all
  authors and its journal, no tool name, the measurement temperature of
  the cell (295K), compatible entries checked and listed (COD 1562989,
  9009008, mp-20194). OCLIMAX reference with its two authors (not
  Kolesnikov), phonondb at its address of NIMS MDR. A note that the VDOS
  grid starts at 11.5 meV (Ce) and 12.0 meV (O), with the heat capacity,
  entropy and displacements of the curves against measured ones.
- Measured displacements (X-ray and neutron powder diffraction) are 1.4
  to 2.6 times those of every candidate. The heat capacity rules out
  phonons soft enough to explain that (see Dynamics).
- No total cross sections of CeO2 at thermal energies in EXFOR.

## Review of the existing file

Triage (`triage.json`) and this review:

- Structure: COD 4343161 (Artini et al. 2015, synchrotron X-ray powder at
  295K), a=5.40972 Aa, Ce at 4a, O at 8c. Correct. COD 1562989 (Artini et
  al. 2012, a=5.4073 Aa) and 9009008 (Wyckoff, a=5.411 Aa) give Bragg
  cross sections within 0.13% (structures plot below). Density 7.2210
  g/cm3.
- Phase range "0 to 2670K": wrong for stoichiometric CeO2. Konings et al.
  (2014) select a melting point of 3083(50)K. 2670(30)K is the melting
  point of Mordovin et al. heating in argon, where CeO2 loses oxygen.
- Header: tool name "converted with ncrystal_onlinedb2ncmat", authors
  "Artini, Cristina, et al.", no journal, OCLIMAX given a third author
  (Kolesnikov), the phonondb address of Kyoto (dead), only mp-20194
  listed as compatible, nothing on the VDOS grid or the temperature of
  the cell.
- VDOS curves: made by K. Ramic with OCLIMAX from the phonondb files of
  2018 (triage: shifted down by about half a bin, no LO-TO splitting).
  The grids start at 11.5 meV (Ce) and 12.0 meV (O), and NCrystal fills
  the range below with E^2, which puts too many phonons at low energies
  (Cv 23% above the T^3 law measured below 10K, see Dynamics).
- Element data (NCrystal 4.4.7 with the patches of this repository): the
  total cross section of Ce at 1.26 eV of Knopf and Waschkowski (EXFOR
  21922009, 3.10(5) b) is 3.6% above the free atom of NCrystal plus
  absorption (2.992 b). The neutron-electron term 2Z|b_ne|/b (b_ne =
  -1.32e-3 fm, Z=58) adds 0.092 b, which gives 3.084 b (0.5% below the
  measurement): consistent, nothing to change. Their value at 5.19 eV,
  4.92(4) b, is 62% above and not explained here. At thermal energies
  CeO2 scattering is mostly O.
- COD 1562989 has Uiso(O) = 0.23 Aa^2 (unphysical) and EXFOR 30906002
  (Adib et al. 1979) is unusable, both already in `UPSTREAM_ERRORS.md`.

## Sources

- Structure: COD 4343161, 1562989 (Artini et al. 2012, Cu X-ray powder
  at 298K), 9009008 (Wyckoff 1963). Materials Project mp-20194 (relaxed,
  a=5.4675 Aa, 1.1% above the measured cell, same structure: 4.55% in
  Bragg cross section from the cell alone).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- Phonons: phonondb mp-20194 (A. Togo, PBEsol, with Born charges, CC BY
  4.0), `https://mdr.nims.go.jp/datasets/bc026437-ba6c-4125-87ff-b9c8f16c8260`
  (2x2x2 conventional supercell, a=5.3978 Aa). Force constants of the
  Materials Project mp-20194 (pheasy, a=5.3974 Aa), with the Born charges
  and dielectric tensor of the same calculation (`input/mp-20194_born.json`,
  applied by `phonons.load_mp`).
- Heat capacity: E. F. Westrum and A. F. Beale, J. Phys. Chem. 65 (1961)
  353, doi 10.1021/j100820a041 (244 g of granular powder, 4.8 to 302K,
  Table I, probable error below 0.1% above 25K, 1% at 10K and 5% below,
  smoothed values and entropy in Table II, S298 = 14.89 cal/(K mol) =
  62.30 J/(K mol)). T. D. Morrison et al., J. Chem. Phys. 151 (2019)
  044202, doi 10.1063/1.5110178 (sintered polycrystals, 2 to 400K, error
  5%, data in figures only: their Debye temperature of 455K below 10K and
  Raman peak at 465 cm-1 from the text, open access copy at UNLV). Their
  heat capacity is lower than that of Westrum and Beale below 15K, where
  they suggest an impurity contribution in the older sample.
- Entropy above 298K: R. J. M. Konings et al., J. Phys. Chem. Ref. Data
  43 (2014) 013101, doi 10.1063/1.4825256 (S298 = 62.29(7) J/(K mol), Cp
  equation from 298 to 3083K, melting point 3083(50)K). No NIST-JANAF
  table of a Ce compound.
- Displacements: COD 4343161 (Artini et al. 2015, Inorg. Chem. 54, 4126,
  doi 10.1021/acs.inorgchem.5b00395, 0.74923 Aa, capillary, no absorption
  correction in the CIF: Ce 0.00619(15), O 0.0110(8) Aa^2 at 295K). M.
  Yashima, S. Kobayashi and T. Yasui, Solid State Ionics 177 (2006) 211,
  doi 10.1016/j.ssi.2005.10.033 (neutron powder, HERMES, 40 to 1497 C,
  Table 1: B(Ce) 0.72(6), B(O) 0.68(8) Aa^2 at 40 C, O split over 8c and
  32f with one B). N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst.
  A49 (1993) 171, doi 10.1107/S0108767392006974 (Table 1, row CeO2:
  recommended mass weighted mean B 0.49(4) Aa^2 at 293K, no values per
  element, from the single study of Suryanarayana and Sadanandam 1976,
  Indian J. Pure Appl. Phys., not read), in
  `input/butt1993_table1_ceo2.csv`.
- Phonons measured: K. Clausen et al., J. Chem. Soc., Faraday Trans. 2 83
  (1987) 1109, doi 10.1039/f29878301109 (inelastic neutron scattering on
  a single crystal at 293K, branches in a figure only, Table 1: shell
  model fitted to them, with c11, c12, c44 = 450, 117, 57 GPa, TO 34.2
  and LO 81.5 meV). A. Khanolkar et al., Appl. Phys. Lett. 128 (2026)
  051902, doi 10.1063/5.0297396 (Raman T2g about 465 cm-1 at room
  temperature on a flux grown single crystal, author manuscript at OSTI
  3024424).
- Tables of Westrum and Beale (I, II), Yashima et al. (1) and Clausen et
  al. (1) were transcribed independently and are in `input/` as written
  by `scripts/fetch.py` (provenance in `input/provenance.json`). The
  values flagged by the transcription were checked on the page images:
  0.009 at 4.81K (clearly printed, above a T^3 curve), 203.32K, 56.66K
  printed before 55.32K, -(F-H0)/T printed 6.59 at 298.15K (6.579 from S
  and H, 6.58 in the abstract), the occupancies at 285 C (8 g(O1) + 32
  g(O2) = 8.096, as printed), and the elastic constants and mode energies
  of Clausen et al. All as transcribed.
- EXFOR (`ncdataprep exfor`, 'CEO2|CE-O2|CE O2|CERIUM.?OXIDE|CERIA', 33
  subentries, all MeV or isotope work, and '58-CE-0' total cross sections
  below 20 eV): no total cross section of CeO2 at thermal energies.
  Knopf and Waschkowski 21922009 (Ce at 1.26 and 5.19 eV) is used above.
  No measured phonon spectrum (VDOS) of CeO2 and no measured elastic
  constants of a CeO2 single crystal were found in Crossref searches.

## Structure

![Structures](results/plots/structures.svg)

The COD entries give the same Bragg cross sections within 0.13%. Both
sites are cubic (Ce m-3m, O -43m), so the displacements are isotropic
and the file has no uij.

## Dynamics

The proposed curves are made with phonopy (`scripts/phonons.py`, mesh
51x51x51 for the msd, no imaginary modes) from the force constants of
the Materials Project (a=5.3974 Aa, 0.2% below the measured one, pheasy,
with Born charges), and in the same way from the phonondb calculation
(a=5.3978 Aa):

![VDOS](results/plots/vdos.svg)

| msd at 293.15K [Aa^2] | Ce | O |
| --- | --- | --- |
| curves of NCrystal 4.4.6 (`results/`) | 0.00371 | 0.00604 |
| Materials Project, curves (proposed) | 0.00336 | 0.00605 |
| Materials Project, phonopy itself (293K) | 0.00329 | 0.00599 |
| phonondb, curves | 0.00333 | 0.00604 |
| phonondb, phonopy itself (293K) | 0.00326 | 0.00598 |

Mean energies: Ce 19.53 and 20.09 meV, O 45.46 and 45.80 meV (NCrystal
4.4.6, proposed), phonondb 20.10 and 45.79 meV.

Heat capacity of Westrum and Beale (points, 4.8 to 302K) and the T^3 law
of Morrison et al. below 10K (line), per mol of CeO2:

![Heat capacity](results/plots/heatcapacity.svg)

| Cv/Cp - 1 | T^3 law 5K | 6.1K | 9.9K | 14.4K | 21.1K | 30.4K | 51.7K | 73.1K | 101.6K | 148K | 203K | 302K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +23% | -48% | -22% | +5.3% | +17% | +13% | +7.4% | +6.1% | +5.7% | +4.5% | +2.8% | +0.4% |
| proposed (Materials Project) | +0.7% | -57% | -36% | -12% | +0.6% | +0.8% | +1.7% | +3.2% | +4.0% | +3.5% | +2.1% | +0.1% |
| phonondb | -5.8% | -60% | -40% | -15% | -0.5% | +0.8% | +1.8% | +3.3% | +4.1% | +3.6% | +2.2% | +0.1% |

Below 15K the points of Westrum and Beale lie well above the T^3 law of
Morrison et al. (0.009 cal/(K mol) at 4.81K, 5.5 times the law),
so there the law is the reference. Debye temperatures of Cv at 5K:
NCrystal 4.4.6 425K, proposed 454K, phonondb 464K, measured 455K. At 0K
from sound velocities: Materials Project 456K, phonondb 467K, the
elastic constants of the shell model of Clausen et al. 483K.

(Cp-Cv)/Cp from the Nernst-Lindemann form A Cp^2 T, with A from T V
beta^2 K at 298.15K (linear expansion 10.0e-6/K of Sameshima et al. as
quoted by Morrison et al., K = (c11+2c12)/3 = 228 GPa of the shell model
of Clausen et al.): 0.32% at 100K, 0.76% at 150K, 1.28% at 200K, 2.4% at
298K. So the harmonic Cv must lie below Cp by these amounts. The
proposed curves are 4% above Cp near 100K (4.4% above Cv) and 2.5% above
Cv at 298K: above the acoustic range their phonons are a few per cent
too soft. Between 20 and 50K, where the acoustic zone boundary modes
dominate, they are within 2%, much better than the curves of NCrystal
4.4.6 (+7% to +17%).

Entropy against Westrum and Beale (Table II, to 300K) and Konings et al.
(from 298K):

![Entropy](results/plots/entropy.svg)

| S/S(measured) - 1 | 20K | 50K | 100K | 200K | 298.15K | 500K | 1000K | 1500K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +5.1% | +10.1% | +7.0% | +5.3% | +4.0% | +1.9% | -0.6% | -2.0% |
| proposed (Materials Project) | -11.8% | +0.1% | +2.4% | +3.0% | +2.4% | +0.8% | -1.4% | -2.6% |
| phonondb | -14.6% | 0.0% | +2.5% | +3.1% | +2.4% | +0.8% | -1.3% | -2.6% |

At 298.15K: Westrum and Beale 62.30 J/(K mol CeO2), NCrystal 4.4.6 64.81,
proposed 63.79, phonondb 63.81. At 20K the measured entropy
holds the high heat capacity of Westrum and Beale below 15K. Above 1000K
the harmonic entropy falls below the evaluation (expansion and
anharmonicity).

Phonons, against the Raman energy of Khanolkar et al. (room temperature)
and the TO and LO energies and sound velocities of the shell model of
Clausen et al. (fitted to their dispersion at 293K), Materials Project
solid red, phonondb dashed blue:

![Dispersion](results/plots/dispersion.svg)

| | measured or model | Materials Project | phonondb |
| --- | --- | --- | --- |
| Raman T2g (meV, measured) | 57.65 | 53.88 (-6.5%) | 53.97 (-6.4%) |
| TO (meV, model) | 34.2 | 34.71 (+1.5%) | 34.65 (+1.3%) |
| LO (meV, model, not fitted to data) | 81.5 | 65.88 | 65.87 |
| [100] LA (m/s, model) | 7894 | 7081 (-10.3%) | 7011 (-11.2%) |
| [100] TA | 2810 | 2787 (-0.8%) | 2878 (+2.5%) |
| [110] LA | 6867 | 6416 (-6.6%) | 6325 (-7.9%) |
| [110] TA [001] | 2810 | 2789 (-0.7%) | 2880 (+2.5%) |
| [110] TA [1-10] | 4802 | 4090 (-14.8%) | 4173 (-13.1%) |
| [111] LA | 6488 | 6179 (-4.8%) | 6081 (-6.3%) |
| [111] TA | 4243 | 3707 (-12.6%) | 3791 (-10.7%) |

The shell model elastic constants are a fit, not a measurement, and their
Debye temperature (483K) is 6% above the calorimetric one (455K), so the
sound velocity differences overstate the stiffness missing. The LO
energy of the model tests nothing: Clausen et al. (p. 1111-1112) had no
reliable LO energy at the zone centre, fitted only the TO and Raman
energies among the optical data, and show no measured points on the
upper LO branch (Fig. 2). Its 81.5 meV follows from the model, with
eps_inf = 2.85 calculated from its parameters (Table 1). An infrared
measurement of the LO energy would test the calculations (65.9 meV). The Raman
energy, 6.4% low in both calculations, agrees with the heat capacity
above 70K and the entropy: the optical phonons are too soft. The largest
second difference along a branch is 0.01 THz for both calculations
(curves checked by eye).

Displacements against diffraction (B/(8 pi^2) for Yashima et al.):

![msd](results/plots/msd.svg)

| | Ce | O |
| --- | --- | --- |
| Artini 2015, X-ray, 295K | 0.00619(15) | 0.0110(8) |
| calculated / Artini - 1 (NCrystal 4.4.6, proposed, phonondb) | -40%, -45%, -46% | -45%, -45%, -45% |
| Yashima 2006, neutron, 313K | 0.0091(8) | 0.0086(10) |
| Yashima / calculated at 313K (same order) | 2.31, 2.55, 2.58 | 1.36, 1.35, 1.36 |
| fit u(Yashima) = a + b msd(proposed), 313 to 1770K | a = 0.0029(12) Aa^2, b = 1.53(9) | a = -0.0008(9) Aa^2, b = 1.26(5) |

Every candidate is far below both diffraction studies. The O values of
Yashima et al. come from a split site model (5% of O on 32f at 40 C),
which lowers B(O). The slopes above 1 are expected from expansion and
anharmonicity. The Ce offset of 0.003 Aa^2 at 0K and the factor of 1.85
at room temperature for Artini et al. point to static disorder or
systematic effects of the Rietveld refinements rather than to the
phonons: a VDOS that doubled the Ce msd would need acoustic phonons
about 30% softer, while Cv from 20 to 50K, which these modes dominate,
agrees within 2%. No diffraction study better suited (single crystal,
with extinction and thermal diffuse scattering corrections) was found.

Butt et al. 1993 recommend only a mass weighted mean, Bbar = 8 pi^2
(m(Ce) msd(Ce) + 2 m(O) msd(O)) / (m(Ce) + 2 m(O)) = 0.49(4) Aa^2 at
293K, from a single study (Suryanarayana and Sadanandam 1976). Their
Eq. 4 is printed for one atom of each kind, but their rows of CaF2, SrF2,
BaF2 and UO2 follow this form over the formula unit, used here. The
candidates give 0.327 (NCrystal 4.4.6), 0.305 (proposed) and 0.302 Aa^2
(phonondb): the recommended value is 1.50, 1.61 and 1.62 times
theirs, between the ratios of Artini et al. and Yashima et al. (the
same mean of Artini et al. is 0.56 Aa^2). A third diffraction value far
above all candidates, so it changes nothing of the above. It can not be
shown in the plots per element.

Total cross sections of the file of NCrystal 4.4.6 and the proposed file
at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

Without Bragg scattering the proposed file scatters 0.71% less at
293.15K from 0.5 to 6.25 Aa (0.27% beyond), 0.21% less at 20K. With
Bragg scattering the largest difference below 6.25 Aa is 0.28%.

The two phonopy candidates, weighed on the same checks:

| check (uncertainty) | Materials Project | phonondb |
| --- | --- | --- |
| Cv against the T^3 law at 5K (5%) | +0.7% | -5.8% |
| Cv against Westrum and Beale, 21 to 52K (0.1% above 25K) | +0.6% to +1.7% | -0.5% to +1.8% |
| Cv against Westrum and Beale, 73 to 148K (0.1%) | +3.2% to +4.0% | +3.3% to +4.1% |
| entropy at 298.15K (0.1%) | +2.4% | +2.4% |
| Raman T2g | -6.5% | -6.4% |
| msd (Ce, O) against Artini et al. 2015 | -45%, -45% | -46%, -45% |
| imaginary modes | none | none |

Only the T^3 law separates them beyond its uncertainty, and it favours
the Materials Project, whose Debye temperature of Cv at 5K (454K) matches
the measured 455K (phonondb 464K). The Materials Project force constants
also give a Debye temperature of 456K from their sound velocities
(phonondb 467K). So the Materials Project curves are proposed:
`output/CeO2_sg225_CeriumOxide.ncmat`, the data file of the validation
page, with the phonondb curves (`output/CeO2_sg225_CeriumOxide_phonondb.ncmat`)
as an extra data file. The margin is small: the two differ by at most
0.2% in Cv above 20K, 1.0% in msd, and not visibly in cross sections. The
curves of NCrystal 4.4.6 appear only in the plots of this page
(`results/plots/`), not on the validation page. Neither candidate agrees
with the heat capacity within its uncertainties from 60 to 150K (+2% to
+4%). Curves adjusted by hand were not made: there is no measured
spectrum or tabulated dispersion to adjust them to.

## Validation

On the validation page (`results/datalib/`), written for the proposed
file as the data file of the material, final (its texts describe that
file and never the curves of NCrystal 4.4.6):

- heat capacity: Westrum and Beale (4.8 to 302K) and the T^3 law of
  Morrison et al. (2 to 10K, calculated, as their points are in figures
  only), per mol of CeO2 (divide_by 3), from 2 to 150K. Above 150K Cp -
  Cv (0.8% at 150K) is larger than the difference between the curves of
  phonondb and the Materials Project (under 0.2%) and comparable to that
  from the measurement.
- entropy: Westrum and Beale (Table II, 10 to 300K) and Konings et al.
  (calculated, 300 to 1500K), from 10 to 1500K.
- msd of Ce and O: Artini et al. (295K) and Yashima et al. (B, 313 to
  1770K, O noted as two sites), from 5 to 1800K.
- phonon dispersion: the Raman energy of Khanolkar et al., the TO and LO
  energies and sound velocities of the shell model of Clausen et al.
  (calculated), and the branches of the Materials Project (tied to the
  proposed file) and of phonondb (tied to its data file).
- the VDOS (no measured spectrum).
- the curves of phonondb as an extra data file.

No total cross section plot (no measured data, see Sources).

## Open issues

- Adopt the VDOS of the Materials Project (`output/`)? Question in
  `open.json`.
- If the curves of NCrystal 4.4.6 are kept, adopt the header alone
  (`output/CeO2_sg225_CeriumOxide_oclimax.ncmat`, needs a patchid and
  changelog)? Question in `open.json`.
- The measured displacements are 1.4 to 2.6 times those of every
  candidate. Question in `open.json`.
- Not found: a measured VDOS, tabulated dispersion or measured elastic
  constants of CeO2 (the branches of Clausen et al. are in a figure only).
- No new item for `UPSTREAM_ERRORS.md`.
