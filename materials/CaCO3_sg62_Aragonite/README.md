# CaCO3_sg62_Aragonite

## Summary

- **Structure unchanged** (Antao and Hassan 2009, COD 9013799 = AMCSD
  0006300: a=4.96062, b=7.97006, c=5.74181 Aa in Pmcn), written in the
  setting of the CIF file (Pmcn, 62:bca) with its representative
  positions, instead of an equivalent description in Pnma.
- **uij added** for the four sites (anisotropy Ca 0.20, C 0.32, O1 0.70,
  O2 0.62), shapes at 293K from the force constants of the Materials
  Project (mp-4626) on a dense q-point mesh (43x49x31). Bragg cross
  sections change by 0.49% on average. These shapes are closer than those
  of phonondb to all seven room temperature refinements with uij, and
  within 0.06 of the best one (Bevan et al. 2002), less than any two
  refinements differ (see Structure). The single crystal neutron
  refinement of Jarosch and Heger 1986 confirms them (0.15, phonondb
  0.32), with Ca nearly isotropic (anisotropy 0.06 against 0.20).
- **Header**: title with crystal system and space group, phase statement
  corrected ("0 to 1100 K" -> metastable at ambient pressure, turns into
  calcite on heating), structure reference as COD entry with DOI, COD
  2100187 dropped from the compatible entries (NCrystal refuses its uij),
  dead phonondb address, OCLIMAX authors fixed, a note on the VDOS curves.
- **VDOS curves unchanged** in `results/` (replacement proposed below).
  They have too many modes below 5 meV: msd at 293K 1.4-1.6 times the
  measured displacements, heat capacity at 30K 63% above that measured
  by Staveley and Linford (1969), stated in the header with the
  reference.
- **Proposed** (`output/CaCO3_sg62_Aragonite.ncmat`, a decision for the
  maintainer): the curves of the Materials Project force constants, not
  scaled. They have 200 imaginary modes on a 15x17x11 mesh (lowest -1.92
  THz), more than phonondb (108, lowest -0.98 THz). msd 13-15% above the
  measured values for Ca, -16 to +23% from the X-ray ones for C and O
  (+43% and +30% from the neutron refinement), entropy
  within 3.7% in phonon energy (298-1000K). Still too soft at low
  temperature (Cv 33% above the measured Cp at 30K, 8% at 70K).

## Review of the existing file

| Source | a, b, c [Aa] (Pmcn) | V [Aa^3] | Density | Ca-O, C-O mean [Aa] | Bragg, mean diff. to COD 9013799 |
| --- | --- | --- | --- | --- | --- |
| COD 9013799 (Antao and Hassan 2009), old file | 4.96062 7.97006 5.74181 | 227.01 | 2.9285 | 2.528, 1.284 | |
| COD 9000229 (Dal Negro and Ungaretti 1971) | 4.9616 7.9705 5.7394 | 226.97 | 2.9290 | 2.528, 1.285 | 0.22% |
| COD 5000085 (de Villiers 1971) | 4.9614 7.9671 5.7404 | 226.91 | 2.9298 | 2.528, 1.282 | 0.75% |
| COD 4001361 (Pokroy et al. 2007) | 4.96524 7.96358 5.7484 | 227.30 | 2.9248 | 2.530, 1.281 | 0.52% |
| COD 4001363 (Pokroy et al. 2007, other sample) | 4.96259 7.96782 5.74186 | 227.04 | 2.9281 | 2.529, 1.282 | 0.58% |
| mp-4626 (relaxed) | 4.96053 7.95653 5.69773 | 224.88 | 2.9562 | 2.520, 1.290 | 1.54% |
| new file | 4.96062 7.97006 5.74181 | 227.01 | 2.9285 | 2.528, 1.284 | 0.19% (0.66% without uij) |

The old structure is the same as that of the CIF file (positions
transformed to Pnma). COD 2100187 (Caspi et al. 2005, listed as
compatible) has uij of O2 that are not positive definite (U11=0.0004,
U12=0.00669 Aa^2), so NCrystal refuses it (`UPSTREAM_ERRORS.md`), so it is
no longer listed. All others agree within 0.8%, mp-4626 (c 0.8% short)
within 1.5%.

Review findings, checked:

- msd about 1.5 times the room temperature displacements: confirmed (Ca
  0.0126, C 0.0127, O 0.0181 Aa^2 against Ueq 0.008, 0.008, 0.0123 of
  Antao and Hassan, and 0.0083-0.0090, 0.0066-0.0102, 0.0110-0.0153 of
  the other refinements).
