# Na4Si3Al3O12Cl_sg218_Sodalite

## Summary

- **uij added** for Na (anisotropy 0.27), Si (0.12) and O (1.03), shapes
  at 293K from phonondb mp-23145 (PBEsol). Al (0.033) is below
  `matutils.ANISO_THRESHOLD` and Cl (site symmetry 23) is cubic: no uij
  (header note).
  Bragg cross sections change by 0.7% on average (0.5-7 Aa).
- Sites listed at the representative positions of COD 9013320 (Al
  (1/4,0,1/2), Si (1/4,1/2,0), O (.1378,.14915,.4391)) instead of
  equivalent ones. Cell and structure unchanged.
- Header: name line with formula and space group, phase range (melting at
  about 1079C, Hassan et al. 2004), the source with DOI and COD entry, COD
  9003323 (at 543K) removed from the compatible structures and COD 1000028
  and 9003318 added, dead phonondb address replaced by the entry in the
  NIMS Materials Data Repository, OCLIMAX reference corrected (authors
  Cheng and Ramirez-Cuesta), and a note that the VDOS curves are too soft.
- `results/` keeps the VDOS curves of NCrystal 4.4.6 (phonondb input files
  of 2018 with OCLIMAX), as written by NCMATComposer: elements in
  alphabetical order, the upper end of each energy grid rounded to 14
  digits (0.1334949716374269 to 0.13349497163743 eV), densities as they
  were.
- **Proposed, not applied**: the VDOS curves of phonondb mp-23145 in the
  NIMS repository (PBEsol, phonopy), in
  `output/Na4Si3Al3O12Cl_sg218_Sodalite.ncmat` (same structure and uij).
  The curves of NCrystal 4.4.6 have too much weight at low energies, from
  their smearing and a grid starting at 4.5 meV: msd at 293K 18-32%
  larger. The measured displacements (two room temperature refinements)
  agree with the phonondb curves. msd at 293K from
  0.0194/0.0077/0.0073/0.0128/0.0275 to
  0.0165/0.0060/0.0055/0.0103/0.0226 Aa^2 (Na/Al/Si/O/Cl). A decision for
  the maintainer. The validation page is written for the proposed file.
- **Heat capacity** of a synthetic, hydrous sample (Schliesser et al.
  2017, 1.9-303K, 12 wt% water): an upper bound of that of anhydrous
  sodalite. The harmonic Cv of the curves of NCrystal 4.4.6 is above it
  from 4.2 to 31K, by up to 23% at 8K (uncertainty 2%), which rules them
  out at low energies. The proposed curves stay below it everywhere (-39%
  at 10K, -22% at 20K, -13% at 100K), which the water allows but does not
  test.
- No NIST-JANAF table, no EXFOR data.

## Review of the existing file

Confirmed:

- The header cited AMCSD 0006211 and Antao et al. 2008 without DOI or COD
  entry, and had no formula or symmetry line. The data are those of COD
  9013320 (Antao, Hassan, Wang, Lee, Toby, Can. Mineral. 46, 1501 (2008),
  synchrotron powder diffraction, a=8.880679 Aa, room temperature),
  doi:10.3749/canmin.46.5.1501.
- COD 9003323 is the 543K structure of Hassan et al. 2004 (a=8.91423 Aa).
  `results/` lists the 301K one (COD 9003318) instead.
- No phase range. Hassan et al. 2004 (abstract): sodalite melts at about
  1079C and begins to lose NaCl.
- msd 1.2-1.4 times DFT: the file has 1.20-1.38 times the msd of the
  phonondb entry on NIMS MDR (phonopy) at 293K (see Dynamics).

## Sources

- COD 9013320, 2101556, 1000028, 1011185, 9003318, 9003323 (CC0),
  mp-23145 structure and phonon DOS (CC BY 4.0, Materials Project).
- phonondb mp-23145 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
- J. Schliesser et al., J. Chem. Thermodyn. 114 (2017) 14: heat capacity
  (Table 6) and entropy (Table 13) of synthetic Cl-sodalite, 1.9-303K,
  transcribed into `input/` from the accepted manuscript (public at
  https://www.osti.gov/biblio/1361348, read-only terms, so the values
  only), with the page and table in the header of each file. The values
  were extracted from the text layer of the PDF and checked against the
  page images. Table 13 entropies agree with the integral of Cp/T of its
  Cp column within 0.2% from 40K (trapezoids on its grid). The ThermoML
  archive of NIST TRC holds only the NaReO4 data of the publication, and
  nothing of Komada et al. 1995.
