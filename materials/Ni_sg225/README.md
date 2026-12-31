# Ni_sg225

Header only: the data lines of `results/Ni_sg225.ncmat` are those of
Ni_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).
For comparison only, `output/Ni_sg225_vdos_x1.05.ncmat` has the same VDOS
with energies scaled by 1.05, which fits the measured Debye-Waller factor.

## Summary

Changes against Ni_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with formula and "cubic, SG-225 / Fm-3m", phase range 0
  to 1728K and ferromagnetism below 631K (NIST-JANAF Ni-001), magnetic
  scattering not included, the structure source cited once (COD 9008476,
  Wyckoff 1963, which is AMCSD 0011153), compatible COD entries 9012427
  (Jette and Foote 1935) and 9013024 (Suh et al. 1988) and Materials
  Project mp-23, what Fig. 4 of Kresch et al. 2007 is (measured DOS, curves
  from 10 to 1275K, which one was digitised is not known), and the known
  deficit with numbers: msd at 293K 10% above Butt et al. 1988, Cv 20 to
  32% above the measured heat capacity of Corruccini and Gniewek 1960 from
  10 to 30K and 3.8% at 100K, and the effect of a scaled curve on heat
  capacity, Bragg and total cross sections. The sentence on validation against Allen et al. 1954 and
  Palevsky 1954 is dropped from the header: both sets are on the validation
  page by default.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.52387 Aa, density 8.908 g/cm3: agrees with Jette and Foote
  (3.5168 kX = 3.5239 Aa at 25C) and Suh et al. (3.524 Aa at 293K)
  (`results/plots/structures.svg`). mp-23 (DFT, moment 0.71 muB) is 1.4%
  smaller. No quick fix needed.
- VDOS too soft, as triage found: msd at 293.15K 0.005145 Aa^2, 9.8% above
  Butt et al. 1988 (0.00469(13), 3.6 standard deviations) and 11% above the
  Sears and Shelley model (from the DOS of Birgeneau et al. 1964). Against
  NIST-JANAF less gamma T (7.0 mJ/(K^2 mol), NBS Monograph 21): Cv/Cp-1
  +3.6% at 100K, and
  the entropy implies phonon energies 2.1 to 2.8% above those of the file
  from 100 to 300K (a lower bound: magnetic entropy is not removed).
- Kresch et al. 2007, Fig. 4: measured DOS (markers) with fitted curves at
  10, 300, 575, 875 and 1275K. Their Table I gives <E>(300K)/<E>(10K) =
  0.985, so the temperature of the digitised curve cannot explain 5%.
- Scaled by 1.05 (`output/`): msd 0.004688 Aa^2 at 293.15K (fits Butt),
  Bragg cross sections at 293.15K +3.2% at 1 Aa and +1.1% at 2 Aa, total
  (with absorption) -0.11% at 1 Aa and +0.22% at 2 Aa, at most 0.3%.
  Against NIST-JANAF less gamma T: Cv/Cp-1 -1.8% at 100K, entropy energies
  -0.4 to -2.4% from 100 to 300K, which the magnetic heat capacity and Cp -
  Cv allow (see Dynamics). Not adopted: the maintainer decided to keep the
  curve (see Open issues).
- Magnetic Bragg scattering: 0.7% of the nuclear scattering in the
  dominant reflection (Shull 1959, p. 172), not modelled by NCrystal.
- Element data (not this file): the free scattering cross section of Ni in
  NCrystal is 17.91 b, Goldberg and Harvey 1953 measured 17.43(5) b (EXFOR
  12599005). At 3 to 10 eV Merrison and Wiblin 1952 agree with NCrystal
  within 1%, so the evidence is weak. Proposal in the report.

## Sources

- C. G. Shull, "Recent magnetic structure studies by neutron diffraction",
  J. Phys. Radium 20 (1959) 169,
  https://doi.org/10.1051/jphysrad:01959002002-3016900 (open access): p.
  172, the magnetic scattering adds 0.7% of the nuclear scattering to the
  dominant Bragg reflection of nickel.
- COD 9008476, 9012427, 9013024 (CC0), mp-23 structure (CC BY 4.0, no
  phonons), NIST-JANAF table Ni-001, EXFOR subentries in `scripts/fetch.py`.
- M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz, Phys. Rev.
  B 75 (2007) 104301, https://doi.org/10.1103/PhysRevB.75.104301: Fig. 4
  (source of the VDOS), Table I (cells, mean energies), Table II
  (force constants at 10 to 1275K).
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.37(1) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).
- Heat capacity of nickel from 1 to 300K: R. J. Corruccini and J. J.
  Gniewek, Specific heats and enthalpies of technical solids at low
  temperatures, NBS Monograph 21 (1960), Table 4 (printed p. 11),
  https://doi.org/10.6028/NBS.MONO.21 (free from NIST), smoothed from Busey
  and Giauque 1952, Keesom and Clark 1935 and Rayne and Kemp 1956, stated
  accuracy at best about 1% up to 20K and 0.2% above 40K. Transcribed into
  `scripts/fetch.py`, all rows checked against the page image. Its
  enthalpies match its Cp integrated by monotone cubic interpolation within
  1.8% at 20K (the two digits of the enthalpy) and 0.1% from 50 to 300K.
  Table 3 (p. 6): Cp = gamma T + alpha T^3 below 4K, gamma = 7.0 mJ/(K^2
  mol), used for all comparisons, Debye temperature at 0K 440K.
  NIST-JANAF Ni-001 agrees with it
  within 0.3% in Cp from 100 to 300K and 0.1% in entropy at 298K. No more
  recent open compilation of the heat capacity of nickel below 100K was
  found.
