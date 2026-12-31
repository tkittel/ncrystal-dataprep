# PbO-alpha_sg129_Litharge

## Summary

- **Structure replaced**: the file of NCrystal 4.4.6 had the cell and
  positions of Leciejewicz 1961 (COD 2310434, a=3.96, c=5.01 Aa).
  `results/` has the single crystal X-ray refinement of Boher et al. 1985 at 295K (COD
  9012701): a=3.9744, c=5.0219 Aa, Pb z=0.2356, moved from the origin
  choice 1 of the CIF to the origin choice 2 of NCrystal 4.4.6 (129:2, used
  as an example of a setting by tests/scripts/ncmat2hkl2.py). Volume +1.0%, density
  from 9.4358 to 9.3453 g/cm3, Bragg cross sections 0.94% different on
  average.
- **uij added** for both sites (Pb anisotropy 0.06, O 0.74, O displaced
  most along c), shapes at 293K from phonondb (mp-19921, PBEsol).
- **Header**: phase range corrected (stable up to 762K, NIST-JANAF, and
  slightly distorted below 208K), mp-19921 dropped from the
  compatible entries (c 4.7% longer), COD 9012700 and 9012697 added, dead
  phonondb address, tool name and OCLIMAX authors fixed, a note on the
  VDOS curves.
- **VDOS curves unchanged** (policy of this batch). Their msd at 293K is
  too large (Pb 0.0236, O 0.0276 Aa^2, against 0.0185 and 0.0236 from
  neutron diffraction), as NCrystal extrapolates them from 1.5 meV to too
  many modes below 2 meV.
- **Proposed** (`output/PbO-alpha_sg129_Litharge_phonondb.ncmat`, a
  decision for the maintainer): the curves of phonondb at NIMS, not
  scaled. Nearly the same curves above 2 meV, msd Pb 0.0178, O 0.0208 Aa^2, and entropy
  closer to JANAF (2.6% instead of 5.5% in phonon energy at 298K).

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Pb-O [Aa] | Bragg, mean diff. to COD 9012701 |
| --- | --- | --- | --- | --- | --- |
| COD 9012701 (Boher 1985, X-ray single crystal, 295K) | 3.9744 5.0219 | 79.33 | 9.345 | 2.313 | |
| COD 9012700 (Boher 1985, X-ray in cryostat, 295K) | 3.9744 5.0220 | 79.33 | 9.345 | 2.312 | 0.05% |
| COD 9012697 (Boher 1985, neutron, 300K, Cmma setting) | 3.9777 5.0259 | 79.52 | 9.322 | 2.312 | 0.29% |
| COD 2310434 (Leciejewicz 1961, neutron), NCrystal 4.4.6 | 3.96 5.01 | 78.57 | 9.436 | 2.309 | 0.94% |
| mp-19921 (relaxed) | 3.9995 5.2598 | 84.14 | 8.811 | 2.326 | 3.47% |
| phonondb mp-19921 (PBEsol) | 3.9890 5.0528 | 80.40 | | | |
| `results/` | 3.9744 5.0219 | 79.33 | 9.345 | 2.313 | 0.28% (0.00% without uij) |

The review finding is confirmed: the 1961 cell is 0.36% (a) and 0.24%
(c) smaller than all three refinements of Boher et al., which agree
within 0.1%. The four-circle single crystal refinement (COD 9012701) is
used. The CIF has origin choice 1 (O at 0,0,0), the file keeps the
origin choice 2 of NCrystal 4.4.6 (positions shifted by 1/4,-1/4,0). The
DFT cell of mp-19921 is far too long along c (lone pair layers), so it
is no longer listed.

The header of NCrystal 4.4.6 said the phase transforms into beta-PbO "around
763-873K". NIST-JANAF (table O-005) has the red (alpha) to yellow (beta)
transition at 762K. Below 208K alpha-PbO is slightly distorted
(incommensurately modulated, from the title of Moreau et al. 1989, and Boher
et al. 1985 describe a ferroelastic transition). The header says so, the
file describes the tetragonal phase. Risold et al. 1998 is kept as
reference.

Review findings, checked: the msd of Pb in NCrystal 4.4.6 (0.0236 Aa^2) is 1.37 times
the phonopy value of phonondb (0.0172), 1.55 times Boher's X-ray Uiso
(0.0152) and 1.27 times his neutron Ueq (0.0185). The X-ray Uiso of O
(0.0101) is far below the neutron value (0.0236). The neutron values are
more reliable for O.

## Sources

- COD 9012701, 9012700, 9012697: P. Boher, P. Garnier, J. R. Gavarri, A.
  W. Hewat, J. Solid State Chem. 57, 343 (1985). Structure from 9012701.
  Displacements: X-ray Uiso Pb 0.0152, O 0.01013, and neutron (300K) Ueq Pb
  0.0185, O 0.0236 Aa^2 (Pb nearly isotropic, O U33 0.0342 against U11
  0.0184).