- Phase range wrong: confirmed. Aragonite is the high pressure form of
  CaCO3. At ambient pressure it is metastable (Robie and Hemingway 1995
  tabulate it from 298.15 to 1000K as such) and turns into calcite on
  heating. The temperature depends on sample and heating rate: Antao and
  Hassan, Can. Mineral. 48 (2010) 1225, https://doi.org/10.3749/canmin.48.5.1225
  (abstract, p. 1225), heating a mineral sample (the one of the
  structure) at 8 C/min, find the conversion starting at about 420 C
  (693 K), in bulk at 468 C (741 K) and complete by 500 C. They quote
  (p. 1226) 450 C (723 K) for synthetic aragonite and for aragonite from
  Morocco, and 280 and 360 C (553 and 633 K) for powdered and uncrushed
  biogenic aragonite. The header says "above about 700K (the rate depends
  on the sample)".

## Sources

- COD 9013799: S. M. Antao, I. Hassan, Can. Mineral. 47, 1245 (2009).
  Structure used. Ueq Ca 0.008, C 0.008, O1 0.013, O2 0.012 Aa^2.
- COD 9000229: A. Dal Negro, L. Ungaretti, Am. Mineral. 56, 768 (1971).
- COD 5000085: J. P. R. de Villiers, Am. Mineral. 56, 758 (1971).
- COD 4001361 and 4001363: B. Pokroy, J. S. Fieramosca, R. B. Von
  Dreele et al., Chem. Mater. 19, 3244 (2007).
- COD 2100187: E. N. Caspi, B. Pokroy, P. L. Lee et al., Acta Cryst. B
  61, 129 (2005). Not loadable.
- COD 2103119: D. J. M. Bevan, E. Rossmanith, D. K. Mylrea et al., Acta
  Cryst. B 58, 448 (2002). Single crystal, 293K, refined in P-1: uij
  shapes compared.
- D. Jarosch and G. Heger, TMPM Tschermaks Mineral. Petrogr. Mitt. 35,
  127 (1986), https://doi.org/10.1007/BF01140844: single crystal neutron
  diffraction at room temperature (0.8314 Aa, 666 reflections, Rw 0.014),
  natural crystal with 0.15 wt% SrO, cell a 4.9611(4), b 7.9672(6), c
  5.7407(4) Aa (X-ray). Positions and anisotropic betas (Table 1) and
  r.m.s. amplitudes with their axes (Table 3), in
  `input/jarosch1986_table1.csv` and `input/jarosch1986_table3.csv` (two
  independent transcriptions, Table 1 checked against the page). The
  betas converted with the cell give the amplitudes of Table 3 (Ca 0.092
  Aa along a, b and c). The final cycles were run without extinction
  correction, after correcting the intensities for anisotropic
  extinction and rejecting two reflections (p. 128 to 129), so some
  extinction bias may remain in the displacements. Not in COD.
- The papers of de Villiers and of Dal Negro and Ungaretti (free at
  minsocam.org) were read for their uij: Table 1 and 3 of de Villiers
  (beta23 of O2 misprinted, see Structure), Table 3 of Dal Negro and
  Ungaretti (r.m.s. displacements and axes only, temperature not stated).
- mp-4626 (CC BY 4.0): CIF, force constants (pheasy, supercell 3x3x2 of
  the orthorhombic cell), and the Born effective charges and dielectric
  tensor of the same calculation: 200 imaginary modes on a 15x17x11 mesh
  (lowest -1.92 THz, the lowest branch along a* and b*).
- phonondb mp-4626 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937.
  108 imaginary modes (lowest -0.98 THz, at 0.36 along b* of the Pmcn
  cell, c* of its phonopy cell, supercell 2x2x1).
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995), p.
  267: Cp and S of aragonite from 298.15 to 1000K (S298 = 87.99 J/(K mol),
  from Staveley and Linford 1969). Typed into `produce.py`. No JANAF
  table.
- EXFOR: no aragonite data. Searched (all processes) for
  `CACO3|CA-C-O3|ARAGONITE|CALC.*CARBON`, `20-CA-CMP` and `6-C-CMP`: only
  Rodriguez Palomino et al. 2019 (23531002, total cross section per Ca
  atom, derived from CaCO3 powder with water, which disagrees with all
  direct measurements of the scattering length of Ca, see
  [proposals/element_data/Ca.md](../../proposals/element_data/Ca.md)).
- L. A. K. Staveley, R. G. Linford, J. Chem. Thermodyn. 1, 1 (1969),
  Table 2: Cp and S of aragonite (natural, 0.13 mol% SrCO3, adiabatic
  calorimetry) from 10 to 290K. The values from 30K are typed into
  `produce.py` (those at 10 and 20K are extrapolated).

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (Materials Project force constants, mesh
43x49x31):

