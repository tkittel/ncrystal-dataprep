# Mg2SiO4_sg62_MagnesiumSilicate

## Summary

- **Structure replaced**: the old file had a Rietveld refinement of
  Yamazaki and Toraya 1999 (COD 9015658), from a study of site occupancies
  in (Mg,Mn)2SiO4, with Si-O distances of 1.601-1.628 Aa (mean 1.614). It
  is their "e = 1" refinement. Their other one ("e = eo", COD 9014297) has
  Si-O 1.612-1.657 Aa (mean 1.635) and Uiso 0.006-0.008 Aa^2. The
  new file has the single-crystal X-ray refinement of Fujino et al. 1981
  (COD 9016385), converted from Pbnm to Pnma (62:abc): a=10.1902,
  b=5.9783, c=4.7534 Aa, Si-O 1.614-1.655 Aa (mean 1.636). Density from
  3.2195 to 3.2271 g/cm3. Bragg cross sections change by 1.4% on average.
  The first edge, (200), moves from 10.201 to 10.190 Aa.
- **uij added** for all 6 sites (anisotropy 0.20 to 0.67), shapes at 293K
  from the PBEsol calculation of phonondb (mp-2895).
- **Header**: mineral name, compatible entries (Takeuchi 1984 added),
  dead phonondb address, tool name and OCLIMAX authors fixed. The typo
  "orthorombic" reported in review is already fixed in the NCrystal
  sources used as input here.
- VDOS curves unchanged. They are 2-3% too soft against the measured
  entropy (the phonondb curves on NIMS MDR 1%), and the msd at 293K is within
  2-6% of the displacements of Fujino et al.

## Review of the existing file

| Source | a, b, c (Pnma) [Aa] | V [Aa^3] | Density | Si-O [Aa] | Mg-O [Aa] | Bragg, mean diff. to COD 9016385 |
| --- | --- | --- | --- | --- | --- | --- |
| COD 9016385 (Fujino et al. 1981, single crystal) | 10.1902 5.9783 4.7534 | 289.58 | 3.227 | 1.614-1.655 | 2.045-2.210 | |
| COD 9015658 (Yamazaki and Toraya 1999), old file | 10.2014 5.9835 4.7553 | 290.27 | 3.220 | 1.601-1.628 | 2.067-2.210 | 1.39% |
| COD 9013093 (Takeuchi 1984, 298K, single crystal) | 10.187 5.9771 4.7503 | 289.24 | 3.231 | 1.614-1.654 | 2.045-2.210 | 0.21% |
| mp-2895 (relaxed) | 10.183 5.9699 4.7509 | 288.81 | 3.236 | 1.617-1.658 | 2.041-2.207 | 0.45% |
| phonondb mp-2895 (PBEsol) | 10.2083 5.9901 4.7680 | 291.55 | | | | |
| new file | 10.1902 5.9783 4.7534 | 289.58 | 3.227 | 1.614-1.655 | 2.045-2.210 | 0.18% (0.00% without uij) |

The review finding is confirmed: the old Si-O distances are about 0.02
Aa short compared with every single-crystal refinement and with DFT. This
holds only for the "e = 1" refinement of Yamazaki and Toraya. Their "e =
eo" refinement (COD 9014297) has a mean of 1.635 Aa.
Other room temperature cells agree with Fujino's within 0.3% in volume:
Smyth and Hazen 1973 (COD 9000319) 290.3, Hazen 1976 (COD 9000535) 289.5
Aa^3, and the molar volume of Robie and Hemingway 1995 (43.65 cm3)
289.9 Aa^3. Fujino's refinement is used (it gives Ueq per site, and Takeuchi
1984 gives nearly the same structure, with anisotropic displacements).

The phase range (0 to the melting point at 2163K, i.e. 1890C) is kept.
NIST-JANAF has 2171K.

## Sources

- COD 9016385: K. Fujino, S. Sasaki, Y. Takeuchi, R. Sadanaga, Acta
  Cryst. B 37, 513 (1981). Synthetic forsterite, single crystal, X-rays.
  Cell and positions used, converted from Pbnm: (x,y,z) of Pnma are
  (y,z,x) of Pbnm.
