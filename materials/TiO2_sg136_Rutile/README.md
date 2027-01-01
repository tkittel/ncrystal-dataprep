# TiO2_sg136_Rutile

## Summary

- **Structure unchanged** (Meagher and Lager 1979, COD 9004141, X-ray
  single crystal at 25C: a=4.593, c=2.959 Aa, O at x,x,0 with x=0.3051),
  written with the representative O position of the CIF file.
- **uij added** for both sites (Ti anisotropy 0.46, O 0.90), shapes at
  293K from the own DFPT calculation (LDA, the one behind the proposed
  VDOS curves, see Own calculation). Bragg cross sections change by 0.35%
  on average.
- **Header**: phase range corrected ("873 to 2000K" -> 0 to the melting
  point at 2130K), COD 1534781 (a high temperature cell) dropped from the
  compatible entries, COD 9001681 and 9007531 added, dead phonondb address,
  tool name and OCLIMAX authors fixed, a note that the VDOS curves are too
  soft.
- **VDOS curves unchanged** (a new VDOS is a decision for the
  maintainer), but they are wrong:
  msd of Ti 0.0166 Aa^2 at 293K against 0.0061 measured, and the measured
  entropy implies phonon energies 12-29% higher.
- **Proposed** (`output/TiO2_sg136_Rutile.ncmat`, a decision for the
  maintainer): VDOS curves and uij shapes of the own DFPT calculation
  (Quantum ESPRESSO, LDA, see Own calculation). LDA was chosen over
  PBEsol because its softest TA mode is closer to the measured one (at
  (1/2,1/2,1/4), 9.14 meV at 20K), with no other adjustment. That
  agreement is partly by chance (see Own calculation). Polycrystal Bragg cross sections at 293K within 2.0% of
  those with the mean measured msd (0.5 to 1.8 Aa), msd of O 0.0051 Aa^2
  (measured 0.0046 to 0.0054), sound velocities 1 to 8% above those from
  the measured elastic constants (two transverse modes 15 and 29%), Cv
  5.6% above the Cp of Shomate 1947 from 52 to 70K, 4% from 100 to 150K
  and 1.5% from 250 to 300K (Cv can not exceed Cp), energies at the zone centre of the Raman-active modes within 6%.
  Its weak point: msd of Ti 0.0073 Aa^2, 20% above Howard et al. and
  Swope et al. at room temperature and up to 31% above Seki et al. from
  520 to 1280K, as its transverse acoustic (TA) energies are 10% (X) and
  21% (Z) below those measured at 300K, up to 27% along M-A (anharmonic
  modes, see Dynamics).
- **Other candidates** (`output/`): phonondb with the TA energies scaled
  up by 1.50 (`TiO2_sg136_Rutile_tascaled.ncmat`: fits the Ti msd and the
  entropy, but O msd 2 to 25% low, Bragg at 0.5 Aa 9.5% high, sound
  velocities 1.45 to 2.4 times too fast), phonondb unscaled
  (`TiO2_sg136_Rutile_unscaled.ncmat`, Ti msd twice the measured one) and
  molecular dynamics at 300K with a machine-learned potential
  (`TiO2_sg136_Rutile_md300K.ncmat`: TA band and Ti msd as measured, but
  optical modes 4% too soft, O msd 10 to 26% high).
- **Measurements added**: msd from 15 to 1280K (Howard, Burdett, Swope,
  Seki), Cp 52 to 298K and S(298.16K) (Shomate), Cp 80 to 1100K
  (Mitsuhashi and Takahashi), the thermal expansion
  term Cp-Cv (Kirby), the dispersion at 300K (Traylor) and of the TA
  modes at 20 to 295K (Wehinger), uij of both sites (Howard, Burdett,
  Swope, Seki), energies at Gamma (Traylor, Raman of Porto) and sound
  velocities (elastic constants of Wachtman), all in `results/datalib/`.
  No total cross sections of rutile exist (the EXFOR entries labelled TiO2
  are Ti metal).

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Ti-O [Aa] | Bragg, mean diff. to COD 9004141 |
| --- | --- | --- | --- | --- | --- |
| COD 9004141 (Meagher and Lager 1979, X-ray, 25C), old file | 4.593 2.959 | 62.42 | 4.249 | 1.947-1.982 | |
| COD 9015662 (Howard et al. 1991, neutron powder) | 4.5937 2.9587 | 62.44 | 4.248 | 1.949-1.980 | 0.19% (uij fixed) |
| COD 9001681 (Swope et al. 1995, X-ray, 300K, Ti 0.992) | 4.5922 2.9574 | 62.37 | 4.233 | 1.947-1.981 | 0.31% |
| COD 9007531 (Baur and Khan 1971, X-ray) | 4.5941 2.9589 | 62.45 | 4.247 | 1.945-1.986 | 0.46% |
| COD 1534781 (Seki et al. 1984, high temperature study) | 4.6107 2.9732 | 63.21 | 4.197 | 1.955-1.991 | 2.01% |
| mp-2657 (relaxed) | 4.5998 2.9592 | 62.61 | 4.236 | 1.952-1.980 | 0.68% |
| phonondb mp-2657 (PBEsol) | 4.5991 2.9443 | 62.28 | | | |
| new file | 4.593 2.959 | 62.42 | 4.249 | 1.947-1.982 | 0.17% (0.39% without uij) |

All room temperature refinements agree within 0.05% in a and c, so the
structure is kept. The old file listed O as .1949 .8051 1/2, an equivalent
position. The new one uses the CIF's x,x,0.

COD 1534781 (listed as compatible) has a cell 1.3% larger in volume: it is
from a study of rutile at high temperatures, with no temperature in the
entry. Dropped. Howard et al. 1991 agrees best, but its uij columns are
mixed up in COD (see below), so NCrystal refuses the CIF file and it can
not be listed.

Review findings, checked:

- msd of Ti 0.0166 Aa^2 at 293K against Ueq 0.0061 (Howard 1991):
  confirmed (0.01657 against 0.00607, Swope 1995: 0.0062). O: 0.0058
  against 0.0046 and 0.0052.
- DFT Ti peak at about 9 meV against 14 meV measured: confirmed. The first
  peak of the neutron-weighted DOS of phonondb is at 10.5 meV, while Lan
  et al. 2015 measured it at 14 meV at 300K. The TA energies at X and Z
  are 8.25 and 10.47 meV against 12.75(13) and 15.29(29) meV measured
  (Traylor et al. 1971, Table V).
- Bragg too low at short wavelengths: the stdlib file gives 10 to 13%
  less Bragg scattering at 0.8-1 Aa (293K) than the proposed file, and 11
  to 14% less than a file with the mean measured msd.
- Wrong phase range: confirmed. NIST-JANAF (table O-043) has rutile as
  the crystal from 0K to the melting point at 2130K.

## Sources

- COD 9004141: E. P. Meagher, G. A. Lager, Can. Mineral. 17, 77 (1979),
  sample at 25C. Structure used.
