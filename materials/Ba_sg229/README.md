# Ba_sg229

## Summary

- **Data file** (`results/Ba_sg229.ncmat`, unchanged from the earlier
  work): Debye model of 89.6K fitted to the Debye-Waller factors that Peng
  et al. 1996 calculated from a spectrum of the phonons measured by Mizuki
  et al. 1985. It replaces the VDOS curve of NCrystal 4.4.6 (Oli 1988,
  calculated, digitised), whose msd at 293K is 1.9 times too large.
- **Proposed, not applied:** a VDOS calculated here from the
  seventh-neighbour force constants that Mizuki et al. 1985 fitted to the
  phonons they measured on single crystals at 295K
  (`output/Ba_sg229.ncmat`). It reproduces the measured dispersion within
  2.5% (rms) and gives a msd at 293.15K of 0.0367 Aa^2, 5.4% below the
  Debye model (whose Bragg cross section is 5.5% lower at 1 Aa and 3.1%
  at 2 Aa). Its entropy is 1.3% above the measured one at 298K (Debye
  model 2.9%). A decision for the maintainer (see Open issues).
- No total cross section of Ba metal at thermal energies, no Debye-Waller
  factor and no phonon spectrum of Ba has been measured. The msd, and so
  the Bragg intensities, rest on the dispersion. The candidates fitted to
  measured phonons (Debye model, force constants of Buchenau et al. 1984
  at 293K, proposal) differ by up to 6% in the msd at 293K, about what a
  systematic error of 3% in the measured phonon energies would make.
  Without Bragg scattering their total cross sections differ by at most
  2%.
- The phonons of Ba stiffen on cooling, so every room temperature
  spectrum has too much heat capacity at low temperatures: the proposal
  11% at 20K and 47% at 10K. The Debye-Waller factors at low temperatures
  hardly depend on it (Bragg cross sections at 20K within 1.9% at 1 Aa).
- Own DFPT (Quantum ESPRESSO, PBE, SG15, `output/Ba_sg229_dfpt.ncmat`):
  relaxed a=5.0188 Aa (5.000 Aa measured at 5K), no unstable modes,
  Debye temperature at 0K 113K (110.5(1.8)K from the heat capacity), and
  entropy at 298K within 0.1%. But its phonon energies are on average 4.5%
  above those measured at 295K (8.9% rms), so its msd at 293.15K (0.0326
  Aa^2 by the mode sum of the calculation, 0.0331 in its data file, up to
  4% more with converged settings) is 7 to 11% below the proposal. Not
  proposed.
- Epithermal total cross sections of Ba from BaF2 crystals (Koester et
  al. 1985) agree with the element data of NCrystal at 1.26 and 5.19 eV
  (within about 1 standard deviation, 1.0 at 5.19 eV). At 18.8 and 132
  eV they are 2 to 2.3 standard deviations higher (resonance
  scattering).
- Inputs: the tables of the publications used are in `input/` (written by
  `scripts/fetch.py`, transcribed as printed and checked against the page
  images).

## Review of the existing file

The file had a VDOS curve "at 295K" from B. A. Oli, "Microscopic theory
of the phonon frequencies in BCC barium", ICTP report IC/88/322 (1988),
a calculation (pseudopotential theory, Fig. 4 of the report), digitised,
with the low energy part forced to E^2 below 2.4 meV. The report compares
its frequencies with those measured by Mizuki et al. 1985 (Table 3): on
average 6% lower, from 29% lower to 19% higher. The curve ends at 9.2
meV. The header named the Debye temperature of 89.6K from Peng et al.
1996 as the "catalogued value", without using it.

The review found the dynamics clearly wrong:

| | file of NCrystal 4.4.6 | Debye model (`results/`) | proposal | reference |
| --- | --- | --- | --- | --- |
| msd at 280K [Aa^2] | 0.0674 | 0.0371 | 0.0351 | 0.0371 (Peng et al. 1996, calculated) |
| msd at 293K [Aa^2] | 0.0706 | 0.0388 | 0.0367 | 0.0385 (Sears and Shelley 1991, calculated) |
| entropy at 298.15K | +8.4% | +2.9% | +1.3% | Alcock et al. 1993 |
| Debye temperature from the entropy at 298.15K | 78.2K | 89.6K | 93.2K | 96.2K (Alcock et al. 1993) |

