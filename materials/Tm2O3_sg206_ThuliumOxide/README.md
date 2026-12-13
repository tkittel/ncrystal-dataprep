# Tm2O3_sg206_ThuliumOxide

## Summary

- Cell unchanged: a=10.4908 Aa (Blanusa et al. 2000, COD 1520870).
- **Positions** of mp-1767 (Materials Project, DFT) in the standard
  setting: Tm2 (-0.0330,0,1/4), O (0.3914,0.1520,0.3797), instead of
  those of COD 1520870, an X-ray powder refinement which puts O 0.03 Aa
  too close to Tm on the 8b sites. Bragg cross sections change by 0.5% on
  average.
- **uij added** for the three sites (shapes from phonondb, mp-1767).
- **Upper limit of the phase** 2657K (C to H transition, Ushakov et al.
  2024) instead of 2614K.
- Header rewritten in the current style, with a note that the
  paramagnetic scattering of Tm3+ is not included.
- VDOS curves unchanged (phonondb agrees within 2% in mean energies).

## Review of the existing file

The file cites COD 1520870: J. Blanusa et al., "An X-ray diffraction and
magnetic susceptibility study of TmxY2-xO3", J. Magn. Magn. Mater. 213
(2000) 75, doi:10.1016/S0304-8853(99)00797-0 (the DOI was missing), the
x=2 member of a series (COD 1520859-1520870). The cell agrees with the
series (linear in x, 10.6046 at x=0, the cell of Y2O3) and with Ushakov
et al. 2024 (10.4852(1) at 25C), so it is kept.

The positions are less good: Tm(8b)-O is 2.2298 Aa against a mean
Tm(24d)-O of 2.2679, while the precise refinements of the series have
these two equal within 0.005 Aa (below), and the contraction from Ho2O3
to Lu2O3 puts Tm-O near 2.26. The DFT positions of mp-1767 at the same
cell give 2.2603 and 2.2592, and reproduce the refinements of Ho2O3, Y2O3
and Lu2O3 within 0.006 Aa, so they are used. This is a decision for the
maintainer (the alternative is to keep the refined positions; the Bragg
cross sections differ by 0.48% on average).

Phase range: Ushakov et al. 2024 measured the C to H transition of Tm2O3
at 2384(14) C (2657K) and melting at 2416(20) C (2689K) by differential
thermal analysis; Konings et al. 2014 (Table 88) give 2588(30)K and
2682K. The newer measurement is used. The source of the 2614K of the file
is unknown.

Header: "ncrystal_onlinedb2ncmat" and the dead phonondb address are gone.

## Sources

- COD 1520870 and the series 1520859-1520869 (CC0), mp-1767 (CC BY 4.0,
  positions).
- S. V. Ushakov et al., Chem. Mater. 36 (2024) 4868,
  doi:10.1021/acs.chemmater.4c00783 (accepted manuscript from NSF PAR):
  transition and melting temperatures, a at 25C.
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-1767:
  https://mdr.nims.go.jp/datasets/28c01bc3-718c-42a2-ab7a-5a2e7cac943b
- Materials Project phonon DOS of mp-1767 (total only, own cell a=10.349
  Aa), with `mp-api`.
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  doi:10.1063/1.4825256: Table 88 (Cp fit above 298.15K, S(298.15K)=139.7
  J/(K mol)), typed into `scripts/plots.py`.
- EXFOR 30224013 (R. L. Zimmerman, L. Q. Amaral and R. Fulfaro, Nucl.
  Phys. A 95 (1967) 683): total cross section of Tm from Tm2O3 powder,
  with O subtracted.
- NIST-JANAF has no table of Tm2O3.

## Structure

### The C-type sesquioxides as a series

Dy2O3, Ho2O3, Tm2O3, Lu2O3 and Y2O3 (bixbyite structure, Ia-3: Ln on 8b
at (1/4,1/4,1/4) and on 24d at (x,0,1/4), O on 48e) were reviewed
together, with one method: measured room temperature cell; positions of a
good refinement, or else those of the Materials Project (DFT) scaled to
that cell; uij shapes from phonondb; VDOS kept where phonondb agrees.
Distances from `scripts/plots.py` (Aa):

| Oxide (new files) | a | source of a / positions | Ln(8b)-O | Ln(24d)-O | mean Ln(24d)-O |
| --- | --- | --- | --- | --- | --- |
| Dy2O3 | 10.6706 | Maslen et al. 1996, 293K / mp-2345 | 2.2981 | 2.2615, 2.2773, 2.3546 | 2.2978 |
| Ho2O3 | 10.6050 | Maslen et al. 1996, 293K (COD 2101512) | 2.2833 | 2.2439, 2.2694, 2.3374 | 2.2836 |
| Y2O3 | 10.604 | Ferreira et al. 2006, 295K (COD 1513300) | 2.2866 | 2.2425, 2.2733, 2.3279 | 2.2812 |
| Tm2O3 | 10.4908 | Blanusa et al. 2000 (COD 1520870) / mp-1767 | 2.2603 | 2.2229, 2.2412, 2.3134 | 2.2592 |
| Lu2O3 | 10.393 | Zeler et al. 2014, 298K / mp-1427 | 2.2393 | 2.2007, 2.2221, 2.2931 | 2.2387 |

