# Sr_sg225

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Sr_sg225.ncmat of NCrystal 4.4.6 (`matutils.with_header`). The
triage found no error of the physics (verdict "later"): the header is
brought up to `docs/ncmat_style.md` with the Materials Project entry.

## Summary

Changes of `results/Sr_sg225.ncmat` against Sr_sg225.ncmat of NCrystal
4.4.6:

- **Header**: title with formula, fcc, cubic and space group (was
  "Strontium."), phase range 0 to 820K (alpha to beta, NIST-JANAF Sr-002
  and Alcock et al. 1993), the structure reference in the "Structure
  converted from:" form with its COD address (AMCSD 0011161 and the
  "additional reference" COD 9008484 are the same entry, cited once), COD
  9012726 (Hirst et al. 1956, 298K) and the Materials Project entry mp-76
  as compatible, a note that the site is listed at (0,0,1/2) while the
  entry has (0,0,0), the VDOS reference with its figure and DOI address
  and how the curve was made (temperature 293K, as in the paper, was
  "295K"), notes on the heat capacity and entropy and on the part of the
  VDOS below its grid (numbers below), and that the site is isotropic.
  Lines of at most 80 characters (two had 81).
- **Data**: unchanged (cell a=6.0847 Aa, density 2.5833 g/cm3, site
  (0,0,1/2), VDOS). Cross sections and Bragg edges are those of NCrystal
  4.4.6, so no `nctest_reason`.

The heat capacities measured by Boerio and Westrum 1978 (6 to 346K) and
those Alcock et al. 1993 adopt below 298.15K (from Roberts 1957 below
20K) test the VDOS from 5K (below). The two studies disagree by 18 to 26%
at 10 to 20K. The file is below Boerio and Westrum at all temperatures
(too stiff, not too soft), and above the values based on Roberts only
below 30K, so it stays as it is.

## Review of the existing file

- Structure: COD 9008484 (Wyckoff 1963, AMCSD 0011161) has a=6.0847 Aa,
  Sr at (0,0,0). The file has the site at (0,0,1/2): the same fcc lattice
  shifted by half a lattice vector, identical cross sections. Kept, as
  the data lines of a header-only fix are not rewritten (the header says
  so). COD 9012726 (Hirst, King and Kanda 1956, X-ray at 298K, a=6.076 Aa,
  -0.14%) and mp-76 (DFT, a=6.0672 Aa, -0.29%) agree (Bragg cross sections
  0.7% and 1.3% apart on average from 0.5 to 8 Aa, from the cell alone).
  Alcock et al. 1993 (Table 1.1) give a=0.6084 nm at 298K.
- Phase range: alpha (fcc) Sr up to 820K (NIST-JANAF Sr-002, Alcock et
  al. 1993: 820(3)K), then bcc.
- VDOS: Buchenau et al. 1984 (checked against the PDF) measured
  time-of-flight spectra of polycrystals at 100 and 293K and fitted
  third-neighbour Born-von Karman models (Table II). Their DOS at 293K is
  only shown in Fig. 4: the curve of the file is that one, at 293K (the
  header said 295K). How it was taken from the figure is not recorded.

## Sources

- COD 9008484, 9012726 (CC0), mp-76 (CC BY 4.0). COD 9012726 is R. G.
  Hirst, A. J. King and F. A. Kanda, "The barium-strontium equilibrium
  system", J. Phys. Chem. 60 (1956) 302,
  https://doi.org/10.1021/j150537a011.
- NIST-JANAF table Sr-002 (alpha Sr, 100 to 820K): Cp and S.
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1,
  https://doi.org/10.1063/1.555935: electronic coefficient gamma=3.64(18)
  mJ/(K^2 mol) (from Roberts 1957), Debye temperature 147.0(12)K at 0K,
  transition at 820(3)K, a at 298K, and Table 5-8 (p. 62,
  `input/alcock1993_table5-8.csv`, checked against the page): Cp, H-H0
  and S from 5 to 298.15K of their Eqs. 5-1 to 5-5 (fits to Roberts 1957
  below 20K, to Boerio and Westrum 1978 from 30K, a joining fit in
  between). Eq. 5-5 is printed with "- 8.795e-2 T" on p. 56 and with "+"
  in Sec. 5.7: only "+" gives the table. Quoted from the same publication
  (original not read): the measured Cp of J. Boerio and E. F. Westrum
  Jr., J. Chem. Thermodyn. 10 (1978) 1,
  https://doi.org/10.1016/0021-9614(78)90142-8 (Table 5-12, 82 points
  from 6.28 to 346.42K, `input/alcock1993_table5-12.csv`), their smoothed
  Cp (Table 5-13, 5 to 350K, `input/alcock1993_table5-13.csv`), both
  checked against the page, and their S(298.15K) = 55.702(33) J/(K mol).
  Misprints in Table 5-12, kept as printed and left out of the
  comparisons: Cp 18.836 at 58.55K (5.2% below the smoothed curve, 19.836
  is 0.2% below it) and T 128.10K for Cp 24.761 (1.0% above the curve at
  128.10K, 0.04% below at 138.10K, which fits the spacing of Series V).
  The text gives 83 points, the table 82 (Series III jumps from 232.49 to
  253.01K). Also quoted: the smoothed Cp of Khriplovich and Paukov 1976
  (Table 5-11).
