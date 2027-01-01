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
  NIMS repository (PBEsol, phonopy, force constants from one cell of 46
  atoms, no Born charges), in
  `output/Na4Si3Al3O12Cl_sg218_Sodalite.ncmat` (same structure and uij).
  The curves of NCrystal 4.4.6 have too much weight at low energies, from
  their smearing and a grid starting at 4.5 meV: msd at 293K 18-32%
  larger. The heat capacity of an anhydrous natural sample (Komada et al.
  1995) rules them out: their harmonic Cv is +30% above the measured Cp
  from 15 to 30K and +11% from 60 to 120K, that of the phonondb curves
  -2.3% and +3.0%, and the entropy at 298.15K +6.5% and +1.2%. **No
  candidate passes the heat capacity check**: the harmonic Cv of the
  phonondb curves is above the measured Cp at 61 of 123 points from 28 to
  221K, by up to 3.7% at 74K. The single crystal neutron Ueq at 295K
  (McMullan et al. 1996) lie 7 to 20% above the msd of the phonondb
  curves and between those of the two sets for Al, Si and O, while from
  500 to 700K the phonondb curves meet them within 3%. msd at 293K from
  0.0194/0.0077/0.0073/0.0128/0.0275 to
  0.0165/0.0060/0.0055/0.0103/0.0226 Aa^2 (Na/Al/Si/O/Cl). A decision for
  the maintainer. The validation page is written for the proposed file.
- **Alternative**: the VDOS curves from the force constants of the
  Materials Project (mp-23145, pheasy, 2x2x2 supercell, with Born
  charges), in `output/Na4Si3Al3O12Cl_sg218_Sodalite_mp.ncmat`. They are
  closer to Komada et al. from 15 to 30K (Cv +1.0%, entropy at 20K -1.7%
  against -12%) and to the neutron Ueq of Al, Si and O at 295K (within
  1%), but rise too fast with temperature (the measured Ueq are 0.83 to
  0.93 times their msd from 500 to 700K), are above the measured Cp at 64 of 123
  points from 18 to 210K (up to 3.4%), and their extra low energy weight
  comes from the Born charges, with which the longitudinal acoustic branch
  along [100] lies below the transverse ones near Gamma. Not proposed (see
  Dynamics).
- **Displacements from 295 to 1255K** (neutron, McMullan et al. 1996, and
  synchrotron powder, Hassan et al. 2004): the proposed curves meet the
  Ueq of Al, Si and O within 3% from 500 to 700K, those of NCrystal 4.4.6
  are 23 to 37% above. Na and Cl rise 1.2 to 1.3 times faster than the
  proposed msd (as fast as that of NCrystal 4.4.6), as anharmonic cage
  ions may: no evidence for softer harmonic curves.
