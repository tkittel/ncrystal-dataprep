# ZrO2_sg14_Zirconia

## Summary

- **Cell and citation replaced**: the file of NCrystal 4.4.6 cited Whittle
  et al. 2006 (COD 1528984), a study of cesium tungstate pyrochlores in
  which ZrO2 is a by-phase. Its positions are exactly those of the neutron
  refinement of Howard et al. 1988 (COD 9016714), with a slightly
  different cell. The proposed file has Howard's cell and positions and
  cites it: a=5.1505, b=5.2116, c=5.3173 Aa, beta=99.23 (P2_1/c, 14:b1).
  Volume +0.19%, density from 5.8203 to 5.8094 g/cm3. Bragg cross sections
  change by 0.34% on average.
- **uij added** for all 3 sites (Zr anisotropy 0.14, O1 1.24, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-2858).
- **Header**: mineral name, phase range (to about 1440-1480K instead of
  1443K), compatible entries (Suzuki-Muresan et al. 2010 added), dead
  phonondb address, tool name and OCLIMAX authors fixed, note that the
  VDOS curves are too soft at low energies.
- **NCRYSTALMATCFG[dcutoff=0.2] left out** (`docs/ncmat_style.md`):
  NCrystal chooses dcutoff itself (0.1 Aa for this file), 59138 hkl families
  instead of 16470. The coherent elastic cross section rises by 2.4 to
  2.6% at 0.2 to 0.3 Aa at 293.15 K (21 to 35% at 20 K), the scattering
  cross section by at most 0.35% (6.4% at 20 K), and neither changes by
  more than 0.02% from 0.4 Aa.
- **VDOS of phonondb mp-2858 proposed**
  (`output/ZrO2_sg14_Zirconia.ncmat`): against the adiabatic calorimetry
  of pure monoclinic ZrO2 of Tojo et al. 1999 (14.3 to 300.9K), the
  harmonic Cv of the curves of NCrystal 4.4.6 is 36%, 23% and 13% above
  the measured Cp on average from 20 to 30, 30 to 60 and 60 to 100K, that
  of phonondb 8.6%, 7.8% and 5.7% (standard deviation of the measurements
  0.3% at 50K). Entropy at 298.15K: +6.5% and +3.1%. Neither agrees within
  the uncertainties, phonondb is far closer. `results/` keeps the curves of
  NCrystal 4.4.6, with a header note that they are too soft at low
  energies, until the maintainer decides.
- **For the maintainer**: the VDOS curves (see Dynamics).

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Zr-O [Aa] | Bragg, mean diff. to COD 9016714 |
| --- | --- | --- | --- | --- | --- |
| COD 9016714 (Howard et al. 1988, neutron powder) | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | |
| COD 1528984 (Whittle et al. 2006), NCrystal 4.4.6 | 5.1462 5.2082 5.3155 99.249 | 140.62 | 5.820 | 2.051-2.265 | 0.34% |
| COD 2300296 (Suzuki-Muresan et al. 2010, 298K) | 5.1477 5.2096 5.3164 99.215 | 140.73 | 5.816 | 2.037-2.261 | 0.57% |
| COD 9007485 (Smith and Newkirk 1965) | 5.145 5.2075 5.3107 99.23 | 140.49 | | | (refused) |
| mp-2858 (relaxed) | 5.154 5.2281 5.3297 99.437 | 141.67 | 5.777 | 2.056-2.264 | 0.79% |
| phonondb mp-2858 (PBEsol) | 5.1305 5.2157 5.2962 99.578 | 139.73 | | | |
| proposed file | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | 0.32% (0.00% without uij) |

The review finding is confirmed: COD 1528984 has the positions of Howard
et al. to all digits, with a cell 0.19% smaller in volume, apparently
refined for a by-phase. Howard's refinement (high resolution neutron
powder data at room temperature) is the primary source, so its cell is
used too. The X-ray cells (Smith and Newkirk 1965, Suzuki-Muresan et al.
2010) and the molar volume of Robie and Hemingway 1995 (21.15 cm3, 140.5
Aa^3) are 0.1-0.3% smaller than Howard's: small, and within the spread
of the measurements. COD 9007485 cannot be loaded (U22 of Zr is
negative, see UPSTREAM_ERRORS.md), so it is not listed as compatible.

