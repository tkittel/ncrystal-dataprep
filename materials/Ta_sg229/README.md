# Ta_sg229

A new material: NCrystal 4.4.7 has no file of tantalum. Tantalum is used in
neutron sources as cladding of spallation targets (tungsten plates clad in
tantalum) and for windows.

## Summary

`results/Ta_sg229.ncmat`, proposed:

- **Structure**: bcc, Im-3m, a=3.30256 Aa of Mueller 1977 (COD 1541266, a
  precision measurement, temperature not in the CIF), density 16.683
  g/cm3.
- **VDOS** from a third-neighbour Born-von Karman model of seven force
  constants, fitted here exactly to the four phonon frequencies measured at
  the zone boundary points H and N (Woods 1964, as listed by Savrasov and
  Savrasov 1996 from Landolt-Boernstein) and to the elastic constants of
  Katahara et al. 1976 (as quoted by Thompson et al. 2015). msd at
  293.15K 0.00396 Aa^2 (B=0.313 Aa^2), 2.2% below B=0.32(1) Aa^2 of Butt et
  al. 1988 (0.7 standard deviations) and below the model of Sears and
  Shelley 1991 made from the spectrum of Woods. Entropy 1.1% below
  NIST-JANAF at 298K.
- **Known fault, below 100K**: against the heat capacity of Corruccini and
  Gniewek 1960 (NBS Monograph 21) less gamma T, the curve lacks low energy
  modes: Cv 26% below from 10 to 30K, 12% from 30 to 60K, Debye
  temperature at 0K 259K against 250K. Said in the header. The
  machine-learned potentials are worse (29 to 34% above from 10 to 30K).
- **Absorption** as 1/v (NCrystal, 20.6 barn at 2200 m/s). The resonances
  of 181Ta (the first at 4.28 eV) make the capture cross section of
  ENDF/B-VIII.0 higher by 1% at 0.05 eV, 2% at 0.1 eV, 5% at 0.2 eV, 16%
  at 0.5 eV and 42% at 1 eV, so the file is not suited to epithermal
  neutrons. Said in the header.
- Candidates not proposed (`output/`, shown on the validation page): the
  same fit with the elastic constants of Featherston and Neighbours 1963
  (`Ta_sg229_fn.ncmat`, on request), and the harmonic phonons of the
  machine-learned potentials MACE-OMAT-0 (`Ta_sg229_mace-omat-0.ncmat`)
  and SevenNet-MF-ompa (`Ta_sg229_sevennet-omat.ncmat`, on request), whose
  msd is 40% too large.

There being no file to keep, the proposed file is in `results/`. Its
validation files are in `results/datalib/`.

## Review of the existing file

None: a new file.

## Sources

- COD 1541266 (CC0): M. H. Mueller, Scripta Metall. 11 (1977) 693, a=3.30256
  Aa (precision lattice parameter, paper closed access, not held: the
  temperature and purity are not in the CIF). COD 9008552: Wyckoff 1963,
  a=3.3058 Aa. The other entries of Ta alone in COD are beta-Ta (P-42_1m)
  or calculated fcc structures. Materials Project mp-50 (DFT, cubic
  a=3.3098 Aa) has no phonons (neither pheasy nor DFPT), phonondb has no
  elements.
- Woods 1964 (Phys. Rev. 136, A781, closed access, not held, in
  `papers_wanted`): the phonon dispersion measured at 296K along [00z],
  [zz0] and [zzz]. Its abstract says that a Born-von Karman model fits
  only with very long-range forces, and that the Debye approximation is
  better for tantalum than for most materials. Openly available from it
  are only the frequencies at H and N, as listed in Table I of Savrasov
  and Savrasov 1996 (arXiv cond-mat/9604124, read) from Landolt-Boernstein
  III/13a: H 5.03, N L 4.35, N T1 2.63, N T2 4.35 THz (`input/`). The same
  paper gives the electronic heat capacity coefficient gamma = 5.84
  mJ/(K^2 mol) (Table II, from Gschneidner 1964).