- **Heat capacity** of a natural anhydrous sample (Komada et al. 1995,
  15-345K adiabatic, to 1000K smoothed): see above. Of a synthetic,
  hydrous sample (Schliesser et al. 2017, 1.9-303K, 12 wt% water, 17 to
  24% above Komada et al. per formula): an upper bound of that of
  anhydrous sodalite. The harmonic Cv of the curves of NCrystal 4.4.6 is above it
  from 4.2 to 31K, by up to 23% at 8K (uncertainty 2%), which rules them
  out at low energies. The proposed curves stay below it everywhere (-38%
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
  mp-23145 structure, phonon DOS, force constants and Born effective
  charges of the pheasy calculation (CC BY 4.0, Materials Project), all
  of the version of its phonon document of 2026-12-23 (field
  last_updated). The total DOS of the version fetched on 2026-12-13 (201
  points) differed from the curves of these force constants.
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
- N. Komada et al., J. Chem. Thermodyn. 27 (1995) 1119 (read): heat
  capacity of natural sodalite from Mont Saint-Hilaire
  (Na7.99K0.01Al6.00Si5.96Fe0.04O23.98Cl1.96(SO4)0.02, M = 970.67 g/mol,
  a = 8.875(18) Aa, no water apart from NaCl(aq) fluid inclusions of about
  1e-3 by volume, 3e-3 acmite). Adiabatic calorimetry from 15.83 to 344.85
  K (Table 1, 198 points, massic, the inclusions not subtracted), DSC from
  340 to 1000 K (Table 2) and smoothed functions from 0 to 1000 K (Table
  5, the inclusions subtracted, the values at 5 and 10 K extrapolated):
  Cp(298.15 K) = 97.70 R and S(298.15 K) = 101.9 R per formula.
  Transcribed in `input/komada1995_table1.csv`, `..._table2.csv` and
  `..._table5.csv`. The melting of the inclusions gives an anomaly from
  225 to 265 K (Tables 3 and 4), so the points of Table 1 in that range
  are left out. Adiabatic and DSC values differ by about 1.7% near 340 K
  (Table 5 follows the adiabatic ones). The text (p. 1129) gives the
  enthalpy of dissolution as 58.93e3 R K, the abstract 58.98e3, which
  0.5052 J/mg times M / R confirms.
- R. K. McMullan et al., Acta Cryst. B 52 (1996) 616 (read): single
  crystal neutron diffraction of natural sodalite (Litchfield, Maine) at
  295, 500, 600 and 700 K (crystal S1) and 900 and 1200 K (crystal S2, no
  absorption correction), anisotropic U and cells (Tables 1, 3, 7). The U
  of Table 3, the principal msd of Table 7(a) and the fits U = A + B T of
  Table 7(b) are in `input/mcmullan1996_table3_uij.csv`,
  `..._table7a.csv` and `..._table7b.csv` (rows checked against the page).
  Ueq at 295 K: Na 0.0208(6), Al 0.0069(4), Si 0.0065(3), O 0.0111(2), Cl
  0.0257(5) Aa^2. The Ueq of Table 3 and of Table 7(a) agree within 0.0001
  Aa^2 at all temperatures, except for two misprints or inconsistencies
  of the publication, left out of all comparisons: U11(Cl) at 700 K is
  0.0690(5) Aa^2 in Table 3 but 0.0590(10) in Table 7(a), and the
  principal values of Na at 1200 K from Table 3 (0.0796 and 0.2206 Aa^2)
  differ from those of Table 7(a) (0.0867 and 0.2267). In Table 7(b) the
  second row labelled U1(Na) is U3(Na) (text, p. 625), and the last two
  fits (U3(Na) and U1(Cl), A = 14.9 and 23.3e-3 Aa^2) reproduce the printed
  mean |U(obs) - U(calc)| (0.0257 and 0.0200) only with a minus sign (with
  the printed sign 0.0381 and 0.0387), although the text quotes them as
  positive intercepts at 0 K, from which the authors read static disorder
  of Na and Cl: these two fits are not used. The esd of U1(Na) at 700 K in
  Table 7(a) is printed (1). In these tables Si is at (1/4,0,1/2) and Al at
  (1/4,1/2,0), with O at (0.13925,0.43851,0.14954): the setting of COD
  9013320 with y and z exchanged, so the sites are the same. COD 2101556
  has its positions but no displacements.
- I. Hassan and H. D. Grundy, Acta Cryst. B 40 (1984) 6 (read): single
  crystal X-ray refinement of natural sodalite (Bancroft, Ontario, R =
  0.017 on 157 observed reflections) at room temperature, Ueq in Table 1
  (`input/hassan1984_table1.csv`): Na 0.0198, Cl 0.0249, Si 0.0079, Al
  0.0081, O 0.0122 Aa^2, no esds. COD 1000028, cited for it, has a =
  8.875 Aa (Table 1: 8.882(1)), other positions and no displacements, and
  its distances do not match those of the paper (Table 2).
- I. Hassan et al., Am. Mineral. 89 (2004) 359 (read, COD 9003318 and
  9003323): Uiso at 14 temperatures from 28 to 982 C (301 to 1255 K)
  during heating at about 9.5 C/min, U(Al) = U(Si) imposed (Table 2, in
  `input/hassan2004_table2.csv`, rows checked against the page). Its Al
  (1/4,0,1/2) and Si (1/4,1/2,0) are as in COD 9013320. At 301 to 331 K
  U(O) is below U(Al/Si) (0.0024 against 0.0051 Aa^2 at 301 K), against
  the text (p. 362) and a fifth of the single crystal values: the framework
  Uiso are not usable (powder data to sin(theta)/lambda 0.46 only), so
  only Na and Cl are compared. Printed misprints: the esd of O y at 588 C
  is (0), and Na x at 982 C has a stray bracket.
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
| COD 1000028 (cites Hassan and Grundy 1984, see Sources) | 8.875 | 1.13% |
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
phonondb shapes are used. The single crystal neutron U of McMullan et al.
1996 at 295K (Table 3, in the setting of the file) agree with these shapes
and with those from the force constants of the Materials Project, which
are a little closer: O U12/U11, U13/U11, U23/U11 0.45, 0.08, 0.00
measured, 0.47, 0.12, 0.05 phonondb, 0.46, 0.07, 0.01 Materials Project;
Na U12/U11 0.06, 0.09, 0.05, Si U22/U11 1.15, 1.13, 1.12. The uij change
Bragg cross sections by 0.7%:

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 5881 hkl) with an independent sum over all atoms with
transformed uij: they agree to 2e-13. Negating the off-diagonal uij of O
gives deviations of up to 9.4.