| Site | U11 U22 U33 U12 U13 U23 | Anisotropy | phonondb anisotropy (same mesh) |
| --- | --- | --- | --- |
| Ca (4c) | 0.01149 0.01 0.009632 0 0 0.0003775 | 0.20 | 0.55 |
| C (4c) | 0.009593 0.01103 0.008009 0 0 -0.0001245 | 0.32 | 0.73 |
| O1 (4c) | 0.02108 0.01067 0.01461 0 0 -0.00121 | 0.70 | 1.40 |
| O2 (8d) | 0.01042 0.01639 0.01398 0.002554 -0.000157 0.001483 | 0.62 | 0.39 |

Both calculations are unstable. The lowest branch of the Materials
Project is imaginary at 7% of the wave vectors of the default mesh, along
a* and b* (to -1.92 THz at 0.18 of the zone along b*), more than in
phonondb (108 imaginary modes, to -0.98 THz at 0.36 along b*). The
imaginary modes are left out, which makes the uij of phonopy depend on the
mesh and on the lower cut-off of the frequencies (0.05 THz unless said
otherwise). The force constants of the Materials Project were symmetrised
by space group, as on the dense mesh the uij otherwise break the site
symmetry by up to 1.5e-4 Aa^2. The msd of phonopy on the dense mesh (Ca
0.01038 Aa^2) are 8% above those of the VDOS curves (0.0096, default
mesh).

**Measured shapes.** Seven X-ray refinements at room temperature give
anisotropic displacements: Bevan et al. 2002 (COD 2103119, single
crystal, 293K, R 0.026, refined in P-1 with twinning about the twofold
axes of Pnma: its pseudo-equivalent atoms are averaged and given the site
symmetry),
Antao and Hassan 2009, Dal Negro and Ungaretti 1971 (COD 9000229 holds
tensors rebuilt from the r.m.s. displacements and axes of their Table 3,
checked), de Villiers 1971, Caspi et al. 2005 (O2 left out, not positive
definite) and Pokroy et al. 2007 (two entries). `scripts/uij_compare.py`
transforms them to the setting and representative positions of the data
file: Dal Negro and Ungaretti list the positions at -z, Bevan et al. use
the axes c, a, b. The signs of U23 of the three 4c sites then agree
between Dal Negro and Ungaretti and de Villiers. COD 5000085 (de Villiers
1971) has U23 = -0.00695 Aa^2 for O2, from beta23 = -0.003(4) as printed
in Table 1 of the paper, but the r.m.s. displacements of its Table 3
(0.079, 0.106, 0.119 Aa) need beta23 = -0.0003 (-0.00695 gives 0.070,
0.084, 0.140 Aa), so the script uses -0.000695. The uij of Bevan et al.
give Ueq 0.0083 (Ca), 0.0078 (C) and 0.0118 Aa^2 (O), but the Ueq listed
in its CIF differ (C1 0.0058, C2 0.0101), so it is not used for the msd.

The shapes are compared as d = |U/Ueq - U'/Ueq'| / sqrt(3) (Frobenius
norm, about the rms difference of the principal values relative to Ueq,
including the orientation of the axes), per site and as rms over the
sites by multiplicity ("all"), with the uij of phonopy at 293K on
43x49x31:

| Refinement | Materials Project: Ca C O1 O2, all | phonondb: Ca C O1 O2, all |
| --- | --- | --- |
| Bevan et al. 2002 | 0.03 0.09 0.05 0.06, **0.06** | 0.18 0.32 0.32 0.19, **0.25** |
| Antao and Hassan 2009 | 0.12 0.15 0.15 0.15, **0.15** | 0.19 0.25 0.40 0.21, **0.26** |
| Dal Negro and Ungaretti 1971 | 0.10 0.10 0.15 0.10, **0.11** | 0.24 0.32 0.48 0.17, **0.30** |
| de Villiers 1971 | 0.24 0.23 0.17 0.18, **0.20** | 0.32 0.34 0.48 0.26, **0.34** |
| Caspi et al. 2005 (no O2) | 0.52 0.37 0.58 -, **0.50** | 0.63 0.40 0.74 -, **0.60** |
| Pokroy et al. 2007, COD 4001361 | 0.29 0.12 0.25 0.11, **0.19** | 0.31 0.34 0.16 0.19, **0.25** |
| Pokroy et al. 2007, COD 4001363 | 0.25 0.07 0.24 0.10, **0.17** | 0.22 0.37 0.30 0.14, **0.25** |
| Jarosch and Heger 1986 (neutron) | 0.10 0.05 0.13 0.21, **0.15** | 0.24 0.37 0.37 0.30, **0.32** |

