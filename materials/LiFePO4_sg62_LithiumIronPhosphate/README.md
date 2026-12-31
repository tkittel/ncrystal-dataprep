# LiFePO4_sg62_LithiumIronPhosphate

## Summary

- **New material**: LiFePO4 (triphylite, olivine, Pnma), the battery
  cathode material. There is no file of it in NCrystal 4.4.6. The proposed
  file is `results/LiFePO4_sg62_LithiumIronPhosphate.ncmat`.
- **Structure and uij**: single crystal neutron refinement of Janssen et
  al. 2013 at 293K (COD 4001849), with its anisotropic displacements.
- **VDOS**: harmonic phonons of the universal machine-learned potential
  MACE-OMAT-0 (trained on the PBE and PBE+U data of OMat24), calculated
  here with phonopy at the measured cell. No phonon calculation of
  LiFePO4 is in phonondb or the Materials Project.
- Eight potentials were compared. Against the 31 TO modes measured at 300K
  (Stanislavchuk et al. 2017), MACE-OMAT-0 is 3.7% low on average (4.0%
  mean absolute difference), as close as the hybrid DFT of that paper
  (+1.6%, 5.0%). The potentials trained on the Materials Project data
  only (MACE-MP-0, CHGNet, SevenNet-0) are 12 to 19% too soft.
- The msd of the proposed file at 293.15K are 2 to 3% above the mean of
  the two neutron refinements (Janssen et al. 2013, Toft-Petersen et al.
  2015), which differ by 1% (Li) to 16% (P). The data files of the next
  best potentials are 11 to 23% above the mean for Fe.
- **Heat capacity** (Loos et al. 2015, 2 to 773K): from 100 to 300K the
  proposed curve is 1.4% below the measured Cp on average, as expected for
  Cv against Cp. It rules out MACE-MPA-0 (5% above) but does not separate
  MACE-OMAT-0 from SevenNet-MF-ompa (-0.1%): the msd at 293K do.
- **Missing**: measured total cross sections (none in EXFOR), and magnetic
  scattering (see Limits).

## Review of the existing file

None: LiFePO4 is not in the standard library of NCrystal 4.4.6.

## Sources

- COD 4001849: Y. Janssen et al., Chem. Mater. 25 (2013) 4574,
  doi:10.1021/cm4027682. Single crystal grown from a reciprocal salt flux,
  neutron time-of-flight Laue diffraction (TOPAZ, SNS) at 293K, R = 0.046,
  full uij. **Used** (cell, positions, uij). Its `_atom_type` table
  gives b(O) = 9.45 and b(Fe) = 5.81 fm, swapped (Fe 9.45, O 5.803). The
  refinement itself is not affected (the structure factors and uij agree
  with the X-ray refinements of the same crystal growth), and NCrystal
  does not read that table.
- COD 4001847 and 4001845: the same paper, X-ray single crystals at 293K
  (4001847 with uij, compared).
- COD 2100916: V. A. Streltsov et al., Acta Cryst. B 49 (1993) 147, X-ray,
  compared.
- COD 2018541: F. Dal Bo and F. Hatert, Acta Cryst. C 68 (2012) i53,
  oxidised natural triphylite Li0.97Fe0.94PO4, X-ray at 293K, uij
  compared (another origin: Ueq only).
- mp-19017 (CC BY 4.0): Materials Project entry, relaxed cell 2.3% smaller
  in volume. Compatible structure. It has no phonons, and neither has
  phonondb.
- R. Toft-Petersen et al., Phys. Rev. B 92 (2015) 024404, Table I: neutron
  single crystal at 300K, uij (`input/toftpetersen2015_table1.csv`).
- T. N. Stanislavchuk et al., J. Appl. Phys. 122 (2017) 045107, Table I:
  TO modes at 300K from ellipsometry on single crystals, along a (B3u, 11
  modes), b (B2u, 9) and c (B1u, 11 and a broad feature at 372 cm-1), and
  hybrid DFT frequencies of all 35 modes at the 300K cell
  (`input/stanislavchuk2017_table1*.csv`).
- Both tables are transcriptions of the publications. They give 5.0% for
  the mean absolute deviation of the hybrid DFT from the measured modes,
  where the paper states 5.1%.
- Used as text only (figures not digitised): the neutron-weighted DOS
  measured at 300K on IN4C by P. Goel et al., J. Mater. Chem. A 2 (2014)
  14729 (peaks at 25, 55, 75 and 120 meV, gap from 85 to 105 meV, p. 6),
  and the Fe partial DOS from nuclear resonant scattering of A. Rulev et
  al., Crystals 15 (2025) 841 (peaks near 15 and 20 meV, operando cell).