The phase range of NCrystal 4.4.6 (0 to 1443K, i.e. 1170C, a common value
for the start of the monoclinic to tetragonal transition on heating) is
close to the 1478K of NIST-JANAF (table O-052). The transition is
martensitic with a wide hysteresis (Wang et al. 2006 give an equilibrium
temperature of 1367K). The header of the proposed file says "about
1440-1480K".

## Sources

- COD 9016714: C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B
  44, 116 (1988). Neutron powder, room temperature. Cell and positions
  used.
- COD 1528984: K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006).
  File of NCrystal 4.4.6, compared.
- COD 2300296: T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092
  (2010), X-ray powder, 298K. Compared.
- COD 9007485: D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965).
  Not loadable.
- Y. S. Touloukian, R. K. Kirby, R. E. Taylor and T. Y. R. Lee, Thermal
  Expansion: Nonmetallic Solids, Thermophysical Properties of Matter 13
  (IFI/Plenum, 1977): Table 95R (p. 451), recommended linear expansion of
  polycrystalline ZrO2 from 293 to 1400K only.
- mp-2858 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-2858 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db.
  Mesh 17x15x15, no imaginary modes. Same setting as Howard's (checked by
  the positions).
- NIST-JANAF table O-052 (4th edition, 1998, page 1769, evaluation of
  1965): Cp and S. Its text (read in the PDF of the oxygen volume at
  janaf.nist.gov) says that the values below 298.15K come from the
  adiabatic calorimetry of Kelley 1944 (54.3 to 295K), with the entropy
  at 54.3K (0.5507 cal/(K mol)) from the Debye and Einstein functions
  fitted by Kelley, D(345/T) + E(513/T) + E(861/T), and gives an
  uncertainty of 0.33 J/(K mol) for S(298.15K), none for Cp. Above 298K:
  the enthalpy measurements of Coughlin and King 1950.
- T. Tojo, T. Atake, T. Mori, H. Yamamura, J. Chem. Thermodyn. 31
  (1999) 831: adiabatic calorimetry of pure monoclinic ZrO2 (powder from
  ZrOCl2.8H2O, calcined at 1770K, mass fractions of SiO2, Fe2O3, Na2O and
  Al2O3 below 1e-4, 38.318 g), 149 measured points from 14.286 to
  300.88K on ITS-90 (Table 1), standard deviation within 0.3% at 50K and
  0.1% above 100K (p. 833), and smoothed functions from 15K (Table 3,
  below 13K a graphical extrapolation). Both tables transcribed into
  `input/` (`scripts/fetch.py`).
- Kelley 1944 (not held, not open): through NIST-JANAF (Cp at 100 and
  200K) and the fit it quotes. Tojo et al. compare with it in their Fig.
  3 (figure only).
- Low temperature heat capacities not held: Nevitt et al. 1990 (2.75 to
  350K, below 30K in a figure only and from a 2 g sample, as Tojo et al.
  note) and Shirakami et al. 1995. The ThermoML archive of NIST TRC has
  only the high temperature calorimetry of Moriya and Navrotsky 2006
  (from 970K).
- H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, doi
  10.1107/S010876819100856X: neutron powder diffraction (D2B, ILL) of
  undoped ZrO2 on cooling from 1900 K. Deposited supplement SUP 54414:
  positions, isotropic B and occupations (p. 2), anisotropic temperature
  factors (p. 4) and lattice constants (p. 6) of the monoclinic phase at
  1270 to 1100 K and at 300 K, in `input/boysen1991_*_monoclinic.csv`
  (two independent transcriptions, spot-checked against the page).
- F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, doi
  10.1107/S0108768190007509: the same kind of sample on heating. From
  its deposited supplement SUP 53479 (poor microfilm) only the positions,
  isotropic B and cells of the monoclinic phase at room temperature and
  1107 K are used (`input/frey1990_*_monoclinic.csv`), the room
  temperature run being labelled 1025 K in the summary table and 293 K in
  the computer listing.
- Inelastic neutron scattering: Li et al. 2015 measured the phonon DOS
  of monoclinic ZrO2 from 300 to 1373K (open access), only in figures.
  Not used: Zr and O scatter almost only coherently (coherent 6.44 and
  4.23 b, incoherent 0.02 and 0.0008 b, NCrystal atom data), so a powder
  spectrum gives the DOS only in the incoherent approximation, weighted
  by the cross sections over the masses, and is weak evidence next to the
  calorimetry. Digitising its figures (`fetch.digitised`) would add
  little.
