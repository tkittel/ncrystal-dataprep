# SiO2-alpha_sg154_AlphaQuartz

## Summary

What changed against the file of NCrystal 4.4.6 (`results/` and the
proposed `output/SiO2-alpha_sg154_AlphaQuartz.ncmat` are the same file):

- **Structure unchanged** (Antao et al. 2008, COD 9013321, X-ray powder:
  a=4.9134, c=5.4051 Aa), written with the representative positions of
  the CIF file (Si .47 0 2/3 instead of the equivalent 0 .47 1/3, O
  .4146 .2678 .78543).
- **uij added** for both sites: shapes at 293K from phonondb (mp-7000,
  PBEsol, calculated for the mirror image P3_121 and mapped onto P3_221 by
  inversion), magnitudes from the VDOS.
  Anisotropy 0.39 (Si) and 1.10 (O), against 0.29 to 0.36 and 0.98 to 1.09
  measured by Kihara (1990) from 298 to 838K. Along the principal axes at
  298K the msd of the file are 0.69 to 1.31 times those of the five room
  temperature refinements, within their spread, and the axes of O agree
  within 3 degrees (9 for Levien et al. 1980). Without Bragg scattering the
  cross section drops by 0.1 to 2.4% from 1 meV to 0.3 eV (orientation
  averaged Debye-Waller factor). Bragg cross sections change by up to 0.05
  barn/atom (rms 1.3%).
- **VDOS curves unchanged** (VASP, Phonopy and OCLIMAX, K. Ramic). They
  beat phonondb and the Materials Project on the heat capacity (-5.5 to
  +6.2% from 20 to 300K, against +1 to +29% and +1 to +21%) and the entropy
  (-1.5%, against +5.5% and +4.4%), which decide. phonondb is as close or
  closer on the msd (Kihara 1990 at 298K: Si -5%, O 0%, against -8% and
  -5%, mean of the five room temperature refinements: -2% and +4%,
  against -5% and -1%, while the refinements spread over 40% and 24%) and
  on the single crystal cross sections at 1.5 to 4 meV (measured/curve
  1.01 against 1.06 for Rustad et al., 1.14 against 1.20 for Harvey and
  Smith), but these do not decide (see Choice). Below 15K the heat
  capacity of the kept curves is too high (+29% at 15K, +115% at 10K):
  the curves start at 9.5 meV, and the E^2 extrapolation below gives too
  many low energy phonons. That extrapolated part holds 2% of the modes but
  42% (Si) and 39% (O) of the msd at 293K, with an error the heat capacity
  shows but can not size. No candidate agrees with the measured Cp within
  its uncertainty. Cooled quartz filters are not affected: at 77K
  the three candidates give single crystal cross sections within 1.3%
  below 5 meV, where absorption is 81% or more of the total.
- **Header**: phase range 0 to 847K (was 850K, NIST-JANAF O-037), COD
  2100188 removed from the compatible entries (quartz refined along as a
  side phase in a paper on aragonite), COD 9005017, 9000775, 2300370 and
  mp-6930 added, all five Antao authors, references completed (Kresse and
  Furthmuller, Togo and Tanaka, OCLIMAX has two authors, not three), the
  heat capacity, entropy, msd and uij against measurements, and the limit
  of the incoherent approximation for single crystals with numbers.
- **New validation data**: single crystal total cross sections (Harvey
  and Smith, ORELA, Rustad et al. 1965), free and epithermal cross
  sections (Waschkowski and Koester 1976, Rayburn and Wollan 1965,
  vitreous silica of Blostein and Dawidowski as extra), Cp from 10 to
  300K (NBS Monograph 21) and 340 to 597K (Hemingway 1987), S(298.15K)
  (CODATA as given by Hemingway), msd and uij from 298 to 838K (Kihara
  1990) and at room temperature (Wright and Lehmann 1981, Le Page and
  Donnay 1976, Levien et al. 1980, Lignie et al. 2012), and the measured
  dispersion at 20K (Strauch and Dorner 1993) against the branches of
  phonondb and the Materials Project.
