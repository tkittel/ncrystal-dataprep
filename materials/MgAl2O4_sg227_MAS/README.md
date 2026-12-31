# MgAl2O4_sg227_MAS

## Summary

- **uij added** for Al (16d, anisotropy 0.29) and O (32e, 0.19), shapes
  at 293K from phonondb (PBEsol phonons of mp-3536). Mg (8a, -43m) is
  cubic. Bragg cross sections change by 0.05% on average.
- Al and O listed at the representative positions of COD 9005767,
  (5/8,5/8,5/8) and (u,u,u) with u=0.3873, instead of the equivalent
  (1/8,1/8,5/8) and (.1127,.1127,.3873). Cell and structure unchanged.
- Header: COD 5000120 removed from the compatible structures (it is not),
  note on Mg-Al inversion, full reference with all authors, dead phonondb
  address replaced, tool name dropped, OCLIMAX reference fixed.
- VDOS curves unchanged (checked against phonondb, NIST-JANAF and measured
  displacements).
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

Confirmed: COD 5000120 (Yamanaka 1983, "Thermal movement of atoms in the
spinel structure", a=8.2065 Aa, u=0.3855) is not compatible: Bragg cross
sections 5.9% apart, the cell 1.6% larger than the room temperature
measurements (8.080-8.085 Aa). It is the 1660C structure of Table 1 of
the paper (a=8.2065(12) Aa, u=0.3855(1)). The cited source is fine: Ishii, Hiraishi
and Yamanaka 1982 (COD 9005767), the stoichiometric MgO.Al2O3 sample of
their solid solution study, a=8.0806 Aa, u=0.3873 (origin choice 1),
density 3.5818 g/cm3 (the CIF has 3.582). The anisotropic U of that CIF
(0.076-0.110 Aa^2) are exactly 10 times the U from the 20C beta of
Yamanaka 1983, Table 1 (same a and u, before TDS correction), with the sign
of U12 of O flipped: listed in UPSTREAM_ERRORS.md, not used. The phase range 0 to
2408K agrees with NIST-JANAF (melting at 2408K).

## Sources

- COD 9005767, 5000120, 9007115, 9001364 (CC0), mp-3536 structure and
  phonon DOS (CC BY 4.0, Materials Project).
- phonondb mp-3536 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
- NIST-JANAF table Al-089 (MgAl2O4, crystal), Cp per mol of MgAl2O4.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'MGAL2O4|MG-AL2-O4|SPINEL|MGAL|MGO.?AL2O3'`,
  `'MG-AL|AL2O4|AL2-O4|MGO.AL|ALUMINATE'`, `'12-MG-CMP'`, `'13-AL-CMP'`.
  None on spinel.

## Structure

Normal spinel (Fd-3m, origin choice 1): Mg 8a (0,0,0), Al 16d
(5/8,5/8,5/8), O 32e (u,u,u), u=0.3873, a=8.0806 Aa. Bragg cross sections
of the structures compared (CIF files with their own uij shapes, where
given, and the dynamics of the new file):

| Entry | a [Aa] | u (origin 1) | Inversion | Mean difference to COD 9005767 |
| --- | --- | --- | --- | --- |
| new file | 8.0806 | 0.3873 | 0 | 0.06% (uij) |
| old file | 8.0806 | 0.3873 | 0 | 0.01% |
| COD 9007115 (Carbonin et al. 2002, X-ray, 298K) | 8.0849 | 0.38699 | 0.24 | 2.14% |
| COD 9001364 (Peterson et al. 1991, neutron, 293K) | 8.08435 | 0.38648 | 0.32 | 2.67% |
| mp-3536 (DFT) | 8.0804 | 0.38872 | 0 | 1.16% |
| COD 5000120 (Yamanaka 1983) | 8.2065 | 0.3855 | 0 | 5.94% |

![Structures compared](results/plots/structures.svg)

COD 9007115 and 9001364 have the same cell (within 0.05%) and O position,
but measured inversion (Mg and Al exchanged on part of the sites). Treated
as normal spinels their Bragg cross sections are 0.41% and 0.77% from COD
9005767, and Ishii's structure with inversion 0.24 is 1.95% from it: the
differences are the inversion. They are not listed as compatible
(different site occupancies). The header notes them instead. Only mp-3536
is listed. Inversion depends on the thermal history of a sample. The
file describes the ordered, normal spinel.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 17x17x17, no
imaginary modes, phonondb in origin choice 2, mapped with
`phonons.match_setting`):

| Site | U11=U22=U33 | U12=U13=U23 | msd per axis | Anisotropy |
| --- | --- | --- | --- | --- |
| Al 16d (-3m) | 0.003349 | -0.000326 | 0.00270 [111], 0.00368 | 0.29 |
| O 32e (3m) | 0.003969 | -0.0002561 | 0.00346 [111], 0.00423 | 0.19 |

Both move least along the 3-fold axis. The effect on Bragg scattering is
small (0.05%):

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 1149 hkl) with an independent sum over all atoms with
transformed uij: they agree to 1e-13. Negating the off-diagonal uij of O
gives deviations of up to 0.38.

## Dynamics

The VDOS curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic)
agree with those of the phonondb entry on NIMS MDR, but the file is a little
softer:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Mg | 0.00472 | 0.00436 | 0.00428 Aa^2 | 45.36 | 45.68 meV |
| Al | 0.00365 | 0.00342 | 0.00335 Aa^2 | 51.43 | 51.72 meV |
| O | 0.00435 | 0.00404 | 0.00397 Aa^2 | 61.82 | 62.16 meV |

The phonopy column (mesh 17x17x17) is not converged: extrapolated in
1/mesh it equals the phonondb curve column.

![VDOS](results/plots/vdos.svg)

Measured Uiso at room temperature: Carbonin et al. (X-ray) Mg 0.0049, Al
0.0050, O 0.0079, and Peterson et al. (neutron) 0.0030, 0.0089, 0.0067 Aa^2,
both on inverted samples (tetrahedral and octahedral sites with mixed
occupancy). They scatter around both curves:

![msd](results/plots/msd.svg)

The curves are kept. `output/MgAl2O4_sg227_MAS_phonondb.ncmat` has the
phonondb curves instead, for comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
7). At 100, 200 and 298K the file is +10.8%, +3.8% and +1.1% off, the
phonondb curves +8.3%, +3.1% and +0.8%: both a little soft at low
temperatures, the file slightly more:

![Heat capacity](results/plots/heatcapacity.svg)

No measured cross sections (EXFOR). Old and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF (to
500K: above about 480K Cv is below Cp, and the two sets of curves differ
by at most 0.1% up to 1000K), of the msd of each element against the Uiso
of Carbonin et al. 2002 (X-ray, 298K) and Peterson et al. 1991 (neutron,
293K), both of inverted spinels (the cation sites have mixed occupancy, so
their Uiso are only roughly those of Mg and Al), and of the phonon spectra,
with the phonondb variant (`output/MgAl2O4_sg227_MAS_phonondb.ncmat`) as an
extra data file, and the summary of `results/summary.md`. No entropy plot:
the NIST-JANAF entropy includes 8.075 J/(K mol) at 0K (cation disorder).

## Open issues

- The file is a normal spinel, but real crystals have some inversion, which
  changes Bragg cross sections by about 2%. A decision for the
  maintainer whether a note is enough (it is in the header).
- The file name uses an acronym (FILE_NAMES.md).

## References

- M. Ishii, J. Hiraishi, T. Yamanaka, Phys. Chem. Miner. 8, 64 (1982),
  https://doi.org/10.1007/BF00309015, COD 9005767.
- T. Yamanaka, J. Mineral. Soc. Japan 16, 221 (1983),
  https://doi.org/10.2465/gkk1952.16.221, COD 5000120.
- P. Carbonin, F. Martignago, G. Menegazzo, A. Dal Negro, Phys. Chem.
  Miner. 29, 503 (2002), https://doi.org/10.1007/s00269-002-0262-6,
  COD 9007115.
- R. C. Peterson, G. A. Lager, R. L. Hitterman, Am. Mineral. 76, 1455
  (1991), COD 9001364.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3536,
  https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
