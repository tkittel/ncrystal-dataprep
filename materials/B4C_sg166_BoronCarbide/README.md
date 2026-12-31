# B4C_sg166_BoronCarbide

## Summary

- **Dynamics replaced**: VDOS curves of B and C from the PBEsol phonon
  calculation of phonondb (mp-696746, the structure model of the file),
  instead of Debye models of 940K (B) and 770K (C). The Debye models gave
  twice the measured entropy at room temperature (NIST-JANAF) and 1.7 to
  2.1 times the msd of the calculation. The new curves reproduce the
  measured entropy within 3.5% from 100 to 1000K, and the heat capacity
  measured by Kelley 1941 within 1 to 4% from 62 to 295K (the Debye
  models: 57 to 168% too high). Two Materials
  Project calculations (both structure models) agree with phonondb. The
  old Debye models, with the new structure, are kept in `output/` for
  comparison: a decision for the maintainer.
- **uij added** for the four sites, shapes at 293K from phonondb
  (anisotropy 0.06 to 0.32). They change the Bragg cross section by less
  than 0.1%.
- **Cell**: measured cell of Kwei and Morosin 1996 (B4C ground from
  single crystals, neutron powder diffraction at 298K, a=5.59849,
  c=12.06642 Aa) instead of the PBE cell of mp-696746 (a=5.6335,
  c=12.0774 Aa), with the positions of the PBEsol relaxation of phonondb.
  Density from 2.4875 to 2.5211 g/cm3 (+1.4%), Bragg cross sections 1.6%
  different on average. An earlier version of this work used the cell of
  Clark and Hoard 1943 (a=5.60, c=12.12 Aa, 0.5% larger in volume).
- Header rewritten: title and phase range, the structure model (B12
  icosahedra and C-C-C chains, while real boron carbide mostly has B11C
  icosahedra and C-B-C chains), cell and dynamics sources, a remark on the
  absorption by B-10.

## Review of the existing file

The file was converted from the Materials Project structure mp-696746
(PBE): the ordered B12(CCC) model of B4C (B12C3), 36 B and 9 C per
hexagonal cell. The Debye temperatures were "rough" estimates from the
displacements in COD 2235962 (Sologub et al. 2012), a boron-rich boron
carbide (B12.88C1.99). The review found the dynamics clearly wrong.
Confirmed:

| | old file | new file | measured |
| --- | --- | --- | --- |
| entropy at 298.15K [J/(K mol atoms)] | 10.58 | 5.32 | 5.435 (NIST-JANAF C-008) |
| Cv / Cp(JANAF) at 298.15K | 1.52 | 0.97 | |
| msd at 293.15K, B / C [Aa^2] | 0.00563 / 0.00707 | 0.00323 / 0.00339 | |

The Debye models stop at 81 and 66 meV, while the phonons of B4C reach
about 220 meV (the C-C-C chain stretch). Their entropy is 95% too high
at 298.15K and still 33% at 1000K.

## Sources

- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb mp-696746 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/39169759-a255-4e4e-b235-b609a52a6148.
  Hexagonal cell a=5.6192, c=12.0683 Aa (45 atoms, as supercell), mesh
  19x19x19, no imaginary modes. VDOS, positions and uij used.
- Materials Project force constants (VASP, pheasy, CC BY 4.0), with the
  Born effective charges and dielectric tensor of the same calculations,
  of mp-696746 (the same B12(CCC) model) and mp-1238815 (B11C(CBC), Cm,
  ordered, on the convex hull), compared.
- G. H. Kwei and B. Morosin, J. Phys. Chem. 100 (1996) 8031,
  https://doi.org/10.1021/jp953235j: time of flight neutron powder
  diffraction (11B enriched) of B4C ground from crystals grown from a Cu
  melt, Rietveld refinement with B11C icosahedra and C-B-C chains. Table 5
  (p. 8036), in `input/kwei1996_table5.csv`: a=5.59849(6),
  c=12.06642(21) Aa, V=327.530(8) Aa^3 at 298K (cell used), a=5.5973(6),
  c=12.0642(13) Aa at 12K, and the displacements of the four sites at
  both temperatures (printed in units of 0.01 Aa^2). The occupancy of the
  chain centre B3 at 298K is 1.01(2) in the text (p. 8036) and 0.978(18)
  in Table 5. In Table 2 (p. 8035) the volume of set C, x=0.13, is printed
  321.98 Aa^3, while its a and c give 331.98, and the B(5) coordinate is
  labelled x but is z (6c, as in Table 1).