- **Not proposed**: phonondb (mp-7000) and the Materials Project
  (mp-6930), as extra data files on the validation page.

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Si-O [Aa] | Bragg, mean diff. to COD 9013321 |
| --- | --- | --- | --- | --- | --- |
| COD 9013321 (Antao 2008, X-ray powder), file of NCrystal 4.4.6 | 4.9134 5.4051 | 113.01 | 2.6486 | 1.605-1.611 | 0.62% (no uij) |
| COD 9005017 (Kihara 1990, X-ray, 298K) | 4.9137 5.4047 | 113.01 | 2.6486 | 1.605-1.613 | 0.34% |
| COD 9000775 (Levien et al. 1980, X-ray, 1 atm) | 4.916 5.4054 | 113.13 | 2.6457 | 1.605-1.614 | 0.21% |
| COD 2300370 (Lignie et al. 2012, X-ray, 298K) | 4.9164 5.4084 | 113.21 | 2.6439 | 1.607-1.613 | 0.45% |
| COD 5000035 (Will et al. 1988, synchrotron powder) | 4.9124 5.4039 | 112.93 | 2.6504 | 1.605-1.611 | 0.64% |
| COD 2100188 (Caspi et al. 2005) | 4.9143 5.4058 | 113.06 | 2.6474 | 1.601-1.605 | 1.07% |
| mp-6930 (relaxed) | 4.9166 5.4316 | 113.71 | 2.6324 | 1.611-1.616 | 0.72% |
| file with uij | 4.9134 5.4051 | 113.01 | 2.6486 | 1.605-1.611 | 0.37% |

All room temperature refinements agree within 0.2% in volume, so the
structure is kept. COD 2100188 (listed as compatible in NCrystal 4.4.6)
is quartz refined along with aragonite in Caspi et al., "On the structure
of aragonite", with Si-O 0.3% short. It deviates most and is removed. COD
9005017 and 9000775 use an origin shifted by c/3 and are loaded in
permissive mode for the comparison.

Left out of the displacement comparisons:

- COD 9011493 (Glinnemann et al. 1992, Z. Kristallogr. 198, P3_121, in a
  pressure cell at room pressure): Ueq of Si 0.0044 Aa^2, 35% below
  Kihara.
- COD 9013321 (Antao et al. 2008, the structure used): powder data, no
  temperature stated, and U23 of Si +0.00055 Aa^2, the opposite sign to
  all single crystal refinements.
- COD 5000035 (Will et al. 1988): no displacements.
- COD 2100188: a side phase.

The phase range was wrong: NIST-JANAF (table O-037) has the alpha-beta
transition at 847K.

## Sources

- COD 9013321 (structure used), 9005017, 9000775, 2300370, 5000035 and
  2100188, compared (`structures.svg`).
- phonondb mp-7000 (A. Togo, PBEsol, CC BY 4.0, P3_121, with Born
  charges),
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d.
  Mesh 19x19x15, 12 slightly imaginary modes (lowest -0.43 THz). Mapped
  onto the P3_221 setting of the file by inversion. Gives the uij shapes,
  and a candidate VDOS.
- Materials Project mp-6930 (pheasy force constants, CC BY 4.0), CIF,
  force constants, and the Born effective charges and electronic
  dielectric tensor of the same phonon document (`mp-6930_born.json`,
  retrieved on 2026-12-30, applied by `phonons.load_mp`). The phonon
  document was updated on 2026-12-24. The force constants retrieved on 2026-12-26 differ from
  those retrieved on 2026-12-13 (rms 0.017, largest 0.28 eV/Aa^2, two
  fetches agree exactly), and give an unstable in-plane acoustic
  branch: without the Born charges 198 imaginary modes on 19x19x15 (lowest
  -1.60 THz, e.g. -1.52 THz at (0.1,0,0)), against none before. Those of
  2026-12-26 are used, with the Born charges and the imaginary modes left
  out of the VDOS: 160 imaginary modes (lowest -1.24 THz), as the Born
  charges make the in-plane branch less unstable but the transverse
  acoustic branch along Gamma-A unstable up to xi=0.15 (-0.41 THz at
  xi=0.1). Those of 2026-12-13 had the lowest branch along Gamma-A 27 to
  34% above the data of Strauch and Dorner from xi=0.2 to 0.4, those of
  2026-12-26 14 to 17% without the Born charges, and 32% below at xi=0.2
  and 17 to 19% above at xi=0.3 and 0.4 with them. The LO-TO splitting
  raises the highest mode at Gamma from 141.1 to 152.3 meV (LO along c). Other materials
  with inputs from the Materials Project could change in the same way on
  a refetch.
