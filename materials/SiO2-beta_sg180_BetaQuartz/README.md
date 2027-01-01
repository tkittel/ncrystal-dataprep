# SiO2-beta_sg180_BetaQuartz

## Summary

- **Structure replaced**: Kihara 1990 (COD 9005025, X-ray single crystal
  at 848K: a=4.9965, c=5.4570 Aa, O x=0.4152, which is x=0.2076 in the
  (x,2x,1/2) form of the old file) instead of Wyckoff 1926 (COD 1011200:
  a=5.013, c=5.47 Aa, O x=0.197). Volume -0.9%,
  density 2.5143 -> 2.5370 g/cm3, Bragg cross sections at 848K change by
  7.6% on average.
- **uij added**: those measured by Kihara at 848K (anisotropy Si 0.38,
  O 1.36).
- **Header**: phase range corrected ("846 to 1943K" -> 847K to about 1079K,
  where cristobalite becomes stable, but quartz persists above and melts
  metastably at 1696K, NIST-JANAF), new reference, compatible entries
  (Kihara at 891 and 1078K, mp-6922), dead phonondb address replaced,
  OCLIMAX authors fixed, a note that the VDOS curves are too soft.
- **VDOS curves unchanged** (a new VDOS is a decision for the
  maintainer), but wrong: harmonic
  calculations of beta-quartz are unstable. msd of O 0.103 Aa^2 at 848K
  against Ueq 0.055 (Kihara), Si 0.030 against 0.023, and the JANAF
  entropy implies phonon energies 9% higher (900-1300K).
- **Proposed** (`output/SiO2-beta_sg180_BetaQuartz_alphavdos.ncmat`, a
  decision for the maintainer): the phonondb curves of alpha-quartz (mp-7000, stable),
  with the same structure and uij. Entropy within 0.4% in phonon energy
  (900-1300K), but msd O 0.034 and Si 0.017 Aa^2 at 848K, below the Ueq.

## Review of the existing file

Bragg cross sections at 848K, all with the dynamics of the new file:

| Source | a, c [Aa] | V [Aa^3] | Density | Si-O [Aa] | Bragg, mean diff. to COD 9005025 |
| --- | --- | --- | --- | --- | --- |
| COD 9005025 (Kihara 1990, X-ray, 848K), new file | 4.9965 5.457 | 117.98 | 2.5370 | 1.588 | |
| COD 9005029 (Kihara 1990, 891K) | 4.9972 5.4569 | 118.01 | 2.5363 | 1.588 | 0.39% |
| COD 9005033 (Kihara 1990, 1078K) | 4.9965 5.4546 | 117.93 | 2.5381 | 1.587 | 0.82% |
| COD 1011200 (Wyckoff 1926), old file | 5.013 5.47 | 119.05 | 2.5143 | 1.617 | 7.59% |
| mp-6922 (relaxed) | 5.0611 5.5405 | 122.90 | 2.4354 | 1.608 | 9.65% |

![Structures compared](results/plots/structures.svg)

The old structure (Wyckoff 1926, O at x=0.197 with a two-digit
precision) is clearly outdated. Kihara's refinements at 848, 891 and
1078K agree with each other (beta-quartz hardly expands). The short Si-O
distance (1.588 Aa, against 1.61 Aa in alpha-quartz) is the known
apparent shortening of refinements with large O displacements, not an
error. Wright and Lehmann 1981 (COD 1100019, neutron) refine O split over
two half-occupied sites (not compared).

Review findings, checked:

- O msd 1.9x the measured Ueq at 848K: confirmed (0.103 against 0.0548).
- Unstable DFT: confirmed for phonondb mp-6922 (1799 imaginary modes
  on the 19x19x15 mesh, lowest -1.83 THz) and the Materials Project force
  constants (4261, -2.71 THz).
- Kihara structure: adopted.
- Phase range wrong: confirmed. The NIST-JANAF notes have beta-quartz
  stable from 847K to 1079 +- 250K, where high
  cristobalite becomes stable. JANAF notes that these transitions are
  sluggish, and quartz melts metastably at 1696K. The review's "tridymite
  above about 1143K" is not used: JANAF calls the status of tridymite as a
  pure SiO2 phase controversial.

## Sources

- COD 9005025, 9005029, 9005033: K. Kihara, Eur. J. Mineral. 2, 63 (1990),
  single crystal at 848, 891 and 1078K. Structure and uij of 848K used.
  Ueq Si 0.0229, 0.0232, 0.0254 and O 0.0548, 0.0556, 0.0592 Aa^2.
- COD 1011200: R. W. G. Wyckoff, Z. Kristallogr. 63, 507 (1926).
- COD 1100019: A. F. Wright, M. S. Lehmann, J. Solid State Chem. 36, 371
  (1981), neutron, O split.
