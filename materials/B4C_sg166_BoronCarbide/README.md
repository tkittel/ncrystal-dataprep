# B4C_sg166_BoronCarbide

## Summary

- **Dynamics replaced**: VDOS curves of B and C from the PBEsol phonon
  calculation of phonondb (mp-696746, the structure model of the file),
  instead of Debye models of 940K (B) and 770K (C). The Debye models gave
  twice the measured entropy at room temperature (NIST-JANAF) and 1.7 to
  2.1 times the msd of the calculation. The new curves reproduce the
  measured entropy within 3.5% from 100 to 1000K. Two Materials
  Project calculations (both structure models) agree with phonondb. The
  old Debye models, with the new structure, are kept in `output/` for
  comparison: a decision for the maintainer.
- **uij added** for the four sites, shapes at 293K from phonondb
  (anisotropy 0.06 to 0.32). They change the Bragg cross section by less
  than 0.1%.
- **Cell**: measured cell of Clark and Hoard 1943 (COD 4124697, a=5.60,
  c=12.12 Aa) instead of the PBE cell of mp-696746 (a=5.6335, c=12.0774
  Aa), with the positions of the PBEsol relaxation of phonondb. Density
  from 2.4875 to 2.5086 g/cm3 (+0.8%), Bragg cross sections 1.3% different
  on average.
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
- COD 4124697: H. K. Clark and J. L. Hoard, J. Am. Chem. Soc. 65 (1943)
  2115, https://doi.org/10.1021/ja01251a026: cell used. The positions of
  this early study are crude (Bragg cross sections 26% different on
  average, with reflections that are weak in all other models, such as
  (101) near 9 Aa). A correction was published (J. Am. Chem. Soc. 67
  (1945) 2279), not read.
- COD 2235962: O. Sologub, Y. Michiue and T. Mori, Acta Cryst. E68 (2012)
  i67, https://doi.org/10.1107/S1600536812033132, B12.88C1.99 at 293K,
  with anisotropic displacements: compared.
- A. Chakraborti et al., arXiv:2103.09040 (2021), Table III: cells of
  carbon-rich boron carbides synthesised at high pressure and measured at
  ambient conditions, a=5.596-5.600, c=12.079-12.114 Aa (17.4 to above
  18.7 at.% C, from calibrations including that of Aselage and Tissot
  1992).
- NIST-JANAF table C-008 (B4C, crystal, melting point 2743K): entropy and
  Cp.
- EXFOR: searched for B4C, B4-C, boron carbide, B12C3 (all reactions,
  below 0 and 1 eV), and for `5-B-CMP` and `6-C-CMP` targets with B4,
  CARBID or B-4 in the text. Only Dunning et al. 1935 (12634006, one
  value for a Maxwellian spectrum), Bacher et al. 1946 (absorption only)
  and Hibdon 1955 (above 370 eV). No thermal total cross sections.

## Structure

The cell of Clark and Hoard with the positions of phonondb. Measured cells
of carbon-rich boron carbide differ by up to 0.4% (c of 12.08 to 12.12
Aa). The PBEsol cell of phonondb is 0.3% larger in volume than the one
used. The ordered B12(CCC) model has the B4C composition, but real boron
carbide mostly has B11C icosahedra (C at a polar site) and C-B-C chains,
with disorder. The ordered B11C(CBC) model of mp-1238815 differs by 6% in
Bragg cross section, the boron-rich crystal of Sologub et al. by 11%:

![Structures compared](results/plots/structures.svg)

| Structure | V [Aa^3] | density [g/cm3] | Bragg, mean diff. to new file |
| --- | --- | --- | --- |
| new file | 329.16 | 2.5086 | |
| old file (mp-696746, PBE) | 331.94 | 2.4875 | 1.30% |
| COD 4124697 (Clark and Hoard 1943, own positions) | 329.16 | 2.5086 | 26.4% |
| mp-1238815 (B11C(CBC), PBE, 30 atoms in Cm) | 216.58 | 2.5417 | 6.1% |
| COD 2235962 (Sologub et al. 2012, B12.88C1.99) | 336.42 | 2.4157 | 10.6% |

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

The three calculations agree, also for the msd (B 0.0031 to 0.0032, C
0.0029 to 0.0034 Aa^2 at 293K). The equivalent displacements measured by
Sologub et al. in their boron-rich crystal are larger (B 0.0053 to
0.0054, chain-end C 0.0071 Aa^2), and so is their anisotropy along the
chain. That crystal has partly occupied chain sites, so the values include
static disorder. They were the basis of the old Debye models. The
thermodynamic data favour the calculated phonons:

![msd](results/plots/msd.svg)

## Validation

Natural boron has 20% B-10: at 1.8 Aa the absorption cross section is
614 barn per atom, the scattering cross section 4.46 barn (4.38 in the
old file). Absorption is unchanged. Scattering cross sections of the old
and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

No measured thermal cross sections exist in EXFOR. Delivered to
ncrystal-datalib (`results/datalib/`, written by `scripts/plots.py`):
plots of the heat capacity (100 to 298.15K, where Cp - Cv exceeds the
differences between the three calculations) and entropy (to 1500K)
against NIST-JANAF C-008, and of the phonon spectra, and the summary of
`results/summary.md`. No candidate data file: the Materials Project
calculations agree with phonondb, and the Debye models in `output/` are
those of the file in NCrystal 4.4.6. The displacements of Sologub et al.
2012 (boron-rich, partly occupied chain sites) are not shown, and no heat
capacities below 100K are in `input/`.

## Open issues

- New VDOS curves or the old Debye models (`output/`): for the
  maintainer.
- The structure model: B12(CCC) as in the title, or a model closer to
  real boron carbide (B11C icosahedra, C-B-C chains, disorder), which needs
  partly occupied sites.
- A modern measured cell of B4C (Aselage and Tissot 1992,
  not read) to replace the 1943 values.
