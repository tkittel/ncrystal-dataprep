# YBa2Cu3O7_sg47_YBCO

## Summary

- **New material**: orthorhombic YBa2Cu3O7 (YBCO, Pmmm), the
  high-temperature superconductor with full Cu-O chains (Tc near 90K).
  There is no file of it in NCrystal 4.4.6. The proposed file is
  `results/YBa2Cu3O7_sg47_YBCO.ncmat`.
- **Structure**: joint neutron and X-ray powder refinement of Williams et
  al. 1988 at 297K (COD 1000030), with the chain O1 site taken as full
  (refined occupancy 0.910). Ideal O7 or measured O6.91: question in
  `open.json`.
- **VDOS**: harmonic phonons of the universal machine-learned potential
  MACE-OMAT-0, calculated with phonopy at the measured cell (4x4x2
  supercell). No phonon calculation of YBCO is in phonondb or the
  Materials Project. The DFT of Bohnen et al. 2003 gives only zone-centre
  modes in tables.
- **uij**: shapes of the phonon displacements of each site at 293K. The
  measured ones of Williams et al. have U33 two to three times those of the
  single crystals of Schweiss et al. 1994, and those of Schweiss et al. are
  twinned (U11 = U22).
- Eight potentials were compared. Assigned by the character of the
  eigenvectors, the zone-centre modes of MACE-OMAT-0 are 4.7% below the 46
  measured by Raman, infrared and neutron spectroscopy (as tabulated by
  Bohnen et al.) on average, with a mean absolute difference of 7.4%
  (MatterSim v1 5M 6.0%, the DFT of Bohnen et al. 4.0%). MACE-OMAT-0 has the heat capacity
  closest to Robie and Hemingway 1994 from 20 to 300K.
- **msd**: at 296K MACE-OMAT-0 is -0.1, -11.2, +7.1 and -7.0% (Y, Ba, Cu,
  O) from Schweiss et al. 1994. At 90 and 45K all potentials are 10 to 50%
  below. Per site, the measured in-plane displacements of the chain O1,
  apical O4, Ba and Cu1 exceed the calculated ones by a nearly constant
  amount from 45 to 296K: static displacements, which Schweiss et al.
  describe (chain O1 split by 0.074 Aa along a). Not in the file: options
  in `open.json`.
- **Missing**: superconductivity, the electronic heat capacity, oxygen
  disorder and twinning (see Limits).

## Review of the existing file

None: YBa2Cu3O7 is not in the standard library of NCrystal 4.4.6.

## Sources

- COD 1000030: A. Williams et al., Phys. Rev. B 37 (1988) 7960,
  doi:10.1103/PhysRevB.37.7960. Joint Rietveld refinement of neutron and
  X-ray powder diffraction at 297K, YBa2Cu3O6.91 (chain O1 occupancy
  0.910(8)), Rw 5.24%, a and b refined separately, anisotropic
  displacements. **Used** (cell, positions). Its U33 are two to three
  times those of single crystals (Ba 0.0198 against 0.0070 of Schweiss et
  al.): powder strain broadening (0.23%) and twin domains of about 500 Aa
  are given, and the uij are not used.
- COD 1008649: J. D. Sullivan et al., Phys. Rev. B 48 (1993) 10638, X-ray
  diffraction on an untwinned single crystal of YBa2Cu3O6.877, no
  temperature in the CIF. Compatible structure, uij shapes compared.
- COD 1008353: F. Beech et al., Phys. Rev. B 35 (1987) 8778, neutron
  powder of YBa2Cu3O7 (no displacements in the CIF). Compatible
  structure.
- mp-20674 (CC BY 4.0): Materials Project entry (DFT), relaxed volume 2.9%
  above the measured one, energy above hull 0.031 eV/atom. Compatible
  structure. No phonons, and none in phonondb.
- P. Schweiss et al., Phys. Rev. B 49 (1994) 1387, Tables I and II
  (`input/schweiss1994_table*.csv`): neutron diffraction on twinned single
  crystals of YBa2Cu3O6.98 (296, 90, 45K), O6.96 (296K) and O6.52 (296 to
  45K). Used: crystal 1 (O6.98, chain O occupancy 0.986(10) at 296K)
  at 296, 90 and 45K. Twinning ties U11 = U22 for Y, Ba, Cu1, Cu2 and the
  apical O, and O2 to O3 (displacements along and across the Cu-O bond).
  The authors find static displacements in the a,b plane for the chain O
  (split site, 0.074(10) Aa along a), the apical O (possibly anharmonic)
  and, less, Ba and Cu1, from a comparison with a lattice dynamical model
  (in figures only). Extinction is corrected.
