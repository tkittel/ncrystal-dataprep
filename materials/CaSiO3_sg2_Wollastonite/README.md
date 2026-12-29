# CaSiO3_sg2_Wollastonite

## Summary

- **Dynamics replaced**: VDOS curves of Ca, Si and O from the force
  constants of the Materials Project (mp-4429, wollastonite-1A, VASP and
  pheasy), instead of one Debye model of 539K for all elements. The Debye
  model gave an entropy 25% above the measured one at room temperature,
  a heat capacity 24% too high, and a msd of Ca 44% below the one
  measured in wollastonite-2M. The new curves reproduce the measured
  entropy (Krupka et al. 1985, Robie and Hemingway 1995) to within 2.3%
  in phonon energy from 50 to 1400K, Cv within 1% of Cp from 250 to 380K,
  and the measured displacements within 5%. The old Debye model, with the
  new structure, is kept in `output/` for comparison: a decision for the
  maintainer.
- **uij added** for all 15 sites (anisotropy 0.28 to 1.24), shapes at
  293K from the same calculation.
- **Structure**: Ohashi 1984 (COD 9005777: cell and positions to 4-5
  decimals) instead of Ito et al. 1969 (COD 9012890, 3 decimals), in the
  same setting. Density from 2.9092 to 2.9155 g/cm3 (+0.2%), Bragg cross
  sections 1.3% different on average.
- Header rewritten: phase name (wollastonite-1A) and range (0 to 1398K),
  structure source, sources of the dynamics with their checks.

## Review of the existing file

The file had the structure of Ito, Sadanaga and Takeuchi 1969 (COD
9012890, Proc. Japan Acad. 45, 913), with the axes a and c swapped (a=7.07,
b=7.32, c=7.94 Aa, alpha=103.43, beta=95.37, gamma=90.03), and a single
Debye temperature of 539K for Ca, Si and O. The review found the dynamics
clearly wrong. Confirmed:

| | old file | new file | measured |
| --- | --- | --- | --- |
| entropy at 298.15K [J/(K mol CaSiO3)] | 102.1 | 84.1 | 81.69 (Krupka et al. 1985) |
| Cv / Cp at 298.15K | 1.24 | 1.00 | |
| msd at 293.15K, Ca / Si / O [Aa^2] | 0.0040 / 0.0057 / 0.0100 | 0.0075 / 0.0057 / 0.0099 | 0.0072 / 0.0058 / 0.0095 (Ueq, wollastonite-2M, Hesse 1984) |

The Debye temperature is from R. A. Robie, "Debye temperatures of
selected silicate minerals", U.S. Geological Survey Open-File Report
88-663 (1988), https://doi.org/10.3133/ofr88663 (the old header gave no
number). There, 539K is fitted to the Cp of Krupka et al. 1985 below about
15K (caption of Figure 1, but Table 1 lists 528K): it describes only the
lowest acoustic modes. A Debye model of 539K ends at 46 meV, while the
phonons of wollastonite reach 135 meV (Si-O stretching), and it gives the
heavy Ca the smallest msd. It matches the entropy only from 50 to 100K.

## Sources

- COD 9005777: Y. Ohashi, "Polysynthetically-twinned structures of
  enstatite and wollastonite", Phys. Chem. Minerals 10 (1984) 217,
  https://doi.org/10.1007/BF00309314 (sample WO1T, no displacements in
  the entry). Used.
- COD 9012890 (Ito et al. 1969, old file), mp-4429 CIF: compared.
- Materials Project force constants of mp-4429 (VASP, pheasy, CC BY 4.0),
  at its relaxed cell (396.8 Aa^3, Ohashi 397.0 Aa^3). Mesh 11x11x11 (DOS
  on 25x25x23), 12 slightly imaginary modes (lowest -0.42 THz), ignored.
  The element curves use fewer q-points than the default of
  `phonons.analyse` (`dos_qmax=4e5`), which needs too much memory for 30
  atoms in P-1.