- T. L. Aselage and R. G. Tissot, J. Am. Ceram. Soc. 75 (1992) 2207,
  https://doi.org/10.1111/j.1151-2916.1992.tb04485.x: cells of 14 boron
  carbide powders (amorphous B and graphite reacted at 2000 C) by X-ray
  powder diffraction with a Si internal standard, 8.1 to 20.2 at.% C by
  chemical analysis (B:C within about 5%). Table III (p. 2209), in
  `input/aselage1992_table3.csv`: near B4C (19.2 to 20.2 at.% C) a=5.5980
  to 5.5995 and c=12.0655 to 12.0740 Aa, apart from one sample of 19.6
  at.% (batch 19.3) with a=5.6030, c=12.0802 Aa. Single phase up to
  somewhat below 20 at.% C (p. 2209).
- COD 4124697: H. K. Clark and J. L. Hoard, J. Am. Chem. Soc. 65 (1943)
  2115, https://doi.org/10.1021/ja01251a026: cell of the earlier version
  of this work, from single crystal photographs. Its two cells disagree:
  the rhombohedral a_r=5.19 Aa and alpha=65 deg 18' (p. 2115) give
  a=5.600, c=12.18 Aa in hexagonal axes, not the a=5.60, c=12.12 Aa
  printed with them. The summary (p. 2119) has alpha=66 deg 18', which
  the correction (J. Am. Chem. Soc. 67 (1945) 2279,
  https://doi.org/10.1021/ja01228a604) corrects to 65 deg 18'. The
  positions are crude (Bragg cross sections 27% different on average,
  with reflections that are weak in all other models, such as (101) near
  9 Aa). In Table I (p. 2116) the heading "Carbon" stands above the
  second 6h row, which the text makes boron.
- COD 2235962: O. Sologub, Y. Michiue and T. Mori, Acta Cryst. E68 (2012)
  i67, https://doi.org/10.1107/S1600536812033132, B12.88C1.99 at 293K,
  with anisotropic displacements: compared.
- A. Chakraborti et al., arXiv:2103.09040 (2021), Table III: cells of
  carbon-rich boron carbides synthesised at high pressure and measured at
  ambient conditions, a=5.596-5.600, c=12.079-12.114 Aa (17.4 to above
  18.7 at.% C, from calibrations including that of Aselage and Tissot
  1992).
- K. K. Kelley, J. Am. Chem. Soc. 63 (1941) 1137,
  https://doi.org/10.1021/ja01849a072: adiabatic calorimetry of granular
  crystalline B4C (Norton Company, 96% B4C and 4% free and included
  graphite, 144.3 g, p. 1137), 29 points from 54.5 to 294.3K (Table I, p.
  1138), corrected for the graphite (by 10.0% at 54.5K and 0.97% at 294K),
  average error stated as not above 0.5% apart from that correction (p.
  1138). S(298.16K) = 6.47(7) cal/(K mol), 0.047 of it from a T^3
  extrapolation below 53.1K (Table II, p. 1139). Defined calorie of 4.1833
  international joules (p. 1137), converted with 4.184 J. Tables I and II
  transcribed into `input/` (`scripts/fetch.py`).
- NIST-JANAF table C-008 (B4C, crystal, melting point 2743K): entropy and
  Cp. Its values below 298.15K come from Kelley 1941 (C-008 text).
- P. R. H. Tuerkes, E. T. Swartz and R. O. Pohl, AIP Conf. Proc. 140
  (1986) 346, https://doi.org/10.1063/1.35611: heat capacity of one hot
  pressed B4C sample from about 2 to 60K in a figure only (Fig. 1, not
  read off), joining smoothly onto Kelley's data (p. 350). A Debye
  temperature of 1470K at 0K from the elastic moduli of hot pressed B4C
  (Schwetz and Grellner, p. 349), and an excess heat capacity in all
  boron carbides measured, as of about 0.3% of the modes near 9 meV
  (Einstein temperature about 100K, p. 350), which they take for an
  impurity mode.
- EXFOR: searched for B4C, B4-C, boron carbide, B12C3 (all reactions,
  below 0 and 1 eV), and for `5-B-CMP` and `6-C-CMP` targets with B4,
  CARBID or B-4 in the text. Only Dunning et al. 1935 (12634006, one
  value for a Maxwellian spectrum), Bacher et al. 1946 (absorption only)
  and Hibdon 1955 (above 370 eV). No thermal total cross sections.

## Structure

The cell of Kwei and Morosin 1996 at 298K with the positions of phonondb.
Measured cells compared (V against the one used):

| Cell | a [Aa] | c [Aa] | V [Aa^3] | V diff. |
| --- | --- | --- | --- | --- |
| Kwei and Morosin 1996, 298K (used) | 5.59849(6) | 12.06642(21) | 327.53 | |
| Kwei and Morosin 1996, 12K | 5.5973(6) | 12.0642(13) | 327.33 | -0.06% |
| Aselage and Tissot 1992, 20.2 at.% C | 5.5991(5) | 12.0740(17) | 327.81 | +0.08% |
| Aselage and Tissot 1992, 19.4 at.% C | 5.5980(5) | 12.0707(20) | 327.59 | +0.02% |
| Aselage and Tissot 1992, 19.2 at.% C | 5.5995(6) | 12.0707(28) | 327.76 | +0.07% |
| Aselage and Tissot 1992, 19.6 at.% C (batch 19.7) | 5.5993(8) | 12.0655(31) | 327.60 | +0.02% |
| Aselage and Tissot 1992, 19.6 at.% C (batch 19.3) | 5.6030(8) | 12.0802(34) | 328.43 | +0.28% |
| Clark and Hoard 1943, hexagonal | 5.60 | 12.12 | 329.16 | +0.50% |
| Clark and Hoard 1943, from a_r and alpha | 5.600 | 12.180 | 330.79 | +0.99% |
| phonondb (PBEsol) | 5.6192 | 12.0683 | 330.02 | +0.76% |

The neutron cell of Kwei and Morosin (B4C composition, measured at 298K)
agrees with four of the five X-ray cells of Aselage and Tissot near B4C
within 0.1% in volume. Clark and Hoard is 0.5% larger, in c (12.12 Aa
lies between their 17.4 and 16.0 at.% C samples), and its own
rhombohedral cell gives 12.18 Aa. The cell of Kwei and Morosin is
therefore used. It changes the Bragg cross sections of the file by 0.7%
on average against the cell of Clark and Hoard. The ordered B12(CCC) model has the B4C composition, but real boron
carbide mostly has B11C icosahedra (C at a polar site) and C-B-C chains,
with disorder. The ordered B11C(CBC) model of mp-1238815 differs by 6% in
Bragg cross section, the boron-rich crystal of Sologub et al. by 11%:

![Structures compared](results/plots/structures.svg)

| Structure | V [Aa^3] | density [g/cm3] | Bragg, mean diff. to new file |
| --- | --- | --- | --- |
| new file | 327.53 | 2.5211 | |
| new file, cell of Clark and Hoard 1943 | 329.16 | 2.5086 | 0.72% |
| old file (mp-696746, PBE) | 331.94 | 2.4875 | 1.62% |
| COD 4124697 (Clark and Hoard 1943, own positions) | 329.16 | 2.5086 | 26.8% |
| mp-1238815 (B11C(CBC), PBE, 30 atoms in Cm) | 216.58 | 2.5417 | 6.2% |
| COD 2235962 (Sologub et al. 2012, B12.88C1.99) | 336.42 | 2.4157 | 11.0% |

The model and the old file are kept, as the title says. A disordered
B11C(CBC) model would need partly occupied sites (a decision for the
maintainer, see Open issues).

**uij** (sites of R-3m, hexagonal axes) from phonopy at 293K, msd per
principal axis:

| Site | msd per axis [Aa^2] | Anisotropy |
| --- | --- | --- |
| B, equatorial (18h) | 0.00278 0.00319 0.00358 | 0.25 |
| B, polar (18h) | 0.00263 0.00332 0.00364 | 0.32 |
| C, chain end (6c) | 0.00304 (along c) 0.00322 0.00322 | 0.06 |
| C, chain centre (3b) | 0.00296 (along c) 0.00412 0.00412 | 0.31 |

The uij are written with the constraints of the site symmetry
(U11=U22 and U23=-U13 on 18h, U11=U22=2U12 and U13=U23=0 on 6c and 3b).
`compare.check_uij` (structure factors against a sum over the 45 atoms,
spglib hall number 458, d>0.6 Aa, 1017 hkl) agrees to 1.2e-13. Negating
the off-diagonal uij of B gives deviations of 2.5.

## Dynamics

VDOS curves of phonondb and of the two Materials Project calculations,
and the Debye models of the old file:

![VDOS](results/plots/vdos.svg)

Entropy per mol of atoms against NIST-JANAF:

![Entropy](results/plots/entropy.svg)

| S/S(JANAF)-1 | 100K | 200K | 298.15K | 500K | 1000K |
| --- | --- | --- | --- | --- | --- |
| old file | +1.72 | +1.27 | +0.95 | +0.58 | +0.33 |
| phonondb mp-696746 (new file) | -0.016 | -0.024 | -0.021 | -0.035 | -0.027 |
| MP mp-696746 | -0.096 | -0.051 | -0.034 | -0.040 | -0.029 |
| MP mp-1238815 (B11C(CBC)) | -0.079 | -0.021 | -0.018 | -0.035 | -0.028 |

Heat capacity (Cv/Cp(JANAF)-1 of the new file: -0.02 at 100 and 200K,
-0.03 at 298.15K, -0.05 at 400K):

![Heat capacity](results/plots/heatcapacity.svg)

### Heat capacity of Kelley 1941

Kelley 1941 measured Cp of crystalline B4C from 54.5 to 294.3K (29
points). The sample held 4% graphite, for which Kelley corrected by 10.0%
at 54.5K and 0.97% at 294K. The harmonic Cv of the curves against these
points, per mol of atoms (lower panel: Cv/Cp-1, the Debye models of the
old file are off scale):

![Kelley 1941](results/plots/kelley.svg)

| T [K] | old file (Debye) | phonondb (new file) | MP mp-696746 | MP mp-1238815 |
| --- | --- | --- | --- | --- |
| 54.5 | +225% | +9.0% | -4.1% | -6.3% |
| 66.2 | +168% | -4.1% | -12.9% | -12.3% |
| 80.1 | +158% | -3.4% | -10.1% | -7.2% |
| 102 | +151% | -2.0% | -6.4% | -2.0% |
| 153.5 | +122% | -2.7% | -4.4% | -1.0% |
| 204.1 | +93% | -1.9% | -2.6% | -1.0% |
| 294.3 | +57% | -0.9% | -0.9% | -0.9% |

Mean Cv/Cp-1 over the measured points:

| Range [K] | points | old file (Debye) | phonondb (new file) | MP mp-696746 | MP mp-1238815 |
| --- | --- | --- | --- | --- | --- |
| 54-62 | 2 | +211% | +5.6% | -6.5% | -8.2% |
| 62-100 | 7 | +163% | -3.2% | -10.7% | -8.7% |
| 100-150 | 5 | +140% | -2.6% | -5.7% | -1.5% |
| 150-200 | 5 | +110% | -2.4% | -3.6% | -1.0% |
| 200-295 | 10 | +73% | -1.5% | -1.8% | -1.2% |

Entropy at 298.15K against Kelley's 27.07(29) J/(K mol B4C) (6.47(7)
cal): old file +95.5%, phonondb -1.7%, MP mp-696746 -3.0%, MP
mp-1238815 -1.4%. Debye temperatures from Cp at 54.5K: measured 1324K,
old file 894K, phonondb 1286K, MP 1343K and 1353K. At 0K: old file 894K,
phonondb 1536K (the MP DOS curves are smoothed and do not resolve the E^2
limit), against 1470K from the elastic moduli (Tuerkes et al. 1986, p.
349, not a heat capacity).