- K.-P. Bohnen et al., Europhys. Lett. 64 (2003) 104, Tables I to III
  (`input/bohnen2003_table*.csv`): DFT (LDA, mixed basis) at the relaxed
  volume 165.6 Aa^3 (measured 172.32 in their table), zone-centre modes
  with the dominant character, and the measured Raman (ranges), neutron and
  infrared values with references. Table III names the modes polarised
  along b B3u and those along a B2u, the reverse of the usual D2h
  setting (see Zone-centre modes).
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Open-File Report
  94-223 (1994), doi:10.3133/ofr94223, Table 7
  (`input/robie1994_table7.csv`, 127 points from 8.2 to 330.6K, without
  the enthalpy increments across transitions): adiabatic calorimetry of a
  sintered ceramic of nominal composition YBa2Cu3O6.9, per mol of
  YBa2Cu3O6.9, 0.2% above 25K. Tc 88.0K, from which the authors judge the
  composition closer to O6.8. They see weak extra X-ray lines (possibly a
  few percent of Ba2CuO3) and anomalies near 58.5 and 68.0K which they hold
  to be real.
- A. Junod et al., Jpn. J. Appl. Phys. 26 Suppl. 26-3 (1987) 1119,
  doi:10.7567/JJAPS.26S3.1119 (text only): Sommerfeld coefficient 9 to 10
  mJ/(K^2 mol Cu), estimated from the jump at Tc and the BCS ratio, 27 to
  30 mJ/(K^2 mol) per formula unit.
- EXFOR 13731002: H. A. Mook et al., Phys. Rev. B 41 (1990) 764, ORELA,
  total cross section of YBa2Cu3O7 per Cu atom (a third of the formula
  unit) from 6.4 eV to 173 keV, for the Doppler broadening of the Cu
  resonances. Searched in EXFOR (all processes): `YBA2CU3|YBACUO|Y-BA-CU|
  YBCO|Y1BA2CU3|BA2YCU3|SUPERCOND`, `CUPRATE|CUO|COPPER.?OXIDE|PEROVSK|
  HTSC|HIGH.?TC`, the targets `29-CU-CMP`, `39-Y-CMP` and `56-BA-CMP`:
  only 13731002 (and its Cu reference 13731003) is YBCO.
- All tables are transcriptions of the publications.

## Structure

| Source | a, b, c [Aa] | V [Aa^3] | Density | Bragg, mean diff. to COD 1000030 |
| --- | --- | --- | --- | --- |
| COD 1000030 (297K), file (O7) | 3.82030 3.88548 11.68349 | 173.43 | 6.379 | |
| COD 1000030 with O1 occupancy 0.91 | same | 173.43 | 6.365 | 0.41% |
| COD 1008649 (X-ray, O6.88) | 3.81840 3.88570 11.70100 | 173.61 | 6.353 | 0.69% |
| COD 1008353 (neutron, O7) | 3.81980 3.88490 11.67620 | 173.27 | 6.385 | 0.47% |
| mp-20674 (relaxed, DFT) | 3.84467 3.92615 11.82366 | 178.48 | 6.198 | 2.78% |

The refinements agree within 0.2% in volume and 0.7% in Bragg cross
sections. COD 1000030 is the one with neutrons and X-rays together, a and
b refined separately (powder, so twinning does not matter) and a stated
temperature, and its z parameters agree with Schweiss et al. 1994. Site
names: O1 chain (0,1/2,0), O2 and O3 plane, O4 apical (0,0,z), as in
Williams et al. (Schweiss et al. name the apical O1 and the chain O4).

![Structures compared](results/plots/structures.svg)

