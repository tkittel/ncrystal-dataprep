# Ta_sg229

A new material: NCrystal 4.4.7 has no file of tantalum. Tantalum is used in
neutron sources as cladding of spallation targets (tungsten plates clad in
tantalum) and for windows.

## Summary

`results/Ta_sg229.ncmat`, proposed:

- **Structure**: bcc, Im-3m, a=3.30276 Aa, the value of Mueller 1977 at
  22.8C with CuKa1 = 1.540598 Aa (COD 1541266 has 3.30256 Aa, his value
  with 1.54051 Aa), density 16.680 g/cm3.
- **VDOS** from a seventh-neighbour Born-von Karman model (19 force
  constants, the general model of Woods 1964), fitted by least squares (see Own calculation)
  to the 53 distinct phonon frequencies measured by Woods at 296K and to the
  elastic constants of Featherston and Neighbours 1963 at 300K. It
  reproduces the frequencies with a root mean square deviation of 2.3%
  (chi^2 per mode 0.94, per degree of freedom 1.36). Heat capacity against
  Corruccini and Gniewek 1960 (NBS Monograph 21) less gamma T: on average
  7% below from 4 to 10K and 10% below from 10 to 30K, 4.0% below at 30K,
  within 2.6% from 40 to 300K, Debye temperature at 0K 256K against 250K.
  Entropy 0.6% above the integrated one at 298K, 1.8% above NIST-JANAF
  (both less gamma T).
- **Displacements**: msd at 293.15K 0.00438 Aa^2 (B=0.346 Aa^2), 8.1% above
  B=0.32(1) Aa^2 of Butt et al. 1988 (2.6 standard deviations, one X-ray
  study). The measured dispersion does not support that B: the two models
  of Woods and this one, all fitted to it, give 0.00436 to 0.00439 Aa^2.
  Said in the header. With the msd of Butt et al. the Bragg cross section
  at 1 Aa would be 2.4% higher.
- **Absorption** as 1/v (NCrystal, 20.6 barn at 2200 m/s). The resonances
  of 181Ta (the first at 4.28 eV) make the capture cross section of
  ENDF/B-VIII.0 higher by 1% at 0.05 eV, 2% at 0.1 eV, 5% at 0.2 eV, 16%
  at 0.5 eV and 42% at 1 eV, so the file is not suited to epithermal
  neutrons. Said in the header.
- Candidates not proposed (`output/`, shown on the validation page): a
  third-neighbour model fitted exactly to the frequencies at H and N and to
  the elastic constants of Katahara et al. 1976 (`Ta_sg229_zb.ncmat`, the
  proposal before the dispersion of Woods was at hand: 9.4% from it, heat
  capacity 26% low from 10 to 30K, but msd within 2.2% of Butt et al.), the
  force constants of Woods as printed (`Ta_sg229_woods.ncmat`, on request,
  c44 9% low), and the harmonic phonons of the machine-learned potentials
  MACE-OMAT-0 (`Ta_sg229_mace-omat-0.ncmat`) and SevenNet-MF-ompa
  (`Ta_sg229_sevennet-omat.ncmat`), on request, whose transverse acoustic
  branches are far too soft.

There being no file to keep, the proposed file is in `results/`. Its
validation files are in `results/datalib/`.

## Review of the existing file

None: a new file.

## Sources

- COD 1541266 (CC0): M. H. Mueller, Scripta Metall. 11 (1977) 693, a=3.30256
  Aa. The paper (read, text p. 693, `input/mueller1977_text.csv`): a
  single crystal of Materials Research Corp., decarburised, annealed at
  2600C in vacuum and freed of hydrogen at 800C (impurities not given),
  Bond method on the 330 reflection at 22.8C: a = 3.30256(5) Aa with
  CuKa1 = 1.54051 Aa, 3.30276(5) Aa with 1.540598 Aa.
  COD has the first, the file the second. His check on Si gave
  5.43010(5) Aa at 26C with 1.54051 Aa. COD 9008552: Wyckoff 1963, a=3.3058
  Aa. The other entries of Ta alone in COD are beta-Ta (P-42_1m) or
  calculated fcc structures. Materials Project mp-50 (DFT, cubic a=3.3098
  Aa) has no phonons (neither pheasy nor DFPT), phonondb has no elements.