- NIST-JANAF table O-037 (quartz): Cp and S, an evaluation, shown in
  `thermo.svg` only.
- Tables transcribed from the publications (`input/*.csv`, each checked
  against the page): Kihara (1990) Tables 1 and 3, Wright and Lehmann
  (1981) Table I, Levien et al. (1980) Table 3, NBS Monograph 21 Table 4
  (quartz column), Hemingway (1987) Table 2, Strauch and Dorner (1993)
  Tables 1 to 4. The sign of b23 of Si at 773K in Kihara's Table 3 is
  faint on the page: -2(2), as in COD 9005022 of the same refinement.
- EXFOR 14225002, 11586002, 20603002, 11026013 and 31503002. EXFOR
  13761008 (Harvey 1977, "Si2O3 single crystal") holds the same values as
  14225002 from 6 meV up, so it is not used.
- Searched in EXFOR for cooled quartz (QUARTZ, SIO2, SI-O, 14-SI-OXI,
  14-SI-CMP, any process): none. B. M. Rustad, J. Als-Nielsen, A.
  Bahnsen, C. J. Christensen, A. Nielsen, Rev. Sci. Instrum. 36 (1965) 48,
  https://doi.org/10.1063/1.1719323, measured single crystals of quartz
  at room temperature and 77K from 0.7 meV to 2 eV. Not held, no free copy
  found (closed at the publisher, OpenAlex lists no repository copy), and
  not asked for: at 77K the candidates differ by at most 1.3% below 5 meV
  (absorption 81% or more of the total), so it would not decide.
- Used as quoted only: Le Page and Donnay (1976), uij at room temperature
  as given in Table I of Wright and Lehmann (1981). The measured heat
  capacities behind NBS Monograph 21 (C. T. Anderson 1936, E. F. Westrum
  1955 as given by R. C. Lord and J. C. Morrow 1957) were not checked: the
  smoothed values of the compilation are used.

## Structure

![Structures compared](results/plots/structures.svg)

uij (Aa^2, CIF convention, U11 U22 U33 U12 U13 U23) of the file (phonondb
at 293K, scaled to the msd of the VDOS in the validation plots) and
measured. Kihara, Wright and Lehmann and Levien et al. use the same
representative sites as the file (their origin shifted by c/3).

| Site | Source | uij | Anisotropy |
| --- | --- | --- | --- |
| Si | phonondb, 293K | 0.00674 0.00494 0.00627 0.00247 -0.00010 -0.00020 | 0.39 |
| Si | Kihara 1990, X-rays, 298K | 0.00734 0.00560 0.00666 0.00280 -0.00017 -0.00035 | 0.36 |
| Si | Wright and Lehmann 1981, neutrons, 298K | 0.0056 0.0039 0.0052 0.00195 -0.0003 -0.0006 | 0.49 |
| Si | Le Page and Donnay 1976, X-rays | 0.0066 0.0051 0.0060 0.00255 -0.00015 -0.0003 | 0.35 |
| Si | Levien et al. 1980, X-rays | 0.00854 0.00716 0.00725 0.00358 -0.00001 -0.00002 | 0.24 |
| Si | Lignie et al. 2012, X-rays, 298K | 0.00752 0.00582 0.0068 0.00291 -0.00008 -0.00015 | 0.33 |
| O | phonondb, 293K | 0.01619 0.01171 0.01255 0.00949 -0.00337 -0.00526 | 1.10 |
| O | Kihara 1990, X-rays, 298K | 0.01642 0.01193 0.01258 0.00936 -0.00303 -0.00478 | 0.99 |
| O | Wright and Lehmann 1981, neutrons, 298K | 0.0137 0.0093 0.0109 0.0078 -0.0030 -0.0048 | 1.18 |
| O | Le Page and Donnay 1976, X-rays | 0.0156 0.0115 0.0119 0.0092 -0.0029 -0.0046 | 1.03 |
| O | Levien et al. 1980, X-rays | 0.01745 0.01322 0.01229 0.00973 -0.00291 -0.00408 | 0.84 |
| O | Lignie et al. 2012, X-rays, 298K | 0.0162 0.0118 0.0125 0.0094 -0.0029 -0.0044 | 0.97 |

Kihara's b^ij (x1e4) and Levien's beta_ij were converted with U_ij =
beta_ij / (2 pi^2 a*_i a*_j), which reproduces COD 9005017 and 9005022.
`compare.check_uij` (1806 hkl, d>0.5 Aa) agrees to 1e-13. With U13 and
U23 of O negated (the mirror image) the deviation of F^2 is 6.2.

