# Y3Al5O12_sg230_YAG

## Summary

- **uij added** for all four sites (none is cubic: Y 0.61, Al 16a 0.12,
  Al 24d 0.32, O 0.44), shapes at 293K from phonondb (PBEsol phonons of
  mp-3050). Bragg cross sections change by 0.1% on average.
- Sites listed at the representative positions of COD 2003066 (NCrystal
  4.4.6: equivalent ones, e.g. O at (.0318,.0511,.6498)), needed for the
  uij.
  Cell (a=12.0062 Aa at 296K) and structure unchanged.
- Header: phase range 0 to 2213K (melting point, was 2963K), full
  reference with all authors, note on the x=0 member of the series, one
  more compatible COD entry (4312143), dead phonondb address replaced,
  tool name dropped, OCLIMAX reference fixed, note that the VDOS curves
  are too soft at low energies (with the heat capacity of Nikitov et al.
  2024 as reference).
- **VDOS, proposed** (`output/Y3Al5O12_sg230_YAG.ncmat`, a decision for
  the maintainer): the curves of phonondb mp-3050 (PBEsol) instead of
  those of NCrystal 4.4.6 (phonondb of 2018 through OCLIMAX). Against the
  heat capacity of a single crystal of Nikitov et al. 2024 (read off their
  figures, no table exists), their harmonic Cv is 9% above the measured C
  at 6 to 12 K and 14 to 16% at 20 to 45 K (NCrystal 4.4.6: 68% and 31 to
  44%, digitisation uncertainty 1%). The adiabatic calorimetry of Konings
  et al. 1998 (tables) agrees with those points within 1.5% from 40 to 67
  K and extends them to 420 K: Cv of phonondb is 7.2%, 4.0% and 1.6%
  above Cp from 70 to 100, 100 to 200 and 200 to 300 K (NCrystal 4.4.6:
  12.9%, 6.7% and 2.6%), entropy at 298.15 K +3.3% (+6.2%). Neither
  agrees within the uncertainties. `results/` keeps the curves of
  NCrystal 4.4.6 until then.
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

The range "0 to 2963K" of the header is wrong. YAG melts congruently at
1940C (2213K): D. Klimm, S. Ganschow, A. Pajaczkowska, L. Lipinska, J.
Alloys Compd. 436 (2007) 204,
https://doi.org/10.1016/j.jallcom.2006.07.001 (arXiv:0804.2545), citing
Bondar et al. (1984) and Mah and Petry, J. Am. Ceram. Soc. 75 (1992) 2006,
https://doi.org/10.1111/j.1151-2916.1992.tb07236.x. The 2213-2243K of
`triage.json` agrees.

`triage.json` also gives the msd of the file as 1.15-1.3 times the
displacements of Dobrzycki et al. 2004 (COD 4312142). This holds for Y
and O, but the two room temperature refinements of pure YAG in that paper
(COD 4312142 and 4312143) differ by 33 to 41% in Ueq (Y, Al on 16a and
O), and the file lies between them for Y and at the larger one for O
(see Dynamics). Not a reason to change the VDOS by itself (the heat
capacity is, see Dynamics).

Nakatsuka et al. 1999 (COD 2003066): the x=0 member of the Y3Al(5-x)Ga(x)O12
series, a=12.0062(5) Aa at 296K, single crystal X-ray. Density 4.5565
g/cm3.

## Sources

- COD 2003066, 4312142, 4312143, 1529037 (CC0), mp-3050 structure (CC BY
  4.0, Materials Project, which has no phonons for it).
- phonondb mp-3050 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
- Heat capacity of a single crystal of pure YAG, Nikitov et al.,
  Acoust. Phys. 70 (2024) 259 (open access, CC BY 4.0), relaxation
  calorimetry (PPMS) from 1.9 to 220 K, in figures only. Points read off
  the lower panel of Fig. 3 (3.2 to 10.7 K, C) and Fig. 4 (11.9 to 67.4
  K, C/T^3) by a script from the raster images of the PDF
  (`input/nikitov2024_fig3.csv` and `input/nikitov2024_fig4.csv`, method,
  calibration and uncertainties in their headers). Their Fig. 1 (log-log,
  10 to 220 K) hides the curve of pure YAG behind those of the
  Lu-substituted garnets above about 70 K, and agrees with Fig. 4 within
  1.3% where both are read (20 to 67 K).
