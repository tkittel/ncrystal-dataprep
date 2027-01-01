# Th_sg225

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Th_sg225.ncmat of NCrystal 4.4.6 (`matutils.with_header`).
Proposed for the maintainer: `output/Th_sg225.ncmat`, the same structure
with the VDOS of the force constants of Reese, Sinha and Peterson 1973 fitted
to the dispersion they measured (see Dynamics). The validation page is
written for it.

## Summary

Changes of `results/Th_sg225.ncmat` against Th_sg225.ncmat of NCrystal
4.4.6:

- **Header**: title with Th and fcc (was "Thorium (cubic, SG-225 /
  Fm-3m)"), phase range 0 to 1633K (then bcc up to melting at 2023K, Fink
  et al. 1977), the Materials Project entry mp-37, the dead tool name
  ncrystal_onlinedb2ncmat dropped, the VDOS reference cleaned (line of 81
  characters), a note that its origin and temperature are not recorded
  and that it is too soft below room temperature (numbers below, with the
  electronic part removed), the msd and Bragg cross sections of the force
  constants of Reese et al. 1973, and that the site is isotropic.
- **Data**: unchanged (cell a=5.0843 Aa, density 11.7267 g/cm3, VDOS).
  Cross sections and Bragg edges are those of NCrystal 4.4.6, so no
  `nctest_reason`.

Not changed in `results/`: the VDOS curve, too soft by 5 to 6% in energy
at 50 to 100K (see Dynamics). Proposed in `output/Th_sg225.ncmat`: the
VDOS of the seventh neighbour Born-von Karman model of Reese et al. 1973
(Table III), which reproduces their 89 measured frequencies within 3.3%
(rms), has a Debye temperature at 0K of 157K (file 139K, calorimetry
163.3K), and gives an msd at 293K of 0.0092 Aa^2 (file 0.0103), Bragg
cross sections at 293K 12%, 9% and 7% higher at 0.5, 0.8 and 1 Aa.

## Review of the existing file

- Structure: COD 9008485 (Wyckoff 1963, AMCSD 0011162) has a=5.0843 Aa,
  Th at (0,0,0), as the file (density 11.7267 g/cm3). mp-37 (DFT) has
  a=5.0473 Aa (-0.73%), same pattern (Bragg cross sections 3.4% apart on
  average from 0.5 to 6 Aa, from the cell alone): listed as compatible.
- Header: as listed above. The VDOS reference (Korshunov, Izv. AN SSSR
  Metally 1985 no. 3 p. 205) has no DOI on Crossref and was not read: what
  its dashed curve of Fig. 4 is (calculated or measured, temperature) is
  not known, and the header says so.
