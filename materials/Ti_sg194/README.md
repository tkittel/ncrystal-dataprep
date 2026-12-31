# Ti_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Ti_sg194.ncmat` against Ti_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, phase, lattice system and space group, phase range
  0 to 1166K (alpha-beta transition, NIST-JANAF Ti-002).
- Structure: one reference, COD 9008517 (Wyckoff 1963, the same entry as
  AMCSD 0011195, which 4.4.6 cited twice). Compatible: COD 9016190,
  9017383 and mp-46.
- VDOS reference with authors, journal, volume, year and DOI (4.4.6 gave
  "Published 1 January 1979"), and what the curve is: the frequency
  distribution of the force constants fitted to the dispersion measured
  at 295K. Note on its heat capacity at 100K and msd at 293K, and why the
  site is isotropic. Lines within 80 characters.

## Review

Triage found no physics problem of the file, checked here:

- Cell and density (4.5014 g/cm3) as COD 9008517, 9017383 (Fang et al.
  2013, same cell) and 9016190 (c 0.13% smaller). mp-46 1% smaller.
- VDOS (5.0 to 36.1 meV, mean 23.1 meV): Cv at 100, 200, 298.15K 14.26,
  21.33, 23.21 J/(K mol), NIST-JANAF Cp 14.33, 22.37, 25.24 (with the
  electronic part, its seven studies scatter by up to 2.5%). msd at
  293.15K 0.00668 Aa^2, Sears and Shelley 1991 model of the same data
  0.3% lower.
- Materials Project: own phonopy run on the mp-46 force constants
  (`scripts/phonons.py`) gives 8 imaginary modes on a 33x33x17 mesh
  (lowest -0.60 THz near q=(1/3,1/3,0.47)), msd 0.00880 Aa^2 at 293.15K
  and anisotropy 0.008. The triage numbers (msd 0.00663, anisotropy 0.150,
  "no imaginary modes") are not reproduced: they must come from another
  evaluation of the same data. Neither is usable for uij.
- Measured displacements: Gopi Krishna and Sirdeshmukh 1998 list only B
  1.00(21) Aa^2 (Spreadborough and Christian 1959, without correction for
  thermal diffuse scattering), twice the file and the model. Not used.
  No uij.

## Sources

COD 9008517, 9016190, 9017383 (CC0), mp-46 structure and force constants
(CC BY 4.0), NIST-JANAF Ti-002, EXFOR (see `input/provenance.json`).

## Validation data (`results/datalib/`)

- Total cross sections: Schmunk et al. 1960 (11634002), Joki et al. 1961
  (11635004), Koester et al. 1993 (22241011), Kim et al. 2003 (31581003,
  on request). Not shown, reason in the TOML: Gabriel and Robson 1982
  (12747002, three ultracold points).
- Heat capacity and entropy: NIST-JANAF Ti-002, electronic part not
  removed (no evaluated gamma at hand, `gamma_reason`).
- Missing: a measured Debye-Waller factor of Ti with thermal diffuse
  correction, Cp below 100K.

## Open issues

None for the maintainer from this file. Element data of Ti are assessed
separately.
