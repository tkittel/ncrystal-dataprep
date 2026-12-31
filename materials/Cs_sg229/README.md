# Cs_sg229

A new material: caesium in its bcc structure, requested for McStas (its
powder examples), the last alkali metal missing from the library.

## Summary

`results/Cs_sg229.ncmat`, a new file:

- **Structure** bcc (Im-3m), a=6.067 Aa, the X-ray cell at 78K of
  Barrett 1956 (COD 9011011), stated as such in the header. No measured
  cell near room temperature is held: there the cell is about 1.6%
  larger (estimated), so the density at room temperature is about 5%
  too high and Bragg edges 1.6% too short ((110) at 8.58 Aa). Cs melts
  at 301.6K, so the file applies from 0 to 301.6K.
- **VDOS** from own DFPT (Quantum ESPRESSO, PBE, SG15) at a=6.160 Aa,
  where PBE gives zero pressure, with its energies scaled by 0.906 to
  match the entropy of Alcock et al. 1994 at 298.15K (an empirical
  correction, see Dynamics). The unscaled curve fits the evaluated heat
  capacity within 3.6% and the entropy within 1.2% up to 100K, but Cs
  softens strongly towards its melting point: at 298K the entropy
  implies 10% lower energies, and from 77 to 295K its msd is 16 to 19%
  below that from the measured phonons of Nuecker and Buchenau 1985
  (via Peng et al. 1996). The scaled curve is within 2.2% of it at all
  these temperatures, but 5 to 10% too soft below 200K by the entropy.
  The choice is a question for the maintainer (`open.json`).
- No uij (cubic site). Total cross sections: absorption dominates (29.0 b
  at 25.3 meV against 3.8 b scattering), and the file is within 3% of
  Hickman 1965 below 0.8 eV.

Candidates on the validation page: the unscaled DFPT curve, the same
calculation at the measured cell at 5K, and harmonic phonons of the
machine-learned potentials SevenNet-omat and MACE-MPA-0. All calculated
spectra are too stiff near room temperature.

## Review of the existing file

None: NCrystal 4.4.6 has no Cs file. phonondb has no entry for Cs, and
the Materials Project phonons of mp-1 are unstable (see Dynamics).

## Sources

- COD 9011011, 9011010, 9008533, 9008532 (CC0): Cs in its bcc structure
  at 78 and 5K, all from Barrett 1956. The other Cs entries of COD are
  phases at high pressure (fcc Cs-II, Cs-IV to Cs-VI).
- C. S. Barrett, "X-ray study of the alkali metals at low temperatures",
  Acta Cryst. 9 (1956) 671, https://doi.org/10.1107/S0365110X56001790:
  a=6.067(2) Aa at 78K (average of six values from 6.054 to 6.079) and
  6.045(2) Aa at 5K, no transformation on cooling.
- Materials Project mp-1 (CC BY 4.0): CIF (PBE, a=6.257 Aa), and force
  constants (pheasy, 3x3x3 supercell of 27 atoms, a=6.011 Aa, stability
  class "gamma_artifact", 21% of its DOS imaginary).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): adopted Cp and entropy
  of Cs from 5 to 298.15K (Table 6.5, from the calorimetry of Lien and
  Phillips 1964, Martin 1970 and Filby and Martin 1965, values typed into
  `scripts/plots.py` from the text of the reprint and checked against the
  page image), electronic heat capacity gamma=3.60(10) mJ/(K^2 mol), Debye
  temperature at 0K 40.0(10)K (Table 6.1) and melting point 301.6(1)K
  (Table 6.3). Its Table 1.1 gives a=6.465 Aa at 298K for bcc Cs: that is
  the cell of fcc Cs-II at 2.3 GPa (Weir et al. 1971, COD 9012722), not of
  bcc Cs (see Open issues).
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: a model of the Debye-Waller
  factor with moments of the VDOS of Nuecker and Buchenau 1985 (Table 1,
  Cs coefficients typed into `scripts/plots.py`). Not a measurement, but
  the only numbers of the measured phonons of Cs held.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
  factors and absorptive scattering factors of elemental crystals", Acta
  Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X: B of
  Cs from 75 to 295K calculated from the VDOS of Sears and Shelley
  (Table 36, typed into `scripts/plots.py`). Not independent of Sears and
  Shelley.