Structure: the file has a=5.025 Aa from Wyckoff 1963 (COD 9008529, "300K",
via AMCSD 0011207). Other values:

| Source | T | a [Aa] | volume per atom [Aa^3] |
| --- | --- | --- | --- |
| COD 9008529 (Wyckoff 1963), file | 300K | 5.025 | 63.44 |
| COD 9012729 (Hirst, King and Kanda 1956, J. Phys. Chem. 60, 302) | 25C | 5.013 | 62.99 |
| Pearson's Handbook, adopted by Alcock et al. 1993 (Table 1-1) | 298K | 5.013 | 62.99 |
| COD 9008528 (Wyckoff 1963) | 5K | 5.000 | 62.50 |
| ACWF all-electron PBE (Bosoni et al. 2024) | static | 5.0214 | 63.31 |
| mp-122 (Materials Project, DFT) | | Cmcm, near bcc | 65.00 |

The 0.24% between the two room temperature values is not enough to
replace the cell (the source of the value of Wyckoff is not known here),
so the cell is kept, and COD 9012729 is listed as compatible. mp-122 is
not bcc (a slightly distorted Cmcm cell with 2.5% more volume) and is not
listed.

Phase range: bcc Ba is the stable phase at normal pressure from 0K to the
melting point at 1000K (Alcock et al. 1993). The NIST-JANAF table Ba-002
has alpha, beta and gamma phases with transitions at 582 and 768K, which
the review of Alcock et al. does not adopt (they come from early,
impure samples). JANAF agrees with Alcock et al. below 300K (S(298.15K)
62.475 against 62.352 J/(K mol)), and is not used here.

## Sources

- J. Mizuki, Y. Chen, K.-M. Ho and C. Stassis, Phys. Rev. B 32 (1985)
  666, https://doi.org/10.1103/PhysRevB.32.666: phonon frequencies of bcc
  Ba single crystals at 295K (Table I, `input/mizuki1985_table1.csv`) and
  the force constants of their seventh-neighbour Born-von Karman fit
  (Table II, `input/mizuki1985_table2.csv`). The only measured dispersion
  of Ba.
- U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. Oehlinger,
  Phys. Rev. B 30 (1984) 3502, https://doi.org/10.1103/PhysRevB.30.3502:
  force constants of third-neighbour models fitted to time-of-flight
  spectra of polycrystals at 100 and 293K (Table III,
  `input/buchenau1984_table3.csv`), and elastic constants (Table I,
  `input/buchenau1984_table1.csv`). Their spectra are in figures only.
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 322 (1985) 105,
  https://doi.org/10.1007/BF01412022: epithermal total cross sections of
  natural Ba from BaF2 single crystals (Table 4,
  `input/koester1985_table4.csv`). Natural Ba is free of resonances only
  from 0 to 10 eV. They call earlier thermal and epithermal cross
  sections of natural Ba useless (their ref. 15).
- L. M. Roberts, Proc. Phys. Soc. B 70 (1957) 738,
  https://doi.org/10.1088/0370-1301/70/8/302: heat capacity from 1.5 to
  20K (Table 1, `input/roberts1957_table1.csv`), gamma=2.7(5)
  mJ/(K^2 mol), Debye temperature at 0K 110.5(1.8)K.
- G. T. Furukawa and S. Ishihara, NBS Report 10326 (National Bureau of
  Standards, 1970), ch. 2, https://doi.org/10.6028/NBS.RPT.10326 (free
  at https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/nbsreport10326.pdf):
  heat capacity, enthalpy and entropy from 18 to 370K (Table 6,
  `input/furukawa1970_table6.csv`), sample of 95.6 mol% Ba.