![Bragg cross sections with other uij](results/plots/uij.svg)

With the uij shapes of Kihara or of Wright and Lehmann instead of those
of phonondb the Bragg cross section changes by at most 0.01 barn/atom
(rms 0.15%), without uij by up to 0.05 barn/atom (rms 1.3%).

## Dynamics

### Candidates

- The VDOS of the file (VASP, Phonopy and OCLIMAX, K. Ramic), from 9.5
  meV.
- phonondb mp-7000 (`output/..._phonondb.ncmat`).
- Materials Project mp-6930 (`output/..._mp.ncmat`).
- Force constants fitted to the measured dispersion (BvK): not
  applicable, `ncdataprep.bvk` handles monatomic cubic crystals only, and quartz
  has 9 atoms and 27 branches.
- No measured phonon spectrum of quartz in numerical form was found.

![VDOS](results/plots/vdos.svg)

### Against the measurements

At 293K unless stated, per atom:

| | file | phonondb | Materials Project |
| --- | --- | --- | --- |
| Harvey and Smith / curve (bragg=0), 1.5-4 meV | 1.248 | 1.182 | 1.187 |
| same, 4-10 meV | 1.185 | 1.145 | 1.134 |
| same, 10-30 meV | 1.213 | 1.173 | 1.156 |
| same, 30-100 meV | 1.100 | 1.063 | 1.050 |
| same, 0.1-0.3 eV | 1.088 | 1.067 | 1.060 |
| same, 3-100 eV | 1.037 | 1.037 | 1.037 |
| same, divided by that offset, 1.5-4 meV | 1.20 | 1.14 | 1.15 |
| same, divided by that offset, 4 meV-0.3 eV | 1.12 | 1.09 | 1.07 |
| Rustad et al. / curve (bragg=0), 1.5-4 meV | 1.064 | 1.007 | 1.012 |
| same, 4 meV-0.3 eV | 0.973 | 0.941 | 0.931 |
| same, 4-10 meV | 0.976 | 0.942 | 0.934 |
| same, 10-30 meV | 0.943 | 0.909 | 0.896 |
| same, 30-100 meV | 0.979 | 0.945 | 0.933 |
| same, 0.1-0.3 eV | 0.990 | 0.965 | 0.956 |
| Waschkowski and Koester / curve, 1.26 and 5.19 eV | 1.008 | 1.008 | 1.008 |
| Rayburn and Wollan / curve, 1.44 eV | 0.986 | 0.986 | 0.986 |
| msd Si [Aa^2] (Kihara 298K: 0.00673) | 0.00611 | 0.00628 | 0.00643 |
| msd O [Aa^2] (Kihara 298K: 0.01263) | 0.01187 | 0.01248 | 0.01267 |
| Kihara / curve - 1 at 298K, Si and O | +8%, +5% | +5%, 0% | +3%, -2% |
| curve / mean of the five refinements at room temperature - 1, Si and O | -5%, -1% | -2%, +4% | 0%, +6% |
| Kihara / curve - 1 at 597K, Si and O | +6%, +6% | +3%, +1% | +1%, -1% |
| Kihara / curve - 1 at 838K, Si and O | +23%, +37% | +19%, +30% | +16%, +28% |
| apparent Debye temperature below 5K [K] | 401 | 491 to 499 | 407 to 420 |
| Cv/Cp - 1, NBS Monograph 21, 10K | +115% | +47% | +81% |
| same, 15K | +29% | +36% | +34% |
| same, 20K | +6.2% | +29% | +21% |
| same, 30K | -4.2% | +19.6% | +12.5% |
| same, 50K | -4.7% | +11.8% | +7.9% |
| same, 100K | -1.3% | +7.4% | +6.3% |
| same, 200K | -1.2% | +3.3% | +3.0% |
| same, 300K | -2.0% | +1.0% | +0.8% |
| Cv/Cp - 1, Hemingway, 340 to 597K | -1.8 to -4.6% | +0.2 to -3.6% | +0.1 to -3.6% |
| S(298.15K) [J/(K mol SiO2)] (CODATA 41.46(20)) | 40.82 (-1.5%) | 43.73 (+5.5%) | 43.30 (+4.4%) |
| dispersion, f/f_calc - 1, mean and rms (234 points) | | +2.9%, 5.9% | +1.5%, 5.2% |
| lowest branch at A [THz] (measured 1.90) | | 1.37 | 1.81 |
| lowest branch along Gamma-A, xi=0.1 to 0.4 | | -11 to -23% | imaginary at 0.1, -32% at 0.2, +17 to +19% |
| imaginary modes, 19x19x15 | | 12 (to -0.43 THz) | 160 (to -1.24 THz) |
| single crystal (bragg=0) / file - 1 at 77K, 0.5-5 meV | | +1.3% at most | +1.2% at most |