- U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. Oehlinger,
  Phys. Rev. B 30 (1984) 3502, https://doi.org/10.1103/PhysRevB.30.3502:
  also the elastic constants at 293K (Table I), c'=2.48(10) GPa and
  c11=15.3 GPa calculated from the known bulk modulus, bulk modulus
  c11 - 4c'/3 = 12.0 GPa, for Cp - Cv.
- Y. S. Touloukian, R. K. Kirby, R. E. Taylor and P. D. Desai, Thermal
  Expansion: Metallic Elements and Alloys, Thermophysical Properties of
  Matter 12 (IFI/Plenum, 1975): Table 50R (p. 313), provisional linear
  expansion coefficient of Sr from 5 to 293K (within 7%), for Cp - Cv.
- EXFOR: no total cross sections of Sr metal or compounds below 1 eV
  (triage search), so no total cross section plot.

## Structure

fcc (Fm-3m), a=6.0847 Aa. The site is cubic (m-3m): displacements are
isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

VDOS 4.20 to 13.12 meV (E^2 below), mean energy 8.67 meV, msd 0.02823
Aa^2 at 293.15K. The folder has no other curve. Below the grid start
(4.20 meV, 13% of the maximum of the curve) NCrystal fills the VDOS as
E^2: 5.0% of the modes, but 35% of the msd at 293.15K.

### Heat capacity and entropy below 298.15K

Two sets, less gamma T: the Cp measured by Boerio and Westrum 1978
(adiabatic calorimetry of sublimed Sr with 10 to 24 ppm H, 423 ppm Ca and
615 ppm Ba, accuracy stated as 5% at 10K, 0.1% at 25K, 0.06% from 25 to
350K), without the 7 points they excluded from their fit and the two
misprints, and the values adopted by Alcock et al. 1993 (Table 5-8): fits
to Roberts 1957 (2 wt.% metallic impurities) below 20K, a joining fit
from 20 to 30K and fits to Boerio and Westrum above. Where the fits of
Alcock et al. meet, Cp jumps by 17% at 5K (T^3 law of Roberts below),
0.6% at 20 and 30K and 0.3% at 100K.

Cv of the file against Cp - gamma T (mean over the points, range in
brackets):

| Data | T [K] | Sr_sg225.ncmat (NCrystal 4.4.6) |
| --- | --- | --- |
| Boerio and Westrum 1978, measured | 6 to 10 | -11.5% (-19.0 to -3.5%) |
| Boerio and Westrum 1978, measured | 10 to 20 | -2.7% (-7.0 to -1.1%) |
| Boerio and Westrum 1978, measured | 20 to 30 | -1.4% (-1.8 to -1.1%) |
| Boerio and Westrum 1978, measured | 30 to 100 | -1.2% (-1.6 to -0.9%) |
| Boerio and Westrum 1978, measured | 100 to 200 | -2.0% (-2.5 to -1.3%) |
| Boerio and Westrum 1978, measured | 200 to 350 | -3.4% (-4.1 to -2.3%) |
| Alcock et al., fit to Roberts 1957 | 5 to 20 | +25% (+19 to +37%) |
| Alcock et al., joining fit | 20 to 30 | +11% (+6 to +16%) |
| Khriplovich and Paukov 1976, smoothed | 10, 20, 50, 100 | +18.5, +8.4, +3.6, -0.7% |

Entropy of the file over the measured lattice entropy (S - gamma T), minus
1, and the change of the phonon energies it implies (positive: the
measured energies are higher). The entropy of Boerio and Westrum is their
smoothed Cp (Table 5-13) integrated from 5K (S(5K) from a T^3 law): 55.666
J/(K mol) at 298.15K, against the 55.702(33) they give.

| T [K] | 20 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- |
| S, Boerio and Westrum | -4.1% | -1.8% | -1.4% | -1.6% | -1.9% |
| phonon energies | -0.4% | -0.9% | -1.6% | -2.9% | -4.2% |
| S, Alcock et al. | +20.3% | +3.6% | +1.0% | -0.2% | -0.7% |
| phonon energies | +1.4% | +1.8% | +1.1% | -0.3% | -1.6% |