## Dynamics

The phonondb entry on NIMS MDR has force constants from a supercell of one
cell (46 atoms, a = 8.8985 Aa) without Born effective charges: they are cut
within one cell, and the dispersion away from Gamma is interpolated from
them. The Materials Project has a second PBEsol calculation of mp-23145
(VASP, force constants fitted with pheasy on a 2x2x2 supercell, a = 8.8919
Aa, with Born effective charges), whose curves are a third candidate
(below). The acoustic sum rule holds in both (acoustic frequencies at
Gamma below 1e-6 THz), and neither has imaginary modes.

**Force constants of the Materials Project.** Their curves carry more
weight at low energies than those of phonondb (msd at 293K 3 to 16%
larger for Na, Al, Si and O, Cl 7% smaller), and this comes from the
Born charges. With them the longitudinal acoustic branch along [100]
lies below the transverse ones near Gamma (0.226 against 0.258 THz at
q = (0.05,0,0)), and one branch along [110] is very soft (0.046 THz at
q = (0.02,0.02,0), 0.131 without the charges), as the long range part
added by phonopy does not match these force constants there. Without the
Born charges the acoustic branches are ordered as usual (0.256, 0.256 and
0.307 THz at q = (0.05,0,0)), and the msd at 293K (phonopy, 9x9x9 mesh)
are Na 0.01594, Al 0.00587, Si 0.00545, O 0.01018, Cl 0.02013 Aa^2,
within 3% of those of phonondb (Cl 10% smaller). So the better agreement
of these curves with the neutron Ueq at 295K and with the heat capacity
from 15 to 30K rests on acoustic modes that are likely an artefact. Their
density also does not follow E^2 below 2 meV (g/E^2 from 1 to 2 meV
varies by 22 to 25%, phonondb 5 to 6%), and the part below 2 meV holds
up to 13% of the classical msd (Si, phonondb 6.5%). The total DOS of the
Materials Project (its own, for the same calculation) gives the same
harmonic Cv as these curves within 1% from 9 to 100K (at the points of
Schliesser et al., below), and is shown only in the VDOS plot. Not
proposed.

The curves of NCrystal 4.4.6 (phonondb of 2018 with OCLIMAX, by K. Ramic)
have the same peaks as those of the phonondb entry on NIMS MDR, but start
at 4.5 meV with a smeared density, from which NCrystal extrapolates as E^2
down to 0. Below 5 meV this gives 2.6 times the msd contribution of the
phonondb curves (O: 0.0018 against 0.0007 Aa^2), and more weight also up
to 20 meV:

| | msd at 293K, NCrystal 4.4.6 | proposed | phonopy | Materials Project | its phonopy | mean energy, NCrystal 4.4.6 | proposed | Materials Project |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.01940 | 0.01649 | 0.01622 | 0.01701 | 0.01669 Aa^2 | 20.66 | 21.40 | 21.66 meV |
| Al | 0.00765 | 0.00596 | 0.00573 | 0.00687 | 0.00659 Aa^2 | 58.50 | 60.05 | 60.21 meV |
| Si | 0.00731 | 0.00554 | 0.00531 | 0.00643 | 0.00616 Aa^2 | 70.74 | 72.60 | 72.77 meV |
| O | 0.01277 | 0.01027 | 0.01002 | 0.01116 | 0.01088 Aa^2 | 59.78 | 61.55 | 61.76 meV |
| Cl | 0.02750 | 0.02255 | 0.02224 | 0.02096 | 0.02064 Aa^2 | 13.98 | 14.78 | 15.00 meV |