- COD 9015662: C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47,
  462 (1991), neutron powder. Its uij are in the order 11 12 13 22 23 33
  but labelled 11 22 33 12 13 23 (`UPSTREAM_ERRORS.md`). `plots.py`
  relabels them for the comparisons. Ueq Ti 0.00607, O 0.00463 Aa^2.
- COD 9001681: R. J. Swope, J. R. Smyth, A. C. Larson, Am. Mineral. 80,
  448 (1995), X-ray at 300K. Ueq Ti 0.0062, O 0.0052 Aa^2.
- COD 9007531: W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971).
- COD 1534781: H. Seki, N. Ishizawa et al., J. Ceram. Assoc. Japan 92, 219
  (1984), https://doi.org/10.2109/jcersj1950.92.1064_219.
- mp-2657 (CC BY 4.0): CIF, force constants (pheasy, supercell of 54
  cells), and the Born effective charges and dielectric tensor of the same
  calculation: 96 imaginary modes on a 17x17x27 mesh (lowest -0.65 THz,
  near (1/4,1/4,1/4)), so only compared.
- phonondb mp-2657 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388.
  Mesh 17x17x27, 8 slightly imaginary modes (lowest -0.25 THz), stable on
  a coarser mesh.
- NIST-JANAF table O-043 (rutile): Cp and S.
- J. G. Traylor, H. G. Smith, R. M. Nicklow, M. K. Wilkinson, Phys. Rev.
  B 3, 3457 (1971): Table V, phonon energies at Gamma, X, M and Z
  measured at 300K (inelastic neutron scattering). The dispersion curves
  are only in figures (Figs. 5, 6).
- T. Lan et al., Phys. Rev. B 92, 054304 (2015) (arXiv 1502.04667): the
  measured DOS (peak of the TA modes at 14 meV, read from the text). Their
  Table II repeats the TA energies of Traylor et al. (within 0.3%).
- H. Seki, N. Ishizawa, N. Mizutani, M. Kato, J. Ceram. Assoc. Japan 92,
  219 (1984), Table 3 (`input/seki1984_table3.csv`): cell, O x and U of
  Ti and O at 300 to 1280K, single crystal X-ray. COD 1534781 is its 790K
  column. The captions of its Tables 1 and 2 are swapped (TiO2 and SnO2,
  `UPSTREAM_ERRORS.md`).
- J. K. Burdett, T. Hughbanks, G. J. Miller, J. W. Richardson, J. V.
  Smith, J. Am. Chem. Soc. 109, 3639 (1987), Table II
  (`input/burdett1987_table2.csv`): neutron powder at 15 and 295K. Ti
  scatters neutrons weakly (b = -3.4 fm): its 15K value (0.0012 Aa^2) is
  below the zero-point msd of every calculation (0.0018 to 0.0029).
- Howard et al. 1991, Table 3, and Swope et al. 1995, Table 2 (synthetic
  crystal, X-ray, 300K), transcribed (`input/howard1991_table3.csv`,
  `input/swope1995_table2.csv`). Swope's natural crystal and its neutron
  refinement at 24K (Ti values below their errors) are left out.
- T. Mitsuhashi, Y. Takahashi, J. Ceram. Assoc. Japan 88, 305 (1980),
  Table 1 (`input/mitsuhashi1980_table1.csv`): Cp of a Verneuil crystal,
  80 to 1100K, laser-flash, reproducibility 0.5% below 800K. Below 130K 1
  to 2% above the older adiabatic data (stated). It agrees with NIST-JANAF
  within 0.7% from 200 to 1100K (JANAF 1.9% lower at 100K).
- C. H. Shomate, J. Am. Chem. Soc. 69, 218 (1947), Tables I and II
  (`input/shomate1947_table1_rutile.csv`, `_table2_rutile.csv`,
  transcribed in `scripts/fetch.py`): Cp of rutile by adiabatic
  calorimetry, 29 points from 52.5 to 297.7K, precision 0.3% (p. 219),
  and S(298.16K) = 12.01(5) cal/(K mol), of which 0.60 extrapolated below
  52K with D(318/T) + 2E(685/T) (p. 219). Sample (p. 218): precipitated
  from dissolved titanium metal, heated to 1000C, 99.7% TiO2, 258.75 g,
  no impurity corrections. Defined calorie of 4.1833 international joules
  (Mueller and Rossini 1944), the 4.1840 J of King, J. Phys. Chem. 59, 218
  (1955), so 1 cal = 4.184 J here: S(298.16K) = 50.25(21) J/(K mol),
  NIST-JANAF O-043 50.29. Mitsuhashi and Takahashi are 2.0% above at 90K,
  1.4% at 120K and within 0.8% from 150 to 271K.
- R. K. Kirby, J. Res. NBS 71A, 363 (1967), Table 4
  (`input/kirby1967_table4.csv`): expansion, volume and adiabatic
  compressibility, 110 to 550K, from which (Cp-Cv)/Cp = 0.37% (110K),
  1.14% (300K), 2.13% (550K).
- Traylor et al. 1971, Tables I and V (`input/traylor1971_tables1-5.csv`):
  elastic constants (Table I, quoted from Wachtman et al. 1962, identical
  to their Table 5) and the energies at Gamma, X, M, Z (THz). The Raman
  and infrared energies of Table V are quoted from others.
- J. B. Wachtman, W. E. Tefft, D. G. Lam, J. Res. NBS 66A, 465 (1962),
  Table 5 (`input/wachtman1962_table5.csv`): elastic constants of a single
  crystal at room temperature from resonance frequencies, with standard
  deviations, and the density they used (4.250 g/cm3, p. 468). The other
  columns (Bridgman, Dayal and Appalanarasimham, Vick and Hollander, Verma)
  are older studies, not used.
- S. P. S. Porto, P. A. Fleury, T. C. Damen, Phys. Rev. 154, 522 (1967),
  Table I (`input/porto1967_table1.csv`): the four Raman-active modes at
  room temperature (143, 447, 612, 826 1/cm), within 1% of the neutron
  values of Traylor et al.
- B. Wehinger, A. Bosak, P. T. Jochym, Phys. Rev. B 93, 014303 (2016):
  inelastic X-ray scattering of the TA modes, 20 to 295K. Fig. 1 (vector
  drawing, read from the PDF) replots all points of Traylor et al. at 300K
  (335 points, within 0.6% of Table V at X and M) and adds 15 IXS points at
  295K along Gamma-Z and M-A (`input/wehinger2016_fig1.csv`). Fig. 5 (raster)
  gives the TA energies at Z, (1/2,1/2,1/4) and (0,1/4,0) against
  temperature and along Gamma-Z at 100 and 20K
  (`input/wehinger2016_fig5.csv`). Both digitised by a script, not by eye.
  At 20K: 12.99 meV (Z), 9.14 (1/2,1/2,1/4), 8.46 (0,1/4,0). Their LDA
  DFPT (CASTEP, relaxed cell a = 4.574, c = 2.944 Aa, p. 2, 0.9% below the
  volume at 15K) gives about 9.9 and 4.5 meV at the first two (Fig. 5a).