- No NIST-JANAF table for sodalite.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'SODALITE|NA4'`, `'SODAL|NA-AL-SI|ALUMINOSILICATE|ZEOLITE'`,
  `'11-NA-CMP'`, `'17-CL-CMP'`, `'9-F-CMP'`, `'8-O-CMP'`. None on sodalite.

## Structure

P-43n, Na 8e (x,x,x) x=0.17772, Al 6c (1/4,0,1/2), Si 6d (1/4,1/2,0), O
24i (.1378,.14915,.4391), Cl 2a (0,0,0), a=8.880679 Aa, density 2.2979
g/cm3. Bragg cross sections of the structures compared (CIF files with
their own uij shapes, where given, and the dynamics of `results/`):

| Entry | a [Aa] | Mean difference to COD 9013320 |
| --- | --- | --- |
| NCrystal 4.4.6 (no uij) | 8.880679 | 0.66% |
| COD 2101556 (McMullan et al. 1996, neutron) | 8.882 | 0.92% |
| `results/` (uij of phonondb) | 8.880679 | 0.94% |
| COD 9003318 (Hassan et al. 2004, 301K) | 8.88696 | 1.02% |
| COD 1000028 (Hassan and Grundy 1984) | 8.875 | 1.13% |
| COD 1011185 (Pauling 1930) | 8.87 | 1.43% |
| mp-23145 (DFT) | 8.8666 | 1.59% |
| COD 9003323 (Hassan et al. 2004, 543K) | 8.91423 | 1.95% |

The file of NCrystal 4.4.6 has the same structure, at equivalent
positions, and differs from `results/` only by the uij. It is closer to
COD 9013320 than `results/`, as the uij shape of O in COD 9013320 differs
from that of phonondb (uij table). All entries but the 543K one are listed as
compatible. Pauling's has rounded positions, but its Al-O (1.76 Aa)
and Si-O (1.58 Aa) distances still identify the sites as in the others
(1.74 and 1.61-1.62 Aa).

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 9x9x9, no
imaginary modes, phonondb mapped with `phonons.match_setting`, an
operation of the space group):

| Site | U11 | U22 | U33 | U12 | U13 | U23 | Anisotropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.01622 | = U11 | = U11 | 0.001478 | = U12 | = U12 | 0.27 |
| Si | 0.004882 | 0.005517 | 0.005517 | 0 | 0 | 0 | 0.12 |
| O | 0.0105 | 0.009986 | 0.009571 | 0.004955 | 0.001276 | 0.000549 | 1.03 |

O moves least along the Al...Si direction and most perpendicular to the
Al-O-Si plane, as expected for a bridging O. Na moves most along [111]
(towards the Cl), Si least along x. The anisotropic U of COD 9013320
(powder data) agree for Na and Si, but not for O (largest axis about 45
degrees from the Al...Si direction, smallest msd 0.0014 Aa^2), so the
phonondb shapes are used. The uij change Bragg cross sections by 0.7%:

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 5881 hkl) with an independent sum over all atoms with
transformed uij: they agree to 2e-13. Negating the off-diagonal uij of O
gives deviations of up to 9.4.

## Dynamics

The curves of NCrystal 4.4.6 (phonondb of 2018 with OCLIMAX, by K. Ramic)
have the same peaks as those of the phonondb entry on NIMS MDR, but start
at 4.5 meV with a smeared density, from which NCrystal extrapolates as E^2
down to 0. Below 5 meV this gives 2.6 times the msd contribution of the
phonondb curves (O: 0.0018 against 0.0007 Aa^2), and more weight also up
to 20 meV:

| | msd at 293K, NCrystal 4.4.6 | proposed | phonopy | mean energy, NCrystal 4.4.6 | proposed |
| --- | --- | --- | --- | --- | --- |
| Na | 0.01940 | 0.01649 | 0.01622 Aa^2 | 20.66 | 21.40 meV |
| Al | 0.00765 | 0.00596 | 0.00573 Aa^2 | 58.50 | 60.05 meV |
| Si | 0.00731 | 0.00554 | 0.00531 Aa^2 | 70.74 | 72.60 meV |
| O | 0.01277 | 0.01027 | 0.01002 Aa^2 | 59.78 | 61.55 meV |
| Cl | 0.02750 | 0.02255 | 0.02224 Aa^2 | 13.98 | 14.78 meV |

![VDOS](results/plots/vdos.svg)

Measured Uiso/Ueq at room temperature:

| | COD 9013320 (Antao et al. 2008) | COD 9003318 (Hassan et al. 2004) | proposed | NCrystal 4.4.6 |
| --- | --- | --- | --- | --- |
| Na | 0.0181 | 0.0177 | 0.0165 | 0.0194 Aa^2 |
| Al | 0.0049 | 0.0051 | 0.0060 | 0.0077 Aa^2 |
| Si | 0.0048 | 0.0051 | 0.0055 | 0.0073 Aa^2 |
| O | 0.0106 | 0.0024 | 0.0103 | 0.0128 Aa^2 |
| Cl | 0.0247 | 0.0240 | 0.0226 | 0.0275 Aa^2 |

Al, Si and O (Antao) are well below NCrystal 4.4.6 and close to the
phonondb curves. Na and Cl lie between the two. (O of COD 9003318 is
implausibly small.) The phonondb curves are proposed, in
`output/Na4Si3Al3O12Cl_sg218_Sodalite.ncmat` (structure and uij of
`results/`). `results/` keeps the curves of NCrystal 4.4.6, and its header
says that they are too soft, with these numbers.

![msd](results/plots/msd.svg)

**Heat capacity.** Schliesser et al. 2017 measured synthetic Cl-sodalite
(hydrothermal, from zeolite 4A with NaOH and NaCl) by relaxation
calorimetry (PPMS, 11 mg of powder pressed with 23.5 mg of copper, whose
heat capacity is subtracted) from 1.9 to 303K, uncertainty 2% below 10K
and 1% above (95%). Its sample against that of the file:

- Composition Na8.04Al6.06Si5.94O24Cl1.92 (elemental analysis), close to
  Na8Al6Si6O24Cl2, and a = 8.8816 Aa, as Antao et al. (8.8807 Aa).
- Water: 7.33 H2O per formula unit (12 wt%, thermogravimetry in molten
  lead borate, also seen by FTIR). The molar mass of the tables (1099.28
  g/mol) includes it, so the tabulated Cp is that of sodalite plus water.
  The text says the values are for anhydrous compounds, which the molar
  mass contradicts.
- A broad anomaly from 188 to 303K (peak at 229K, 6.9 J/(K mol)), not
  characterised structurally, and a linear term (gamma = 0.0070 J/(K^2
  mol)) in the fit below 7K.

The water, the linear term and Cp - Cv only add to the measured values.
Divided by the 46 atoms of Na8Al6Si6O24Cl2 (water not counted), they are
therefore an upper bound of the heat capacity of anhydrous sodalite: a
harmonic Cv above them is wrong, one below them is not tested. (Had the
water left the sample in the vacuum of the calorimeter, the molar mass
with water would understate the moles of sodalite, and the tabulated Cp
would be 14% too high: still an upper bound.)

| T [K] | NCrystal 4.4.6 | proposed | MP mp-23145 (total) |
| --- | --- | --- | --- |
| 1.9 | -45% | -80% | +348% |
| 4.0 | +1.7% | -63% | +148% |
| 8.2 | +22% | -45% | +28% |
| 9.7 | +21% | -39% | +10% |
| 14.7 | +10% | -28% | -15% |
| 20.3 | +5.6% | -22% | -17% |
| 31.0 | +2.3% | -16% | -15% |
| 99.9 | -8.2% | -13% | -16% |
| 302.8 | -17.5% | -18.7% | -19.8% |

Cv / Cp(measured) - 1 at measured points. The curves of NCrystal 4.4.6 are
above the measured Cp beyond its uncertainty from 4.2 to 31K, by up to
23.4% at 8.0K: they have too much weight at the lowest energies (the E^2
extension below their grid start at 4.5 meV of a smeared density, as
found from the msd). The total DOS of the Materials Project is above it
below 11K (by 348% at 1.9K), so it has spurious weight at the lowest
energies too. The proposed curves are below it at all temperatures. That
the measured values lie 13-16% above them from 30 to 200K is no evidence
against them: at 100K the difference, 55 J/(K mol) per formula unit, is
7.5 J/(K mol) per H2O, less than the 3R (25 J/(K mol)) of the three
translations of a molecule alone. (The Debye temperature of 493K that the
authors give for their T^3 term counts the 22 atoms of the water: with
the 46 of sodalite it is 433K.) The entropy (Table
13) tells the same: NCrystal 4.4.6 is above it from 8 to 50K (+14% at
10K), the proposed curves below it everywhere (-29% at 20K, -15% at
298.15K, measured 1012.3 J/(K mol) per formula unit with the water).
Cp - Cv is negligible below 40K (it grows about as T^7 at low
temperatures), and above 40K the unknown part of the water dominates it,
so the website plots end at 60K.

![Heat capacity](results/plots/heatcapacity.svg)

## Validation

No NIST-JANAF table and no measured cross sections (EXFOR). The heat
capacity of Komada et al. 1995 (J. Chem. Thermodyn. 27, 1119, 15-1000K)
is not open access and was not read. Total cross
sections of NCrystal 4.4.6, `results/` and the proposed file at 293.15
and 77K: with the proposed curves the Bragg cross sections change by 3.4%
on average (0.5-7 Aa, 293.15K), the total cross section of the powder by
less than 0.5% (1-8 Aa), that without Bragg scattering by -6.7% at 1 Aa
and -1.0% at 4 Aa:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`, for the proposed file as the data file): plots of the
heat capacity and entropy against Schliesser et al. 2017 (2-60K, divided
by 46, the comments saying that the values are upper bounds because of
the water, and why the plots end at 60K), of the msd of each element
against the Ueq and Uiso of Antao et al. 2008 (room temperature) and
Hassan et al. 2004 (301 and 543K, COD 9003318 and 9003323), and of the
phonon spectra, and the summary of `results/summary.md`. The curves of
NCrystal 4.4.6 (with the uij of `results/`, as
`Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat`, written by
`scripts/produce.py` to `output/`) are an extra data file, with the
reason saying where they fail. Of Hassan et al., O is left out (0.0024
Aa^2 at 301K, below the zero-point motion of O in the curves, 0.0036 Aa^2),
and Al and Si too (the same value for both in each refinement, as if
constrained to be equal).