**Oxygen content**: real samples with Tc near 90K are YBa2Cu3O6.9 to
O6.98 (Williams 0.910, Sullivan 0.877, Schweiss 0.986 chain occupancy).
The file is for the ideal O7, as its name says, and as the phonons are
calculated. With the occupancy 0.910 of Williams et al. (chain O with a
label of its own, `output/YBa2Cu3O7_sg47_YBCO_O6.91.ncmat`), the Bragg
cross section per formula unit changes by 0.93% on average, the total by
-0.45% at 1 Aa, -0.32% at 1.8 Aa and +0.03% at 4 Aa. Question in
`open.json`.

**uij**: from the phonons (MACE-OMAT-0, 4x4x2, 293K), diagonal (site
symmetry mmm). `compare.check_uij` agrees to 1.6e-13 (2764 hkl, d > 0.5
Aa). They change the Bragg cross section by 0.33% on average, and the
shapes of Schweiss et al., Williams et al. or Sullivan et al. instead by
0.06, 0.24 and 0.03%. Anisotropies (eigenvalue range over mean):

| Site | phonons 293K | Schweiss 296K | Williams 297K | Sullivan |
| --- | --- | --- | --- | --- |
| Y | 0.23 | 0.04 | 0.23 | 0.24 |
| Ba | 0.24 | 0.00 | 0.97 | 0.17 |
| Cu1 | 0.50 | 0.35 | 0.61 | 0.37 |
| Cu2 | 0.99 | 0.66 | 1.89 | 0.76 |
| O1 (chain) | 0.95 | 1.07 | 0.70 | 0.98 |
| O2 | 0.78 | 0.55 | 1.59 | 0.86 |
| O3 | 0.53 | 0.55 | 0.64 | 0.63 |
| O4 (apical) | 0.33 | 0.43 | 0.51 | 0.44 |

Schweiss et al. tie U11 = U22 (twinning), so their Y and Ba are nearly
isotropic by construction. The phonons agree with the untwinned single
crystal of Sullivan et al. within 0.1 except Cu2 (0.99 against 0.76).
NCrystal warns at 45K that the O uij can not be fully reproduced by the
inelastic scattering from the O VDOS (anisotropy 2.45 instead of 2.93),
as the four O sites share one VDOS.

## Dynamics

### Own calculation

`scripts/mlip.py` runs outside the repository environment, in Python
environments of their own (torch 2.7.1 CPU, phonopy 4.16.0, ase 3.30.0,
mace-torch 0.3.17 with chgnet 0.4.2, sevenn 0.13.0, mattersim 1.2.5),
as for LiFePO4_sg62_LithiumIronPhosphate. Method: the cell of COD 1000030
kept fixed, all oxygen sites full, the positions relaxed under the
symmetry of Pmmm to forces below 2e-5 eV/Aa, finite displacements of
0.01 Aa (plus and minus, 16 supercells) in a 4x4x1 supercell (208 atoms,
15.3 x 15.5 x 11.7 Aa), force constants symmetrised. The proposed curves
use a 4x4x2 supercell (416 atoms, 400 CPU seconds). `scripts/phonons.py`
(repository environment): VDOS per element, per site and per principal
axis of each site, msd and uij at 293K (`ncdataprep.phonons.analyse`,
mesh 21x21x7, 89x87x29 for the DOS), the displacements of each site along
a, b and c at 45, 90, 293.15 and 296K, the zone-centre modes with their
irreducible representations (phonopy) and the share of each site and
direction in the eigenvector, and branches along the three axes. In the
measured cell all potentials are under 2.4 to 4.5 GPa of compression
(their PBE-like volumes are larger, as mp-20674). The relaxed z of
MACE-OMAT-0 are within 0.032 Aa of Williams et al. (Ba 0.1812 against
0.1839).

Convergence: the 4x4x2 supercell of MACE-OMAT-0 changes the msd at 293K
by +0.1 to +0.4% from the 4x4x1 one, the zone-centre modes by at most
0.054 cm-1 and the mean energies of the partial DOS by at most 0.003
meV. The comparison of the potentials uses the 4x4x1 supercell.

### Zone-centre modes