Checks of the method and the series:

- a and the mean Ln-O distance fall smoothly from Dy to Lu (lanthanide
  contraction: 0.066, 0.057 and 0.049 Aa in a per step in atomic number),
  and Y2O3 sits on Ho2O3, as Y3+ and Ho3+ have nearly the same size.
- In the precise refinements, Ln(8b)-O equals the mean Ln(24d)-O within
  0.005 Aa (Ho 2.2833/2.2836, Y 2.2866/2.2812, Lu from Zeler et al.
  2.2392/2.2392). Rejected structures break this: COD 1539592 (Dy, the old
  file) 2.2504/2.2985, COD 1520870 (Tm, the old file) 2.2298/2.2679, COD
  7205917 (Y, the old file) 2.3701/2.2755.
- Positions of the Materials Project scaled to the measured cell
  reproduce the refined distances of Ho2O3, Y2O3 and of Lu2O3 (Zeler et
  al.: 2.2392; 2.1954, 2.2277, 2.2945) within 0.006 Aa.
- uij from phonondb have the same shapes for all five (anisotropy, as in
  `matutils.anisotropy`: 8b 0.39-0.42, 24d 0.096-0.108, O 0.31-0.32, all
  above the threshold of 0.05), and their orientation is checked with
  independent structure factors (below).
- The phonondb calculations (PBEsol, no Born charges) have cells 1.2-1.5%
  below the measured ones (Y2O3 0.6%). Their mean phonon energies of Ln
  (18.1-18.3 meV) and O (50-53 meV) are within 2% of the VDOS curves of
  the Dy, Ho, Lu and Tm files (from the 2018 version of phonondb). Their
  msd at 293K are lower: 7-13% (Ln) and 3-5% (O) as given by phonopy,
  4-10% (Ln) with the phonondb curves in NCrystal (`output/`), mostly from
  the low-energy part. The entropy of Lu2O3 (no crystal-field levels)
  favours the curves of the files: S(298.15K) 109.68 J/(K mol) from the
  file, 108.23 from phonondb, 109.96 measured (Konings et al. 2014).

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves (Ramic, phonondb of 2018 with OCLIMAX) are kept. They
agree with the current phonondb calculation (`vdos.svg`; mean energies Tm
17.95/18.26 meV, O 52.05/52.30 meV) and with the total DOS of the
Materials Project. msd at 293.15K: Tm 0.00367, O 0.00502 Aa^2 (phonondb
in NCrystal: 0.00332, 0.00488). No measured displacements were found.

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The uij of the three sites are the shapes of the displacements at 293K
from phonondb (phonopy, `scripts/phonons.py`, 4 significant digits), as
for MgF2: only their shapes are used, the magnitudes follow from the VDOS
curves. phonondb has another origin and hand than the setting of the file;
`phonons.match_setting` finds the axis permutation with signs and the
shift that map the sites onto the phonopy cell, and `phonons.analyse`
rotates the displacements back. `check_uij` in `scripts/plots.py`
recomputes all structure factors (d>0.8 Aa) from the listed sites and uij
with the operations of Ia-3 from spglib: they agree with NCrystal to
1e-11, while with the off-diagonal uij of O negated the largest relative
deviation is 0.8 or more. The uij change Bragg cross sections by only
0.04-0.06% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic.

![uij compared](results/plots/uij.svg)

## Validation

Heat capacity and entropy (`thermo.svg`): Cp and S of Tm2O3 include large
contributions of the crystal-field levels of Tm3+, absent from the VDOS.
At 298.15K the measured S is 139.7 J/(K mol) against 110.5 from the file,
Cp 116.73 against Cv 101.02. These data cannot check the VDOS; Lu2O3 (no
crystal-field levels) is the lattice reference of the series and agrees
within 0.3% in S.

![Heat capacity and entropy](results/plots/thermo.svg)

EXFOR (EXFOR of 2026-09-08, `ncdataprep exfor`) has no total cross
sections of the oxide: searches for the compound in target and sample
fields (`'<formula>|<formula with dash>|<name>.?OX'` with `--process ''
--emax 0`) find only element data measured on oxide powders, and the
compound targets `8-O-CMP` and `<Z>-<El>-CMP` give no hits. Such element
data have the contribution of O subtracted, so no validation plot for
ncrystal-datalib is proposed. The element data show what the file lacks
(`absorption.svg`): the measured cross section of Tm exceeds the 1/v
absorption plus free scattering of Tm by about 25 barn at 25 meV (132
against 106 barn) and 15 barn up to 0.45 eV, the paramagnetic scattering
of Tm3+ (included in the analysis of Zimmerman et al., not modelled by
NCrystal). The header says so.

![Absorption](results/plots/absorption.svg)

![Cross sections](results/plots/xs.svg)

Validation data for ncrystal-datalib: the phonondb VDOS curves
(`results/datalib/`).

## Open issues

- DFT positions instead of the refined ones of COD 1520870: decision for
  the maintainer.
- Paramagnetic scattering of Tm3+ is not in NCrystal: only noted in the
  header.