- Not used: E. P. Meagher and G. A. Lager 1979 at high temperature (COD
  9004142-4): O at 25C is 50% above the other studies. de Ligny et al.
  2002 (Cp 10 to 380K), Dugdale et al. 1954 (Cp 12 to 290K) and Restori et
  al. 1987 (U at 100K) are not held. Shomate 1947 covers the heat capacity
  from 52K, and no decision depends on the lower temperatures.
- EXFOR: no total cross sections of TiO2. Searched (all processes) for
  `TIO2|TI-O2|RUTILE|TITAN.*OXID` and `22-TI-CMP`: Dunning 1935
  (12634020, one thermal point of an unspecified TiO2 sample) and Guber
  2011 (14324007, 14324008, transmission above 10 eV) only. The Guber
  samples labelled TiO2 have densities 4.48 and 4.46 g/cm3 (mass per area
  over thickness), those of Ti metal (4.506), not rutile (4.25), and
  their cross sections per TiO2 are 0.54 to 0.61 of those expected, as
  for Ti metal counted as TiO2 (0.596): mislabelled
  (`UPSTREAM_ERRORS.md`).
  So no total_xs plot.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, of phonondb (in
`TiO2_sg136_Rutile_tascaled.ncmat`, `_unscaled` and `_md300K`) and of the
own DFPT (in the delivered and the proposed file, closer to the measured
shapes):

| Site | U11=U22, U33, U12 (U13=U23=0) | msd per axis | Anisotropy | Measured (Howard 1991) |
| --- | --- | --- | --- | --- |
| Ti (2a, mmm), phonondb | 0.01357, 0.008092, -0.0004298 | [001] 0.0081, [110] 0.0131, [1-10] 0.0140 | 0.50 | 0.0068, 0.0046, -0.0004 |
| Ti, own DFPT | 0.008157, 0.005268, -0.0004055 | [001] 0.0053, [110] 0.0078, [1-10] 0.0086 | 0.46 | |
| O (4f, m2m), phonondb | 0.005548, 0.004483, -0.002258 | [110] 0.0033, [001] 0.0045, [1-10] 0.0078 | 0.87 | 0.0052, 0.0035, -0.0020 |
| O, own DFPT | 0.005463, 0.004278, -0.002292 | [110] 0.0032, [001] 0.0043, [1-10] 0.0078 | 0.90 | |

The shapes agree with the measured ones (same signs of U12, smallest
displacement of Ti along c, of O along the Ti-O bond [110]). U33/U11 of
Ti is 0.60 (phonondb) and 0.65 (DFPT), against 0.66 to 0.82 measured.
`compare.check_uij` (d>0.5 Aa, 884 hkl) agrees to 1e-13. With U12 of O
negated the deviation is 9.2.

## Dynamics

### Candidates against measurements

Six candidates: the old file (phonondb 2018 and OCLIMAX), the proposed
file (own DFPT, LDA, see Own calculation), phonondb (mp-2657, PBEsol)
with the TA energies scaled by 1.50 ("x1.5") and unscaled, the Materials
Project (mp-2657, with imaginary modes, compared only) and MD at
300K with MACE-MP-0b3 (effective harmonic). Deviations from the
measurements, in the order of their weight in simulations:

| | old | proposed (DFPT) | x1.5 | phonondb | MD 300K | measured |
| --- | --- | --- | --- | --- | --- | --- |
| Bragg 0.5 / 1.0 Aa, 293K | -20% / -11% | -2.0% / -1.2% | +9.5% / +3.6% | -8% / -5.5% | -9% / -4% | +-7% / +-3% (O spread) |
| msd O 295K, Howard / Swope | +25% / +14% | +11% / +1% | -2% / -11% | +14% / +3% | +26% / +14% | 0.00463(7), 0.00518(8) |
| msd Ti 295K, Howard / Swope | +175% / +172% | +21% / +20% | -0% / -1% | +97% / +96% | +4% / +3% | 0.00607(14), 0.00622(4) |
| msd Ti, O 15K (Burdett) | +146%, +5% | +74%, -0% | +58%, -3% | +111%, +2% | +68%, +7% | 0.0012(1), 0.0029(1) |
| msd Ti, O 520-1280K (Seki) | +186 to +205%, +0 to +11% | +24 to +31%, -3 to -12% | +2 to +8%, -16 to -25% | +105 to +118%, -10 to 0% | +6 to +12%, +1 to +11% | X-ray |
| Cv/Cp-1 52-70, 70-100K (Shomate, mean) | +36%, +25% | +5.6%, +5.4% | -13.4%, -5.1% | +21%, +15% | +7.8%, +11.5% | -0.2%, -0.3% expected |
| Cv/Cp-1 100-150, 250-300K (Shomate, mean) | +15%, +5.0% | +4.0%, +1.5% | +1.5%, +2.4% | +9.8%, +3.5% | +11.4%, +5.4% | -0.4%, -1.0% expected |
| Cv/Cp-1 80, 100K (Mitsuhashi) | +23%, +17% | +3.7%, +3.1% | -6.1%, -1.8% | +13%, +10% | +10%, +10% | about -0.3% expected |
| Cv/Cp-1 200, 298K | +7.2%, +4.4% | +1.6%, +1.4% | +2.4%, +2.2% | +4.7%, +3.1% | +7.2%, +4.9% | -0.7%, -1.1% expected |
| S/S(JANAF)-1 100, 298K | +47%, +17% | +7.7%, +3.5% | -10%, 0% (fitted) | +28%, +10% | +8%, +8% | |
| S/S(Shomate)-1 298.15K | +16.8% | +3.6% | +0.1% | +10.5% | +8.3% | 50.25(21) J/(K mol) |
| Debye temperature at 0K, of Cv at 52.5K [K] | 322, 438 | 824, 489 | 667, 534 | 445, 461 | 724, 489 | 766 (elastic constants, room temperature), 498 (Cp) |
| TA at 20K: Z, P, D [meV] | | 12.1, 8.6, 8.7 | 15.7, 0.8, 8.9 | 10.5, 0.6, 5.9 | not analysed | 12.99, 9.14, 8.46 |
| TA at 300K: X, Z [meV] | | 11.5, 12.1 | 12.4, 15.7 | 8.3, 10.5 | 13.0, 13.7 | 12.75, 15.29 |
| rho v^2 [100], [110], [001] [GPa] | | 125/250/297, 78/125/469, 130/130/546 | 263/528/627, 261/280/874, 262/262/1161 | 117/235/278, 116/124/389, 116/116/516 | not analysed | 124/189/266, 46/124/408, 124/124/470 |