Each mode tabulated by Bohnen et al. 2003 (Raman: Ag, B2g, B3g, odd:
B1u, B2u, B3u, with the dominant character, e.g. "O(2)+O(3)") is matched
to a calculated mode of its representation, maximising the summed share
of the named sites in the eigenvectors along the axis of the
representation (B3u and B2g along a, B2u and B3g along b, B1u and Ag
along c, checked on the eigenvectors), with the relative phase of O2 and
O3 along c for the "O(2)+O(3)" and "O(2)-O(3)" modes. Not in order of
energy, as the order differs between calculations. Table III gives B3u
for the modes along b and B2u along a: read as printed, the calculated
B2u and B3u modes differ from the DFT modes of the publication by 41.6 to
44.1% on average for all potentials but CHGNet (MACE-OMAT-0 44.1%),
swapped by 4.8 to 17.1% (7.5%), so they are swapped. 15 Raman, 17 neutron and 14 infrared values.

| Potential (training data) | Raman, mean / abs. | odd, mean / abs. | all 46 | imaginary |
| --- | --- | --- | --- | --- |
| **MACE-OMAT-0 (OMat24), proposed** | -5.1% / 6.0% | -4.5% / 8.1% | -4.7% / 7.4% | 0 |
| MatterSim v1 5M | -4.9% / 5.1% | -5.4% / 6.5% | -5.2% / 6.0% | 0 |
| SevenNet-MF-ompa, OMat24 head | -6.4% / 6.9% | -7.5% / 8.0% | -7.2% / 7.6% | 0 |
| MACE-MPA-0 (MPtrj, sAlex) | -7.8% / 8.8% | -8.8% / 8.9% | -8.5% / 8.9% | 0 |
| SevenNet-MF-ompa, MPA head | -7.4% / 7.6% | -9.6% / 9.7% | -8.9% / 9.0% | 0 |
| SevenNet-0 (MPtrj) | -11.1% / 11.1% | -10.5% / 13.1% | -10.7% / 12.4% | 0 |
| MACE-MP-0 medium (MPtrj) | -14.6% / 14.6% | -14.0% / 17.0% | -14.2% / 16.2% | 0 |
| CHGNet 0.3.0 (MPtrj) | -19.5% / 19.5% | -31.5% / 31.5% | -27.6% / 27.6% | unstable |
| DFT of Bohnen et al. (LDA, own volume) | -1.0% / 3.3% | -1.3% / 4.3% | -1.2% / 4.0% | |

Calculated against measured (calc/measured - 1). CHGNet has imaginary
modes over much of the zone (to -7.5 THz). Below 25 meV (19 values)
MACE-OMAT-0 and MatterSim are -6.1 and -6.7% (abs. 10.5 and 6.7%), above
25 meV (27 values) -3.6 and -4.2% (abs. 5.3 and 5.6%). The largest misfit
of MACE-OMAT-0 is the B3u chain O1 mode: 15.6 meV measured (DFT 16.4),
22.0 calculated, while the B3u Cu1 mode below it (17.0, measured 19.5) has
a 21% share of O1 along a. MatterSim gives 15.2 for it.

![Zone-centre modes](results/plots/modes.svg)

### Displacements

msd of each site (mean of a and b where Schweiss et al. tie them, along
and across the Cu-O bond for the plane O2 and O3), MACE-OMAT-0 4x4x2
against Schweiss et al. 1994, in 1e-4 Aa^2 (esd in brackets):

| Site, direction | 296K | 90K | 45K |
| --- | --- | --- | --- |
| Y ab | 47 / 53(2) | 19 / 32(4) | 14 / 27(4) |
| Y c | 57 / 51(3) | 22 / 16(5) | 16 / 9(5) |
| Ba ab | 56 / 70(2) | 20 / 46(4) | 14 / 36(4) |
| Ba c | 69 / 70(3) | 24 / 24(5) | 16 / 21(5) |
| Cu1 ab | 54 / 67(3) | 22 / 37(5) | 17 / 32(5) |
| Cu1 c | 51 / 46(3) | 20 / 15(6) | 16 / 18(6) |
| Cu2 ab | 38 / 38(1) | 17 / 20(3) | 14 / 16(2) |
| Cu2 c | 91 / 70(2) | 34 / 29(4) | 25 / 20(3) |
| O4 (apical) ab | 85 / 106(3) | 45 / 70(4) | 41 / 63(4) |
| O4 c | 69 / 66(3) | 36 / 41(5) | 32 / 31(5) |
| O2/O3 along bond | 48 / 51(2) | 29 / 37(4) | 27 / 37(4) |
| O2/O3 across bond | 71 / 69(2) | 39 / 46(4) | 37 / 40(4) |
| O2/O3 c | 96 / 89(2) | 48 / 45(3) | 43 / 36(3) |
| O1 (chain) a | 155 / 227(9) | 69 / 116(15) | 60 / 111(15) |
| O1 b | 53 / 73(7) | 31 / 55(14) | 29 / 41(13) |
| O1 c | 115 / 132(7) | 55 / 47(11) | 49 / 36(11) |

