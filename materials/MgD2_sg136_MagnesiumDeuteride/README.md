# MgD2_sg136_MagnesiumDeuteride

## Summary

- **Cell corrected**: a=4.5025, c=3.0123 Aa (Zachariasen et al. 1963, as
  in its abstract and in COD 2310994) instead of a=4.5618, c=3.0205 Aa
  (COD 2310000, which has the cell of MgH2). Volume -2.8%, density from
  1.497 to 1.541 g/cm3, Bragg edges up to 1.3% shorter in wavelength.
- **uij added** for both sites: shapes of the displacements at 293K from
  phonondb (PBEsol phonons of MgH2, with the mass of D).
- Header: cites COD 2310994, says why not 2310000, keeps the "also
  compatible" entries (checked), fixes two typos in references.
- VDOS curves unchanged (checked against phonondb). The only measured
  displacements, Biso of a two-phase powder at 260K (Bortz et al. 1999),
  give D 10% above the file (2% above phonondb) and Mg about 25% below
  both.

## Review of the existing file

The file cited COD 2310000, attributed to W. H. Zachariasen, C. E. Holley,
J. F. Stamper, "Neutron diffraction study of magnesium deuteride", Acta
Cryst. 16, 352 (1963). Its cell is not that of the paper:

| Source | a [Aa] | c [Aa] | V [Aa^3] | D x |
| --- | --- | --- | --- | --- |
| COD 2310000 (old file) | 4.5618(5) | 3.0205(5) | 62.857 | 0.3051(30) |
| Zachariasen 1963, abstract | 4.5025 | 3.0123 | 61.067 | |
| COD 2310994 (same paper) | 4.5025 | 3.0123 | 61.067 | 0.306 |
| Bortz 1999, neutron, 260K | 4.5010(1) | 3.0100(1) | 60.980 | 0.3040(2) |
| Kohlmann 2008, neutron, ambient | 4.5075(4) | 3.0149(4) | 61.255 | 0.3056(5) |
| MgH2, Ellinger 1955 (COD 4124639) | 4.5168 | 3.0205 | 61.623 | 0.306 |
| mp-23710 (MgH2, PBEsol, static) | 4.4696 | 3.0062 | 60.057 | 0.3044 |

1. The abstract reads: "A magnesium deuteride preparation of composition
   Mg(D0.9H0.1)2 is found to be tetragonal with a=4.5025, c=3.0123 ...".
   COD 2310994 has this cell, with D x=0.306 and 10% H on the D site.
2. COD 2310000 has the c of MgH2 and an a which is that of MgH2 with two
   digits swapped (4.5618 for 4.5168). It is also named "Magnesium hydride"
   in its `_chemical_name_systematic`, and fails to load in strict CIF mode
   (anisotropic displacements for a label "H" which is not a site).
3. With the old cell MgD2 is 2.0% larger than MgH2, with the new one 0.9%
   smaller. But Schimmel et al. 2005 (COD 4111967, neutron, MgD1.95)
   give a=4.52026, c=3.02593 Aa (61.83 Aa^3), 1.2% above the new cell and
   above MgH2, so the choice of cell is open (see open.json). The two
   other neutron studies give cells close to the new one: Bortz et al.
   1999 (Table 1, p. L5) 0.1% smaller at 260K, Kohlmann et al. 2008 (Table
   1, p. 707) 0.3% larger at room temperature.
4. Kohlmann et al. (2008) give Mg-D distances at ambient pressure of
   194.8(2) pm (x2) and 195.1(1) pm (x4), Bortz et al. (1999, Table 2, p.
   L5) 193.51(9) and 195.49(6) pm at 260K (the means, 195.0 and 194.8 pm,
   agree). The new structure gives 194.9 and 194.8 pm (mean 194.8), the
   old one 196.8 and 196.5 pm, the cell of Schimmel et al. with x=0.306
   195.6 pm for both (Bortz et al. in black):

![Mg-D distances](results/plots/mgd_distances.svg)

Typos in the references of the VDOS: "doi: 10. 1103/..." and "Q. J. Phys."
(corrected to "J. Phys.").

## Structure

COD 2310994 with its D (and H) site as D: Mg at 2a, D at 4f (x=0.306),
listed as (.194,.806,1/2), the representative of the old file. Kohlmann
et al. give x=0.3056(5), Bortz et al. 0.3040(2) (3 standard deviations
apart). x=0.306 is kept, as in the MgH2 folder. The 1963
sample was Mg(D0.9H0.1)2: pure MgD2 should be marginally smaller (at most
about 0.1% in volume). No room temperature cell of pure MgD2 with a better
pedigree was found.

The Bragg cross sections of the new file and of COD 2310994 agree (the
small differences come from the uij). The new cell lies between those of
MgH2 (COD 4124639) and DFT (mp-23710), while the old one was outside both:

![Structures compared](results/plots/structures.svg)

**uij**: no measured anisotropic displacements of MgD2 were found (COD
2310000 has them only for a label "H" which is not a site, and the 1963
paper refined only an overall isotropic B).
They are calculated (`scripts/phonons.py`) with phonopy from the PBEsol
phonons of MgH2 (mp-23710) in phonondb, with the mass of D, at 293K, on
an odd Gamma-centred mesh of 19x19x27 (no imaginary modes). The phonondb
cell has its origin shifted by (1/2,1/2,0) from the CIF setting. Result
(Aa^2, CIF convention, before NCrystal scales them to the msd of the VDOS):

| Site | U11=U22 | U33 | U12 | Eigenvalues (axes) |
| --- | --- | --- | --- | --- |
| D (.194,.806,1/2) | 0.02488 | 0.01659 | 0.01072 | 0.0356 [110], 0.0166 [001], 0.0142 [1-10] |
| Mg (0,0,0) | 0.01169 | 0.007504 | -0.001538 | 0.0132 [1-10], 0.0102 [110], 0.0075 [001] |

