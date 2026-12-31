# ZrO2_sg14_Zirconia

## Summary

- **Cell and citation replaced**: the file of NCrystal 4.4.6 cited Whittle
  et al. 2006 (COD 1528984), a study of cesium tungstate pyrochlores in
  which ZrO2 is a by-phase. Its positions are exactly those of the neutron
  refinement of Howard et al. 1988 (COD 9016714), with a slightly
  different cell. The proposed file has Howard's cell and positions and
  cites it: a=5.1505, b=5.2116, c=5.3173 Aa, beta=99.23 (P2_1/c, 14:b1).
  Volume +0.19%, density from 5.8203 to 5.8094 g/cm3. Bragg cross sections
  change by 0.34% on average.
- **uij added** for all 3 sites (Zr anisotropy 0.14, O1 1.24, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-2858).
- **Header**: mineral name, phase range (to about 1440-1480K, was 1443K),
  compatible entries (Suzuki-Muresan et al. 2010 added), dead phonondb
  address, tool name and OCLIMAX authors fixed.
- VDOS curves unchanged. Their entropy at 298.15K is 5.3% above the
  measured one (the later phonondb curves 2.0%), a decision for the
  maintainer, but the msd at 293K is below the displacements of Howard et
  al.

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Zr-O [Aa] | Bragg, mean diff. to COD 9016714 |
| --- | --- | --- | --- | --- | --- |
| COD 9016714 (Howard et al. 1988, neutron powder) | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | |
| COD 1528984 (Whittle et al. 2006), NCrystal 4.4.6 | 5.1462 5.2082 5.3155 99.249 | 140.62 | 5.820 | 2.051-2.265 | 0.34% |
| COD 2300296 (Suzuki-Muresan et al. 2010, 298K) | 5.1477 5.2096 5.3164 99.215 | 140.73 | 5.816 | 2.037-2.261 | 0.57% |
| COD 9007485 (Smith and Newkirk 1965) | 5.145 5.2075 5.3107 99.23 | 140.49 | | | (refused) |
| mp-2858 (relaxed) | 5.154 5.2281 5.3297 99.437 | 141.67 | 5.777 | 2.056-2.264 | 0.79% |
| phonondb mp-2858 (PBEsol) | 5.1305 5.2157 5.2962 99.578 | 139.73 | | | |
| proposed file | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | 0.32% (0.00% without uij) |

The review finding is confirmed: COD 1528984 has the positions of Howard
et al. to all digits, with a cell 0.19% smaller in volume, apparently
refined for a by-phase. Howard's refinement (high resolution neutron
powder data at room temperature) is the primary source, so its cell is
used too. The X-ray cells (Smith and Newkirk 1965, Suzuki-Muresan et al.
2010) and the molar volume of Robie and Hemingway 1995 (21.15 cm3, 140.5
Aa^3) are 0.1-0.3% smaller than Howard's: small, and within the spread
of the measurements. COD 9007485 cannot be loaded (U22 of Zr is
negative, see UPSTREAM_ERRORS.md), so it is not listed as compatible.

The phase range of NCrystal 4.4.6 (0 to 1443K, i.e. 1170C, a common value
for the start of the monoclinic to tetragonal transition on heating) is
close to the 1478K of NIST-JANAF (table O-052). The transition is
martensitic with a wide hysteresis (Wang et al. 2006 give an equilibrium
temperature of 1367K). The header of the proposed file says "about
1440-1480K".

## Sources

- COD 9016714: C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B
  44, 116 (1988). Neutron powder, room temperature. Cell and positions
  used.
- COD 1528984: K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006).
  File of NCrystal 4.4.6, compared.
- COD 2300296: T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092
  (2010), X-ray powder, 298K. Compared.
- COD 9007485: D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965).
  Not loadable.
- mp-2858 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-2858 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db.
  Mesh 17x15x15, no imaginary modes. Same setting as Howard's (checked by
  the positions).
