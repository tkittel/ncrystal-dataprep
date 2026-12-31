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
  deficit with numbers: msd at 293K 10% above Butt et al. 1988, Cv at 100K
  3.7% above NIST-JANAF, and the effect of a scaled curve on Bragg and total
  cross sections. The sentence on validation against Allen et al. 1954 and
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
  NIST-JANAF less gamma T (7.02 mJ/(K^2 mol)): Cv/Cp-1 +3.7% at 100K, and
  the entropy implies phonon energies 2.1 to 2.8% above those of the file
  from 100 to 300K (a lower bound: magnetic entropy is not removed).
- Kresch et al. 2007, Fig. 4: measured DOS (markers) with fitted curves at
  10, 300, 575, 875 and 1275K. Their Table I gives <E>(300K)/<E>(10K) =
  0.985, so the temperature of the digitised curve cannot explain 5%.
- Scaled by 1.05 (`output/`): msd 0.004688 Aa^2 at 293.15K (fits Butt),
  Bragg cross sections at 293.15K +3.2% at 1 Aa and +1.1% at 2 Aa, total
  (with absorption) -0.11% at 1 Aa and +0.22% at 2 Aa, at most 0.3%. But against NIST-JANAF it is too hard:
  Cv/Cp-1 -1.8% at 100K, entropy energies -0.4 to -2.3% from 100 to 300K.
  Calorimetry suggests a factor of about 1.02 to 1.03, the Debye-Waller
  factor 1.05. Not adopted: the maintainer decided to keep the curve (see
  Open issues).
- Magnetic Bragg scattering: magnetic amplitude about 2.7 fm/muB x 0.6 muB
  = 1.6 fm against b = 10.3 fm, so at most about 2% of the nuclear Bragg
  intensity (less with the form factor), not modelled by NCrystal.
- Element data (not this file): the free scattering cross section of Ni in
  NCrystal is 17.91 b, Goldberg and Harvey 1953 measured 17.43(5) b (EXFOR
  12599005). At 3 to 10 eV Merrison and Wiblin 1952 agree with NCrystal
  within 1%, so the evidence is weak. Proposal in the report.

## Sources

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
- Electronic coefficient 7.02 mJ/(K^2 mol) as compiled by C. Kittel,
  Introduction to Solid State Physics (table of chapter 6).

## Structure

One site, Ni on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Not re-evaluated (brief). The route to a fix: a Born-von Karman DOS from
the force constants of Kresch et al. 2007, Table II (triage computed msd
0.00464 Aa^2 with the 10K and 0.00495 with the 300K constants), or the
scaled curve. Both change the physics, so neither is in `results/`.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `vdos.svg`. On the
validation page: total cross sections (Allen et al. 1954, Palevsky 1954,
Gatti et al. 1954, Brown and Bollinger 1958, Merrison and Wiblin 1952 by
default, four more on request), Cp and entropy of NIST-JANAF to 500K
(magnetic heat capacity grows towards 631K), msd against Butt et al. 1988.
The sets spread by about 10%, so EXFOR does not test the VDOS.

## Open issues

- VDOS too soft (msd +10%). Decided with the maintainer: kept, and
  first on the shortlist for a further round of materials (e.g.
  recomputed from the force constants of Kresch et al. 2007).
- Magnetic scattering not included (NCrystal feature).