- EXFOR: no data. Searched (all processes, all energies) for
  `LIFEPO4|LI-FE-P-O4|LIFE-PO4|TRIPHYLITE|LITHIUM.?IRON.?PHOSPHATE|LFP`,
  `PHOSPHATE`, and the targets `3-LI-CMP` with `FE`, `26-FE-CMP` with
  `PO4|LI`, `15-P-CMP`.

## Structure

| Source | a, b, c [Aa] | V [Aa^3] | Density | Bragg, mean diff. to COD 4001849 |
| --- | --- | --- | --- | --- |
| COD 4001849 (neutron, 293K), file | 10.3165 6.0095 4.6988 | 291.31 | 3.597 | |
| COD 4001847 (X-ray, 293K) | 10.3244 6.0064 4.6901 | 290.84 | 3.603 | 0.25% |
| COD 4001845 (X-ray, 293K) | 10.3360 6.0060 4.6932 | 291.34 | 3.597 | 0.39% |
| COD 2100916 (X-ray) | 10.332 6.010 4.692 | 291.35 | 3.597 | 0.48% |
| Toft-Petersen et al. 2015 (neutron, 300K) | 10.3377 6.0112 4.6950 | 291.76 | | |
| COD 2018541 (oxidised, X-ray) | 10.3060 6.0041 4.6928 | 290.38 | 3.521 | 3.95% |
| mp-19017 (relaxed) | 10.2362 5.9708 4.6549 | 284.50 | 3.683 | 2.86% |

All 293K refinements of stoichiometric crystals agree within 0.2% in
volume and 0.5% in Bragg cross sections. COD 4001849 is the only one of
them by neutrons (Li is a weak X-ray scatterer) with uij and a stated
temperature. The olivine phase stays Pnma down to TN (heat capacity of
Toft-Petersen et al. 2015 shows no other transition below 300K).

![Structures compared](results/plots/structures.svg)

**uij**: from COD 4001849. They obey the site symmetry (4c on the mirror
y = 1/4: U12 = U23 = 0, Li on 4a with no constraint).
`compare.check_uij` agrees to 1.5e-13 (4246 hkl, d > 0.5 Aa), and negating
the off-diagonal uij of O and Li gives deviations of 3.5. They change the
Bragg cross section by only 0.27% on average. Anisotropies (eigenvalue
range over mean):

| Site | COD 4001849 | Toft-Petersen | COD 4001847 | MACE-OMAT-0 |
| --- | --- | --- | --- | --- |
| Li | 0.54 | 0.75 | 0.74 | 0.72 |
| Fe | 0.25 | 0.33 | 0.27 | 0.22 |
| P | 0.34 | 0.35 | 0.18 | 0.18 |
| O1 | 0.74 | 0.75 | 0.63 | 0.66 |
| O2 | 0.70 | 0.57 | 0.59 | 0.62 |
| O3 | 0.73 | 0.79 | 0.77 | 0.82 |

The phonons give shapes within the spread of the refinements, so the
measured ones of the structure used are kept. Toft-Petersen et al. give
U12 = U13 = 0.00(1) for Li, where the other refinements have -0.0035 and
-0.0010 (COD 4001849) and -0.0029 and -0.0019 (COD 4001847): not checked
further.

## Dynamics

### Own calculation

`scripts/mlip.py` runs outside the repository environment, in Python
environments of their own, because the potentials need torch 2.7.1 (CPU)
and MACE and SevenNet need different versions of e3nn: mace-torch 0.3.17
with chgnet 0.4.2, sevenn 0.13.0, mattersim 1.2.5, all with phonopy 4.16.0
and ase 3.30.0. It takes 1.5 to 20 CPU minutes per potential on two cores
(15 minutes for the 2x3x3 supercell). Method: the cell of COD 4001849 kept fixed,
the positions relaxed under the symmetry of Pnma to forces below 2e-5
eV/Aa, finite displacements of 0.01 Aa (plus and minus, 28 supercells) in
a 1x2x2 supercell (112 atoms, 10.3 x 12.0 x 9.4 Aa), force constants
symmetrised. The proposed curves use a 2x3x3 supercell (504 atoms).
`scripts/phonons.py` (repository environment): VDOS per
element and per principal axis of each site, msd and uij at 293K
(`ncdataprep.phonons.analyse`, mesh 9x13x17, 29x51x65 for the DOS), the
zone-centre modes with their irreducible representations (B3u, B2u, B1u
checked against the axis of the dipole of formal charges for every mode),
and branches along the three axes. The potentials and their versions are
in `output/mlip_<model>/result.json`. In the measured cell all potentials
are under 2.3 to 5.2 GPa of compression (their PBE-like volumes are larger),
none has imaginary modes.