The Debye models of the old file are far too soft: their Cv is 1.6 to 2.6
times Cp below 100K. phonondb lies 1.5 to 3.2% below Cp from 62 to 295K.
Below about 100K Cp - Cv is negligible, so there its phonons are slightly
too stiff (as its Debye temperature at 0K, 4% above that of the elastic
moduli) or the graphite correction is too small. Above, no measured
thermal expansion and bulk modulus of B4C are among the sources read, so
Cp - Cv is not subtracted. The two lowest points (54.5 and 58.5K) rise
against all three calculations alike (Cv/Cp-1 6 to 13 points higher at
54.5 than at 66.2K), which points to these points (graphite correction
10% at 54.5K) rather than to the curves. The B11C(CBC) model of
mp-1238815 is closer to Cp from 100 to 200K (-1.0 to -1.5% against -2.4
to -2.6%), but 9% below Cp from 62 to 100K. B4C is a semiconductor: no
electronic heat capacity.

**What Kelley's points change.** NIST-JANAF C-008 already rests on
Kelley's data below 298.15K, so the comparison from 100K stands. The new
points add 54.5 to 100K, where the curves differ most: phonondb stays
within 4% (from 62K), the Materials Project curves of both models are 9
to 11% below Cp, and the Debye models are 2.6 times Cp. The choice of the
phonondb curves does not change. No heat capacity below 54K is among the
data used (Tuerkes et al. show theirs in a figure only).