- C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22
  (1993) 1, https://doi.org/10.1063/1.555935 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555935.pdf): lattice parameter
  (Table 1-1), adopted Cp, enthalpy and entropy of Ba from 5 to 298.15K
  (Table 6-4, `input/alcock1993_table6-4.csv`), the smoothed heat
  capacities of Rakhmenkulov et al. 1976 (Table 6-14,
  `input/alcock1993_table6-14.csv`, the original was not read), melting
  point 1000K.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X (free copy at
  https://rengroup.lbl.gov/page5/assets/1996-ACTA-A2.pdf): Table 1, B of
  Ba from 85 to 280K, typed into `scripts/produce.py`, calculated from the
  phonon density of states compiled by Sears and Shelley 1991.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: Table 1, the coefficients of
  their Debye-Waller factor model for Ba (nu_m 2.28 THz, T_m 109K, f_-2
  4.429, f_2 0.471, typed into `scripts/plots.py`), from a spectrum of the
  force constants of Mizuki et al. 1985.
- B. A. Oli, ICTP report IC/88/322 (1988): the calculation behind the
  curve of NCrystal 4.4.6.
- Y. Chen, PhD thesis, Iowa State University (1986),
  https://doi.org/10.31274/rtd-180813-11893: LDA puts the cell of bcc Ba
  4% below the measured one (Table 1), hence PBE for the own calculation.
  It notes that the bulk modulus from the elastic constants of Mizuki et
  al. is a quarter of the measured one (10.5 GPa), as the longitudinal
  branch near q=0 could not be measured.
- S. Bosoni et al., Nat. Rev. Phys. 6 (2024) 45,
  https://doi.org/10.1038/s42254-023-00655-3, data at
  https://doi.org/10.24435/materialscloud:s4-3h (CC BY 4.0,
  `input/acwf_ae_pbe_ba.json`): the all-electron PBE equation of state of
  bcc Ba (average of WIEN2k and FLEUR), against which the pseudopotential
  is checked.
- COD 9008529, 9008528, 9012729 (CC0), mp-122 (CC BY 4.0), NIST-JANAF
  Ba-002, SG15 ONCV pseudopotential Ba_ONCV_PBE-1.2.upf (CC BY-SA 4.0).
- Phonons: phonondb has no entry for Ba, and the Materials Project has
  no phonons of mp-122.
- EXFOR: searched for `56-BA-` targets (all reactions below 1 eV, 106
  subentries) and "BARIUM". The only total cross sections of Ba metal at
  thermal energies are Havens 1952 (11361007, see Validation). 21992 has
  only enriched isotopes in BaCO3.

## Structure

bcc (Im-3m), Ba at (0,0,0), a=5.025 Aa, unchanged:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

What matters for neutron transport in Ba is the Debye-Waller factor of
the Bragg peaks (Ba scatters mostly coherently, b=5.07 fm, sigma_inc
0.15 b) and, beyond the Bragg cut-off at 7.1 Aa, absorption (4.9 b at 8
Aa) with a small inelastic part. Candidates (all from
`scripts/produce.py`, at 293.15K unless stated):

| | msd [Aa^2] | Bragg at 1 Aa, 2 Aa | dispersion rms | S(298K) | Cv at 10K, 20K |
| --- | --- | --- | --- | --- | --- |
| proposed: force constants of Mizuki et al. (295K) | 0.0367 | | 2.5% | +1.3% | +47%, +11% |
| Debye 89.6K (`results/`) | 0.0388 | -5.5%, -3.1% | | +2.9% | +38%, +18% |
| force constants of Buchenau et al. (293K) | 0.0345 | +6.6%, +3.6% | 12.7% | -0.7% | +27%, +3.9% |
| force constants of Buchenau et al. (100K) | 0.0314 | | 13.8% | -2.0% | +15%, -1.3% |
| own DFPT (PBE, a relaxed) | 0.0331 | +11%, +5.8% | 8.9% | +0.1% | +30%, +7.0% |
| NCrystal 4.4.6 (Oli 1988) | 0.0706 | -50%, -38% | | +8.4% | +143%, +34% |

