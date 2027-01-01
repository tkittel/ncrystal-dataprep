# Fe_sg225_Iron-gamma

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Fe_sg225_Iron-gamma.ncmat of NCrystal 4.4.6
(`matutils.with_header`). The triage found no error of the physics
(verdict "later"): the header is brought up to `docs/ncmat_style.md`,
with the Materials Project entry, and says that the phase only exists at
high temperature.

## Summary

Proposed in `output/Fe_sg225_Iron-gamma.ncmat` (a question for the
maintainer, `open.json`), from the tables of the two publications behind
the file:

- **Cell** a=3.6558 Aa at 1300K (was 3.658): Eq. 3 of Seki and Nagata 2005
  lies 0.00017 to 0.00024 nm above every one of the 18 lattice parameters of
  gamma-iron of their own Tables 1 and 2. A straight line through those
  points gives a = 8.156e-6 T + 0.35498 nm. Density +0.18% (7.5921 g/cm3).
- **VDOS** calculated from the force constants of Zarestky and Stassis 1987
  (Table II) with `ncdataprep.bvk`, instead of the curve digitised from
  their Fig. 2, which was calculated from the same force constants. The
  model reproduces their 85 measured phonon energies (Table I, 1428K) with
  an rms deviation of 2.8%. msd at 1300K +2.7% (0.03124 against 0.03043
  Aa^2), Debye temperature at 0K 327K (E^2 law at the first point of the
  curve, as NCrystal extends it, digitised curve 340K, elastic constants of
  the paper 328K, its text 324K).

Unchanged in `results/` until the maintainer decides:

Changes of `results/Fe_sg225_Iron-gamma.ncmat` against
Fe_sg225_Iron-gamma.ncmat of NCrystal 4.4.6:

- **Header**: title with Fe, cubic and space group (was "Gamma-iron
  (austenite, fcc Fe)"), phase range 1184 to 1665K (NIST-JANAF Fe-005,
  was "forms at 1180K", no upper limit), a note that the cell and the
  VDOS are those of pure gamma-iron at high temperature while NCrystal
  uses 293.15K unless a temperature is given (msd 0.0071 Aa^2 at 293.15K,
  0.0304 Aa^2 at 1300K), the cell formula of Seki and Nagata with its
  range and its values at the ends of the phase, author names not in
  capitals, the Materials Project entry mp-150, a note on the kX cells of
  the two COD entries, the VDOS reference with its DOI address and year
  (was "Published 15 March 1987"), how the curve was made and at which
  temperature (1428K), and that magnetic scattering is not included.
  Lines of at most 80 characters (one had 82).
- **Data**: unchanged (cell a=3.658 Aa, density 7.5784 g/cm3, VDOS, no
  @TEMPERATURE section). Cross sections and Bragg edges are those of
  NCrystal 4.4.6, so no `nctest_reason`.

## Review of the existing file

- Cell: Seki and Nagata, ISIJ Int. 45 (2005) 1789 (checked against the
  PDF): a0 = 8.1593e-6 T + 0.35519 nm for gamma-iron from 1183 to 1550K
  (eq. 3). At 1300K a=3.6580 Aa, as the file (3.6485 at 1184K, 3.6878 at
  1665K, 3.5758 extrapolated to 293K). The comment in @CELL is kept.
  Eq. 3 does not fit the measurements of the same paper: it lies 0.00017 to
  0.00024 nm (mean 0.00022) above all 18 points of Tables 1 (constant
  temperature, 1256.6 to 1549.7K) and 2 (heating at 5 K/min, 1246.4 to
  1534.0K), p. 1791, and above the line of their Fig. 3. The same intercept
  is in Eq. 5, the abstract and the conclusions. Table 4 at 0% C is also
  below Eq. 5. A least squares line through Tables 1 and 2 has the slope of
  Eq. 3 (8.156e-6 against 8.1593e-6 nm/K) and the intercept 0.35498 nm,
  0.00021 nm lower. At 1300K it gives 3.6558 Aa (linear interpolation of
  Table 2 between 1290.8 and 1313.0K: 3.6557 Aa), 0.06% below the file, 3.6468
  Aa at 1189K and 3.6853 at 1661K. Bragg edges move by -0.06%, the density
  rises by 0.18%. Proposed in `output/`. Tables 1 and 2 and the
  coefficients of Eqs. 3 and 5 are transcribed into `input/`
  (`scripts/fetch.py`), and `scripts/produce.py` fits the line to the 18
  points.