![Shapes of the uij compared](results/plots/uij_shapes.svg)

The refinements differ among themselves by 0.11 to 0.65 (median 0.25):
Bevan et al. from the others by 0.11 (Antao and Hassan) to 0.46 (Caspi
et al.), and Bevan et al., Antao and Hassan, Dal Negro and Ungaretti and
de Villiers from each other by 0.11 to 0.20. Anisotropy (Bevan et al.):
Ca 0.15, C 0.52, O1 0.76, O2 0.72. The Materials Project is closer to
every refinement, by 0.06 to 0.19 (0.11 to 0.19 for the four just
named), and lies within the scatter of the refinements (0.06 to 0.20,
Caspi et al. aside). phonondb (anisotropy Ca 0.55, C 0.73, O1 1.40, O2
0.39: O1 much too elongated) is 0.25 to 0.34 from every refinement but
Caspi et al., outside the scatter of the four. So the shapes of the
Materials Project are kept.

The neutron refinement of Jarosch and Heger 1986 (uij from the betas of
Table 1, in the setting of the file) is 0.13 from Bevan et al., 0.16
from Antao and Hassan and Dal Negro and Ungaretti, 0.19 from de Villiers.
Its anisotropy: Ca 0.06, C 0.37, O1 0.71, O2 0.77. The Materials Project
is 0.15 from it (Ca 0.10, C 0.05, O1 0.13, O2 0.21), phonondb 0.32. So
the neutron data confirm the choice. They give Ca nearly isotropic, as
Bevan et al. (0.15) and Dal Negro and Ungaretti (0.16), where the
Materials Project has 0.20: the shape of Ca is the main difference
besides O2. Ueq: Ca 0.0084, C 0.0060, O1 0.0108, O2 0.0100 Aa^2 (O
0.0102), C lower than in any X-ray refinement (0.0070 to 0.0102).

Mesh and cut-off (`scripts/uij_shapes.py`, sums over the irreducible
wave vectors, checked against phonopy on 15x17x11 to 1e-8 Aa^2): the
shapes of the Materials Project on 15x17x11, 21x25x15, 29x33x21 and
57x65x41 differ from those on 43x49x31 by 0.08, 0.035, 0.031 and 0.027,
with cut-offs of 0.2 and 0.5 THz (43x49x31) by 0.04 and 0.06. Over all
these meshes and cut-offs they stay 0.19 to 0.21 from the refinements on
average and 0.06 to 0.11 from Bevan et al. (anisotropy Ca 0.18 to 0.36,
O1 0.70 to 0.88). The Ueq of phonopy (not used) are up to 8% lower on
15x17x11 than on 43x49x31, and within 1% on 57x65x41. The shapes of
phonondb depend more on the cut-off (O1 anisotropy 1.13 to 1.40), and
stay 0.23 to 0.32 from the refinements on average and 0.13 to 0.25 from
Bevan et al.

`compare.check_uij` (d>0.5 Aa, 3186 hkl) agrees to 2e-13, with the
off-diagonal uij of O negated the deviation is 9.1.

## Dynamics

| | old file | proposed (MP) | phonondb | measured |
| --- | --- | --- | --- | --- |
| msd Ca at 293K [Aa^2] | 0.0126 | 0.0096 | 0.0095 | 0.008-0.009 |
| msd C at 293K [Aa^2] | 0.0127 | 0.0086 | 0.0087 | 0.0060-0.0102 |
| msd O at 293K [Aa^2] | 0.0181 | 0.0133 | 0.0139 | 0.0102-0.0153 |
| S at 298.15K [J/(K mol atoms)] | 18.42 | 18.18 | 18.23 | 17.60 (R&H) |
| phonon energies from S, 298/1000K | +5.3/+0.4% | +3.7/-0.5% | +4.0/-0.3% | |
| Cv/Cp-1 at 30, 50, 70K (S&L) | +0.63 +0.20 +0.09 | +0.33 +0.14 +0.08 | +0.40 +0.16 +0.08 | |
| S/S(S&L)-1 at 30, 100, 290K | +1.17 +0.17 +0.05 | +0.46 +0.11 +0.03 | +0.57 +0.12 +0.04 | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![Heat capacity and entropy below 300K](results/plots/thermo_low.svg)

![msd](results/plots/msd.svg)

