# SrH2_sg62_StrontiumHydride

## Summary

- No error in the data of the file that a quick fix would correct:
  `results/` holds the file of NCrystal 4.4.6 as it is.
- **New file proposed** (`output/SrH2_sg62_StrontiumHydride.ncmat`, the
  data file of the validation page): the neutron structure of SrD2 of
  Verbraeken et al. 2009 (COD 7200688, D->H), and VDOS curves and uij from
  the force constants and Born charges of mp-23714 in the Materials
  Project (pheasy).
  - The H positions of NCrystal 4.4.6 come from single crystal X-ray
    diffraction (Sichla and Jacobs 1996), known to about 0.06Aa, and lie
    0.111 and 0.165Aa from the neutron ones. The Materials Project
    structure agrees with the neutron positions within 0.01Aa. Bragg cross
    sections change by 2.7% (mean of the difference, 0.5 to 7Aa).
  - The spectrum of H measured on TOSCA at 16K (Colognesi et al. 2007) has
    its main peaks at 72.2, 86.4, 106.5, 116.8 and 125.6meV. Spectra
    calculated for TOSCA have them within 2.0meV with the Materials
    Project, 1.0 to 3.8meV higher with phonondb, +0.4 to +3.4meV off with
    NCrystal 4.4.6 (same phonondb force constants processed by OCLIMAX).
  - msd of Sr at 293K: NCrystal 4.4.6 0.01064, proposed 0.00975, phonondb
    0.00928Aa^2, measured in SrD2 by single crystal X-ray 0.00888(4)Aa^2.
  - All three sites are anisotropic (anisotropy 0.17 to 0.21).
  - Both H sites share one msd (one VDOS curve of H), while the same force
    constants give them Ueq 0.0249 and 0.0321Aa^2 at 293K and the neutron
    refinement of SrD2 a ratio of 1.37: in the file the msd of H1 is 14%
    larger and that of H2 11% smaller than calculated. NCrystal can give
    the two sites separate curves (offered in `open.json`).
- Alternative: the same structure with the VDOS curves and uij of phonondb
  (`output/SrH2_sg62_StrontiumHydride_phonondb.ncmat`, an extra data file
  of the page): closer for the msd of Sr, further for the H spectrum.
- Header-only variant (`output/SrH2_sg62_StrontiumHydride_header.ncmat`):
  the data lines of NCrystal 4.4.6 with the phase range 0 to 1128K (was
  1300K), the journal of Sichla and Jacobs, the new address of phonondb,
  the authors of the OCLIMAX publication and the title corrected.
- No total cross section, heat capacity or entropy of SrH2 or SrD2 has been
  measured, as far as the searches found.

## Review of the existing file

The file of NCrystal 4.4.6 has the structure of COD 4030810, T. Sichla and
H. Jacobs, "Single crystal X-ray structure determinations on calcium and
strontium deuteride, CaD2 and SrD2", Eur. J. Solid State Inorg. Chem. 33,
453-461 (1996) (no DOI), with D->H, and VDOS curves of H and Sr made by K.
Ramic (ESS) from the phonondb force constants of mp-23714 with Phonopy and
OCLIMAX. Cell (6.361, 3.857, 7.303Aa), space group and positions agree
with the COD entry (the Sr site .2393 3/4 .3895 and the H site .13 1/4 .58
are other positions of the orbits of the CIF, whose listed ones are Sr
.2607 .25 .8895 and D1 .63 .25 .92, in a setting moved by (1/2, 1/2, 0)
from the standard one). Density 3.3228 g/cm3. Isotropic displacements.
One VDOS curve for both H sites.

Data:

1. The H positions are from X-ray diffraction, which sees H poorly: COD
   4030810 gives them to 0.01 in x and z (0.06Aa) and Biso of D fixed at
   2Aa^2. Neutron powder diffraction of SrD2 (Verbraeken et al. 2009, COD
   7200688) puts the two H sites 0.111 and 0.165Aa away. Colognesi et
   al. 2007 already called the X-ray x of H(2) (0.05(1)) dubious against
   their GGA value 0.026: the neutron value is 0.0258. This is a better
   structure, not an error a quick fix would correct.
2. The VDOS of Sr has too much weight at low energies after the OCLIMAX
   processing: 16.9% below 10meV against 11.9% in phonondb mp-23714
   (Phonopy), and msd of Sr at 293K 0.01065Aa^2, 20% above the 0.00888(4)
   measured by Sichla and Jacobs. The curve of H agrees with phonondb
   (msd 7% larger) and its bands with the TOSCA spectrum, its peaks
   moved by +0.4 to +3.4meV.