The Materials Project column is with its Born charges. Without them (the
force constants of 2026-12-26 alone) it had msd Si 0.00602 and O 0.01226
Aa^2 (Kihara / curve - 1 at 298K +10%, +2%), Cv/Cp - 1 +50% at 10K, +19%
at 20K and +7.7% at 50K, S(298.15K) 43.25 J/(K mol SiO2) (+4.3%), an
apparent Debye temperature of 469 to 479K below 5K, and dispersion +2.0%
(mean) and 5.7% (rms). With the Born charges the curves hold more weight
below 6 meV (fewer imaginary in-plane modes are left out, and the
transverse acoustic branch along c is softer near Gamma), which raises Cv
below 20K and the msd.

The force constants behind the VDOS of the file are not available, so
its dispersion can not be compared.

Below 5K the heat capacity follows the T^3 law of the acoustic phonons
(below about 2 meV). For the kept curves these are the E^2 extrapolation
below 9.5 meV, with an apparent Debye temperature of 401K, against 491 and
407K for phonondb and the Materials Project (unstable along c near Gamma). No measurement below 10K was
found. As a guide only, Barker et al. (J. Appl. Cryst. 41 (2008) 1003,
Table 2) give 580(20)K for quartz, from Striefler and Barsch (1975, not
checked): Cv of the kept curves would then be about (580/401)^3 = 3 times
the measured one below 5K, phonondb 1.6 times.

The E^2 extrapolation below 9.5 meV holds 2.1% of the modes of the kept
curves, but 42% (Si) and 39% (O) of their msd at 293K, as the msd weighs
modes as coth(E/2kT)/E, nearly 1/E^2 at room temperature
(`produce.msd_below_grid`). docs/process.md asks for a grid start where
this share is small: it is not. The heat capacity at T comes mostly from
phonons near 4kT (the peak of the Debye weight x^4 e^x/(e^x-1)^2 is at
x = 3.83: 3.3 meV at 10K, 6.6 meV at 20K, 10 meV at 30K, 17 meV at 50K). So
Cv above Cp at 10 to 20K (+115%, +29%, +6.2%) says that the extrapolation
holds too many phonons below about 7 meV, and Cv 4.2 to 5.5% below Cp at 30
to 50K (NBS Monograph 21, 0.2% above 40K) says that the curves hold too
few near 10 to 17 meV, around the grid start. The first raises the msd,
the second lowers it, so the heat capacity shows that this part is
misshapen but not the sign or size of the net error of the msd. As a
scale: an error of 10% of the density below 9.5 meV changes the msd at
293K by about 4%, and msd 3.9% larger (the file at 306K instead of 293K)
lower the Bragg cross sections by 0.1 to 3.7% (most at short
wavelengths), rms 0.8%, at most 0.040 barn/atom (`plots.below_grid`).

![Heat capacity](results/plots/heatcapacity.svg)

Cp - Cv = T V beta^2 K_T, with V and the volume expansion beta from the
cells of Kihara (1990, Table 1) and K_T = 37.1 GPa (acoustic value given
by Levien et al. 1980), is 0.77% of Cp at 298K, 1.15% at 400K, 1.58% at
500K and 2.43% at 600K. From 500K it exceeds the spread of the
candidates (1.4% at 500K), and all of them fall 1.5 to 5% below
Hemingway's data as the heat capacity rises towards the transition.

![Heat capacity and entropy against NIST-JANAF](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

At room temperature the single crystal refinements spread from 0.0051 to
0.0078 Aa^2 (Si) and 0.0104 to 0.0134 Aa^2 (O). The neutron values of
Wright and Lehmann are lowest (strong extinction, corrected, and no
correction for thermal diffuse scattering), those of Levien et al.
highest. Kihara corrected for thermal diffuse scattering. The rise of
Kihara's values above 700K is anharmonic (the alpha-beta transition at
847K), which no harmonic curve follows.

