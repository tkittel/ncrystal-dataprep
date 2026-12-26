# Pb_sg225

## Summary

- **Data file** (`results/Pb_sg225.ncmat`): the cell and VDOS curve of
  NCrystal 4.4.7 (curve digitised from Fig. 1 of Gilat 1965), with an
  updated header. Its msd at 293.15K is 0.0237 Aa^2, 23% below the value
  recommended by Butt et al. 1988 (0.0306(9) Aa^2), and its entropy is 3.0%
  below the measured one at 298K.
- **Proposed, not applied** (`output/Pb_sg225.ncmat`): a VDOS calculated
  here from a Born-von Karman model with 12 neighbour shells (41 force
  constants), fitted to all 435 phonon frequencies at 80K of Table I of
  Stedman, Almqvist and Nilsson 1967 (2.0% rms, the accuracy they state),
  with the phonon energies scaled by 0.967 so that the harmonic entropy
  matches the measured one at 298.15K (NIST-JANAF, electronic part of
  Stedman et al. removed). The frequency shifts measured by Stedman et al.
  from 80 to 300K give 2.6%, the entropy 3.4%.
- msd at 293.15K: proposal 0.0272 Aa^2, 11% (3.9 standard deviations)
  below Butt et al., 1.6% above the model of Sears and Shelley 1991. No
  VDOS curve matches both Butt et al. and the entropy: scaled to Butt et
  al. (`output/Pb_sg225_butt.ncmat`) the entropy at 298K is 2.3% too high
  (1.5 J/(K mol)). The gap is a decision for the maintainer (see Open
  issues), and the two papers that bear on it are wanted.
- Bragg cross sections at 293.15K, against the proposal: NCrystal 4.4.7
  +14.4% at 1 Aa and +6.8% at 2 Aa, scaled to Butt et al. -11.2% and
  -6.0%. At 20K all candidates are within 2% at 1 Aa.
- Total cross sections hardly separate the candidates: in polycrystals
  Bragg and inelastic scattering compensate (within 0.1% from 30 to 100
  meV), and single crystal data (Grabcev et al. 1979, Zhitarev et al.
  1981) scatter by 10 to 15% around the candidates, within the limits of
  the incoherent approximation for a coherent scatterer.
- Lead stiffens on cooling: the proposal has a heat capacity 5% above the
  measured one at 15 and 20K and 17% at 10K. The unscaled fit at 80K
  (`output/Pb_sg225_80k.ncmat`) is within 1% from 15 to 50K but 1.3% low
  in entropy at 298K. Above 100K the proposal is within 0.8% of Cv from
  the measured Cp.
- No Materials Project or phonondb phonons exist for Pb, and no measured
  phonon spectrum is tabulated. No values were read off figures.

## Review of the existing file

The file had the cell of Wyckoff 1963 (AMCSD 0011154, the same entry as
COD 9008477, cited twice), the site 0 0 1/2 (equivalent to 0 0 0 by an
origin shift), and a VDOS curve digitised by T. Kittelmann from Fig. 1 of
G. Gilat, Solid State Commun. 3 (1965) 101. Gilat computed it from the
force constants of an eight-shell Born-von Karman model (his Table 1)
fitted to the dispersion measured at 100K by Brockhouse et al. 1962. The
curve and the force constants of Table 1 agree (msd at 293.15K 0.02367
against 0.02326 Aa^2, mean phonon energy 6.11 against 6.08 meV), so the
digitisation is sound. Against the frequencies at 80K of Stedman et al.
the force constants of Gilat are 3.0% too high on average (8.1% rms, up
to 25%), and their elastic constant c' is 8.7 GPa against 5.2 GPa of the
fit to Stedman et al.

