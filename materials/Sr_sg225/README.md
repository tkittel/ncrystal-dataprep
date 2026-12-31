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
  transition at 820(3)K, a at 298K.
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
Aa^2 at 293.15K. Against NIST-JANAF (gamma T removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 100 | 200 | 298.15 | 500 | 800 |
| --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | -1.3% | -2.6% | -4.0% | -7.8% | -14.2% |
| phonon energies from entropy | -1.7% | -3.0% | -4.3% | -7.4% | -13.1% |

Cv is below Cp, as it must be. The entropy implies a curve 2 to 4% softer
on average from 100 to 298K. This holds only if the evaluation below
100K (not in the table) is right, and runs against the suspicion of the
triage at the lowest energies: below the grid start (4.20 meV, 13% of the
maximum of the curve) NCrystal fills the VDOS as E^2, with 5.0% of the
modes but 35% of the msd at 293.15K, and a Debye temperature of 133K at
0K against 147.0(12)K measured (Roberts 1957, via Alcock et al. 1993),
so that part is too soft at 0K. The two point in opposite directions and
are not settled in a quick fix (triage: with a 147K fill the msd would be 9% lower,
close to the 0.0259 Aa^2 of the phonons of mp-76).

## Validation

On the validation page (`results/datalib/`): Cp and entropy of NIST-JANAF
Sr-002 (100 to 820K, an evaluation, shown as calculated), with gamma, and
the VDOS (no measured spectrum).

Missing: the smoothed heat capacity of Roberts 1957 from 1.5 to 20K and
the elastic constants of Buchenau et al. 1984 (would test the low energy
part), measured displacements of fcc Sr (none found), total cross
sections of Sr below 1 eV (none in EXFOR).

## Open issues

- The part of the VDOS below 4.2 meV (E^2 fill) and the entropy point in
  opposite directions: a full pass with the elastic constants of Buchenau
  et al. and the low temperature heat capacity of Roberts 1957 would
  settle it.