The anisotropic msd at 298K, as NCrystal uses them (the uij shape of
phonondb scaled to the msd of the kept VDOS), along their principal axes
(smallest, middle, largest), against the refinements projected on the
same axes (Aa^2, from `scripts/plots.py`):

| | Si | file/measured | O | file/measured |
| --- | --- | --- | --- | --- |
| file (kept VDOS) | 0.0049 0.0063 0.0074 | | 0.0057 0.0116 0.0189 | |
| Wright and Lehmann 1981, neutrons | 0.0038 0.0053 0.0062 | 1.31 1.18 1.19 | 0.0043 0.0103 0.0166 | 1.31 1.13 1.14 |
| Kihara 1990, X-rays | 0.0055 0.0067 0.0079 | 0.89 0.94 0.93 | 0.0065 0.0123 0.0190 | 0.87 0.94 0.99 |
| Le Page and Donnay 1976, X-rays | 0.0050 0.0061 0.0071 | 0.98 1.04 1.04 | 0.0060 0.0115 0.0183 | 0.94 1.01 1.03 |
| Levien et al. 1980, X-rays | 0.0072 0.0073 0.0090 | 0.69 0.87 0.82 | 0.0082 0.0127 0.0192 | 0.69 0.91 0.98 |
| Lignie et al. 2012, X-rays | 0.0058 0.0068 0.0081 | 0.85 0.93 0.91 | 0.0066 0.0120 0.0187 | 0.85 0.97 1.01 |

The principal axes agree: those of Si are fixed by the site symmetry, and
the axis of largest msd of O is within 2-3 degrees of the measured ones
(9 degrees for Levien et al.). Along the axis of smallest msd the file is
lower, against the other two axes, than every X-ray refinement (by 5-14%
against Kihara, Le Page and Donnay and Lignie et al., 18-27% against
Levien et al.), and higher than Wright and Lehmann (by 11-15%), whose
shapes are the most anisotropic. The refinements differ by up to a factor
of 1.9 on that axis, so the shape of the file is within their spread.
The phonondb and MP curves scale all axes by 1.03-1.07.

![Dispersion](results/plots/dispersion.svg)

Measured points are matched to the nearest calculated branch at the same
xi (optimistic, as a point can be matched to the wrong branch). The
optical modes at Gamma: measured 3.84 (E), 6.21, 6.53 and 7.95 (E) THz,
phonondb 3.60, 5.76 and 7.44, the Materials Project 4.23, 4.92 and 7.32
THz.

### Choice

The VDOS of the file is kept and proposed with the uij of phonondb. The
checks were weighed as in docs/process.md: cross sections and msd first,
but only where they tell the candidates apart beyond the spread of the
measurements.

- Cross sections: the three candidates agree within 6% without Bragg
  scattering, and within 0.5% with it above 1 eV. At 1.5 to 4 meV
  phonondb is closer to both single crystals (Rustad et al. 1.01 against
  1.06, Harvey and Smith 1.14 against 1.20 once their offset of 3.7% at 3
  to 100 eV is removed). From 4 meV to 0.3 eV the file is closer to Rustad
  et al. (0.97 against 0.94) and phonondb to Harvey and Smith (1.09
  against 1.12). The two measurements differ from each other by up to
  25%, four times the spread of the candidates, and NCrystal treats
  inelastic scattering in the incoherent approximation, which for a
  coherent scatterer like quartz misses the coherent one phonon scattering
  of a single crystal. So they do not decide.
- msd: phonondb is closer to Kihara at 298K (Si -5%, O 0%, against -8% and
  -5%) and to Lignie et al. 2012 (Si -8%, O +2%, against -10% and -3%),
  the two refinements judged best (Kihara corrected for thermal diffuse
  scattering, Lignie et al. the most recent), the file closer to the mean of the five room temperature
  refinements for O (-1% against +4%) and phonondb for Si (-2% against
  -5%). The Materials Project is closest for Si (-3% to Kihara, 0% to the
  mean) and +2% (Kihara) and +6% (mean) for O. The refinements spread from
  -24% to +16% (Si) and -18% to +6% (O) around Kihara, so they do not
  decide either.
