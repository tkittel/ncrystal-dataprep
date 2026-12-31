# Th_sg225

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Th_sg225.ncmat of NCrystal 4.4.6 (`matutils.with_header`).

## Summary

Changes of `results/Th_sg225.ncmat` against Th_sg225.ncmat of NCrystal
4.4.6:

- **Header**: title with Th and fcc (was "Thorium (cubic, SG-225 /
  Fm-3m)"), phase range 0 to 1633K (then bcc up to melting at 2023K, Fink
  et al. 1977), the Materials Project entry mp-37, the dead tool name
  ncrystal_onlinedb2ncmat dropped, the VDOS reference cleaned (line of 81
  characters), a note that its origin and temperature are not recorded
  and that it is too soft below room temperature (numbers below), and
  that the site is isotropic.
- **Data**: unchanged (cell a=5.0843 Aa, density 11.7267 g/cm3, VDOS).
  Cross sections and Bragg edges are those of NCrystal 4.4.6, so no
  `nctest_reason`.

Not changed: the VDOS curve, too soft by 4% in energy below 100K (see
Dynamics). Re-evaluating it is outside a quick fix (see Open issues).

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
  and Skochdopole, J. Am. Chem. Soc. 75 (1953) 5250): smoothed Cp and Cv
  from 20 to 300K (Table 3, 17 rows) and entropy (Table 4, all 7 rows),
  typed into `scripts/plots.py` from the page images. No electronic
  coefficient (assumed negligible from 18 to 28K there).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970, and L.-M. Peng et al., Acta
  Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X:
  msd from the phonon DOS of the dispersion measured by Reese, Sinha and
  Peterson 1973 (not held). Models, not measurements.
- EXFOR 10956002 (Little 1981), 10973002 (Olsen 1982), 21964002 and
  21759002 (Kobayashi 1984, 1982), 12247002 (Havens 1951): total cross
  sections of Th metal (EXFOR search of the triage).
- Phonons: phonondb has no elemental metals. Materials Project phonons of
  mp-37 (pheasy) are softer still (triage: Cv 27% above the measured one
  at 20K), so not a candidate. No own calculation (quick fix).

## Structure

fcc (Fm-3m), Th at (0,0,0), a=5.0843 Aa. The site is cubic (m-3m):
displacements are isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curve (4.17 to 14.53 meV, mean energy 8.98 meV) against the
measurements of Skochdopole (Cv and entropy, no electronic part removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 20 | 30 | 50 | 100 | 200 | 298.16 |
| --- | --- | --- | --- | --- | --- | --- |
| Cv/Cv(measured)-1 | +17.5% | +6.7% | +3.1% | -0.9% | -5.6% | -8.5% |
| phonon energies from entropy | +1.6% | | +4.0% | +4.3% | +1.6% | -1.8% |

A harmonic Cv above the measured Cp (and Cv) is wrong, and it is so up to
80K. The electronic part, not removed, would raise these gaps (the
measured Cv at 298K exceeds 3R by 2.0 J/(K mol)). The sign change of the
entropy at room temperature is within what the electronic entropy (not
removed) and anharmonicity can give.

msd at 293K: file 0.01027 Aa^2, Sears and Shelley 0.00916 Aa^2, Peng et
al. 0.00924 Aa^2 (file 11 to 12% above). No measured Debye-Waller factor
of Th was found (not in Butt et al. 1988).

![msd](results/plots/msd.svg)

With the energies scaled to the entropy at 50K (x1.041) or 100K (x1.044):
msd at 293.15K 0.00950 or 0.00943 Aa^2, Bragg cross sections at 0.5, 0.8,
1 and 2 Aa +8.3/+6.4/+4.8/+1.5% or +9.1/+6.9/+5.2/+1.7%, total cross
sections at most 0.15% different.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Th metal, five EXFOR sets (two shown on
  request), 3 to 7% below the file from 0.01 to 1 eV (Kobayashi 1982 0 to
  6%), medians of data/file per band 0.01-0.03, 0.03-0.1, 0.1-0.3, 0.3-1,
  1-3 eV: Little 1981 0.943, 0.964, 0.958, 0.942, 0.914, Olsen 1982 0.945,
  0.966, 0.964, 0.945, 0.913, Kobayashi 1984 0.931, 0.963, 0.960, 0.949,
  0.918, Kobayashi 1982 0.941, 0.998, 0.983, 0.975, 0.959, Havens 1951
  0.957, 0.960, 0.953, 0.945, 0.916. Not from the VDOS (at most 0.15%).
- Cp and entropy of Skochdopole 1954 (measured, smoothed), without an
  electronic part.

Missing: measured msd of Th, inelastic neutron spectra, and the measured
dispersion (Reese et al. 1973, not held), which would also show the
dynamics of the file. No msd plot: only models, no measurement.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too soft below room temperature. A full pass would
  replace it with the phonons of the force constants Reese et al. 1973
  fitted to their measured dispersion (as was done for Ca_sg225), which
  needs that paper.
- The measured total cross sections are 3 to 7% below NCrystal from 0.01
  to 1 eV and 8 to 9% at 1 to 3 eV (Kobayashi 1982 0 to 6% and 4%),
  which points to the bound scattering cross section of Th in NCrystal's
  element data (13.36 b, measured scattering about 12.5 b at 0.1 to 0.3
  eV by the triage), not to the data file: a matter for the element
  data.
