# KOH_sg4_PotassiumHydroxide

## Summary

- **Cell replaced**: the old file had the DFT cell of mp-626716 (V/Z 9%
  too small, beta=109.98 instead of 103.6). The new file has the room
  temperature cell of Ibers et al. 1960: a=3.95, b=4.00, c=5.73 Aa,
  beta=103.6 (P2_1, 4:b). Density from 2.315 to 2.118 g/cm3. First Bragg
  edge ((001)) from 10.35 to 11.14 Aa.
- Positions of mp-626716 kept (as in the old file, rounded to 4
  decimals): no open experimental positions were found.
- **uij added** for K, O and H, shapes at 293K from the PBEsol phonons of
  phonondb (mp-626716).
- **Phase range corrected**: 227 to 517K (was 0 to 500K). The header now
  names the low temperature (P2_1/a, antiferroelectric) and high
  temperature (cubic) phases, and notes that H is ordered here but
  disordered (P2_1/m) according to later studies.
- Header: dead phonondb address, tool name and OCLIMAX authors fixed, a
  note on the heat capacity added.
- VDOS curves unchanged (see Dynamics: a decision for the maintainer).

## Review of the existing file

The old file was mp-626716 as converted by NCrystal.cifutils, "compatible
with" Ibers et al. 1960. It is not, beyond the space group:

| Source | a | b | c [Aa] | beta | V/Z [Aa^3] | Density |
| --- | --- | --- | --- | --- | --- | --- |
| Ibers et al. 1960 (X-ray, RT) | 3.95 | 4.00 | 5.73 | 103.6 | 44.00 | 2.118 |
| Bastow et al. 1986 (293K, via Fallacara et al.) | 3.951 | 3.999 | 5.750 | 103.58 | 44.15 | 2.110 |
| old file (mp-626716, PBE) | 3.909 | 3.977 | 5.507 | 109.98 | 40.24 | 2.315 |
| mp-642817 (PBE, AFE, P2_1/c) | | | | | 40.60 | 2.295 |

The phases of KOH (Gurvich et al. 1997, Fallacara et al. 2021):

- below 226.7K: antiferroelectric ordering of H, P2_1/a with a doubled
  cell (77K: 7.892, 3.945, 5.947 Aa, beta=114.24, Bastow et al.).
- 226.7 to 517K: this phase. Ibers et al. chose P2_1 (H ordered) over
  P2_1/m on infrared evidence. Later neutron and NMR work finds H
  disordered over two positions related by the mirror (P2_1/m, H half
  occupied on 4f).
- 517 to 679K: cubic, melting at 679K.

So "0 to 500K" was wrong at both ends. 227 and 517K are in the new header.

## Sources

- J. A. Ibers, J. Kumamoto, R. G. Snyder, J. Chem. Phys. 33, 1164 (1960),
  https://doi.org/10.1063/1.1731351 (abstract read: cell, space group,
  O-O 3.35 Aa).
- mp-626716 (positions used) and mp-642817 (AFE, compared), CC BY 4.0.
- phonondb (A. Togo, PBEsol, CC BY 4.0): mp-626716
  https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483
  (uij used), mp-642817
  https://mdr.nims.go.jp/datasets/ad6fbcd4-551a-4424-8329-e8fcbf9c9eba.
  The NIMS repository often answers 504, hence the retries in
  `fetch.download`.
- MP phonon DOS (pheasy) of mp-642817 (none exists for mp-626716).
- L. V. Gurvich et al., J. Phys. Chem. Ref. Data 26, 1031 (1997): phase
  ranges, entropy at 100, 200 and 298.15K, and the Cp table of White et
  al. (typed into `scripts/plots.py`, 130 points, 17 to 342K).
- M. A. White et al., J. Chem. Phys. 89, 4346 (1988),
  https://doi.org/10.1063/1.454819 (Cp, delivered to the datalib from the
  table of Gurvich et al.).
- D. Fallacara et al., J. Phys. Chem. C 125, 22328 (2021),
  https://doi.org/10.1021/acs.jpcc.1c06953 (phases, cells of Bastow et
  al., H disorder).
- EXFOR: no thermal data. Searched for KOH, KOD, potassium hydroxide and
  K compound targets: only MeV reactions on KOH and KCl samples.