- Heat capacity and entropy decide. A harmonic Cv can not exceed the
  measured Cp. phonondb exceeds it by 47% at 10K, 29% at 20K, 12% at 50K,
  6% at 120K and 1.0% at 300K (Cp - Cv 0.8% at 298K), and its entropy at
  298.15K is 5.5% high (uncertainty 0.5%). The Materials Project is +21%,
  +8% and +4.4%. Their lowest phonons are too soft (the lowest branch of
  phonondb along Gamma-A is 11 to 28% low) or unstable (the Materials
  Project). The file is within -5.5 to +6.2% from 20 to 300K and 1.5% low
  in entropy, as expected of phonons that soften on heating.
- Against the file: Cv above Cp at 10 to 20K (+115% at 10K, +29% at 15K,
  +6.2% at 20K), from the E^2 extrapolation below 9.5 meV, and 4.2 to 5.5%
  below Cp from 30 to 50K. Cooled quartz filters are not affected: at 77K
  the candidates give single crystal cross sections within 1.3% below 5
  meV, where absorption is 81% or more of the total. The E^2
  extrapolation carries 42% (Si) and 39% (O) of the msd at 293K, with an
  error of unknown sign (see above).

So no candidate agrees with the measurements within their uncertainties:
the file violates Cv <= Cp below 20K and is 4.2 to 5.5% low at 30 to 50K,
phonondb and the Materials Project exceed Cp from 10 to 300K. The two
refinements judged best favour phonondb on the msd by a few percent, but
the heat capacity and entropy tell the candidates apart far more
clearly, so the evidence does not favour a switch to phonondb, and none
is prepared.

A DFPT calculation of our own (LDA at the measured cell, as for MgF2)
could give a VDOS from 0 meV with a matching dispersion, about half a
day to a day on 4 cores, beyond the few hours that are run without
asking, so it is left for the maintainer to decide (`open.json`). It
would fix the heat capacity below 20K, and settle the part of the VDOS
below 9.5 meV that carries about 40% of the msd at 293K. The cross
sections of single crystals would stay limited by the incoherent
approximation, not by the VDOS.

## Validation

`results/datalib/validation/SiO2-alpha_sg154_AlphaQuartz.toml`, for the
proposed file, with phonondb and the Materials Project as extra data
files:

- total_xs, single crystals (bragg=0): Harvey and Smith (ORELA, EXFOR
  14225002, sample named Si2O3 in EXFOR, no temperature stated) and Rustad
  et al. 1965 (11586002), 1 meV to 10 eV. Single crystals at 77K were
  measured by Rustad et al. (Rev. Sci. Instrum. 36 (1965) 48), not held
  (see Sources), none in EXFOR.
- total_xs, epithermal: Waschkowski and Koester 1976 (20603002, 1.26 and
  5.19 eV), Rayburn and Wollan 1965 (11026013, 1.44 eV), vitreous silica
  (Blostein and Dawidowski, 31503002) extra. No measurement on quartz
  powder was found, so the Bragg edges are not tested.
- heat_capacity: NBS Monograph 21 (10 to 300K) and Hemingway 1987 (340 to
  597K, series 1 to 3), xmax 500K where Cp - Cv exceeds the spread of the
  candidates. No measurement below 10K was found. The comment also gives
  the single crystal cross sections at 77K (cooled filters).
- entropy: CODATA S(298.15K) as given by Hemingway, one point.
- msd of Si and of O: Kihara (298 to 838K), Wright and Lehmann, Levien et
  al., Lignie et al. (room temperature), Le Page and Donnay extra. No
  refinement below 298K was found.
- uij of Si (U11, U22, U33, U23, `max_shown` 8), of O split into diagonal
  and off-diagonal: Kihara, the others extra.
- vdos: no measured spectrum (`no_data_reason`).
- dispersion: Strauch and Dorner 1993 (20K, Gamma-A and Gamma-K-M) against
  the branches of phonondb and the Materials Project. The 14 T2 branches
  along Gamma-K-M are not seen in the measurement.

![Cross sections against EXFOR](results/plots/xs_exfor.svg)

![Cross sections at 293.15 and 77K](results/plots/xs.svg)

## Upstream errors

- Wright and Lehmann (1981), Table I: x of O ("This work") printed
  "(0.4136(1)", a stray parenthesis, for 0.4136(1). In the columns at
  590C (beta quartz, not used here), U23 of O in 6j of the synthetic
  crystal is printed -0.363(8), for -0.0363(8) (the natural crystal has
  -0.0368(9)), and U13 of O in 6j of the natural crystal "1", for 0 (as in
  the other 6j columns). The text (p. 374) places Si in 6j where the
  table has Si in 6g.
