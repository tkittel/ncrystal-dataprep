# CaCO3_sg62_Aragonite

## Summary

- **Structure unchanged** (Antao and Hassan 2009, COD 9013799 = AMCSD
  0006300: a=4.96062, b=7.97006, c=5.74181 Aa in Pmcn), now written in the
  setting of the CIF file (Pmcn, 62:bca) with its representative
  positions, instead of an equivalent description in Pnma.
- **uij added** for the four sites (anisotropy Ca 0.43, C 0.23, O1 0.64,
  O2 0.71), shapes at 293K from the force constants of the Materials
  Project (mp-4626). Bragg cross sections change by 0.81% on average.
- **Header**: title with crystal system and space group, phase statement
  corrected ("0 to 1100 K" -> metastable at ambient pressure, turns into
  calcite on heating), structure reference as COD entry with DOI, COD
  2100187 dropped from the compatible entries (NCrystal refuses its uij),
  dead phonondb address, OCLIMAX authors fixed, a note on the VDOS curves.
- **VDOS curves unchanged** (policy of this batch). They have too many
  modes below 5 meV: msd at 293K 1.4-1.6 times the measured displacements.
- **Proposed** (`output/CaCO3_sg62_Aragonite.ncmat`, a decision for the
  maintainer): the curves of the Materials Project force constants (4
  slightly imaginary modes), not scaled. msd within 10-30% of the measured
  values, entropy within 3% in phonon energy (298-1000K).

## Review of the existing file

| Source | a, b, c [Aa] (Pmcn) | V [Aa^3] | Density | Ca-O, C-O mean [Aa] | Bragg, mean diff. to COD 9013799 |
| --- | --- | --- | --- | --- | --- |
| COD 9013799 (Antao and Hassan 2009), old file | 4.96062 7.97006 5.74181 | 227.01 | 2.9285 | 2.528, 1.284 | |
| COD 9000229 (Dal Negro and Ungaretti 1971) | 4.9616 7.9705 5.7394 | 226.97 | 2.9290 | 2.528, 1.285 | 0.22% |
| COD 5000085 (de Villiers 1971) | 4.9614 7.9671 5.7404 | 226.91 | 2.9298 | 2.528, 1.282 | 0.73% |
| COD 4001361 (Pokroy et al. 2007) | 4.96524 7.96358 5.7484 | 227.30 | 2.9248 | 2.530, 1.281 | 0.53% |
| COD 4001363 (Pokroy et al. 2007, other sample) | 4.96259 7.96782 5.74186 | 227.04 | 2.9281 | 2.529, 1.282 | 0.57% |
| mp-4626 (relaxed) | 4.96053 7.95653 5.69773 | 224.88 | 2.9562 | 2.520, 1.290 | 1.53% |
| new file | 4.96062 7.97006 5.74181 | 227.01 | 2.9285 | 2.528, 1.284 | 0.27% (0.63% without uij) |

The old structure is the same as that of the CIF file (positions
transformed to Pnma). COD 2100187 (Caspi et al. 2005, listed as
compatible) has uij of O2 that are not positive definite (U11=0.0004,
U12=0.00669 Aa^2), so NCrystal refuses it (`UPSTREAM_ERRORS.md`); it is
no longer listed. All others agree within 0.8%, mp-4626 (c 0.8% short)
within 1.5%.

Review findings, checked:

- msd about 1.5 times the room temperature displacements: confirmed (Ca
  0.0126, C 0.0127, O 0.0181 Aa^2 against Ueq 0.008, 0.008, 0.0123 of
  Antao and Hassan, and 0.0083-0.0090, 0.0066-0.0102, 0.0110-0.0153 of
  the other refinements).
- Phase range wrong: confirmed. Aragonite is the high pressure form of
  CaCO3; at ambient pressure it is metastable (Robie and Hemingway 1995
  tabulate it from 298.15 to 1000K as such) and turns into calcite on
  heating. The temperature depends on sample and heating rate; the
  statement of the review (741K, from Antao and Hassan 2010) could not be
  checked (`PAPERS_WANTED.md`), so the header says "above about 700K".

## Sources

- COD 9013799: S. M. Antao, I. Hassan, Can. Mineral. 47, 1245 (2009).
  Structure used. Ueq Ca 0.008, C 0.008, O1 0.013, O2 0.012 Aa^2.
- COD 9000229: A. Dal Negro, L. Ungaretti, Am. Mineral. 56, 768 (1971).
- COD 5000085: J. P. R. de Villiers, Am. Mineral. 56, 758 (1971).
- COD 4001361 and 4001363: B. Pokroy, J. S. Fieramosca, R. B. Von
  Dreele et al., Chem. Mater. 19, 3244 (2007).