- For Cp - Cv: the linear expansion coefficient of nickel, 6.1, 11.0 and
  12.6e-6/K at 100, 200 and 300K, from R. J. Corruccini and J. J.
  Gniewek, Thermal expansion of technical solids at low temperatures, NBS
  Monograph 29 (1961), Table 2.1 (printed p. 6),
  https://doi.org/10.6028/NBS.MONO.29 (free from NIST, data of Krupkowski
  and de Haas 1928 and Nix and MacNair 1941), and the bulk modulus of
  nickel, best value 1.903(127)e12 dyn/cm2 = 190 GPa, from H. M. Ledbetter
  and R. P. Reed, J. Phys. Chem. Ref. Data 2 (1973) 531,
  https://doi.org/10.1063/1.3253127, Table 15 (p. 581).

## Structure

One site, Ni on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Not re-evaluated in depth. The route to a fix: a Born-von Karman DOS from
the force constants of Kresch et al. 2007, Table II (triage computed msd
0.00464 Aa^2 with the 10K and 0.00495 with the 300K constants), or the
scaled curve. Both change the physics, so neither is in `results/`.

Heat capacity and entropy of both curves against Corruccini and Gniewek
1960, Cp less gamma T (gamma = 7.0 mJ/(K^2 mol) of its Table 3), entropy
integrated from it from 10K (`results/plots/lowtemp.svg`). Rows below 10K
are left out: below 4K they are the formula of Table 3, and up to 8K the
lattice is less than a fifth of Cp, so the rounding of the table and of
gamma exceeds it (the Debye temperature at 0K stands for them). Cv: mean
of Cv/(Cp - gamma T) - 1 over the rows in each range. theta0: Debye
temperature at 0K, from Cv/T^3 at 1K (E^2 below the grid, as in
NCrystal):

| VDOS | theta0 | Cv 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 440K | | | | | | | | | | |
| NCrystal 4.4.6 (Kresch et al. 2007) | 401K | +26.0% | +23.9% | +15.6% | +6.4% | +1.8% | -2.0% | +27.9% | +16.1% | +8.0% | +2.0% |
| energies x1.05 | 421K | +8.7% | +5.9% | +0.5% | -2.0% | -1.7% | -3.1% | +10.1% | +0.7% | -1.4% | -2.0% |

The Debye temperature from the measured Cp - gamma T is 426 to 440K from 10
to 20K (the two digits of Cp at 15 and 20K give about 1%), falls to 408K at
30K and is 390K from 50 to 100K. That of the curve of NCrystal 4.4.6 is
401K up to 15K and 374 to 378K from 50 to 100K, that of the scaled curve
421K and 393 to 396K.

Magnetic heat capacity: nickel is ferromagnetic, and its spin waves add a
part growing as T^(3/2) to Cp. Neither Table 4 nor the fit of its Table 3
(gamma T + alpha T^3) separate it, so it stays in Cp - gamma T here (part
of it is absorbed in gamma and the T^3 term). Removing it would lower the
measured lattice part and so raise the excess of Cv over it: where Cv is
above Cp - gamma T the excess is a lower bound of the error. From 40K up
it grows with the magnetisation falling towards the Curie point (631K),
and together with Cp - Cv it allows a harmonic Cv below Cp - gamma T.
Cp - Cv = T V beta^2 K is 0.04, 0.27 and 0.54 J/(K mol) at 100, 200 and
300K (0.3, 1.2 and 2.1% of Cp), with the linear expansion 6.1, 11.0 and
12.6e-6/K of NBS Monograph 29 (Table 2.1, p. 6) and K = 190 GPa (best
value of Ledbetter and Reed 1973, Table 15, p. 581, uncertainty 13 GPa).
It explains half of the shortfall of the scaled curve at 200K (2.3%) and
less than half at 300K (4.8%), leaving the rest to the magnetic part and
anharmonicity.

So the curve of NCrystal 4.4.6 is too soft at all temperatures up to
160K: Cv 20 to 32% too high from 10 to 30K and 3.8% at 100K, entropy 8.0%
too high at 100K and 2.0% at 298K (phonon energies 2.2% too low, a lower
bound). The scaled curve is better at every temperature and fits the
msd of Butt et al., but it is still too soft from 10 to 30K (Cv 3 to 14%
high, 6 to 9% on average over 10 to 20K and 20 to 30K, against an
accuracy of 1 to 2% there), and
below 40K a uniform scale can not fix the shape of the curve. Being an
adjusted curve that does not agree with the measurements within their
uncertainties, it is not proposed: the maintainer decides (`open.json`).
Its Cv from 40 to 200K, 0.3 to 2.3% below Cp - gamma T, is consistent with
the magnetic part and Cp - Cv.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `lowtemp.svg`,
`vdos.svg`. On the validation page: total cross sections (Allen et al.
1954, Palevsky 1954, Gatti et al. 1954, Brown and Bollinger 1958, Merrison
and Wiblin 1952 by default, four more on request), Cp of Corruccini and
Gniewek 1960 from 10K and of NIST-JANAF to 500K (magnetic heat capacity
grows towards 631K), entropy integrated from Corruccini and Gniewek and of
NIST-JANAF, msd against Butt et al. 1988.
The sets spread by about 10%, so EXFOR does not test the VDOS.

## Open issues

- VDOS too soft (msd +10%). Decided with the maintainer: kept, and
  first on the shortlist for a further round of materials (e.g.
  recomputed from the force constants of Kresch et al. 2007). The heat
  capacity of Corruccini and Gniewek 1960 confirms it at low temperatures
  (Cv 20 to 32% too high from 10 to 30K): whether this changes the
  decision is a question in `open.json`.
- Magnetic scattering not included (NCrystal feature).
