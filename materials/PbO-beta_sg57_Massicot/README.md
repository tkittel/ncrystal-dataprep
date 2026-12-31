# PbO-beta_sg57_Massicot

## Summary

- **Structure replaced**: the file of NCrystal 4.4.6 had the cell and
  positions of Kay 1961 (COD 2311040), whose c axis (4.775 Aa) is 0.5%
  longer than in all later work. `results/` has the neutron Rietveld
  refinement of Hill 1985
  (COD 9007710): a=5.8931, b=5.4904, c=4.7528 Aa (Pbcm, 57:abc). Volume
  -0.4%, density from 9.6024 to 9.6413 g/cm3. Bragg cross sections change
  by 1.6% on average. The first edge, (100), stays at 11.79 Aa.
- **uij added** for both sites (Pb anisotropy 0.37, O 0.70), shapes at
  293K from the PBEsol calculation of phonondb (mp-20878).
- **Header**: phase range corrected (beta-PbO is the high temperature
  form, stable from 762K to the melting point at 1159K, metastable below),
  mp-20878 dropped from the compatible entries (its relaxed cell is 5.4%
  larger in volume), dead phonondb address, tool name and OCLIMAX authors
  fixed.
- VDOS curves unchanged. They agree with the measured entropy within 2%
  in phonon energy (100 to 300K). The msd at 293K is 7-12% above the displacements of
  Hill.

## Review of the existing file

| Source | a, b, c [Aa] | V [Aa^3] | Density | Pb-O [Aa] | Bragg, mean diff. to COD 9007710 |
| --- | --- | --- | --- | --- | --- |
| COD 9007710 (Hill 1985, neutron powder) | 5.8931 5.4904 4.7528 | 153.78 | 9.641 | 2.221-2.481 | |
| COD 2311040 (Kay 1961, neutron), NCrystal 4.4.6 | 5.891 5.489 4.775 | 154.40 | 9.602 | 2.214-2.487 | 1.57% |
| COD 2310433 (Leciejewicz 1961, neutron) | 5.876 5.476 4.743 | 152.62 | 9.715 | 2.165-2.498 | 3.91% |
| mp-20878 (relaxed) | 6.1014 5.6211 4.7283 | 162.16 | 9.143 | 2.232-2.474 | 5.55% |
| phonondb mp-20878 (PBEsol) | 5.9148 5.5215 4.7155 | 154.00 | | | |
| `results/` | 5.8931 5.4904 4.7528 | 153.78 | 9.641 | 2.221-2.481 | 0.12% (0.22% without uij) |

The review finding is confirmed: Kay's c is 0.47% above Hill's, while a
and b agree within 0.04%. The positions of NCrystal 4.4.6 are a symmetry
equivalent of Kay's. Hill's refinement (with anisotropic displacements) supersedes both 1961
studies. The DFT cell of mp-20878 is
much too large along a and b (lone pair layers), so it is no longer
listed as compatible, but Kay's entry is.

The header of NCrystal 4.4.6 said the phase "exists at higher temperatures
and pressures", melts "around ~1100K" and turns into alpha-PbO below
"763-873K". NIST-JANAF (tables O-005 and O-006) has the red (alpha) to
yellow (beta) transition at 762K and the melting point at 1159K. Its
reference (Risold et al. 1998) is kept. Below 762K beta-PbO is metastable
(Delta_fG at 298K: alpha -189.28, beta -188.65 kJ/mol), but it persists at
room temperature and is the mineral massicot. The header of `results/`
says so.

## Sources

- COD 9007710: R. J. Hill, Acta Cryst. C 41, 1281 (1985). Synthetic PbO,
  neutron powder, room temperature. Cell and positions used.
- COD 2311040: M. I. Kay, Acta Cryst. 14, 80 (1961),
  https://doi.org/10.1107/S0365110X61000309. NCrystal 4.4.6, compared.
- COD 2310433: J. Leciejewicz, Acta Cryst. 14, 66 (1961),
  https://doi.org/10.1107/S0365110X61000176. Compared.