![VDOS](results/plots/vdos.svg)

Measured Uiso/Ueq at room temperature (Aa^2), single crystal neutron
(McMullan et al. 1996, 295K), single crystal X-ray (Hassan and Grundy
1984) and synchrotron powder (Antao et al. 2008, Hassan et al. 2004),
against the msd of the curves at 295K (293K for the others, within 1%):

| | McMullan 1996 | Hassan 1984 | Antao 2008 | Hassan 2004 | proposed | NCrystal 4.4.6 | Materials Project |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.0208(6) | 0.0198 | 0.0181 | 0.0177 | 0.0166 | 0.0195 | 0.0171 |
| Al | 0.0069(4) | 0.0081 | 0.0049 | 0.0051 | 0.0060 | 0.0077 | 0.0069 |
| Si | 0.0065(3) | 0.0079 | 0.0048 | 0.0051 | 0.0056 | 0.0074 | 0.0065 |
| O | 0.0111(2) | 0.0122 | 0.0106 | 0.0024 | 0.0103 | 0.0128 | 0.0112 |
| Cl | 0.0257(5) | 0.0249 | 0.0247 | 0.0240 | 0.0227 | 0.0277 | 0.0211 |

Against the neutron Ueq the proposed curves are -20% (Na), -13% (Al),
-14% (Si), -7% (O) and -12% (Cl), those of NCrystal 4.4.6 -6%, +11%,
+13%, +16% and +8%, those of the Materials Project -18%, 0%, -1%, +1%
and -18%. Against Hassan and Grundy: -17%, -26%, -30%, -16%,
-9% and -2%, -6%, -7%, +5%, +10%. Against Antao et al.: -9%, +22%, +15%,
-3%, -9% and +7%, +56%, +52%, +20%, +11%. The four refinements spread by
up to 65% (Al), more than the two sets of curves differ, and the single
crystal values lie between them or above both. Na and Cl carry some
static disorder (McMullan et al.), so their Ueq bound the msd from above.
(O of COD 9003318 is implausibly small.) The single crystal neutron
refinement, the best of the four, lies above the proposed curves for
every element. The displacements at room temperature alone do not decide
between the curves: their rise with temperature and the heat capacity
weigh more (below). The phonondb curves
are proposed, in
`output/Na4Si3Al3O12Cl_sg218_Sodalite.ncmat` (structure and uij of
`results/`). `results/` keeps the curves of NCrystal 4.4.6, and its header
says that they are too soft, with these numbers.

![msd](results/plots/msd.svg)

**Displacements from 295 to 1255K.** The rise of the msd with temperature
is set by the lowest phonon energies, and is free of static disorder and
of most systematic errors that shift a refinement as a whole. Slopes of
the measured Ueq (least-squares lines, standard errors in brackets) and
of the harmonic msd of the curves at the same temperatures, 1e-5 Aa^2/K
(`scripts/plots.py`):

| | McMullan 1996, 295-700K (S1) | McMullan 1996, Table 7(b) | Hassan 2004, 301-649K | proposed | NCrystal 4.4.6 | Materials Project |
| --- | --- | --- | --- | --- | --- | --- |
| Na | 6.33(15) | | 6.62(40) | 5.34 | 6.33 | 5.51 |
| Al | 1.50(5) | 1.83 | | 1.81 | 2.39 | 2.12 |
| Si | 1.36(4) | 1.80 | | 1.69 | 2.29 | 1.99 |
| O | 2.86(4) | 3.73 | | 3.13 | 3.98 | 3.44 |
| Cl | 7.27 (295-600K) | | 9.73(20) | 7.50 | 9.18 | 6.95 |

Table 7(b) fits the principal values over all six temperatures (its Ueq
slope: U1 + 2 U3 over 3 for Al and Si, the mean for O). Measured Ueq of
McMullan et al. over the msd of the curves:

| T [K] | Na | Al | Si | O | Cl |
| --- | --- | --- | --- | --- | --- |
| 295 | 1.25 / 1.07 / 1.22 | 1.15 / 0.90 / 1.00 | 1.17 / 0.88 / 1.01 | 1.08 / 0.86 / 0.99 | 1.13 / 0.93 / 1.22 |
| 500 | 1.24 / 1.05 / 1.20 | 1.01 / 0.78 / 0.87 | 1.03 / 0.77 / 0.88 | 1.02 / 0.81 / 0.93 | 1.06 / 0.87 / 1.15 |
| 600 | 1.24 / 1.05 / 1.20 | 0.98 / 0.76 / 0.85 | 0.98 / 0.73 / 0.84 | 0.99 / 0.79 / 0.91 | 1.05 / 0.86 / 1.13 |
| 700 | 1.21 / 1.02 / 1.17 | 0.98 / 0.75 / 0.84 | 0.97 / 0.73 / 0.83 | 0.99 / 0.78 / 0.90 | (1.30 / 1.06 / 1.40) |
| 900 | 1.62 / 1.37 / 1.57 | 1.09 / 0.83 / 0.93 | 1.10 / 0.82 / 0.94 | 1.15 / 0.91 / 1.05 | 1.83 / 1.50 / 1.97 |
| 1200 | (1.94 / 1.64 / 1.88) | 1.03 / 0.79 / 0.88 | 1.11 / 0.83 / 0.95 | 1.22 / 0.97 / 1.12 | 2.16 / 1.77 / 2.33 |

Proposed / NCrystal 4.4.6 / Materials Project, in brackets the values
left out (see Sources).

![msd from 295 to 1255K](results/plots/msd_temperature.svg)

- Framework (Al, Si, O, harmonic refinements): the proposed curves meet
  the neutron Ueq within 3% from 500 to 700K, and rise 9 to 24% faster
  than them from 295 to 700K, but within 6% (Al, Si) of the slopes of
  Table 7(b) over all temperatures. Those of NCrystal 4.4.6 rise 1.4 to
  1.7 times as fast as the measured values and are 23 to 37% above them
  from 500 to 700K. The neutron Ueq at 295K lie 8 to 17% above the
  proposed curves, an offset that the slopes do not show (intercepts of
  the lines 0.0024 to 0.0026 Aa^2 against 0.0006 to 0.0011 of the
  curves). The curves of the Materials Project meet the Ueq at 295K
  within 1%, but rise 1.2 to 1.5 times as fast as them from 295 to
  700K, and lie 8 to 20% above them from 500 to 700K. The framework rise
  favours the proposed curves.
- Na and Cl (refined with third and fourth order terms): their measured
  Ueq rise faster than the proposed curves (Na 1.19 and 1.24 times in the
  two studies, Cl 1.30 times in Hassan et al.), and match the slopes of
  the curves of NCrystal 4.4.6 (Na 1.00 and 1.05, Cl 1.06). Above 700K
  they climb to 1.6 to 2.2 times the proposed msd. McMullan et al. suggest
  that Na and Cl lie in shallow potential wells (p. 625), so anharmonicity and
  thermal expansion, which a harmonic msd at fixed cell leaves out, raise
  them. A steeper measured rise is therefore no evidence for softer
  harmonic curves: the heat capacity at 15 to 30K (below), where these
  modes count, rules out the extra low-energy weight of the curves of
  NCrystal 4.4.6.

So the displacements at high temperature support the proposal for the
framework atoms and do not decide for Na and Cl.

**Heat capacity of an anhydrous sample.** Komada et al. 1995 measured
natural sodalite with no water apart from fluid inclusions (see Sources),
by adiabatic calorimetry from 15.8 to 345K. Harmonic Cv against their Cp
per atom (46 atoms per formula), at the points of Table 1 without those
from 225 to 265K (inclusion anomaly), mean (range) per interval, and
against the smoothed values of Table 5:

| T [K] | NCrystal 4.4.6 | proposed | Materials Project |
| --- | --- | --- | --- |
| 15-30 (13 points) | +30.2% (+23.1 to +38.2) | -2.3% (-6.8 to +0.4) | +1.0% (-0.8 to +2.2) |
| 30-60 (13) | +18.3% (+15.0 to +23.1) | +2.2% (+1.2 to +3.4) | +2.8% (+2.5 to +3.3) |
| 60-120 (23) | +11.0% (+7.5 to +14.0) | +3.0% (+2.3 to +3.7) | +2.7% (+1.9 to +3.4) |
| 120-225 (23) | +4.4% (+2.3 to +7.3) | +1.1% (+0.1 to +2.5) | +0.7% (-0.2 to +2.1) |
| 265-345 (51) | -0.7% (-2.0 to +0.4) | -2.1% (-3.2 to -1.3) | -2.3% (-3.4 to -1.5) |
| 500 (Table 5) | -1.7% | -2.3% | -2.5% |
| 1000 (Table 5) | -9.7% | -9.9% | -9.9% |
| S at 20 (Table 5) | +36.0% | -11.6% | -1.7% |
| S at 50 | +21.9% | +0.8% | +2.5% |
| S at 298.15 | +6.5% | +1.2% | +1.0% |