- EXFOR 14225002: the sample is given as "Si2O3 single crystal" (quartz,
  SiO2). Its cross section is 3.7% above NCrystal from 3 to 100 eV, where
  the precise value of Waschkowski and Koester (EXFOR 20603002) is 0.8%
  above NCrystal: a normalisation offset of about 3%.
- EXFOR 11026013: author given as "E.O.Wollen" (E. O. Wollan).
- Materials Project mp-6930: the force constants of the phonon document
  updated on 2026-12-24 give an unstable acoustic branch (198 imaginary
  modes on 19x19x15, to -1.60 THz, 160 to -1.24 THz with its Born
  charges), those of the earlier document none.

## Open issues

- The VDOS of the file starts at 9.5 meV, and the E^2 extrapolation
  below gives Cv 29% above Cp at 15K and 115% at 10K. It holds 2.1% of the
  modes but 42% (Si) and 39% (O) of the msd at 293K, with an error of
  unknown sign (too many phonons below about 7 meV, too few near 10 to 17
  meV). Only an own DFPT would fix this (see Choice).
- The single crystal cross sections (Harvey and Smith, Rustad et al.)
  differ from each other by up to 25%, and from the curves by up to 20%,
  from the incoherent approximation.
- Single crystals at 77K (Rustad, Als-Nielsen et al. 1965) not held: they
  would test absorption and the incoherent approximation at 77K, not the
  choice of VDOS (candidates within 1.3%).

## References

- S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby, Can. Mineral.
  46 (2008) 1501, https://doi.org/10.3749/canmin.46.5.1501, COD 9013321.
- K. Kihara, Eur. J. Mineral. 2 (1990) 63,
  https://doi.org/10.1127/ejm/2/1/0063, COD 9005017.
- A. F. Wright, M. S. Lehmann, J. Solid State Chem. 36 (1981) 371,
  https://doi.org/10.1016/0022-4596(81)90449-7
- Y. Le Page, G. Donnay, Acta Cryst. B 32 (1976) 2456,
  https://doi.org/10.1107/S0567740876007966 (as quoted by Wright and
  Lehmann).
- L. Levien, C. T. Prewitt, D. J. Weidner, Am. Mineral. 65 (1980) 920,
  https://www.minsocam.org/ammin/AM65/AM65_920.pdf, COD 9000775.
- A. Lignie, D. Granier, P. Armand, J. Haines, P. Papet, J. Appl. Cryst.
  45 (2012) 272, https://doi.org/10.1107/S0021889812003081, COD 2300370.
- G. Will, M. Bellotto, W. Parrish, M. Hart, J. Appl. Cryst. 21 (1988)
  182, https://doi.org/10.1107/S0021889887011567, COD 5000035.
- E. N. Caspi, B. Pokroy, P. L. Lee, J. P. Quintana, E. Zolotoyabko, Acta
  Cryst. B 61 (2005) 129, https://doi.org/10.1107/S0108768105005240, COD
  2100188.
- R. J. Corruccini, J. J. Gniewek, NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21
- B. S. Hemingway, Am. Mineral. 72 (1987) 273,
  https://www.minsocam.org/ammin/AM72/AM72_273.pdf
- D. Strauch, B. Dorner, J. Phys.: Condens. Matter 5 (1993) 6149,
  https://doi.org/10.1088/0953-8984/5/34/003
- B. M. Rustad, E. Melkonian, W. W. Havens, T. I. Taylor, F. T. Gould, J.
  A. Moore, Rev. Sci. Instrum. 36 (1965) 887,
  https://doi.org/10.1063/1.1719779, EXFOR 11586002.
- J. A. Harvey, H. Smith, ORELA (1998), EXFOR 14225002.
- W. Waschkowski, L. Koester, Z. Naturforsch. A 31 (1976) 115, EXFOR
  20603002.
- L. A. Rayburn, E. O. Wollan, Nucl. Phys. 61 (1965) 381, EXFOR 11026013.
- J. J. Blostein, J. Dawidowski (1999), EXFOR 31503002.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-037.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-7000,
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d
- A. Jain et al., APL Mater. 1 (2013) 011002,
  https://doi.org/10.1063/1.4812323, mp-6930.
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