Header:

1. Phase range 0 to 1300K. Peterson and Colburn, J. Phys. Chem. 70, 468
   (1966), https://doi.org/10.1021/j100874a023, find an allotropic
   transformation of SrH2 at 855C (1128K) by thermal analysis, below its
   peritectic at 880C. So 0 to 1128K.
2. The structure reference has no journal (see above) and a double space
   in its title. "converted with ncrystal_onlinedb2ncmat" is history.
3. The phonondb address http://phonondb.mtl.kyoto-u.ac.jp/ph20180417/d023/mp-23714.html
   no longer answers. The entry is at
   https://mdr.nims.go.jp/datasets/97808b94-52f3-47fa-9209-8ce6cffe4377.
4. The OCLIMAX reference lists Kolesnikov as an author: J. Chem. Theory
   Comput. 16, 5212 (2020) is by Y. Q. Cheng and A. J. Ramirez-Cuesta
   alone (Crossref). That line has 81 characters.
5. Title "Strontium Hydride" (already in
   `ncrystal/patches/080600-stdlib-titles.patch`).

## Sources

`scripts/fetch.py` gets: the file of NCrystal 4.4.6, COD 4030810 (Sichla
and Jacobs 1996, SrD2, single crystal X-ray, 293K), COD 7200688
(Verbraeken et al. 2009, SrD2, neutron powder on D1A, 298K), the Materials
Project entry mp-23714 (structure, its pheasy force constants and its
Born charges, applied by `phonons.load_mp`),
phonondb mp-23714 (PBEsol, with Born charges, A. Togo and I. Tanaka, Scr.
Mater. 108 (2015) 1-5, https://doi.org/10.1016/j.scriptamat.2015.07.021),
and Fig. 3(b) of Colognesi
et al. 2007 from its open copy in the CONICET repository
(https://hdl.handle.net/11336/102102), traced by a script (a connectivity
tracer on the raster image, axes calibrated on the tick marks: the
publication has no table of the spectrum), and writes the tables of Brese
et al. 1990 and Ting et al. 2010 used, transcribed as printed.
`input/provenance.json` lists them with their terms.

The spectrum is traced by a tracer of its own in `scripts/fetch.py`
rather than by `fetch.digitised`: the tracer of `ncdataprep.digitise`
skips dark runs taller than 30 pixels and jumps of more than 14 pixels,
and on this figure it loses the curve in 266 of its 441 pixel columns,
all but two of them from 68.5meV on, where the first H band rises
steeply and error bars join the curve. The tracer of `fetch.py` merges
runs closer than 4 pixels and takes the middle of each run, so it
follows these flanks.

Publications used:

- M. C. Verbraeken, E. Suard, J. T. S. Irvine, "Structural and electrical
  properties of calcium and strontium hydrides", J. Mater. Chem. 19, 2766
  (2009), https://doi.org/10.1039/b820173k: SrD2 neutron powder, 298K. The
  publication gives Biso only (Sr 0.45, D1 1.14, D2 1.51Aa^2), the COD
  entry anisotropic Uij, and D occupancies 0.965(8) and 0.937(7).
- T. Sichla, H. Jacobs 1996 (above): Sr Uij in SrD2 at 293K.
- D. Colognesi, G. Barrera, A. J. Ramirez-Cuesta, M. Zoppi, "Hydrogen
  self-dynamics in orthorhombic alkaline earth hydrides through incoherent
  inelastic neutron scattering", J. Alloys Compd. 427, 18 (2007),
  https://doi.org/10.1016/j.jallcom.2006.03.031: TOSCA-II at 16K, 6.06g of
  SrH2 (99.5%), bands 67-95 and 101-136meV, ABINIT (GGA) spectra which
  they had to move up by 3.05meV.
- A. J. Maeland, J. Chem. Phys. 52, 3952 (1970),
  https://doi.org/10.1063/1.1673594: cold neutron time-of-flight spectra
  of SrH2 at room temperature, peaks at 70.7, 90.6 and 109meV (resolution
  10 to 20%, too coarse to judge the curves).
- D. T. Peterson, R. P. Colburn 1966 (above): phase range.
- N. E. Brese, M. O'Keeffe, R. B. Von Dreele, J. Solid State Chem. 88, 571
  (1990), https://doi.org/10.1016/0022-4596(90)90255-V: SrD2 by
  time-of-flight neutron powder diffraction (HIPD, LANSCE) of a mixture
  with SrND, at room temperature (no value stated): cell, positions and
  Uij (Table II, p. 573, in `input/`). Its Sr U22 is printed 0.0033(7)
  Aa^2, a seventh of U11 (0.024(1)) and U33 (0.019(1)), with an error 7
  times theirs: probably a misprint, not usable. Its Sr-D(2) distance is
  printed 2.806 Aa in the text and 2.860(4) Aa in the list of distances
  (p. 575): Table II gives 2.805 Aa, so 2.860 is a misprint.
- V. P. Ting, P. F. Henry, H. Kohlmann, C. C. Wilson and M. T. Weller,
  "Structural isotope effects in metal hydrides and deuterides", Phys.
  Chem. Chem. Phys. 12, 2083 (2010), https://doi.org/10.1039/b914135a:
  neutron powder diffraction of SrH2 and SrD2 from 2 to 500K (isotropic
  displacements). Cells and positions at 2K in Table 1 (p. 2085, in
  `input/`), the temperature dependence only in figures and in the
  supporting information (not held). Used for the isotope effect (see
  Structure). The volume of SrD2 is printed 178.373(7)Aa^3, while its a,
  b and c give 178.361Aa^3.

Searched without result: EXFOR (2026-09-08 copy) for SrH2, SrD2 and any
Sr or H compound of hydrogen with strontium (only element Sr data: Koester
et al., 21842021, 6.43(2)b at 1.26eV and 6.54(6)b at 5.19eV, above the
NCrystal free cross section of Sr there because of the 87Sr resonance near
3.5eV, Carter et al. 1955, 11897002, which NCrystal does not model), heat
capacity or entropy of SrH2 (no NIST-JANAF table, nothing in the NIST
WebBook, the Landolt-Boernstein table of SrH2 is an evaluation), phonon
dispersion (none measured). Raman spectra of SrH2 exist (J. S. Smith,
thesis, University of Ottawa 2009, open) but only as figures, and are not
used.

## Structure

| Source | a, b, c [Aa] | V [Aa^3] | H1 (4 Sr) | H2 (5 Sr) |
|---|---|---|---|---|
| COD 7200688 (proposed, neutron, 298K) | 6.3673, 3.86291, 7.30892 | 179.77 | .3542 1/4 .4265 | .9742 1/4 .678 |
| COD 4030810 (NCrystal 4.4.6, X-ray, 293K) | 6.361, 3.857, 7.303 | 179.18 | 0.111Aa off | 0.165Aa off |
| mp-23714 structure (DFT) | 6.3486, 3.8532, 7.3027 | 178.64 | 0.006Aa off | 0.010Aa off |
| Ting et al. 2010, SrH2, neutron, 2K | 6.3713, 3.8619, 7.3194 | 180.096 | 0.005Aa off | 0.016Aa off |
| Ting et al. 2010, SrD2, neutron, 2K | 6.3508, 3.8487, 7.2972 | 178.361 (printed 178.373) | 0.009Aa off | 0.009Aa off |
| Brese et al. 1990, SrD2, neutron, room temperature | 6.3706, 3.8717, 7.3021 | 180.11 | 0.021Aa off | 0.045Aa off |
| mp-23714 force constants (pheasy) | 6.2505, 3.8140, 7.2045 | 171.75 | | |
| phonondb mp-23714 (PBEsol) | 6.1986, 3.7942, 7.1689 | 168.60 | | |

Distances of sites after mapping to the proposed positions, each in its
own cell (`scripts/plots.py`, from the tables in `input/`). Sr within
0.009Aa in all but Brese et al., whose Sr x, 0.2438(6), is 0.025Aa from
the others, 6 of its standard deviations. The neutron D occupancies
(0.965(8), 0.937(7), 4 and 9 standard deviations below 1) give SrD1.90,
as Verbraeken et al. state (p. 2767): their sample is understoichiometric.
The data file is for stoichiometric SrH2, so both sites are taken as full:
Peterson and Colburn (1966, pp. 470-471) find the hydride phase almost
exactly SrH2 in equilibrium with Sr below 500C. With the refined
occupancies Bragg cross sections change by 0.6% (density 3.3081 against
3.3117 g/cm3). The proposed file has density
3.3117 g/cm3 (NCrystal 4.4.6 3.3228). Sr-H distances 2.420-2.824Aa (mean
2.5978), NCrystal 4.4.6 2.360-2.795Aa (mean 2.5917).

Isotope effect (Ting et al. 2010, Table 1, p. 2085): at 2K the cell of
SrH2 is 0.32, 0.34 and 0.30% longer in a, b and c than that of SrD2,
0.97% in volume, and the H positions of SrH2 agree with the proposed D
positions within 0.016Aa (the x of H2, 0.0235(5) against 0.0270(2) for
D2 in their setting, a shift of 0.022Aa, is the one significant
difference, p. 2086). They quote 1.2% in volume at room temperature from
their refs. 19 and 25 (p. 2086): E. Zintl and A. Harder, "Konstitution
der Erdalkalihydride", Z. Elektrochem. 41 (1935) 33,
https://doi.org/10.1002/bbpc.19350410110, and Brese et al. 1990 (SrD2),
and find that the volumes of SrH2 and SrD2 converge on heating (Fig. 3, a
figure only, their cells in the supporting information). Zintl and
Harder is not held and has no free copy (closed at the publisher,
OpenAlex lists no repository copy), so whether it tabulates a room
temperature cell of SrH2, and in which units, is not checked. So the proposed cell, that of SrD2, is likely
about 1% too small in volume for SrH2 at room temperature: density and
cross sections per volume about 1% too high, Bragg edges about 0.3% too
short. It is kept (a measured cell, no construct), and stated for the
maintainer in `open.json`.

![Structures compared](results/plots/structures.svg)

Bragg cross sections at 293K (all with the proposed VDOS curves except
NCrystal 4.4.6): mean difference to the proposed file 2.68% for NCrystal
4.4.6, 2.18% for COD 4030810 alone (so the positions, not the VDOS, make
most of it), 0.88% for the mp-23714 structure.

## Dynamics

`scripts/phonons.py` runs Phonopy (1 core, no DFT) on the force constants
and Born charges of the Materials Project (pheasy) and of phonondb
(PBEsol, Born charges), on a 13x21x11 mesh for uij and 39x65x35 for the
VDOS, with masses of H and of D. Neither has imaginary modes. Zone-centre
optical energies (meV), Sr modes 9.9 to 19.2 (MP) and 10.2 to 21.7
(phonondb), H modes 65.6 to 130.8 (MP) and 71.1 to 134.0 (phonondb)
without the LO modes, which reach 137.3 (MP) and 139.7meV (phonondb)
along c.

The settings of the force constants are matched to the file by
`phonons.match_setting`. For mp-23714 the cell of the force constants has
a along y, b along x and c along -z, and the match flips a. The uij are
computed in the cell of the force constants times that rotation
(scripts/phonons.py passes it to `phonons.analyse` as the cell of the
sites). U13 of all sites has the same sign for MP and phonondb. Measured in
SrD2: Sr negative in Sichla and Jacobs (-0.0006(1)) and Brese et al.
(-0.004(1)), as calculated, positive in Verbraeken et al. (+0.0012(6)),
D1 positive in Verbraeken et al. (+0.0006(8)), as calculated, negative in
Brese et al. (-0.005(1)), D2 negative in both, as calculated.

Mean energies and msd at 293.15K from the data files:

| | H mean E [meV] | Sr mean E [meV] | msd H [Aa^2] | msd Sr [Aa^2] | H band top [meV] |
|---|---|---|---|---|---|
| NCrystal 4.4.6 | 99.86 | 14.45 | 0.02967 | 0.01065 | 140.2 |
| proposed (MP) | 97.89 | 14.81 | 0.02890 | 0.00976 | 136.5 |
| phonondb | 100.42 | 15.16 | 0.02780 | 0.00928 | 139.0 |

The measured spectrum ends at 136meV (Colognesi et al. 2007).

![VDOS](results/plots/vdos.svg)

The spectrum of H on TOSCA is calculated from the VDOS of H of each file
as Q^2 exp(-Q^2 u^2) g(E)/E along the trajectory of the instrument (final
energy 3.35meV, scattering angle 135 degrees, u^2 the msd of H at 16K),
with a resolution of 2% of E (FWHM), and normalised from 63 to 137meV.
This is one-phonon scattering only: two-phonon scattering of H starts
near 135meV (twice the lowest H band), so the comparison stops at 137meV.

![TOSCA spectrum](results/plots/ins.svg)

| | Peaks [meV] | rms of normalised spectra | best rigid shift (rms) |
|---|---|---|---|
| measured | 72.2, 86.4, 106.5, 116.8, 125.6 | | |
| NCrystal 4.4.6 | 75.6, 87.5, 106.9, 120.1, 127.7 | 0.629 | -2.2meV (0.479) |
| proposed (MP) | 73.4, 85.6, 105.5, 118.8, 125.1 | 0.469 | 0.0meV (0.469) |
| phonondb | 73.4, 88.1, 107.5, 120.6, 128.0 | 0.761 | -2.7meV (0.545) |

(rms relative to the mean of the measured spectrum, from 63 to 137meV.)
The Materials Project force constants need no shift: they come from a
cell 4.5% smaller in volume than the neutron one (179.77Aa^3), phonondb
from one 6.2% smaller, and the H modes harden with compression. The traced spectrum has
an uncertainty of about 0.3meV in energy from the image.

Harmonic Cv per mol SrH2 at 20, 50, 100, 200, 298.15K [J/(K mol)]:
NCrystal 4.4.6 1.68, 11.77, 20.29, 29.95, 41.21, proposed 1.46, 11.38,
20.12, 30.32, 41.81, phonondb 1.39, 11.06, 19.87, 29.68, 40.95. Entropy
at 298.15K 48.24, 47.87 and 46.87 J/(K mol SrH2). No measurement to
compare with.

Displacements. Measured in SrD2 (Sr displacements differ from SrH2 by
less than 0.3% in both calculations):

- Sr, single crystal X-ray, 293K (Sichla and Jacobs): Ueq 0.00888(4)Aa^2,
  U11 0.00989(8), U22 0.00663(7), U33 0.01011(8), U13 -0.0006(1). NCrystal
  4.4.6 +20%, proposed +9.8%, phonondb +4.5%.
- Sr, D1, D2, neutron powder, room temperature (Brese et al., Table II):
  D1 U11 0.027(2), U22 0.027(2), U33 0.032(2), U13 -0.005(1), Ueq
  0.0287, D2 0.029(2), 0.032(2), 0.043(2), -0.019(2), Ueq 0.0347 (mean
  0.0317). Against the calculations with the mass of D at 298K (phonopy,
  Ueq D1 0.0204 MP and 0.0198 phonondb, D2 0.0270 and 0.0255): 40 to 45%
  (D1) and 29 to 36% (D2) above, the ratio D2/D1 1.21 against 1.32 and
  1.29. Sr U11 0.024(1), U33 0.019(1), 2.5 and 2 times the calculations
  and Sichla and Jacobs, U22 misprinted (see Sources). Large displacements
  of all sites, a two-phase sample and a Sr position off the other
  refinements: little weight for the VDOS.
- Sr, neutron powder, 298K (Verbraeken et al.): Ueq 0.0060(4), U11
  0.0072, U22 0.0052, U33 0.0057, U13 +0.0012(6) (COD 7200688). D1 Ueq
  0.0141, D2 0.0193 (mean 0.0167(5)). Against the calculations with the
  mass of D at 298K (phonopy, MP and phonondb), the powder values are
  below by 37 and 33% for Sr, 31 and 29% for D1, 29 and 25% for D2
  (`plots.verbraeken_sites`), so 25 to 37% for all sites, as often for
  displacements from powder refinements. The ratio D2/D1 is 1.37
  measured, 1.32 (MP) and 1.29 (phonondb).

The two powder refinements of SrD2 bracket the calculations, Brese et al.
29 to 45% above them for D, Verbraeken et al. 25 to 31% below, so they do
not test the VDOS of H. The single crystal X-ray value of Sr (Sichla and
Jacobs) remains the test.

![msd](results/plots/msd.svg)

uij at 293K of the proposed file (Aa^2, U11 U22 U33 U12 U13 U23, shapes
of MP scaled by NCrystal to the msd of the VDOS):

| Site | MP (Phonopy, 293K) | phonondb | Anisotropy MP / phonondb |
|---|---|---|---|
| Sr | .00948 .00849 .01012 0 -.00038 0 | .00916 .00841 .00911 0 -.00033 0 | 0.193 / 0.119 |
| H1 (4 Sr) | .02814 .02342 .02321 0 .00100 0 | .02759 .02316 .02186 0 .00093 0 | 0.214 / 0.249 |
| H2 (5 Sr) | .02983 .03193 .03458 0 -.00131 0 | .02879 .03090 .03231 0 -.00102 0 | 0.169 / 0.133 |

Measured U22 of Sr is the smallest in both SrD2 refinements, as
calculated, but 33% (X-ray) below U11 against 10% (MP). For D1 both
calculations and the neutron data have U11 largest, for D2 the neutron
data have U22 largest, the calculations U33. `review.check_uij`:
structure factors of the file and of an independent sum over the sites
agree to 1e-13 (1.0 with U13 of the other sign).

The shape of the uij of Sr is taken from the calculation, not from the
measurements. Both measured shapes are more anisotropic (0.448, Sichla
and Jacobs, single crystal X-ray, and 0.469, Verbraeken et al., neutron
powder, against 0.193 for MP and 0.119 for phonondb), but they differ in
form: U33/U11 1.02 and 0.79, U13 -0.0006(1) and +0.0012(6). Neither is
confirmed by the other beyond U22 being smallest, the X-ray refinement
may carry an absorption effect (mu 16.0 mm^-1 for Ag Kalpha, no
correction stated in COD 4030810), and the calculation gives all three
sites on one footing. With either measured shape for Sr the Bragg cross
sections change by at most 1.0 and 1.2%, rms 0.08% (`plots.sr_shapes`),
so the choice hardly matters.

The two H sites share one msd in the data file, as NCrystal takes one
VDOS curve per element label. The force constants of MP give Ueq 0.0249
(H1, four Sr neighbours) and 0.0321Aa^2 (H2, five) at 293K, H2/H1 1.29
(1.32 with the mass of D), and the neutron refinement of SrD2 has D2/D1
1.37. Scaled to the msd of the VDOS of H (0.0289Aa^2), H1 gets an msd 14%
larger and H2 one 11% smaller than calculated (at the same mean), so the
Debye-Waller factors exp(-Q^2 U) of H1 and H2 are 13% too small and 15%
too large at d = 1Aa.
NCrystal can give the two sites separate VDOS curves (custom labels, X1
and X2 "is H" in @ATOMDB, each with its own @DYNINFO). A test with the
per-site curves of MP (the mean of the per-axis curves of each site, on
the 13x21x11 mesh of the uij, `produce.per_site`) gives msd 0.0254 (H1)
and 0.0326Aa^2 (H2) at 293K, Bragg cross sections within 3.3% (rms
0.16%) and total cross sections from 1meV to 1eV within 2.9% at 20 and
293.15K of the proposed file (`plots.h_sites`). The proposal keeps one
curve for H, the split is offered as an option in `open.json`.

## Validation

`scripts/plots.py` writes for ncrystal-datalib: the validation of the
proposed file with three plots (TOSCA spectrum against the VDOS, msd of
Sr, uij of Sr), the phonondb file as an extra data file, and the
literature data (Colognesi et al. 2007 spectrum from 63 to 137meV, Sichla
and Jacobs 1996 and Verbraeken et al. 2009 Sr msd and uij, the latter uij
shown on request). No total cross
section of SrH2 exists to compare with.

![Total cross sections](results/plots/xs.svg)

Total cross sections from 1meV to 1eV change little: proposed against
NCrystal 4.4.6 mean -0.32% (largest -1.5%) at 20K and -0.22% (-1.4%) at
293K, phonondb +0.15% (+0.48%) and +0.03% (-0.62%).

## Open issues

- Questions to the maintainer in `open.json`: the proposed file, or else
  the header-only variant.
- The cell of SrH2 at room temperature: Ting et al. 2010 tabulate it at
  2K only (0.97% larger in volume than SrD2), their room temperature
  cells are in a figure and the supporting information (not held), and
  for the room temperature difference of 1.2% they cite Zintl and Harder
  1935 (not held, no free copy) and Brese et al. 1990. The proposed file
  keeps the cell of SrD2 at 298K (about 1% too dense, question in
  `open.json`).
- One msd for both H sites (14% too large for H1, 11% too small for H2
  against the calculation): separate curves per site are possible, an
  option in `open.json`.
- No own calculation: both DFT candidates are at cells 4.5% (MP) and 6.2%
  (phonondb) below the measured volume and differ by 5% in the msd of Sr.
  A DFPT or finite displacement calculation at the measured cell of SrD2
  (12 atoms, Pnma) with phonons per site would settle the Sr msd and give
  per-site H curves on one footing. What it needs is in `open.json`.