![msd per site](results/plots/msd_sites.svg)

- Along c the calculation agrees within the esd or a few of them at all
  temperatures, except Cu2 (calculated 30% above at 296K) and Y at 45K
  (measured 0.0009(5), below any harmonic zero-point value).
- In the a,b plane the measured values exceed the calculated ones by a
  nearly constant amount from 45 to 296K: chain O1 along a 0.0072,
  0.0047, 0.0051 Aa^2 at 296, 90, 45K (Schweiss et al.: split site of
  0.074(10) Aa, which is 0.0055 Aa^2), apical O4 0.0021 to 0.0025, Ba
  0.0014 to 0.0026, Cu1 0.0013 to 0.0015, chain O1 along b 0.0012 to
  0.0024. Y, Cu2 and the plane O have -0.0002 to 0.0013. A temperature
  independent excess is static (or a systematic error of the refinement),
  as Schweiss et al. find with their lattice dynamical model.
- The other potentials give the same pattern (validate.py prints all):
  at 45K the in-plane msd of Y and Ba are 43 to 48% and 54 to 62% below
  the measured ones for all but CHGNet (33 and 49%).

Per element (data files, NCrystal msd, against the Ueq of Schweiss et
al., weighted by multiplicity):

| Data file | 296K Y, Ba, Cu, O | 90K | 45K |
| --- | --- | --- | --- |
| **MACE-OMAT-0 (proposed)** | -0.1, -11.2, +7.1, -7.0% | -25.0, -43.8, -11.0, -19.0% | -27.8, -52.2, -15.0, -16.5% |
| MatterSim v1 5M | -2.7, -9.5, +8.5, -2.9% | -26.6, -42.9, -10.1, -16.8% | -29.0, -51.6, -14.3, -14.9% |
| SevenNet-MF-ompa, OMat24 head | -3.6, -6.5, +7.4, +0.2% | -27.2, -41.2, -10.8, -14.9% | -29.4, -50.5, -14.7, -13.1% |
| MACE-MPA-0 | +1.7, -11.4, +15.3, +3.0% | -23.9, -44.0, -5.7, -13.1% | -26.9, -52.3, -11.0, -11.5% |

![msd](results/plots/msd.svg)

**Static displacements and the data file**: NCrystal scales the uij
shape of each site to the msd of its element, so the four O sites share
one msd (proposed 0.0081 Aa^2 at 296K, the phonons of the sites 0.0069
to 0.0108). Bragg cross sections computed per site (own sum over the
reflections of the file, which reproduces NCrystal to 1e-15):

| | 296K | 45K |
| --- | --- | --- |
| per-site phonon displacements against the file | +0.35% | +0.07% |
| measured (Schweiss et al.) against the file | -0.26% | -1.53% |
| measured against per-site phonon | -0.60% (to -2.6% below 1.5 Aa) | -1.60% (to -10.2% below 1.5 Aa) |

![Bragg with static displacements](results/plots/bragg_static.svg)

A file with one VDOS per site (labels of their own for the Cu and O
sites, `output/YBa2Cu3O7_sg47_YBCO_sites.ncmat`) gives msd at 296K of
0.0109 (O1), 0.0076, 0.0071 (O2, O3), 0.0081 (O4), and changes the Bragg
cross section by +0.03% and the total by at most 0.07%. The static
displacements matter for Bragg intensities at short wavelengths and low
temperatures. Options: question in `open.json`.

### Candidates

The candidates in NCrystal (curves of the data files, from 2 meV, E^2
below):

![VDOS](results/plots/vdos.svg)

![VDOS of all potentials](results/plots/vdos_models.svg)

