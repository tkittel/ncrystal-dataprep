# Ca_sg225

## Summary

- **Cell corrected** to room temperature: a=5.5884 Aa (Bernstein and
  Smith 1959, 26C, COD 9011033, also the 298K value adopted by Alcock et
  al. 1993) instead of 5.576 Aa (Wyckoff 1963, COD 9008464, no
  temperature). Volume +0.67%, density from 1.5355 to 1.5253 g/cm3, Bragg
  edges 0.22% longer in wavelength ((111) from 6.4386 to 6.4529 Aa).
- Header rewritten in the style of docs/ncmat_style.md: name with phase
  and space group, phase range (0 to 716K), cell source with its
  temperature, compatible entries, VDOS reference with DOI and a summary
  of its validation, note that the site is isotropic (no uij).
- VDOS curve unchanged (Stassis et al. 1983, from phonons measured at
  295K, msd at 293.15K 0.02542 Aa^2). The curve of the paper starts at 0,
  that of the file at 7.3 meV: the E^2 extension below has too many low
  energy modes and accounts for most of the 6% by which the msd is too
  high. The header says so.
- **Proposed** (`output/Ca_sg225.ncmat`, not applied, the validation page
  is written for it): the VDOS calculated from the force constants of
  Stassis et al. (Table II), msd at 293.15K 0.0240 Aa^2 (-5.7%, Bragg
  intensities +5.9% at d=1 Aa and +1.4% at 2 Aa, total cross section
  within 0.4%). The force constants reproduce the 66 phonons measured on
  a single crystal (Table I of the same paper) within 0.069 THz rms (chi^2
  per point 1.15 with the printed errors, a fit to these data). From 20
  to 500K the measured entropies imply phonon energies within 4.6% of
  those of the proposed curve (+1.9% at 298.15K). At 298.15K Cp - Cv
  (0.64 J/(K mol), from the measured expansion and the bulk modulus 18.3
  GPa quoted by Heiroth et al. 1986) accounts for most of the 3.2% by
  which Cp - gamma T exceeds the harmonic Cv of all curves.
- No candidate meets every check: all curves from room temperature
  phonons give a harmonic Cv above the measured Cp below 100K (proposed
  +11% at 20K, as the phonons stiffen on cooling), and mp-45, the only
  one below it, puts the phonon energies 2.4% too high at 298.15K. The
  force constants of Heiroth et al. 1986 at 293K
  (`output/Ca_sg225_heiroth_fc.ncmat`, extra data file of the validation
  page) give the same msd within 0.3% and do better in c' (3.4 GPa,
  measured by them, against 4.79 GPa), in the entropy at 298.15K (-0.1%
  against +1.9%) and in Cv from 20 to 100K (+5.7% against +11.1% at
  20K). They do worse against the single crystal phonons: 0.197 THz rms
  (chi^2 12.5), L at X 5.04 THz (Stassis et al. 4.63, measured 4.52(8)),
  Lambda at W 3.47 THz (3.02, measured 2.89(9)).

## Review of the existing file

The file cites AMCSD 0011141, the same as COD 9008464 (Wyckoff, Crystal
Structures vol. 1, 1963), a=5.576 Aa without a temperature. The book was
not checked, so the origin of the value is unknown. Other values:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9008464 (Wyckoff 1963), old file | not given | 5.576 |
| COD 9011033 (Bernstein and Smith 1959, Acta Cryst. 12, 419) | 26C | 5.5884 |
| Pearson's Handbook (Villars and Calvert 1985), adopted in Alcock et al. 1993 (Table 1-1) | 298K | 5.5884 |
| COD 9012731 (Schottmiller et al. 1958, J. Phys. Chem. 62, 1446) | 25C | 5.601 |
| mp-45 (Materials Project, PBE) | | 5.577 |
| Materials Project phonons of mp-45 (relaxed cell) | | 5.457 |

