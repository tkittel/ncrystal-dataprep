# Y2O3_sg206_Yttrium_Oxide

## Summary

- **Structure replaced**: Ferreira et al. 2006 (COD 1513300, synchrotron
  powder X-ray at 295K, a=10.604 Aa) instead of COD 7205917 (Park et al.
  2011, a=10.6431 Aa, Y-O distances off by up to 0.08 Aa). Volume -1.1%,
  density from 4.976 to 5.032 g/cm3, Bragg edges 0.37% shorter in
  wavelength, Bragg cross sections 4.8% different on average.
- **uij added** for the three sites (shapes from phonondb, mp-2652).
- **Upper limit of the phase** 2620K (C to H transition) instead of 2700K.
- Header rewritten in the current style (title, authors and DOIs,
  compatible entries).
- VDOS curves unchanged (digitised from Bose et al. 2011), although
  phonondb differs (Y 9% softer): a decision for the maintainer.
- The file name has an underscore in "Yttrium_Oxide" (already in
  FILE_NAMES.md). It is kept.

## Review of the existing file

The file cites COD 7205917 (W. B. Park et al., J. Mater. Chem. 21 (2011)
5780, doi:10.1039/c0jm03538f, a phosphor study), a=10.6431 Aa at 298K.
This is an outlier among the Y2O3 structures:

| Entry | T | a [Aa] | Y(8b)-O | Y(24d)-O | Bragg, mean abs. difference |
| --- | --- | --- | --- | --- | --- |
| COD 1513300 (Ferreira et al. 2006), new file | 295K | 10.604 | 2.2866 | 2.2425, 2.2733, 2.3279 | |
| COD 1009013 (Baldinozzi et al. 1998) | | 10.6056 | 2.2837 | 2.2447, 2.2721, 2.3333 | 0.20% |
| mp-2652 (DFT) | | 10.6078 | 2.2841 | 2.2471, 2.2697, 2.3347 | 0.28% |
| COD 7205917 (Park et al. 2011), old file | 298K | 10.6431 | 2.3701 | 2.1628, 2.2556, 2.4083 | 4.78% |

Maslen et al. (1996, abstract) give 10.5981(7) Aa at 293K, and the
Y2-xLnxO3 series of COD extrapolate to 10.606 (Dy, Antic et al. 1993) and
10.6046 (Tm, Blanusa et al. 2000) at x=0. Ferreira et al. (who used Y2O3
to characterise a beamline) give positions with small uncertainties; the
entry has an overall displacement "Uovl" of 0.00058 Aa^2, which is not a
physical value and is not used. COD gives the year 2005 instead of 2006
(UPSTREAM_ERRORS.md).

Phase range: the C to H transition of Y2O3 is at 2347(10) C (2620K), the
value used by Ushakov et al. 2024 (from earlier measurements of Ushakov
and Navrotsky), and melting at 2439(12) C (2712K, Foex 1977, as cited
there). Swamy et al. 1999 give a transition near 2512(25)K and melting at
2705K. 2620K is used; the 2700K of the file is about the melting point.

The old header had no space group, no DOI, and the reference to the VDOS
without authors' initials; it is rewritten in the current style.

## Sources

- F. F. Ferreira et al., "X-ray powder diffraction beamline at D10B of
  LNLS: application to the Ba2FeReO6 double perovskite", J. Synchrotron
  Rad. 13 (2006) 46, doi:10.1107/S0909049505039208, COD 1513300.
- COD 1009013 (G. Baldinozzi, J.-F. Berar and G. Calvarin, Mater. Sci.
  Forum 278-281 (1998) 680), COD 7205917 (CC0), mp-2652 (CC BY 4.0).
- P. P. Bose et al., Phys. Rev. B 84 (2011) 094301,
  doi:10.1103/PhysRevB.84.094301: VDOS of the file (digitised by T.
  Kittelmann from Fig. 3, ab initio curve at 0 GPa).
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-2652 (cell a=10.541 Aa):
  https://mdr.nims.go.jp/datasets/424b8fc4-9b50-4d20-a5c5-2cc0c7fdd995
  The Materials Project has no phonons of mp-2652.
- S. V. Ushakov et al., Chem. Mater. 36 (2024) 4868,
  doi:10.1021/acs.chemmater.4c00783 (accepted manuscript from NSF PAR):
  transition and melting temperatures of Y2O3 used for their calibration.
- NIST-JANAF has no table of Y2O3, and Konings et al. 2014 (f-elements)
  do not cover it. No calorimetric entropy of Y2O3 was found in a source
  that could be checked (PAPERS_WANTED.md).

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

The VDOS curves of the file were digitised from the ab initio curves of
Bose et al. 2011. The current phonondb calculation differs, unlike for
the other oxides of the series (`vdos.svg`):

| | file (Bose et al.) | phonondb in NCrystal |
| --- | --- | --- |
| mean energy Y [meV] | 26.85 | 24.47 |
| mean energy O [meV] | 48.80 | 49.27 |
| msd Y at 293.15K [Aa^2] | 0.00337 | 0.00367 |
| msd O at 293.15K [Aa^2] | 0.00568 | 0.00532 |
| S(298.15K) [J/(K mol)] | 95.95 | 99.09 |

The Y partial of the file has a strong peak near 35 meV which phonondb
puts lower, and the digitised O partial differs in detail above 60 meV.
phonondb is softer for Y although its cell is 0.6% smaller than the
measured one. Without a measured entropy or VDOS at hand, the curves of
the file are kept; Bose et al. also measured the VDOS by inelastic neutron
scattering, which would decide (PAPERS_WANTED.md).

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

EXFOR (EXFOR of 2026-09-08, `ncdataprep exfor`) has no total cross
sections of the oxide: searches for the compound in target and sample
fields (`'<formula>|<formula with dash>|<name>.?OX'` with `--process ''
--emax 0`) find only element data measured on oxide powders, and the
compound targets `8-O-CMP` and `<Z>-<El>-CMP` give no hits. Such element
data have the contribution of O subtracted, so no validation plot for
ncrystal-datalib is proposed. The only Y2O3 data is a single Maxwellian-
averaged point (EXFOR 12634034). Y absorbs little (1.28 barn at 2200 m/s).

![Cross sections](results/plots/xs.svg)

Validation data for ncrystal-datalib: the phonondb VDOS curves
(`results/datalib/`).

## Open issues

- VDOS of Bose et al. (file) or of phonondb: decision for the maintainer.
  A calorimetric S(298K) or the measured VDOS of Bose et al. would settle
  it (PAPERS_WANTED.md).