## Structure

Ibers cell with the fractional positions of mp-626716. The DFT positions
in the measured cell give O-O 3.061 Aa (measured 3.33-3.35), O-H 1.030
Aa, K-O 2.775-3.141 Aa. Better positions need Jacobs et al. 1985 or the
neutron study of KOD by Mach et al. 1987 (see open.json).

The Bragg cross sections of the old file, of the AFE structure mp-642817
and of a disordered P2_1/m variant (K, O at y=1/4, H half occupied on both
mirror images, made in `scripts/plots.py`) all differ from the new file
by about 8% on average. Most of the difference of the old file is the
cell (edges shifted), that of the disordered variant is a smooth loss of
coherent H scattering:

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), phonopy at 293K, as msd per principal axis:

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| K | 0.01720 0.01728 0.01881 | 0.09 |
| O | 0.01686 0.01972 0.02430 | 0.37 |
| H | 0.02344 0.02631 0.02675 | 0.13 |

The phonondb cell (mp-626716, PBEsol, beta=111.05) is in another setting:
`scripts/phonons.py` maps it onto the listed positions (rotation
diag(1,-1,1) and an origin shift), and the uij are given relative to the
lattice vectors of the phonondb cell. The uij change the Bragg cross
section by 0.30% on average. `compare.check_uij` (d>0.5 Aa, 1460 hkl)
agrees to 5e-13. Negating the off-diagonal uij gives deviations of 44.

## Dynamics

The VDOS curves of the file (phonondb of 2018, PBE, with OCLIMAX, by K.
Ramic) against the current phonondb entry (PBEsol):

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| K | 0.0230 | 0.0184 | 0.0178 Aa^2 | 14.80 | 15.82 meV |
| O | 0.0282 | 0.0209 | 0.0203 Aa^2 | 30.38 | 33.87 meV |
| H | 0.0354 | 0.0260 | 0.0255 Aa^2 | 201.44 | 203.69 meV |

The AFE structure (phonondb mp-642817) gives nearly the same msd as
mp-626716 (H 0.0253 Aa^2).

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

No measured ADPs of H in KOH could be read (the KOD neutron study of Mach
et al. 1987 is not open). The heat capacity is the only test:

![Heat capacity and entropy](results/plots/thermo.svg)

- The file is too soft at low temperatures (up to 45% high near 29K),
  but within 8% of Cp from about 50 to 140K. The phonondb curves are
  within 5% from 30 to 80K and 6-10% low from 100 to 140K.
- Both are 26-28% low above the transition at 227K: the reorientation and
  hopping of OH (and Cp-Cv) are not in a harmonic model.
- Entropy at 100, 200 and 298.15K: file (25.3, 53.2, 72.6), phonondb
  (22.5, 49.6, 68.6) and measured (24.1, 54.9, 81.3) J/(K mol).

So the review finding that the msd of the file is about 1.4 times too
large holds against the DFT, not against the measurements: the file fits
the heat capacity better above 80K. The curves are kept,
and `output/KOH_sg4_PotassiumHydroxide.ncmat` has the phonondb curves
instead, for comparison.

## Validation

No measured cross sections (EXFOR). Old and new file at 293.15 and 450K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the Cp of White et
al. (per mol of atoms) and the phonondb VDOS curves.

## Open issues

- H ordered (P2_1, as now) or disordered (P2_1/m): the latter changes
  Bragg by about 8% and would need a rename to KOH_sg11 (to go into
  FILE_NAMES.md once decided). For the maintainer.
- DFT positions give O-O 3.06 Aa against 3.33-3.35 Aa measured.
  Measured positions are wanted (open.json).
- VDOS of the file or of phonondb: neither fits the heat capacity near
  room temperature. Kept, for the maintainer.

## References

- J. A. Ibers, J. Kumamoto, R. G. Snyder, J. Chem. Phys. 33, 1164 (1960),
  https://doi.org/10.1063/1.1731351
- L. V. Gurvich et al., J. Phys. Chem. Ref. Data 26, 1031 (1997)
- D. Fallacara et al., J. Phys. Chem. C 125, 22328 (2021),
  https://doi.org/10.1021/acs.jpcc.1c06953
- A. Togo, phonondb, mp-626716,
  https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