Bragg cross sections are relative to the proposal (polycrystal, neutron
wavelength 1 and 2 Aa), the dispersion rms is over the 71 frequencies
measured by Mizuki et al., the entropy is relative to the adopted one of
Alcock et al. (electronic part gamma T removed, gamma=2.7 mJ/(K^2 mol))
and Cv relative to their Cp - gamma T. The DFPT row is that of its data
file, whose msd is 1.7% above the mode sum of the calculation (0.0326
Aa^2, Bragg cross sections +13.0% and +6.8%, see Own calculation).

![VDOS](results/plots/vdos.svg)

Phonon dispersion: Mizuki et al. measured the seven branches along
[xi00], [xixi0] and [xixixi] on single crystals at 295K (Table I) and
fitted a seventh-neighbour Born-von Karman model (Table II). Its branches
are within 2.5% rms (4.0% in L[xi00], the worst). The third-neighbour
models that Buchenau et al. fitted to time-of-flight spectra of
polycrystals are 12.7% (293K) and 13.8% (100K) away, worst in L[xi00]
(23% and 26%), up to 41% and 44% at single points. The own DFPT is 8.9% away,
4.5% higher on average, and also worst in L[xi00] (17.7%, from +38% at
xi=0.15 to +1% at 0.8, the other branches 2.5 to 5.4%).

L[xi00] near Gamma: the measured frequencies at xi=0.1 to 0.4 have
errors of 7 to 13%. The DFPT puts the branch 17 to 38% higher there, the
293K fit of Buchenau et al. 27 to 41% (2 to 4 times the errors). That
fit has c11=12.5 GPa and a bulk modulus of 9.5 GPa, the DFPT c11=12.0
and 7.2 GPa (8.6 GPa from its equation of state), against 10.5 GPa
measured (as quoted by Chen 1986). The force constants of Mizuki et al.
follow the measured points and give c11=8.1 GPa and 3.7 GPa. All this
points to measured L[xi00] frequencies near Gamma that are too low. These
modes weigh little
in the msd: the highest branch within 0.3 (2pi/a) of Gamma gives 4.7% of
the classical msd of the force constants of Mizuki et al., so even 25%
stiffer modes there would lower it by less than 2%.

Transverse modes: Buchenau et al. measured c'=2.29(10) and c44=9.5(5)
GPa at 293K near the Debye-Scherrer rings (Table I). The force constants
of Mizuki et al. give c'=3.33 and c44=10.1 GPa, those of Buchenau et al.
2.25 and 9.4 GPa, the DFPT 3.62 and 11.9 GPa. From the sound velocities,
the Debye temperature at 0K is 104.2K for the force constants of Mizuki
et al., 97.2 and 107.0K for those of Buchenau et al. at 293 and 100K, and
113.1K for the DFPT, against 110.5(1.8)K from the heat capacity (Roberts
1957). The 100K model of Buchenau et al. is only 4% stiffer than their
293K model, while the calorimetric Debye temperature rises from 96K
(entropy at 298K) to 110.5K at 0K.

![Dispersion](results/plots/dispersion.svg)

msd: Peng et al. 1996 calculated B of Ba from 85 to 280K from the
spectrum compiled by Sears and Shelley 1991, made from the same force
constants of Mizuki et al. The VDOS of those force constants calculated
here gives 5.4% less at 280K: the coefficients of Sears and Shelley
describe a softer spectrum than these force constants. The Debye model
of `results/` was fitted to Peng et al.:

![msd](results/plots/msd.svg)

Debye temperatures from the measured entropies and from the B factors of
Peng et al., and those of the proposal:

![Debye temperatures](results/plots/debye.svg)

The entropy gives 101K at 20 to 100K and 96.2K at 298.15K: the phonons
soften by about 5% on heating from 100 to 300K (the volume grows by 1.5%
from 5 to 300K, and the bcc lattice is soft). A spectrum for room
temperature cannot also match low temperatures. The proposal has 93.2K
from its entropy and 92.1K from its msd: the two differ for the same
spectrum, as the low transverse modes of bcc Ba weigh more in the msd
(mean of 1/E^2) than in the entropy (mean of ln E).