- EXFOR: searched (all processes, all energies) for
  `ZRO2|ZR-O2|ZIRCONI.?OX|ZIRCONIA|BADDELEYITE` (106 subentries) and
  `40-ZR-CMP` (one, resonances of 93Zr). The thermal total cross sections
  found are for a ZrO2 single crystal (Harvey, EXFOR 13761009 and
  14225003), probably stabilised cubic zirconia (19.6 barn per formula
  unit at 1-5 eV, against 13.8 barn free atom, so the normalisation is
  unclear), and early data (Havens 1947, 12184025, and Dunning 1935, one
  point). None is used for validation.

## Structure

Howard's cell and positions (Zr 0.2754 0.0395 0.2083, O1 0.0700 0.3317
0.3447, O2 0.4496 0.7569 0.4792):

![Structures compared](results/plots/structures.svg)

The positions of phonondb (PBEsol), in Howard's cell, differ from
Howard's by 0.02 (Zr), 0.04 (O1) and 0.01 Aa (O2), which changes the
Bragg cross sections by 0.6%: measured positions are better here.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Zr | 0.00272 0.00281 0.00312 | 0.14 |
| O1 | 0.00329 0.00430 0.01095 | 1.24 |
| O2 | 0.00378 0.00468 0.00482 | 0.24 |

They change the Bragg cross section by 0.32% on average.

Measured shapes: Boysen et al. 1991 (neutron powder, anisotropic
refinement, deposited supplement SUP 54414) give the beta_ij of all sites
on cooling from the tetragonal phase (1270 to 1100 K) and at 300 K after
the transformation (their Ueq reproduce the printed B with the cell of
the same run). Principal msd (Aa^2), anisotropy, and the angle of the
largest axis (O2: the smallest, its two larger ones being nearly equal in
phonondb) to that of phonondb:

| Site | phonondb, 293 K | Boysen, 300 K | Boysen, 1100 K | Boysen, 1150 and 1190 K |
| --- | --- | --- | --- | --- |
| Zr | 0.00272 0.00281 0.00312, 0.14 | 0.00305 0.00611 0.01309, 1.35, 33 deg | 0.0109 0.0136 0.0223, 0.73, 47 deg | 0.72 and 0.41, 54 and 56 deg |
| O1 | 0.00329 0.00430 0.01095, 1.24 | 0.00711 0.01006 0.01864, 0.97, 13 deg | 0.0175 0.0270 0.0591, 1.20, 5 deg | 1.21 and 1.37, 2 and 4 deg |
| O2 | 0.00378 0.00468 0.00482, 0.24 | 0.00960 0.01008 0.01332, 0.34, 63 deg | 0.0212 0.0243 0.0289, 0.31, 49 deg | 0.29 and 0.39, 34 and 27 deg |

The shape of O1, the only strongly anisotropic site and the one that
matters for the cross sections, is confirmed: its largest axis lies
within 2 to 5 deg of that of phonondb from 1100 to 1190 K (13 deg at 300
K), with an anisotropy of 1.20 to 1.37. O2 is nearly isotropic in both.
Zr comes out more anisotropic than calculated, most at 300 K, where the
publication finds static disorder and microstrain after the
transformation (B extrapolates to a non-zero value at 0 K), and with a
different orientation. At 1220 and 1270 K the monoclinic phase is the
minority and its values scatter (left out). Frey et al. 1990 also give
anisotropic values (deposited supplement SUP 53479), but on a poor
microfilm: not used for shapes.
An independent sum over the sites and uij (d>0.8 Aa, 521 hkl) agrees to
7e-14. Negating the off-diagonal uij of O gives deviations of 1.5.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Zr at 293K [Aa^2] | 0.00332 | 0.00298 | 0.00288 | | 0.00418 (Howard, Uiso) |
| msd O at 293K [Aa^2] | 0.00598 | 0.00540 | 0.00530 | | 0.00640 (mean of O1, O2) |
| mean energy Zr, O [meV] | 27.8, 53.9 | 28.8, 54.8 | | | |
| S at 298.15K [J/(K mol atoms)] | 17.68 | 17.12 | | 17.13 | 16.79 (JANAF) |