The three calculations agree, also for the msd (B 0.0031 to 0.0032, C
0.0029 to 0.0034 Aa^2 at 293K). The equivalent displacements measured by
Sologub et al. in their boron-rich crystal are larger (B 0.0053 to
0.0054, chain-end C 0.0071 Aa^2), and so is their anisotropy along the
chain. That crystal has partly occupied chain sites, so the values include
static disorder. They were the basis of the old Debye models.

Kwei and Morosin 1996 (Table 5) refined the displacements of B4C ground
from single crystals by neutron powder diffraction at 12 and 298K. Ueq of
the sites against the file (the per-axis msd of phonondb scaled to the
msd of the file at that temperature):

| Site (Kwei and Morosin, file) | 12K measured | 12K file | 298K measured | 298K file |
| --- | --- | --- | --- | --- |
| B1, equatorial B (18h) | 0.0016(4) | 0.00246 | 0.0045(3) | 0.00325 |
| B2, polar B (18h) | 0.0040(5) | 0.00248 | 0.0053(3) | 0.00326 |
| B3, chain centre (B, C in the file) | 0.005(3) | 0.00273 | 0.0093(14) | 0.00381 |
| C4, chain end (6c) | 0.0039(14) | 0.00231 | 0.0044(8) | 0.00323 |