- Woods 1964 (Phys. Rev. 136, A781, read): the phonon frequencies measured
  by inelastic neutron scattering at 296K (three single crystals, triple
  axis, constant Q), with errors, along [00z] and [zzz] (L, T, z = 0.1 to
  1) and [zz0] (L and T2 to N, T1 at N only): Table I (p. A782), 53
  distinct modes (H is printed in four columns). Force constants of a
  general seventh-neighbour model (19) and an axially symmetric
  tenth-neighbour model (20): Table II (p. A782). Woods warns that these
  long-range models are not physically realistic and that unobserved modes
  from them should be treated with caution (p. A783). The text speaks of an
  eighth-neighbour axially symmetric fit, whose constants are not printed,
  while Table II lists a tenth-neighbour one. His frequency distribution
  of the general model is a figure only (Fig. 2). All in `input/`. The
  frequencies at H and N agree with those that Savrasov and Savrasov 1996
  (arXiv cond-mat/9604124, read) list in their Table I from
  Landolt-Boernstein III/13a (H 5.03, N L 4.35, N T1 2.63, N T2 4.35 THz).
  The same paper gives the electronic heat capacity coefficient gamma =
  5.84 mJ/(K^2 mol) (Table II, from Gschneidner 1964).
- Elastic constants: Featherston and Neighbours 1963 (read), Table II (p.
  1326): c11, c12, c44 of one crystal every 20K from 0 to 300K by
  ultrasound, absolute error estimated as 1.0% (p. 1326): 266.32, 158.16,
  87.36 GPa at 0K and 260.91, 157.43, 81.82 GPa at 300K (`input/`). The set
  quoted by Thompson et al. 2015 (arXiv 1409.3880, read, 266.3, 158.2, 87.4
  GPa, no temperature) is the row at 0K. Katahara et al. 1976 (266, 161.1,
  82.5 GPa as quoted by Thompson et al., closed access, no temperature
  there). Table VII (p. 1333): Debye temperature at 0K of the elastic
  constants 261.9K, calorimetric ones 255, 246.5, 245 and 231.0K.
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
- Not found: a measured phonon spectrum, displacements at other
  temperatures.

## Structure

Im-3m, Ta at 2a (0,0,0), a=3.30276 Aa (Mueller 1977 with CuKa1 = 1.540598
Aa, COD 1541266 has 3.30256 Aa with 1.54051 Aa). The site is cubic, so the
displacements are isotropic. The cell of Wyckoff 1963 is 0.09% larger
(density 0.28% lower), that of mp-50 (DFT) 0.21% larger. Bragg cross
sections at 293.15K with the dynamics of the proposal:

![Structures](results/plots/structures.svg)

## Dynamics

### Own calculation

Three force constant models and phonons of machine-learned potentials were
made here, as no calculated phonons of bcc Ta were found in the Materials
Project or phonondb.

Born-von Karman models (`scripts/produce.py`, `ncdataprep.bvk`, VDOS from a
128^3 mesh):

- Proposed: the general seventh-neighbour model of Woods 1964 (shells
  (1,1,1) to (1,3,3) in units of a/2, 19 force constants in his notation),
  fitted by linear least squares to the squared frequencies of the 53
  distinct modes of his Table I, weighted by their errors, and to c11, c12,
  c44 of Featherston and Neighbours at 300K, weighted by their 1% error.
  Force constants (N/m, 1xx 1xy 2xx 2yy 3xx 3zz 3xy 4xx 4yy 4yz 4xy 5xx 5xy
  6xx 6yy 7xx 7yy 7yz 7xy): 17.56 11.89 1.71 1.53 3.33 -5.78 1.46 3.37
  -0.99 -1.93 1.23 -0.78 0.77 -3.62 0.93 0.65 -0.06 0.04 -0.66. Elastic
  constants of the fit 260.0, 157.3, 81.6 GPa.