- COD 9015658: S. Yamazaki, H. Toraya, J. Appl. Cryst. 32, 51 (1999).
  Old file, compared.
- COD 9013093: Y. Takeuchi, T. Yamanaka, N. Haga, M. Hirano, in
  "Materials Science of the Earth's Interior", ed. I. Sunagawa (1984), pp.
  191-231, 298K. Compared.
- COD 9007377: A. Kirfel et al., Phys. Chem. Miner. 32, 301 (2005),
  synchrotron single crystal. Not usable: U23 of O3 is -0.01044 Aa^2
  with U22=0.00599 and U33=0.00468, which is not positive definite, so
  NCrystal refuses the CIF (probably -0.00104, listed in
  UPSTREAM_ERRORS.md). Its cell (289.5 Aa^3) agrees.
- mp-2895 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-2895 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0995462c-07bb-441d-8ce3-833074139ad0.
  Mesh 9x13x17, no imaginary modes. Its setting differs from ours by z ->
  -z (with a shift), found by `phonons.match_setting`.
- NIST-JANAF table Mg-028: Cp and S.
- R. A. Robie, B. S. Hemingway, H. Takei, Am. Mineral. 67, 470 (1982), no
  DOI: Cp of synthetic single crystals of forsterite by adiabatic
  calorimetry, 5 to 380K. Abstract (p. 470): S(298.15K) = 94.11(10) J/(K
  mol), Debye temperature at 0K 768(15) K from the Cp from 6.3 to 13.8K
  (758K from the elastic constants). Its tables of measured points
  (Table 2, p. 472) and smoothed values (Table 5, p. 475) are not yet
  transcribed. Robie and Hemingway 1995 list the same entropy.
- M. Akaogi et al., Phys. Chem. Miner. 34, 169 (2007): no measurement of
  forsterite. Their S298 of forsterite (Table 6) is that of Robie et al.
  1982 and their Cp above 298K (Table 7) is taken from Jacobs and Oonk
  2001, so they add nothing here.
- EXFOR: no data. Searched (all processes, all energies) for
  `MG2SIO4|MG2-SI-O4|FORSTERITE|OLIVINE|MAGNESIUM.?SILICATE` (none), and
  for Mg and Si compound targets (`12-MG-CMP`, `14-SI-CMP`: only MgO-type
  and SiC data).

## Structure

Fujino's cell and representative positions, in Pnma:

| Site | x y z |
| --- | --- |
| Mg1 | 0 0 0 |
| Mg2 | 0.27739 1/4 0.99169 |
| Si | 0.09403 1/4 0.42645 |
| O1 | 0.09156 1/4 0.76594 |
| O2 | 0.44705 1/4 0.22164 |
| O3 | 0.16310 0.03304 0.27751 |

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Mg1 | 0.00372 0.00492 0.00727 | 0.67 |
| Mg2 | 0.00455 0.00546 0.00558 | 0.20 |
| Si | 0.00277 0.00392 0.00398 | 0.34 |
| O1 | 0.00324 0.00546 0.00630 | 0.61 |
| O2 | 0.00399 0.00492 0.00595 | 0.40 |
| O3 | 0.00402 0.00507 0.00712 | 0.57 |

They change the Bragg cross section by 0.18% on average.
`compare.check_uij` (d>0.8 Aa, 985 hkl) agrees to 1e-13. Negating the
off-diagonal uij of O gives deviations of up to 0.62.

## Dynamics

| | old file | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Mg at 293K [Aa^2] | 0.00574 | 0.00536 | 0.00525 | | 0.00563 (Fujino), 0.00677 (Takeuchi) |
| msd Si at 293K [Aa^2] | 0.00398 | 0.00367 | 0.00356 | | 0.00385, 0.00472 |
| msd O at 293K [Aa^2] | 0.00563 | 0.00530 | 0.00519 | | 0.00530, 0.00659 |
| mean energy Mg, Si, O [meV] | 38.8, 70.4, 60.1 | 39.6, 71.7, 61.0 | | | |
| S at 298.15K [J/(K mol atoms)] | 14.26 | 13.86 | | 13.75 | 13.59 (JANAF), 13.44 (Robie 1982, R&H) |
| Debye temperature at 0K [K] | 680 | 745 | | | 768(15) (Robie 1982, Cp 6.3-13.8K) |