- Heat capacity 298 to 1600 K of spark plasma sintered YAG (99.995%),
  Sagi and Hayun, J. Chem. Thermodyn. 93 (2016) 123, by DSC: smoothed
  values with expanded uncertainties from the ThermoML archive of NIST TRC
  (`input/sagi2016_thermoml.json`). At 298 K the two samples give 348.9(7.9)
  and 348.9(6.5) J/(K mol).
- No NIST-JANAF table for Y3Al5O12.
- A. Nakatsuka, A. Yoshiasa, T. Yamanaka, Acta Cryst. B 55 (1999) 266,
  https://doi.org/10.1107/S0108768198012567 (COD 2003066, the structure
  used): Table 1 (p. 267, cell, sphere radius 0.095 mm, mu 21.21/mm, R
  0.029, 296 K) and Table 2 (p. 268, positions and Beq, no uncertainties,
  the anisotropic parameters were deposited, not printed), column and rows
  of x = 0 transcribed into `input/` (`scripts/fetch.py`, two independent
  transcriptions). Used as a third check of the msd.
- R. J. M. Konings, R. R. van der Laan, A. C. G. van Genderen, J. C. van
  Miltenburg, Thermochim. Acta 313 (1998) 201,
  https://doi.org/10.1016/S0040-6031(98)00261-5: adiabatic calorimetry
  (CAL V, Utrecht) of 10.368 g of YAG (Cerac, specified 99.9%: Ca, Cu and
  Mg below 0.01%, Fe 0.02%, Si 0.01%, only cubic YAG by X-ray diffraction,
  pp. 201-202, form not stated), 290 points from 5.65 to 419.11 K in runs
  2 to 10 (Table 1, pp. 203-204, run 1 excluded by the authors), and
  smoothed functions to 900 K with drop calorimetry above 300 K (Table 3,
  p. 206). Cp = alpha T^3 fitted up to 18 K, alpha = 0.219e-3 J/(K^4 mol),
  S(298.15 K) = 284.8(9) and Cp(298.15 K) = 348.1(3) J/(K mol) (p. 204).
  No uncertainty of the points, and no temperature scale, is given. Tables
  1 and 3 transcribed into `input/` (`scripts/fetch.py`).
- Y. Sato and T. Taira, Opt. Mater. Express 11 (2021) 551,
  https://doi.org/10.1364/OME.416480 (open access): Cp of undoped single
  crystals and ceramics by DSC, 129 to 573 K (Table 3, p. 556, exp
  column, which samples it holds is not stated), standard uncertainty u =
  0.015 J/(g K) (p. 555), and the Cp and Cv of their first-principles
  calculation (PBEsol). Table 3 transcribed into `input/`, converted with
  M = 593.62 g/mol (Eq. (7) of Sato et al. 2025). From 129 to 420 K it
  agrees with Konings et al. within 1.4%.
- Y. Sato, T. Taira, T. Takemasa, Opt. Express 33 (2025) 9479,
  https://doi.org/10.1364/OE.540655 (open access): thermal expansion of
  single crystal and ceramic YAG measured from 123 to 973 K, given as
  their first-principles values scaled by 0.862 (Eq. (8), Table 6, p.
  9487, 50 to 700 K within 1%), used here for Cp - Cv. Their Cp is not
  measured (that of the calculation of Sato and Taira 2021).