| Data file | msd 293.15K Y, Ba, Cu, O [Aa^2] | msd 45K | S(298.15K) [J/(K mol)] | Cv 50, 100, 300K [J/(K mol)] |
| --- | --- | --- | --- | --- |
| **MACE-OMAT-0 (proposed)** | 0.00518 0.00616 0.00557 0.00801 | 0.00152 0.00148 0.00176 0.00379 | 324.8 | 54.7 140.5 278.4 |
| MatterSim v1 5M | 0.00505 0.00628 0.00564 0.00837 | 0.00149 0.00150 0.00177 0.00387 | 327.3 | 56.0 141.9 278.6 |
| SevenNet-MF-ompa, OMat24 head | 0.00500 0.00649 0.00558 0.00863 | 0.00148 0.00154 0.00176 0.00395 | 331.0 | 57.0 143.9 279.8 |
| MACE-MPA-0 | 0.00527 0.00614 0.00599 0.00888 | 0.00154 0.00148 0.00184 0.00402 | 335.3 | 58.4 146.6 281.2 |

Per mol of YBa2Cu3O7 (13 atoms).

**Heat capacity**: Cv of YBa2Cu3O6.9 (the element curves weighted 1, 2,
3, 6.9) against Robie and Hemingway 1994 (Cv/Cp - 1, mean over the
points):

| Potential | 20 to 50K | 100 to 300K | 100 to 300K, Cp - gamma T | 200 to 330K |
| --- | --- | --- | --- | --- |
| **MACE-OMAT-0 (proposed)** | +2.8% | -0.5% | +1.8 to +2.1% | -2.3% |
| MatterSim v1 5M | +6.4% | -0.2% | +2.1 to +2.4% | -2.2% |
| SevenNet-MF-ompa, OMat24 head | +8.6% | +0.7% | +3.0 to +3.3% | -1.6% |
| MACE-MPA-0 | +9.6% | +1.7% | +4.1 to +4.3% | -1.0% |
| SevenNet-MF-ompa, MPA head | +10.2% | +1.6% | +4.0 to +4.3% | -1.0% |
| SevenNet-0 | +26.3% | +3.1% | +5.5 to +5.8% | -0.2% |
| MACE-MP-0 | +27.6% | +4.4% | +6.9 to +7.2% | +0.7% |
| CHGNet 0.3.0 | +58.9% | +5.3% | +7.7 to +8.0% | +0.7% |

Phonopy curves of the 4x4x1 supercells, the data files agree within
0.1%. gamma is 27 to 30 mJ/(K^2 mol) (Junod et al. 1987). Cv must be
below Cp - gamma T by the thermal expansion term, which is not estimated
(no measured thermal expansion and bulk modulus found). All potentials
are above Cp - gamma T from 100 to 300K, MACE-OMAT-0 least. The sample
of Robie and Hemingway (O6.8 to O6.9, a few percent of a second phase)
may have less electronic heat capacity than gamma of Junod et al. Below
Tc the electronic part is smaller than gamma T, so the 20 to 50K column
compares without it: MACE-OMAT-0 is closest. The anomalies near 58 and
68K and the jump at Tc are not phonons.

![Heat capacity](results/plots/heatcapacity.svg)

**Choice**: MACE-OMAT-0. It has the heat capacity closest to the
measured one from 20 to 300K (the only measurement of the whole
spectrum), the best modes above 25 meV, and msd at 296K within 11% of
Schweiss et al. per element, like the other OMat24 potentials.
MatterSim v1 5M fits the zone-centre modes best (6.0% against 7.4% mean
absolute difference, mostly the modes below 25 meV and the B3u chain O1
mode) but is 6.4% above the heat capacity from 20 to 50K, where the low
modes dominate. The two OMat24 potentials (MACE-OMAT-0, SevenNet-MF-ompa)
differ on the 36 tabulated modes by 3.6% on average (mean absolute
difference). The licence terms are those
settled for LiFePO4_sg62_LithiumIronPhosphate (Apache-2.0 data file
citing MACE-OMAT-0 and OMat24).

**Total cross section**: EXFOR 13731002 (per Cu atom, so the data file
times 13/3). NCrystal has no resonances (Cu from 230 eV, Ba and Y). From
6 to 40 eV (187 points) the measured median is 24.53 b per Cu, the
data file 21.44 b (the sum of the free-atom cross sections), +14.4%:
9.3 b per formula unit, about what half an H atom (20.5 b free), e.g.
from water, would add. The cause is not known. ncrystal-datalib can not
use the subentry (reaction `29-CU-CMP(N,TOT),,SIG,,FCT` not supported,
file too large), so no total cross section plot is delivered.