- COD 2100187: E. N. Caspi, B. Pokroy, P. L. Lee et al., Acta Cryst. B
  61, 129 (2005). Not loadable.
- mp-4626 (CC BY 4.0): CIF and force constants (pheasy, PBE, supercell
  3x3x2): 4 imaginary modes (lowest -0.17 THz).
- phonondb mp-4626 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937.
  108 imaginary modes (lowest -0.98 THz, along c*, supercell 2x2x1).
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995), p.
  267: Cp and S of aragonite from 298.15 to 1000K (S298 = 87.99 J/(K mol),
  from Staveley and Linford 1969). Typed into `produce.py`. No JANAF
  table.
- EXFOR: no aragonite data. Searched (all processes) for
  `CACO3|CA-C-O3|ARAGONITE|CALC.*CARBON`, `20-CA-CMP` and `6-C-CMP`: only
  Rodriguez Palomino et al. 2019 (23531002, mean kinetic energy of Ca in
  CaCO3 powder, not a cross section).

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (Materials Project force constants):

| Site | U11 U22 U33 U12 U13 U23 | Anisotropy | phonondb anisotropy |
| --- | --- | --- | --- |
| Ca (4c) | 0.0109 0.00972 0.01355 0 0 0.001549 | 0.43 | 0.39 |
| C (4c) | 0.00878 0.009937 0.01098 0 0 0.0002473 | 0.23 | 0.51 |
| O1 (4c) | 0.01918 0.009572 0.01705 0 0 -0.001018 | 0.64 | 1.27 |
| O2 (8d) | 0.01011 0.01539 0.01738 0.002927 -0.0002145 0.001968 | 0.71 | 0.52 |

The Materials Project calculation is used as it is nearly stable;
phonondb has unstable modes, which distort its shapes (O1). The measured
uij differ between refinements (e.g. C of Caspi et al. four times more
displaced in the ab plane than along c), so they are not used. `compare.check_uij` (d>0.5 Aa, 3570 hkl)
agrees to 1e-11; with the off-diagonal uij of O negated the deviation is
1400.

## Dynamics

| | old file | proposed (MP) | phonondb | measured |
| --- | --- | --- | --- | --- |
| msd Ca at 293K [Aa^2] | 0.0126 | 0.0105 | 0.0095 | 0.008-0.009 |
| msd C at 293K [Aa^2] | 0.0127 | 0.0090 | 0.0087 | 0.0066-0.0102 |
| msd O at 293K [Aa^2] | 0.0181 | 0.0137 | 0.0139 | 0.0110-0.0153 |
| S at 298.15K [J/(K mol atoms)] | 18.42 | 18.32 | 18.23 | 17.60 (R&H) |
| phonon energies from S, 298/1000K | +3.3/+0.4% | +2.9/+0.1% | +2.5/-0.3% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The three sets of curves are nearly the same above 5 meV. The old ones
start at 1.1 meV with densities that NCrystal extrapolates to two to
three times as many modes below 2 meV as the new calculations have, which
gives the large msd. Both calculations are 2-3% too soft against the
entropy at 298K, with no low temperature data to check further; Cv/Cp is
-0.02 near room temperature and -0.08 at 1000K (anharmonic). The
proposed file has the Materials Project curves unscaled; those of
phonondb (`output/CaCO3_sg62_Aragonite_phonondb.ncmat`) are as good in
entropy and msd, but from an unstable calculation.

## Validation

No measured cross sections (EXFOR). Old, new and proposed file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the heat capacity of
Robie and Hemingway (298-1000K) and the Materials Project VDOS curves.

## Open issues

- Decision: replace the VDOS curves by the proposed ones (`output/`).
- Low temperature heat capacity (Staveley and Linford 1969) and the
  temperature of the conversion to calcite (Antao and Hassan 2010) were
  not read (`PAPERS_WANTED.md`).

## References

- S. M. Antao, I. Hassan, Can. Mineral. 47, 1245 (2009),
  https://doi.org/10.3749/canmin.47.5.1245, COD 9013799.
- A. Dal Negro, L. Ungaretti, Am. Mineral. 56, 768 (1971), COD 9000229.
- J. P. R. de Villiers, Am. Mineral. 56, 758 (1971), COD 5000085.
- B. Pokroy et al., Chem. Mater. 19, 3244 (2007),
  https://doi.org/10.1021/cm070187u, COD 4001361 and 4001363.
- E. N. Caspi, B. Pokroy, P. L. Lee et al., Acta Cryst. B 61, 129 (2005),
  https://doi.org/10.1107/S0108768105005240, COD 2100187.
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131
- Materials Project, mp-4626,
  https://www.materialsproject.org/materials/mp-4626
- A. Togo, phonondb, mp-4626,
  https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
