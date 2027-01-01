# Cr_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=2.8839 Aa, density 7.1996 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2135K (Arblaster 2025), note that chromium is
  antiferromagnetic below its Neel point (311.5K) and that magnetic
  scattering is not modelled, structure reference in the usual form with
  its address (the 4.4.6 header cited the same entry twice, as AMCSD
  0011209 and COD 9008531), COD 5000220 and mp-90 as compatible entries,
  source of the lattice parameter (Swanson et al. 1955), VDOS reference
  with chapter, table and DOI and the force constants it comes from,
  agreement with the measured B and entropy, with numbers.

## Review of the existing file

The triage claims were checked and hold:

- Structure, cell, density: bcc, a=2.8839 Aa, density 7.1996 g/cm3, as in
  COD 9008531 (Wyckoff 1963, = AMCSD 0011209, CIF density 7.200) and COD
  5000220 (Swanson, Gilfrich and Ugrinic, NBS Circular 539 (1955), same
  cell, measured density 7.2). mp-90 (DFT) has a 2.9% larger cell.
- The site (2a, m-3m) is isotropic, so no uij.
- VDOS: it is Table 3 of the Cr chapter of Landolt-Boernstein III/13a
  (Schober and Dederichs 1981, pp. 39-43, doi 10.1007/10201666_13): the
  spectrum at 300K of the fourth neighbour Born-von Karman fit of Shaw and
  Muhlestein, Phys. Rev. B 4 (1971) 969,
  https://doi.org/10.1103/PhysRevB.4.969. The file takes the table from 2.5
  THz on, resampled linearly, and ends at 9.65 THz (the table ends at 9.7
  THz). The ratio of file to table is constant (2.759, normalisation).
- msd at 293K: 0.00337 Aa^2 (B 0.266 Aa^2), +2.4% against Butt et al.
  1988 (B 0.26(1), +0.6 sigma), +1.1% against the model of Sears and
  Shelley 1991 (fitted to the same spectrum).
- Heat capacity: the 4.4.6 header has no note on it. Against Arblaster
  2025 (which replaces NIST-JANAF Cr-002 in the triage), see Validation.

Header problems found and fixed: title, no phase range, no word on the
antiferromagnetism, one source cited twice, no Materials Project entry,
VDOS reference to the volume only.

## Sources

- COD 9008531 (Wyckoff 1963) and 5000220 (Swanson et al. 1955), CC0.
- Materials Project mp-90 (CC BY 4.0), `input/materialsproject.md`: the
  only Cr entry of space group 229, matching pattern, cell ratio 1.029.
- H. R. Schober and P. H. Dederichs, "Cr", Landolt-Boernstein III/13a
  (1981) 39-43, doi 10.1007/10201666_13 (source of the VDOS, read only to
  identify it).
- J. W. Arblaster, "Thermodynamic Properties of Chromium", J. Phase
  Equilib. Diffus. 46 (2025) 8-19, doi 10.1007/s11669-024-01144-5: melting
  point 2135(5)K, gamma 1.42 mJ/(K^2 mol), Table 2 (Cp, S from 5 to
  298.15K) in `input/arblaster2025_table2.csv`.
- W. M. Shaw and L. D. Muhlestein, Phys. Rev. B 4 (1971) 969,
  https://doi.org/10.1103/PhysRevB.4.969: force constants of Table I (p.
  973) in `input/shaw1971_table1.csv`, checked against the page. The
  dispersion (Fig. 1) and the frequency distribution (Fig. 5) are figures
  only.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, Table 1 (B at
  293K), and V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970, Tables 1 and 2, in
  `input/*.csv`.
- NIST-JANAF Cr-002 (fetched, superseded by Arblaster 2025 below 298K).
- EXFOR search (`ncdataprep exfor '24-CR-0' --emax 10`, EXFOR of
  2026-09-08): 9 subentries. Used: 30311002 (Kropff Moreno et al. 1976),
  30468002 (Salama et al. 1973), 32927002 (Li et al. 2024), 20813008
  (Koester et al. 1978). Not used: 11670002/14 (Melkonian 1953, from 3.2
  eV, scale unreliable per the compiler), single points (12634022,
  30468003) and an empty subentry (11674005).

## Structure

![Structures compared](results/plots/structures.svg)