- Elastic constants: c11, c12, c44 = 266.3, 158.2, 87.4 GPa (Featherston
  and Neighbours 1963) and 266, 161.1, 82.5 GPa (Katahara et al. 1976),
  both as quoted by Thompson et al. 2015 (arXiv 1409.3880, read), who do
  not state the temperatures. The original papers are closed access (the
  first is in `papers_wanted`).
- Displacements: Butt et al. 1988 (Table 1), B=0.32(1) Aa^2 at 293K from one
  X-ray study (Behr et al. 1983). Sears and Shelley 1991 (Table 1): the
  moments of the spectrum of Woods 1964 (nu_m 5.12 THz, alpha 2.324, f_-2
  3.061, f_-1 1.573, f_2 0.514), which give B=0.32 Aa^2 at 293K. Both
  transcribed in `input/`.
- NIST-JANAF Ta-002 (crystal): Cp and S from 100K (an evaluation).
- Heat capacity of tantalum in the normal state from 1 to 300K: R. J.
  Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4 (printed
  p. 13), https://doi.org/10.6028/NBS.MONO.21 (free from NIST), smoothed
  from Kelley 1940 and White, Chou and Johnston 1958 (the measurements of
  1.3 to 25K, normal state in a magnetic field), stated accuracy at best
  about 1% up to 20K and 0.2% above 40K. Transcribed into
  `scripts/fetch.py`, all rows checked against the page image, the rows of
  the superconducting state (1 to 4.39K) left out. Its enthalpies match its
  Cp integrated by monotone cubic interpolation within 0.7% (20 to 300K).
  Table 3 (p. 6): Cp = gamma T + alpha T^3 below 4K, gamma = 5.7 mJ/(K^2
  mol), Debye temperature at 0K 250K. The rows below 4K are that formula
  (at 1K the lattice is 1.6% of Cp), so the comparisons start at 4K, and
  the Debye temperature at 0K stands for them. The pulse heating data
  above 300K are closed access.
- Thermal expansion: R. J. Corruccini and J. J. Gniewek, NBS Monograph 29
  (1961), Table 2.1 (printed p. 8), https://doi.org/10.6028/NBS.MONO.29
  (free from NIST): linear expansion coefficient of tantalum, 5.2, 6.1 and
  6.6e-6/K at 100, 200 and 300K (from Nix and MacNair 1942), for Cp - Cv.
- ENDF/B-VIII.0, 181Ta, file 2: the resolved resonances (multi-level
  Breit-Wigner, l=0) up to 60 eV, read from the library of NNDC, to compute
  the capture cross section at 0K (single-level terms, which is what
  multi-level Breit-Wigner gives for capture). It gives 20.62 barn at
  0.0253 eV, as NCrystal's 20.6 barn.
- EXFOR (`ncdataprep exfor '73-TA-' --emax 10`, EXFOR of 2026-09-08):
  62 subentries of total cross sections of Ta. Used: Schmunk et al. 1960
  (11634005), Adib et al. 1967 (30123002, powder of 99.24% Ta), Evans
  1955 (12183002), Meaze et al. 2006 (31575002), Endo et al. 2024
  (23614002, README only: too large for ncrystal-datalib), Christensen
  1953 (12169002), Kim et al. 2004 (31550004), Antonov et al. 1978
  (40152002, one value extrapolated from ultracold neutrons). The others
  start above 1 eV, are transmissions, are of 182Ta or 180mTa, or have a
  few points. Harvey 1982 (13733009) is fetched but is a transmission
  without sample thickness in the data.
- Not found openly: a measured phonon spectrum, the dispersion of Woods in
  numbers, displacements at other temperatures.

## Structure