- Phase range (Fink, Chasanov and Leibowitz, ANL-CEN-RSD-77-1 (1977),
  https://doi.org/10.2172/5291605, checked against the report): alpha
  (fcc) to beta (bcc) at 1633(10)K, melting at 2023(15)K.

## Sources

- COD 9008485 (CC0), mp-37 (CC BY 4.0).
- R. E. Skochdopole, "Low temperature heat capacities of thorium,
  gadolinium and erbium", thesis, Iowa State College (1954),
  https://doi.org/10.31274/rtd-180813-14191 (the measurements of Griffel
  and Skochdopole, J. Am. Chem. Soc. 75 (1953) 5250,
  https://doi.org/10.1021/ja01117a032): smoothed Cp and Cv
  from 20 to 300K (Table 3, 17 rows) and entropy (Table 4, all 7 rows),
  typed into `scripts/plots.py` from the page images. No electronic
  coefficient (assumed negligible from 18 to 28K there).
- R. A. Reese, S. K. Sinha and D. T. Peterson, "Phonon spectrum of
  thorium", Phys. Rev. B 8 (1973) 1332,
  https://doi.org/10.1103/PhysRevB.8.1332: phonon frequencies measured at
  room temperature (296 K by their Fig. 1) by inelastic neutron
  scattering on a single crystal (Table I, all 89, THz with errors) and
  the force constants of their seventh neighbour Born-von Karman model
  fitted to them and to the elastic constants of Armstrong et al. (Table
  III, all 24 in Squires' notation, fifth and seventh neighbours axially
  symmetric by the text, p. 1334). The printed seventh neighbour constants
  are not axially symmetric: from the other five, alpha2(321) would be
  -0.008, printed 0.043 (page image checked), and with -0.008 the model is
  unstable. They are used as printed, which reproduce Table I (below). Both
  in `input/` (`scripts/fetch.py`, two independent
  transcriptions checked against the page). Also quoted there (p. 1335):
  the electronic heat capacity coefficient 11.2e-4 cal/(K^2 mol) (4.69
  mJ/(K^2 mol)) of Gordon et al. and of Smith and Wolcott, and the Debye
  temperature at 0K of Gordon et al., 163.3K (both publications not
  held, used as quoted). Table II (interplanar force constants) is not
  used.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970, and L.-M. Peng et al., Acta
  Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X:
  msd from the phonon DOS of the dispersion measured by Reese et al.
  1973. Models, not measurements: the model of Reese et al. gives the
  same msd (below).
- EXFOR 10956002 (Little 1981), 10973002 (Olsen 1982), 21964002 and
  21759002 (Kobayashi 1984, 1982), 12247002 (Havens 1951): total cross
  sections of Th metal (EXFOR search of the triage).
- Phonons: phonondb has no elemental metals. Materials Project phonons of
  mp-37 (pheasy) are softer still (triage: Cv 27% above the measured one
  at 20K), so not a candidate. No own calculation (quick fix, and the
  measured dispersion is at hand).

## Structure

fcc (Fm-3m), Th at (0,0,0), a=5.0843 Aa. The site is cubic (m-3m):
displacements are isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

Candidates: the VDOS curve of the file (Korshunov 1985, 4.17 to 14.53 meV,
mean energy 8.98 meV) and the VDOS of the force constants of Reese et al.
1973 (Table III), computed with `ncdataprep.bvk` on a 192^3 mesh
(`scripts/produce.py`, 0 to 14.39 meV, mean energy 9.11 meV), proposed in
`output/Th_sg225.ncmat`.

Dispersion. Table I of Reese et al. against their model (the file has no
force constants, so it can not be tested branch by branch: its curve ends
at 14.53 meV, the highest measured phonon is 3.476 THz, 14.38 meV):

| branch | points | measured/model-1, mean | rms | rms of deviation/error |
| --- | --- | --- | --- | --- |
| (0,0,z) L | 9 | +0.10% | 1.00% | 1.41 |
| (0,0,z) T | 9 | -1.47% | 1.71% | 2.26 |
| (0,z,z) L | 10 | +0.34% | 2.27% | 3.15 |
| (0,z,z) T1 | 17 | +0.12% | 6.34% | 3.09 |
| (0,z,z) T2 | 13 | -0.18% | 1.21% | 1.27 |
| (z,z,z) L | 11 | -0.38% | 1.15% | 1.54 |
| (z,z,z) T | 8 | -1.45% | 2.05% | 1.02 |
| (0,z,1) Pi' | 6 | -0.81% | 1.44% | 2.37 |
| (0,z,1) Lambda | 6 | +1.38% | 4.67% | 3.07 |
| all | 89 | -0.24% | 3.32% | |

The T1 rms comes mostly from its point at zeta=0.1, 24% above the model
(20% above the elastic constants, by Reese et al.), and Lambda needs
further neighbours (as they say). The model is 2.7% above the transverse
phonon at X (2.259 THz). The polarisations of the branches were checked
as eigenvectors of the dynamical matrix (T1 of (0,z,z) along [0,1,-1],
T2 along [1,0,0], from their slopes). This also checks the transcription
of Table III and its notation (Squires: alpha_i xx, yy, zz and beta_i yz,
xz, xy of the neighbour at a/2 (l,m,n)).

![Dispersion](results/plots/dispersion.svg)

Heat capacity and entropy against Skochdopole 1954 (Cv and entropy),
less the electronic part gamma T with gamma = 4.69 mJ/(K^2 mol) (Gordon
et al. and Smith and Wolcott, as quoted by Reese et al.). With the
electronic part left in, the gaps would be smaller (Cv +17.5% at 20K,
energies 4.9 to 6.0% too low at 50 to 100K for the file).

| mean Cv/(Cv-gamma T)(measured)-1 (rows, ends included) | 20-30K | 30-50K | 50-100K | 100-200K | 200-298K |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (Korshunov 1985) | +12.8% | +6.4% | +2.6% | -0.3% | -2.8% |
| proposed (Reese et al. 1973) | +8.8% | +4.9% | +2.1% | -0.4% | -2.8% |

| phonon energies from entropy | 20K | 50K | 100K | 150K | 200K | 250K | 298.16K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +10.3% | +7.5% | +7.2% | +6.6% | +5.7% | +4.8% | +3.9% |
| proposed | +5.6% | +4.8% | +4.8% | +4.3% | +3.5% | +2.6% | +1.8% |

Debye temperature at 0K: file 138.7K, proposed 157.0K, calorimetry
163.3K (Gordon et al., as quoted). Cp - Cv of Skochdopole is 0.4% at
100K and 1.4% at 298K, more than the difference of the two curves above
100K, so the comparison rests on 20 to 100K (and the entropy). Both
curves exceed the measured Cv below 100K, as phonons measured (or, for
the file, of unknown origin) at room temperature are softer than at low
temperatures: no candidate agrees within the measurements there. The
proposed one is closer in Cv at every row from 20 to 120K (by 6.1% at 20K,
0.2% at 100K) and in entropy at every temperature. From 150K up the file is
closer in Cv, by 0.1% or less (150K: -0.37% against -0.47%).

![Heat capacity and entropy](results/plots/thermo.svg)

msd at 293K: file 0.01027 Aa^2, proposed 0.00920 (mesh sum of the model
0.00919), Sears and Shelley 0.00916, Peng et al. 0.00924 Aa^2. No measured
Debye-Waller factor of Th was found (not in Butt et al. 1988).

![msd](results/plots/msd.svg)

Effect of the proposed file at 293.15K: Bragg cross sections at 0.5, 0.8,
1 and 2 Aa +11.7%, +8.9%, +6.7% and +2.1%, total cross sections -0.19 to
+0.15% (0.3 to 10 Aa).

Decision: the force constants of Reese et al. are proposed. They are the
phonons measured at room temperature, where the file is used, and do
better than the file in the checks that tell the two apart (heat capacity
from 20 to 100K, entropy at every temperature, Debye temperature at 0K).
Above 100K their Cv differ by less than 0.2%, less than Cp - Cv. The
question is
in `open.json`.

## Validation

On the validation page (`results/datalib/`, written for the proposed
file):

- total cross sections of Th metal, five EXFOR sets (two shown on
  request), 3 to 7% below the file from 0.01 to 1 eV (Kobayashi 1982 0 to
  6%), medians of data/file per band 0.01-0.03, 0.03-0.1, 0.1-0.3, 0.3-1,
  1-3 eV: Little 1981 0.943, 0.964, 0.958, 0.942, 0.914, Olsen 1982 0.945,
  0.966, 0.964, 0.945, 0.913, Kobayashi 1984 0.931, 0.963, 0.960, 0.949,
  0.918, Kobayashi 1982 0.941, 0.998, 0.983, 0.975, 0.959, Havens 1951
  0.957, 0.960, 0.953, 0.945, 0.916. Not from the VDOS (at most 0.15%).
- Cp (to 100K, where Cp - Cv exceeds the difference of the candidates)
  and entropy of Skochdopole 1954 (measured, smoothed), less the
  electronic part (gamma as quoted by Reese et al. 1973).
- the phonon dispersion of Reese et al. 1973 (Table I, room temperature)
  against the branches of their model, whose VDOS the proposed file
  carries.

Missing: measured msd of Th and inelastic neutron spectra. No msd plot:
only models, no measurement.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- Replace the VDOS by that of the force constants of Reese et al. 1973
  (proposed, `output/Th_sg225.ncmat`): question in `open.json`. Both
  curves give too much heat capacity below 100K (phonons soften on
  heating), so a low temperature fit could only come from a scaled curve
  or from measurements at low temperature (none found).
- The measured total cross sections are 3 to 7% below NCrystal from 0.01
  to 1 eV and 8 to 9% at 1 to 3 eV (Kobayashi 1982 0 to 6% and 4%),
  which points to the bound scattering cross section of Th in NCrystal's
  element data (13.36 b, measured scattering about 12.5 b at 0.1 to 0.3
  eV by the triage), not to the data file: a matter for the element
  data.
