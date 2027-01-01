# Ca_sg229_Calcium-gamma

A quick fix (see `docs/process.md`): the cell, and the header.

## Summary

Changes of `results/Ca_sg229_Calcium-gamma.ncmat` against
Ca_sg229_Calcium-gamma.ncmat of NCrystal 4.4.6:

- **Cell** a=4.480(5) Aa at 740K (Bernstein and Smith, Acta Cryst. 12
  (1959) 419, COD 9011034) instead of 4.38 Aa "at 773K" (Wyckoff 1963,
  COD 9008530). That cell gave 42.01 Aa^3 per atom, less than fcc Ca at
  room temperature (43.63), which is not possible for the high
  temperature phase. Volume +7.0%, density from 1.5840 to 1.4803 g/cm3,
  so cross sections per volume 6.5% lower. Bragg edges 2.3% longer in
  wavelength ((110) from 6.1943 to 6.3357 Aa). Cross sections per atom
  change only at the edges.
- **Header**: the phase named beta-Ca (gamma-Ca in older literature),
  phase range 716 to 1115K (was "roughly 700K to 1100K") with a note to
  use the file at those temperatures, cell source with DOI, temperature
  and uncertainty, the thermal expansion measured by Bernstein and Smith
  (a 1.3% larger at 1115K), the origin of the Debye temperature stated
  correctly (Table 14 of Peng et al. 1996, not a supplement, from the
  phonons of Heiroth et al. 1986 at 726K) and its check against the
  entropies of Alcock et al. 1993, the site isotropic, four references.
  The claim that the structure is compatible with COD 9011034 and 9012732
  was false for the cell of NCrystal 4.4.6 (2.3% and 2.5% larger), and is
  true for 4.480 Aa.
- Data lines: Debye temperature unchanged (180.7036K, msd 0.0824 Aa^2 at
  740K). No uij (cubic site).

Not changed: the Debye model. A VDOS curve from the force constants of
Heiroth et al. at 726K (`output/Ca_sg229_Calcium-gamma_heiroth.ncmat`)
is shown as an extra data file on the validation page: the same msd, but
entropies 2.8 to 5.0% below the evaluated ones, where the Debye model is
within 0.4% at 716 and 800K (question in `open.json`).

## Review of the existing file

The file cites COD 9008530 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD 0011208, "Calcium-gamma", a=4.38 Aa at 773K). The bcc cells of Ca
measured near that temperature are much larger:

| Source | T | a [Aa] | volume per atom [Aa^3] |
| --- | --- | --- | --- |
| COD 9008530 (Wyckoff 1963), NCrystal 4.4.6 | 773K | 4.38 | 42.01 |
| COD 9011034 (Bernstein and Smith 1959, Acta Cryst. 12, 419) | 740K | 4.480 | 44.96 |
| Pearson's Handbook (Villars and Calvert 1985), adopted in Alcock et al. 1993 (Table 1-1) | 716K | 4.48 | 44.96 |
| COD 9012732 (Schottmiller et al. 1958, J. Phys. Chem. 62, 1446) | 888K | 4.488 | 45.20 |
| mp-21 (Materials Project, PBE, 0K) | | 4.404 | 42.71 |
| fcc Ca, COD 9011033 (Bernstein and Smith 1959) | 299K | 5.5884 | 43.63 |

A bcc cell at 773K smaller than the fcc cell at room temperature (by
3.7% in volume) is not plausible: from 299 to 740K the fcc cell expands,
and the volume of the bcc phase at the transition is close to that of
the fcc phase. The value 4.38 is probably a digit error for 4.48 (the
book was not checked, noted in UPSTREAM_ERRORS.md). Bernstein and Smith
(read) give a0(467C)=4.480(5) Aa for bcc Ca of 99.9% purity
(distilled), from back-reflection photographs, and a linear expansion
coefficient of 33.6(16)e-6/K from 467 to 603C (from the (211)
reflection). They saw the transition at about 450 to 460C. Bernstein and Smith
is used: a COD entry with a DOI and a stated temperature, in agreement
with the review. Schottmiller et al. used Ca with hydrogen (their hcp
phase was later shown to be a solution of hydrogen in Ca, Alcock et al.
1993, section 4.4.1). Their bcc cell at 888K is 0.2% larger, 0.3% less
than the expansion of Bernstein and Smith gives (4.502 Aa).

Phase: Ca is fcc (alpha) up to 716K, bcc (beta) from 716K to the melting
point at 1115K (Alcock et al. 1993, adopted from the best studies of
pure Ca). The file said "roughly 700K to 1100K". Older studies
(Schottmiller et al. 1958, and Wyckoff 1963, whose COD entry names the
phase "Calcium-gamma") had an hcp beta phase and called the bcc phase
gamma, hence the name of the file (in FILE_NAMES.md as inconsistent, not
renamed). The header gives both names.

