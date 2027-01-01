# Y2O3_sg206_Yttrium_Oxide

## Summary

- **Structure replaced**: Ferreira et al. 2006 (COD 1513300, synchrotron
  powder X-ray at 295K, a=10.604 Aa) instead of COD 7205917 (Park et al.
  2011, a=10.6431 Aa, Y-O distances off by up to 0.08 Aa). Volume -1.1%,
  density from 4.976 to 5.032 g/cm3, Bragg edges 0.37% shorter in
  wavelength, Bragg cross sections 4.8% different on average. The single
  crystal refinement of Maslen et al. 1996 and the neutron powder one of
  Antic et al. 1993 confirm it (Y-O distances within 0.007 Aa).
- **uij added** for the three sites (shapes from phonondb, mp-2652). The
  measured uij of Maslen et al. 1996 have the same signs and similar
  shapes.
- **Upper limit of the phase** 2620K (C to H transition) instead of 2700K.
- Header rewritten in the style of `docs/ncmat_style.md` (title,
  authors and DOIs, compatible entries).
- VDOS curves unchanged (digitised from Bose et al. 2011), although
  phonondb differs (Y 9% softer): a decision for the maintainer. The
  calorimetry of Goldstein et al. 1959 favours phonondb (entropy at 298K
  within 0.03%, file 3.2% low; heat capacity of the file 1.4 to 10% low
  from 60 to 120K), but phonondb exceeds the measured Cp by 1 to 3.3%
  from 76 to 160K. The measured Ueq at 293K (Maslen et al. 1996) favour
  the file for Y (file +19%, phonondb +30%) and phonondb for O (+18%
  against +10%). The neutron-weighted DOS measured by Bose et al. at 300K
  (digitised from their Fig. 2) favours phonondb as weak evidence (rms
  difference 0.0032 against 0.0039 1/meV, no Y peak near 38 meV), and
  puts the O bands 2 to 5 meV above both.
- The file name has an underscore in "Yttrium_Oxide" (already in
  FILE_NAMES.md). It is kept.

## Review of the existing file

The file cites COD 7205917 (W. B. Park et al., J. Mater. Chem. 21 (2011)
5780, doi:10.1039/c0jm03538f, a phosphor study), a=10.6431 Aa at 298K.
This is an outlier among the Y2O3 structures:

| Entry | T | a [Aa] | Y(8b)-O | Y(24d)-O | Bragg, mean abs. difference |
| --- | --- | --- | --- | --- | --- |
| COD 1513300 (Ferreira et al. 2006), proposed | 295K | 10.604 | 2.2866 | 2.2425, 2.2733, 2.3279 | |
| COD 1009013 (Baldinozzi et al. 1998) | | 10.6056 | 2.2837 | 2.2447, 2.2721, 2.3333 | 0.20% |
| mp-2652 (DFT) | | 10.6078 | 2.2841 | 2.2471, 2.2697, 2.3347 | 0.28% |
| COD 7205917 (Park et al. 2011), NCrystal 4.4.6 | 298K | 10.6431 | 2.3701 | 2.1628, 2.2556, 2.4083 | 4.78% |

Maslen et al. (1996, abstract) give 10.5981(7) Aa at 293K (0.06% below
the file), Antic et al. (1993, Table I, neutron powder) 10.6056(4) Aa,
and the Tm series of COD extrapolates to 10.6046 (Blanusa et al. 2000) at
x=0. Their positions agree with the file: Y2 x -0.03236(3) (Maslen,
single crystal) and -0.0323(1) (Antic) against -0.03235, O within 0.008
Aa, Y-O distances (Maslen, Table 3: 8b 2.282(2), 24d 2.242(2),
2.270(2), 2.333(2) Aa) within 0.006 Aa. Ferreira et al. are kept. Bose et al.
(2011, Table I) quote an "experimental" Y2 x of -0.0290, far from all
refinements (UPSTREAM_ERRORS.md). Ferreira et al. (who used Y2O3
to characterise a beamline) give positions with small uncertainties, but the
entry has an overall displacement "Uovl" of 0.00058 Aa^2, which is not a
physical value and is not used. COD gives the year 2005 instead of 2006
(UPSTREAM_ERRORS.md).

Phase range: the C to H transition of Y2O3 is at 2347(10) C (2620K), the
value used by Ushakov et al. 2024 (from earlier measurements of Ushakov
and Navrotsky), and melting at 2439(12) C (2712K, Foex 1977, as cited
there). Swamy et al. 1999 give a transition near 2512(25)K and melting at
2705K. 2620K is used. The 2700K of the file is about the melting point.