The measured values are the means of Ueq over all atoms of an element
(Takeuchi: from the anisotropic displacements).
The phonopy column uses the 9x13x17 mesh and is about 1.7% low: converged
values (meshes 8x13x17 and 10x17x21 agree) are 0.00534, 0.00365 and
0.00528 Aa^2.
Kirfel et al. give 7-16% lower ones (temperature not stated).

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic) start
at 15 meV and are extrapolated as E^2 below. They are 2-3% too soft
against the JANAF entropy from 200 to 800K and give 11% too much heat
capacity at 100K. The phonondb curves on NIMS MDR are closer (1% and 6%).
Against the calorimetric Debye temperature of Robie et al. 1982 the file
is 11% low (too soft at the lowest energies), the phonondb curves 3%
low, within twice its uncertainty. Their entropy at 298.15K, which Robie
and Hemingway 1995 list, is the one already compared (file +6.1%,
phonondb +3.1%). The difference is small, and the msd of the file agrees
best with Fujino et al., so the curves are kept for now. The measured
points of Robie et al. from 5K (not yet transcribed) would test both
curves below 100K, where NIST-JANAF gives no values.
`output/Mg2SiO4_sg62_MagnesiumSilicate_phonondb.ncmat` has the phonondb
curves instead, for comparison.

## Validation

No measured cross sections (EXFOR). Old and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 600K: from there Cv is
below Cp, and the two sets of curves differ by at most 0.3% up to 1000K)
and entropy (to 2100K) against NIST-JANAF, of the msd of each element
(Ueq averaged over its sites by multiplicity) against Fujino et al. 1981
and Takeuchi et al. 1984 (single crystals, X-rays, room temperature), and
of the phonon spectra, with the phonondb variant
(`output/Mg2SiO4_sg62_MagnesiumSilicate_phonondb.ncmat`) as an extra data
file, and the summary of `results/summary.md`. The publication of
Takeuchi et al. is on crystallography at high temperatures, but only its
COD entry at 298K is in `input/`.

## Open issues

- VDOS curves of the file or of the phonondb entry on NIMS MDR (about 2%
  apart in phonon energy): for the maintainer, low priority. The
  phonondb curves are closer to the Debye temperature at 0K of Robie et
  al. 1982 (745 against 768(15) K, file 680K).
- The heat capacity of Robie et al. 1982 (Tables 2 and 5) is to be
  transcribed and compared from 5 to 380K.
- Kirfel et al. 2005 (UPSTREAM_ERRORS.md): paper not checked.
- Melting point: 2163K (header) against 2171K (NIST-JANAF).

## References

- K. Fujino, S. Sasaki, Y. Takeuchi, R. Sadanaga, Acta Cryst. B 37, 513
  (1981), https://doi.org/10.1107/S0567740881003506, COD 9016385.
- S. Yamazaki, H. Toraya, J. Appl. Cryst. 32, 51 (1999),
  https://doi.org/10.1107/S0021889898010206, COD 9015658.
- Y. Takeuchi, T. Yamanaka, N. Haga, M. Hirano, in Materials Science of
  the Earth's Interior, ed. I. Sunagawa (1984), pp. 191-231, COD 9013093.
- A. Kirfel, T. Lippmann, P. Blaha, K. Schwarz, D. F. Cox, K. M. Rosso
  and G. V. Gibbs, Phys. Chem. Miner. 32, 301 (2005),
  https://doi.org/10.1007/s00269-005-0468-5, COD 9007377.
- R. A. Robie, B. S. Hemingway, H. Takei, Heat capacities and entropies
  of Mg2SiO4, Mn2SiO4, and Co2SiO4 between 5 and 380 K, Am. Mineral. 67,
  470 (1982).
- M. Akaogi, H. Takayama, H. Kojitani, H. Kawaji, T. Atake, Phys. Chem.
  Miner. 34, 169 (2007), https://doi.org/10.1007/s00269-006-0137-3
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Mg-028.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2895,
  https://mdr.nims.go.jp/datasets/0995462c-07bb-441d-8ce3-833074139ad0
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
