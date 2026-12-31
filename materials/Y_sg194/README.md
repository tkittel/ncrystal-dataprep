# Y_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Y_sg194.ncmat` against Y_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  1751K (alpha-beta transition, Arblaster 2013).
- Structure credited to the measurement, Spedding, Daane and Herrmann
  1956 (COD 9010984). 4.4.6 cited the Wyckoff entry twice (AMCSD 0011199
  and COD 9008521, a duplicate of 9010984). Compatible: COD 9008521 and
  mp-112.
- VDOS: the Y section of Landolt-Boernstein III/13A (pp. 167-169, DOI
  10.1007/10201666_50).
- Notes with numbers: msd at 295K against Gopi Krishna and Sirdeshmukh
  1998, and why the site is isotropic. Lines within 80 characters.

## Review

Triage found no physics problem, checked here:

- Cell and density (4.4721 g/cm3) of Spedding et al. 1956. mp-112 same
  pattern.
- msd: Gopi Krishna and Sirdeshmukh 1998, Table 1, recommend B_a 0.83(2),
  B_c 0.80(3), mean 0.82(2) Aa^2 at 295(3)K (Gopikrishna et al. 1986,
  corrected for thermal diffuse scattering). File 0.883 (+7.7%, 3.2 sd).
  Sears and Shelley 1991 model of the same dispersion data (Sinha et al.
  1970) 0.855. The VDOS is kept: one X-ray study, and no Cp check without
  a table (see below).
- Anisotropy, left open by the triage: the measured B_c/B_a is 0.96
  (U11 larger, anisotropy about 0.03), so the site is close to isotropic,
  and the ML potential values of the triage (0.02 to 0.25) are not needed.
  The measured shape changes cross sections by under 0.05%. No uij.

## Sources

COD 9010984, 9008521 (CC0), mp-112 (CC BY 4.0), EXFOR (see
`input/provenance.json`), publications cited in the header.

## Validation data (`results/datalib/`)

- Total cross sections: Schmunk et al. 1960 (11634004), Rustad et al.
  1954 (11886007), Koester et al. 1981 (21842022), Seth et al. 1958
  (11788005). Rustad et al. and Schmunk et al. agree within 1% (median)
  from 4 meV to 1 eV, Seth et al. are 3% below from 0.5 to 10 eV,
  Koester et al. 1% above at 1.26 and 5.19 eV. Below the Bragg cut-off
  (2.05 meV) Rustad et al. are 12 to 17% above.
- Debye-Waller factor: Gopi Krishna and Sirdeshmukh 1998.
- Missing: Cp and entropy (Arblaster 2013 low temperature tables of Y,
  or Jennings et al. 1960, to transcribe, gamma 7.851 mJ/(K^2 mol)).

## Open issues

None for the maintainer.
