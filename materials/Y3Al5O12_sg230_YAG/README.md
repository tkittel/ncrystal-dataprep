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
  figures, no table exists), their harmonic Cv is 8% above the measured C
  at 6 to 12 K and 14 to 16% at 20 to 45 K (NCrystal 4.4.6: 68% and 31 to
  44%, digitisation uncertainty 1%). Neither agrees within the
  uncertainties. `results/` keeps the curves of NCrystal 4.4.6 until
  then.
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

Confirmed: "0 to 2963K" is wrong. YAG melts congruently at 1940C (2213K):
D. Klimm, S. Ganschow, A. Pajaczkowska, L. Lipinska, J. Alloys Compd. 436
(2007) 204, https://doi.org/10.1016/j.jallcom.2006.07.001
(arXiv:0804.2545), citing Bondar et al. (1984) and Mah and Petry, J. Am.
Ceram. Soc. 75 (1992) 2006,
https://doi.org/10.1111/j.1151-2916.1992.tb07236.x. The 2213-2243K of
the triage agrees.

The triage also found the msd of the file 1.15-1.3 times the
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
- No NIST-JANAF table for Y3Al5O12. R. J. M. Konings, R. R. van der
  Laan, A. C. G. van Genderen, J. C. van Miltenburg, Thermochim. Acta 313
  (1998) 201, https://doi.org/10.1016/S0040-6031(98)00261-5 (adiabatic
  calorimetry 5 to 420 K, drop calorimetry 470 to 880 K): no open copy
  (OSTI ETDEWEB 584697 has the abstract only, OpenAlex lists none) and not
  in ThermoML. No other table of the low-temperature heat capacity of YAG
  was found.
- Y. Sato and T. Taira, Study on the specific heat of Y3Al5O12 between
  129 K and 573 K, Opt. Mater. Express 11 (2021) 551,
  https://doi.org/10.1364/OME.416480 (open access, Optica open access
  publishing agreement): Cp of YAG by DSC with a fitted equation (within
  3% from 129 to 573 K) and a first-principles comparison, from the
  abstract. Full text not yet read. From 129 to 160 K the two sets of
  curves differ in Cv by 2 to 3% (0.7% at 298 K), about the accuracy
  claimed for the fit, so it can check the curves there but
  hardly decide between them.
- Y. Sato, T. Taira, T. Takemasa, Opt. Express 33 (2025) 9479,
  https://doi.org/10.1364/OE.540655 (open access): thermal expansion and
  thermal diffusivity of single crystal and ceramic YAG measured from 160
  to 500 K, with tabulated thermal properties (specific heat among them)
  and fitted equations, from the abstract. Full text not yet read.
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
| Y | 0.00416 | 0.00364 | 0.00355 Aa^2 | 22.95 | 23.84 meV |
| Al | 0.00367 | 0.00343 | 0.00335 Aa^2 | 54.34 | 55.12 meV |
| O | 0.00483 | 0.00455 | 0.00447 Aa^2 | 58.00 | 58.64 meV |

The phonopy column uses a 9^3 mesh and is 1.6 to 2.4% low: converged it is
0.00363 (Y), 0.00343 (Al) and 0.00454 (O) Aa^2, so NCrystal 4.4.6 is
15%, 7% and 6% above.

![VDOS](results/plots/vdos.svg)

Measured Ueq at 293K (Al averaged over the sites, 2:3):

| | COD 4312142 | COD 4312143 | NCrystal 4.4.6 | phonondb (proposed) |
| --- | --- | --- | --- | --- |
| Y | 0.00365 | 0.00514 | 0.00416 | 0.00364 Aa^2 |
| Al | 0.00186 | 0.00306 | 0.00367 | 0.00343 Aa^2 |
| O | 0.0036 | 0.0048 | 0.00483 | 0.00455 Aa^2 |

The two refinements differ more than the two calculations. Al 24d of COD
4312142 (Ueq 0.0011) is below the zero point motion of the calculations.

![msd](results/plots/msd.svg)

The displacements do not decide between the curves. The heat capacity
does. Harmonic Cv per mol of Y3Al5O12 of the two sets of curves against
the C of Nikitov et al. 2024 (Cp - Cv is negligible below 100 K), means
over the points read off their figures:

| T range | points | digitisation | NCrystal 4.4.6 | phonondb mp-3050 (proposed) |
| --- | --- | --- | --- | --- |
| 3-6 K | 7 | 1-5% | +59% | +1% |
| 6-12 K | 7 | 0.2-1% | +68% | +8% |
| 12-20 K | 5 | 1% | +57% | +12% |
| 20-30 K | 4 | 1% | +44% | +16% |
| 30-45 K | 4 | 1% | +31% | +14% |
| 45-70 K | 4 | 1% | +20% | +11% |

The points of Fig. 3 (below 11 K) scatter by 7% about a smooth curve,
far more than the digitisation uncertainty, so the measurement itself
scatters there. Nikitov et al. give no uncertainty. Their C/T^3 tends to
about 0.97e-4 J/(K^4 mol) for T -> 0 (Debye temperature 739 K, they fit
750 K): phonondb gives 726 K and NCrystal 4.4.6 623 K. The measured C/T^3
peaks at 1.85e-4 J/(K^4 mol) near 40 K, phonondb at 2.11e-4 and NCrystal
4.4.6 at 2.44e-4 (36 K). At 298 K, the Cv of phonondb is 351.4 J/(K mol)
and that of NCrystal 4.4.6 354.0, against the Cp of Sagi and Hayun 2016,
348.9(6.5) (+0.7% and +1.5%, both within the uncertainty). Both sets of
curves are too soft below about 20 meV, as their Cv is above the measured
C. phonondb is better by 7 to 60 points below 70 K, far beyond the
digitisation uncertainty. Its curves are proposed in
`output/Y3Al5O12_sg230_YAG.ncmat`. `results/` keeps those of NCrystal
4.4.6, with a header note that they are too soft (65% at 11 K, 52% at 20
K, 30% at 41 K and 17% at 67 K above the measured C).

![Heat capacity](results/plots/heatcapacity.svg)

Measured points scatter too much below 6 K to judge phonondb there. From 70
to 298 K only the DSC fit of Sato and Taira 2021 (129 to 573 K, within 3%)
was found, not yet read, and the two sets of curves differ by only 2 to 3%
at 129 to 160 K. Konings et al. 1998 (5 to 420 K) has no open copy.
The entropy is not compared, as the measurements read stop at 67 K.

## Validation

No measured cross sections (EXFOR). The file of NCrystal 4.4.6, that of
`results/` and the proposed one at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: a plot of the
heat capacity against Nikitov et al. 2024 (read off their figures, 3 to
67 K) and Sagi and Hayun 2016 (298 and 300 K, up to 310 K, where Cp - Cv
starts to exceed the difference between the curves), plots of the msd
(Ueq per element, Al averaged over its sites by multiplicity) and of the
uij of Y, Al (16a and 24d) and O (diagonal and off-diagonal components
apart, to keep each plot readable) against the two refinements of
Dobrzycki et al. 2004 (COD 4312142 and 4312143, 293K), and of the phonon
spectra, and the summary of `results/summary.md`. Al on 24d of COD
4312142 (Ueq 0.0011(3)) is below the zero-point motion of Al in both phonon
spectra (0.0018 Aa^2), so it is left out, and with it the Ueq of Al of
that refinement. The uij of O are given at the image (0.2818, 0.1002,
0.1989) of the site of the data file nearest to the position of the
refinements. No entropy plot, as the measured heat capacity stops at 67 K
and resumes at 298 K. The digitised points of Nikitov et al. 2024 are
shown because they are the only measurement below room temperature found
and the proposal rests on them. The comment of the plot says that they
were read off figures, with their uncertainty.

## Open issues

- VDOS (decision for the maintainer, in `open.json`): the curves of
  phonondb mp-3050 are proposed, but they are also too soft (8 to 16%
  above the measured heat capacity from 6 to 70 K). The measured values
  were read off figures (Nikitov et al. 2024): a table of the
  low-temperature heat capacity of YAG (Konings et al. 1998, not open
  access) would check them, but is not needed for the decision, as the
  differences are 7 to 60 points.
- Sato and Taira 2021 (DSC, 129 to 573 K) and Sato et al. 2025 (160 to
  500 K) are open access but not yet read: whether they give tables of
  Cp or thermal expansion, and their uncertainties, is open.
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