Bernstein and Smith (a study of the thermal expansion of fcc and bcc Ca,
with the DOI of the COD entry checked against Crossref) is used: it is a
COD entry with a DOI and a stated temperature, and it is the value
adopted by the handbook and the review. Schottmiller et al. used Ca with
0.2% metallic impurities and reported a hcp phase, which Peterson and
Fattore (1961) showed to be a solid solution of hydrogen in Ca (Alcock et
al. 1993, section 4.4.1), so their cell is less reliable. The new
density, 1.5253 g/cm3, is 0.7% below the old one.

Header: the file had no phase range, no space group in the title, and an
AMCSD number instead of the COD entry with its address. Calcium is fcc
(alpha-Ca) from 0 to 716K, then bcc (beta-Ca) up to the melting point at
1115K (Alcock et al. 1993, Tables 4-5 and 4-7, from the best studies of
pure Ca). The VDOS reference had a DOI without address.

## Sources

- COD 9011033, 9008464, 9012731 (CC0), mp-45 (CC BY 4.0). B. T.
  Bernstein and J. F. Smith, Acta Cryst. 12 (1959) 419,
  https://doi.org/10.1107/S0365110X59001268 (COD 9011033): also the
  linear expansion of fcc Ca, 22.3(2)e-6 per K from 26 to 164-371C (Table
  1, mean of five reflections, typed into `scripts/plots.py`), for Cp -
  Cv.
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1,
  https://doi.org/10.1063/1.555935 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555935.pdf): lattice parameters
  (Table 1-1), adopted Cp and entropy of Ca from 5 to 716K (Tables 4-9
  and 4-10, p. 47, `input/alcock1993_tables4-9_4-10.csv`, checked against
  the page image), electronic heat capacity gamma=1.99 mJ/(K^2 mol) (section 4.7),
  transition and melting temperatures, and the history of the hcp phase.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X (free copy at
  https://rengroup.lbl.gov/page5/assets/1996-ACTA-A2.pdf): Table 1,
  Debye-Waller factors B of fcc and bcc Ca from 85 to 280K, calculated
  from phonon densities of states based on measurements (compiled by Sears
  and Shelley 1991). Values for fcc Ca in `input/peng1996_table1.csv`
  (p. 458, checked against the page image).
- C. Stassis, J. Zaretsky, D. K. Misemer, H. L. Skriver, B. N. Harmon and
  R. M. Nicklow, Phys. Rev. B 27 (1983) 3303,
  https://doi.org/10.1103/PhysRevB.27.3303: phonon frequencies of a
  single crystal measured at room temperature (295K in Figs. 1 and 3),
  66 points with errors (Table I, p. 3305,
  `input/stassis1983_table1.csv`), force constants of an eight-neighbour
  Born-von Karman fit to them and its elastic constants (Table II, p.
  3306, `input/stassis1983_table2.csv`), both transcribed and checked
  against the page images, and the VDOS calculated from the force
  constants (Fig. 3, starting at 0, figure only). The first constraint of
  Table II is printed 8(5ZZ)=9(5YY)-5YX: it is 5XX, which the printed
  values obey. The caption of Fig. 4 (effective Debye temperature against
  T) refers to the phonon density of states "plotted in Fig. 4": it is
  Fig. 3, as the text says. The paper gives no lattice parameter: the printed elastic
  constants follow from the force constants with a=5.581 Aa (they are
  0.14% above those at a=5.5884 Aa). Debye temperature at 0K of their
  VDOS 216.35K (p. 3307).
- M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, Phys. Rev. B 34
  (1986) 6681, https://doi.org/10.1103/PhysRevB.34.6681: phonons of
  polycrystalline fcc Ca measured at 100, 293, 680 and 705K, force
  constants of three-neighbour Born-von Karman fits, with the elastic
  constants as constraints (Table II, p. 6683,
  `input/heiroth1986_table2.csv`, checked against the page image), elastic
  constants (Table I, p. 6682, c'=3.4(3) GPa at 300K from data down to
  0.2 THz, against 4.79 GPa of Stassis et al., and in note b the bulk
  modulus B0 = 18.3 GPa of their ref. 13, used here for Cp - Cv).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: Table 1, the coefficients
  of their Debye-Waller factor model for fcc Ca (nu_m 4.71 THz, T_m 226K,
  f_-2 3.568, f_2 0.539), fitted to the VDOS of Stassis et al. (their
  ref. k).
- NIST-JANAF table Ca-002 (alpha-Ca), Cp.
- Materials Project phonons of mp-45 (DFT with VASP and pheasy, at its
  own relaxed cell a=5.457 Aa, 2.3% below the measured one): phonon DOS,
  fetched with `mp-api`.
- EXFOR 30467002: A. Abdel-Kawi et al., Atomkernenergie 20 (1972) 149,
  total cross sections of Ca metal (5 cm diameter, 7.75 and 10.85 g/cm2,
  in 1 mm Al containers, purity and temperature not given) from 2 to 790
  meV.
- EXFOR 23531002: L. A. Rodriguez Palomino et al., Nucl. Instrum. Methods
  A 927 (2019) 443, https://doi.org/10.1016/j.nima.2019.02.072: total
  cross section of Ca from 0.06 to 94 eV, derived from measurements on
  CaCO3 with water. NCrystal took its scattering length of Ca from this
  work until NCrystal restored 4.70 fm in December 2026 (see
  [proposals/element_data/Ca.md](../../proposals/element_data/Ca.md)).
- EXFOR searches (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'20-CA-(0|40|NAT)?\('` with `--emax 1` (6 subentries: the two above, a
  derived 25 meV value, a Maxwellian average of Dunning et al. 1935 on CaO,
  and Schwartz 1969 and Foster 1971, MeV measurements without data in
  the JSON version),
  `'20-CA-' --process '' --emax 1` (97: scattering lengths, absorption,
  resonances, single points, concrete spectra) and
  `'CALCIUM' --process '' --emax 1` (39, nothing more). Abdel-Kawi et al.
  is the only measurement on Ca metal in the thermal range.
- Phonons: phonondb has no entry for Ca (searched in the NIMS Materials
  Data Repository collection by title and Materials Project ID, e.g. "for
  Ca /" and "materials id 45": no Ca entries, while a test search finds
  the elemental entry of Tl, mp-39). The Materials Project has phonons of
  mp-45 (used above).

## Structure

fcc (Fm-3m), Ca at (0,0,0), a=5.5884 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve of the file is that of Stassis et al. 1983 (Fig. 3 there),
calculated from their Born-von Karman fit to the phonons measured at
295K. The figure starts at 0, while the curve in the file runs from 7.3
to 19.4 meV and NCrystal extends it as E^2 below.

The force constants of Stassis et al. (Table II) were used to calculate
the VDOS again (`ncdataprep.bvk`: 64^3 q points with a 4 times finer mesh
near q=0, finer again at the lowest energies, histogram). They reproduce the measured phonons at X (3.64 and
4.63 THz against 3.63(6) and 4.52(8)) and give a mean phonon energy of
13.61 meV (file 13.59) and a cut-off at 19.2 meV. Below 7.3 meV they give
fewer modes than the E^2 extension (6.5% against 6.8%, Debye temperature
226K at 3 meV against 207K), from the soft but dispersive T1[xx0]
branch. Replacing their part below 7.3 meV by the E^2 extension (through
their value at 7.3 meV, renormalised) gives 0.0251 Aa^2: the extension
accounts for about 80% of the difference in msd (0.00115 of 0.00146
Aa^2), the rest comes from the curve of the figure above 7.3 meV.

The three-neighbour force constants of Heiroth et al. 1986 at 293K give
the same msd within 0.3%, but a mean energy 2% higher (X point L 5.04
THz, above the single crystal data). Their 705K set shows the softening:
mean energy 3.3% lower, msd at 705K 0.0684 Aa^2.

Phonon dispersion: the branches of both sets of force constants against
the 66 phonons of Table I of Stassis et al. (single crystal, 295K), with
the polarisation of each branch checked as an eigenvector of the
dynamical matrix (along [0xi1], Lambda and Pi are the lower and upper of
the two branches mixing [010] and [001], matched by the energies):

![Dispersion](results/plots/dispersion.svg)

| Branch (points) | Stassis et al. rms [THz] | chi^2 | Heiroth et al. 293K rms [THz] | chi^2 |
| --- | --- | --- | --- | --- |
| [00xi] L (9) | 0.086 (2.4%) | 1.5 | 0.296 (7.6%) | 15.5 |
| [00xi] T (10) | 0.054 (3.5%) | 1.2 | 0.081 (3.6%) | 3.5 |
| [xixixi] L (7) | 0.055 (1.5%) | 0.3 | 0.107 (3.1%) | 2.0 |
| [xixixi] T (4) | 0.026 (1.6%) | 0.3 | 0.033 (1.5%) | 0.3 |
| [xixi0] L (10) | 0.042 (1.8%) | 1.1 | 0.108 (3.7%) | 6.5 |
| [xixi0] T2 (8) | 0.071 (2.6%) | 1.6 | 0.205 (4.9%) | 31.2 |
| [xixi0] T1 (9) | 0.110 (3.9%) | 1.8 | 0.221 (9.5%) | 15.3 |
| [0xi1] Lambda (5) | 0.072 (2.3%) | 0.9 | 0.342 (11.4%) | 22.1 |
| [0xi1] Pi (4) | 0.043 (1.0%) | 0.6 | 0.182 (4.0%) | 17.8 |
| all (66) | 0.069 (2.6%), mean +0.4% | 1.15 | 0.197 (6.2%), mean +2.1% | 12.5 |

chi^2 is per point, with the printed errors. The force constants of
Stassis et al. are a fit to these data, so their agreement only shows
that the VDOS calculated here rests on a model that matches them, with
the largest misfit on the anomalous T1[xixi0] branch (3.30(8) THz
measured at 0.9 against 3.55). Those of Heiroth et al. come from spectra
of a polycrystal and are independent of these data: L[00xi] too low at
mid zone (2.80 against 3.17(8) THz at 0.4) and too high near X (5.04
against 4.52(8) THz), T1[xixi0] too high from 0.3 on (1.29 against
1.15(4) THz), and Lambda too high at W (3.47 against 2.89(9) THz).
Their 100 and 705K sets give 0.260 and 0.214 THz rms. The old curve (a
figure) and mp-45 (DOS only) have no force constants to test.

Elastic limit: the elastic constants of the force constants (from the
Christoffel matrix at small q, at a=5.5884 Aa) against those printed in
Table II, and the Debye temperature at 0K of their sound velocities:

| Source | c11 [GPa] | c12 [GPa] | c44 [GPa] | c' [GPa] | theta(elastic) [K] |
| --- | --- | --- | --- | --- | --- |
| Stassis et al. Table II, printed | 27.801 | 18.225 | 16.304 | 4.788 | 235.5 |
| Stassis et al. force constants | 27.766 | 18.200 | 16.281 | 4.783 | 235.4 |
| Heiroth et al. 293K force constants | 24.973 | 18.155 | 13.997 | 3.409 | 210.1 |
| Heiroth et al. 705K force constants | 25.417 | 20.947 | 10.160 | 2.235 | 177.4 |

The printed constants are 0.14% above those of the force constants at
a=5.5884 Aa, the same for all three, as with a=5.581 Aa (the paper
states no lattice parameter). Sound velocities (printed constants): 3269 and
4269 m/s along [100], 1772 (T1), 3269 and 5077 m/s along [110].

Debye temperature at 0K of each curve: from the E^2 law through the
first point of the curve (as NCrystal extends it below), from Cv/T^3 at
1K of the whole curve, and from the elastic limit above:

| Curve | first point [meV] | from E^2 start [K] | from Cv/T^3 at 1K [K] | elastic limit [K] |
| --- | --- | --- | --- | --- |
| old (file) | 7.291 | 207.1 | 207.1 | |
| proposed (Stassis et al.) | 0.144 | 234.7 | 235.4 | 235.4 |
| Heiroth et al. 293K | 0.156 | 210.3 | 210.7 | 210.1 |

The first five points of the curves from force constants are within 1%
of the E^2 trend of the elastic limit, and their Debye temperatures from
the E^2 start within 0.3% of it (the first point is the value of E^2 at
the centre of its bin). Stassis et al. give 216.35K for
their VDOS (p. 3307), below the elastic limit of their own constants,
without saying how it was obtained. Calorimetry: 249.5K from Cp - gamma T of Alcock et al. 1993 at
5K, 219 to 250K from the measurements quoted by Stassis et al.

Debye temperatures from Cv of the curves (the temperature at which the
Debye model has the same Cv): proposed 215.4, 206.6, 206.2, 208.0, 211.2
and 212.0K at 10, 20, 25, 40, 100 and 300K, with a minimum near 25K. The
effective Debye temperature that Stassis et al. calculated from their
VDOS (Fig. 4) has the same shape, a minimum near 20K and a nearly flat
part towards room temperature, which supports the curve calculated here.
The curve of the file gives 206.6, 203.6, 204.1, 207.2, 211.1 and 212.1K
and stays near 207K down to 0K, that of Heiroth et al. 214.7, 210.3,
210.1, 212.2, 215.8 and 216.7K.

Curves compared (old, proposed, candidates, and the Materials Project
phonons of mp-45, calculated for a cell 2.3% smaller):

![VDOS](results/plots/vdos.svg)

| Curve | mean energy [meV] | msd 293.15K [Aa^2] |
| --- | --- | --- |
| old (file, E^2 below 7.3 meV) | 13.59 | 0.02542 |
| proposed (Stassis et al. force constants) | 13.61 | 0.02396 |
| Heiroth et al. 293K | 13.90 | 0.02401 |
| Heiroth et al. 705K | 13.43 | 0.02876 |
| mp-45 (DFT) | 14.17 | 0.02132 |

Thermodynamics, as for K_sg229: Cv of the curves against Cp minus the
electronic part gamma T of Alcock et al. 1993 (open points: also minus Cp
- Cv from 298.15K), and the change of the phonon energies implied by the
measured entropy less gamma T (`compare.softening`: the factor 1 + f by
which all phonon energies of a curve must be scaled for its harmonic
entropy to equal the measured one):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 20 | 50 | 100 | 200 | 298.15 | 400 | 500 | 600 | 716 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, old | +15.9% | +7.1% | +0.2% | -1.8% | -3.2% | -6.5% | -10.9% | -15.4% | -20.6% |
| Cv/(Cp-gamma T)-1, proposed | +11.1% | +6.8% | +0.2% | -1.8% | -3.2% | -6.5% | -10.9% | -15.4% | -20.6% |
| energies from entropy, old | +5.5% | +4.6% | +4.7% | +3.5% | +2.4% | +0.9% | -1.2% | -3.9% | -7.6% |
| energies from entropy, proposed | +2.6% | +3.6% | +4.1% | +3.0% | +1.9% | +0.4% | -1.7% | -4.4% | -8.0% |
| energies from entropy, Heiroth 293K | +1.8% | +1.7% | +2.1% | +0.9% | -0.1% | -1.6% | -3.7% | -6.3% | -9.8% |

Below 20K the entropy is small and the shifts scatter (proposed +8.7% at
5K, -7.9% at 10K).

Cp - Cv = T V beta^2 K with beta = 3 alpha from the expansion of Bernstein
and Smith 1959 (measured from 299 to 644K) and K = 18.3 GPa, the bulk
modulus B0 quoted by Heiroth et al. 1986 (Table I, note b, taken for the
isothermal one): 0.64, 1.08 and 1.39 J/(K mol) at 298.15, 500 and 644K
(1.54 at 716K, extrapolated). The Born-von Karman fit of Stassis et al.
gives K = (c11 + 2 c12)/3 = 21.4 GPa (0.75 J/(K mol) at 298.15K), but
c12 is poorly constrained by the phonons. Below 298.15K it is not
subtracted (the expansion was not measured there).
Mean Cv/(Cp - gamma T - (Cp - Cv)) - 1 per range of the rows of Alcock et
al.:

| Curve | 5-20K | 20-50K | 50-100K | 100-200K | 200-298K | 298-500K | 500-716K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| old (file) | +41.5% | +10.1% | +4.2% | -0.6% | -2.3% | -1.6% | -12.8% |
| proposed (Stassis et al.) | +20.1% | +8.1% | +4.1% | -0.6% | -2.3% | -1.6% | -12.8% |
| Heiroth et al. 293K | +28.1% | +3.8% | +2.3% | -1.2% | -2.5% | -1.7% | -12.8% |
| Heiroth et al. 705K | +85.2% | +17.2% | +5.2% | -0.5% | -2.3% | -1.6% | -12.8% |
| mp-45 (DFT) | +4.2% | -2.0% | +0.6% | -1.6% | -2.6% | -1.8% | -12.8% |

At 298.15K the ratio is -0.6 to -0.9% for all curves: Cp - Cv accounts
for most of the 3.2% by which Cp - gamma T exceeds the harmonic Cv (with
K = 21.4 GPa it would account for all but 0.2 to 0.4%). From 400K the
deficit grows (proposed curve: -3.4%, -7.3% and -16.5% at 400, 500 and
716K), the anharmonic softening also seen in the entropy. Below 100K the
heat capacity ranks the curves by their low energy modes: mp-45
(calculated for a cell 2.3% smaller) is closest, but the entropy puts
its phonon energies 2.4% too high at 298.15K (1.3% at 200K), and it has
no force constants to test against the dispersion.

At 298K the measured entropy implies phonon energies 1.9% above those of
the proposed curve, about 1.6 times the uncertainty of the adopted
entropy (42.54 +- 0.3 J/(K mol), 1.2% in energies). The reviews differ
more than that: NIST-JANAF (1985) has 41.59, Robie (1985) 42.91 J/(K
mol). The 293K set of Heiroth et al. matches it (-0.1%). Below 50K all
curves give too much heat capacity (the old one most, +26% at 10K against
+11% for the proposed): room temperature phonons do not apply at low
temperatures (calorimetric Debye temperature at 0K about 250K). Above
500K the phonons soften (anharmonicity and thermal expansion), by about
8% at 716K.

msd: the curves, the proposed curve with its energies scaled to match
the entropy at each temperature, the model of Sears and Shelley 1991 and
the B factors of Peng et al. 1996:

![msd](results/plots/msd.svg)

| T [K] | 85 | 140 | 210 | 280 |
| --- | --- | --- | --- | --- |
| msd file [Aa^2] | 0.00839 | 0.01268 | 0.01844 | 0.02431 |
| msd proposed [Aa^2] | 0.00797 | | | 0.02291 |
| Sears and Shelley [Aa^2] | 0.00830 | 0.01254 | 0.01823 | 0.02403 |
| Peng et al. [Aa^2] | 0.00735 | 0.01211 | 0.01815 | 0.02417 |

Neither is a measurement: both come from the published VDOS of Stassis
et al. (Sears and Shelley, ref. k), so their agreement with the file
(which is 0.6 and 1.2% above them at 280K) is no independent check.
Their f_-2=3.568 (with nu_m 4.71 THz) is close to that of the file
curve (3.597) and above that of the force constants (3.400), so they
used the figure with a low energy part like the E^2 extension. The values of Peng et al. are proportional
to T (B/T constant within 0.2% from 85 to 280K): they leave out the zero
point motion. With its energies scaled to the entropy, the msd of the
proposed curve is 3.5% lower at 298K, 3.6% higher at 500K and 18% higher
at 716K (0.0683 Aa^2, about the same as the 705K force constants at 705K,
0.0684 Aa^2).

Effect on cross sections of the proposed curve against the curve of the
file (msd 5.7% lower at 293.15K): Bragg intensities (Debye-Waller factor)
+5.9% at d=1 Aa and +1.4% at d=2 Aa at 293.15K (+1.5% and +0.4% at 77K,
+12.5% and +3.0% at 600K), total cross section from 0.3 to 10 Aa within
-0.38 to +0.28% at 293.15K.

The curve is kept in the delivered file. The proposed curve is the same
measurement without the E^2 extension. Decision for the maintainer:
apply the proposal, or the 293K set of Heiroth et al. (the trade-off in
the Summary), or keep the curve of the file.

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (Ca-002, up to the transition
at 716K): +3.4%, -3.8%, -6.2%, -13.2% and -24.1% at 100, 200, 298.15, 500
and 716K. Cp-Cv, the electronic part (gamma T = 0.6 J/(K mol) at 298K)
and the softening above explain the deviations at higher temperatures:

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections against EXFOR (new file at 293.15K):

![EXFOR](results/plots/xs_exfor.svg)

- Abdel-Kawi et al. 1972 (Ca metal): the Bragg edges are at the right
  energies, and the data are above the file: data/model 1.59 below 16 meV
  (mean of 86 points, with large scatter), 1.38 from 16 to 100 meV and
  1.24 from 0.1 to 1 eV (scatter 0.022). The element data investigation
  fits these data with b = 4.70 fm plus 2.7 at.% hydrogen in the sample,
  which is not described
  ([proposals/element_data/Ca.md](../../proposals/element_data/Ca.md)).
- Rodriguez Palomino et al. 2019: data/model 1.44 (scatter 0.031) from
  0.1 to 1 eV. Their value of b (5.83 fm) disagrees with all direct
  measurements (4.6 to 4.9 fm), see the same report.

Old and new file at 77, 293.15 and 600K: the Bragg edges move by 0.22%,
the rest only through the density per atom:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed `output/Ca_sg225.ncmat` as the data
file: plots of the total cross sections against the two EXFOR data sets
(with a comment on both), of the heat capacity (to the temperature where
Cp - Cv exceeds the differences between the candidates, 160K) and
entropy (to 716K) against the adopted values of Alcock et al. 1993 less
gamma T (the comment gives Cp - Cv at 298.15K), with NIST-JANAF Ca-002 on
request, of the phonon spectrum (no measured one exists), and of the
phonon dispersion (Table I of Stassis et al. 1983, with the branches of
their force constants and, on request, those of Heiroth et al. 1986 at
293K, each tied to its data file), with the curve from the force
constants of Heiroth et al. (`output/Ca_sg225_heiroth_fc.ncmat`) as an
extra data file, and the summary of `results/summary.md`. Not shown: the B factors of Peng et al. 1996
(calculated from the same spectrum, without zero-point motion).

## Open issues

- Proposal: VDOS from the force constants of Stassis et al. 1983 instead
  of the curve from 7.3 meV with its E^2 extension (msd at 293K -5.7%).
  No candidate meets every check (Cv above the measured Cp below 100K).
  The force constants match the 66 phonons of Table I within 0.069 THz
  rms (a fit to them), those of Heiroth et al. 1986 (the other candidate
  with the same msd) within 0.197 THz, while the latter do better in c',
  the entropy at 298.15K and Cv from 20 to 100K (numbers in the
  Summary).
- Above 500K the curve is too stiff (8% at 716K, msd 18% too low). As for
  K and Rb, a decision for the maintainer: keep (done, with a note in the
  header) or scale to the entropy at a chosen temperature.