Im-3m, Ta at 2a (0,0,0), a=3.30256 Aa (COD 1541266). The site is cubic, so
the displacements are isotropic. The cell of Wyckoff 1963 is 0.1% larger
(density 0.29% lower), that of mp-50 (DFT) 0.22% larger. Bragg cross
sections at 293.15K with the dynamics of the proposal:

![Structures](results/plots/structures.svg)

## Dynamics

### Own calculation

Two kinds of phonons were made here, as no calculated phonons of bcc Ta
were found in the Materials Project or phonondb.

Born-von Karman model (`scripts/produce.py`): force constants of the
first three neighbour shells of bcc (1xx, 1xy, 2xx, 2yy, 3xx, 3zz, 3xy:
seven), which are linear in the squared frequencies and the elastic
constants, solved exactly for the seven measured values: c11, c12, c44 and
the frequencies at H and of the three branches at N. Fitted with the
elastic constants of Katahara et al. (N/m): 18.76, 8.90, 5.93, -0.32,
4.81, -7.22, 5.61. With those of Featherston and Neighbours: 18.76, 8.90,
5.12, -0.75, 5.02, -6.81, 5.69. The VDOS is from a 128^3 mesh
(`ncdataprep.bvk`). Woods found that only long-range forces reproduce the
whole measured dispersion, so between H, N and the zone centre this model
is an interpolation, untested against the data, which are not openly
available. Its moments and msd agree with those of the spectrum of Woods
within 3% (below).

Machine-learned potentials (`scripts/mlip.py`, run outside the repository
environment as for LiFePO4: torch 2.7.1 CPU, mace-torch 0.3.17 with
chgnet 0.4.2, sevenn 0.13.0, mattersim 1.2.5, phonopy 4.16.0, ase 3.30.0,
12 to 97 CPU seconds each): finite displacements of 0.01 Aa (plus and
minus) at the measured cell, in a 6x6x6 supercell of the cubic cell (432
atoms) for most, 5x5x5 for SevenNet-MF-ompa (OMat24 head) and 4x4x4 for
its MPA head (larger supercells ran out of memory), force constants
symmetrised. `scripts/phonons.py` makes the VDOS and msd at 293K (mesh of
120 Aa). In the measured cell the potentials are under 1.9 (MACE-OMAT-0)
to 3.8 GPa (CHGNet) of compression, none has imaginary modes. MACE-OMAT-0
with 4x4x4, 6x6x6 and 8x8x8 supercells gives msd at 293K within 3.3% of each
other (0.00555, 0.00573, 0.00559 Aa^2).

### Candidates against the measurements

Coefficients of Sears and Shelley (x = E/E_max, moments of the normalised
VDOS) against those of the spectrum of Woods (5.12 THz, 3.061, 1.573,
0.514, 2.324), and <E^-2> and <E^-1>, which set the msd at high and low
temperatures:

| VDOS | nu_m (THz) | f_-2 | f_-1 | f_2 | alpha | <E^-2> | <E^-1> |
|---|---|---|---|---|---|---|---|
| fit, Katahara et al. (proposed) | 5.07 | 2.930 | 1.517 | 0.558 | 2.50 | -2.5% | -2.6% |
| fit, Featherston and Neighbours | 5.07 | 2.895 | 1.514 | 0.558 | 2.37 | -3.6% | -2.9% |
| MACE-OMAT-0 | 5.09 | 4.271 | 1.738 | 0.470 | 6.59 | +41% | +11% |
| SevenNet-MF-ompa, OMat24 head | 4.90 | 3.930 | 1.679 | 0.507 | 4.96 | +40% | +12% |
| SevenNet-MF-ompa, MPA head | 4.85 | 4.070 | 1.693 | 0.509 | 5.52 | +48% | +14% |
| MACE-MPA-0 | 4.91 | 3.876 | 1.700 | 0.480 | 4.41 | +38% | +13% |
| MatterSim v1 5M | 3.93 | 3.269 | 1.598 | 0.522 | 2.84 | +81% | +32% |
| MACE-MP-0 medium | 4.17 | 2.911 | 1.531 | 0.549 | 2.02 | +43% | +20% |
| SevenNet-0 | 3.68 | 3.501 | 1.603 | 0.541 | 4.13 | +122% | +42% |
| CHGNet 0.3.0 | 4.23 | 5.380 | 2.016 | 0.395 | 4.91 | +157% | +55% |

