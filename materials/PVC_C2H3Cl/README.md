# PVC_C2H3Cl

A quick fix (see `docs/process.md`): the density, and the header. What
the file should describe is a decision for the maintainer (`open.json`):
the data file in `results/` has the proposal, pure PVC at 1.41 g/cm3.

## Summary

Changes of `results/PVC_C2H3Cl.ncmat` against PVC_C2H3Cl.ncmat of NCrystal
4.4.6:

- **Density** 1.41 g/cm3 instead of 1.3 g/cm3: amorphous PVC (Gaur,
  Wunderlich and Wunderlich 1983, Table 1). All macroscopic cross sections
  +8.5%. Cross sections per atom unchanged (no Bragg edges, amorphous).
- **Header** rewritten in the usual style: title with formula and state
  ("Polyvinyl Chloride (PVC)" before), that the composition is PVC
  without additives, the glass transition, the densities of amorphous and
  crystalline PVC and of commercial grades with their sources (the range
  of 1.1 to 1.45 g/cm3 was given without source, and its line had 81
  characters), what the H VDOS is, that C and Cl have a Debye temperature
  of 400K with the consequences, and full references (Romanelli et al. was
  cited as "G. Romanelli, et. al." without volume or article number). The
  source of the densities of commercial grades is cited as Wikipedia, with
  Titow 1984 as its source.
- Data lines: unchanged (same numbers, reformatted by `NCMATComposer`,
  e.g. fraction 2/6 written as 1/3 and debye_temp 400.0 as 400).

## Review of the existing file

The file was made by `ncrystal_hfg2ncmat --spec=1xCH2+1xCHali
--formula=C2H3Cl --density=1.3`, right for the repeat unit -CH2-CHCl-
(triage: NCrystal 4.4.6 reproduces its data to 5e-6). Its header says that
the density "can vary from 1.1g/cm3 to 1.45g/cm3, where higher density
materials are more rigid". That is the range of commercial PVC in Titow,
PVC Technology (1984), p. 1186, as quoted by Wikipedia: rigid 1.3 to 1.45,
flexible 1.1 to 1.35 g/cm3. 1.3 g/cm3 is near its middle. So the file
seems meant as a generic commercial PVC. But commercial grades owe their
densities to additives, which also change the composition: fillers (e.g.
calcium carbonate) raise the density of rigid grades, and plasticisers
(organic esters, lighter than PVC) make flexible PVC and lower its density.
The file has the composition of pure PVC, whose density is higher:

| Source | Density [g/cm3] |
| --- | --- |
| Gaur, Wunderlich and Wunderlich 1983, Table 1: amorphous / crystalline (orthorhombic, Pbcm) | 1.41 / 1.477 |
| Arbe et al. 2002 (refs. 20, 21 there): melt, 370 to 420K, fit extrapolated to 293K | 1.389 |
| Wikipedia (infobox) | 1.4 |
| Titow 1984 as quoted by Wikipedia: rigid / flexible commercial PVC | 1.3 to 1.45 / 1.1 to 1.35 |
| NCrystal 4.4.6 | 1.3 |
| proposed | 1.41 |

The fit of Arbe et al. is for the melt: extrapolated through the glass
transition (354K) it is only a rough guide. The proposal is the evaluated
density of amorphous PVC: commercial suspension PVC is largely amorphous
(Gaur et al. 1983, samples of Chang 1977), and a few per cent of crystals
would raise the density by less than 0.3%. At 1.3 g/cm3 the macroscopic
cross section of pure PVC is 7.8% too low, while for plasticised PVC the
composition is wrong (e.g. 30% of DEHP, C24H38O4, by mass would change
the H content per gram by +30% and remove 30% of the Cl). The choice is a
question in `open.json`, with the alternatives.

## Sources

- U. Gaur, B. B. Wunderlich and B. Wunderlich, J. Phys. Chem. Ref. Data
  12 (1983) 29, https://doi.org/10.1063/1.555677: densities (Table 1,
  checked against the page image), glass transition 354K, recommended Cp
  of amorphous PVC (Table 31, p. 52: all 53 rows, 0 to 380K, per C2H3Cl
  unit, transcribed into `scripts/fetch.py` and checked twice against the
  page image). Recommended from the adiabatic calorimetry of Chang (1977)
  on the annealed sample 119, extrapolated from 340 to 354K. Checks: the
  increments of the enthalpy column agree with the integral of Cp within
  0.5%, and the second differences of Cp are smooth. The row at 310K is
  printed with a line through it, but its values agree with the rows
  around it (enthalpy increment within 0.12%), so it is kept.
- A. Arbe et al., J. Chem. Phys. 117 (2002) 1336,
  https://doi.org/10.1063/1.1485283: melt density of their PVC (p. 1337).
  Their neutron data (backscattering, spin echo) are above the glass
  transition and give no msd for the file.
- W. V. Titow, PVC Technology (1984), p. 1186, as quoted in the article
  "Polyvinyl chloride" of Wikipedia (its table of properties, checked in
  December 2026): densities of commercial PVC. The book was not seen, so
  the header cites Wikipedia, with Titow as its source.
- G. Romanelli et al., J. Phys.: Condens. Matter 33 (2021) 285901,
  https://doi.org/10.1088/1361-648X/abfc13: the functional group VDOS of
  `ncrystal_hfg2ncmat`.

## Dynamics

Kept as they are (quick fix). The H VDOS is the sum of the CH2 and
aliphatic CH groups of amino acids (without chlorine), C and Cl have a
Debye temperature of 400K. Harmonic Cv of the file per C2H3Cl unit: 40.5,
67.8 and 79.8 J/(K mol) at 100, 200 and 298.15K, 1.51, 1.58 and 1.35
times the measured Cp (1.35 to 1.65 from 100 to 298K, highest at 150K).
Below 50K the file has too little heat capacity: 0.04, 0.07, 0.16 and 0.30
of the measured one at 5, 10, 20 and 30K, so too few modes below a few
meV. Debye temperatures of 800K for C and 400, 500 or 600K for Cl
change the total cross section at 293.15K from 1 meV to 10 eV by -0.33 to
+0.20%, -0.40 to +0.24% and -0.45 to +0.28%. The Debye model is shared by
the polymer files made with `ncrystal_hfg2ncmat` (STATUS.md). ENDF/B-VIII.0
and VIII.1 have no PVC (triage).

## Validation

No measured total cross section, inelastic spectrum or H msd of PVC was
found (EXFOR searched in the triage: the only PVC entries are a foil used
as a Cl target at MeV energies). On the validation page
(`results/datalib/`): the heat capacity of Gaur et al. 1983 from 5K to the
glass transition at 354K (the rows of the glass of Table 31), which shows
the Debye model of C and Cl to be too soft above 70K and the file to lack
low energy modes below 50K. The comment also says that no cross section
was found, as the website shows no cross section plot without data.

The total cross section of natural Cl (EXFOR 11317003,
Brugger 1956) tests the element data of Cl, not PVC (triage: within 2%
below 3 eV).

## Open issues

- What the file describes, and its density (`open.json`).
- The Debye model of C and Cl (`open.json`).