## Open issues

- Proposed VDOS curves of phonondb, based on the measured displacements
  and on the heat capacity of Schliesser et al. 2017, which rules out the
  curves of NCrystal 4.4.6 at low energies but, as its sample held water,
  can not test the proposed ones: a decision for the maintainer. The heat
  capacity of Komada et al. 1995 (15-1000K, not open access, sample not
  known here) could test them, but the choice does not depend on it, so it
  is not asked for.
- Other files with curves of the same origin (phonondb of 2018 with
  OCLIMAX, grids starting at a few meV) may have the same low energy
  excess. For YAG, MgAl2O4 and BeF2 it is smaller (msd 8-17% above
  phonopy).

## References

- S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby, Can. Mineral.
  46, 1501 (2008), https://doi.org/10.3749/canmin.46.5.1501
- I. Hassan, S. M. Antao, J. B. Parise, Am. Mineral. 89, 359 (2004),
  https://doi.org/10.2138/am-2004-2-315, COD 9003318 and 9003323, and the
  melting point.
- R. K. McMullan, S. Ghose, N. Haga, V. Schomaker, Acta Cryst. B 52, 616
  (1996), https://doi.org/10.1107/S0108768196004132, COD 2101556.
- I. Hassan, H. D. Grundy, Acta Cryst. B 40, 6 (1984),
  https://doi.org/10.1107/S0108768184001683, COD 1000028.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23145,
  https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
- J. Schliesser, K. Lilova, E. M. Pierce, L. Wu, D. M. Missimer, B. F.
  Woodfield, A. Navrotsky, J. Chem. Thermodyn. 114, 14 (2017),
  https://doi.org/10.1016/j.jct.2017.05.035
- N. Komada, E. F. Westrum, B. S. Hemingway, M. Yu. Zolotov, Y. V.
  Semenov, I. L. Khodakovsky, L. M. Anovitz, J. Chem. Thermodyn. 27, 1119
  (1995), https://doi.org/10.1006/jcht.1995.0116 (not read).