| | NCrystal 4.4.7 | Gilat 1965 force constants | fit at 80K | proposal | scaled to Butt et al. | reference |
| --- | --- | --- | --- | --- | --- | --- |
| msd at 20K [Aa^2] | 0.00243 | 0.00240 | 0.00256 | 0.00268 | 0.00293 | |
| msd at 80K [Aa^2] | 0.00668 | 0.00657 | 0.00717 | 0.00765 | 0.00859 | |
| msd at 293.15K [Aa^2] | 0.02367 | 0.02326 | 0.02544 | 0.02721 | 0.03065 | 0.0306(9) (Butt et al. 1988), 0.0268 (Sears and Shelley 1991, calculated) |
| Bragg at 293.15K, 1 Aa, against the proposal | +14.4% | +16.2% | +6.7% | | -11.2% | |
| total without Bragg at 293.15K and 4 Aa, against the proposal | -9.2% | -10.3% | -4.5% | | +8.6% | |
| entropy at 298.15K [J/(K mol)] | 62.39 (-3.0%) | 62.45 (-2.9%) | 63.44 (-1.3%) | 64.27 (0.0%) | 65.75 (+2.3%) | 64.29 (NIST-JANAF minus 0.50 electronic) |
| entropy at 100K, against the measured one | -2.7% | -2.5% | +0.1% | +2.3% | +6.2% | NIST-JANAF |
| Cv at 10K against Cp - Ce | -6.4% | -6.6% | +7.3% | +16.9% | +35.1% | Stedman et al. 1967, Table III |
| Cv at 20K against Cp - Ce | -5.3% | -4.9% | +0.6% | +4.9% | +12.6% | |
| Cv at 300K against Cv - Ce | +0.5% | +0.5% | +0.5% | +0.6% | +0.6% | |
| frequencies at 80K, rms (mean) | | 8.1% (+3.0%) | 2.0% (0.0%) | 3.8% (-3.3%) | | Stedman et al. 1967, Table I |

Structure and header: the cell a=4.9505 Aa (COD 9008477) agrees with
Straumanis 1949 at 25C (COD 9012004, 4.95004 Aa, 0.01%) and is kept.
mp-20483 (PBE) has a=4.9895 Aa (0.8% larger) and is compatible. The site
is written as 0 0 0 (4a) as in the CIF. The title line, phase range (0 to
600.6K, the melting point of NIST-JANAF table Pb-002) and source of the
dynamics are added (docs/ncmat_style.md).

## Sources

- R. Stedman, L. Almqvist and G. Nilsson, Phys. Rev. 162 (1967) 549,
  https://doi.org/10.1103/PhysRev.162.549: phonon frequencies of Pb at
  80K over an irreducible part of the zone on a grid of 0.1 (2pi/a), 145
  wave vectors and 435 frequencies, measured ones in italics (Table I, p.
  551, `input/stedman1967_table1.csv`). Their frequency distributions are
  in figures only, with a formula for the low-frequency part (p. 552).
  Heat capacities (Table III, p. 557, `input/stedman1967_table3.csv`):
  harmonic Cv of their distribution, measured Cp - Ce compiled from van
  der Hoeven and Keesom 1965 (4K), NBS tables (10K), Meads, Forsythe and
  Giauque 1941 (15 to 300K) and Douglas and Dever 1954 (400 and 500K), the
  electronic Ce they adopt, and Cv - Ce from expansion and compressibility
  data. The constant of the measured frequency shifts (p. 557),
  a=4.8e-6 mol/J, relative shift -a times the change of the lattice
  thermal energy.
- R. Stedman, L. Almqvist, G. Nilsson and G. Raunio, Phys. Rev. 162
  (1967) 545, https://doi.org/10.1103/PhysRev.162.545: the measurements
  behind Table I. Its data at 300K are only in figures (Figs. 1 and 3),
  not used.
- G. Gilat, Solid State Commun. 3 (1965) 101,
  https://doi.org/10.1016/0038-1098(65)90232-2: force constants of the
  eight-shell model (Table 1, p. 102, `input/gilat1965_table1.csv`), and
  the curve of NCrystal 4.4.7 (Fig. 1).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: recommended B of
  Pb at 293K, 2.42(7) Aa^2 (Table 1), from a compilation of diffraction
  measurements.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: coefficients of the msd model
  of Pb (Table 1: nu_m 2.22 THz, T_m 107K, f_-2 4.439, f_2 0.456), from
  the distribution of Stedman et al. at 80K.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X: B of Pb from 1 to
  600K with the model of Sears and Shelley (supplement, IUCr deposit
  ZH0008, Table 1, `input/peng1996_table1_pb.csv`).