Heat capacity: Roberts 1957 (1.5 to 20K), Furukawa and Ishihara 1970
(from 18K) and Rakhmenkulov et al. 1976 (as quoted by Alcock et al.),
against the adopted values of Alcock et al. 1993. Roberts is 11% below
Alcock et al. at 5K and 12% below Furukawa and Ishihara at 20K (within
3% from 6 to 10K), so the heat capacity below 20K is uncertain by about
10%. All room temperature spectra have too much Cv at 5 to 20K, the
100K model of Buchenau et al. the least. Above 100K the measured Cp
exceeds any harmonic Cv by up to 9% at 298K. Cp - Cv from thermal
expansion is only 0.08 to 0.29 J/(K mol) there (mean expansion from the
cell at 5K to that at room temperature, 5.013 or 5.025 Aa, bulk modulus
10 GPa), uncertain by a factor of 2 or more: the remaining 2 J/(K mol)
is not explained (anharmonicity or impurities):

![Heat capacity](results/plots/heatcapacity.svg)

Trade-offs:

- Bragg intensities: the candidates fitted to measured phonons give msd at
  293K from 0.0345 (Buchenau et al.) to 0.0388 (Debye model fitted to Peng
  et al.), a spread of 12%, so their Bragg cross sections differ by 12% at
  1 Aa and 7% at 2 Aa. The proposal is in the middle and reproduces the
  only single crystal dispersion. A systematic error of 2.5% in the phonon
  energies (the rms deviation of the fit) would change the msd by 5%, so
  all three are within the uncertainty of the dispersion data. The own
  DFPT gives 0.0331 in its data file and 0.0326 by the mode sum of the
  calculation (Bragg cross sections 11% and 13% above the proposal at 1
  Aa):
  its phonons are 4.5% above the measured ones on average (over 71
  points), more than the median error of a point (3.2%). Converged
  settings would lower them by 1 to 2% and raise its msd by up to 4% (see
  Own calculation). The printed c'=(C11-C12)/2 of Mizuki et al. does not
  follow from their force constants (see Open issues).
- Inelastic scattering: without Bragg scattering the total cross sections
  of the candidates fitted to measured phonons differ by at most 2.1% (the
  DFPT by 3.4%, the curve of NCrystal 4.4.6 by 22%). All use the
  incoherent approximation, though 96% of the scattering of Ba is
  coherent. How large its error is for Ba is not known: no cross section
  of Ba has been measured off Bragg peaks. At 293K inelastic scattering is
  2.75 b of the 3.9 b total at 1 Aa and 0.56 b of 5.9 b at 4 Aa. Beyond
  the cut-off it is 0.37 b against 4.9 b absorption at 8 Aa (7% of the
  total).
- Heat capacity and entropy: near room temperature the entropy favours
  Buchenau et al. at 293K (-0.7%) slightly over the proposal (+1.3%). Both
  are within the spread of the measurements (Rakhmenkulov et al. are 2.2%
  above Alcock et al. in Cp at 298K). The DFPT matches the entropy at 298K
  best (+0.1%), but from 20 to 100K its Debye temperature from the entropy
  is 94 to 96K against 101K measured. Below 20K no spectrum matches (DFPT
  Cv +30% at 10K), and for transport the Debye-Waller factor at low
  temperatures is set by zero point motion, where the candidates agree
  within 1.9% (Bragg cross section at 20K and 1 Aa).

So the proposal is the VDOS of the force constants of Mizuki et al.
(`output/Ba_sg229.ncmat`). It is within the uncertainties of every
measurement that exists for Ba near room temperature, the dispersion
within 2.5% and the entropy within 1.3%. The Debye model of `results/`
(msd 5.7% larger) is within them too, apart from the dispersion it cannot
reproduce.

## Own calculation