- mp-20878 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-20878 (A. Togo, PBEsol, Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/b6ebd37d-2db1-4e84-bd23-a7ac956f39ad.
  Mesh 15x15x17, 16 slightly imaginary modes (lowest -0.089 THz),
  ignored. They lie on the lowest TA branch, so the msd does not converge:
  Pb 0.0141 to 0.0179 Aa^2 depending on mesh and freq_min. Its setting differs from Hill's by x,y -> -x,-y (with a shift),
  found by `phonons.match_setting`.
- NIST-JANAF table O-006 (yellow PbO): Cp and S.
- EXFOR: no PbO data. Searched (all processes, all energies) for
  `PBO|PB-O|LEAD.?OX|MASSICOT|LITHARGE` (16 subentries, none a PbO total
  cross section), `82-PB-CMP` (none) and lead oxide total cross sections
  below 1 eV (none).

## Structure

Hill's cell and representative positions (Pb at 0.2297, -0.0116, 1/4 and
O at -0.1347, 0.0917, 1/4. NCrystal lists them as .9884 and .8653):

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K in Hill's setting:

| Site | U11 U22 U33 U12 (U13=U23=0) | msd per axis | Anisotropy |
| --- | --- | --- | --- |
| Pb | 0.01802 0.01628 0.01417 -0.00285 | 0.01417 0.01417 0.02013 | 0.37 |
| O | 0.02212 0.01745 0.01128 0.00245 | 0.01128 0.01640 0.02317 | 0.70 |

Hill refined anisotropic displacements too (Pb 0.01513 0.01329 0.01224
-0.00229, O 0.01619 0.01665 0.01053 -0.00016). For Pb the shapes agree
(anisotropy 0.36, same sign of U12), but for O Hill's are flatter in the
ab-plane. The Bragg cross sections with Hill's uij and with those of
phonondb differ by 0.12% on average, so the choice hardly matters. The
phonondb shapes are used, as for the other materials.

`compare.check_uij` (d>0.8 Aa, 540 hkl) agrees to 3e-14. Negating the
off-diagonal uij of O gives deviations of 0.5.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Pb at 293K [Aa^2] | 0.01511 | 0.01554 | 0.01616 | | 0.01355 (Hill, Ueq) |
| msd O at 293K [Aa^2] | 0.01543 | 0.01595 | 0.01695 | | 0.01444 (Hill, Ueq) |
| mean energy Pb, O [meV] | 10.61, 40.31 | 10.68, 40.50 | | | |
| S at 298.15K [J/(K mol atoms)] | 34.73 | 34.61 | | 34.30 | 34.35 (JANAF) |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of the file and of the phonondb entry at NIMS are nearly the
same. Both are 1-2% too soft against the JANAF entropy (100-300K), and
Cv agrees with Cp within 2.5% up to 300K (at higher temperatures Cp
exceeds Cv, as expected). The msd of the file is 7-12% above Hill's Ueq,
which come from a powder refinement and are less certain than the
entropy. The curves are kept.
`output/PbO-beta_sg57_Massicot_phonondb.ncmat` has the phonondb curves
instead, for comparison.

## Validation

No measured cross sections (EXFOR). The files of NCrystal 4.4.6 and
`results/` at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 300K, where Cp - Cv
exceeds the differences between the candidates) and entropy against
NIST-JANAF O-006, of the msd (Ueq) and uij of Pb and O against Hill 1985
(COD 9007710, room temperature taken as 293K, no uncertainties in the CIF),
and of the phonon spectra, with the phonondb variant as an extra data file,
and the summary of `results/summary.md`.

## Open issues

- The JANAF Cp and S of yellow PbO below 762K are for the metastable
  phase. Their source data were not checked.
- No measurements of the phonons of beta-PbO were looked for beyond
  EXFOR.

## References

- R. J. Hill, Acta Cryst. C 41, 1281 (1985),
  https://doi.org/10.1107/S0108270185007454, COD 9007710.
- M. I. Kay, Acta Cryst. 14, 80 (1961),
  https://doi.org/10.1107/S0365110X61000309, COD 2311040.
- J. Leciejewicz, Acta Cryst. 14, 66 (1961),
  https://doi.org/10.1107/S0365110X61000176, COD 2310433.
- D. Risold, J.-I. Nagata, R. O. Suzuki, J. Phase Equilib. 19, 213
  (1998), https://doi.org/10.1361/105497198770342238
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), tables
  O-005 and O-006.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-20878,
  https://mdr.nims.go.jp/datasets/b6ebd37d-2db1-4e84-bd23-a7ac956f39ad
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