Phonon frequencies at the zone boundary (measured: H 5.03, N L 4.35, N T1
2.63, N T2 4.35 THz) and elastic constants from the slopes of the
branches (measured: about 266, 158 to 161, 82 to 87 GPa):

| VDOS | H | N L | N T1 | N T2 | mean deviation | c11 | c12 | c44 (GPa) |
|---|---|---|---|---|---|---|---|---|
| fit, Katahara et al. (proposed) | 5.03 | 4.35 | 2.63 | 4.35 | 0 (fitted) | 266 | 161 | 83 |
| fit, Featherston and Neighbours | 5.03 | 4.35 | 2.63 | 4.35 | 0 (fitted) | 266 | 158 | 87 |
| MACE-OMAT-0 | 5.05 | 4.23 | 2.59 | 4.14 | 2.4% | 223 | 176 | 33 |
| SevenNet-MF-ompa, OMat24 head | 4.82 | 4.17 | 2.60 | 4.19 | 3.3% | 212 | 123 | 42 |
| SevenNet-MF-ompa, MPA head | 4.74 | 4.16 | 2.55 | 4.13 | 4.6% | 176 | 148 | 61 |
| MACE-MPA-0 | 4.81 | 4.17 | 2.43 | 3.86 | 6.9% | 284 | 202 | 41 |
| MatterSim v1 5M | 3.88 | 3.57 | 2.07 | 2.94 | 24% | 241 | 185 | 41 |
| MACE-MP-0 medium | 4.08 | 3.58 | 2.09 | 3.19 | 21% | 267 | 179 | 58 |
| SevenNet-0 | 3.18 | 3.50 | 1.78 | 2.86 | 31% | 247 | 161 | 9 |
| CHGNet 0.3.0 | 3.32 | 4.15 | 1.11 | 2.42 | 35% | 203 | 147 | 33 |

The best potentials are close to the measured frequencies at the zone
boundary, but all have transverse acoustic branches far too soft (c44 9
to 61 GPa against 82 to 87 GPa, PBE itself gives 71 to 75 GPa according to
Thompson et al.). That weights the low energies (alpha of the best ones 2
to 3 times that of Woods) and raises the msd. Sound velocities, measured frequencies and
branches:

![Dispersion](results/plots/dispersion.svg)

![VDOS](results/plots/vdos.svg)

msd at 293K against Butt et al. 1988 (0.00405(13) Aa^2), and Bragg cross
section at 293.15K and 1 Aa against the proposal:

| VDOS | msd (Aa^2) | against Butt et al. | Bragg at 1 Aa |
|---|---|---|---|
| fit, Katahara et al. (proposed) | 0.00396 | -2.2% (-0.7 sigma) | |
| fit, Featherston and Neighbours | 0.00392 | -3.4% (-1.1 sigma) | +0.3% |
| MACE-OMAT-0 | 0.00572 | +41% | -11.6% |
| SevenNet-MF-ompa, OMat24 head | 0.00568 | +40% | -11.4% |
| other potentials | 0.0056 to 0.0103 | +37 to +155% | |

The model of Sears and Shelley from the spectrum of Woods gives the same
B=0.32 Aa^2 as Butt et al. With the msd of Butt et al. the Bragg cross
section at 293.15K would be 0.64% lower than that of the proposal at 1 Aa
and 1.4% at 0.6 Aa.

![msd](results/plots/msd.svg)