The phonons of `output/Ba_sg229_dfpt.ncmat` come from `scripts/dft.py`
(slow script, about 6 hours on 4 cores), run with `ncdataprep run
Ba_sg229 --full`:

- Code: Quantum ESPRESSO 7.6 (pw.x, ph.x, q2r.x, conda-forge build,
  versions in `output/tools_dft.lock`), and phonopy for the analysis.
- Functional: PBE. LDA puts the cell of bcc Ba 4% below the measured one
  (Chen 1986, Table 1).
- Pseudopotential: SG15 ONCV norm-conserving Ba_ONCV_PBE-1.2 (5s, 5p and
  6s as valence, 10 electrons, CC BY-SA 4.0, `input/`). Its equation of
  state (60 Ry, 20x20x20 k-points, Marzari-Vanderbilt smearing of 0.02
  Ry, six cells from a=4.92 to 5.12 Aa, Birch-Murnaghan fit) gives
  V0=63.350 Aa^3 per atom, B=8.56 GPa and B'=2.86, against 63.305 Aa^3,
  8.69 GPa and 2.88 for the all-electron PBE of the ACWF set (Bosoni et
  al. 2024): volume within 0.07%, bulk modulus 1.5% low.
- Settings: 50 Ry cutoff, 16x16x16 k-points, Marzari-Vanderbilt smearing
  of 0.01 Ry.
- Convergence of the cell (SCF at a=5.02 Aa): pressure 0.09, 0.12, 0.13
  and 0.13 kbar at 40, 50, 60 and 80 Ry, and 0.09, 0.13, 0.13 and 0.13
  kbar with 12, 16, 20 and 24 k-points per axis. Smearing of 0.01, 0.02
  and 0.04 Ry gives -0.07, 0.13 and 1.29 kbar: 0.2 kbar is 0.08% in a.