(P = (1/2,1/2,1/4), D = (0,1/4,0). Expected Cv/Cp-1 from the thermal
expansion of Kirby 1967, interpolated from 110K to zero at 0K below. Bragg: polycrystal against a file with the mean
measured msd, see Validation. rho v^2: the three acoustic modes at xi
0.01, against the elastic constants of Wachtman et al. 1962. TA of the
harmonic calculations: the same at 20 and 300K.)

No candidate agrees with all measurements within their uncertainties:

- Bragg intensities (most of the scattering at short wavelengths, set by
  the msd of O, as Ti scatters weakly, b = -3.4 fm against 5.8 fm): the
  proposed file is within 2.0% of the intensities with the mean measured
  msd, inside the spread of the measurements (7% at 0.5 Aa). The x1.5
  file is 9.5% high at 0.5 Aa, the others 8 to 20% low.
- msd of O: measurements spread from 0.0046 to 0.0054 Aa^2 at room
  temperature. The proposed file (0.0051) and unscaled phonondb are
  within it, the x1.5 file is 2 to 16% below it (25% below Seki at
  1280K), the MD up to 26% above.
- msd of Ti (Debye-Waller factor of its incoherent elastic scattering,
  2.9 b per Ti): the x1.5 file (fitted) and the MD are within the spread
  of the measurements at room temperature (Howard, Swope, Seki: 0.0061 to
  0.0066 Aa^2). The proposed file is 12 to 21% above them and 24 to 31%
  above Seki from 520 to 1280K, phonondb about twice, and the Materials
  Project (phonopy, 0.0244 Aa^2 at 293K) 3.7 to 4 times. These
  displacements are set by the TA modes: scaling them by 1.5 halves the
  Ti msd of phonondb (0.0119 to 0.0060 Aa^2) but lowers that of O by
  only 14%. Burdett's 15K value is below the zero-point msd of all of
  them, and Ti scatters neutrons weakly.
- Heat capacity: against the adiabatic calorimetry of Shomate 1947 (52
  to 298K, precision 0.3%) the proposed file is 5.6% above Cp from 52 to
  100K, 4.0% from 100 to 150K and 1.5% from 250 to 300K, so 2.5 to 6% above
  the expected Cv. The x1.5 file is 13% below Cp from 52 to 70K and 5%
  from 70 to 100K (too stiff, as its scaling also stiffens the lowest TA
  modes) and 1.5 to 3% above from 100 to 300K, the others 3.5 to 36% above.
  The laser-flash data of Mitsuhashi and Takahashi (from 80K) are 1.4 to
  2% above Shomate below 130K, so against them the proposed file looked
  better (2.5 to 4% above the expected Cv from 80 to 300K, x1.5 6% low at
  80K). Shomate extends the check down to 52K, where the excess of the
  proposed file is largest, and confirms the ranking. The measured
  entropy (Shomate, equal to NIST-JANAF within 0.1%) changes nothing.
  Shomate gives no data below 52K. The elastic constants at room
  temperature (Wachtman et al. 1962, density 4.250 g/cm3) give a Debye
  temperature of 766K (Christoffel equation, averaged over directions),
  against 824K for the proposed file (8% higher, so Cv about 20% low as T
  goes to 0), 667K for x1.5, 445K for phonondb and 724K for the MD. The TA
  modes stiffen with temperature (Dispersion), so 766K is probably an upper
  estimate for 0K.
- Dispersion: the soft TA branch along Gamma-Z and M-A (minimum at
  (1/2,1/2,1/4)) is anharmonic: 9.1 meV at 20K, 11.0 at 295K. The DFPT
  (LDA) has 8.6 meV there (7.8 by direct DFPT, see Own calculation),
  harmonic PBEsol (phonondb) an almost unstable 0.6 meV, and the x1.5
  file keeps that dip (0.8 meV). At the zone boundary the DFPT is 10% (X)
  and 21% (Z) below the energies tabulated at 300K (Traylor et al., Table
  V), 7% below at Z at 20K. Against the IXS points at 295K (read off a
  figure) it is 7 to 22% low along Gamma-Z and 15 to 27% along M-A.
- Sound velocities: the DFPT is 1 to 8% above those from the elastic
  constants, except the transverse modes polarised in the plane, 15%
  (along [100]) and 29% (along [110], the soft mode with rho v^2 =
  (C11-C12)/2), unscaled phonondb within 5% except those two (12 and
  58%). The x1.5 scaling makes all of them 1.45 to 2.4 times too fast.

Proposed: the own DFPT. Its only adjustment is the choice of LDA over
PBEsol by the measured soft TA mode at (1/2,1/2,1/4). It is the closest
candidate for the Bragg intensities and the sound velocities, within the
measurements for the msd of O, and within 6% of the expected Cv from 52
to 300K (the x1.5 file 13% low from 52 to 70K). Its cost: the msd of Ti 20% high at
room temperature (and up to 31% from 520 to 1280K), the TA energies 10%
(X) and 21% (Z) low at 300K, and the first peak of the neutron-weighted
DOS 2 meV below the measured one (Validation). Its agreement at the soft
mode is partly by chance (Own calculation): a converged calculation at a
less compressed cell would probably put that mode lower, and then the Ti
msd and the Cv excess would grow. The x1.5 file fits the Ti msd and the
entropy, but by an adjustment of one factor and one taper, at the cost
of O (Bragg at 0.5 Aa 9.5% high), and with elastic constants twice the
measured ones. The MD needs no fit and gets the Ti msd, but its O msd
and Cv are further off. A decision for the maintainer (`open.json`).

The Ti msd of phonondb is not converged: with its 8 imaginary modes it
depends on freq_min (0.0115 Aa^2 at 0.3 THz, converged in the mesh up to
64x64x99, and 0.0125 and still rising at 0.05 THz). O converges at
0.0052-0.0053 Aa^2. The DFPT has no imaginary modes.