No potential can be given a magnetic order: they learnt the energies of
the magnetic ground states of their training data (CHGNet predicts 3.95
muB on Fe, high spin), so the phonons are those of a paramagnet-like
average of the Fe moments, not of the antiferromagnet below TN.

Convergence: for MACE-OMAT-0, the 2x3x3 supercell changes the msd at
293K by +0.1% (Li), +1.1% (Fe), +1.2% (P) and +0.5% (O) from the 1x2x2
one, the zone-centre modes by at most 0.03 cm-1, and the mean energies of
the partial DOS by less than 0.02 meV. A denser mesh (17x27x35) raises the
msd by another 0.4 to 1.7%. The comparison of the potentials below uses
the 1x2x2 supercell.

### Candidates

| Potential (training data) | TO modes, mean / mean abs. | below 300 cm-1 | msd Li, Fe, P, O at 293K against the neutron mean |
| --- | --- | --- | --- |
| **MACE-OMAT-0 (OMat24), proposed** | -3.7% / 4.0% | -2.6% / 3.3% | +0.8, -1.2, -1.6, +0.1% |
| SevenNet-MF-ompa, OMat24 head | -5.0% / 5.1% | -4.9% / 5.1% | +8.6, +7.8, +0.7, +1.4% |
| MatterSim v1 5M | -5.9% / 6.1% | -6.2% / 6.2% | -0.5, +20.0, +9.5, +9.5% |
| SevenNet-MF-ompa, MPA head | -6.6% / 6.9% | -5.3% / 5.8% | -2.9, +19.4, +1.5, +3.2% |
| MACE-MPA-0 (MPtrj, sAlex) | -9.8% / 9.8% | -8.6% / 8.6% | +10.6, +17.1, +6.4, +11.0% |
| SevenNet-0 (MPtrj) | -12.3% / 12.3% | -12.8% / 12.8% | +8.4, +40.8, +18.9, +19.2% |
| MACE-MP-0 medium (MPtrj) | -13.7% / 13.7% | -11.9% / 11.9% | +4.6, +43.4, +27.4, +27.2% |
| CHGNet 0.3.0 (MPtrj) | -18.9% / 18.9% | -20.2% / 20.2% | +57.2, +52.4, +47.6, +43.4% |
| hybrid DFT of Stanislavchuk et al. | +1.6% / 5.0% | +2.7% / 7.1% | |

TO modes: the measured mode n along an axis against the n-th calculated
mode of its irreducible representation, the assignment of Table I of
Stanislavchuk et al. (31 modes, the broad 372 cm-1 feature left out).
The msd here are those of phonopy (mesh 9x13x17), 1 to 4% below those
NCrystal gets from the VDOS curves of the same supercell (below). The neutron mean is that of
Janssen et al. 2013 and Toft-Petersen et al. 2015 (Li 0.01708, Fe
0.00577, P 0.00460, O 0.00761 Aa^2), which differ by 1% (Li) to 16% (P).

![TO modes](results/plots/to_modes.svg)

![msd of all potentials](results/plots/msd_models.svg)

![VDOS of all potentials](results/plots/vdos_models.svg)

- The ranking is the same for the TO modes, the msd and the hybrid DFT
  modes (MACE-OMAT-0 5.2% below them, CHGNet 20%), and follows the
  training data: OMat24 (with many structures away from equilibrium)
  gives the stiffest and best curves, the equilibrium-dominated MPtrj
  the softest. The softening of the soft modes, as for rutile, differs
  most: the Fe msd spans -1 to +52%.
- The two OMat24 potentials of different architecture agree on the TO
  modes within 1.3% on average, but their msd of Li and Fe differ by 8%
  and 9%: that is the uncertainty of the calculation for the soft modes.
- Rulev et al. 2025 had to stretch the Fe partial DOS of MatterSim by
  1.064 to fit their measured one, which agrees with MatterSim being 5.9%
  low on the TO modes here.
- Neutron-weighted DOS (4 meV FWHM): the proposed curves have peaks at 26,
  55, 70 and 76, 112 and 133 meV and a gap from 81 to 107 meV, against
  peaks at 25, 55, 75 and 120 meV and a gap from 85 to 105 meV named by
  Goel et al. (IN4C has a coarse resolution at the highest energies,
  where the calculated PO4 stretching modes are 4% low like the TO modes
  above 900 cm-1). The Fe partial DOS has peaks at 15.8 and 21.8 meV, as
  the nuclear resonant data (near 15 and 20 meV). MatterSim and the MPtrj
  potentials have the first Fe peak at 13.5 meV.