Heat capacity and entropy against Corruccini and Gniewek 1960, Cp less
gamma T with gamma = 5.7 mJ/(K^2 mol) of its Table 3, entropy integrated
from it (`results/plots/lowtemp.svg`). Cv: mean of Cv/(Cp - gamma T) - 1
over the rows in each range. theta0: Debye temperature at 0K, from Cv/T^3
at 1K (of the curve as NCrystal extends it, E^2 below the grid):

| VDOS | theta0 | Cv 4-10K | 10-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 250K | | | | | | | | | | |
| fit, Katahara et al. (proposed) | 259K | -13.7% | -25.8% | -11.5% | -2.9% | -0.1% | +1.7% | -27.3% | -14.3% | -6.7% | -2.3% |
| fit, Featherston and Neighbours | 264K | -18.5% | -27.6% | -11.7% | -2.9% | -0.1% | +1.7% | -29.4% | -14.7% | -6.9% | -2.3% |
| MACE-OMAT-0 | 185K | +115% | +29.4% | +10.1% | +4.5% | +2.3% | +2.4% | +33.2% | +12.8% | +7.4% | +4.3% |
| SevenNet-MF-ompa, OMat24 head | 196K | +101% | +33.6% | +10.8% | +4.6% | +2.3% | +2.4% | +37.4% | +13.9% | +7.8% | +4.5% |

The Debye temperature from the measured Cp - gamma T falls from 250K at
0K to 222K at 25 to 30K and is 228K from 60 to 100K. That of the fits stays
at 258 to 264K up to 10K and falls to 247K at 20K and 235K at 100K: their
transverse acoustic branches, interpolated between the elastic constants
and the zone boundary, lack the bending down that the measured heat
capacity shows (Woods found long-range forces were needed). That of the
potentials is 185 to 215K. The rows from 4 to 8K scatter by about 6% in the
lattice part, from the three digits of the table. No candidate agrees
below 100K: the fits are too stiff, the potentials too soft by as much or
more. The entropy of the fits stays below the measured one up to 300K
(phonon energies 3.0% too high at 50K, 4.3% at 100K, 3.6% at 298K, from
`compare.softening`), which agrees with their msd being 2.2% below Butt
et al.

Above 150K the Cv of all candidates is above Cp - gamma T, by 1.7 to 2.4%
from 200 to 300K, an excess that Cp - Cv only enlarges. Cp - Cv = T V
beta^2 K is 0.05, 0.14 and 0.25 J/(K mol) at 100, 200 and 300K (0.3, 0.6
and 1.0% of Cp), with the linear expansion 5.2, 6.1 and 6.6e-6/K of NBS
Monograph 29 (Table 2.1, p. 8) and K = (c11 + 2 c12)/3 = 196 GPa from the
elastic constants of Katahara et al. A constant gamma removes too much
there: the enhancement 1 + lambda of the electronic heat capacity at low
temperatures (lambda = 0.78 from tunnelling, 0.86 calculated, Savrasov and
Savrasov 1996) fades above the Debye temperature. With gamma/(1 + lambda)
the lattice part is 1.3% higher at 100K, 2.2% at 200K and 3.2% at 300K,
which roughly covers both. So from 150 to 300K the data do not tell the
candidates apart (they differ by 0.7%).

Heat capacity and entropy against NIST-JANAF, with gamma T subtracted
(gamma = 5.84 mJ/(K^2 mol)). NIST-JANAF is 1.7% below Corruccini and
Gniewek at 100K, 0.7% at 200K and 1.0% at 298K in entropy (41.47 against
41.91 J/(K mol)):

| VDOS | Cv 100K | Cv 298K | S 100K | S 298K | S 1000K |
|---|---|---|---|---|---|
| fit, Katahara et al. (proposed) | +0.2% | +2.7% | -4.8% | -1.1% | +2.0% |
| fit, Featherston and Neighbours | +0.2% | +2.7% | -5.0% | -1.1% | +1.9% |
| MACE-OMAT-0 | +4.3% | +3.2% | +9.5% | +5.5% | +5.9% |
| SevenNet-MF-ompa, OMat24 head | +4.4% | +3.2% | +10.0% | +5.7% | +6.0% |