- The force constants of Woods as printed (Table II, 1 dyn/cm = 1e-3 N/m),
  general model (`Ta_sg229_woods.ncmat`), and his axially symmetric model
  (formulas of the constraints evaluated as printed, compared below only).
  Woods fitted the frequencies alone, so their elastic constants are free.
- Third-neighbour model (`Ta_sg229_zb.ncmat`), made before Table I was at
  hand: seven force constants (1xx, 1xy, 2xx, 2yy, 3xx, 3zz, 3xy) solved
  exactly for c11, c12, c44 of Katahara et al. and the frequencies at H and
  of the three branches at N (N/m): 18.76, 8.90, 5.93, -0.32, 4.81, -7.22,
  5.61.

Machine-learned potentials (`scripts/mlip.py`, run outside the repository
environment as for LiFePO4: torch 2.7.1 CPU, mace-torch 0.3.17 with chgnet
0.4.2, sevenn 0.13.0, mattersim 1.2.5, phonopy 4.16.0, ase 3.30.0, 12 to
97 CPU seconds each): finite displacements of 0.01 Aa (plus and minus) at
a=3.30256 Aa (the cell of COD 1541266), in a 6x6x6 supercell of the cubic
cell (432 atoms) for most, 5x5x5 for SevenNet-MF-ompa (OMat24 head) and
4x4x4 for its MPA head (larger supercells ran out of memory), force
constants symmetrised. `scripts/phonons.py` makes the VDOS and msd at 293K
(mesh of 120 Aa). In the measured cell the potentials are under 1.9
(MACE-OMAT-0) to 3.8 GPa (CHGNet) of compression, none has imaginary
modes. MACE-OMAT-0 with 4x4x4, 6x6x6 and 8x8x8 supercells gives msd at
293K within 3.3% of each other (0.00555, 0.00573, 0.00559 Aa^2).

### Candidates against the measurements

Phonon dispersion against the 53 distinct modes of Woods 1964 (Table I,
296K): mean and root mean square deviation, chi^2 per mode, and mean/rms
per branch (%):

| model | mean | rms | chi^2 | [00z] L | [00z] T | [zz0] L | [zz0] T1 | [zz0] T2 | [zzz] L | [zzz] T |
|---|---|---|---|---|---|---|---|---|---|---|
| fit to Woods and elastic constants (proposed) | +0.2% | 2.3% | 0.94 | -0.2/1.9 | +0.3/2.4 | +0.2/1.7 | -2.3/2.3 | -0.4/0.9 | -0.1/2.0 | +1.4/3.7 |
| Woods, general model as printed | +0.0% | 2.4% | 1.14 | -0.0/2.0 | +1.1/3.1 | +0.2/1.3 | -3.0/3.0 | -1.1/2.1 | -0.4/2.2 | +0.5/3.0 |
| Woods, axially symmetric model as printed | -0.4% | 3.7% | 2.38 | -0.8/2.9 | +1.0/1.9 | +0.0/2.1 | -0.3/0.3 | -0.7/1.3 | -0.5/5.1 | -0.9/6.2 |
| third-neighbour fit | +4.3% | 9.4% | 19.81 | +6.0/8.3 | -0.0/4.4 | +1.2/2.0 | -0.0/0.0 | +3.3/4.3 | +10.2/18.8 | +4.8/7.1 |
| MACE-OMAT-0 | -7.7% | 10.9% | 23.35 | -5.9/6.9 | -11.9/15.0 | -6.7/7.3 | -1.5/1.5 | -13.9/17.1 | -4.4/8.8 | -5.9/9.2 |
| SevenNet-MF-ompa, OMat24 head | -7.6% | 11.4% | 28.64 | -4.7/6.2 | -12.2/14.8 | -4.7/5.7 | -1.2/1.2 | -17.8/20.7 | -3.5/8.2 | -6.7/9.9 |

