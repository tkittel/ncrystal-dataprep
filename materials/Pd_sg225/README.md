# Pd_sg225

Header only: the data lines of `results/Pd_sg225.ncmat` are those of
Pd_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Pd_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title spelt right ("Paladium" and "struture" were misspelt),
  with formula and "cubic, SG-225 / Fm-3m", phase range 0 to 1828K
  (Arblaster 2018), the structure source cited once (COD 9008478, Wyckoff
  1963, which is AMCSD 0011155), compatible COD entries 9009820 (Ellner
  1981) and 9012962 (Owen and Yates 1933) and Materials Project mp-2, the
  VDOS source as the chapter Pd of Landolt-Boernstein III/13a with its DOI
  (296K curve of Fig. 4, from force constants fitted to the phonons of
  Miiller and Brockhouse 1971), the E^2 extension below 2.73 THz, the msd
  against the measured value, the isotropic site, and the missing
  resonance near 2.9eV.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.8898 Aa, density 12.010 g/cm3: agrees with Owen and Yates 1933
  (3.8824 kX = 3.8902 Aa at 18C) and Ellner 1981, Bragg cross sections
  within 0.4 to 0.7% (`results/plots/structures.svg`). mp-2 (DFT, a=3.917 Aa) is 0.7%
  larger. No quick fix needed.
- The VDOS was digitised from Fig. 4 (296K) of the Landolt-Boernstein
  chapter, not taken from its Table 4: compared with the tabulated 296K
  values it deviates by up to about 7 to 20% point by point. The grid
  starts at 11.28 meV (2.73 THz), with 11% of the modes below, which
  NCrystal fills as E^2. Table 4 of the chapter follows E^2 there too.
  The tabulated curve would be a cleaner source (open issue, not a
  decision for 5.0.0: msd and cross sections would change little).
- msd at 293.15K 0.005525 Aa^2, 3.1% below Butt et al. 1988 (0.0057(8)),
  2.7% below the Sears and Shelley model (from the same Miiller and
  Brockhouse DOS). Triage claims hold.
- Heat capacity: against Arblaster 2018 (Table I) less a constant gamma T
  (9.42 mJ/(K^2 mol), Kittel), Cv/Cp-1 is +1.5 to +3.4% from 30 to 298K.
  The electronic heat capacity of Pd is not linear in T (spin
  fluctuations), so this does not test the phonons. Not shown on the
  validation page.

## Sources

- COD 9008478, 9009820, 9012962 (CC0), mp-2 structure (CC BY 4.0, no
  phonons), EXFOR subentries in `scripts/fetch.py`.
- H. R. Schober and P. H. Dederichs, "Pd", Landolt-Boernstein III/13a
  (1981) 112, https://doi.org/10.1007/10201666_32: Fig. 4 (source of the
  VDOS) and Table 4.
- A. P. Miiller and B. N. Brockhouse, Can. J. Phys. 49 (1971) 704,
  https://doi.org/10.1139/p71-087: the phonons behind the curve (not read).
- J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
  https://doi.org/10.1595/205651318X696648: melting point, Cp to 298K.
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.45(6) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).

## Structure

One site, Pd on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Not re-evaluated. msd 0.001287, 0.002193 and 0.005525 Aa^2 at 20, 100 and
293.15K. No DFT comparison: the Materials Project has no phonons for mp-2.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `vdos.svg`. On the validation
page: total cross sections (Duggal and Thaper 1962, Teich et al. 1967 in
two ranges, Richter and Bagge 1964, Meaze and Kim 2011, with the bragg=0
curve on request), msd against Butt et al. 1988. Thin plate data (EXFOR
30838002, 31666002, 31666003) stay out, as before.

## Open issues

- The VDOS could be taken from Table 4 of the chapter (tabulated 296K
  spectrum) instead of the digitised Fig. 4, once transcribed. Not a
  decision for 5.0.0.
- Heat capacity not validated: needs Arblaster 2018 Table I transcribed
  and an electronic heat capacity of Pd as a function of temperature.
- Resonance near 2.9eV and the interference below it missing (NCrystal
  feature).