The phonopy column uses a 17x15x15 mesh and is 2 to 3% below the
phonondb curves, whose msd agree within 0.4% with the converged phonopy
values of the triage (`triage.json`: 0.00297 and 0.00539 Aa^2, not
recomputed in this folder). The file is 11% above the phonondb curves.

The curves of NCrystal 4.4.6 (phonondb of 2018 and OCLIMAX, by K. Ramic,
grid from 8.25 meV for Zr and 9.75 meV for O, with E^2 below) against
phonondb entry mp-2858 as retrieved in 2026 (analysed with phonopy,
`scripts/phonons.py`, no imaginary modes, proposed) and the total DOS of
the Materials Project:

![VDOS](results/plots/vdos.svg)

### Heat capacity and entropy

Tojo et al. 1999 measured Cp of pure monoclinic ZrO2 by adiabatic
calorimetry from 14.3 to 300.9K (149 points, Table 1), with a standard
deviation within 0.3% at 50K and 0.1% above 100K (none stated below 50K),
and give smoothed values from 15K (Table 3, S(298.15K) = 49.79 J/(K mol)).
The harmonic Cv of the curves against the measured Cp (dashed: the fit of
Kelley 1944 quoted by NIST-JANAF against the same points), and the
harmonic entropy against the smoothed one, per mol of atoms:

![Tojo et al. 1999](results/plots/tojo.svg)

Against the smoothed values (Table 3):

| T [K] | Cv/Cp-1, NCrystal 4.4.6 | phonondb | MP | S/S-1, NCrystal 4.4.6 | phonondb | MP |
| --- | --- | --- | --- | --- | --- | --- |
| 15 | +27.4% | -6.3% | +1.1% | | | |
| 20 | +39.3% | +6.9% | +14.1% | +27.5% | -5.8% | +0.1% |
| 30 | +31.9% | +9.0% | +12.6% | +33.3% | +4.7% | +10.0% |
| 50 | +19.8% | +7.3% | +8.3% | +26.0% | +7.4% | +9.9% |
| 100 | +9.7% | +4.8% | +4.9% | +15.5% | +6.1% | +6.8% |
| 200 | +4.0% | +2.3% | +2.3% | +9.0% | +4.2% | +4.4% |
| 298.15 | +1.5% | +0.7% | +0.7% | +6.5% | +3.1% | +3.2% |

The entropy at 15K is left out (Tojo et al. extrapolate below 13K). The
mean Cv/Cp-1 over the measured points:

| Range [K] | points | NCrystal 4.4.6 | phonondb | MP |
| --- | --- | --- | --- | --- |
| 14-20 | 5 | +31.4% | -2.1% | +5.4% |
| 20-30 | 8 | +36.2% | +8.6% | +14.0% |
| 30-60 | 16 | +23.0% | +7.8% | +9.4% |
| 60-100 | 22 | +12.6% | +5.7% | +5.9% |
| 100-200 | 50 | +6.2% | +3.4% | +3.4% |
| 200-301 | 48 | +2.6% | +1.4% | +1.4% |

Debye temperature from Cp at the lowest point (14.286K): measured 553K,
NCrystal 4.4.6 514K, phonondb 570K, MP 556K. At 0K (Cv/T^3 at 1K, E^2
below the grids): NCrystal 4.4.6 520K, phonondb 587K (the MP DOS does not
resolve the E^2 limit). Tojo et al. give no T^3 coefficient (their Debye
temperatures are in their Fig. 2 only).

The curves of NCrystal 4.4.6 are far too soft at low energies: from 14 to
60K their Cv is 23 to 36% above the measured Cp, and still 13% from 60 to
100K, while the standard deviation of the measurements is 0.3% at 50K.
Since a harmonic Cv can not exceed Cp, these excesses are lower bounds of
the error. phonondb is also too soft from 20 to 200K (Cv 3 to 9% above
Cp), but its acoustic limit is slightly too stiff: below 20K its Cv falls
below the measured Cp (-2.1% from 14 to 20K, Debye temperature 570K at
14.3K against 553K). The Materials Project DOS is close to phonondb above
60K and softer below (+14% from 20 to 30K). No Cp - Cv correction is
applied: it is negligible below about 100K, and above, Cv is above the
measured Cp for all curves up to 300K, so the excess is a lower bound of
the error whatever Cp - Cv is. The recommended expansion of Touloukian et
al. 1977 (Table 95R, p. 451) starts at 293K, and no measured bulk modulus
of monoclinic ZrO2 is among the sources read.

