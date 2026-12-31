# Mo_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.1473 Aa, density 10.219 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2896K (NIST-JANAF Mo-002), structure reference
  in the usual form with its address (the 4.4.6 header cited the same
  entry twice, as AMCSD 0011221 and COD 9008543), mp-129 as a compatible
  entry, source of the lattice parameter (Jette and Foote 1935), VDOS
  reference with chapter, figure and DOI and the force constants it comes
  from, note that its msd is 12% below the measured B and what that does
  to Bragg scattering, with numbers.

## Review of the existing file

The triage claims were checked and hold:

- Structure, cell, density: bcc, a=3.1473 Aa, density 10.2194 g/cm3, as
  in COD 9008543 (Wyckoff 1963, = AMCSD 0011221). COD 9012432 (Jette and
  Foote, J. Chem. Phys. 3 (1935) 605, doi 10.1063/1.1749562) gives 3.1410, in kX units (times
  1.00202: 3.1473). mp-129: 3.1676 (+0.6%).
- The site (2a, m-3m) is isotropic, so no uij.
- VDOS: the grid (2.5 to 8.07 THz, 128 points) and shape match Fig. 4 of
  the Mo chapter of Landolt-Boernstein III/13a (Schober and Dederichs,
  pp. 86-92, doi 10.1007/10201666_27), the spectrum at 296K of the
  Born-von Karman fit of Powell, Martel and Woods, Can. J. Phys. 55 (1977)
  1601, doi 10.1139/p77-204. The chapter gives no table, so the curve was read off the figure.
- msd at 293K: 0.00278 Aa^2 (B 0.220), -12.1% against Butt et al. 1988
  (0.25(2), -1.5 sigma), -0.2% against Sears and Shelley 1991 (fitted to
  the same spectrum of Powell et al.).
- Heat capacity against NIST-JANAF Mo-002 with gamma T removed (gamma 2.0
  mJ/(K^2 mol), Kittel): +0.7% (100K), -0.3% (200K), -1.1% (298K).
  Entropy: phonon energies within 0.2% of the curve from 100 to 298K.

Header problems found and fixed: title, no phase range, one source cited
twice, no Materials Project entry, VDOS reference to the volume only.

## Sources

- COD 9008543 and 9012432 (CC0), Materials Project mp-129 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 1.006).
- H. R. Schober and P. H. Dederichs, "Mo", Landolt-Boernstein III/13a
  (1981) 86-92, doi 10.1007/10201666_27 (source of the VDOS, read only to
  identify it).
- NIST-JANAF Mo-002 (melting point 2896K, Cp and S from 100K).
- C. Kittel, Introduction to Solid State Physics, 8th ed. (2005), chapter
  6, table 2: gamma 2.0 mJ/(K^2 mol).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, doi 10.1107/S0108767387011929, and V. F. Sears and S. A.
  Shelley, Acta Cryst. A47 (1991) 441, doi 10.1107/S0108767391002970
  (tables in `input/*.csv`).
- EXFOR search (`ncdataprep exfor '42-MO-0' --emax 10`, EXFOR of
  2026-09-08): 31 subentries. Used: 30413002 (Kropff Moreno et al. 1978),
  11915002 (Levin et al. 1951), 31594002 (Meaze et al. 2007), 31603002
  (Wang et al. 2008), 21376005 (Egelstaff and Taylor 1950), and on request
  21278015 (Egelstaff 1953) and 30795002 (Salama and Mazher 1984). Not
  used: raw transmissions from 1 eV (Leinweber et al. 2010, Mucciola et
  al. 2022), resonance data from 4 eV (Bollinger 1962, Hodgson 1952,
  Pevzner 1963, Grigoriev 2008), single points and derived values.

## Structure

![Structures compared](results/plots/structures.svg)

COD 9012432 differs by 1.0% on average (kX cell), mp-129 by 3.0%.

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 10.34 meV, mean energy 24.4 meV. The 1.8% of modes below the
grid carry 20% of the msd at 293K. No phonondb entry and no Materials
Project phonons were used.

![msd](results/plots/msd.svg)

Phonon energies 6.5% lower (all scaled) would match B=0.25 Aa^2: the Bragg
cross section at 293K would drop by 2.8% at 1 Aa (6.6% at 0.6 Aa, 0.9% at
1.8 Aa), inelastic scattering rise by 13% at 1 Aa, and the total change by
less than 0.2% from 0.6 to 6 Aa. Heat capacity and entropy, which agree
within 1.1% and 0.2%, speak against such a softening, so the curve is kept.

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Kropff Moreno et al. 1978
0.973 (5-100 meV), 0.983 (0.1-1 eV), 0.970 (1-10 eV), 1.03 below the
cut-off. Levin et al. 1951: 1.003 (0.1-1 eV). Meaze et al. 2007: 0.940,
0.965, 1.020. Wang et al. 2008: 0.955, 0.941, 0.901. Egelstaff and Taylor
1950: 1.031, 1.141, 1.134. Egelstaff 1953: 1.03 below 5.7 meV. Salama and
Mazher 1984: 0.861, 0.919, 0.916. Over 10 eV the resonances are not in the
file.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(5 sets shown, 2 on request), heat capacity and entropy (NIST-JANAF from
100K), msd (Butt et al., Sears and Shelley). Missing: heat capacity below
100K (no measurements held), the measured dispersion (Powell et al. 1977,
not held).

## Open issues

- The 12% (1.5 sigma) gap between the msd and B of Butt et al. 1988 is
  not resolved: thermodynamics favour the curve.