- NIST-JANAF table Cs-002 (Cs, crystal), Cp.
- EXFOR 12004002: J. B. Hickman, total cross section of Cs from 0.016 to
  4.4 eV (parallel slit chopper, 1965). EXFOR 12087002: A. Brazos, total
  cross section from 0.028 to 0.3 eV (crystal spectrometer, 1966). EXFOR
  has no sample description or temperature for either.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'55-CS-(0|133)\('` with `--emax 1` (15 subentries),
  `'55-CS-' --process '' --emax 1` (62: scattering lengths, absorption,
  resonance parameters, transmissions of CsF and of Cs in the resonance
  region), `'CESIUM' --process ''` (16: also CsI and CsCl, Landon 1954).
  Hickman and Brazos are the only total cross sections of Cs metal in the
  thermal range.
- Phonons: phonondb has no entry for Cs (elemental metals are absent).
  Own DFPT (`scripts/dft.py`) and three machine-learned potentials
  (`scripts/mlip.py`), see Own calculation.
- Not held (closed access, in `open.json`): Nuecker and Buchenau 1985
  (the measured phonons and VDOS), Mizuki and Stassis 1986 (the phonon
  dispersion of single crystals at 280K), Anderson and Swenson 1985 (the
  volume of Cs at room temperature). Landolt-Boernstein III/13a (1981,
  held) has no phonons of Cs.

## Structure

bcc (Im-3m), Cs at (0,0,0). Barrett 1956 measured a=6.067(2) Aa at 78K
(six values from 6.054 to 6.079 Aa) and 6.045(2) Aa at 5K, and found no
transformation of Cs on cooling or cold work (unlike Li and Na). The
78K cell is used: it is measured, and nearer the temperatures of use
than the 5K one. Cells at room temperature are not in COD, nor in any
held source:

- Table 1.1 of Alcock et al. 1994 (from Pearson's handbook) gives 6.465
  Aa at 298K: the cell of fcc Cs-II at 2.3 GPa (Weir et al. 1971, COD
  9012722), checked on the page image. An upstream error (`open.json`).
- arXiv:1703.03972 quotes 6.178 Aa, citing Takemura et al. 1982 (not
  held).
- A Grueneisen estimate from the heat content between 78 and 293K
  (5826 J/mol from Table 6.5 of Alcock et al., gamma=1.14 from the
  abstract of Anderson and Swenson 1985, bulk modulus 1.6 to 2.0 GPa, a
  range about the 1.95 GPa of the all-electron PBE equation of state below,
  as no measured value was read) gives dV/V=4.9 to 6.2%, a=6.165 to 6.189
  Aa at 293K.

So at room temperature the cell of the file is about 1.6% too small.
Anderson and Swenson 1985 (closed access) would give the volume at 295K,
as for K_sg229 (`papers_wanted`). Bragg cross sections of the structures
compared (mp-1 is the PBE cell, 3% larger than the 78K one):

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

No measured phonons of Cs are held: Nuecker and Buchenau 1985 (time of
flight on polycrystals at 50, 100 and 290K, with Born-von Karman fits)
and Mizuki and Stassis 1986 (single crystals at 280K) are closed access
(`papers_wanted`), and Landolt-Boernstein III/13a (1981) has no Cs. So no
Born-von Karman fit to measured phonons was possible. The only numbers of
measured phonons held are the moments of one spectrum of Nuecker and
Buchenau compiled by Sears and Shelley 1991 (temperature not stated):
largest frequency 1.09 THz (4.51 meV), and from them the B of Peng et
al. 1996. The candidates are calculated, and judged against those
moments and against the evaluated heat capacity and entropy of Alcock et
al. 1994 (gamma=3.60 mJ/(K^2 mol) subtracted).

### Own calculation

`scripts/dft.py`: DFPT with Quantum ESPRESSO 7.6 (`ncdataprep.qe`), PBE,
SG15 ONCV pseudopotential (9 valence electrons), 40 Ry, k-points
16x16x16, Marzari-Vanderbilt smearing 0.01 Ry, q-points 4x4x4 (8
irreducible), one atom per primitive cell, at a=6.045 Aa (measured at
5K) and a=6.160 Aa. On four cores about 2 hours per cell. Pressures
at 6.045 and 6.160 Aa: +0.110 and -0.012 GPa. The all-electron PBE
equation of state of ACWF (Bosoni et al. 2024,
`input/acwf_ae_pbe_cs.json`) has its minimum at 116.84 Aa^3 per atom,
a=6.160 Aa, B=1.95 GPa: the pseudopotential reproduces it. PBE thus
overestimates the cell by 1.9% against 5K.

Convergence (tests not kept): the soft transverse branch along [110]
(T1, elastic constant c') depends on the sampling of the Fermi surface.
A direct calculation at q=(1/8,1/8,0)2pi/a (a=6.045 Aa) gives 0.228,
0.331 and 0.454 THz with k-points 10x10x10 and smearing 0.02 Ry, and
0.198, 0.311 and 0.444 THz with 16x16x16 and 0.01 Ry (by 13%, 6% and 2%
lower), hence the settings used. With 10x10x10 and 0.02 Ry the curve at
6.160 Aa has a 2% higher mean energy and a 12% lower msd at 293K
(0.162 against 0.184 Aa^2), its Cv at 5K is 10% lower, and it needs a
scaling of 0.881 to match the entropy at 298.15K. At H the denser
settings change the frequency by 0.3% (1.0571 against 1.0539 THz at
6.045 Aa), and 50 Ry changes the pressure by 0.009 GPa against 40 Ry.
The q-grid: the Fourier interpolation of the 4x4x4 grid gives 0.142,
0.276 and 0.425 THz at q=(1/8,1/8,0) (a=6.045 Aa), 28%, 11% and 4% below
the direct calculation, so near Gamma the interpolated soft branch is
too soft rather than too stiff. A 6x6x6 grid (16 irreducible q-points,
about 4 hours per cell on four cores) would show how much this changes
the curve (`open.json`).

`scripts/mlip.py` (outside the repository environment, in the Python
environments of materials/LiFePO4_sg62_LithiumIronPhosphate, versions in
`output/mlip_<model>/result.json`): harmonic phonons of universal
machine-learned potentials by finite displacements (0.01 Aa, plus and
minus) in a 4x4x4 supercell of the cubic cell (128 atoms), at the same
two cells, 15 to 20 CPU seconds per potential. Pressures at 6.045 and
6.160 Aa: SevenNet-omat (7net-mf-ompa, omat24 modality) +0.087 and
-0.083 GPa, MACE-MPA-0 +0.17 and +0.13 GPa, MACE-OMAT-0 +0.47 and +0.40
GPa. MACE-OMAT-0 is unstable at both cells (6.4% of the modes imaginary,
the transverse branch near N), MACE-MPA-0 at 6.160 Aa (0.01%). MatterSim
v1 (5M) gives no forces at all: its cutoff of 5 Aa is below the distance
of nearest neighbours (5.24 Aa).

Materials Project mp-1 (`input/mp-1_force_constants.json.xz`): pheasy
force constants in a 3x3x3 supercell of 27 atoms at a=6.011 Aa, 24% of
the modes imaginary on our mesh (21% of the DOS by the Materials Project,
stability class "gamma_artifact"). Not usable.

Mesh: energies on a jittered 48^3 mesh of the Brillouin zone with the
region near q=0 four times finer (`scripts/candidates.py`, as
`ncdataprep.bvk.mesh_energies`), binned to 200 points for the data files.

### Candidates

| Candidate | largest E [meV] | <1/E> | <1/E^2> | <E^2> | msd 293K [Aa^2] | Debye T at 0K |
| --- | --- | --- | --- | --- | --- | --- |
| Sears and Shelley 1991 (measured phonons) | 4.508 | 0.4392 | 0.2871 | 9.06 | 0.228 (Peng: 0.221) | 36.5K |
| **DFPT a=6.160, x0.906 (proposed)** | 4.020 (-11%) | 0.4596 (+5%) | 0.2825 (-2%) | 7.57 (-16%) | 0.225 | 42K |
| DFPT a=6.160 | 4.437 (-2%) | 0.4164 (-5%) | 0.2318 (-19%) | 9.23 (+2%) | 0.184 | 46.5K |
| DFPT a=6.045 (5K cell) | 4.840 (+7%) | 0.3892 (-11%) | 0.2034 (-29%) | 10.64 (+17%) | 0.162 | 49K |
| SevenNet-omat a=6.160 | 4.894 (+9%) | 0.3641 (-17%) | 0.1912 (-33%) | 12.01 (+33%) | 0.152 | 44K |
| SevenNet-omat a=6.045 | 5.285 (+17%) | 0.3469 (-21%) | 0.1930 (-33%) | 14.31 (+58%) | 0.154 | 42K |
| MACE-MPA-0 a=6.045 | 4.944 (+10%) | 0.3869 (-12%) | 0.2448 (-15%) | 11.59 (+28%) | 0.195 | 38K |

Moments in meV^-1, meV^-2 and meV^2, differences against Sears and
Shelley in brackets. msd here from the mesh (NCrystal gives 0.2263 Aa^2
for the proposed file). Debye temperature at 0K from the number of modes
below 0.15 of the largest energy (Sears and Shelley: from their
coefficient alpha), against 40.0(10)K from calorimetry (Alcock et al.,
Table 6.1).

![VDOS](results/plots/vdos.svg)

The DFPT spectra have fewer modes below 0.7 meV than the measured
spectrum: Debye temperature at 0K 46.5K against 40.0(10)K from
calorimetry and 36.5K from Sears and Shelley. Yet the unscaled curve is
within 0.5% of the evaluated Cv at 5K and 3.6% above at 10K. The
potentials have more soft modes but are too stiff above 2 meV.

Cv against Cp minus gamma T, and the mean shift of the phonon energies
the entropy implies at each temperature (bottom):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 5 | 10 | 20 | 50 | 100 | 150 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, proposed | +22.8% | +16.2% | +5.4% | -0.4% | -2.8% | -5.7% | -8.1% | -19.9% |
| Cv/(Cp-gamma T)-1, DFPT unscaled | -0.5% | +3.6% | +1.2% | -1.1% | -3.0% | -5.8% | -8.1% | -20.0% |
| energies from entropy: proposed | +1.2% | +4.8% | +8.9% | +10.4% | +9.3% | +7.6% | +5.6% | 0.0% |
| DFPT unscaled | -0.3% | 0.0% | +1.0% | +0.9% | -0.5% | -2.2% | -4.3% | -9.9% |
| DFPT at the 5K cell | -1.2% | -2.9% | -4.3% | -5.7% | -7.3% | -9.1% | -11.2% | -16.8% |
| SevenNet-omat | -1.8% | -5.9% | -9.9% | -12.5% | -14.4% | -16.2% | -18.3% | -23.9% |
| MACE-MPA-0 | -0.9% | -3.7% | -6.5% | -8.8% | -10.5% | -12.3% | -14.5% | -20.1% |

The entropy at 298.15K (84.02 J/(K mol) without gamma T) implies a
geometric mean phonon energy of 2.405 meV, against 2.631 meV at 100K: the
phonons soften by 9% from 100 to 298K. The quasi-harmonic part from the
calculations (mean ln E of DFPT -6.6% from a=6.045 to 6.160 Aa, a
Grueneisen parameter of 1.22) and the thermal expansion (about 5% in
volume from 78 to 293K) explain about 6% of it, the rest is intrinsic
anharmonicity near the melting point. The unscaled DFPT at its zero
pressure cell is the best candidate up to 100K, every calculated
candidate is 10 to 24% too stiff at 298K.

![msd](results/plots/msd.svg)

msd against Peng et al. 1996 (B/8pi^2, from the spectrum of Sears and
Shelley):

| T [K] | 77 | 150 | 200 | 250 | 293 |
| --- | --- | --- | --- | --- | --- |
| Peng et al. 1996 [Aa^2] | 0.0606 | 0.1171 | 0.1547 | 0.1910 | 0.2214 |
| proposed | -1.3% | -1.0% | -0.2% | +0.9% | +2.2% |
| DFPT unscaled | -18.9% | -18.7% | -18.1% | -17.1% | -16.1% |
| DFPT at the 5K cell | -28.9% | -28.8% | -28.2% | -27.4% | -26.5% |
| SevenNet-omat | -32.7% | -32.6% | -32.1% | -31.3% | -30.5% |
| MACE-MPA-0 | -12.6% | -12.3% | -11.6% | -10.6% | -9.5% |

The msd weighs soft modes most, which the DFPT spectra lack: so at 80K
the unscaled curve fits the entropy but gives 19% less msd than the
measured spectrum. Scaling makes up for this at all temperatures, at the
cost of too soft energies by the entropy below 200K. Trade-off by
temperature (`tradeoff` in `scripts/plots.py`), with the proposed curve
scaled at each temperature to the entropy as an estimate of the phonons
there (but with the DFPT shape, so its msd is low by the table above):

| T [K] | 20 | 80 | 150 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- |
| energies from the entropy, against the proposed curve | x1.093 | x1.104 | x1.079 | x1.057 | x1.000 |
| msd, proposed / unscaled / from entropy [Aa^2] | 0.0169 / 0.0141 / 0.0144 | 0.0621 / 0.0510 / 0.0510 | 0.1160 / 0.0952 / 0.0996 | 0.1545 / 0.1268 / 0.1383 | 0.2302 / 0.1889 / 0.2304 |
| Bragg at 1 Aa, proposed | -12% | -19% | -15% | -12% | 0% |
| Bragg at 1 Aa, unscaled | +1% | 0% | +5% | +10% | +26% |

The unscaled curve gives Bragg cross sections at 1 Aa 15%, 23% and 26%
above the proposed one at 20, 80 and 293K (5%, 16% and 26% at 2 Aa).

Phonon branches of the candidates (no measured dispersion held, the
dotted line is the largest frequency of Nuecker and Buchenau):

![Dispersion](results/plots/dispersion.svg)

Zone boundary frequencies [THz]: DFPT a=6.160 Aa H 0.997, N 0.251, 0.665,
1.073 (proposed: x0.906), at 6.045 Aa H 1.057, N 0.276, 0.695, 1.170,
SevenNet-omat H 1.184, N 0.331, 0.869, 1.147, MACE-MPA-0 H 1.157, N
0.320, 0.752, 1.196.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Hickman 1965 (EXFOR 12004002, 0.016 to 4.4 eV)
  and Brazos 1966 (12087002, 0.028 to 0.3 eV). Absorption is 88% of the
  total at 25.3 meV, so the VDOS changes the total by less than 0.1%
  above 1 meV. Hickman is 2.6% above the file up to 0.73 eV (scatter
  4.5%, 55 points), Brazos 2% below from 28 to 90 meV, then 0.2% and 7%
  above at 0.16 and 0.3 eV. From 0.9 eV Hickman is 12 to 30% above, and
  2.4 times the file at 4.4 eV: the tail of the resonance of Cs-133 at
  5.9 eV, outside the 1/v absorption of NCrystal (energy dependent
  absorption is being added to NCrystal).
- heat capacity (Cp) and entropy adopted by Alcock et al. 1994 (Table
  6.5, 5 to 298.15K, an evaluation, shown as calculated, S at 250K left
  out), with gamma=3.60(10) mJ/(K^2 mol) subtracted.
- msd: B of Peng et al. 1996 (Table 36, calculated from the spectrum of
  Sears and Shelley 1991).
- the VDOS (no measured spectrum held).
- the unscaled DFPT curve, the DFPT at the 5K cell, SevenNet-omat and
  MACE-MPA-0 as data files, with their reasons.

Missing: a measured dispersion (both papers closed), a measured
Debye-Waller factor, total cross sections of a described sample, and
any diffraction data at room temperature to test the cell.

![EXFOR](results/plots/xs_exfor.svg)

Heat capacity against NIST-JANAF (Cs-002, 100 to 300K): -4.2%, -10.5%,
-14.7% and -22.6% at 100, 200, 250 and 298.15K for the proposed file
(all candidates within 0.5% of it). Mostly Cp-Cv (thermal expansion and
anharmonicity near the melting point), which the entropy tests instead:

![Heat capacity](results/plots/heatcapacity.svg)

The proposed file and the unscaled DFPT curve at 293.15 and 20K, with
and without Bragg scattering:

![Cross sections](results/plots/xs.svg)

## Open issues

- VDOS: scaled (proposed) or unscaled DFPT. The scaled curve fits the
  entropy at room temperature and the msd from measured phonons at all
  temperatures within 2.2%, the unscaled one the heat capacity and
  entropy up to 100K. K, Na and Rb keep low temperature curves with the
  softening as an open issue, Cs is proposed the other way because it is
  used near room temperature and the msd supports it at 77K as well
  (`open.json`).
- The cell is that at 78K: Anderson and Swenson 1985 would give the
  room temperature volume (`papers_wanted`, `open.json`).
- With the force constants of Nuecker and Buchenau 1985 (or the data of
  Mizuki and Stassis 1986), a Born-von Karman VDOS from measured phonons
  would replace the DFPT curve and its scaling, and a dispersion plot
  would test the branches (`papers_wanted`).
- The 4x4x4 q-grid of the DFPT: its interpolation puts the soft
  transverse branch along [110] 28% below a direct calculation at
  q=(1/8,1/8,0), while the Debye temperature at 0K of the curve (46.5K)
  is above that from calorimetry (40.0K). A 6x6x6 grid, about 4 hours
  per cell, would show how much this changes the curve (`open.json`).
- Upstream errors in Alcock et al. 1994: the bcc Cs cell of Table 1.1
  and S(250K) in Table 6.5 (`open.json`).
- The Materials Project entry mp-1 has unstable phonons (pheasy, 27 atom
  supercell, 21% of the DOS imaginary).
