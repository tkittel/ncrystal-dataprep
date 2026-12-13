# MgO2H2_sg164_MagnesiumHydroxide

## Summary

- **Structure unchanged** (Catti et al. 1995, COD 9006330, neutron powder
  at ambient pressure: a=3.14979, c=4.7702 Aa, O z=0.2203, H z=0.413, H
  on the 3-fold axis).
- **uij added** for H only, as measured (same entry; anisotropy 1.00).
  Mg and O were refined isotropically, so they get none (noted in the
  header). Mean difference of the Bragg cross sections to the old file
  3.0% (293K).
- **Header**: title (brucite), phase range corrected ("0 to 623K" ->
  decomposes into MgO and water vapour at about 540K under 1 bar of water
  vapour, NIST-JANAF), all authors, journal and the DOI of the reference
  added (it had none), dead phonondb address replaced, OCLIMAX authors
  fixed, a note that the VDOS curves are too soft.
- **VDOS curves unchanged** (policy of this batch), but too soft: msd at
  293K H 0.064, O 0.0102, Mg 0.0094 Aa^2 against 0.031 (Ueq), 0.0053 and
  0.0055 (Uiso) of Catti; the JANAF entropy implies phonon energies
  2.4-4.8% higher (100-500K).
- **Nothing proposed**: the phonondb calculations (P-3m1 and C2) are
  unstable. With the imaginary modes left out they are better than the old
  curves in every check (entropy within 1.8%, msd 14-25% lower), so
  `output/MgO2H2_sg164_MagnesiumHydroxide_phonondb.ncmat` could serve as an
  interim replacement, if the maintainer wants one. The Materials Project
  has no phonons for brucite.

## Review of the existing file

At 293.15K, all with the dynamics of the new file:

| Source | a, c [Aa] | V [Aa^3] | Density | Mg-O, O-H [Aa] | Bragg, mean diff. to COD 9006330 |
| --- | --- | --- | --- | --- | --- |
| COD 9006330 (Catti 1995, neutron powder), new file | 3.1498 4.7702 | 40.99 | 2.3628 | 2.100, 0.919 | |
| old file (same structure, no uij) | 3.1498 4.7702 | 40.99 | 2.3628 | 2.100, 0.919 | 3.04% |
| COD 2101438 (Desgranges 1996, neutron, 298K, H split) | 3.148 4.779 | 41.01 | 2.3612 | 2.097, 0.956 | 1.91% |
| COD 2101439 (Desgranges 1996, neutron, 70K, H split) | 3.145 4.740 | 40.60 | 2.3851 | 2.093, 0.957 | 2.35% |
| COD 1000054 (Zigan and Rothbauer 1967) | 3.142 4.766 | 40.75 | 2.3767 | 2.099, 0.995 | 2.97% |
| mp-30247 (relaxed, 3x larger cell, H off the axis) | 5.4438 4.6131 | 78.77 | 2.4590 | 2.090, 0.964 | 5.29% |

![Structures compared](results/plots/structures.svg)

The structure is kept. The Desgranges 1996 entries put H on a 3-fold
split site (6i), but give no occupancy (it must be 1/3) and no
displacements, so NCrystal can not load them as they are
(`UPSTREAM_ERRORS.md`); `plots.py` adds the occupancy and loads them in
permissive mode for the comparison. The compatible entries are kept (COD
1000054, mp-30247).

Review findings, checked:

- H msd 1.7-2x Catti 1995: confirmed (0.0638 against Ueq 0.0314, i.e. 2.0x;
  O and Mg 1.9x and 1.7x their Uiso).
- Unstable DFT: confirmed for the current phonondb (P-3m1: 1572 imaginary
  modes, lowest -5.48 THz; C2: 1764, -5.52 THz).
- Catti DOI: it was missing. 10.1007/BF00202300 (Phys. Chem. Minerals 22,
  200, 1995), checked against the title and authors (Semantic Scholar).
- The phase range "0 to 623K" is not supported by NIST-JANAF: from tables
  H-057, Mg-008 and H-064, the Gibbs energy of Mg(OH)2 -> MgO + H2O(g)
  (1 bar) is zero at 542K (`review.decomposition_temperature`).

## Sources

- COD 9006330: M. Catti, G. Ferraris, S. Hull, A. Pavese, Phys. Chem.
  Minerals 22, 200 (1995), neutron powder, at ambient pressure (the
  temperature is not given in COD). Structure and H uij used. Ueq H
  0.0314, Uiso O 0.0053, Mg 0.0055 Aa^2.
- COD 2101438, 2101439: L. Desgranges et al., Acta Cryst. B 52, 82 (1996),
  https://doi.org/10.1107/S0108768195008275, neutron, 298 and 70K.
- COD 1000054: F. Zigan, R. Rothbauer (1967).
- mp-30247 (CC BY 4.0): CIF.
- phonondb mp-30247 (P-3m1, A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
- phonondb mp-626143 (C2):
  https://mdr.nims.go.jp/datasets/fd71244d-b8f1-48b8-908c-21e598d29d8b
- NIST-JANAF tables H-057 (Mg(OH)2), Mg-008 (MgO), H-064 (H2O gas).

The phonopy analyses symmetrise the force constants and leave modes below
0.5 THz out of the msd (without, the thermal displacements fail; 0.03% of
the modes lie between 0.05 and 0.5 THz).

## Structure

**uij** of H (Aa^2, CIF convention): U11=U22 0.04192, U33 0.01039, U12
0.02096, U13=U23=0 (2d, 3m.), anisotropy 1.00. `compare.check_uij` (d>0.5
Aa, 681 hkl) agrees to 6e-13; with U11 and U33 of H swapped the deviation
is 150.

## Dynamics

| | old file | phonondb P-3m1 | phonondb C2 | measured (Catti) |
| --- | --- | --- | --- | --- |
| msd H at 293K [Aa^2] | 0.0638 | 0.0546 | 0.0527 | 0.0314 (Ueq) |
| msd O at 293K [Aa^2] | 0.0102 | 0.0077 | 0.0077 | 0.0053 (Uiso) |
| msd Mg at 293K [Aa^2] | 0.0094 | 0.0071 | 0.0070 | 0.0055 (Uiso) |
| phonon energies from S, 100-500K | +2.4 to +4.8% | -1.7 to +0.7% | -1.8 to +0.7% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves (phonondb of 2015 and OCLIMAX) start at 11 meV. Both
current phonondb calculations give nearly the same curves and agree with
the JANAF entropy, but their msd are still 1.3-1.7x the measured ones
(which are from a powder refinement and themselves uncertain), and they
leave out many imaginary modes.

## Validation

No measured total cross sections compared. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity (H-057).

## Open issues

- Decision: keep the old curves, or use the phonondb curves
  (`output/..._phonondb.ncmat`) as an interim replacement.
- A stable phonon calculation, or INS data, would settle the dynamics
  (`PAPERS_WANTED.md`).
- The ADPs of Desgranges 1996 (single crystal, 298K) would be better
  measured values than the powder ones of Catti; they are not in COD.

## References

- M. Catti, G. Ferraris, S. Hull, A. Pavese, Phys. Chem. Minerals 22, 200
  (1995), https://doi.org/10.1007/BF00202300, COD 9006330.
- L. Desgranges et al., Acta Cryst. B 52, 82 (1996),
  https://doi.org/10.1107/S0108768195008275, COD 2101438.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), tables
  H-057, Mg-008, H-064.
- A. Togo, phonondb, mp-30247,
  https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