Debye temperatures from Cv at 15, 20, 25 and 30K: measured 388, 374,
371, 378K, proposed 401, 377, 372, 376K, NCrystal 4.4.6 349, 340, 343,
351K, Materials Project 391, 372, 369, 374K. Komada et al. state no
uncertainty. Cp - Cv is not subtracted (no bulk modulus of sodalite among
the sources), but it is positive, so a harmonic Cv above the measured Cp
is wrong by at least the excess. So the curves of NCrystal 4.4.6 have far
too many low-energy modes (+30% in Cv at 15 to 30K). **None of the three
candidates passes this check.** The harmonic Cv of the proposed curves is
above the measured Cp at 61 of 123 points, from 28 to 221K, by up to 3.7%
at 74K: they are somewhat too soft at the energies that count there, and
stiff below 20K. Those of the Materials Project are above it at 64 of 123
points, from 18 to 210K, by up to 3.4% at 74K, and follow it better below
30K.

![Heat capacity of an anhydrous sample](results/plots/heatcapacity_komada.svg)

**Heat capacity of a hydrous sample.** Schliesser et al. 2017 measured synthetic Cl-sodalite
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
would be 14% too high: still an upper bound.) Per formula
Na8Al6Si6O24Cl2 its values are 17 to 24% above those of Komada et al.
from 15 to 300K (outside the anomaly of each).

| T [K] | NCrystal 4.4.6 | proposed | Materials Project |
| --- | --- | --- | --- |
| 1.9 | -45% | -80% | -54% |
| 4.0 | +1.7% | -63% | -17% |
| 8.2 | +22% | -45% | -15% |
| 9.7 | +22% | -39% | -18% |
| 14.7 | +11% | -28% | -22% |
| 20.3 | +5.9% | -22% | -19% |
| 31.0 | +2.4% | -16% | -15% |
| 99.9 | -8.2% | -13% | -14% |
| 302.8 | -17.5% | -18.7% | -18.9% |

Cv / Cp(measured) - 1 at measured points. The curves of NCrystal 4.4.6 are
above the measured Cp beyond its uncertainty from 4.2 to 31K, by up to
23.4% at 8.0K: they have too much weight at the lowest energies (the E^2
extension below their grid start at 4.5 meV of a smeared density, as
found from the msd). The proposed curves and those of the Materials
Project are below it at all temperatures. That the measured values lie
13-16% above the proposed curves from 30 to 200K is no evidence
against them: at 100K the difference, 55 J/(K mol) per formula unit, is
7.5 J/(K mol) per H2O, less than the 3R (25 J/(K mol)) of the three
translations of a molecule alone. (The Debye temperature of 493K that the
authors give for their T^3 term counts the 22 atoms of the water: with
the 46 of sodalite it is 433K.) The entropy (Table
13) tells the same: NCrystal 4.4.6 is above it from 8 to 50K (+14% at
10K), the proposed curves below it everywhere (-28% at 20K, -15% at
298.15K, measured 1012.3 J/(K mol) per formula unit with the water).
Cp - Cv is negligible below 40K (it grows about as T^7 at low
temperatures), and above 40K the unknown part of the water dominates it,
so the website plots end at 60K.

![Heat capacity](results/plots/heatcapacity.svg)

## Validation

