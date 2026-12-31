# Nb_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.3004 Aa, density 8.5827 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2745K (Arblaster 2017), structure reference in
  the usual form with its address (the 4.4.6 header cited the same entry
  twice, as AMCSD 0011224 and COD 9008546), mp-75 as a compatible entry,
  VDOS reference with chapter, table and DOI and the force constants it
  comes from, note that the VDOS is probably a few % too soft against the
  measured B and heat capacity, and what that does to Bragg scattering,
  with numbers.

## Review of the existing file

The triage claims were checked and hold:

- Structure, cell, density: bcc, a=3.3004 Aa, density 8.5827 g/cm3, as in
  COD 9008546 (Wyckoff 1963, = AMCSD 0011224). mp-75: 3.3176. COD 1539041
  (Roberge 1975, 3.3063, +0.18%) is close but not listed (0.9% apart in
  Bragg cross sections).
- The site (2a, m-3m) is isotropic, so no uij.
- VDOS: Table 5 of the Nb chapter of Landolt-Boernstein III/13a (Schober
  and Dederichs, pp. 96-103, doi 10.1007/10201666_29), the spectrum at
  296K of the eighth neighbour Born-von Karman fit of Nakagawa and Woods,
  Phys. Rev. Lett. 11 (1963) 271. The file resamples the table linearly
  from 1.25 to 6.50 THz onto 127 points (steps of 0.0417 THz), which trims
  its sharp peaks by up to about 5% (ratio file/table 0.926 in general,
  0.876 at the peak at 3.65 THz).
- msd at 293K: 0.00664 Aa^2 (B 0.524), +7.0% against Butt et al. 1988
  (0.49(2), +1.7 sigma), +16.2% against Sears and Shelley 1991 (fitted to
  the spectrum of Sharp 1969). At 20K +6.3% against Sears and Shelley.
- Heat capacity against Arblaster 2017 (gamma 7.81 mJ/(K^2 mol)): Cv
  equals the total Cp within 0.3% from 50 to 120K, and exceeds Cp - gamma
  T by 4.6% (40K) to 7.8% (298K). Entropy: phonon energies 1.1 to 2.3%
  lower than the curve without gamma, 2.0% (100K) to 7.1% (298K) higher
  with gamma T removed.

Header problems found and fixed: title, no phase range, one source cited
twice, no Materials Project entry, VDOS reference to the volume only, no
note on the softness of the VDOS.

## Sources

- COD 9008546 and 1539041 (CC0), Materials Project mp-75 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 1.005).
- H. R. Schober and P. H. Dederichs, "Nb", Landolt-Boernstein III/13a
  (1981) 96-103, doi 10.1007/10201666_29 (source of the VDOS).
- J. W. Arblaster, "The Thermodynamic Properties of Niobium", J. Phase
  Equilib. Diffus. 38 (2017) 707-722, doi 10.1007/s11669-017-0557-4:
  melting point 2745(7)K, gamma 7.81 (7.79 to 7.85 in its Table 1),
  superconducting below 9.29K, Table 15 (Cp, S from 10 to 298.15K) in
  `input/arblaster2017_table15.csv`.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, and V. F. Sears
  and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970 (tables in `input/*.csv`).
- NIST-JANAF Nb-002 (fetched, superseded by Arblaster 2017 below 298K).
- EXFOR search (`ncdataprep exfor '41-NB-93' --emax 10`, EXFOR of
  2026-09-08): 32 subentries. Used: 31668002 (Wang et al. 2011), 11751005
  and 11751021 (Wu et al. 1947), 10404006 (Serpa 1970), 23605003 (Endo et
  al. 2022, 10 mm), and on request 23605002 (Endo et al., 3 mm) and
  30591002-4 (Adib et al. 1981, 293, 425 and 78K). Not used: the 94Nb sets of Serpa (10404002-5),
  transmissions and resonance data from 1.3 eV (Pilcher 1955, Drindak 2006,
  Meaze 2011), resonance parameters and single points.

## Structure

![Structures compared](results/plots/structures.svg)

mp-75 differs by 2.6% on average (DFT cell 0.5% larger).

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 5.17 meV, mean energy 18.0 meV. The 1.33% of modes below the
grid carry 25.5% of the msd at 293K. No phonondb entry and no Materials
Project phonons were used.

![msd](results/plots/msd.svg)

Phonon energies 3.6% higher (all scaled) would match B=0.49 Aa^2: the
Bragg cross section at 293K would rise by 3.0% at 1 Aa (5.9% at 0.6 Aa,
1.0% at 1.8 Aa), inelastic scattering drop by 5% at 1 Aa, and the total
change by less than 0.3% from 0.6 to 6 Aa, except just beyond the Bragg
cut-off at 4.67 Aa (-0.4%).

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Wang et al. 2011: 0.973
(55-100 meV), 0.996 (0.1-1 eV), 1.000 (1-10 eV), 0.994 (10-30 eV). Wu et
al. 1947: 1.003, 1.001, 1.011 (11751021) and 0.924, 0.968, 0.989
(11751005). Serpa 1970: 0.999 below the cut-off, 0.786 in the Bragg
region, 1.006 (0.1-1 eV), 1.029 (1-2.2 eV). Endo et al. 2022: 0.992 (10
mm) and 1.060 (3 mm) at 10-100 meV, 1.04 to 1.08 from 0.1 to 30 eV. Adib
et al. 1981: 1.43 (293K), 1.50 (425K) and 1.42 (78K) below 5 meV, 0.917
from 0.1 to 2 eV. Their excess below the cut-off does not change with
temperature and their level from 0.1 to 2 eV is 8% below the other sets,
so all three are shown on request only, as the only data on the
temperature dependence.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(5 sets shown, 4 on request), heat capacity and entropy (Arblaster 2017,
with gamma), msd (Butt et al., Sears and Shelley). The second total cross
section plot of ncrystal-datalib (Adib et al. at 78, 293 and 425K) is
merged into the first. Missing: heat capacity over 298K (not
transcribed), the measured dispersion (Nakagawa and Woods 1963, not held).

## Open issues

- The VDOS is probably a few % too soft (msd +7%, Cv - Cp + gamma T). A
  stiffer curve (e.g. the full table of Landolt-Boernstein without the
  trimming, or a fit to the measured dispersion) would need the dynamics re-evaluated, which was not part of the review.
  Decided with the maintainer: kept, and on the shortlist for a further
  round of materials (after Ni).