(MP: phonopy msd of the force constants, imaginary modes left out.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![Heat capacity against Shomate 1947 and Mitsuhashi and Takahashi 1980](results/plots/heatcapacity.svg)

![msd](results/plots/msd.svg)

The old curves (phonondb 2018 and OCLIMAX) start at 4.5 meV, below which
NCrystal extrapolates them as E^2 with a high density, and their Ti
modes are softer than those of the phonondb entry in the NIMS
repository. The curves of that entry are better, but still too soft: their TA modes are 1.46
(Z) to 1.55 (X) times below those measured at 300K, and so are the lowest
optical modes at Gamma, except B1g (Traylor et al., Table V). The DFPT
is closer, but its polar modes A2u (TO) and Eu (TO) are still 25 and 30%
low:

| Gamma mode [meV] | B1u | B1g | A2u (TO) | Eu (TO) |
| --- | --- | --- | --- | --- |
| phonondb | 9.48 | 17.29 | 7.71 | 11.84 |
| x1.5 (mapped) | 14.22 | 21.74 | 11.56 | 17.20 |
| own DFPT (LDA) | 12.35 | 16.63 | 16.04 | 16.48 |
| measured at 300K | 14.02(24) | 17.56(39) | 21.41(22) | 23.41(31) |

These modes are strongly anharmonic: they soften to instability on
expansion in quasiharmonic calculations, but stiffen with temperature in
measurements and in molecular dynamics (Lan et al. 2015), so a harmonic
0K calculation underestimates them.

The x1.5 curves (`produce.py`) map the phonondb energies E below
e1=11 meV (the TA modes: the highest TA energy at the zone boundary is
10.9 meV at A) to 1.50 E (the mean of the ratios at X and Z), linearly
between e1 and e2, and unchanged above e2. Only e2 is fitted, to the
JANAF entropy at 298.15K: 43.8 meV. All other checks are then
independent: msd of Ti and O within 2% of Howard's Ueq, entropy within
1.2% in phonon energy from 200 to 1000K (5.1% at 100K, 2.3% at 1500K,
where Cp is anharmonic), Cv/Cp-1 between -0.03 and +0.03 from 100 to
1000K (old file: +0.19 at 100K), but 17.7% below the Cp of Shomate at
52.5K and 9.7% at 66K (too stiff there). The mapped TA energies at X and Z are 12.4 and 15.7 meV
(measured 12.75 and 15.29).

The mapping is crude: it compresses the modes between 16.5 and 43.8 meV
by 17% (B1g at Gamma ends 24% too high, A2u and Eu stay 26-46% low), and
the first peak of the neutron-weighted DOS is at 17.1 meV instead of the
measured 14 meV. With a scale of 1.33 (the ratio of the measured to the
calculated peak) the taper must extend to 95 meV and Ti gets 0.0072
Aa^2.

### Molecular dynamics with a machine-learned potential (candidate)

`scripts/mlip.py` (slow, about 4 hours on 2 shared cores, calculations in
`scripts/mlip_run.py`) uses the universal potential MACE-MP-0b3 medium
(trained on the PBE data of MPtrj), at the measured cell (a=4.593,
c=2.959 Aa), O position relaxed:

- Code: mace-torch 0.3.17 (MIT), torch 2.15.0+cpu (BSD-3), e3nn 0.4.4
  (MIT), ASE 3.30.0 (LGPL-2.1), phonopy 4.14.0 and symfc 1.9.0 (BSD-3), pip
  installed into `build/tools/mlip` (see the comments of `mlip.py`), not
  yet in `devel/reqs/tools.yml`. On conda-forge: pytorch, e3nn, ase,
  phonopy, symfc, and mace-torch as `pymace`.
- Models: MACE-MP-0a, -0b3 and MPA-0 are under the MIT licence
  (github.com/ACEsuit/mace-mp). MACE-OMAT-0 and MATPES models are
  academic-only and were not used. Downloaded by `mlip.py` and checked by
  SHA-256.
- Harmonic check: phonopy finite displacements (4x4x6 supercell, 576
  atoms). All three models find the measured cell under about 5.7 GPa
  of pressure (their own cells are larger, as usual for PBE) and relax O
  to x=0.304 (measured 0.3051).
- MD: NVT at 300K, 2x2x4 supercell (96 atoms, as phonondb, commensurate
  with X, Z, M, R and A), 2 fs steps (about 20 per period of the highest
  modes at 100 meV, conserved energy drift 0.0004 meV/atom/ps), 4 ps of
  Langevin equilibration, then 16 ps with a Nose-Hoover chain (0.5 ps),
  mean T 294K. Classical, which is fine for frequencies at 300K (NCrystal
  then applies quantum statistics).
- VDOS per element from the velocities (power spectra with a Hann window
  over 16 ps, i.e. the Fourier transform of the windowed velocity
  autocorrelation, 0.26 meV resolution, smoothed by 0.3 meV), and
  effective harmonic force constants at 300K fitted to 320 snapshots (as
  in TDEP, with symfc, force residual 30%), from which phonopy gives
  smooth curves and uij. The curves of the velocities are spiky (only the
  16 wave vectors of the supercell) and miss the E^2 start, so the data
  file `output/TiO2_sg136_Rutile_md300K.ncmat` (`produce.py`) has the
  effective harmonic ones (structure as in results/, uij shapes of
  phonondb).

Lowest (TA) energies at the zone boundary [meV]:

| | X | Z | M | R | A | imaginary modes |
| --- | --- | --- | --- | --- | --- | --- |
| phonondb (PBEsol) | 8.25 | 10.47 | 6.68 | 8.24 | 10.92 | 8 (-0.25 THz) |
| MACE-MPA-0, harmonic | 6.10 | 9.51 | 4.99 | 6.39 | 10.88 | 28 (-0.87 THz) |
| MACE-MP-0b3, harmonic | 10.20 | 9.48 | 9.25 | 8.62 | 9.94 | 0 |
| MACE-MP-0a small, harmonic | 12.61 | 13.00 | 8.97 | 12.37 | 13.12 | 0 |
| MACE-MP-0b3, MD at 300K | 13.03 | 13.69 | 11.09 | 13.01 | 12.45 | 0 |
| measured at 300K (Traylor) | 12.75(13) | 15.29(29) | 12.14(29), 12.65(23) | | | |

![Harmonic VDOS of the potentials](results/plots/mlip_harmonic.svg)

The harmonic VDOS of the potentials agree with phonondb except for the TA
modes (mean energies 1-3% lower for Ti and O, the upper optical band
about 2 meV lower), but the TA modes differ by up
to 50% between the models (-26 to +53% at X): these soft modes are
beyond what a universal potential gets right. MACE-MP-0b3 is closest to
phonondb (within -9 to +24% except at M) and stable, so it was used for
the MD. In the MD the TA modes stiffen by 28% (X), 44% (Z) and 20% (M),
as Lan et al. found with AIMD: 2% above the measured energy at X, 9-10%
below at M and Z (12.14 and 15.29 meV). Ti uij of the MD (U11, U33, U12: 0.0066, 0.0053, -0.0002
Aa^2) agree with Howard 1991 (0.0068, 0.0046, -0.0004), unlike phonondb
(0.0136, 0.0081). O: 0.0061, 0.0048, -0.0026 (measured 0.0052, 0.0035,
-0.0020).

| | old file | proposed (DFPT) | x1.5 | phonondb | MD (MACE-MP-0b3) | measured |
| --- | --- | --- | --- | --- | --- | --- |
| first DOS peak, 1.0 / 2.5 meV FWHM [meV] | 9.1 / 9.2 | 12.1 / 12.0 | 17.1 / 17.1 | 10.6 / 10.4 | 13.2 / 13.2 (velocities: 12.1 / 12.4) | 14.0 / 14.1 (Lan) |
| msd Ti at 293K [Aa^2] | 0.0166 | 0.0073 | 0.0060 | 0.0119 | 0.0063 | 0.0061, 0.0062 |
| msd O at 293K [Aa^2] | 0.0058 | 0.0051 | 0.0045 | 0.0053 | 0.0058 | 0.0046, 0.0052 |
| phonon energies from S, 100-1000K | +12 to +29% | +1.2 to +4.2% | -5.1 to +0.4% | +7 to +16% | +4 to +8% | (JANAF) |
| Cv/Cp-1 at 100K, 298K | +0.19, +0.04 | +0.05, +0.01 | +0.00, +0.02 | +0.12, +0.03 | +0.13, +0.05 | |
| area of difference, 0-26 meV (Ei=30meV) | 0.73 | 0.52 | 0.40 | 0.68 | 0.49 (velocities: 0.45) | |
| area of difference, 0-65 meV (Ei=75meV) | 0.31 | 0.28 | 0.29 | 0.30 | 0.26 (velocities: 0.20) | |

(Area of the absolute difference of the curves with area 1, see
Validation. First peak: maximum of the broadened neutron-weighted DOS
between 6 and 20 meV. Cv/Cp-1 against NIST-JANAF.)

What agrees: the MD puts the TA band at 13.2 meV (measured 14.0, DFPT
12.1, x1.5 17.1), gives the measured Ti msd and Ti uij without any fit, and is
closest to the whole measured spectrum (0-65 meV). What does not: the
optical modes of the potential are about 4% softer than phonondb (O mean
energy 50.2 against 52.2 meV), so the entropy still implies phonon
energies 4-7% higher above 200K, Cv is too high at 100K, and the msd of O
is too large (0.0058 against 0.0046 and 0.0052). Below 26 meV the
effective harmonic TA peak is too sharp (no anharmonic broadening) and
the measured shoulder at 15-18 meV is missing, so the x1.5 curves remain
closer there. The effective force constants are for 300K: the msd above
room temperature (plots) is extrapolated with them, while the TA modes
stiffen further with temperature.

## Own calculation

`scripts/dft.py` (slow, about 6 hours on 4 cores): Quantum ESPRESSO 7.6
DFPT with the non-analytic term, analysed with phonopy as the other
candidates (`scripts/phonons.py`). It writes `output/dfpt.json`,
`output/vdos_dfpt.txt` and `output/dfpt_fc.tar.xz` (force constants of
q2r.x with and without the dipole part, SCF input with the relaxed cell),
from which `produce.py` writes the proposed file.

- Pseudopotentials: GBRV ultrasoft (K. F. Garrity, J. W. Bennett, K. M.
  Rabe, D. Vanderbilt, Comput. Mater. Sci. 81, 446 (2014)), Ti v1.4 (3s,
  3p semicore), O v1.2, downloaded by `dft.py` from
  www.physics.rutgers.edu/gbrv (GPL, so not in the repository) and
  checked by SHA-256.
- Cutoffs 50 and 400 Ry, k-grid 4x4x6. Scan at the measured cell (LDA):
  40, 50, 60, 80 Ry give total energies within 4.4 mRy and pressures
  within 2.6 kbar (0.1% in volume), 4x4x6 is within 0.08 mRy and 0.05
  kbar of 6x6x9 (3x3x4: 1 mRy).
- Functional: LDA (Perdew-Zunger) or PBEsol, each at its own relaxed cell
  (vc-relax), chosen by the softest TA energy, at (1/2,1/2,1/4), measured
  at 9.14 meV at 20K (Wehinger et al. 2016). By DFPT at that wave vector:
  LDA 7.78 meV, PBEsol 2.80 meV, so LDA. PBE is not tried: it is softer
  than PBEsol, and PBE and PW91 make rutile unstable (Wehinger et al.).
  Relaxed LDA cell: a = 4.5510, c = 2.9202 Aa, O at x = 0.3039 (measured
  at 15K: 4.5867, 2.9541 Aa,
  Burdett et al., volume 2.7% smaller, as usual for LDA). PBEsol: 4.5917,
  2.9399 Aa (volume 0.3% smaller).
- The choice is the only adjustment to a measurement, and the agreement
  at (1/2,1/2,1/4) is partly by chance. The curves give 8.57 meV there,
  0.80 meV above the direct DFPT (7.78, see the q-grid check below), and
  a 6x6x9 k-grid gives 6.82 (below). The LDA DFPT of Wehinger et al.
  (CASTEP, norm-conserving pseudopotentials, cell a = 4.574, c = 2.944 Aa,
  0.9% below the volume at 15K) gives about 4.5 meV there (their Fig. 5a),
  and PBEsol here (0.3% below) 2.8 meV. Across these calculations the
  mode softens as the cell approaches the measured one (they differ also
  in code and functional, so this is indicative only), and Wehinger et al.
  find a double well at 1% expansion. The cell of the proposed curves is
  the most compressed of the three, which stiffens this mode. A converged
  calculation at a larger cell would probably put it lower, and the Ti msd
  and the Cv excess would then grow.
- Convergence of the soft mode at (1/2,1/2,1/4) (LDA): 65/520 Ry changes
  the energies by at most 0.016 meV. A 6x6x9 k-grid lowers the TA energy
  from 7.78 to 6.82 meV, and changes the other modes there by at most
  0.05 meV: the softest mode is not converged in the k-grid, and a
  denser grid would make it softer still (measured 9.14 meV).
- DFPT on a 3x3x4 q-grid (9 irreducible wave vectors), Born charges and
  dielectric tensor (epsilon_inf 7.55 in the plane, 8.94 along c, Born
  charges of Ti 6.36 and 7.69, of O -3.18 and -3.85 along the diagonal),
  force constants with and without the dipole part (q2r.x), phonopy with
  its own non-analytic term, as for Al2O3. No imaginary modes on the mesh
  (19x19x27).
- Check of the q-grid, direct DFPT against the interpolation at two wave
  vectors off the grid on the soft branch: at (0,1/4,0) all 18 modes
  within 0.17 meV, at (1/2,1/2,1/4) within 0.20 meV except the TA mode,
  8.57 meV interpolated against 7.78 direct (+0.80 meV). The interpolated
  curves are 10% stiffer than the DFPT at the softest point.
- Branches along Gamma-X, Gamma-M, Gamma-Z and M-A: largest second
  difference 0.18 to 0.31 meV, smooth by eye (dispersion plot).

Results against the measurements (see Dynamics for the tables):

- Energies at Gamma (TO, without the non-analytic term) against Raman
  (Porto et al. 1967) and neutrons (Traylor et al. 1971, Table V): B1g
  16.63 meV (17.73 Raman, -6%), Eg 57.59 (55.42, +4%), A1g 75.86 (75.88,
  0%), B2g 101.56 (102.41, -1%), B1u 12.35 (14.02, -12%), the second B1u
  48.64 (50.38, -3%), Eu (TO) 60.41 (61.25, -1%), and the polar soft modes
  A2u (TO) 16.04 (21.41, -25%) and Eu (TO) 16.48 (23.41, -30%).
- Zone boundary (lowest energies): X 11.49, Z 12.11, M 9.72, R 12.02, A
  12.15 meV, against 12.75, 15.29 and 12.14 to 12.65 measured at 300K
  (Traylor et al.) and 12.99 at Z at 20K (Wehinger et al.).
- Sound velocities (rho v^2 at xi 0.01 against the elastic constants of
  Wachtman et al.): velocities 1.01 to 1.08 times the measured ones,
  except TA along [100] polarised along [010] (1.15) and TA along [110]
  polarised along [1-10] (1.29).
- msd at 293K: Ti 0.0073, O 0.0051 Aa^2 (measured 0.0061 to 0.0066 and
  0.0046 to 0.0054).

## Validation

Neutron-weighted DOS at 300K measured by Lan et al. 2015 (ARCS,
corrected for multiphonon and multiple scattering), digitised by
`fetch.py` from Figs. 2(a) and 3(a) of arXiv:1502.04667v2, against
sigma/M weighted sums of the curves (broadened by an assumed resolution:
2.5 meV FWHM at Ei=75meV, 1.0 meV at Ei=30meV), and the AIMD (LDA) curve
of their Fig. 2(b):

![Neutron-weighted DOS](results/plots/ins.svg)

| | first peak [meV] | peaks 2, 3, 4 [meV] |
| --- | --- | --- |
| measured, Ei=75meV / 30meV | 14.1 / 14.0 (flat top 13-14) | 26.6, 37, 50 |
| old file | 9.2 | 24.5, 35.5, 46.5 |
| phonondb, MP (unscaled) | 10.4, 9.9 | about the same as the old file |
| proposed (own DFPT) | 12.0 / 12.1 | 25.1, 35.8, 48.4 |
| x1.5 | 17.1 | 28, 37, 46.5 |
| AIMD at 300K (Lan) | 15.5 | |
| MD at 300K (MACE-MP-0b3), effective harmonic | 13.2 | 23.7, 34.4, 47.2 |

phonondb and the Materials Project put the TA band 4 meV too low, and most
other features 2-4 meV too low. The DFPT (LDA) puts the TA band 2 meV
low and the next three peaks 1.2 to 1.6 meV low. The x1.5 curves put the
TA band 3 meV too high. Below 26 meV the x1.5 curves are closest to the
measurement (area of the absolute difference 0.40, DFPT 0.52, the other
harmonic ones 0.68-0.73), while over 0-65 meV the harmonic ones are
about equally far (0.28-0.32). The anharmonic MD
curves (above) put the TA band 1 meV low, are closest over 0-65 meV (0.26,
0.20 from the velocities) but not below 26 meV (0.49, 0.45). The AIMD of
Lan et al. puts it 1.5 meV high. The digitised curves are reproducible to 0.1 meV (one pixel)
and agree with the peak positions marked in the figures (14.2, 13.8 meV).

No measured total cross sections (EXFOR, see Sources). Old, delivered
and proposed (DFPT) file at 293.15 and 77K (absorption by Ti dominates
at long wavelengths):

![Cross sections](results/plots/xs.svg)

In simulations the candidates differ mostly through the msd (Debye-Waller
factors of the Bragg peaks, elastic incoherent scattering of Ti) and the
inelastic part. Polycrystal Bragg cross section at 293K against a file
with the mean measured msd (Ti 0.00602, O 0.00513 Aa^2, the mean of
Howard, Burdett, Swope and Seki at room temperature, phonondb uij shapes,
`set_dyninfo_msd`, `plots.bragg_check`):

| | 0.5 Aa | 0.8 Aa | 1.0 Aa | 1.4 Aa | 1.8 Aa |
| --- | --- | --- | --- | --- | --- |
| old file | -19.8% | -13.9% | -11.0% | -7.0% | -4.9% |
| proposed (own DFPT) | -2.0% | -1.5% | -1.2% | -0.7% | -0.5% |
| x1.5 | +9.5% | +5.3% | +3.6% | +1.9% | +1.2% |
| phonondb, unscaled | -8.3% | -6.5% | -5.5% | -3.3% | -2.3% |
| MD at 300K | -9.2% | -5.6% | -4.0% | -2.2% | -1.4% |
| measured, O -10%, +10% | +7.9%, -6.8% | +4.4%, -4.1% | +3.1%, -2.9% | +1.6%, -1.6% | +1.0%, -1.0% |

The spread of the measured O msd (0.0046 to 0.0054 Aa^2 at room
temperature) alone gives 7 to 8% at 0.5 Aa: Bragg intensities are known
no better than that. The proposed file is -2.0% against the mean (its O
msd 0.0051, Ti 0.0073), the x1.5 file +9.5%, as its O msd (0.0045) is
below all measurements (2% below Howard's 0.0046). Without Bragg
scattering, the scattering cross section at 6 Aa is 1.204 b/atom
(proposed), 1.189 (x1.5), 1.224 (unscaled), 1.221 (MD) and 1.244 (old):
within 4.5%. NCrystal treats the inelastic scattering in the incoherent
approximation, for both Ti and O (O scatters almost only coherently), so
cross sections of single crystals at low energies are weak evidence for
or against a VDOS, even if they were measured.

### ncrystal-datalib

`results/datalib/` (written for the proposed file as final):

- heat_capacity: Shomate 1947 (52 to 298K, measured, divide_by 3, gamma
  [0, 0]), Mitsuhashi and Takahashi 1980 (80 to 1100K, measured, divide_by
  3, gamma [0, 0]) and NIST-JANAF O-043 (an evaluation, so calculated), 20
  to 600K. Above 600K the candidates differ by under 1%,
  and Cp exceeds them by the expansion term (2.1% at 550K).
- entropy: Shomate 1947 at 298.16K (measured, with its uncertainty) and
  NIST-JANAF O-043 (calculated), 50 to 1500K.
- msd, one plot per element (4 data sets each): Howard 1991 (295K),
  Burdett 1987 (15 and 295K), Swope 1995 (300K), Seki 1984 (300 to
  1280K), all Ueq = (2 U11 + U33)/3 with errors from the published esd,
  5 to 1300K.
- uij, one plot per site, 5 to 1300K: U11, U33 and U12 of the same four
  studies (12 series per plot, `max_shown` 15), at the positions listed
  in the data file and the publications (Ti 0,0,0, O x,x,0). Proposed file
  against the measurements (Aa^2):

  | | U11, U33, U12 at 295-300K | at 1280K (Seki) |
  | --- | --- | --- |
  | Ti, proposed | 0.0083, 0.0054, -0.0004 | 0.0348, 0.0224, -0.0017 |
  | Ti, measured | 0.0055-0.0075, 0.0045-0.0050, -0.0001 to -0.0004 | 0.0266, 0.0184, -0.0006 |
  | O, proposed | 0.0056, 0.0044, -0.0023 | 0.0206, 0.0162, -0.0087 |
  | O, measured | 0.0052-0.0060, 0.0035-0.0047, -0.0016 to -0.0020 | 0.0237, 0.0182, -0.0086 |

  The DFPT shape of Ti (U33/U11 0.65) is a little flatter than measured
  (0.66 to 0.82), and its size 20% too large.
- vdos: no data. The measured spectrum (Lan et al. 2015) is
  neutron-weighted, which the plot cannot show for a compound: compared
  above, and `no_data_reason` says so.
- dispersion (Gamma-X, Gamma-M, Gamma-Z, M-A, reciprocal units of the
  tetragonal cell): Traylor et al. 1971 (INS 300K, all branches as
  points, from Fig. 1 of Wehinger et al.), Wehinger et al. 2016 (IXS TA
  modes at 295 and 20K, 100K as `extra_temperatures`), the branches of
  the own DFPT (`ncrystal_dataprep_dfpt_tio2`, calculated, reference the
  section Own calculation of this README, tied to `vdos_of_cfg = ""`),
  the branches of phonondb with the energy map of the x1.5 curves
  (`togo_phonondb_mp2657_tio2_ta_scaled`, tied to
  `TiO2_sg136_Rutile_tascaled.ncmat`) and without it
  (`togo_phonondb_mp2657_tio2`, tied to the unscaled data file, `extra`
  to keep 6 series in the default view), the energies at Gamma of Table V
  of Traylor et al. (neutrons, in `traylor1971_tio2`) and of Porto et al.
  1967 (Raman, `porto1967_tio2`), and sound velocities from the elastic
  constants of Wachtman et al. and the density they used, 4.250 g/cm3
  (`wachtman1962_tio2`, `direction_vectors` the wave vectors at xi = 1).
  The DFPT branches have slopes 1.01 to 1.08 times the measured
  velocities, except the two transverse modes polarised in the plane
  (1.15, 1.29), the mapped branches 1.45 to 2.4 times. Branches at steps
  of 0.01 in xi, followed through crossings by phonopy's band connection,
  largest second difference along a branch 0.31 meV (DFPT), 0.45 meV
  (phonondb, 1.5 meV along M-A at the imaginary dip, 2.0 meV after the
  energy map), checked by eye, drawn as lines. No labels of branches
  (Traylor et al. label only the zone boundary points of Table V).
- `[[datafile]]` extra: the x1.5 curves (`TiO2_sg136_Rutile_tascaled.ncmat`),
  the unscaled phonondb curves (`TiO2_sg136_Rutile_unscaled.ncmat`) and
  the MD at 300K (`TiO2_sg136_Rutile_md300K.ncmat`). The branches of the
  MD are only in the dispersion plot of this README.
- No total_xs plot (no data).

What the plots miss: low temperature heat capacity below 52K (de Ligny et
al. 2002 and Dugdale et al. 1954 not held), msd and uij between 15 and
295K (Restori et al. 1987, 100K, not held), the dispersion of optical
branches at low temperature, infrared energies at Gamma (only quoted by
Traylor et al. and Porto et al., from Eagles 1964, not held), elastic
constants against temperature, any total cross section.

`ncdatalibtool check data parse` passes with these files in a clone of
ncrystal-datalib.

## Open issues

- Decision: replace the VDOS curves and uij by those of the own DFPT
  (proposed), or by the x1.5 curves (fitted Ti msd and entropy, O 2 to
  25% low, sound velocities far too fast), or keep those of NCrystal
  4.4.6.
- No candidate matches all measurements. The TA modes are anharmonic,
  and no harmonic calculation gets them: the DFPT is 10% (X) and 21% (Z)
  too soft at 300K, up to 27% along M-A, so its Ti msd is 20 to 31% too
  large. The MD with a
  machine-learned potential (Dynamics) gets the TA band and the Ti msd
  right without a fit, but its optical modes are 4% too soft (entropy, O
  msd). MD with a potential closer to DFT for the optical modes, or DFPT
  force constants renormalised at 300K, could be tried. MD at 1373K
  against the measured DOS of Lan et al. was not done.
- The softest DFPT mode, at (1/2,1/2,1/4), is not converged in the k-grid
  (6.8 meV with 6x6x9 against 7.8 with 4x4x6), and the q-grid
  interpolation puts it at 8.6 meV: the proposed curves are 10% stiffer
  there than the DFPT itself, by chance closer to the measurement. The
  relaxed LDA cell is 2.7% smaller than the measured one, and an LDA
  calculation at a cell 0.9% smaller gives about 4.5 meV (Wehinger et al.):
  LDA was chosen over PBEsol by this mode, so the agreement there is not
  independent evidence.
- The dispersion of Traylor et al. 1971 is only in figures (Figs. 5, 6),
  so the TA modes are checked at X, Z and M only. Their tables (said to
  be available from the authors) were never published.
- The TA energy at M is ambiguous (phonondb has two low branches, 6.7 and
  8.5 meV, Traylor et al. LA and TA at 12.14 and TA at 12.65 meV), so
  only X and Z are used for the x1.5 scaling.

## References

- E. P. Meagher, G. A. Lager, Can. Mineral. 17, 77 (1979), COD 9004141.
- C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47, 462 (1991),
  https://doi.org/10.1107/S010876819100335X, COD 9015662.
- R. J. Swope, J. R. Smyth, A. C. Larson, Am. Mineral. 80, 448 (1995),
  https://doi.org/10.2138/am-1995-5-604, COD 9001681.
- W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971),
  https://doi.org/10.1107/S0567740871005466, COD 9007531.
- J. G. Traylor, H. G. Smith, R. M. Nicklow, M. K. Wilkinson, Phys. Rev.
  B 3, 3457 (1971), https://doi.org/10.1103/PhysRevB.3.3457
- T. Lan et al., Phys. Rev. B 92, 054304 (2015),
  https://doi.org/10.1103/PhysRevB.92.054304, arXiv:1502.04667
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-043.
- C. H. Shomate, Heat capacities at low temperatures of titanium dioxide
  (rutile and anatase), J. Am. Chem. Soc. 69, 218 (1947),
  https://doi.org/10.1021/ja01194a008
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2657,
  https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- B. Wehinger, A. Bosak, P. T. Jochym, Phys. Rev. B 93, 014303 (2016),
  https://doi.org/10.1103/PhysRevB.93.014303
- J. B. Wachtman, W. E. Tefft, D. G. Lam, J. Res. NBS 66A, 465 (1962),
  https://doi.org/10.6028/jres.066A.047
- K. F. Garrity, J. W. Bennett, K. M. Rabe, D. Vanderbilt, Comput. Mater.
  Sci. 81, 446 (2014), https://doi.org/10.1016/j.commatsci.2013.08.053
- P. Giannozzi et al., J. Phys.: Condens. Matter 29, 465901 (2017),
  https://doi.org/10.1088/1361-648X/aa8f79 (Quantum ESPRESSO)
