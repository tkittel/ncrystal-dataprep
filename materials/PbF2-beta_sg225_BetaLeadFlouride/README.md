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
  The neutron displacements of Dickens et al. 1982 are 12% (Pb) and 18%
  (F) above their msd at 298K and 30% and 39% at 473K (strong
  anharmonicity), with the phonondb curves within 3% of the file.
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
disorder up to the superionic phase (single crystal X-ray at 295, 620,
720 and 800K). They give the lattice constant against temperature only
in a figure and no table of refined parameters, so the 6.002 Aa of the
COD entry (1% above the room temperature cells) is a value at high
temperature, not a room temperature cell. Neither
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
- M. H. Dickens, W. Hayes, M. T. Hutchings and C. Smith, J. Phys. C 15
  (1982) 4043 (read): single crystal neutron diffraction of PbF2 from 298
  to 973K, with corrections for extinction (large, changing with
  annealing) and thermal diffuse scattering. Table 3 (best model at each
  temperature: B of Pb and F, anharmonic term of F, fraction of F on
  interstitial sites) is in `input/dickens1982_table3.csv`. At 298 and
  473K the best model (I) has no disorder: B_Pb 0.99(3) and 1.96(5), B_F
  1.64(4) and 3.38(8) Aa^2. From 573K on F is partly displaced (1.4% at
  573K, 45% at 973K), the transition taken as 711K.
- K. Koto, H. Schulz and R. A. Huggins 1980 (read, COD 1530196): single
  crystal X-ray, msd of Pb and F at 295 to 800K only in a figure whose
  vertical scale is inconsistent (its labelled ticks put the zero above
  the temperature axis), with absorption of 800/cm for Mo K-alpha. The
  authors trust only the temperature differences. Not usable to test the
  msd.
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
transition.

Displacements against the neutron B of Dickens et al. 1982 (msd =
B/(8 pi^2), Table 3), Aa^2:

| T | model | Pb measured | file | phonondb | F measured | file | phonondb |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 298K | I | 0.0125(4) | 0.0110 (-12.4%) | 0.0107 (-15.0%) | 0.0208(5) | 0.0169 (-18.5%) | 0.0174 (-16.3%) |
| 473K | I | 0.0248(6) | 0.0174 (-30.1%) | 0.0169 (-32.1%) | 0.0428(10) | 0.0262 (-38.8%) | 0.0269 (-37.1%) |
| 573K | III | 0.0309(3) | 0.0210 (-32.0%) | 0.0204 (-34.0%) | 0.0547(6) | 0.0316 (-42.3%) | 0.0325 (-40.7%) |
| 673K | VI | 0.0424(3) | 0.0247 (-41.8%) | 0.0240 (-43.5%) | 0.0724(3) | 0.0369 (-49.0%) | 0.0380 (-47.5%) |

The measured msd rise from 298 to 473K is 0.0123 (Pb) and 0.0220 Aa^2
(F), the harmonic one of the file 0.0064 and 0.0093: about twice as
much, far more than the softening of 3 to 5% that the JANAF entropy
implies. Extinction is large in this study and the B absorb its errors,
so the measured values may be high, but the excess at 298K (12 to 18%)
would need phonon energies 6 to 9% lower than the curves. Both
candidates are equally far off: the displacements do not tell them
apart, and a harmonic spectrum at a fixed cell cannot follow the
anharmonic rise. The curves are kept.

![msd](results/plots/msd.svg)

## Validation

The files of NCrystal 4.4.6 and `results/`, and the phonondb variant, at
293.15 and 77K: only the Bragg edges move:

![Cross sections](results/plots/xs.svg)

No total cross section of PbF2 is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity and entropy against NIST-JANAF F-092 up to 600K (below the peak of
the superionic transition), of the msd of Pb and F against Dickens et al.
1982 (298 and 473K, the temperatures without disorder of F) and of the
phonon spectra, with the phonondb
variant (`output/PbF2-beta_sg225_BetaLeadFlouride_phonondb.ncmat`) as an
extra data file, and the summary of `results/summary.md`.

## Open issues

- The measured displacements (Dickens et al. 1982) are 12 to 18% above
  the harmonic msd at 298K and 30 to 39% at 473K: anharmonicity that the
  harmonic curves cannot include. Only noted.
- Renaming the file to PbF2-beta_sg225_BetaLeadFluoride.ncmat
  (FILE_NAMES.md).

## References

- S. N. Achary and A. K. Tyagi, Powder Diffraction 20 (2005) 254,
  https://doi.org/10.1154/1.1948391
- S. J. Mills et al., Eur. J. Mineral. 23 (2011) 695,
  https://doi.org/10.1127/0935-1221/2011/0023-2136
- K. Koto, H. Schulz and R. A. Huggins, Solid State Ionics 1 (1980) 355,
  https://doi.org/10.1016/0167-2738(80)90034-X
- M. H. Dickens, W. Hayes, M. T. Hutchings and C. Smith, J. Phys. C 15
  (1982) 4043, https://doi.org/10.1088/0022-3719/15/19/006
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), tables F-091 and F-092
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-315,
  https://mdr.nims.go.jp/datasets/acc82c86-f753-41e8-8e9a-628b2f7b91b3