- V. G. Goncharov, N. Wei, M. L. Lau, S. M. Ennaceur, A. Migliori, H. Xu,
  M. Long and X. Guo, J. Am. Ceram. Soc. 104 (2021) 3478,
  https://doi.org/10.1111/jace.17679 (read, the accepted manuscript, Los
  Alamos report LA-UR-20-24352, https://www.osti.gov/biblio/1844148):
  elastic constants at room temperature by resonant ultrasound
  spectroscopy of vacuum sintered transparent ceramics of
  Y(3-x)Ce(x)Al5O12, fitted with a cubic tensor. Tables 2 and 3
  (pp. 20-21) of the samples with 0.025 and 0.1 at.% Ce transcribed into
  `input/goncharov2021_tables2_3.csv`. Used for the bulk modulus (Cp -
  Cv) and the Debye temperature at 0K. Their own Debye temperature, 856 K
  (Table 3), follows from their Eq. (10) as printed, with the weights of
  the longitudinal and transverse velocities swapped: with 1/V11^3 +
  2/V44^3 their velocities give 735 K.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'Y3AL5O12|YAG\b|GARNET|Y3AL|YTTRIUM.?AL'`,
  `'Y3|YTTRIUM.?ALUM|Y-AL|AL5|AL5O12'`, `'39-Y-CMP'`. None on YAG.

## Structure

Garnet (Ia-3d), Y 24c (1/8,0,1/4), Al 16a (0,0,0), Al 24d (3/8,0,1/4), O
96h (-.0318,.0511,.1498), written as (.9682,.0511,.1498). Bragg cross
sections of the structures compared (the CIF files with their own uij
shapes, where given, and the dynamics of the file of `results/`):

| Entry | a [Aa] | Mean difference to COD 2003066 |
| --- | --- | --- |
| `results/` | 12.0062 | 0.10% (uij) |
| NCrystal 4.4.6 | 12.0062 | 0.00% |
| COD 4312142 (Dobrzycki et al. 2004, 293K) | 11.990 | 1.11% |
| COD 4312143 (Dobrzycki et al. 2004, 293K) | 12.0003 | 0.84% |
| mp-3050 (DFT) | | 0.55% |
| COD 1529037 (Yoder and Keith 1950, cell only) | 12.01 | 2.66% |

COD 4312142, 4312143 and mp-3050 are listed as compatible (NCrystal 4.4.6
listed 4312142 and mp-3050). COD 1529037 has only the cell (with assumed
positions) and is not.

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 9x9x9, no
imaginary modes, the setting of phonondb mapped with
`phonons.match_setting`):

| Site | U11 | U22 | U33 | U12 | U13 | U23 | Anisotropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Y | 0.002576 | 0.004037 | 0.004037 | 0 | 0 | 0.0006921 | 0.61 |
| Al 16a | 0.003418 | = U11 | = U11 | -0.0001307 | = U12 | = U12 | 0.12 |
| Al 24d | 0.002589 | 0.003653 | 0.003653 | 0 | 0 | 0 | 0.32 |
| O | 0.004352 | 0.005289 | 0.003761 | -0.0001772 | 0.0005756 | 0.0002289 | 0.44 |

The measured uij of Y and Al 24d (COD 4312142 and 4312143, same
representative positions) have the same shapes: U11 smallest, and for Y
U23 positive (0.0006 and 0.0010). Al 16a is nearly isotropic in both. The
effect on Bragg scattering is small (0.1%):

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.8 Aa, 2801 hkl) with an independent sum over all atoms with
transformed uij: they agree to 8e-14. Negating the off-diagonal uij of O
gives deviations of 0.46.

## Dynamics

The VDOS curves of NCrystal 4.4.6 (phonondb of 2018 with OCLIMAX, by K.
Ramic) agree in shape with those of the phonondb entry retrieved
2026-12-13, but are softer, mostly from weight below 15 meV (their grid
starts at 10.5 meV):

| | msd at 293K, NCrystal 4.4.6 | phonondb curve | phonopy | mean energy, NCrystal 4.4.6 | phonondb |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00416 | 0.00363 | 0.00355 Aa^2 | 22.95 | 23.84 meV |
| Al | 0.00367 | 0.00343 | 0.00335 Aa^2 | 54.34 | 55.12 meV |
| O | 0.00482 | 0.00455 | 0.00447 Aa^2 | 58.00 | 58.64 meV |

The phonopy column uses a 9^3 mesh and is 1.6 to 2.4% low: converged it is
0.00363 (Y), 0.00343 (Al) and 0.00454 (O) Aa^2, so NCrystal 4.4.6 is
15%, 7% and 6% above.

![VDOS](results/plots/vdos.svg)

Measured Ueq at 293K (Al averaged over the sites, 2:3), and U =
Beq/(8 pi^2) of Nakatsuka et al. 1999 at 296K (Table 2, x = 0):

| | COD 4312142 | COD 4312143 | Nakatsuka 1999 | NCrystal 4.4.6 | phonondb (proposed) |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00365 | 0.00514 | 0.00405 | 0.00416 | 0.00363 Aa^2 |
| Al | 0.00186 | 0.00306 | 0.00484 | 0.00367 | 0.00343 Aa^2 |
| O | 0.0036 | 0.0048 | 0.00393 | 0.00482 | 0.00455 Aa^2 |
| Al/O | 0.52 | 0.64 | 1.23 | 0.76 | 0.75 |

The refinements differ more than the two calculations. Al 24d of COD
4312142 (Ueq 0.0011) is below the zero point motion of the calculations.
At 296K the proposed file is 9.5% below Nakatsuka et al. for Y, 28.6%
below for Al (16a 0.00469, 24d 0.00494 Aa^2) and 16.7% above for O
(NCrystal 4.4.6 +3.5%, -23.5%, +23.8%). Their Al is above their O, unlike
both calculations and both refinements of Dobrzycki et al.: no phonon
spectrum can give that for the lighter, more tightly bound O. Their Beq
have no uncertainties and vary irregularly along the series (Y 0.32 at x
= 0, 0.16 at x = 1), and the sphere absorbs strongly (mu r = 2.0), which
correlates with B. So the Beq do not test the curves.

![msd](results/plots/msd.svg)

The displacements do not decide between the curves. The heat capacity
does. Harmonic Cv per mol of Y3Al5O12 of the two sets of curves against
the C of Nikitov et al. 2024 (Cp - Cv is negligible below 100 K), means
over the points read off their figures:

| T range | points | digitisation | NCrystal 4.4.6 | phonondb mp-3050 (proposed) |
| --- | --- | --- | --- | --- |
| 3-6 K | 7 | 1-5% | +59% | 0% |
| 6-12 K | 7 | 0.2-1% | +68% | +9% |
| 12-20 K | 5 | 1% | +57% | +13% |
| 20-30 K | 4 | 1% | +44% | +16% |
| 30-45 K | 4 | 1% | +31% | +14% |
| 45-70 K | 4 | 1% | +20% | +11% |

The points of Fig. 3 (below 11 K) scatter by 7% about a smooth curve,
far more than the digitisation uncertainty, so the measurement itself
scatters there. Nikitov et al. give no uncertainty. Their C/T^3 tends to
about 0.97e-4 J/(K^4 mol) for T -> 0 (Debye temperature 739 K, they fit
750 K): phonondb gives 727 K and NCrystal 4.4.6 623 K. The measured C/T^3
peaks at 1.85e-4 J/(K^4 mol) near 40 K, phonondb at 2.11e-4 and NCrystal
4.4.6 at 2.44e-4 (36 K). At 298 K, the Cv of phonondb is 351.4 J/(K mol)
and that of NCrystal 4.4.6 354.0, against the Cp of Sagi and Hayun 2016,
348.9(6.5) (+0.7% and +1.5%, both within the uncertainty). Both sets of
curves are too soft below about 20 meV, as their Cv is above the measured
C. phonondb is better by 9 to 60 points below 70 K, far beyond the
digitisation uncertainty (with Konings et al. 1998, see below, from 30
K). Its curves are proposed in
`output/Y3Al5O12_sg230_YAG.ncmat`. `results/` keeps those of NCrystal
4.4.6, with a header note that they are too soft (65% at 11 K, 52% at 20
K, 30% at 41 K and 17% at 67 K above the measured C).

![Heat capacity](results/plots/heatcapacity.svg)

Measured points scatter too much below 6 K to judge phonondb there.

### Heat capacity of Konings et al. 1998 and Sato and Taira 2021

Konings et al. 1998 measured Cp by adiabatic calorimetry from 5.65 to
419 K (290 points), Sato and Taira 2021 by DSC from 129 to 573 K. The
harmonic Cv of the two sets of curves against all points (lines: against
Nikitov et al. 2024, dashed: the estimate of -(Cp - Cv)/Cp, where Cv/Cp -
1 of exact harmonic curves would lie), and the harmonic entropy against
Table 3 of Konings et al.:

![Konings et al. 1998](results/plots/konings.svg)

Mean Cv/Cp - 1 over the points of Konings et al. (in brackets: with the
estimate of Cp - Cv subtracted from Cp):

| T range | points | NCrystal 4.4.6 | phonondb mp-3050 (proposed) |
| --- | --- | --- | --- |
| 5-12 K | 12 | -42.1% | -62.2% |
| 12-20 K | 20 | -15.1% | -39.2% |
| 20-30 K | 24 | +23.6% | -1.4% |
| 30-45 K | 14 | +28.0% | +11.1% |
| 45-70 K | 24 | +20.1% | +10.2% |
| 70-100 K | 25 | +12.9% (+13.0%) | +7.2% (+7.3%) |
| 100-200 K | 42 | +6.7% (+6.9%) | +4.0% (+4.3%) |
| 200-300 K | 64 | +2.6% (+3.2%) | +1.6% (+2.2%) |

Against Table 3 of Konings et al. (smoothed):

| T [K] | Cv/Cp - 1, NCrystal 4.4.6 | S/S - 1 | Cv/Cp - 1, phonondb | S/S - 1 |
| --- | --- | --- | --- | --- |
| 30 | +30.0% | +12.7% | +8.4% | -12.1% |
| 50 | +22.6% | +23.2% | +10.9% | +6.0% |
| 80 | +13.1% | +18.7% | +7.0% | +7.9% |
| 100 | +9.0% | +15.7% | +4.6% | +7.1% |
| 140 | +5.8% | +11.2% | +3.2% | +5.3% |
| 200 | +4.5% | +8.5% | +2.9% | +4.3% |
| 298.15 | +1.7% | +6.2% | +1.0% | +3.3% |

Against Sato and Taira 2021 (u 6.1% at 129 K, 2.6% at 300 K): NCrystal
4.4.6 +9.2%, +4.6% and +2.3% at 129, 200 and 300 K, phonondb +6.1%,
+3.1% and +1.6%.

**The measurements against each other.** From 40 to 67 K the points of
Konings et al. agree with those read off the figures of Nikitov et al.
within 1.5% (up to 7% from 33 to 37 K). Below 27 K they lie increasingly
above them: by 1.1 to 1.4 times at 20 to 27 K and 2 to 3.4 times below 17
K, and they scatter by 10 to 30% between and within runs (e.g. run 3:
17.23 K 1.09, 18.78 K 1.12, run 7: 17.90 K 1.024 J/(K mol)). Their T^3
coefficient (to 18 K) gives a Debye temperature of 562 K, against 739 K
from the single crystal of Nikitov et al., 727 K for phonondb and 623 K
for NCrystal 4.4.6. Konings et al. give no uncertainty and call their runs
2 to 10 highly reproducible (p. 204). Below 27 K the two measurements can
not both be right. Measured elastic constants decide: those of Goncharov
et al. 2021 (resonant ultrasound at room temperature on a vacuum
sintered transparent ceramic with 0.025 at.% Ce, density 4.46(4) g/cm3,
Table 2 of the accepted manuscript: c11 320.68, c12 110.61, c44 108.02
GPa, `input/goncharov2021_tables2_3.csv`) give a Debye temperature at 0K
of 726 K from the sound velocities in all directions (`scripts/plots.py`).
That is close to Nikitov et al. (739 K) and phonondb (727 K), and far
above the T^3 coefficient of Konings et al. (562 K). A ceramic slightly
less dense than the crystal (4.5565 g/cm3), measured at room temperature,
more likely gives too low elastic constants than too high ones. So the
comparison of the curves rests on the single crystal of Nikitov et al.
below 27 K. Above, Sato and Taira 2021 agree with Konings et al. within
1.4% from 129 to 420 K, and Konings et al. with Sagi and Hayun 2016 at
298.15 K (348.1 against 348.9).

**Cp - Cv** = T V beta^2 K, with beta = 3 alpha from the expansion of
Sato et al. 2025 (Eq. (8), 50 to 700 K), V of the cell of the data file,
and K = 180.41(60) GPa, the bulk modulus of Goncharov et al. 2021
(Table 3, the ceramic with 0.025 at.% Ce, room temperature), used at all
temperatures: 0.10 J/(K mol) at 100 K (0.1% of Cp), 0.92 at 200 K
(0.4%) and 2.50 at 300 K (0.7%). It adds 0.93 J/(K mol) to the measured
entropy at 298.15 K. K is adiabatic: the isothermal one is smaller by the
factor Cv/Cp, by less than 1% up to 300 K, and that of the crystal is probably a
little higher than that of the ceramic. The calculation of Sato and
Taira 2021 gives 5.58 J/(K mol) at 300 K (Table 3), 2.2 times more. As
Cv is above Cp for both sets of curves from 30 to 420 K, the excess is
a lower bound of the error whatever Cp - Cv is.

**Entropy.** At 298.15 K Konings et al. give 284.8(9) J/(K mol): the
harmonic entropy of phonondb is 3.3% above it, that of NCrystal 4.4.6
6.2% (with Cp - Cv, the harmonic part of the measured entropy is about
283.9, so 3.7% and 6.5%). Table 3 rests below 30 K on
the high points of Konings et al. (S(30 K) = 1.656 J/(K mol), from the
points of Nikitov et al. 1.24): this lowers S(298.15 K) by 0.4 J/(K mol),
within its uncertainty.

**What the tabulated data add.** Below 67 K the comparison could rest
on points read off figures (Nikitov et al. 2024) alone. The tables of
Konings et al. 1998 confirm those points from 40 to 67 K within 1.5%, and
with Sato and Taira 2021 show that both sets of curves stay too soft up
to room temperature: the Cv of phonondb is 7 to 11% above Cp from 30 to
100 K and 4.0% from 100 to 200 K, that of NCrystal 4.4.6 13 to 28% and
6.7%. The difference between them (5 to 17 points from 30 to 100 K, 2.7
points in entropy at 298.15 K) is far beyond the scatter of the
measurements there, which agree with each other within 1.5%. phonondb
stays the proposal, and does not agree with the measurements either.

## Validation

No measured cross sections (EXFOR). The file of NCrystal 4.4.6, that of
`results/` and the proposed one at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: a plot of the
heat capacity against Nikitov et al. 2024 (read off their figures, 3 to 67
K) and Sagi and Hayun 2016 (298 and 300 K, the plot ends at 310 K), plots
of the msd (Ueq per element, Al averaged over its sites by multiplicity)
and of the uij of Y, Al (16a and 24d) and O (diagonal and off-diagonal
components apart, to keep each plot readable) against the two refinements
of Dobrzycki et al. 2004 (COD 4312142 and 4312143, 293K), and of the
phonon spectra, and the summary of `results/summary.md`. The msd plots
also show U = Beq/(8 pi^2) of Nakatsuka et al. 1999 (296K). Al on 24d of COD
4312142 (Ueq 0.0011(3)) is below the zero-point motion of Al in both
phonon spectra (0.0018 Aa^2), so it is left out, and with it the Ueq of Al
of that refinement. The heat capacity plot also shows all points of
Konings et al. 1998 (5.65 to 419 K) and those of Sato and Taira 2021 (129
to 573 K, with their standard uncertainty), and an entropy plot (5 to 900
K) the entropy of Table 3 of Konings et al. 1998. The uij of O are given
at the image (0.2818, 0.1002, 0.1989) of the site of the data file nearest
to the position of the refinements. The digitised points of Nikitov et al.
2024 are still shown: below 27 K the comparison rests on them, as the
points of Konings et al. scatter there and lie far above them. The
comment of the plot says that they were read off figures, with their
uncertainty.

## Open issues

- VDOS (decision for the maintainer, in `open.json`): the curves of
  phonondb mp-3050 are proposed, but they are also too soft (9 to 16%
  above the measured heat capacity from 6 to 70 K, 4.0% from 100 to 200
  K, entropy at 298.15 K 3.3% high).
- Below 27 K the points of Konings et al. 1998 lie up to 3.4 times above
  those of Nikitov et al. 2024. The elastic constants of Goncharov et al.
  2021 (Debye temperature at 0K 726 K) side with Nikitov et al., whose
  values are only in figures: a table of them would remove the
  digitisation.
- The file name uses an acronym (FILE_NAMES.md).

## References

- A. Nakatsuka, A. Yoshiasa, T. Yamanaka, Acta Cryst. B 55, 266 (1999),
  https://doi.org/10.1107/S0108768198012567
- L. Dobrzycki, E. Bulska, D. A. Pawlak, Z. Frukacz, K. Wozniak, Inorg.
  Chem. 43, 7656 (2004), https://doi.org/10.1021/ic049920z
- D. Klimm et al., J. Alloys Compd. 436, 204 (2007),
  https://doi.org/10.1016/j.jallcom.2006.07.001, arXiv:0804.2545.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3050,
  https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
- S. A. Nikitov, A. V. Taranov, E. N. Khazanov, E. V. Charnaya, M. V.
  Likholetova, E. V. Shevchenko, Acoust. Phys. 70, 259 (2024),
  https://doi.org/10.1134/S1063771024601559
- S. Sagi and S. Hayun, J. Chem. Thermodyn. 93, 123 (2016),
  https://doi.org/10.1016/j.jct.2015.09.035
- R. J. M. Konings, R. R. van der Laan, A. C. G. van Genderen, J. C. van
  Miltenburg, Thermochim. Acta 313, 201 (1998),
  https://doi.org/10.1016/S0040-6031(98)00261-5
- Y. Sato and T. Taira, Opt. Mater. Express 11, 551 (2021),
  https://doi.org/10.1364/OME.416480
- Y. Sato, T. Taira, T. Takemasa, Opt. Express 33, 9479 (2025),
  https://doi.org/10.1364/OE.540655
- V. G. Goncharov, N. Wei, M. L. Lau, S. M. Ennaceur, A. Migliori, H. Xu,
  M. Long, X. Guo, J. Am. Ceram. Soc. 104, 3478 (2021),
  https://doi.org/10.1111/jace.17679