![Neutron-weighted DOS](results/plots/neutron_weighted.svg)

The candidates in NCrystal (curves of the data files, from 2 meV, E^2
below):

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

| Data file | msd 293.15K Li, Fe, P, O [Aa^2] | msd 20K | S(298.15K) [J/(K mol)] | Cv 50, 100, 300K [J/(K mol)] |
| --- | --- | --- | --- | --- |
| **MACE-OMAT-0 (proposed)** | 0.01743 0.00594 0.00475 0.00783 | 0.00881 0.00183 0.00167 0.00333 | 117.1 | 13.5 47.8 121 |
| SevenNet-MF-ompa, OMat24 head | 0.01873 0.00639 0.00481 0.00789 | 0.00907 0.00191 0.00168 0.00335 | 119.1 | 14.2 48.9 122 |
| MatterSim v1 5M | 0.01720 0.00712 0.00523 0.00852 | 0.00866 0.00202 0.00174 0.00346 | 121.5 | 15.2 50.1 123 |
| MACE-MPA-0 | 0.01909 0.00694 0.00508 0.00864 | 0.00928 0.00201 0.00174 0.00355 | 125.9 | 15.8 52.6 125 |

Per mol of LiFePO4 (7 atoms). The proposed msd of Li, Fe, P and O at
293.15K are +1.7, -0.6, -3.8 and -2.1% from Janssen et al. 2013, +2.3,
+6.7, +11.4 and +8.4% from Toft-Petersen et al. 2015, and 2.0 to 3.3%
above their mean.

Per-axis VDOS of each site (projections on the principal axes of the
phonon uij) are in `output/mlip_<model>/vdos.txt`.

**Heat capacity and entropy**: Loos et al. 2015 measured Cp from 2 to
773K on a powder of crystallites of about 70 nm (relaxation calorimetry
below 300K, DSC above, 2% uncertainty above 20K, Table 8, 249 points, in
`input/loos2015_table8.csv`). Mean differences of the harmonic Cv of the
data files from the measured points (Cv/Cp - 1):

| Data file | 60 to 100K | 100 to 300K | 700 to 773K |
| --- | --- | --- | --- |
| **MACE-OMAT-0 (proposed)** | -8.3% | -1.4% | -12.2% |
| SevenNet-MF-ompa, OMat24 head | -5.3% | -0.1% | -12.1% |
| MatterSim v1 5M | -1.7% | +1.4% | -12.0% |
| MACE-MPA-0 | +3.1% | +5.4% | -11.6% |

Cv must be below Cp: by the thermal expansion term (about 1% at 300K,
estimated) and by any magnetic heat capacity left above TN. So MACE-MPA-0
is ruled out, MatterSim is slightly too high, and MACE-OMAT-0 and
SevenNet-MF-ompa both fit: the heat capacity can not separate them, the
msd at 293K can (Li and Fe 10% high for SevenNet-MF-ompa). Below 100K the
antiferromagnetic order (peak at TN = 49K) adds heat capacity which the
phonons do not have. Above 300K the measured Cp rises past the classical
limit of 3R per atom (185.5 J/(K mol) at 760K, against 174.6), strong
anharmonicity which no harmonic VDOS follows.

S(298.15K) is 130.95 J/(K mol) measured, 117.1 for the proposed file. The
difference, 13.8, less about 0.6 for thermal expansion, is close to the
full magnetic entropy R ln 5 = 13.38 for Fe2+ with S = 2. Loos et al.
found 10.1 by subtracting the softer lattice of a DFT calculation (S(298K)
about 124) and put the deficit down to the crystallite size. This fits
the proposed file but does not prove it, as the magnetic part is not
measured separately. No electronic term: LiFePO4 is an insulator (the
linear term Loos et al. fit below 10K they ascribe to defects).

**Anharmonicity**: the harmonic phonons are at the 293K cell, so the
quasi-harmonic part of the softening up to room temperature is included.
Goel et al. find Li modes softening strongly with volume (an instability
near the volume of 1500K in their GGA+U), and Stanislavchuk et al.
describe the Li potential as anharmonic. Above room temperature the Li
msd is likely above the harmonic curve. No measured uij above 300K were
found (COD 2300352 at 618K is a powder refinement).