The Debye temperatures from the evaluated entropy rise from 229K at 100K
to 234K at 298K and 251K at 1000K, those of the fit are 238K throughout,
those of the potentials 213K. Above room temperature Cv is further above
Cp - gamma T (12.6% at 1000K for all): a constant gamma removes too much
there, so these points do not test the phonons.

![Heat capacity and entropy](results/plots/heatcapacity.svg)

![Heat capacity below 300K](results/plots/lowtemp.svg)

### Choice

Proposed: the fit with the elastic constants of Katahara et al. It
reproduces the measured zone boundary frequencies and elastic constants
by construction, its msd is within 0.7 standard deviations of Butt et al.
and within 2.2% of the spectrum of Woods (whose moments it matches within
3%), and its entropy is within 1.1% of NIST-JANAF at 298K. The fit with
Featherston and Neighbours is as good (msd 1.2% lower): the temperatures
of the two sets of elastic constants are not known here. No potential
agrees with the measurements, so none is proposed. No candidate agrees with
the heat capacity below 100K (Corruccini and Gniewek 1960): the fits lack
low energy modes (Cv 26% low from 10 to 30K), the potentials have far too
many (29 to 34% high). The fit stays proposed, as it matches what matters
most for cross sections near room temperature (msd, zone boundary
phonons), and the header states the fault. A splice of curves was not
tried: the measured dispersion that would show where the modes are
missing is not openly available (Woods 1964, in `papers_wanted`). A
decision for the maintainer (`open.json`).

## Absorption

NCrystal takes the absorption of Ta as 1/v (20.6 barn at 2200 m/s). The
capture cross section of the resolved resonances of ENDF/B-VIII.0 (0K)
against it: -0.4% at 0.01 eV, +0.8% at 0.05 eV, +2.2% at 0.1 eV, +5.3% at
0.2 eV, +8.6% at 0.3 eV, +16% at 0.5 eV, +42% at 1 eV, +154% at 2 eV (the
4.28 eV resonance, and the bound one at -14.4 eV). Relative to its value
at 1 meV, the capture departs from 1/v by 1% at 0.037 eV, 2% at 0.072 eV,
5% at 0.17 eV and 10% at 0.32 eV. The measured totals show it (below).

![Absorption](results/plots/absorption.svg)

## Validation

Total cross sections at 293.15K (the phonons change the total of the
polycrystal by at most 0.3%, and without Bragg scattering up to 6.5% for
the potentials):

| EXFOR | below 0.1 eV | 0.1 to 0.3 eV | 0.3 to 1 eV | 0.3 to 1 eV, ENDF capture |
|---|---|---|---|---|
| Schmunk et al. 1960 | -4.0% | +2.3% | | |
| Evans 1955 | -2.6% | +0.6% | +7.1% | -0.4% |
| Endo et al. 2024 | | +1.5% | +5.3% | -1.7% |
| Christensen 1953 | | +6.3% | +8.8% | -0.1% |
| Kim et al. 2004 | | +3.1% | +10.2% | +2.2% |
| Meaze et al. 2006 | -6.6% (4 points) | -5.2% | +9.2% | +4.3% |
| Adib et al. 1967 | +12 to +15% | +7.7% | | |
| Antonov et al. 1978 | -17% (1 point) | | | |

(medians of data against the proposal, the last column with the capture of
ENDF/B-VIII.0 in place of 1/v). Above 0.1 eV the data rise above the file
as the capture does, and agree within 2% with that capture (Kim et al. and
Meaze et al., with few points, within 4%). Below 0.1 eV the data scatter
from -4% to +15%: absorption is 80% of the total there, so this tests
NCrystal's absorption and scattering lengths of Ta, not the phonons.

