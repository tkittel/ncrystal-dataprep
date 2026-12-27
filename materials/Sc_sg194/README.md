# Sc_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Sc_sg194.ncmat` against Sc_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  1610K (alpha-beta transition, Arblaster 2013).
- Structure credited to the measurement, Spedding, Daane and Herrmann,
  Acta Cryst. 9 (1956) 559 (COD 9010985). 4.4.6 cited the Wyckoff entry
  twice (AMCSD 0011192 and COD 9008514, a duplicate of 9010985, same
  cell). Compatible: COD 9008514, 9011704 (Saw et al. 1983) and mp-67.
- VDOS: the Sc section of Landolt-Boernstein III/13A (pp. 132-135, DOI
  10.1007/10201666_38).
- Notes with numbers: msd at 300K against Saw et al. 1983 and Gopi
  Krishna and Sirdeshmukh 1998, why the site is isotropic. Lines within 80
  characters.

## Review

Triage found no physics problem, checked here:

- Cell and density (2.9858 g/cm3) of Spedding et al. 1956. Saw et al.
  1983 (neutron, single crystal) a -0.01%, c -0.10%. mp-67 same pattern.
- msd: Saw, Beaudry and Stassis, Phys. Rev. B 27 (1983) 7013, Table II,
  pure Sc at room temperature: B 0.68(2) Aa^2, u^2 0.0083(2) in the plane,
  0.0094(3) along c. File B at 300K 0.745 (+9.6%, 3.3 sd). Gopi Krishna
  and Sirdeshmukh 1998, Table 1: B 0.72(1) at 295(3)K (B_a 0.72(1), B_c
  0.73(1)), file 0.734 (+1.9%). Sears and Shelley 1991 model (same
  dispersion data, Wakabayashi et al. 1971) 0.770 at 300K. The two
  measurements differ by 6%, so the VDOS is kept.
- Anisotropy: Saw et al. 0.127 (U33 larger), Gopi Krishna 0.014. Either
  shape changes the cross sections by under 0.05% at 293.15K. No uij.
- No NIST-JANAF table and no Materials Project phonons for Sc: no Cp
  check here (Arblaster 2013 has the tables, see below).

## Sources

COD 9010985, 9008514, 9011704 (CC0), mp-67 (CC BY 4.0), EXFOR (see
`input/provenance.json`), publications cited in the header.

## Validation data (`results/datalib/`)

- Total cross sections: Wilson 1967 (10488003, within 2% from 0.02 to
  2.5 eV), Dilg and Mannhart 1974 (20965002, within 3% at micro-eV),
  Koester et al. 1993 (22241010, 5 to 6% below, metal with W and Ta),
  Pattenden 1955 (21280002 and 21280003, Sc2O3, on request). Liou et al.
  1978 (10687003) only above 3 eV, not shown.
- Debye-Waller factors: Saw et al. 1983, Gopi Krishna and Sirdeshmukh
  1998.
- Missing: Cp and entropy (Arblaster 2013, Handbook on the Physics and
  Chemistry of Rare Earths 43, 321, low temperature tables of Sc, to
  transcribe, gamma 10.38 mJ/(K^2 mol)).

## Open issues

None for the maintainer.