- COD 9012706 (1189K, a=3.639) and 9012714 (1661K, a=3.679), Basinski,
  Hume-Rothery and Sutton 1955: 0.2 to 0.3% below Eq. 3 of Seki and Nagata
  at their temperatures (3.6489, 3.6874), 0.21% and 0.17% below the line
  through their measured points (3.6468, 3.6853), probably kX units (triage:
  within 0.1% of Eq. 3 after the factor 1.00202). Kept as compatible, with a
  note.
- mp-150 (PBE, a=3.6556 Aa) agrees with the cell at 1300K (Bragg cross
  sections 0.08% apart), a coincidence of a 0K calculation of a phase that
  is not stable at 0K. Listed as compatible.
- VDOS: Zarestky and Stassis, Phys. Rev. B 35 (1987) 4500 (checked
  against the PDF): dispersion measured at 1428K (Table I, Fig. 1), some
  branches also at 1227 and 1640K without anomalies in their temperature
  dependence. Fig. 2 is the DOS of a six-neighbour Born-von Karman fit to
  the 1428K data, the curve of the file (grid 10.3 to 30.9 meV, 4.4% of
  the modes below it as E^2, mean energy 21.75 meV). Table II gives the
  force constants of that fit, so the curve can be calculated instead of
  digitised (Dynamics).
- Default temperature: 293.15K, where pure gamma-iron does not exist. The
  header says so with numbers. No `@TEMPERATURE` section, as decided with
  the maintainer (see Open issues).

## Sources

- COD 9012706, 9012714 (CC0), mp-150 (CC BY 4.0).
- NIST-JANAF table Fe-005 (gamma-Fe): transitions at 1184 and 1665K, Cp
  and S.
- I. Seki and K. Nagata, ISIJ International 45 (2005) 1789,
  https://doi.org/10.2355/isijinternational.45.1789: lattice parameters of
  gamma-iron powder (X-ray, Co K-alpha) at constant temperature (Table 1,
  4 points, 1256.6 to 1549.7K) and during heating (Table 2, 14 points,
  1246.4 to 1534.0K), both p. 1791, and Eqs. 3 and 5, transcribed into
  `input/` (`scripts/fetch.py`). The proposed cell comes from a least
  squares line through the 18 points, fitted in `scripts/produce.py`.
- J. Zarestky and C. Stassis, Phys. Rev. B 35 (1987) 4500,
  https://doi.org/10.1103/PhysRevB.35.4500: phonon energies at 1428K with
  their errors (Table I, p. 4500, 85 points along [00xi], [xixi0] and
  [xixixi]) and the force constants and elastic constants of their
  six-neighbour Born-von Karman fit (Table II, p. 4501), transcribed into
  `input/` (`scripts/fetch.py`). The header of Table II prints the unit of
  the force constants as 10^4 dyn/cm: they are in dyn/cm, as only then do
  they reproduce Table I (rms 2.8%) and the elastic constants of the same
  table (sound velocities within 0.5%). Text (p. 4502): Debye temperature
  at 0K of their DOS 324K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model of the Debye-Waller
  factor fitted to the same DOS (Table 1).
- L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao, P.
  Chow and B. Fultz, Phys. Rev. B 90 (2014) 064303,
  https://doi.org/10.1103/PhysRevB.90.064303: phonon spectra of fcc 57Fe
  measured by nuclear resonant inelastic X-ray scattering at 1210 and
  1265K (resolution 2.3 meV FWHM, p. 2), with a spectrum the authors
  calculated from the force constants of Zarestky and Stassis at 1428K,
  convolved with that resolution (p. 8), in Fig. 11 (p. 8) only.
  Digitised by a script from the vector graphics of the PDF into
  `input/mauger2014_fig11.csv` (two independent extractions, differences
  at most 0.019% of the peak of each curve).
- EXFOR: no measurement on gamma-iron (triage search). Phonons: phonondb
  has no elemental metals, the Materials Project no phonons for mp-150.

## Structure

fcc (Fm-3m), Fe at (0,0,0), a=3.658 Aa (1300K, Eq. 3 of Seki and Nagata),
proposed 3.6558 Aa (their measured points, Review). The site is cubic
(m-3m): displacements are isotropic, no uij. At 1300K:

![Structures compared](results/plots/structures.svg)

## Dynamics

### Force constants of Zarestky and Stassis 1987

The VDOS of the file was digitised from Fig. 2 of Zarestky and Stassis,
which they calculated from the force constants of their Table II. The same
force constants, with `ncdataprep.bvk` (fcc, neighbours at a/2 (1,1,0),
(2,0,0), (2,1,1), (2,2,0), (3,1,0), (2,2,2) in the notation of Svensson et
al., dyn/cm to N/m, mass of natural Fe), give the dispersion and the VDOS
directly. Against the measured energies of Table I (measured/model - 1,
each point against the branch of its polarisation, T1 along [1-10] and T2
along [001] for [xixi0]):

| branch | points | rms | mean |
| --- | --- | --- | --- |
| T[001] | 10 | 1.9% | +1.1% |
| L[001] | 9 | 4.1% | +0.8% |
| T[111] | 9 | 3.1% | +0.3% |
| L[111] | 10 | 4.6% | +2.8% |
| T2[110] | 19 | 1.5% | +0.3% |
| T1[110] | 17 | 1.5% | -0.0% |
| L[110] | 11 | 3.0% | -1.9% |
| all | 85 | 2.8% | +0.4% |

This confirms both the transcription and the unit of Table II. 20 points
lie more than 3 errors from the branches, mostly by 3 to 5 errors on
small errors (0.03 to 0.2 meV). L[001] at xi=0.50, 20.71(47) meV, lies 3.7
errors (7.7%) below the branch (22.43 meV) and below its neighbours (19.09
at 0.4, 25.70 at 0.6): it is printed so in Table I and drawn so in Fig. 1,
so a measured outlier rather than a misprint. L[111] at 0.05 to 0.10 is 10%
and 6% above the branch (5.3 and 4.7 errors).

![Dispersion](results/plots/dispersion.svg)

Elastic limit: the slopes of the model give sound velocities within 0.5%
of the elastic constants of Table II (along [110] 1452, 3171, 5307 m/s
against 1452, 3185, 5322 m/s, at the density of the proposed cell), so
C11, C12 and C44 0.3, 0.4 and 0.8% below those of the table, and a
Debye temperature at 0K of 327.5K, against 328.2K from the elastic
constants and 324K in the text of the paper. The VDOS curves in NCrystal
(the E^2 law below their first point): digitised 340.1K (grid from 10.3
meV), calculated 327.3K.

The calculated VDOS (192^3 mesh, 200 bins, `scripts/produce.py`) follows
the digitised one closely, with a mean energy of 21.53 against 21.75 meV
and the highest energy at 30.70 meV (30.62 meV at the centre of the
last bin) against 30.83 meV, but has more weight at low
energies, where the digitised curve is the E^2 extension of its first point
at 10.3 meV:

![VDOS](results/plots/vdos.svg)

| T [K] | digitised (file) | calculated (proposed) | Sears and Shelley 1991 |
| --- | --- | --- | --- |
| 293.15 | 0.00709 | 0.00727 | 0.00715 Aa^2 |
| 1184 | 0.02773 | 0.02846 | 0.02796 Aa^2 |
| 1300 | 0.03043 | 0.03124 | 0.03069 Aa^2 |
| 1428 | 0.03342 | 0.03430 | 0.03370 Aa^2 |
| 1665 | 0.03895 | 0.03998 | 0.03927 Aa^2 |

The calculated curve has msd 2.7% above the digitised one. About 62% of
the difference comes from below 10.35 meV, the first point of the digitised
curve (msd weighs modes as 1/E^2), 38% from above. No measurement can decide
between them (no measured displacements of gamma-iron), but the
calculated curve is the one the publication describes, without the
digitisation, and reproduces the measured dispersion and elastic constants.
It is proposed in `output/` with the corrected cell.

### Phonon spectra of Mauger et al. 2014

The measured spectra have the energies of 57Fe (95% enriched foil), 0.9%
below those of natural iron with the same force constants, and the
resolution in them. The curves are compared with their energies lowered
so, broadened by a Gaussian of 2.3 meV FWHM and normalised over 0 to 40
meV like the spectra (`plot_nrixs` and `nrixs_numbers` in
`scripts/plots.py`): measured/curve - 1 of the mean energy, the peaks of
the transverse and longitudinal modes (meV) and the rms difference from 4
meV up, relative to the highest value of the spectrum:

![Phonon spectra of Mauger et al.](results/plots/nrixs.svg)

| Spectrum (peaks) | file (peaks 20.8, 29.0) | proposed (20.7, 28.9) |
| --- | --- | --- |
| 1210K (21.0, 30.4) | +2.8%, rms 23.4% | +3.9%, rms 22.3% |
| 1265K (21.0, 30.5) | +0.8%, rms 22.0% | +1.8%, rms 20.9% |
| 1428K, model of the authors (21.0, 29.5) | +2.7%, rms 8.3% | +3.8%, rms 8.9% |

The mean energies agree within 1 to 4%, but the measured longitudinal
peak is much broader than that of either curve, with its maximum 1.5 meV
higher and weight up to 37 meV: the paper notes (p. 8) that the measured
spectra are significantly broader than the one calculated from the
dispersion, possibly lifetime broadening. A harmonic curve can not have
that, and the two curves differ from each other far less than from the
measurement, so the spectra do not decide between them. The model curve of
the authors at 1428K is closer to the curves with the energies of natural
iron (mean energy +1.8% and +2.8%, rms 5.4% and 5.9%) than with those of
57Fe: the figure apparently shows it without the mass of 57Fe, and even so
its longitudinal peak is 0.2 to 0.3 meV higher than that of the curves.

### Other checks

msd of the file against the model of Sears and Shelley (fitted to the
same DOS, so a check of the digitisation, not of the physics): 0.00709 /
0.00715 Aa^2 at 293K, 0.03043 / 0.03069 at 1300K, 0.03342 / 0.03370 at
1428K (file 0.8% lower, the calculated curve 1.8% higher: the model of Sears
and Shelley fits their own reading of Fig. 2). No measured Debye-Waller
factor of gamma-iron was found.

![msd](results/plots/msd.svg)

Against NIST-JANAF in the range of the phase, the harmonic Cv is 24.9
J/(K mol) against Cp 33.9 to 37.9, and the harmonic entropy 64.9 to 73.3
against 76.0 to 88.2 J/(K mol) (1184 to 1665K). The calculated curve gives
entropies 0.25 J/(K mol) higher. The differences hold the
electronic, magnetic and anharmonic parts, which can not be separated
without a measured electronic coefficient, so the check is not decisive
(and not shown on the validation page).

## Validation

On the validation page (`results/datalib/`, written for the proposed file
`output/Fe_sg225_Iron-gamma.ncmat`): the summary, the phonon dispersion
measured at 1428K (Table I of Zarestky and Stassis) against the branches of
their force constants (Table II), from which the proposed VDOS is
calculated, and the VDOS with the spectra of Mauger et al. 2014 at 1210
and 1265K (57Fe, not the model curve at 1428K).

Missing: total cross sections and displacements of gamma-iron (none
found).

## Open issues

- The proposed `output/Fe_sg225_Iron-gamma.ncmat`: the cell from a line
  through the measured points of Seki and Nagata and the VDOS from the
  force constants of Zarestky and Stassis (`open.json`).

- Decided with the maintainer: no default temperature, 293.15K stays,
  as users take the file for austenitic steels at room temperature. The
  header says to use e.g. temp=1300K for pure gamma-iron.
- NCrystal does not include magnetic scattering, probably not small for
  iron at these temperatures (triage).

## References

- I. Seki and K. Nagata, "Lattice Constant of Iron and Austenite Including
  Its Supersaturation Phase of Carbon", ISIJ International 45 (2005) 1789,
  https://doi.org/10.2355/isijinternational.45.1789
- J. Zarestky and C. Stassis, "Lattice dynamics of gamma-Fe", Phys. Rev. B
  35 (1987) 4500, https://doi.org/10.1103/PhysRevB.35.4500
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970
- L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao, P.
  Chow and B. Fultz, "Nonharmonic phonons in alpha-iron at high
  temperatures", Phys. Rev. B 90 (2014) 064303,
  https://doi.org/10.1103/PhysRevB.90.064303
- M. W. Chase, NIST-JANAF Thermochemical Tables, Fourth Edition, J. Phys.
  Chem. Ref. Data, Monograph 9 (1998), table Fe-005