**Tojo et al. against Kelley 1944.** Below 298K NIST-JANAF O-052 rests
on the heat capacity of Kelley 1944 from 54.3K and the fit it quotes,
against which phonondb is 2 to 3% too soft and the curves of NCrystal
4.4.6 7.5 to 13%. Kelley's fit is 4.6%, 2.0% and
0.3% above the Cp of Tojo et al. at 54.3, 100 and 200K (NIST-JANAF: +1.9%
at 100K, +0.2% at 200K), and NIST-JANAF gives S(298.15K) = 50.36 J/(K
mol), 1.1% above Tojo et al. (who quote 50.33(33) from Kelley, extrapolated
below 52K). So against Tojo et al. both sets of curves are softer than
against Kelley's data, by 2 to 5 points from 54 to 100K, and below 54K,
measured only by Tojo et al., the curves of NCrystal 4.4.6 are worst (36%
from 20 to 30K), as for the curves made the same way for HfO2 (see
HfO2_sg14_HafniumOxide). The ranking is the same against either.

At higher temperatures, against NIST-JANAF (lower panel: the change of
all phonon energies which would match the measured entropy, positive when
the curves are too soft). From 500K on both Cv are below Cp by more than
they differ (thermal expansion and anharmonicity):

![Heat capacity and entropy](results/plots/thermo.svg)

### Displacements

![msd](results/plots/msd.svg)

The Uiso of Howard et al. 1988 (neutron powder, room temperature) are
1.25 (Zr) and 1.06 (O) times the msd of NCrystal 4.4.6, 1.40 and 1.18
times those of phonondb. Uiso from powder data can include static
disorder, and other refinements scatter widely (Suzuki-Muresan et al.
2010, X-ray, COD 2300296: Zr 0.0045(3), O 0.014(2) and 0.017(3) Aa^2,
far above both, and the neutron refinement of Fukui et al. 2019, COD
2108450, below both, see triage.json), so they do not decide between the
curves. The neutron refinements of Boysen et al. 1991 (300 K, after the
transformation from the tetragonal phase) and Frey et al. 1990 (room
temperature, after heating) give Ueq of 0.00742 and 0.00663 Aa^2 (Zr) and
0.0115 and 0.0102 Aa^2 (O, mean of O1 and O2), 2.0 to 2.2 (Zr) and 1.7 to
1.9 (O) times the msd of NCrystal 4.4.6, 2.2 to 2.4 and 1.9 to 2.1 times
those of phonondb: both publications find static disorder in the
monoclinic phase. At 1100 K, on cooling, Boysen et al. give 0.0156 (Zr)
and 0.0297 Aa^2 (O), 1.30 and 1.51 times the msd of NCrystal 4.4.6, 1.46
and 1.70 times those of phonondb. These measurements, all above the msd
of both curve sets, can not tell them apart either. The larger
msd of NCrystal 4.4.6 (Zr +11%, O +11%) come from the low energy modes
that the heat capacity shows to be too soft.

### Choice

phonondb mp-2858 is proposed (`output/ZrO2_sg14_Zirconia.ncmat`): against
the calorimetry of Tojo et al. 1999 its Cv is 6 to 9% above the measured
Cp from 20 to 100K and its entropy 3.1% above at 298.15K, while the curves
of NCrystal 4.4.6 are 13 to 36% and 6.5% above. Neither agrees with the
measurements within their uncertainties (0.1 to 0.3%). With phonondb the
msd at 293K are 10% smaller, and the total cross section at 293.15K
changes by +0.04% (1 to 2 Aa), -0.5% (4 to 6 Aa) and -2.2% (8 to 12 Aa)
for the polycrystal, and by -11%, -3.4% and -2.3% without Bragg
scattering. `results/ZrO2_sg14_Zirconia.ncmat` keeps the curves of
NCrystal 4.4.6, with a header note that they are too soft (citing Tojo et
al.), until the maintainer decides.

## Validation