![Total cross sections](results/plots/xs.svg)

At 293.15K and 1 Aa: absorption 11.46 barn, Bragg 4.36 barn, inelastic
1.48 barn, incoherent elastic 0.007 barn.

`results/datalib/` (checked with `ncdatalibtool check -n biome` in a clone
of ncrystal-datalib): total cross sections (Schmunk, Evans, Christensen,
others on request), heat capacity (Corruccini and Gniewek 1960 from 4K,
NIST-JANAF as calculated) and entropy (integrated from Corruccini and
Gniewek and NIST-JANAF, both as calculated),
msd (Butt et al., and Sears and Shelley as calculated), vdos without data,
and the dispersion (the four measured frequencies, sound velocities of
Katahara et al. on request, the branches of the proposal and of
MACE-OMAT-0 on request). The MACE-OMAT-0 file is shown by default, the
others on request.

## Limits

- Absorption as 1/v: 2% too low at 0.1 eV, 16% at 0.5 eV, 42% at 1 eV.
- One harmonic spectrum at all temperatures, fitted to data at room
  temperature, so the msd at high temperatures, where the phonons soften,
  is likely too low. The evaluated entropy can not tell by how much: its
  Debye temperatures rise from 229K at 100K to 251K at 1000K, likely as a
  constant gamma overestimates the electronic entropy when hot.
- Between the zone boundary points the model interpolates: the whole
  measured dispersion is not openly available. Below 100K the curve lacks
  low energy modes (Cv 26% below the measured heat capacity from 10 to
  30K), so displacements and inelastic scattering at low temperatures are
  somewhat underestimated.
- Inelastic scattering in the incoherent approximation (Ta scatters
  almost only coherently, 6.0 of 6.01 barn).

## Open issues

- The choice of the VDOS and of the elastic constants (`open.json`), and
  the low energy modes missing below 100K.
- The 1/v absorption (`open.json`), which the energy dependent absorption
  from ENDF-8 resonances being added to NCrystal would remove.
- The temperature of the cell of Mueller 1977.

## References

- M. H. Mueller, Scripta Metall. 11 (1977) 693,
  https://doi.org/10.1016/0036-9748(77)90141-7, COD 1541266 (not held).
- R. W. G. Wyckoff, Crystal Structures 1 (1963), COD 9008552.
- A. D. B. Woods, Phys. Rev. 136 (1964) A781,
  https://doi.org/10.1103/PhysRev.136.A781 (not held).
- S. Y. Savrasov and D. Y. Savrasov, Phys. Rev. B 54 (1996) 16487,
  https://doi.org/10.1103/PhysRevB.54.16487 (arXiv cond-mat/9604124).
- A. P. Thompson, L. P. Swiler, C. R. Trott, S. M. Foiles and G. J.
  Tucker, J. Comput. Phys. 285 (2015) 316,
  https://doi.org/10.1016/j.jcp.2014.12.018 (arXiv 1409.3880).
- F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324,
  https://doi.org/10.1103/PhysRev.130.1324 (as quoted by Thompson et al.,
  not held).
- K. W. Katahara, M. H. Manghnani and E. S. Fisher, J. Appl. Phys. 47
  (1976) 434, https://doi.org/10.1063/1.322666 (as quoted by Thompson et
  al., not held).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Ta-002, https://janaf.nist.gov/tables/Ta-002.html
- D. A. Brown et al., ENDF/B-VIII.0, Nucl. Data Sheets 148 (2018) 1,
  https://doi.org/10.1016/j.nds.2018.02.001
- R. J. Corruccini and J. J. Gniewek, Specific heats and enthalpies of
  technical solids at low temperatures, NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21
- R. J. Corruccini and J. J. Gniewek, Thermal expansion of technical
  solids at low temperatures, NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29
- Materials Project, mp-50,
  https://www.materialsproject.org/materials/mp-50
- EXFOR subentries as listed under Sources.