The three sets of curves are nearly the same above 5 meV. The old ones
start at 1.1 meV with densities that NCrystal extrapolates to two to
three times as many modes below 2 meV as the new calculations have, which
gives the large msd. Both calculations are 2-3% too soft against the
entropy at 298K. Cv/Cp is -0.02 near room temperature and -0.08 at 1000K
(anharmonic). The heat capacity of Staveley and Linford (S&L) shows that
all three sets of curves still have too many modes below about 5 meV:
their Cv is 33-63% above the measured Cp at 30K and 8-9% at 70K, and the
entropy, which accumulates the excess, 46-117% at 30K and 3-5% at 290K
(the third panel of the plot uses a high temperature approximation and
understates this below 100K). The proposed curves remove about half of
the excess of the old ones at 30K. The proposed file has the Materials
Project curves unscaled. Those of phonondb
(`output/CaCO3_sg62_Aragonite_phonondb.ncmat`) are as good in entropy and
msd, from a calculation with fewer imaginary modes, but further from the
measured Cp at 30 to 50K (+40% and +16% against +33% and +14%).

## Validation

No measured cross sections (EXFOR). Old, new and proposed file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file
(`output/CaCO3_sg62_Aragonite.ncmat`) as the data file of the material:
plots of the heat capacity (to 300K: from there Cp exceeds Cv by more than
the candidates differ) and entropy (to 1000K) against Staveley and Linford
(30-290K) and Robie and Hemingway (298.15-1000K), of the msd of each
element against the Ueq of Antao and Hassan 2009, Dal Negro and Ungaretti
1971, de Villiers 1971 and the neutron refinement of Jarosch and Heger
1986 (room temperature), and of the phonon spectra,
with the phonondb variant (`output/CaCO3_sg62_Aragonite_phonondb.ncmat`)
as an extra data file, and the summary of `results/summary.md`. Pokroy et
al. 2007 (COD 4001361 and 4001363) are left out of the msd plots: a study
of biogenic aragonite, whose COD entries do not say which sample they
are. The msd plot of this README still shows them. The comments of the
msd plots give the comparison of the uij shapes (Structure), which no
plot kind of ncrystal-datalib can show.

## Open issues

- Decision: replace the VDOS curves by the proposed ones (`output/`).
- All curves are too soft below 5 meV (heat capacity at 30-70K). A
  scaling of the low energies like that of other materials, fitted to the
  heat capacity of Staveley and Linford, would be a further proposal.
- NCrystal gives O1 and O2 one Ueq (one VDOS per element): 0.0133 Aa^2
  at 293K with the proposed curves. The phonons of the Materials Project
  give O1 14% above O2 (0.01546 and 0.01360 Aa^2, phonopy, 43x49x31), the
  refinements of Bevan et al. 2002 and Jarosch and Heger 1986 8% (0.0124
  and 0.0115, 0.0108 and 0.0100 Aa^2).
- Both force constant sets are unstable in the lowest acoustic branch,
  which sets Cv and msd at low temperature. An own calculation of the
  20-atom cell with a stable lowest branch would be the next candidate
  (`open.json`).
- A plot kind for uij shapes (principal values and axes per site against
  measured ones) would let the website show the comparison of Structure.

## References

- S. M. Antao, I. Hassan, Can. Mineral. 47, 1245 (2009),
  https://doi.org/10.3749/canmin.47.5.1245, COD 9013799.
- A. Dal Negro, L. Ungaretti, Am. Mineral. 56, 768 (1971), COD 9000229.
- J. P. R. de Villiers, Am. Mineral. 56, 758 (1971), COD 5000085.
- B. Pokroy et al., Chem. Mater. 19, 3244 (2007),
  https://doi.org/10.1021/cm070187u, COD 4001361 and 4001363.
- E. N. Caspi, B. Pokroy, P. L. Lee et al., Acta Cryst. B 61, 129 (2005),
  https://doi.org/10.1107/S0108768105005240, COD 2100187.
- D. J. M. Bevan, E. Rossmanith, D. K. Mylrea et al., Acta Cryst. B 58,
  448 (2002), https://doi.org/10.1107/S0108768102003294, COD 2103119.
- D. Jarosch, G. Heger, TMPM Tschermaks Mineral. Petrogr. Mitt. 35, 127
  (1986), https://doi.org/10.1007/BF01140844
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131
- L. A. K. Staveley, R. G. Linford, J. Chem. Thermodyn. 1, 1 (1969),
  https://doi.org/10.1016/0021-9614(69)90031-7
- Materials Project, mp-4626,
  https://www.materialsproject.org/materials/mp-4626
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-4626,
  https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