The third-neighbour fit, exact at H and N, misses the dip of the
longitudinal branch along [zzz] (2.70 THz measured at z=0.7): between the
fitted points that branch is 18.8% off (rms), 47.8% at z=0.7. Frequencies at the zone boundary (THz,
measured: H 5.03, N L 4.35, N T1 2.63, N T2 4.35), elastic constants from
the slopes of the branches at z=0.01 (GPa, measured at 300K: 260.9,
157.4, 81.8, at 0K: 266.3, 158.2, 87.4) and the Debye temperature at 0K of those elastic
constants (average of 1/v^3 over directions):

| VDOS | H | N L | N T1 | N T2 | c11 | c12 | c44 | Debye temperature |
|---|---|---|---|---|---|---|---|---|
| Featherston and Neighbours, 0K | | | | | 266.3 | 158.2 | 87.4 | 264.0K (261.9K in their Table VII) |
| Featherston and Neighbours, 300K | | | | | 260.9 | 157.4 | 81.8 | 256.9K |
| fit to Woods and elastic constants (proposed) | 5.13 | 4.31 | 2.57 | 4.32 | 260.0 | 157.3 | 81.6 | 256.2K |
| Woods, general model as printed | 5.09 | 4.32 | 2.55 | 4.32 | 258.0 | 160.2 | 74.2 | 247.2K |
| Woods, axially symmetric model as printed | 5.04 | 4.37 | 2.62 | 4.29 | 252.9 | 33.1 | 89.0 | 300.3K |
| third-neighbour fit | 5.03 | 4.35 | 2.63 | 4.35 | 265.9 | 161.1 | 82.5 | 258.3K |
| MACE-OMAT-0 | 5.05 | 4.23 | 2.59 | 4.14 | 222.5 | 175.5 | 32.5 | 168.7K |
| SevenNet-MF-ompa, OMat24 head | 4.82 | 4.17 | 2.60 | 4.19 | 211.6 | 122.7 | 42.5 | 206.2K |
| SevenNet-MF-ompa, MPA head | 4.74 | 4.16 | 2.55 | 4.13 | 176.1 | 148.3 | 60.5 | 178.5K |
| MACE-MPA-0 | 4.81 | 4.17 | 2.43 | 3.86 | 283.9 | 202.0 | 40.8 | 201.7K |
| MatterSim v1 5M | 3.88 | 3.57 | 2.07 | 2.94 | 241.0 | 185.4 | 40.9 | 186.5K |
| MACE-MP-0 medium | 4.08 | 3.58 | 2.09 | 3.19 | 266.8 | 179.1 | 58.5 | 226.5K |
| SevenNet-0 | 3.18 | 3.50 | 1.78 | 2.86 | 246.7 | 160.9 | 9.4 | 129.0K |
| CHGNet 0.3.0 | 3.32 | 4.15 | 1.11 | 2.42 | 203.0 | 146.7 | 32.7 | 174.9K |

For the Born-von Karman models the limit z -> 0 gives the same elastic
constants within 0.1 GPa, except c12 of the axially symmetric model of
Woods, 32.7 GPa. The general model of Woods as printed fits the frequencies
as well as the proposal but has c44 9% below the measured one, the axially symmetric one
has c12 = 33 GPa. Both were fitted to the frequencies alone, whose first
points (z = 0.1) do not fix the slopes. The best potentials are close to
the measured frequencies at the zone boundary, but all have transverse
acoustic branches far too soft (c44 9 to 61 GPa, PBE itself gives 71 to 75
GPa according to Thompson et al.). Sound velocities, measured frequencies
and branches:

![Dispersion](results/plots/dispersion.svg)

Coefficients of Sears and Shelley (x = E/E_max, moments of the normalised
VDOS) against those they give for the spectrum of Woods (5.12 THz, 3.061,
1.573, 0.514, 2.324), and <E^-2> and <E^-1>, which set the msd at high and
low temperatures:

| VDOS | nu_m (THz) | f_-2 | f_-1 | f_2 | alpha | <E^-2> | <E^-1> |
|---|---|---|---|---|---|---|---|
| fit to Woods and elastic constants (proposed) | 5.11 | 3.299 | 1.611 | 0.513 | 2.64 | +8.1% | +2.6% |
| Woods, general model as printed | 5.08 | 3.257 | 1.598 | 0.515 | 2.87 | +8.2% | +2.4% |
| third-neighbour fit | 5.07 | 2.930 | 1.517 | 0.558 | 2.51 | -2.4% | -2.6% |
| MACE-OMAT-0 | 5.09 | 4.271 | 1.738 | 0.470 | 6.59 | +41% | +11% |
| SevenNet-MF-ompa, OMat24 head | 4.90 | 3.930 | 1.679 | 0.507 | 4.96 | +40% | +12% |
| SevenNet-MF-ompa, MPA head | 4.85 | 4.070 | 1.693 | 0.509 | 5.52 | +48% | +14% |
| MACE-MPA-0 | 4.91 | 3.876 | 1.700 | 0.480 | 4.41 | +38% | +13% |
| MatterSim v1 5M | 3.93 | 3.269 | 1.598 | 0.522 | 2.84 | +81% | +32% |
| MACE-MP-0 medium | 4.17 | 2.911 | 1.531 | 0.549 | 2.02 | +43% | +20% |
| SevenNet-0 | 3.68 | 3.501 | 1.603 | 0.541 | 4.13 | +122% | +42% |
| CHGNet 0.3.0 | 4.23 | 5.380 | 2.016 | 0.395 | 4.91 | +157% | +55% |

The force constants of Woods as printed give an <E^-2> 8.2% above the
moments of Sears and Shelley for his spectrum, which they presumably took
from his Fig. 2 (a figure only). Their B=0.32 Aa^2 at 293K is therefore no
independent support of Butt et al.

![VDOS](results/plots/vdos.svg)

msd at 293K against Butt et al. 1988 (0.00405(13) Aa^2), and Bragg cross
section at 293.15K and 1 Aa against the proposal:

| VDOS | msd (Aa^2) | against Butt et al. | Bragg at 1 Aa |
|---|---|---|---|
| fit to Woods and elastic constants (proposed) | 0.00438 | +8.1% (+2.6 sigma) | |
| Woods, general model as printed | 0.00439 | +8.3% (+2.6 sigma) | -0.1% |
| Woods, axially symmetric model as printed | 0.00436 | +7.5% | |
| third-neighbour fit | 0.00396 | -2.2% (-0.7 sigma) | +3.1% |
| MACE-OMAT-0 | 0.00572 | +41% | -8.9% |
| SevenNet-MF-ompa, OMat24 head | 0.00568 | +40% | -8.7% |
| other potentials | 0.0056 to 0.0103 | +37 to +155% | |

All three models fitted to the measured dispersion give 0.00436 to
0.00439 Aa^2, whatever their range and elastic constants. Butt et al.
recommend B=0.32(1) Aa^2 from one X-ray study (Behr et al. 1983), 7.5%
below. With their msd the Bragg cross
section at 293.15K would be 2.4% higher than that of the proposal at 1 Aa
and 5.3% at 0.6 Aa.

![msd](results/plots/msd.svg)

Heat capacity and entropy against Corruccini and Gniewek 1960, Cp less
gamma T with gamma = 5.7 mJ/(K^2 mol) of its Table 3, entropy integrated
from it (`results/plots/lowtemp.svg`). Cv: mean of Cv/(Cp - gamma T) - 1
over the rows in each range (from its lower end, below its upper end, 300K
included). theta0: Debye temperature at 0K, from the E^2 law at the first
point of the curve (as NCrystal extends it):

| VDOS | theta0 | Cv 4-10K | 10-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 250K | | | | | | | | | | |
| fit to Woods and elastic constants (proposed) | 256K | -7.1% | -10.1% | -1.6% | +0.4% | +1.0% | +2.0% | -11.4% | -3.0% | -0.7% | +0.6% |
| Woods, general model as printed | 247K | -1.2% | -11.8% | -1.9% | +0.6% | +1.1% | +2.0% | -13.2% | -3.6% | -0.7% | +0.6% |
| third-neighbour fit | 258K | -13.6% | -25.8% | -11.5% | -2.9% | -0.1% | +1.7% | -27.3% | -14.3% | -6.7% | -2.3% |
| MACE-OMAT-0 | 185K | +115% | +29.4% | +10.1% | +4.5% | +2.3% | +2.4% | +33.3% | +12.8% | +7.4% | +4.3% |
| SevenNet-MF-ompa, OMat24 head | 196K | +101% | +33.7% | +10.8% | +4.6% | +2.3% | +2.4% | +37.5% | +13.9% | +7.8% | +4.5% |