The Debye temperature, 180.7036K, was said to be "derived from the
Debye-waller factor at 293K compiled in the supplement of Acta Cryst.,
A52, p. 456-470, 1996" (Peng et al. 1996). That paper tabulates B
factors of both fcc and bcc Ca (Table 1, 85 to 280K, and Table 14 for
bcc Ca at 75 to 295K, with B(293K)=2.5996 Aa^2: not in a supplement),
calculated from phonon densities of states compiled by Sears and Shelley
1991. Fitting a Debye model to the bcc values gives 180.8K at 280K, so
the file uses the bcc column (the fcc column gives 206.6K, close to the
206.5K of the fcc file of NCrystal 1). The header says so. Sears and
Shelley took the density of states of bcc Ca from Heiroth et al. 1986
(their Table 1, ref. l): phonons of bcc Ca measured at 726K on a
polycrystal, analysed with a Born-von Karman model.

## Sources

- COD 9011034, 9008530, 9012732 (CC0), mp-21 (CC BY 4.0). B. T.
  Bernstein and J. F. Smith, Acta Cryst. 12 (1959) 419,
  https://doi.org/10.1107/S0365110X59001268 (COD 9011034).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1,
  https://doi.org/10.1063/1.555935 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555935.pdf): lattice parameters
  (Table 1-1), adopted Cp and entropy of beta-Ca from 716 to 1115K (Table
  4-10, typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity of alpha-Ca, gamma=1.99 mJ/(K^2 mol) (section
  4.7, none is known for beta-Ca), phase transition and melting
  temperatures, history of the hcp phase.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X (free copy at
  https://rengroup.lbl.gov/page5/assets/1996-ACTA-A2.pdf): Table 1, B of
  bcc Ca from 85 to 280K, typed into `scripts/plots.py`, and Table 14
  (B(293K)=2.5996 Aa^2).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: Table 1, the coefficients
  of their Debye-Waller factor model for bcc Ca (nu_m 4.97 THz, T_m 239K,
  f_-2 5.220, f_2 0.470) and the source of its VDOS (ref. l, Heiroth et
  al. 1986).
- M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, Phys. Rev. B 34
  (1986) 6681, https://doi.org/10.1103/PhysRevB.34.6681: phonons of
  polycrystalline Ca (purified by distillation) measured by time of
  flight, bcc at 726 and 750K (transition taken as 721K). Force constants
  of three-neighbour Born-von Karman fits (Table II, typed into
  `scripts/produce.py`, checked against the page image. The bcc column
  "2xy" can only be 2yy for a (200) bond), dispersion curves and VDOS at
  726K (Figs. 4 and 6, figures only), elastic constants (Table I).
- NIST-JANAF table Ca-003 (beta-Ca), Cp and entropy from 716 to 1115K.
- EXFOR: no measurements on bcc Ca. The searches of Ca_sg225 find six
  sets of Ca total cross sections, none with a sample temperature above
  room temperature.
- Phonons: phonondb has no entry for Ca (see Ca_sg225). The phonons of
  mp-21 in the Materials Project are not of bcc Ca: they were calculated
  for a tetragonal cell (I4/mmm, 40.5 Aa^3 per atom) and have some
  imaginary modes, probably as bcc Ca is not stable in DFT at 0K. No
  tabulated VDOS of bcc Ca is available: the candidate curve is
  calculated from the force constants of Heiroth et al.

## Structure

bcc (Im-3m), Ca at (0,0,0), a=4.480 Aa. Bragg cross sections at 800K of
the structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The file keeps its Debye model (180.7K), which is from measured phonons
of bcc Ca (through Peng et al. 1996, see above). It is checked against
the evaluated entropies of beta-Ca: as S changes by -3R per unit change of
the mean ln(E) of the phonons, the entropy (without the electronic part
gamma T, with gamma of alpha-Ca) gives a Debye temperature at each
temperature, including the softening from anharmonicity and thermal
expansion:

![Debye temperatures](results/plots/debye.svg)

| T [K] | 716 | 800 | 900 | 1000 | 1100 | 1115 |
| --- | --- | --- | --- | --- | --- | --- |
| from the entropy, Alcock et al. 1993 [K] | 182.8 | 179.8 | 176.5 | 172.9 | 168.6 | 167.9 |
| from the entropy, NIST-JANAF [K] | 190.8 | 185.5 | 178.1 | 169.7 | 160.7 | 159.3 |
| msd, file [Aa^2] | 0.0798 | 0.0891 | 0.1002 | 0.1113 | 0.1224 | 0.1241 |
| msd, Debye model with the entropy of Alcock et al. [Aa^2] | 0.0780 | 0.0899 | 0.1050 | 0.1216 | 0.1407 | 0.1438 |

The two tables differ: JANAF (1985) has a Cp of beta-Ca rising to 43
J/(K mol) at the melting point (from Jauch 1946 via Kubaschewski), the
review (1993) 35 J/(K mol) (from Ditmars 1989), which it considers more
reliable. With the review, the file agrees within 1.2% from 716 to 800K
and is 7% too stiff at the melting point, where the msd would be 16%
larger. A single Debye temperature cannot follow this, and the cell is
for 740K, so the value of the file is kept.

The Debye model is a simplification: a bcc metal has low transverse
modes. The force constants of Heiroth et al. 1986 (Table II) were used to
calculate a VDOS curve (`ncdataprep.bvk`: 64^3 q points with a 4 times
finer mesh near q=0, finer again at the lowest energies, histogram). The 726K set reproduces their Fig. 4 (H
4.94, N 1.32, 2.98 and 4.80, P 3.29 THz) and gives f_-2=5.220 with nu_m
4.97 THz, as in the model of Sears and Shelley, so it is the
VDOS they used. The 750K set gives a 3% smaller msd:

![VDOS](results/plots/vdos.svg)

| Curve | mean energy [meV] | cut-off [meV] | msd 740K [Aa^2] | msd 1100K [Aa^2] |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (Debye, 180.7K, kept) | 11.68 | 15.57 | 0.0824 | 0.1224 |
| Heiroth et al. 726K (candidate) | 13.21 | 20.40 | 0.0823 | 0.1223 |
| Heiroth et al. 750K | 13.35 | 20.23 | 0.0797 | 0.1183 |

The candidate curve has the msd of the file (both come from the same
measurement) with the spectrum of the measured phonons: 38% of the modes
are above the Debye cut-off, and 23% below 9 meV (Debye model 19%). The
evaluated entropy of Alcock et al. implies phonon energies 7.4% lower than
this curve at 716K, 8.9% at 800K and 15% at 1115K (Debye model: +1.2%,
-0.5% and -7.1%). Near 716K the 705K force constants of fcc Ca
(Ca_sg225) fall short by 5.8% too, so most of this is not specific to
this curve. The rest (0.5 J/(K mol)) is close to what Heiroth et al. find
between the phonon entropy of transition, 0.85(20) J/(K mol), and the
calorimetric latent heat (920(200) J/mol at 721K, 1.28 J/(K mol)). The
Debye model matches the entropy only through its shape.

msd: the curves, the Debye model with the entropy at each temperature,
the B of Peng et al. (proportional to T, without zero point motion)
extrapolated to the phase range, and the model of Sears and Shelley,
which give the msd of the file within 1.1% and 0.5% (same VDOS):

![msd](results/plots/msd.svg)

Entropy of the two files against the review (without gamma T):

| T [K] | 716 | 800 | 1000 | 1115 |
| --- | --- | --- | --- | --- |
| Debye model 180.7K | +0.4% | -0.2% | -1.4% | -2.3% |
| Heiroth et al. 726K | -2.8% | -3.3% | -4.3% | -5.0% |

The entropy favours the Debye model, the shape of the measured phonons
favours the curve. A quick fix does not re-evaluate the dynamics: the
Debye model is kept (question in `open.json`).

## Validation

On the validation page (`results/datalib/`), at 800K:

- entropy of beta-Ca adopted by Alcock et al. 1993 (Table 4-10, 716 to
  1115K, an evaluation, shown as calculated),
  with an electronic part gamma T from alpha-Ca (1.99(5) mJ/(K^2 mol),
  none is known for beta-Ca) subtracted.
- the VDOS (no measured spectrum, only dispersion curves).
- the curve of Heiroth et al. as an extra data file (on request).

Heat capacity (README only, left out of the validation page): Cv of any
phonon spectrum at these temperatures is about 3R (24.9 J/(K mol)),
while Cp of beta-Ca is 30 to 35 (Alcock et al.) or 31.5 to 43 J/(K mol)
(JANAF), from Cp-Cv, anharmonicity, the electronic part and vacancies.
Without the electronic part, Cv of all curves is 13 to 24% below Cp of
Alcock et al. This does not test the phonons (the entropy does):

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections of the files of NCrystal 4.4.6 and of `results/` at
740 and 1000K: the Bragg edges move by 2.3%, and the cross sections per
atom beyond them are unchanged:

![Cross sections](results/plots/xs.svg)

Missing: any neutron cross sections of bcc Ca (no total cross sections
in EXFOR above room temperature, no diffraction or Bragg edge data), and a
measured Debye-Waller factor of bcc Ca (those of Peng et al. are
calculated, below the phase range), so no msd plot. The dispersion
curves of Heiroth et al. are figures only.

## Open issues

- NCrystal uses 293.15K by default, where this phase does not exist. The
  header says to use the file at 716 to 1115K. A default temperature in
  the file (`@TEMPERATURE` with `default 740` or `default 800`, NCMAT v7
  and later, which no file of the library uses yet) would make that
  automatic: a decision for the maintainer (question in `open.json`,
  with what NCMAT supports).
- VDOS: the Debye model is kept. The curve from the 726K force constants
  of Heiroth et al. 1986 has the same msd but entropies 3 to 5% too low
  (question in `open.json`).
- The file name uses the older name of the phase (FILE_NAMES.md).