- COD 2310434: J. Leciejewicz, Acta Cryst. 14, 1304 (1961),
  https://doi.org/10.1107/S0365110X61003892. NCrystal 4.4.6.
- mp-19921 (CC BY 4.0): CIF. The Materials Project has no phonons for it.
- phonondb mp-19921 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b.
  Mesh 21x21x17. A TA branch along [110] is imaginary (lowest -0.04 THz),
  so the msd does not converge with the mesh: with freq_min 0.05 THz,
  meshes 24 to 40 give Pb 0.0172-0.0175 and O 0.0200-0.0204 Aa^2.
- NIST-JANAF table O-005 (red PbO): Cp and S, transition at 762K.
- J. Moreau, J. M. Kiat, P. Garnier, G. Calvarin, Phys. Rev. B 39, 10296
  (1989), "Incommensurate phase in lead monoxide alpha-PbO below 208 K":
  title only.
- EXFOR: no PbO data. Searched (all processes) for
  `PBO|PB-O|LEAD.?OX|LITHARGE` and `82-PB-CMP`.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K:

| Site | U11=U22, U33 (U12=U13=U23=0) | Anisotropy | Measured (Boher, neutron, 300K) |
| --- | --- | --- | --- |
| Pb (2c, 4mm) | 0.01759, 0.01654 | 0.06 | 0.0187, 0.0180 |
| O (2a, -4m2) | 0.01515, 0.02994 | 0.74 | 0.0184, 0.0342 |

The shapes agree with the neutron values. `compare.check_uij` (d>0.5 Aa,
1202 hkl) agrees to 4e-14. With U11 and U33 of O swapped the deviation is
6.

## Dynamics

| | NCrystal 4.4.6 | proposed (phonondb) | measured |
| --- | --- | --- | --- |
| msd Pb at 293K [Aa^2] | 0.0236 | 0.0178 | 0.0185 (neutron), 0.0152 (X-ray) |
| msd O at 293K [Aa^2] | 0.0276 | 0.0208 | 0.0236 (neutron), 0.0101 (X-ray) |
| mean energy Pb, O [meV] | 10.9, 41.8 | 11.3, 42.3 | |
| S at 298.15K [J/(K mol atoms)] | 34.53 | 33.80 | 33.16 (JANAF) |
| phonon energies from S, 100/298/700K | +8.8/+5.5/-2.8% | +6.4/+2.6/-5.8% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of NCrystal 4.4.6 and those of phonondb at NIMS are nearly the
same above 2 meV. Those of NCrystal 4.4.6 start at 1.5 meV with a density that NCrystal
extrapolates as E^2 to twice as many modes below 2 meV as phonondb has,
which gives the large msd. The phonondb curves agree with the neutron
displacements within 12% and with the entropy within 3% near room
temperature. The entropy implies phonon energies that fall by 12% from
100 to 700K, and Cv is 11 to 14% below Cp from 500 to 700K: strong
anharmonicity, which no harmonic curve can follow. The proposed file has
the phonondb curves unscaled.

## Validation

No measured cross sections (EXFOR). The files of NCrystal 4.4.6,
`results/` and `output/` (proposed) at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (100 to 300K: from 200K Cp
exceeds Cv of both candidates by more than they differ) and entropy (to
762K) against NIST-JANAF O-005, of the msd (Ueq) and uij of Pb and O
against the neutron refinement of Boher et al. 1985 at 300K (COD 9012697,
no uncertainties in the CIF, the X-ray Uiso at 295K on request), and of
the phonon spectra, with the phonondb variant as an extra data file, and
the summary of `results/summary.md`. No heat capacities below 100K and no
measured phonon spectra are in `input/`, so they are not shown.

## Open issues

- Decision: replace the VDOS curves by those of phonondb at NIMS
  (`output/PbO-alpha_sg129_Litharge_phonondb.ncmat`, question in
  `open.json`).
- The full text of Boher et al. 1985 was not read:
  the temperature series of displacements and the low temperature phase.

## References

- P. Boher, P. Garnier, J. R. Gavarri, A. W. Hewat, J. Solid State Chem.
  57, 343 (1985), https://doi.org/10.1016/0022-4596(85)90197-5, COD
  9012701.
- J. Leciejewicz, Acta Cryst. 14, 1304 (1961),
  https://doi.org/10.1107/S0365110X61003892, COD 2310434.
- J. Moreau, J. M. Kiat, P. Garnier, G. Calvarin, Phys. Rev. B 39, 10296
  (1989), https://doi.org/10.1103/PhysRevB.39.10296
- D. Risold, J.-I. Nagata, R. O. Suzuki, J. Phase Equilib. 19, 213
  (1998), https://doi.org/10.1361/105497198770342238
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-005.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-19921,
  https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