The header of NCrystal 4.4.6 had no space group, no DOI, and the reference to the VDOS
without authors' initials. It is rewritten in the style of
`docs/ncmat_style.md`.

## Sources

- F. F. Ferreira et al., "X-ray powder diffraction beamline at D10B of
  LNLS: application to the Ba2FeReO6 double perovskite", J. Synchrotron
  Rad. 13 (2006) 46, doi:10.1107/S0909049505039208, COD 1513300.
- COD 1009013 (G. Baldinozzi, J.-F. Berar and G. Calvarin, Mater. Sci.
  Forum 278-281 (1998) 680, https://doi.org/10.4028/www.scientific.net/MSF.278-281.680), COD 7205917 (CC0), mp-2652 (CC BY 4.0).
- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, doi:10.1107/S0108768195013371: cell, positions and uij at 293K
  (single crystal, synchrotron X-ray, Table 2, uij typed into
  `scripts/plots.py`), distances (Table 3). Not in COD.
- B. Antic, P. Onnerud, D. Rodic and R. Tellgren, Powder Diffr. 8 (1993)
  216, doi:10.1017/S0885715600019394: cell and positions of Y2O3 from
  neutron powder data (Tables I, II).
- P. P. Bose et al., Phys. Rev. B 84 (2011) 094301,
  doi:10.1103/PhysRevB.84.094301: VDOS of the file (digitised by T.
  Kittelmann from Fig. 3, ab initio curve at 0 GPa), and the
  neutron-weighted DOS measured at 300K (IN4, multiphonon part
  subtracted, Fig. 2, p. 5), digitised by a script from the vector
  drawing (two independent readings within 0.024% of the peak), in
  `input/bose2011_fig2.csv`. Their weights, Y 0.086 and O 0.265 barn/amu
  (p. 2), give O 82% of the signal with the 3:2 ratio of O to Y, not the
  75% of the text (which is 0.265/(0.265+0.086), per atom).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-2652 (cell a=10.541 Aa):
  https://mdr.nims.go.jp/datasets/424b8fc4-9b50-4d20-a5c5-2cc0c7fdd995
  The Materials Project has no phonons of mp-2652.
- S. V. Ushakov et al., Chem. Mater. 36 (2024) 4868,
  doi:10.1021/acs.chemmater.4c00783 (accepted manuscript from NSF PAR):
  transition and melting temperatures of Y2O3 used for their calibration.
- H. W. Goldstein, E. F. Neilson, P. N. Walsh and D. White, J. Phys.
  Chem. 63 (1959) 1445, https://doi.org/10.1021/j150579a028: Cp of cubic
  Y2O3 by adiabatic calorimetry from 16 to 298 K (Table I, 58 points),
  smoothed Cp and the entropy from it (Table II), S(298.16 K) = 23.693(70)
  cal/(K mol) = 99.13(29) J/(K mol), with 0.112 cal/(K mol) from a Debye
  extrapolation below 16 K. No uncertainty of Cp is stated. In
  `input/goldstein1959_table1.csv` and `input/goldstein1959_table2.csv`
  (two independent transcriptions, rows checked against the page).
- NIST-JANAF has no table of Y2O3 (nor of any Y compound), and Konings
  et al. 2014 (f-elements) do not cover it. Bose et al. compare with a
  JANAF curve above 300K, of the 1985 edition. The NBS tables (Wagman et
  al. 1982, J. Phys. Chem. Ref. Data 11 Suppl. 2, Table 61, free at
  srd.nist.gov) give S(298.15K) 99.08 and Cp 102.51 J/(K mol), H-H0 16.665
  kJ/mol, without their source: S of the file 95.95 (-3.2%), of phonondb
  99.10.

## Structure

### The C-type sesquioxides as a series

Dy2O3, Ho2O3, Tm2O3, Lu2O3 and Y2O3 (bixbyite structure, Ia-3: Ln on 8b
at (1/4,1/4,1/4) and on 24d at (x,0,1/4), O on 48e) were reviewed
together, with one method: measured room temperature cell, positions of a
good refinement or else those of the Materials Project (DFT) scaled to
that cell, uij shapes from phonondb, and VDOS kept where phonondb agrees.
Distances from `scripts/plots.py` (Aa):

| Oxide (new files) | a | source of a / positions | Ln(8b)-O | Ln(24d)-O | mean Ln(24d)-O |
| --- | --- | --- | --- | --- | --- |
| Dy2O3 | 10.6706 | Maslen et al. 1996, 293K | 2.2979 | 2.2536, 2.2885, 2.3496 | 2.2972 |
| Ho2O3 | 10.6050 | Maslen et al. 1996, 293K (COD 2101512) | 2.2833 | 2.2439, 2.2694, 2.3374 | 2.2836 |
| Y2O3 | 10.604 | Ferreira et al. 2006, 295K (COD 1513300) | 2.2866 | 2.2425, 2.2733, 2.3279 | 2.2812 |
| Tm2O3 | 10.4908 | Blanusa et al. 2000 (COD 1520870) / mp-1767 | 2.2603 | 2.2229, 2.2412, 2.3134 | 2.2592 |
| Lu2O3 | 10.393 | Zeler et al. 2014, 298K / mp-1427 | 2.2393 | 2.2007, 2.2221, 2.2931 | 2.2387 |

Checks of the method and the series:

- a and the mean Ln-O distance fall smoothly from Dy to Lu (lanthanide
  contraction: 0.066, 0.057 and 0.049 Aa in a per step in atomic number),
  and Y2O3 sits on Ho2O3, as Y3+ and Ho3+ have nearly the same size.
- In the precise refinements, Ln(8b)-O equals the mean Ln(24d)-O within
  0.005 Aa (Dy 2.2979/2.2972, Ho 2.2833/2.2836, Y 2.2866/2.2812, Lu from
  Zeler et al. 2.2392/2.2392). Rejected structures break this: COD 1539592
  (Dy, the old file) 2.2504/2.2985, COD 1520870 (Tm, the old file)
  2.2298/2.2679, COD 7205917 (Y, the old file) 2.3701/2.2755.
- Positions of the Materials Project scaled to the measured cell
  reproduce the refined distances of Ho2O3, Y2O3 and of Lu2O3 (Zeler et
  al.: 8b 2.2392, 24d 2.1954, 2.2277, 2.2945) within 0.006 Aa, and those of
  Dy2O3 (Maslen et al. 1996) within 0.012 Aa.
- uij from phonondb have the same shapes for all five (anisotropy, as in
  `matutils.anisotropy`: 8b 0.39-0.42, 24d 0.096-0.108, O 0.31-0.32, all
  above the threshold of 0.05), and their orientation is checked with
  independent structure factors (below).
- Maslen et al. 1996 (Acta Cryst. B 52, 414, Table 2) refined anisotropic
  uij of Y2O3, Dy2O3 and Ho2O3 at 293K (synchrotron X-ray, single
  crystals). All their off-diagonal terms have the signs of phonondb, and
  8b is elongated along [111] in both, more so in the measurement (U12/U11
  0.17-0.21 against 0.13-0.14). Used instead of those of phonondb, they
  change Bragg cross sections by 0.02-0.04% on average.
- Their Ueq (8b and 24d weighted 1:3) are below the msd of the files at
  293K for the cations: Y 0.00282, Dy 0.00315, Ho 0.00322 Aa^2, the files
  19%, 22% and 13% above, phonondb 30%, 12% and 8% above. For O (0.00483,
  0.00510, 0.00543 Aa^2) the files are +18%, +4% and -5%, phonondb +10%, +2%
  and -6%. These X-ray Ueq come from a refinement with a goodness of fit of
  7.5-9.2 and small, strongly absorbing crystals, so they may well be low
  for the cations.
- The phonondb calculations (PBEsol, no Born charges) have cells 1.2-1.6%
  below the measured ones (Y2O3 0.6%). Their mean phonon energies of Ln
  (18.1-18.3 meV) and O (50-53 meV) are within 2% of the VDOS curves of
  the Dy, Ho, Lu and Tm files (from the 2018 version of phonondb). Their
  msd at 293K are lower: 7-13% (Ln) and 3-5% (O) as given by phonopy,
  4-10% (Ln) with the phonondb curves in NCrystal (`output/`), mostly from
  the low-energy part. The heat capacity of Lu2O3 (no crystal-field levels,
  Justice et al. 1969) favours the curves of the files: Cv within 2.1% of
  the measured Cp from 25 to 350K (-4.7% at 20K), phonondb -19% at 20K and
  -6.5% at 30K, and S(298.15K) 109.68 J/(K mol) from the file, 108.23 from
  phonondb, 109.96 measured. So do the lattice parts of Cp that Justice et
  al. derive for Dy2O3 and Tm2O3 (and Ho2O3 between Dy2O3 and Er2O3):
  files -8 to -4% at 25K and within 2.4% from 50 to 350K, phonondb 13-14%
  low at 25K.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves of the file were digitised from the ab initio curves of
Bose et al. 2011. The phonondb calculation (retrieved 2026-12-13)
differs, unlike for the other oxides of the series (`vdos.svg`):

| | file (Bose et al.) | phonondb in NCrystal |
| --- | --- | --- |
| mean energy Y [meV] | 26.85 | 24.47 |
| mean energy O [meV] | 48.80 | 49.27 |
| msd Y at 293.15K [Aa^2] | 0.00337 | 0.00367 |
| msd O at 293.15K [Aa^2] | 0.00568 | 0.00532 |
| S(298.15K) [J/(K mol)] | 95.95 | 99.10 |

The Y partial of the file has a strong peak near 35 meV which phonondb
puts lower, and the digitised O partial differs in detail above 60 meV.
phonondb is softer for Y although its cell is 0.6% smaller than the
measured one.

Maslen et al. measured Ueq of 0.00282 (Y, 8b and 24d weighted 1:3) and
0.00483 Aa^2 (O) at 293K (`msd.svg`): the file is 19% and 18% above,
phonondb 30% and 10%. So Y favours the file, O phonondb, and both
candidates are well above the measurement (as for Dy2O3 and Ho2O3 of the
same study, where the heat capacity favours the curves of the files).
Antic et al. give one B=0.19(1) Aa^2 for all atoms (U=0.0024 Aa^2,
neutron powder), half the mean msd of either candidate (0.0048, 0.0047).
Fig. 8 of Bose et al. has no heat capacity below 300K. The curves of the
file are kept: the decision is the maintainer's.

### Neutron-weighted DOS

Bose et al. measured the neutron-weighted DOS at 300K (IN4, all angles up
to 120 deg summed, multiphonon part subtracted), shown only in their Fig.
2 (no table or supplement), so it was digitised (see Sources). The
candidates are weighted as there (0.4 x 0.086 g_Y + 0.6 x 0.265 g_O),
broadened by a Gaussian of FWHM 10% of E (as the authors broaden their
calculated curves, caption of Fig. 2) and scaled to the area of the
measured points (1.004 from 0 to 90 meV):

![Neutron-weighted DOS](results/plots/gdos.svg)

| Y2O3, g(n), 300K | measured | file (Bose et al. ab initio) | phonondb |
| --- | --- | --- | --- |
| peaks [meV] | 17.7, 21.1, 46.6, 58.6, 73.4 | 18.0, 37.8, 44.5, 55.0, 68.7 | 16.1, 44.5, 55.9, 69.8 |
| area 0 to 30 meV (mostly Y) | 0.182 | 0.160 | 0.175 |
| area 33 to 41 meV | 0.120 | 0.207 | 0.168 |
| area 30 to 50 meV | 0.354 | 0.486 | 0.462 |
| area 50 to 80 meV | 0.417 | 0.337 | 0.345 |
| mean energy 0 to 80 meV | 46.8 | 44.8 | 44.8 |
| rms difference 0 to 80 meV [1/meV] | | 0.0039 (15% of the peak) | 0.0032 (13%) |

Both candidates put the three O bands 2 to 5 meV (5 to 7%) below the
measured ones, although the measurement is at 300K (thermal expansion
and anharmonicity soften the phonons), and too much of the spectrum in
the lower O band. The strong Y peak of the file near 38 meV is not seen:
the measured area from 33 to 41 meV is 0.120, the file has 0.207, phonondb
0.168. Below 30 meV phonondb is within 4% of the measured area, the file
12% low. This favours phonondb, in line with the calorimetry. Y and O
scatter mostly coherently and the spectrum is an average over a limited
range of Q (incident 14.2 meV, energy gain), so this is weak evidence
only. The measured points above
80 meV (about 0.003 1/meV, 3% of the area) are a tail: Bose et al. see
no modes there.

### Heat capacity

Goldstein et al. 1959 measured Cp from 16 to 298 K (`thermo.svg`). Cv/Cp
- 1 of the harmonic curves against the measured points (Table I), and S/S
- 1 against their entropy (Table II):

| | file (Bose et al.) | phonondb |
| --- | --- | --- |
| Cv/Cp-1, 16 to 26 K | -78 to -36% | -81 to -28% |
| 31 to 41 K | -24 to -19% | -11 to -7% |
| 44 to 56 K | -17 to -11% | -3.5 to +2.4% |
| 66 to 119 K | -10 to -1.4% | +0.2 to +3.3% |
| 125 to 200 K | -1.0 to +0.2% | +0.2 to +2.8% |
| 207 to 298 K | -2.3 to 0.0% | -1.9 to +0.9% |
| S/S-1, 50 K | -31.5% | -22.0% |
| 100 K | -12.9% | -4.1% |
| 200 K | -4.7% | -0.1% |
| 298.16 K | -3.2% | 0.0% |
| S(298.16 K) [J/(K mol)] | 95.96 | 99.10 |

The measured S(298.16 K), 99.13(29) J/(K mol), is 11 standard deviations
above the file and agrees with phonondb (and with the 99.08 of the NBS
tables). Below 30 K the measured Cp flattens (0.345 cal/(K mol) at 16 K,
0.801 at 30.9 K), far above a T^3 law: an excess no phonon spectrum gives
(impurities of Gd, Dy and Ho oxides below 0.04% in all, or the
calorimetry), which also lowers the entropy ratios below 100 K. From 44
K phonondb is within 3.5% of the measurement, but from 76 to 160 K its
harmonic Cv is 1 to 3.3% above Cp, which a harmonic Cv should not be
(the paper states no uncertainty of Cp, and Cp - Cv is not known here).
The file is at or below Cp everywhere, by 10% at 66 K and 2.6% at 100 K. So
no candidate agrees within the measurement, phonondb is much closer, and
the Ueq of Y (above) is the only measurement that favours the file.

![Heat capacity and entropy](results/plots/thermo.svg)

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The uij of the three sites are the shapes of the displacements at 293K
from phonondb (phonopy, `scripts/phonons.py`, 4 significant digits), as
for MgF2: only their shapes are used, the magnitudes follow from the VDOS
curves. phonondb has another origin and hand than the setting of the file.
`phonons.match_setting` finds the axis permutation with signs and the
shift that map the sites onto the phonopy cell, and `phonons.analyse`
rotates the displacements back. `check_uij` in `scripts/plots.py`
recomputes all structure factors (d>0.8 Aa) from the listed sites and uij
with the operations of Ia-3 from spglib: they agree with NCrystal to
1.3e-13 (2132 reflections), while with the off-diagonal uij of O negated
the largest relative deviation is 0.24. The uij change Bragg cross
sections by only 0.05% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic. The measured uij of Maslen et al. (Table 2) have
the same signs, 8b more elongated along [111] (U12/U11 0.18, phonondb
0.13), 24d isotropic in the diagonal (U23/U11 -0.10, phonondb -0.05). With
them instead, Bragg cross sections change by 0.02% on average.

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

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the entropy against S(298.15K)=99.08
J/(K mol) of the NBS tables (Wagman et al. 1982, Table 61, an evaluation
without sources, shown as calculated: file 95.95, phonondb 99.10) and the
calorimetric entropy of Goldstein et al. 1959 (Table II), of the heat
capacity measured by Goldstein et al. (Table I), of the
msd (Ueq) of Y and O and of the uij of the three sites against Maslen et
al. 1996 (293K, without uncertainties), and of the phonon spectra (with the comparison of the neutron-weighted
DOS of Bose et al. in its comment, as the plot can not show
neutron-weighted spectra of compounds), with the
phonondb variant (`output/Y2O3_sg206_Yttrium_Oxide_phonondb.ncmat`) as an
extra data file, and the summary of `results/summary.md`.

## Open issues

- VDOS of Bose et al. (file) or of phonondb: decision for the maintainer.
  The calorimetry of Goldstein et al. 1959 favours phonondb (entropy at
  298K, heat capacity from 44K), which however exceeds the measured Cp by
  up to 3.3% from 76 to 160K. The measured Ueq of Maslen et al. do not
  decide (Y favours the file, O phonondb).
  The neutron-weighted DOS of Bose et al. (Fig. 2, digitised) favours
  phonondb as weak evidence (coherent scatterers), and shows both
  candidates 2 to 5 meV low in the O bands.
- uij shapes from phonondb (used, as for the whole series) or the
  measured ones of Maslen et al. 1996 (Bragg cross sections 0.02% apart).