COD 9008531 and 5000220 give the same Bragg cross sections. mp-90 differs
by 11.7% on average (cell 2.9689 Aa, density 6.60 g/cm3): it is listed as
compatible since its structure is the same, only its DFT cell is larger.

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 10.34 meV (2.5 THz), mean energy 30.0 meV. The 0.83% of modes
below the grid (NCrystal's E^2 extension) carry 14% of the msd at 293K.
No phonondb entry (no elemental metals there) and no Materials Project
phonons were used: the curve is checked against measurements.

Check of the curve: Table I (p. 973) of Shaw and Muhlestein 1971 gives
the fourth neighbour force constants of their fit (10^3 dyn/cm = N/m,
shells at a/2 (1,1,1), (2,0,0), (2,2,0), (3,1,1), entries printed as
symbols taken as equal to that component). `scripts/bvkmodel.py`
rebuilds the model with `ncdataprep.bvk` (natural mass, 96^3 mesh), and
`scripts/produce.py` writes `output/Cr_sg229_bvk_shaw1971.ncmat` with
the same structure. Highest frequency 9.60 THz (the file ends at 9.65,
the table of Landolt-Boernstein at 9.7 THz). H 7.85 THz (the paper
extrapolates 7.83 THz from its data, p. 971), N 6.06, 7.71 and 9.60 THz,
P 8.32 THz. Against the file:

| quantity | file | recomputed |
|---|---|---|
| mean energy | 29.98 meV | 29.96 meV |
| modes below 10.34 meV | 0.83% | 0.76% |
| theta0 | 592K | 619K |
| B at 293K | 0.266 Aa^2 | 0.263 Aa^2 |
| Cv/(Cp - gamma T) - 1, 10K | -16.5% | -24.9% |
| 20K | -4.1% | -9.4% |
| 30K | +6.8% | +4.5% |
| 50K | +5.4% | +5.2% |
| 70K | +5.9% | +5.9% |
| 100K | +3.5% | +3.6% |
| 200K | -0.8% | -0.8% |
| 298K | -4.1% | -4.1% |

Above 10.34 meV the curves differ by 0.45% of the peak on average, at
most 4.6% (at 39.4 meV, the cut-off). So the file holds the spectrum of
the published force constants, resampled faithfully. Below 10.34 meV the
model is a little stiffer than the E^2 extension of the file and further
from the heat capacity at 10 to 30K, where the electronic part is a large
part of Cp (gamma T is 57% of Cp at 10K). Decision: the file keeps its
curve. The recomputed one is in `output/` and on the validation page as
an extra data file, as a check.

![msd](results/plots/msd.svg)

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Against Arblaster 2025 with gamma T removed (gamma 1.42 mJ/(K^2 mol)): Cv
of the file +6.8% (30K), +5.4% (50K), +6.1% (60K), +3.5% (100K), +0.7%
(150K), -0.8% (200K), -4.1% (298K), and -17% at 10K (Debye region, the
measured low-temperature Debye temperature is 600 K). The entropy implies
phonon energies within 2.0% of the curve from 50 to 298K (Debye
temperatures from S - gamma T: 534K at 50K, 497K at 100K, 475K at 298K).
The harmonic Cv exceeds even the total Cp from 50 to 135K (most, 3.7%, at
70K): the phonons are a few % stiffer there than at 300K.

Total cross sections (median ratio data/file): Kropff Moreno et al. 1976
(20 C) 1.030 at 5-100 meV, 1.017 at 0.1-1 eV, 1.012 at 1-10 eV, 1.08
below 5 meV (up to 1.34 at 0.13 meV). Salama et al. 1973: 1.012 at 5-100
meV, 0.954 at 0.1-1 eV. Li et al. 2024: 0.992 from 0.3 to 30 eV. Koester
et al. 1978: 1.005 and 1.007 at 1.26 and 5.19 eV.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(4 EXFOR sets), heat capacity and entropy (Arblaster 2025, with gamma),
msd (Butt et al. 1988, Sears and Shelley 1991), a phonon spectrum plot
with the reason why no measured spectrum is shown, and the spectrum
recomputed from the force constants of Shaw and Muhlestein 1971 as an
extra data file. Missing: heat capacity
over 298K (not transcribed), the measured dispersion of Shaw and
Muhlestein 1971 (in a figure only).

## Open issues

- The low-temperature stiffening (Cv up to 3.7% over Cp at 70K) and the
  E^2 extension below 10.34 meV are left as they are: their effect on
  cross sections at 293K is small (msd within 2.4% of the measured one).