**Incoherent approximation**: NCrystal treats the inelastic scattering as
incoherent. In LiFePO4 Fe (11.2 b coherent) and O (4.2 b) scatter
coherently, so near the Bragg cut-off and in single crystals the
inelastic cross section is only approximate.

## Limits

- Paramagnetic scattering of Fe2+ (S = 2, mu_eff 4.9 to 5.4 muB, Fe2+
  form factor, quasi-elastic estimate):
  12.9 to 15.7 b per formula unit at 1 meV, 8.6 to 10.4 b at 5 meV, 2.7 to
  3.3 b at 25 meV and 0.7 to 0.8 b at 100 meV, against 33 b of nuclear
  scattering and 368, 165, 73 and 37 b of absorption: 2 to 5% of the
  total, but 8 to 30% of the scattering. Missing from the file.
- Below TN = 50K: magnetic Bragg peaks of the C-type order (moments 4.19
  muB along b, Rousse et al. 2003 as quoted by Toft-Petersen et al.),
  e.g. 001, 012 and 021 purely magnetic, and 101, 210 and 301 with
  magnetic intensity comparable to the nuclear one. Missing, like
  magnons (spin waves up to about 8 meV, Li et al. 2006, Yiu et al.
  2017).
- Natural Li: 6Li gives most of the absorption (70.5 b per Li at 25 meV).
  For 7Li enriched samples the composition must be changed.
- Antisite defects (Fe on Li sites, a few percent in some syntheses,
  Werner et al. 2020) and delithiation (FePO4) are not modelled.

## Validation

For ncrystal-datalib (`results/datalib/`, written for the proposed file):
msd of each element against the four refinements at room temperature
(the two neutron ones shown, the X-ray ones on request), the uij of Li
(COD 4001849, Toft-Petersen on request), the zone-centre infrared modes
with the branches of the proposed calculation, and a VDOS plot without
data (the measured spectrum is neutron-weighted and only in a figure).
Candidate files on request: SevenNet-MF-ompa (OMat24 head), MatterSim,
MACE-MPA-0, with their zone-centre modes and those of the hybrid DFT of
Stanislavchuk et al. in the dispersion plot. A heat capacity plot with
the data of Loos et al. 2015. No entropy plot (the measured entropy holds
the magnetic part) and no total cross section plot (no data).

![Cross sections](results/plots/xs.svg)

## Open issues

- Licence of the potential: MACE-OMAT-0 is distributed under the
  Academic Software Licence (GPLv2 terms, non-commercial use only), which
  covers the output of the program only if it contains the program or part
  of it (clause 0). The VDOS curves computed with it go into the Apache-2.0
  data file, with MACE-OMAT-0 and OMat24 (CC BY 4.0) cited in the header.
  Decided with the maintainer.
- Upper limit of the phase range (decomposition or melting): no source
  found.

## References

- Y. Janssen et al., Chem. Mater. 25 (2013) 4574,
  https://doi.org/10.1021/cm4027682, COD 4001849, 4001847, 4001845.
- R. Toft-Petersen et al., Phys. Rev. B 92 (2015) 024404,
  https://doi.org/10.1103/PhysRevB.92.024404
- T. N. Stanislavchuk et al., J. Appl. Phys. 122 (2017) 045107,
  https://doi.org/10.1063/1.4995282
- P. Goel et al., J. Mater. Chem. A 2 (2014) 14729,
  https://doi.org/10.1039/c4ta01291g
- A. Rulev et al., Crystals 15 (2025) 841,
  https://doi.org/10.3390/cryst15100841
- F. Dal Bo and F. Hatert, Acta Cryst. C 68 (2012) i53,
  https://doi.org/10.1107/S0108270112026649, COD 2018541.
- V. A. Streltsov et al., Acta Cryst. B 49 (1993) 147,
  https://doi.org/10.1107/S0108768192004701, COD 2100916.
- S. Loos et al., J. Chem. Thermodyn. 85 (2015) 77,
  https://doi.org/10.1016/j.jct.2015.01.007
- I. Batatia et al., arXiv:2401.00096 (MACE-MP-0, and the MACE foundation
  models), https://github.com/ACEsuit/mace-mp
- L. Barroso-Luque et al., arXiv:2410.12771 (OMat24).
- B. Deng et al., Nat. Mach. Intell. 5 (2023) 1031,
  https://doi.org/10.1038/s42256-023-00716-3 (CHGNet).
- Y. Park et al., J. Chem. Theory Comput. 20 (2024) 4857,
  https://doi.org/10.1021/acs.jctc.4c00190 (SevenNet).
- H. Yang et al., arXiv:2405.04967 (MatterSim).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonopy).