The three Mg neighbours of D lie in the plane of [1-10] and [001], and D
moves most along [110], perpendicular to it. The uij belong to the listed
positions: another representative of the same orbit, e.g. (.306,.306,0),
needs U12 with the opposite sign (with the same uij, F^2(110) changes from
1.715 to 1.954 barn).

## Dynamics

The VDOS curves of the file (PBE, DFPT, Campi and Bernasconi) agree with
those of phonondb (PBEsol, H mass set to D):

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Mg | 0.0103 | 0.0106 | 0.0103 Aa^2 | 29.6 | 29.9 meV |
| D | 0.0207 | 0.0224 | 0.0221 Aa^2 | 85.4 | 85.0 meV |

Against the Biso of Bortz et al. (1999, Table 1, p. L5, neutron powder
diffraction at 260K, msd = Biso/(8 pi^2)):

| msd at 260K [Aa^2] | measured | file | phonondb curve |
| --- | --- | --- | --- |
| D | 0.0214(5) | 0.0195 (-9%, 3.7 sd) | 0.0210 (-2%, 0.7 sd) |
| Mg | 0.0071(6) | 0.0093 (+31%) | 0.0095 (+34%) |

The sample held about equal parts of alpha- and gamma-MgD2 and traces of
MgO, refined together. D favours the phonondb curve, but Mg lies 24 to
25% below both curves, which no harmonic curve close to either explains:
powder Biso are often biased (absorption, background, correlation with
the scale), and the MgH2 folder judges the Mg value weak evidence too. A
common offset of both Biso that brought Mg up to the curves would raise D
further above them. So
this one powder point does not decide between two curves 8% apart, and
the curves of the file are kept (see open.json). Zachariasen et al.
(1963) refined only an overall B = 2.0(5) Aa^2 (msd 0.025(6) Aa^2), at a
temperature not stated.

![msd](results/plots/msd.svg)

The phonondb curve column is NCrystal with the curves of phonondb
(`output/MgD2_sg136_MagnesiumDeuteride_phonondb.ncmat`), the phonopy column
phonopy itself on the 19x19x27 mesh.

The upper D bands of the file are 2-4 meV lower, and its D modes end at
130 meV, as expected for D (H would reach about 180 meV):

![VDOS](results/plots/vdos.svg)

VDOS per principal axis of the displacements (`output/vdos_phonondb.txt`,
for a future format, and the msd from each curve reproduces the eigenvalues of
phonopy):

![VDOS per axis](results/plots/vdos_axes.svg)

## Validation

No measured cross sections of MgD2 exist in EXFOR (all of EXFOR of
2026-09-08 searched with `ncdataprep exfor`, for any process and target
with MgD2, MgH2, magnesium deuteride or hydride in the reaction, sample or
title, and the raw files for the same words). A literature search found
none either. Total cross sections of MgH2 at 20 and 293K were
measured at ISIS (VESUVIO) by J. R. Granada et al., "Development of
neutron scattering kernels for cold neutron reflector materials",
https://arxiv.org/abs/2103.09145 (for MgH2_sg136_MagnesiumHydride).
Nor were measured phonon spectra or heat capacities of MgD2. Displacements:
the Biso of Bortz et al. (1999) at 260K (see Dynamics). Zachariasen et al.
(1963) refined only an overall isotropic temperature factor, B = 2.0(5)
Aa^2, at a temperature not stated, and Schimmel et al. (2005) studied Nb
catalysed nanostructured MgD2 in situ at 320C.

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): a validation page with the msd of D and Mg against
those of Bortz et al. 1999 (`bortz1999_mgd2_d`, `bortz1999_mgd2_mg`), the
phonon spectra of the file and, as an extra data file,
`output/MgD2_sg136_MagnesiumDeuteride_phonondb.ncmat` (the VDOS curves of
phonondb with the mass of D, written by `scripts/produce.py`), and the
summary of `results/summary.md`.

## Open issues

- Measured total cross sections of MgD2 (none known).
- Cell: Zachariasen et al. 1963 or Schimmel et al. 2005 (open.json).
- VDOS: file (Campi and Bernasconi) or phonondb, after the Biso of D of
  Bortz et al. 1999 (open.json).

## References

- W. H. Zachariasen, C. E. Holley, J. F. Stamper, Acta Cryst. 16, 352
  (1963), https://doi.org/10.1107/S0365110X63000967
- F. H. Ellinger et al., J. Am. Chem. Soc. 77, 2647 (1955),
  https://doi.org/10.1021/ja01614a094, MgH2.
- H. G. Schimmel, J. Huot, L. C. Chapon, F. D. Tichelaar, F. M. Mulder,
  J. Am. Chem. Soc. 127, 14348 (2005), https://doi.org/10.1021/ja051508a,
  COD 4111967.
- M. Bortz, B. Bertheville, G. Boettger, K. Yvon, "Structure of the high
  pressure phase gamma-MgH2 by neutron powder diffraction", J. Alloys
  Compd. 287, L4 (1999), https://doi.org/10.1016/S0925-8388(99)00028-6:
  Tables 1 and 2 (p. L5) in `input/`.
- H. Kohlmann, Y. Zhao, M. F. Nicol, J. McClure, "The crystal structure of
  alpha-MgD2 under high pressure by neutron powder diffraction", Z.
  Kristallogr. 223, 706 (2008), https://doi.org/10.1524/zkri.2008.1126:
  Table 1 (p. 707) in `input/`, the row at ambient pressure used.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23710,
  https://mdr.nims.go.jp/datasets/2cb18663-55e1-413f-8819-63887550d29f