The Debye temperature from the measured Cp - gamma T falls from 250K at
0K to 232K at 10K, 224K at 20K and 222K at 25 to 30K, and is 228K from 60
to 100K. That of the proposal is 253K at 5K, 246K at 10K, 229K at 20K and
226 to 227K from 25 to 100K: from 20K on it is within 2.6% of the measured
one (within 1% from 40 to 100K), below 15K it lacks low energy modes. The theta0 of the elastic
constants at 0K (264K, Featherston and Neighbours) is above the
calorimetric 250K too (their Table VII gives 261.9K against 231 to 255K
from calorimetry). The general model of Woods as printed has the right
theta0 (247K) only through its too small c44. The rows from 4 to 8K
scatter by about 6% in the lattice part, from the three digits of the
table. The third-neighbour fit is far too stiff below 60K, the potentials
too soft.

Above 150K the Cv of all candidates is above Cp - gamma T, by 1.7 to 2.4%
from 200 to 300K, an excess that Cp - Cv only enlarges. Cp - Cv = T V
beta^2 K is 0.05, 0.14 and 0.25 J/(K mol) at 100, 200 and 300K (0.25, 0.58
and 0.97% of Cp), with the linear expansion 5.2, 6.1 and 6.6e-6/K of NBS
Monograph 29 (Table 2.1, p. 8) and K = (c11 + 2 c12)/3 = 191.9 GPa from the
elastic constants of Featherston and Neighbours at 300K. A constant gamma
removes too much there: the enhancement 1 + lambda of the electronic heat
capacity at low temperatures (lambda = 0.78 from tunnelling, 0.86
calculated, Savrasov and Savrasov 1996) fades above the Debye temperature.
With gamma/(1 + lambda) the lattice part is 1.3% higher at 100K, 2.2% at
200K and 3.2% at 300K, which roughly covers both. So from 150 to 300K the
data do not tell the candidates apart (they differ by 0.7%).

Heat capacity and entropy against NIST-JANAF, with gamma T subtracted
(gamma = 5.84 mJ/(K^2 mol)). NIST-JANAF is 1.7% below Corruccini and
Gniewek at 100K, 0.7% at 200K and 1.0% at 298K in entropy (41.47 against
41.91 J/(K mol)):

| VDOS | Cv 100K | Cv 298K | S 100K | S 298K | S 1000K |
|---|---|---|---|---|---|
| fit to Woods and elastic constants (proposed) | +2.0% | +2.9% | +1.3% | +1.8% | +3.7% |
| Woods, general model as printed | +2.2% | +2.9% | +1.3% | +1.8% | +3.7% |
| third-neighbour fit | +0.2% | +2.7% | -4.8% | -1.1% | +2.0% |
| MACE-OMAT-0 | +4.3% | +3.2% | +9.6% | +5.5% | +5.9% |
| SevenNet-MF-ompa, OMat24 head | +4.4% | +3.2% | +10.0% | +5.7% | +6.0% |

The Debye temperatures from the evaluated entropy rise from 229K at 100K
to 234K at 298K and 251K at 1000K, those of the proposal are 227K
throughout, of the third-neighbour fit 238K, of the potentials 213K. Above
room temperature Cv is further above Cp - gamma T (12.6% at 1000K for
all): a constant gamma removes too much there, so these points do not test
the phonons.

![Heat capacity and entropy](results/plots/heatcapacity.svg)

![Heat capacity below 300K](results/plots/lowtemp.svg)

### Choice