![EXFOR 13731002](results/plots/xs_exfor.svg)

![Cross sections](results/plots/xs.svg)

**Incoherent approximation**: NCrystal treats the inelastic scattering as
incoherent. All elements of YBCO scatter mostly coherently, so near the
Bragg cut-off and in single crystals the inelastic cross section is only
approximate.

## Limits

- Superconductivity (Tc near 90K) and the electronic heat capacity are not
  modelled, nor are effects of the electron-phonon coupling on the
  phonons beyond what the potential learnt from PBE.
- Static displacements (chain O1, apical O4, Ba, Cu1 in the a,b plane) are
  not included: Bragg intensities at short wavelengths are slightly too
  high, more at low temperature, and the diffuse elastic scattering they
  cause is missing.
- One msd per element: the chain O1 has 35% more msd than the O mean in
  the phonons, the plane O 6 to 13% less.
- Oxygen content: the file is O7 with full chains. Samples with Tc near
  90K lack 1 to 12% of the chain O (O6.91 changes the total cross section
  by under 0.5%). Lower oxygen contents, such as the O6.52 crystal of
  Schweiss et al., need files of their own.
- Twinning: real crystals are twinned (a and b exchanged in domains), so
  single crystal reflections of the two domains overlap. The powder cross
  sections are not affected.
- Harmonic phonons at the 297K cell: anharmonicity of the apical and
  chain O (Schweiss et al.) is not included.

## Validation

For ncrystal-datalib (`results/datalib/`, written for the proposed
file): msd of each element against Schweiss et al. 1994 at 45, 90 and
296K (Williams et al. on request), uij of Ba, Cu1, Cu2, O1, O2 and O4
against Schweiss et al., the zone-centre modes as tabulated by Bohnen et
al. with the branches of the proposed calculation (the DFT and the
candidates on request), a VDOS plot without data, and the heat capacity
of Robie and Hemingway (divide_by 12.9, gamma 0.027 to 0.030 with the
reference of Junod et al.). Candidate files on request: MatterSim v1 5M,
SevenNet-MF-ompa (OMat24 head), MACE-MPA-0. No total cross section plot
(see Total cross section). `ncdatalibtool check -n biome` passes.

## Open issues

Questions in `open.json`: oxygen content, static displacements, one VDOS
per site.

- Thermal expansion and bulk modulus (Cp - Cv): no source found.
- ncrystal-datalib: EXFOR subentries of compounds given per atom of one
  element (`CMP` with `FCT`) are not supported.

## References

- A. Williams et al., Phys. Rev. B 37 (1988) 7960,
  https://doi.org/10.1103/PhysRevB.37.7960, COD 1000030.
- P. Schweiss et al., Phys. Rev. B 49 (1994) 1387,
  https://doi.org/10.1103/PhysRevB.49.1387
- J. D. Sullivan et al., Phys. Rev. B 48 (1993) 10638,
  https://doi.org/10.1103/PhysRevB.48.10638, COD 1008649.
- F. Beech et al., Phys. Rev. B 35 (1987) 8778,
  https://doi.org/10.1103/PhysRevB.35.8778, COD 1008353.
- K.-P. Bohnen, R. Heid and M. Krauss, Europhys. Lett. 64 (2003) 104,
  https://doi.org/10.1209/epl/i2003-00143-x
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Open-File
  Report 94-223 (1994), https://doi.org/10.3133/ofr94223
- A. Junod et al., Jpn. J. Appl. Phys. 26 Suppl. 26-3 (1987) 1119,
  https://doi.org/10.7567/JJAPS.26S3.1119
- H. A. Mook, J. A. Harvey and N. W. Hill, Phys. Rev. B 41 (1990) 764,
  https://doi.org/10.1103/PhysRevB.41.764, EXFOR 13731002.
- I. Batatia et al., arXiv:2401.00096 (MACE-MP-0, and the MACE foundation
  models), https://github.com/ACEsuit/mace-mp
- L. Barroso-Luque et al., arXiv:2410.12771 (OMat24).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonopy).