Alcock et al. give 0.3 J/(K mol) for their S(298.15K) of 55.00 (1.2% in
the phonon energies), which reflects the dispute below 30K.

Debye temperature at 0K: 132.6K for the E^2 fill of the file, 147.0(12)K
from Roberts 1957 (2.4 to 4.3K, impure sample, much scatter according to
Alcock et al.). No other measurement below 5K. The lowest points of
Boerio and Westrum give Debye temperatures of 123.2, 124.2 and 126.3K at
6.28, 6.82 and 7.65K (the file 132.2, 132.0 and 131.6K): not the limit at
0K, but softer than the file there.

![Heat capacity and entropy against Boerio and Westrum 1978 and Alcock et al. 1993](results/plots/calorimetry.svg)

What it means:

- Cp - Cv = T V beta^2 K (expansion of Touloukian et al. 1975, bulk
  modulus 12.0 GPa of Buchenau et al. 1984) is 0.04% of Cp - gamma T at
  25K, 0.6% at 100K and 2.1% at 293K. It is not removed in the plots.
  Removed, the file is still 0.5 to 2.0% below Boerio and Westrum from 20
  to 350K.
- Below 20K the studies disagree: at 10 to 20K Boerio and Westrum (the
  purer sample) are 18 to 26% above Roberts, Khriplovich and Paukov close
  to Roberts at 10K and 7% above at 20K. Alcock et al. adopt Roberts: a
  purer sample should give lower values, not higher, so they suspect the
  method of Boerio and Westrum at the lowest temperatures (pp. 55-56).
  Below 8K the points of Boerio and Westrum are themselves 7 to 13% above
  their smoothed curve.
- Against Boerio and Westrum the file is below the measured Cp at all
  temperatures: 3.5 to 19% at 6 to 10K, 1.1 to 7% at 10 to 20K, 0.9 to
  1.8% from 20 to 100K, and more towards room temperature, as thermal expansion and anharmonicity
  allow. Their entropy implies phonon energies 0.9 to 4.2% lower than
  those of the file from 50 to 298K. So by these measurements the curve is
  slightly too stiff everywhere, the low energy part included.
- Against Roberts the low energy part (E^2 fill and the curve up to about
  5 meV) is too soft: Cv 19 to 37% high at 5 to 20K, Debye temperature at
  0K 133K against 147K, which rests on one impure sample.
- Room temperature, where the file is used: the entropy implies phonon
  energies 1.6% (Alcock et al.) to 4.2% (Boerio and Westrum) lower than
  those of the file, and Cv is below Cp, as it must be. A fill with the
  147K of Roberts would lower the msd at 293.15K by 9% (triage) and make
  the file stiffer still, against both.

Against NIST-JANAF (100 to 800K, gamma T removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 100 | 200 | 298.15 | 500 | 800 |
| --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | -1.3% | -2.6% | -4.0% | -7.8% | -14.2% |
| phonon energies from entropy | -1.9% | -3.1% | -4.3% | -7.2% | -12.3% |

NIST-JANAF leaves out Roberts 1957 (Alcock et al., p. 57) and agrees with
Boerio and Westrum (S(298.15K) 55.69 J/(K mol)).

## Validation

On the validation page (`results/datalib/`): the heat capacity measured
by Boerio and Westrum 1978 (73 points, 6.28 to 343.42K), the values of
Alcock et al. 1993 from 5 to 30K (Table 5-8, Roberts 1957 below 20K) and
NIST-JANAF Sr-002 on request, up to 300K (Cp - Cv and anharmonicity
above). Entropy of Alcock et al. (5 to 298.15K) and NIST-JANAF (100 to
820K). Evaluations shown as calculated, all with gamma. The VDOS (no
measured spectrum).

Missing: the smoothed values of Roberts 1957 from 1.5 to 5K (Table 5-10
of Alcock et al.), the elastic constants of Buchenau et al. 1984 (would
test the low energy part), measured displacements of fcc Sr (none
found), total cross sections of Sr below 1 eV (none in EXFOR).

## Open issues

- The measurements below 20K disagree by 18 to 26%: the low energy part
  of the VDOS (E^2 fill below 4.2 meV) is too soft against Roberts 1957
  and too stiff against Boerio and Westrum 1978, the purer sample. The
  entropy at room temperature asks for softer, not stiffer, phonons. No
  other VDOS candidate for Sr has been made (question in `open.json`). The
  elastic constants of Buchenau et al. would settle the long-wave part.