At 298K the measured values are 1.4 to 2.4 times those of the file. The
mean of B1 and B2 rises by 0.0021(4) Aa^2 from 12 to 298K, the file by
0.0008. A rise that large would need far more low energy modes than the
heat capacity of Kelley allows (the file is 3% below Cp from 62 to 100K),
and the 12K value of B1 is below the zero point motion of the file. The
authors take the large values at 12K for static disorder (C on B2, B on
C4). These displacements do not decide against the curves. The
thermodynamic data favour the calculated phonons:

![msd](results/plots/msd.svg)

## Validation

Natural boron has 20% B-10: at 1.8 Aa the absorption cross section is
614 barn per atom, the scattering cross section 4.41 barn (4.38 in the
old file). Absorption is unchanged. Scattering cross sections of the old
and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

No measured thermal cross sections exist in EXFOR. Delivered to
ncrystal-datalib (`results/datalib/`, written by `scripts/plots.py`):
plots of the heat capacity (to 298.15K, where Cp - Cv exceeds the
differences between the three calculations) against the measured points
of Kelley 1941 (54.5 to 294.3K) and NIST-JANAF C-008 (from 100K, shown
as calculated), of the entropy (to 1500K) against NIST-JANAF C-008, of the msd of B
(mean of the icosahedral sites) and C (chain end) against Kwei and
Morosin 1996 (12 and 298K), and of the phonon spectra, and the summary of
`results/summary.md`. No candidate data file: the Materials Project
calculations agree with phonondb, and the Debye models in `output/` are
those of the file in NCrystal 4.4.6. The displacements of Sologub et al.
2012 (boron-rich, partly occupied chain sites) are not shown, and no heat
capacities below 54K are in `input/`.

## Open issues

- New VDOS curves or the old Debye models (`output/`): for the
  maintainer.
- The structure model: B12(CCC) as in the title, or a model closer to
  real boron carbide (B11C icosahedra, C-B-C chains, disorder), which needs
  partly occupied sites.