- NIST-JANAF table O-052: Cp and S.
- EXFOR: searched (all processes, all energies) for
  `ZRO2|ZR-O2|ZIRCONI.?OX|ZIRCONIA|BADDELEYITE` (106 subentries) and
  `40-ZR-CMP` (one, resonances of 93Zr). The thermal total cross sections
  found are for a ZrO2 single crystal (Harvey, EXFOR 13761009 and
  14225003), probably stabilised cubic zirconia (19.6 barn per formula
  unit at 1-5 eV, against 13.8 barn free atom, so the normalisation is
  unclear), and early data (Havens 1947, 12184025, and Dunning 1935, one
  point). None is used for validation.

## Structure

Howard's cell and positions (Zr 0.2754 0.0395 0.2083, O1 0.0700 0.3317
0.3447, O2 0.4496 0.7569 0.4792):

![Structures compared](results/plots/structures.svg)

The positions of phonondb (PBEsol), in Howard's cell, differ from
Howard's by 0.02 (Zr), 0.04 (O1) and 0.01 Aa (O2), which changes the
Bragg cross sections by 0.6%: measured positions are better here.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Zr | 0.00272 0.00281 0.00312 | 0.14 |
| O1 | 0.00329 0.00430 0.01095 | 1.24 |
| O2 | 0.00378 0.00468 0.00482 | 0.24 |

They change the Bragg cross section by 0.32% on average.
An independent sum over the sites and uij (d>0.8 Aa, 521 hkl) agrees to
7e-14. Negating the off-diagonal uij of O gives deviations of 1.5.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Zr at 293K [Aa^2] | 0.00332 | 0.00298 | 0.00288 | | 0.00418 (Howard, Uiso) |
| msd O at 293K [Aa^2] | 0.00598 | 0.00540 | 0.00530 | | 0.00640 (mean of O1, O2) |
| mean energy Zr, O [meV] | 27.8, 53.9 | 28.8, 54.8 | | | |
| S at 298.15K [J/(K mol atoms)] | 17.68 | 17.12 | | 17.13 | 16.79 (JANAF) |

The phonopy column uses a 17x15x15 mesh and is 2 to 3% low: converged it
is 0.00297 (Zr) and 0.00539 (O) Aa^2, so the file is 11 to 12% above.

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic) are
too soft: their entropy is 6.9% and 5.3% above JANAF at 200 and 298.15K,
and their heat capacity 7.7% above Cp at 100K. The later phonondb
curves give 2.2%, 2.0% and 2.9%. On the other hand Howard's Uiso (from
powder data, which can include static disorder) are 7-26% above the msd
of the file. The difference is small, so the curves are kept.
`output/ZrO2_sg14_Zirconia_phonondb.ncmat`
has the phonondb curves instead, for comparison.

## Validation

No usable measured cross sections (see Sources). The file of NCrystal
4.4.6 and the proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (100 to 500K, where Cp
exceeds the Cv of both candidates by more than they differ) and entropy
(100 to 1400K, the monoclinic phase) against NIST-JANAF O-052 (shown as
calculated), of the msd of Zr and O against the Uiso of Howard et al. 1988
(COD 9016714, 295K, O the mean of O1 and O2, no uncertainties), and of the
phonon spectra, with the phonondb variant
(`output/ZrO2_sg14_Zirconia_phonondb.ncmat`) as an extra data file, and
the summary of `results/summary.md`.

## Open issues

- VDOS curves of the file or of the later phonondb entry (2.3% apart in
  the phonon energies implied by the entropy at 298.15K): question in
  `open.json`, low priority.
- At 77K and 20K NCrystal warns that the uij shape of O (O1:
  largest/smallest msd 3.32 at 293K) is only reproduced up to 2.93 and
  2.29 by the VDOS: the shapes are for 293K. Harmless, as for Y2SiO5.
- How Whittle et al. obtained the ZrO2 structure (not read).

## References

- C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B 44, 116 (1988),
  https://doi.org/10.1107/S0108768187010279, COD 9016714.
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528984.
- D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965),
  https://doi.org/10.1107/S0365110X65002402, COD 9007485.
- T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092 (2010),
  https://doi.org/10.1107/S0021889810032358, COD 2300296.
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995).
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-052.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2858,
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