No NIST-JANAF table and no measured cross sections (EXFOR). Total cross
sections of NCrystal 4.4.6, `results/`, the proposed file and the
candidate of the Materials Project at 293.15 and 77K: with the proposed
curves the Bragg cross sections change by 3.4% on average (0.5-7 Aa,
293.15K), the total cross section of the powder by at most 0.4% (1-8
Aa), that without Bragg scattering by -6.7% at 1 Aa and -1.0% at 4 Aa.
The curves of the Materials Project differ from the proposed ones by
0.8% (Bragg), at most 0.1% (total) and +2.3% and +0.2% (without Bragg,
at 1 and 4 Aa):

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`, for the proposed file as the data file): plots of the
heat capacity (10-350K, Table 1 without 225-265K) and entropy (10-1000K,
Table 5) against Komada et al. 1995, divided by 46, of the
heat capacity and entropy against Schliesser et al. 2017 (2-60K, divided
by 46, the comments saying that the values are upper bounds because of
the water, and why the plots end at 60K), of the msd of each element
against the Ueq of McMullan et al. 1996 (neutron, 295K), Hassan and
Grundy 1984 (X-ray, room temperature, taken as 293K), the Ueq and Uiso of
Antao et al. 2008 (room temperature), the Ueq of McMullan et al. 1996 at
all six temperatures (295 to 1200K, without U11(Cl) at 700K and Na at
1200K) and the Uiso of Na and Cl of Hassan et al. 2004 (Table 2, 301 to
1255K), with the slopes in the comments (plots to 1300K), and of the
phonon spectra, and the summary of `results/summary.md`. The curves of
NCrystal 4.4.6 (with the uij of `results/`, as
`Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat`, written by
`scripts/produce.py` to `output/`) and the curves of the Materials
Project (`output/Na4Si3Al3O12Cl_sg218_Sodalite_mp.ncmat`) are extra data
files, with reasons saying where they do better and worse. Of Hassan et al., O is left out (0.0024
Aa^2 at 301K, below the zero-point motion of O in the curves, 0.0036 Aa^2),
and Al and Si too (the same value for both in each refinement, as if
constrained to be equal).

## Open issues

- Proposed VDOS curves of phonondb, based on the heat capacity of the
  anhydrous sample of Komada et al. 1995 (those of NCrystal 4.4.6 are up
  to 38% above it) and on the rise of the framework msd with temperature.
  No candidate passes the heat capacity check: the proposed Cv is above
  the measured Cp by up to 3.7%, that of the Materials Project by up to
  3.4%. A decision for the maintainer.
- The phonondb calculation uses a supercell of one cell without Born
  charges, that of the Materials Project has Born charges that distort
  its acoustic branches near Gamma. A calculation with a larger supercell
  and consistent long range terms (e.g. own DFT) would be a further
  candidate (a 2x2x2 supercell has 368 atoms).
- The four room temperature refinements spread more than the curves
  differ. The rise of the msd from 295 to 700K (McMullan et al. 1996)
  favours the proposed curves for Al, Si and O. Na and Cl rise 1.2 to 1.3
  times faster than the proposed curves, as anharmonic cage ions may:
  harmonic curves can not show it.
- Other files with curves of the same origin (phonondb of 2018 with
  OCLIMAX, grids starting at a few meV) may have the same low energy
  excess. For YAG, MgAl2O4 and BeF2 it is smaller (msd 8-17% above
  phonopy).

## References

- S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby, Can. Mineral.
  46, 1501 (2008), https://doi.org/10.3749/canmin.46.5.1501
- I. Hassan, S. M. Antao, J. B. Parise, Am. Mineral. 89, 359 (2004),
  https://doi.org/10.2138/am-2004-2-315, COD 9003318 and 9003323, the
  melting point, and the Uiso from 301 to 1255 K.
- R. K. McMullan, S. Ghose, N. Haga, V. Schomaker, Acta Cryst. B 52, 616
  (1996), https://doi.org/10.1107/S0108768196004132, COD 2101556, and
  the U from 295 to 1200 K.
- I. Hassan, H. D. Grundy, Acta Cryst. B 40, 6 (1984),
  https://doi.org/10.1107/S0108768184001683, COD 1000028, and the Ueq.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23145,
  https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
- J. Schliesser, K. Lilova, E. M. Pierce, L. Wu, D. M. Missimer, B. F.
  Woodfield, A. Navrotsky, J. Chem. Thermodyn. 114, 14 (2017),
  https://doi.org/10.1016/j.jct.2017.05.035
- N. Komada, E. F. Westrum, B. S. Hemingway, M. Yu. Zolotov, Y. V.
  Semenov, I. L. Khodakovsky, L. M. Anovitz, J. Chem. Thermodyn. 27, 1119
  (1995), https://doi.org/10.1006/jcht.1995.0116
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569 (OCLIMAX)