- mp-6922 (CC BY 4.0): CIF (a +1.3%, c +1.5%), force constants
  (pheasy), and the Born effective charges and dielectric tensor of the
  same calculation: unstable.
- phonondb mp-6922 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/93d8ebae-5983-49de-b34c-61e055f72d0b.
  Unstable.
- phonondb mp-7000 (alpha-quartz, A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d.
  12 slightly imaginary modes (lowest -0.43 THz).
- NIST-JANAF table O-037 (quartz): Cp and S, and the notes on the phases.

## Structure

**uij** (Aa^2, CIF convention, U11 U22 U33 U12 U13 U23) of Kihara at
848K, symmetrised to the site symmetry (the CIF has 0.02646 and 0.01005
for U11 and U12 of Si):

| Site | uij |
| --- | --- |
| Si (3c, 222) | 0.026465 0.02011 0.01991 0.010055 0 0 |
| O (6j, ..2) | 0.04942 0.05464 0.05853 0.02471 0 -0.03218 |

`compare.check_uij` (d>0.5 Aa, 1848 hkl) agrees to 4e-14. With U23 of O
negated the deviation is 17.

## Dynamics

| | old file | proposed (alpha) | phonondb beta | MP beta | measured |
| --- | --- | --- | --- | --- | --- |
| msd Si at 848K [Aa^2] | 0.030 | 0.017 | 0.048 | 0.030 | 0.0229 (Kihara) |
| msd O at 848K [Aa^2] | 0.103 | 0.034 | 0.184 | 0.107 | 0.0548 (Kihara) |
| mean energy Si, O [meV] | 73.1, 62.8 | 73.6, 65.3 | 74.7, 64.8 | 75.5, 66.3 | |
| phonon energies from S, 900-1300K | +7.9 to +8.2% | -0.4 to -0.1% | +3.1 to +3.3% | -0.3 to -0.2% | |

(phonondb and MP beta: imaginary modes left out, so only indicative.
The msd of phonopy leave out modes below 0.05 THz (phonondb) and 0.1 THz
(MP, as phonopy fails at 0.05 THz with the non-analytic term). They
depend on this: without the non-analytic term, MP gives 0.034 and 0.112
Aa^2 at 0.1 THz, but 0.050 and 0.163 Aa^2 at 0.05 THz.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

Beta-quartz is the dynamical average of alpha-like configurations, so a
harmonic calculation of it is unstable, and the curves built on it have
too many soft modes (the old curves start at 3.7 meV). The entropy is
matched by the alpha-quartz curves, but these give too small msd,
in particular for O, whose large anharmonic motion in beta-quartz (or
disorder, as in the split model of Wright and Lehmann) they cannot
describe. The beta curves of the Materials Project match the entropy as
well (-0.4 to -0.2% in phonon energy), but are unstable, with msd of
phonopy 31% (Si) and 96% (O) above the measured ones, which depend on
the treatment of the unstable modes. The old curves overestimate the msd by a similar factor in the
other direction. Neither is right, but the proposal is preferred because it
gets the overall phonon energies (entropy) right and has no artefacts of
the unstable modes.

## Validation

No measured total cross sections compared. Old, new and proposed file at
848 and 1000K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity and entropy against
NIST-JANAF O-037 from 900 to 1300K (above the transition at 847K, the two
candidates differ by less than 0.2% in Cv), of the msd (Ueq) and uij of Si
and O against Kihara 1990 at 848, 891 and 1078K (no uncertainties in the
CIF files), and of the phonon spectra, with the alpha-quartz variant as an
extra data file, and the summary of `results/summary.md`. The unstable
beta-quartz calculations are not shown.

## Open issues

- Decision: replace the VDOS curves by the alpha-quartz curves, keep the
  old ones, or wait for a better calculation (e.g. molecular dynamics of
  beta-quartz, which would also give the large O displacements).
- The Kihara paper was not read: structure and uij are taken from COD.

## References

- K. Kihara, Eur. J. Mineral. 2, 63 (1990),
  https://doi.org/10.1127/ejm/2/1/0063, COD 9005025, 9005029, 9005033.
- R. W. G. Wyckoff, Z. Kristallogr. 63, 507 (1926),
  https://doi.org/10.1524/zkri.1926.63.1.507, COD 1011200.
- A. F. Wright, M. S. Lehmann, J. Solid State Chem. 36, 371 (1981),
  https://doi.org/10.1016/0022-4596(81)90449-7, COD 1100019.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-037.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-7000 and mp-6922,
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d,
  https://mdr.nims.go.jp/datasets/93d8ebae-5983-49de-b34c-61e055f72d0b
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