Proposed: the seventh-neighbour model fitted to the dispersion of Woods
and the elastic constants of Featherston and Neighbours at 300K. It
reproduces the measured frequencies about within their errors (chi^2 per
mode 0.94, per degree of freedom 1.36) and the elastic constants, and it is the closest to the measured
heat capacity from 10 to 100K and to the integrated entropy (within 0.7%
from 100 to 298K). It replaces the third-neighbour fit, which agrees with
the B of Butt et al. but departs by 9.4% from the measured dispersion and
by 26% from the heat capacity from 10 to 30K. The msd of the proposal is
8.1% above that B (2.6 standard deviations), but all three models fitted
to the measured dispersion give 0.00436 to 0.00439 Aa^2, so the dispersion
does not support the single X-ray value.
Below 15K the proposal still lacks low energy modes (Cv 7% low from 4 to
10K, 10% from 10 to 30K).
No potential agrees with the measurements, so none is proposed. A decision
for the maintainer (`open.json`).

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

Total cross sections at 293.15K (the candidates change the total of the
polycrystal by at most 0.2%, and without Bragg scattering up to 4.6% for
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

At 293.15K and 1 Aa: absorption 11.46 barn, Bragg 4.23 barn, inelastic
1.61 barn, incoherent elastic 0.007 barn.

`results/datalib/` (checked with `ncdatalibtool check -n biome` in a clone
of ncrystal-datalib): total cross sections (Schmunk, Evans, Christensen,
others on request), heat capacity from 4 to 200K (Corruccini and Gniewek
1960, NIST-JANAF as calculated, ending where Cp - Cv, 0.6% of Cp at 200K,
is as large as the differences between the candidates) and entropy (integrated from Corruccini and
Gniewek and NIST-JANAF, both as calculated),
msd (Butt et al., and Sears and Shelley as calculated), vdos without data,
and the dispersion (Table I of Woods, sound velocities of Featherston and
Neighbours at 300K, the branches of the proposal, and on request those of
the general model of Woods as printed, of the third-neighbour fit and of
MACE-OMAT-0). The files of the other candidates are all on request.

## Limits

- Absorption as 1/v: 2% too low at 0.1 eV, 16% at 0.5 eV, 42% at 1 eV.
- One harmonic spectrum at all temperatures, fitted to data at room
  temperature, so the msd at high temperatures, where the phonons soften,
  is likely too low. The evaluated entropy can not tell by how much: its
  Debye temperatures rise from 229K at 100K to 251K at 1000K, likely as a
  constant gamma overestimates the electronic entropy when hot.
- The long-range force constants are a fit to frequencies along three
  directions (Woods warns that unobserved modes of such models are
  uncertain). Below 15K the curve lacks low energy modes (Cv 7% below the
  measured heat capacity from 4 to 10K, 10% from 10 to 30K), so
  displacements and inelastic scattering at low temperatures are somewhat
  underestimated.
- The msd at 293K is 8% above the single X-ray value recommended by Butt
  et al. 1988.
- Inelastic scattering in the incoherent approximation (Ta scatters
  almost only coherently, 6.0 of 6.01 barn).

## Open issues

- The choice of the VDOS (`open.json`): the measured dispersion against
  the B of Butt et al., and the low energy modes missing below 15K.
- The 1/v absorption (`open.json`), which the energy dependent absorption
  from ENDF-8 resonances being added to NCrystal would remove.
- The cell (`open.json`).

## References

- M. H. Mueller, Scripta Metall. 11 (1977) 693,
  https://doi.org/10.1016/0036-9748(77)90141-7, COD 1541266.
- R. W. G. Wyckoff, Crystal Structures 1 (1963), COD 9008552.
- A. D. B. Woods, Phys. Rev. 136 (1964) A781,
  https://doi.org/10.1103/PhysRev.136.A781
- S. Y. Savrasov and D. Y. Savrasov, Phys. Rev. B 54 (1996) 16487,
  https://doi.org/10.1103/PhysRevB.54.16487 (arXiv cond-mat/9604124).
- A. P. Thompson, L. P. Swiler, C. R. Trott, S. M. Foiles and G. J.
  Tucker, J. Comput. Phys. 285 (2015) 316,
  https://doi.org/10.1016/j.jcp.2014.12.018 (arXiv 1409.3880).
- F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324,
  https://doi.org/10.1103/PhysRev.130.1324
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
