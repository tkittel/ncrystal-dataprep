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

The heat capacity and entropy adopted by Alcock et al. 1993 below 298.15K
(Table 5-8) test the VDOS from 5K (below). The measurements below 20K
disagree by 18 to 26%, and the curve lies between them, so the file stays
as it is.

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

- COD 9008484, 9012726 (CC0), mp-76 (CC BY 4.0).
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
  (originals not read): the smoothed Cp of Boerio and Westrum 1978 (Table
  5-13) and of Khriplovich and Paukov 1976 (Table 5-11), and S(298.15K) =
  55.702(33) J/(K mol) of Boerio and Westrum.
- U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. Oehlinger,
  Phys. Rev. B 30 (1984) 3502, https://doi.org/10.1103/PhysRevB.30.3502.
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

Against the values adopted by Alcock et al. 1993 (Table 5-8), less gamma
T. The table joins fits to different studies: Cp jumps by 17% at 5K (T^3
law of Roberts 1957 below), 0.6% at 20 and 30K, 0.3% at 100K. Cv of the
file against Cp - gamma T (mean over the rows, range in brackets), and
against the smoothed values of the other two studies (quoted by Alcock et
al.):

| Data | T [K] | Sr_sg225.ncmat (NCrystal 4.4.6) |
| --- | --- | --- |
| Alcock et al., fit to Roberts 1957 | 5 to 20 | +25% (+19 to +37%) |
| Alcock et al., joining fit | 20 to 30 | +11% (+6 to +16%) |
| Alcock et al., fit to Boerio and Westrum 1978 | 30 to 100 | -1.1% (-1.6 to -0.4%) |
| Alcock et al., fit to Boerio and Westrum 1978 | 100 to 298.15 | -2.7% (-4.1 to -1.5%) |
| Boerio and Westrum 1978, smoothed | 10, 15, 20, 50, 100 | -5.2, -2.1, -1.8, -1.2, -1.3% |
| Khriplovich and Paukov 1976, smoothed | 10, 20, 50, 100 | +18.5, +8.4, +3.6, -0.7% |

Entropy S/(S - gamma T) - 1, and the change of the phonon energies it
implies (positive: the measured energies are higher):

| T [K] | 20 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- |
| S, Alcock et al. | +20.3% | +3.6% | +1.0% | -0.2% | -0.7% |
| phonon energies | +1.4% | +1.8% | +1.1% | -0.3% | -1.6% |

At 298.15K against Boerio and Westrum (55.702(33) J/(K mol), as
NIST-JANAF): S -2.0%, phonon energies -4.4%. The uncertainty of 0.3
J/(K mol) that Alcock et al. give for their S(298.15K) (1.2% in the
phonon energies) reflects this dispute, which lies below 30K.

Debye temperature at 0K: 132.6K for the E^2 fill of the file, 147.0(12)K
from Roberts 1957 (2.4 to 4.3K, impure sample, much scatter according to
Alcock et al.). No other measurement below 5K.

![Heat capacity and entropy against Alcock et al. 1993](results/plots/calorimetry.svg)

What it means:

- Cp - Cv is not removed (no measured expansion and bulk modulus in the
  folder). It is negligible below 30K, where the differences are largest,
  and only lowers the measured Cv, so a Cv above it stays an error.
- Below 20K the three studies disagree: at 10 to 20K Boerio and Westrum
  (purer sample, 5% precision at 10K, 0.1% at 25K) are 18 to 26% above
  Roberts, Khriplovich and Paukov close to Roberts at 10K and 7% above at
  20K. Alcock et al. adopt Roberts: a purer sample should give lower
  values, not higher, so they suspect the method of Boerio and Westrum at
  the lowest temperatures (pp. 55-56). The file is 16 to 37% above
  Roberts and 2 to 5% below Boerio and Westrum. So the low energy part
  (E^2 fill and the curve up to about 5 meV) is too soft only if Roberts
  is right, and the Debye temperature of 147K at 0K rests on one impure
  sample.
- From 30 to 100K, where all fits follow Boerio and Westrum, Cv is 0.4 to
  1.6% below: phonons slightly too stiff there. The entropy at 50 and
  100K (+3.6 and +1.0%) carries the values below 30K, so it follows the
  choice of Roberts. Above 200K the entropy shows the file too stiff,
  like Cv.
- Room temperature, where the file is used: the entropy implies phonon
  energies 1.6% (Alcock et al.) to 4.4% (Boerio and Westrum) lower than
  those of the file, and Cv is below Cp, as it must be. A fill with the
  147K of Roberts would lower the msd at 293.15K by 9% (triage) and make
  the file stiffer still, against both evaluations of the entropy.

Against NIST-JANAF (100 to 800K, gamma T removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 100 | 200 | 298.15 | 500 | 800 |
| --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | -1.3% | -2.6% | -4.0% | -7.8% | -14.2% |
| phonon energies from entropy | -1.7% | -3.0% | -4.3% | -7.4% | -13.1% |

NIST-JANAF leaves out Roberts 1957 (Alcock et al., p. 57) and agrees with
Boerio and Westrum (S(298.15K) 55.69 J/(K mol)), so its entropy implies
the larger softening.

## Validation

On the validation page (`results/datalib/`): Cp and entropy of Alcock et
al. 1993 (Table 5-8, 5 to 298.15K) and of NIST-JANAF Sr-002 (100 to 820K),
evaluations shown as calculated, with gamma, and the VDOS (no measured
spectrum). The heat capacity plot ends at 300K (Cp - Cv and anharmonicity
above), its comment gives the numbers of Boerio and Westrum 1978.

Missing: the measured heat capacities of Boerio and Westrum 1978 (Table
5-12 of Alcock et al., 6 to 346K, the purer sample, not yet transcribed)
and the smoothed values of Roberts 1957 from 1.5 to 5K (Table 5-10), the
elastic constants of Buchenau et al. 1984 (would test the low energy
part), measured displacements of fcc Sr (none found), total cross
sections of Sr below 1 eV (none in EXFOR).

## Open issues

- The low energy part of the VDOS (E^2 fill below 4.2 meV) is too soft
  against Roberts 1957 (Cv 16 to 37% high at 5 to 20K, Debye temperature
  at 0K 133K against 147K), but not against Boerio and Westrum 1978 (2 to
  5% low at 10 to 20K). The entropy at room temperature asks for softer,
  not stiffer, phonons. No other VDOS candidate is in the folder (question
  in `open.json`). The elastic constants of Buchenau et al. would settle
  the long-wave part.