- NIST-JANAF table Pb-002 (M. W. Chase 1998,
  https://doi.org/10.18434/T42S31): Cp and S of crystalline Pb from 100 to
  600K. Its Cp equals Stedman et al. (Cp - Ce + Ce) at 100, 200 and 300K
  to 0.1%.
- EXFOR (total cross sections of solid Pb): 14141002 (Muhrer et al.
  2007, blocks), 13761010 (Harvey et al. 1977, single crystal),
  30528007 (Grabcev et al. 1979, single crystal), 41323008 (Zhitarev et
  al. 1981, single crystal), 11361009 and 14692003 (Havens 1952 and 1947),
  20756002 and 20756006 (Kanda et al. 1976), 32912002 (Xue et al. 2024),
  22104002, 22716005, 20603006 (Koester and Waschkowski), 11947005 (Wood
  1956), and 11782007 (Palevsky et al. 1955, not used, see Validation).
- Structures: COD 9008477 (Wyckoff 1963), COD 9012004 (Straumanis 1949),
  mp-20483. All in `input/`, written by `scripts/fetch.py`.

The three tables were transcribed from page images and checked against
the page (all values with second differences out of line with the
branches were confirmed as printed, e.g. (1,5,9) 1202, (0,7,7) 1212,
(0,6,8) 1218 and 1184). In Gilat's Table 1 the last component of the
seventh shell (3,2,1) is hand-written as zeta, <x,y> = 17 dyn/cm: that
shell has six independent components, so it can only be xy. The signs of
beta_1 = -1110 and beta_5 = -450 were confirmed.

## Dynamics

Pb is strongly anharmonic: its phonons soften by 2.6% from 80 to 300K
(Stedman et al., measured shifts), and the measured entropy implies 3.4%
at 298K, 5.6% at 400K and 10.3% at 600K against the fit at 80K (with the
electronic entropy of Table III of Stedman et al., 0.50 J/(K mol) at
298K). With gamma T (gamma 3.0e-3 J/(K^2 mol), the low temperature value, Ce
of Table III at 10K) the
electronic entropy would be 0.89 J/(K mol) and the softening 1.8%, but
the low temperature gamma is enhanced by the electron-phonon interaction,
which fades above the Debye temperature, as Stedman et al. assume (Ce
1.5e-3 T above 50K). Plot: `results/plots/softening.svg`.

A single VDOS cannot follow this, so the temperature it is made for is a
choice. Lead is mostly used near room temperature (shielding, collimators,
filters), and the Debye-Waller factors at low temperatures are set by zero
point motion and change little with the scaling (msd at 20K of the
proposal 5% above the fit at 80K, Bragg within 1% at 1 Aa), so the
proposal is scaled to 298K. The scaling by entropy (0.967) and by the
measured frequency shifts (0.974) differ by 0.7%. The entropy is preferred
as it is a direct measurement of the spectrum at that temperature.

Candidates (all VDOS curves from force constants via `scripts/bvk.py`,
unchanged from materials/Ba_sg229, on a 128^3 mesh):

- **Proposal** (`output/Pb_sg225.ncmat`): fit at 80K scaled by 0.967.
- Fit at 80K unscaled (`output/Pb_sg225_80k.ncmat`): best at low
  temperatures (heat capacity within 1% from 15 to 50K, +7% at 10K, where
  phonons stiffen further), entropy 1.3% low at 298K.
- Scaled to Butt et al. (`output/Pb_sg225_butt.ncmat`, factor 0.911):
  msd 0.0306 Aa^2 at 293K, but entropy 2.3% high at 298K and 6.2% at
  100K, and phonon energies 9% below those measured at 80K.
- Force constants of Gilat 1965 (`output/Pb_sg225_gilat.ncmat`): as the
  curve of NCrystal 4.4.7.
- NCrystal 4.4.7 (`results/Pb_sg225.ncmat`, copy in
  `output/Pb_sg225_digitised.ncmat`).

Dispersion: `results/plots/dispersion.svg`. The fit at 80K is within 2.0%
rms of Table I (2.3% for the measured values, 1.7% for the interpolated
ones), the largest deviation +7.2% at X for L. Its elastic constants are
c11 58.3, c44 17.8 and c' 5.22 GPa, its Debye temperature at 0K from the
sound velocities 104.2K (Stedman et al. 103.5K from their distribution).
Its Cv is within 0.3% of the harmonic Cv of Stedman et al. (C_calc of
Table III) above 30K, 2.2% above at 10K, and its weight below 2.6 meV
(3.0% of the modes) is within 5% of their low-frequency formula (3.2%).

The moments of the fit at 80K against Sears and Shelley 1991 (nu_m 2.22
THz): <(nu_m/nu)^2> 4.19 against 4.439, <nu_m/nu> 1.81 against 1.836,
<(nu/nu_m)^2> 0.459 against 0.456. Both come from the same distribution
of Stedman et al. at 80K, but f_-2 of Sears and Shelley is 6% higher,
which is why their msd (0.0268 at 293K, Peng et al. 1996 0.0269) is 5%
above that of the fit at 80K, and about equal to the proposal. Not
confirmed as a misprint: their value may come from a reading of the
figures of Stedman et al.

msd: `results/plots/msd.svg`. The proposal is 11% below Butt et al. at
293K. Quasi-harmonic softening consistent with the entropy cannot close
this gap: to reach 0.0306 Aa^2 the energies must be 9% below those at
80K, three times the measured shift. What is left (10 to 13%) would have
to be explicit anharmonic terms of the Debye-Waller factor beyond the
quasi-harmonic one (large in Pb, see Day, Mullen and Shukla 1995, wanted)
or a systematic error of the diffraction data (the single sources behind
Butt et al. are not given there: Lisher 1976, wanted, is a candidate).
The model of Sears and Shelley (from the same 80K distribution) is 12%
below Butt et al. too, and Butt et al. themselves note measured B 7 to 20%
above that model for several soft metals, Pb among them.

Heat capacity: `results/plots/heatcapacity.svg`. Above 100K Cp - Ce
exceeds Cv by thermal expansion (Cp - Cv 1.71 J/(K mol) at 300K in Table
III), and Cv of all curves is within 0.8% of Cv - Ce derived from the
measured Cp. Stedman et al. note that Douglas and Dever find the Cp of
Meads et al. near 300K too high (26.49 against 26.85 J/(K mol)), so the
measured Cp there is uncertain by about 1.3%. The difference of the
calc and expt columns of (Cp - Ce) - (Cv - Ce) in Table III is in the
paper itself.

Entropy: the proposal matches by construction at 298K, is 2.3% high at
100K and 2.1% low at 600K.

Trade-offs: inelastic scattering uses the incoherent approximation,
although Pb scatters almost only coherently (coherent 11.115 b, incoherent
0.003 b), so cross sections below the Bragg cut-off (2.5 meV) and of
single crystals off Bragg peaks are approximate whatever the VDOS. The
temperature dependence of the msd beyond the quasi-harmonic scaling is
not described.

## Own calculation

`scripts/fit.py` (slow) fits a general Born-von Karman model of the fcc
lattice with the 12 nearest neighbour shells, up to (4,4,0)a/2: for each
shell the components of the force constant matrix allowed by the
symmetry of the bond (41 in all), found by projecting onto the matrices
invariant under the operations that keep the bond. The model frequencies
at the 145 wave vectors of Table I of Stedman et al., sorted, are fitted
to the sorted table values by least squares of the relative deviations
(unweighted), starting from the eight-shell force constants of Gilat
1965. The result is in `output/stedman_fc.json`. Fits with 6, 8, 10, 14
and 16 shells give rms 3.3, 2.9, 2.2, 1.7 and 1.6%: from 10 shells on,
the msd at 293.15K (0.0254 Aa^2), mean energy (5.88 meV) and entropy at
298K (63.43 to 63.44 J/(K mol)) are stable to 0.5%, so 12 shells were
taken, at the 2% accuracy that Stedman et al. state. Interpolated values
of Table I come from the authors' own model and are fitted like the
measured ones (both reproduce within 2.3%).

`scripts/produce.py` computes the VDOS on a 128^3 mesh (with bvk.curve),
and the scaling factors: entropy at 298.15K of NIST-JANAF minus the
electronic entropy integrated from Ce of Table III (0.967), and the msd
of Butt et al. (0.911). `scripts/plots.py` makes the plots and prints all
numbers quoted here.

A DFPT calculation would not settle the open question. The dispersion is
measured to 2%, better than DFPT does for Pb (spin-orbit coupling changes
its phonons markedly and must be included), and DFPT is harmonic at 0K,
while the question is the anharmonic msd at room temperature. That would
need temperature dependent methods (molecular dynamics with spin-orbit
coupling, e.g. TDEP or SSCHA), weeks on 4 cores for a supercell of 100
atoms. A plain DFPT with spin-orbit coupling (1 atom, q-grid 8x8x8, k-grid
24x24x24) would take about one to two days on 4 cores.

## Validation

Plots in `results/plots/`: `xs.svg` (candidates, polycrystal and without
Bragg), `xs_exfor.svg` (measured over the proposal), `xs_cold.svg`
(below the Bragg cut-off), `structures.svg`, `vdos.svg`.

- Polycrystals: thick samples of cast lead have large grains (extinction):
  below 0.1 eV Havens 1947 and 1952 are 44% below the proposal (median),
  Kanda et al. 1976 27%, Muhrer et al. 2007 4% from 5 to 30 meV. From 30
  to 100 meV Muhrer et al. are 2% above all candidates alike. Above 0.1
  eV Muhrer et al., Xue et al., Waschkowski and Koester and Wood are 2 to
  3% above, Havens 1952 2% below, Kanda et al. 6 to 11% below (not a
  matter of the phonons, see triage).
- Single crystals against bragg=0: Grabcev et al. 1979 at 297K on average
  1% below the proposal, 8% above NCrystal 4.4.7, 8% below the curve
  scaled to Butt et al. (8 to 11% below the proposal from 2 to 4 meV, 0
  to 8% above from 5 to 25 meV, 9 to 13% below from 33 to 84 meV).
  Zhitarev et al. 1981 (0.19 to 0.48 meV, 295K) 3 to 16% above the
  proposal, 1 to 14% above the curve scaled to Butt et al. Harvey et al.
  1977 (orientation not given) are 20 to 47% above all candidates below
  0.1 eV (medians), with Bragg peaks.
- Palevsky et al. 1955 (EXFOR 11782007, a private communication, cold
  neutrons at 109, 296 and 573K) is not used: at 296K it gives 1.98 b at
  0.18 meV and 1.72 b at 0.22 meV, no more than the absorption cross
  section of Pb alone (2.0 and 1.8 b), and no Bragg edge at 2.5 meV.
- Muhrer et al. below the Bragg cut-off (3.8 and 7.6 cm blocks) are 10 to
  27% below the proposal, not used for the choice (thick samples).

ncrystal-datalib: `results/datalib/` (validation/Pb_sg225.toml, eight
literature sets, three data files) with plots of total cross sections
(polycrystals, single crystals), heat capacity, entropy, msd, VDOS (no
data) and dispersion. Checked in a clone with `ncdatalibtool check`.
EXFOR 22104002 and 22716005 have columns that ncdatalibtool does not
read (EN-RSL-FW, ASSUM1 to ASSUM4) and are left out there.

## Digitising

None. No values were read off figures.

## Open issues

- Choice of the proposal (msd at 293K 0.0272 Aa^2, entropy matched)
  against a curve scaled to Butt et al. (0.0306 Aa^2, entropy 2.3% too
  high). See open.json.
- Lisher 1976 and Day, Mullen and Shukla 1995 are wanted for that choice.
- Sears and Shelley 1991: f_-2 for Pb 6% above the moment of the
  frequency distribution they cite.
