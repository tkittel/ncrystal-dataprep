# PbF2-beta_sg225_BetaLeadFlouride

## Summary

- **Lattice parameter of synthetic beta-PbF2**: a=5.9397 Aa (Achary and
  Tyagi 2005, COD 9014557) instead of 5.9306 Aa, that of the natural
  mineral fluorocronite (Mills et al. 2011, COD 9015789). Density from
  7.808 to 7.773 g/cm3, Bragg edges 0.15% longer in wavelength (first
  edge (111) from 6.848 to 6.859 Aa).
- Header: phase range corrected (beta-PbF2 is stable from 583K to the
  melting point at 1103K, metastable below. The file said it is "stable
  at room temperatures"), note on the superionic phase above about 700K,
  title spelling, COD 9009027 and 1530196 no longer listed as compatible
  (kX units and high temperature), dead phonondb address replaced,
  OCLIMAX authors corrected, tool name dropped, note that both sites are
  cubic.
- VDOS curves unchanged: they agree with the phonondb entry at NIMS
  (retrieved 2026-12-13) and with NIST-JANAF (entropy 3% below, as expected from thermal expansion).
- No measured total cross sections of PbF2 were found in EXFOR.
- The file name misspells Fluoride (already listed in FILE_NAMES.md).

## Review of the existing file

The file of NCrystal 4.4.6 cites Mills et al. (Eur. J. Mineral. 23 (2011) 695, COD
9015789): fluorocronite, the natural mineral, a=5.9306 Aa. For the
synthetic compound:

| Source | a [Aa] |
| --- | --- |
| COD 9015789 (Mills et al. 2011, natural, NCrystal 4.4.6) | 5.9306 |
| COD 9014557 (Achary and Tyagi 2005, synthetic, `results/`) | 5.9397 |
| COD 9009027 (Wyckoff 1963) | 5.92732 (5.9393 if kX) |
| COD 1530196 (Koto, Schulz and Huggins 1980) | 6.002 |
| mp-315 (Materials Project) | 5.9159 |
| phonondb mp-315 (PBEsol) | 5.8929 |

The value of Wyckoff has 5 decimals and is 5.9393 Aa if read in kX units,
which matches the synthetic material: apparently a kX value given as Aa,
like the LiF and NaF entries of the same book (listed in
UPSTREAM_ERRORS.md, book not checked). Koto et al. studied the anion
disorder up to the superionic phase. Their 6.002 Aa (1% above) is
probably at high temperature (paper not read). Neither
is listed as compatible any more. Achary and Tyagi give the cell of their
synthetic PbF2 used as end member of a series. The measurement
temperature was not checked (room temperature for such powder studies).

Phase range: NIST-JANAF (tables F-091 alpha, F-092 beta) has the alpha
(orthorhombic) to beta transition at 583K and melting at 1103K. At 298K
alpha has the lower enthalpy of formation (-676.97 against -675.99
kJ/mol), so beta is metastable at room temperature, where it persists
once formed. The header of NCrystal 4.4.6 said it is stable. The Cp of JANAF peaks near
700K (superionic transition, mobile fluoride ions), which a harmonic VDOS
does not describe: noted in the header.

## Sources

- COD 9015789, 9014557, 9009027, 1530196 (CC0), mp-315 (CC BY 4.0).
- phonondb mp-315 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/acc82c86-f753-41e8-8e9a-628b2f7b91b3
- Materials Project phonon DOS of mp-315.
- NIST-JANAF table F-092 (beta-PbF2, crystal, from 298.15K), Cp and S per
  mol of PbF2, and F-091 (alpha) read for the comparison of the phases.
- EXFOR search (`ncdataprep exfor`): `'PBF|PB-F|LEAD.?FLUOR'` (none),
  `'82-PB-CMP'` (none), `'9-F-CMP'` (12 subentries, none on PbF2). No
  total cross section of PbF2.

## Structure

Fluorite (Fm-3m), Pb at (0,0,0), F at (1/4,1/4,1/4), a=5.9397 Aa:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (Pb m-3m, F -43m): displacements are isotropic, no
uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
against the phonondb entry at NIMS (analysed with phonopy,
`scripts/phonons.py`, no imaginary modes) and the total DOS of the
Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Pb | 0.01080 | 0.01049 | 0.01004 Aa^2 | 9.37 | 9.63 meV |
| F | 0.01667 | 0.01713 | 0.01680 Aa^2 | 23.45 | 23.62 meV |

The phonopy column (mesh 25x25x25) is not converged: extrapolated in
1/mesh (30^3 to 60^3) it gives Pb 0.01035, F 0.01711 Aa^2, so the file is
4.4% high for Pb and 2.6% low for F.

Heat capacity and entropy against NIST-JANAF (per mol of atoms, and the lower
panel gives the change of all phonon energies which would match the
measured entropy, positive when the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

At 298.15K the entropy of the file is 37.31 J/(K mol atoms), phonondb
37.01, the Materials Project DOS 37.01, JANAF 38.13: the curves are 3.3%
(file) and 4.5% (phonondb) too stiff, and Cv is 4.6% below Cp. Both are
expected for a harmonic model of a fluorite with large thermal expansion
(Cp-Cv, softening of the phonons with volume), and phonondb is calculated
at a cell 0.8% smaller than measured. But the JANAF entropy of beta is not
calorimetric: it is derived from the alpha table and transition data, and
its Cp comes from enthalpy data at 321 to 1164K (Linsey 1970). Above 500K the differences grow quickly towards the superionic
transition. No measured Debye-Waller factors could be read (Koto et al.
1980, not read). The curves are kept.

## Validation

The files of NCrystal 4.4.6 and `results/`, and the phonondb variant, at
293.15 and 77K: only the Bragg edges move:

![Cross sections](results/plots/xs.svg)

No total cross section of PbF2 is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity and entropy against NIST-JANAF F-092 up to 600K (below the peak of
the superionic transition) and of the phonon spectra, with the phonondb
variant (`output/PbF2-beta_sg225_BetaLeadFlouride_phonondb.ncmat`) as an
extra data file, and the summary of `results/summary.md`.

## Open issues

- Measured displacements of Pb and F (Koto et al. 1980) to check the msd
  of the curves (not read).
- Renaming the file to PbF2-beta_sg225_BetaLeadFluoride.ncmat
  (FILE_NAMES.md).

## References

- S. N. Achary and A. K. Tyagi, Powder Diffraction 20 (2005) 254,
  https://doi.org/10.1154/1.1948391
- S. J. Mills et al., Eur. J. Mineral. 23 (2011) 695,
  https://doi.org/10.1127/0935-1221/2011/0023-2136
- K. Koto, H. Schulz and R. A. Huggins, Solid State Ionics 1 (1980) 355,
  https://doi.org/10.1016/0167-2738(80)90034-X
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), tables F-091 and F-092
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-315,
  https://mdr.nims.go.jp/datasets/acc82c86-f753-41e8-8e9a-628b2f7b91b3
