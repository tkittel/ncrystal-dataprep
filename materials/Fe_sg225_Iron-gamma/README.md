# Fe_sg225_Iron-gamma

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Fe_sg225_Iron-gamma.ncmat of NCrystal 4.4.6
(`matutils.with_header`). The triage found no error of the physics
(verdict "later"): the header is brought up to `docs/ncmat_style.md`,
with the Materials Project entry, and says that the phase only exists at
high temperature.

## Summary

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
- COD 9012706 (1189K, a=3.639) and 9012714 (1661K, a=3.679), Basinski,
  Hume-Rothery and Sutton 1955: 0.2 to 0.3% below Seki and Nagata at their
  temperatures (3.6489, 3.6874), probably kX units (triage: within 0.1%
  after the factor 1.00202). Kept as compatible, with a note.
- mp-150 (PBE, a=3.6556 Aa) agrees with the cell at 1300K (Bragg cross
  sections 0.08% apart), a coincidence of a 0K calculation of a phase that
  is not stable at 0K. Listed as compatible.
- VDOS: Zarestky and Stassis, Phys. Rev. B 35 (1987) 4500 (checked
  against the PDF): dispersion measured at 1428K (Table I, Fig. 1), some
  branches also at 1227 and 1640K without anomalies in their temperature
  dependence. Fig. 2 is the DOS of a six-neighbour Born-von Karman fit to
  the 1428K data, the curve of the file (grid 10.3 to 30.9 meV, 4.4% of
  the modes below it as E^2, mean energy 21.75 meV).
- Default temperature: 293.15K, where pure gamma-iron does not exist. The
  header says so with numbers. No `@TEMPERATURE` section, as decided with
  the maintainer (see Open issues).

## Sources

- COD 9012706, 9012714 (CC0), mp-150 (CC BY 4.0).
- NIST-JANAF table Fe-005 (gamma-Fe): transitions at 1184 and 1665K, Cp
  and S.
- I. Seki and K. Nagata, ISIJ International 45 (2005) 1789,
  https://doi.org/10.2355/isijinternational.45.1789.
- J. Zarestky and C. Stassis, Phys. Rev. B 35 (1987) 4500,
  https://doi.org/10.1103/PhysRevB.35.4500.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model of the Debye-Waller
  factor fitted to the same DOS (Table 1).
- EXFOR: no measurement on gamma-iron (triage search). Phonons: phonondb
  has no elemental metals, the Materials Project no phonons for mp-150.

## Structure

fcc (Fm-3m), Fe at (0,0,0), a=3.658 Aa (1300K). The site is cubic
(m-3m): displacements are isotropic, no uij. At 1300K:

![Structures compared](results/plots/structures.svg)

## Dynamics

msd of the file against the model of Sears and Shelley (fitted to the
same DOS, so a check of the digitisation, not of the physics): 0.00709 /
0.00715 Aa^2 at 293K, 0.03043 / 0.03069 at 1300K, 0.03342 / 0.03370 at
1428K (file 0.8% lower). No measured Debye-Waller factor of gamma-iron
was found.

![msd](results/plots/msd.svg)

Against NIST-JANAF in the range of the phase, the harmonic Cv is 24.9
J/(K mol) against Cp 33.9 to 37.9, and the harmonic entropy 64.9 to 73.3
against 76.0 to 88.2 J/(K mol) (1184 to 1665K). The differences hold the
electronic, magnetic and anharmonic parts, which can not be separated
without a measured electronic coefficient, so the check is not decisive
(and not shown on the validation page).

## Validation

On the validation page (`results/datalib/`): the summary and the VDOS,
with the reason why there is no measured data.

Missing: total cross sections, displacements and phonon spectra of
gamma-iron (none found). The measured dispersion at 1428K (Table I of
Zarestky and Stassis) would make a dispersion plot (a full pass).

## Open issues

- Decided with the maintainer: no default temperature, 293.15K stays,
  as users take the file for austenitic steels at room temperature. The
  header says to use e.g. temp=1300K for pure gamma-iron.
- NCrystal does not include magnetic scattering, probably not small for
  iron at these temperatures (triage).