No usable measured cross sections (see Sources). The file of NCrystal
4.4.6, the same with the quick fix and the proposed file at 293.15 and
77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed data file as final: plots of the
heat capacity (10 to 500K, where Cp exceeds the Cv of both curve sets by
more than they differ) against the measured points of Tojo et al. 1999
(14.3 to 300.9K) and NIST-JANAF O-052 (shown as calculated), of the
entropy (10 to 1400K, the monoclinic phase) against the smoothed entropy
of Tojo et al. (15 to 300K) and NIST-JANAF, of the msd of Zr and O
against the Uiso of Howard et al. 1988 (COD 9016714, 295K, O the mean of
O1 and O2, no uncertainties, and on request Boysen et al. 1991 and Frey
et al. 1990, raised by static disorder), and of the phonon spectra, and the summary
of `results/summary.md`. The fit of Kelley 1944 is no longer shown: the
measurements of Tojo et al. cover its range. Not shown: measured Cp below
14K and phonon spectra (none among the data used), the other refinements
of Uiso (scattered, see Dynamics).

## Open issues

- VDOS curves of NCrystal 4.4.6 or of phonondb mp-2858 (proposed): for
  the maintainer.
- The phonon DOS measured by Li et al. 2015 (inelastic neutron
  scattering, 300K up) is only shown in figures and is not used: with
  coherent scatterers only it is weak evidence.
- There is no own calculation (`open.json` says what it needs). With
  phonondb still 5 to 9% too soft in Cv from 20 to 100 K, an own DFPT at
  the measured cell or with a stiffer functional would be the next
  candidate, judged against the calorimetry of Tojo et al. 1999.
- At 77K and 20K NCrystal warns that the uij shape of O (O1:
  largest/smallest msd 3.32 at 293K) is only reproduced up to 2.93 and
  2.29 by the VDOS of NCrystal 4.4.6 (2.59 at 77K with phonondb): the
  shapes are for 293K. Harmless, as for Y2SiO5.
- How Whittle et al. obtained the ZrO2 structure (not read).
- The measured shapes of Zr and O2 (Boysen et al. 1991) differ in
  orientation from phonondb, Zr also in size (anisotropy 0.4 to 1.35
  against 0.14). Both sites are nearly isotropic in phonondb, and the
  measured values at 300 K carry static disorder: kept as calculated.

## References

- C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B 44, 116 (1988),
  https://doi.org/10.1107/S0108768187010279, COD 9016714.
- H. Boysen, F. Frey, T. Vogt, Acta Cryst. B 47, 881 (1991),
  https://doi.org/10.1107/S010876819100856X, deposited supplement SUP
  54414.
- F. Frey, H. Boysen, T. Vogt, Acta Cryst. B 46, 724 (1990),
  https://doi.org/10.1107/S0108768190007509, deposited supplement SUP
  53479.
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528984.
- D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965),
  https://doi.org/10.1107/S0365110X65002402, COD 9007485.
- T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092 (2010),
  https://doi.org/10.1107/S0021889810032358, COD 2300296.
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995).
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys.
  Chem. Ref. Data, Monograph 9 (1998), table O-052,
  https://doi.org/10.18434/T42S31
- K. K. Kelley, Ind. Eng. Chem. 36, 377 (1944),
  https://doi.org/10.1021/ie50412a022, as evaluated in NIST-JANAF, not
  held.
- J. P. Coughlin, E. G. King, J. Am. Chem. Soc. 72, 2262 (1950), as
  cited by NIST-JANAF.
- M. V. Nevitt, Y. Fang, S.-K. Chan, J. Am. Ceram. Soc. 73, 2502 (1990),
  https://doi.org/10.1111/j.1151-2916.1990.tb07619.x, not held.
- T. Shirakami, T. Tojo, T. Atake, T. Mori, H. Yamamura, Thermochim.
  Acta 267, 415 (1995), https://doi.org/10.1016/0040-6031(95)02499-9,
  not held.
- T. Tojo, T. Atake, T. Mori, H. Yamamura, J. Chem. Thermodyn. 31, 831
  (1999), https://doi.org/10.1006/jcht.1998.0481
- Y. Moriya, A. Navrotsky, J. Chem. Thermodyn. 38, 211 (2006),
  https://doi.org/10.1016/j.jct.2005.05.002
- W. Zhou, Q. Shi, B. F. Woodfield, A. Navrotsky, J. Chem. Thermodyn. 43,
  970 (2011), https://doi.org/10.1016/j.jct.2011.02.002
- C. W. Li et al., Phys. Rev. B 91, 144302 (2015),
  https://doi.org/10.1103/PhysRevB.91.144302
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2858,
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