- Convergence of the phonons (direct DFPT at N and at (1/4,0,0) 2pi/a,
  a=5.02 Aa): the soft T1 mode at N (along [1,-1,0], the c' branch) is
  the most sensitive. Against the settings used (0.737 THz): 70 Ry gives
  1.1% less, 24 k-points per axis 1.1% less, and with 24 k-points a
  smearing of 0.005 Ry is within 0.4% of 0.01 Ry. A smearing of 0.02 Ry
  gives 4.6% less. The other modes change by at most 0.8% (70 Ry) and
  0.1% (24 k-points). So converged settings would put the soft modes
  about 2% lower and the others within 1%, which would raise the msd at
  293K by up to 4% (it goes as 1/E^2 there). Settings converged that far
  would take about 5 times as long (a day and more on 4 cores).
- Cell: relaxed (static lattice, no zero point motion), a=5.0188 Aa: 0.38%
  above the one measured at 5K (5.000 Aa), between the two at room
  temperature (5.013 and 5.025 Aa), and 0.05% below the all-electron PBE
  value (5.0214 Aa).
- DFPT: 6x6x6 q-grid (16 irreducible wave vectors, tr2_ph 1e-16), force
  constants with q2r.x (zasr crystal), in `output/dfpt_fc.tar.xz` with the
  SCF input. No imaginary frequencies.
- q-grid check: direct DFPT at three wave vectors off the grid, (0.3,0,0),
  (0.3,0.3,0) and (0.35,0.15,0.15) 2pi/a, against the frequencies
  interpolated from the force constants: within 0.4%, apart from the soft
  T1 mode at (0.3,0.3,0), interpolated 1.5% high (0.6555 against 0.6459
  THz).
- Analysis: VDOS on a 141x141x141 mesh (`output/vdos_qe.txt`,
  `output/phonons.json`), used from 0.5 meV in the data file (from the
  default 2 meV, the E^2 extension below it makes the msd 3% larger).
  Even so the msd of the data file at 293.15K is 1.7% above that of the
  mode sum of the force constants on a 161x161x161 mesh (0.0326 Aa^2,
  within 0.4% from 101^3 to 161^3), from the Gaussian smoothing of the
  curve at the lowest energies. The msd in `output/phonons.json`
  (0.0321 Aa^2) is that of the coarser mesh of the analysis.

Results (numbers from `scripts/plots.py`, compared in Dynamics): msd
0.0035, 0.0116 and 0.0331 Aa^2 at 20, 100 and 293.15K (data file), 10%
below the proposal at 293.15K, 11% by the mode sum (0.0326 Aa^2, Bragg
cross sections 13.0% and 6.8% above the proposal at 1 and 2 Aa). Elastic constants from the slopes of the branches:
c11=12.0, c44=11.9 and c'=3.62 GPa, so a bulk modulus of 7.2 GPa against
8.6 GPa from the equation of state (only checked here at xi=0.3 and
beyond, the interpolation near Gamma may cause the difference). Debye
temperature at 0K 113.1K, against 110.5(1.8)K from the heat capacity
(Roberts 1957). Debye temperature from the entropy 93.8, 95.9 and 96.0K
at 20, 100 and 298.15K, against 101, 101 and 96.2K measured. Phonon
energies 8.9% (rms) from those measured by Mizuki et al., 4.5% higher on
average, worst in L[xi00] near Gamma (see Dynamics).

The calculation is harmonic for a static lattice. Converged further, its
phonons would be about 3% above the measured ones on average, and its
msd at 293.15K 7 to 11% below the proposal, about the msd of the force
constants of Buchenau et al. at 293K. It is not proposed: the proposal
reproduces the dispersion measured at 295K, where Ba is used, while a
harmonic calculation cannot follow the softening of Ba on heating.

## Validation

Total cross sections of the candidates at 293.15K, of polycrystals and
without Bragg scattering, and relative to the proposal:

![Cross sections](results/plots/xs.svg)

At eV energies: Koester et al. 1985 measured BaF2 single crystals and
give the total cross section per Ba atom (F subtracted). The data are
-0.1 and +1.0 standard deviations from the files at 1.26 and 5.19 eV,
and 2.0 and 2.3 standard deviations higher at 18.8 and 132 eV,
where natural Ba has resonances. EXFOR has one set of total cross
sections of Ba at thermal energies, Havens 1952 (subentry 11361007, 0.024
to 0.96 eV, "read from curve for BNL-325", no sample details). The values
(17 to 9.4 barn) are 2.4 to 3.9 times those of the files. At 1 eV a Ba
atom scatters about 3.3 barn and absorbs about 0.2 barn, so the data
cannot be of pure Ba (Ba reacts with air and water: a hydride or
hydroxide layer would explain it). Not used:

![Epithermal cross sections](results/plots/xs_epithermal.svg)

Delivered to ncrystal-datalib (`results/datalib/`): validation plots for
the proposal (total cross sections of Koester et al., heat capacity,
entropy, msd against Peng et al., VDOS without data, dispersion against
Mizuki et al.), with the Debye model and the DFPT curve as data files,
and on request the force constants of Buchenau et al. and the curve of
NCrystal 4.4.6. Literature data: `koester1985_ba`, `roberts1957_ba`,
`furukawa1970_ba`, `rakhmenkulov1976_ba`, `alcock1993_ba_entropy`,
`peng1996_ba` (calculated), `mizuki1985_ba`, and the branches of the
force constants `mizuki1985_ba_bvk` and `buchenau1984_ba_293k`
(calculated). The EXFOR subentry 21992009 (enriched isotopes in BaCO3),
used on the page of NCrystal 4.4.6, is left out. Checked with
`ncdatalibtool check` in a copy of ncrystal-datalib.

## Open issues

- Proposal (force constants of Mizuki et al.) or the Debye model of
  `results/`: for the maintainer (see Dynamics).
- Table II of Mizuki et al. prints (C11-C12)/2 = 0.04247e12 dyn/cm^2,
  but their force constants give 0.0333e12 (C11 and C44 agree with the
  printed values within 0.1%). The printed value would need C12 < 0. The
  files use the force constants.
- The source of a=5.025 Aa in Wyckoff 1963 (0.24% larger than Hirst et
  al. 1956).