- phonondb has no entry for wollastonite-1A. Its entry mp-5733
  (wollastonite-2M, P2_1/c, PBEsol,
  https://mdr.nims.go.jp/datasets/11475495-e836-4aea-b16a-8d5295d27347)
  is compared: its curves are close to those of mp-4429, but it has many
  imaginary modes (840 on an 11x11x5 mesh, lowest -2.47 THz), which make
  its msd unreliable (O 0.0144 Aa^2).
- K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and J. Ito,
  "Low-temperature heat capacities and derived thermodynamic properties
  of anthophyllite, diopside, enstatite, bronzite, and wollastonite",
  Am. Mineral. 70 (1985) 249 (free at
  http://www.minsocam.org/ammin/AM70/AM70_249.pdf): Table 13, Cp and S of
  wollastonite (Willsboro, New York) from 5 to 380K, typed into
  `scripts/produce.py` (20 to 380K), checked against the page image.
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131, p. 342: Cp and S of wollastonite
  from 298.15 to 1400K (pseudowollastonite above 1398K), typed into
  `scripts/produce.py` (400 to 1400K). NIST-JANAF has no table of CaSiO3.
- COD 9011452: K.-F. Hesse, "Refinement of the crystal structure of
  wollastonite-2M (parawollastonite)", Z. Kristallogr. 168 (1984) 93:
  anisotropic displacements, typed into `scripts/plots.py`. The 2M and 1A
  polytypes have the same layers, stacked differently, so their
  displacements are comparable.
- EXFOR: searched for CaSiO3, wollastonite, calcium silicate, CaSi, and
  `20-CA-CMP`, `14-SI-CMP` targets and SILICATE: only concrete and SiC.
  No data.

## Structure

Ohashi 1984 with a and c swapped (a=7.0653, b=7.3202, c=7.9258 Aa,
alpha=103.426, beta=95.217, gamma=90.055), as Ito et al. in the old file
and as mp-4429. The relaxed positions of mp-4429 are within 0.06 Aa of
those of Ohashi (same origin). The positions of Ito et al. have a wider
spread of Si-O distances (1.583-1.692 Aa, Ohashi 1.578-1.664):

![Structures compared](results/plots/structures.svg)

| Structure | V [Aa^3] | density [g/cm3] | Bragg, mean diff. to new file |
| --- | --- | --- | --- |
| new file (Ohashi 1984, uij of mp-4429) | 396.96 | 2.9155 | |
| new file without uij | 396.96 | 2.9155 | 0.55% |
| old file structure (Ito et al. 1969) | 397.82 | 2.9092 | 1.29% |
| mp-4429 (current CIF) | 398.68 | 2.9029 | 0.75% |

**uij** from phonopy at 293K at the sites of Ohashi (labels of COD
9005777), msd per principal axis:

| Site | msd per axis [Aa^2] | Anisotropy |
| --- | --- | --- |
| CaM1 | 0.00628 0.00801 0.00888 | 0.34 |
| CaM2 | 0.00578 0.00833 0.01040 | 0.57 |
| CaM3 | 0.00588 0.00708 0.00783 | 0.28 |
| Si1 | 0.00449 0.00573 0.00709 | 0.45 |
| Si2 | 0.00449 0.00552 0.00744 | 0.51 |
| Si3 | 0.00456 0.00562 0.00702 | 0.43 |
| OA1 | 0.00596 0.00942 0.01044 | 0.52 |
| OA2 | 0.00575 0.00950 0.01192 | 0.68 |
| OA3 | 0.00568 0.01025 0.01114 | 0.61 |
| OB1 | 0.00598 0.01080 0.01783 | 1.03 |
| OB2 | 0.00634 0.00869 0.02143 | 1.24 |
| OB3 | 0.00550 0.00842 0.00963 | 0.53 |
| OC1 | 0.00453 0.01259 0.01655 | 1.07 |
| OC2 | 0.00538 0.00814 0.01657 | 1.12 |
| OC3 | 0.00559 0.00872 0.01541 | 0.99 |

`compare.check_uij` (structure factors against a sum over the 30 atoms,
spglib hall number 2, d>0.8 Aa, 1616 hkl) agrees to 3e-12. Negating the
off-diagonal uij of O gives deviations of 1.1e3.

## Dynamics

VDOS curves of mp-4429 (new file) and of phonondb for wollastonite-2M,
and the Debye model of the old file:

![VDOS](results/plots/vdos.svg)

Cv against the measured Cp, and the change of the phonon energies implied
by the measured entropy at each temperature (as S changes by -3R per unit
change of the mean ln(E)):

![Heat capacity and entropy](results/plots/thermo.svg)

| | 50K | 100K | 200K | 298.15K | 500K | 1000K | 1400K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| new file, Cv/Cp-1 | +0.084 | +0.043 | +0.015 | -0.002 | -0.018 | -0.044 | -0.066 |
| new file, energies from entropy | +0.4% | +1.1% | +1.8% | +2.0% | +1.5% | -0.4% | -2.3% |
| old file, Cv/Cp-1 | -0.213 | +0.249 | +0.343 | +0.236 | +0.096 | -0.012 | -0.049 |
| old file, energies from entropy | -0.8% | -0.1% | +9.3% | +16.3% | +22.7% | +25.0% | +24.0% |

The curves are about 2% too soft near room temperature (as usual for
these calculations), and Cv falls below Cp at high temperatures (Cp-Cv
and anharmonicity). The msd agree with the displacements measured by
Hesse 1984 in wollastonite-2M (mean Ueq of the sites, Ca +4.7%, Si
-2.6%, O +4.0%):

![msd](results/plots/msd.svg)

## Validation

No measured cross sections exist in EXFOR. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against Krupka et al. 1985
(to 400K, the measurements end at 380K), of the entropy against Krupka et
al. 1985 and Robie and Hemingway 1995 (to 1300K, below the transition to
pseudowollastonite), of the msd of each element against the mean Ueq of
wollastonite-2M of Hesse 1984 (room temperature), and of the phonon
spectra, and the summary of `results/summary.md`. The phonondb curves of
wollastonite-2M are not delivered (another polytype, many imaginary
modes).

## Open issues

- New VDOS curves or the old Debye model (`output/`): for the maintainer.
- No displacements were found for wollastonite-1A itself (those of
  wollastonite-2M are used as a check).
