# LiH_sg225_LithiumHydride

## Summary

- **Lattice parameter of LiH**: a=4.0834 Aa at room temperature (NASA TM
  X-483, Smith and Miser 1963) instead of 4.0735 Aa, the cell of LiD from
  the cited COD 2102764 (Wu et al. 2007). Density from 0.7811 to 0.7754
  g/cm3, Bragg edges 0.24% longer in wavelength (first edge (111) from
  4.704 to 4.715 Aa).
- Header: cell source, the wrongly worded note on the H/D swap replaced
  (LiD entry listed as compatible `[with D->H]`), melting point 962K
  (NIST-JANAF 961.8K, was 960K), dead phonondb address replaced, OCLIMAX
  authors corrected, tool name dropped, note that both sites are cubic.
- VDOS curves unchanged. At 20K they reproduce the measured H dynamics
  (INS) very well, but their H msd at room temperature is 16-21% above the
  neutron diffraction values. The phonondb curves fit those, but fit the
  heat capacity and entropy worse. **Decision for the maintainer**: keep
  the curves, or use those of phonondb
  (`output/LiH_sg225_LithiumHydride_phonondb.ncmat`).
- No measured total cross sections of LiH were found in EXFOR.

## Review of the existing file

The old file cites COD 2102764 (Wu et al., Acta Cryst. B 63 (2007) 63),
a refinement of LiD, a minor phase in a multiphase sample of Li4Tt2D
(D Uiso 0.28, temperature not stated), with a=4.0735 Aa. It says
"followed by swapping natural hydrogen for deuterium", the reverse of what
was done (D replaced by H). LiH has a slightly larger cell than LiD
(isotope effect, about 0.01 Aa):

| Source | a [Aa] |
| --- | --- |
| COD 2102764 (Wu et al. 2007, LiD, old file) | 4.0735(10) |
| COD 1010895 (Zintl and Harder 1935, LiH) | 4.085(1) |
| COD 9008668 (Wyckoff 1963, LiH) | 4.0271 |
| NASA TM X-483 (Smith and Miser 1963), from Messer 1960, who cites Staritzky and Walker 1956 | 4.0834(5) |
| NASA TM X-483, Table II-IV, 25C (density 0.775 g/cm3) | 4.083 |
| mp-23703 (Materials Project) | 4.0172 |
| phonondb mp-23703 (PBEsol) | 3.9762 |

The NASA compilation (read in the original, OCR of the scan: the
"4.0834+-0.0005" is garbled there but its table gives 4.083 at 25C) is
used. It agrees with Zintl and Harder within their uncertainty (they may
give kX units: 4.085 kX would be 4.093 Aa, less likely). The value of COD
9008668 is 1.4% below all measurements of LiH and even below LiD (listed
in UPSTREAM_ERRORS.md, book not checked). A modern measurement with a DOI
(Anderson et al. 1970) was not read.

Melting point: 961.8K in NIST-JANAF (table H-014), the file said 960K.

## Sources

- COD 2102764, 1010895, 9008668 (CC0), mp-23703 (CC BY 4.0).
- R. L. Smith and J. W. Miser, Compilation of the properties of lithium
  hydride, NASA TM X-483 (1963), https://ntrs.nasa.gov/citations/19720066808
  (public domain): lattice constant and density (read in the original).
- phonondb mp-23703 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-1a0a5b5229f1
- Materials Project phonon DOS of mp-23703.
- NIST-JANAF table H-014 (LiH, crystal), Cp and S per mol of LiH.
- J. Boronat, C. Cazorla, D. Colognesi and M. Zoppi, Phys. Rev. B 69
  (2004) 174302, arXiv:cond-mat/0403322 (read in the arXiv version): their
  INS of LiH at 20K (msd, mean kinetic energy and Einstein energy of H),
  and the H msd of Vidal and Vidal-Valat (Acta Cryst. B 42 (1986) 131) at
  293K and extrapolated to 20K, and of Calder et al. (J. Phys. Chem.
  Solids 23 (1962) 621) at room temperature, as they quote them.
- EXFOR search (`ncdataprep exfor`): `'LIH|LI-H\b|LITHIUM.?HYDR|LI7H|LI6H'
  --process ''` (none), `'3-LI-CMP' --process ''` (none), `'1-H-CMP' '\bLI'`
  (none), `'HYDRIDE'` (109 subentries, Zr, Ti, Y and other hydrides, no
  LiH), `'LI.?H\b|LITHIUM' '(H|HYD)'` (64, none on LiH). No total cross
  section of LiH.

## Structure

Rock salt (Fm-3m), Li at (0,0,0), H at (0,0,1/2), a=4.0834 Aa. Bragg cross
sections of the structures compared (LiD cell with D replaced by H):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
against the current phonondb entry (analysed with phonopy,
`scripts/phonons.py`, no imaginary modes) and the total DOS of the
Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, file | phonondb curve | msd at 20K, file | phonondb | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.02625 | 0.02268 | 0.02074 | 0.02006 Aa^2 | 107.2 | 108.7 meV |
| Li | 0.01692 | 0.01331 | 0.00817 | 0.00764 Aa^2 | 42.2 | 43.3 meV |

The curves agree in the optical band (H, 80-140 meV), which dominates the
H dynamics at low temperature. Measured moments of the H VDOS at 20K
(INS, Boronat et al. 2004) against those of the curves:

| | msd of H [Aa^2] | mean kinetic energy [meV] | Einstein energy [meV] |
| --- | --- | --- | --- |
| INS (20K), per direction | 0.0207(3) | 80(1) | 109.2(9) |
| file | 0.0207 | 80.4 | 108.5 |
| phonondb | 0.0201 | 81.5 | 110.0 |

(the paper gives the 3D msd, 0.062(1) Aa^2, divided by 3 here). Both
curves fit well, the file slightly better.

At room temperature the msd also depends on the acoustic band. The file
has more weight there, including noise below 10 meV (the first points of
its grid alternate between about 0 and 0.003 per eV), which raises its
msd at 293K by 16% (H) and 27% (Li) above phonondb. Neutron diffraction
gives a smaller H msd (per direction, as quoted by Boronat et al.):

![msd of H](results/plots/msd.svg)

At 293K: Vidal and Vidal-Valat 1986 0.0217, Calder et al. 1962 0.0227,
file 0.0262 (+16 to 21%), phonondb 0.0227. At 20K (extrapolated by
Boronat et al. from Vidal's 93-293K data) 0.0186, below the INS value.
The original paper (also with Li values) was not read.

Heat capacity and entropy against NIST-JANAF (per mol of atoms, 100 to
900K). The lower panel gives the change of all phonon energies which would
match the measured entropy, positive when the curves are too soft:

![Heat capacity and entropy](results/plots/thermo.svg)

| | Cv/Cp-1 at 100K | 200K | 298K | phonon energies from S at 200K | 298K | 500K |
| --- | --- | --- | --- | --- | --- | --- |
| file | -0.055 | -0.042 | -0.032 | -0.9% | -1.6% | -2.9% |
| phonondb | -0.140 | -0.067 | -0.046 | -2.5% | -3.6% | -5.2% |

The thermodynamic data prefer the file (more weight in the acoustic band),
the diffraction msd prefer phonondb. Cp-Cv and anharmonicity grow
quickly above 500K (Cp of JANAF reaches 31 J/(K mol atoms) at 900K). The
phonondb calculation is made at its PBEsol cell, 2.6% smaller than
measured, which makes its acoustic phonons stiffer. Neither curve is
clearly wrong, so the file keeps its curves (policy of this batch). The
phonondb variant is `output/LiH_sg225_LithiumHydride_phonondb.ncmat`.

## Validation

Old and new file, and the phonondb variant, at 293.15 and 77K. The Bragg
edges move by 0.24%. The phonondb curves change the scattering off the
Bragg peaks by less than 1.2% (0.5 to 8 Aa, 293.15 and 77K):

![Cross sections](results/plots/xs.svg)

No total cross section of LiH is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity against NIST-JANAF H-014 up to 300K, of the entropy up to 900K,
of the msd of H against the INS value at 20.1K and the diffraction values
at 293K (as quoted by Boronat et al., without their extrapolation to 20K),
with the measured moments of the H VDOS in its comment, and of the phonon
spectra, with the phonondb variant as an extra data file, and the summary
of `results/summary.md`.

## Open issues

- Decision for the maintainer: VDOS curves of the file (better heat
  capacity, entropy and 20K moments) or of phonondb (H msd at 293K as
  measured by neutron diffraction, no low-energy noise).
- Vidal and Vidal-Valat 1986 (Li and H Debye-Waller factors) and Anderson
  et al. 1970 (cells of LiH and LiD) were not read.
- A total cross section measurement of LiH (Li-7 enriched) would be a good
  validation of the H dynamics. None was found.

## References

- R. L. Smith and J. W. Miser, NASA TM X-483 (1963),
  https://ntrs.nasa.gov/citations/19720066808
- E. Zintl and A. Harder, Z. Phys. Chem. B 28 (1935) 478 (COD 1010895)
- H. Wu et al., Acta Cryst. B 63 (2007) 63,
  https://doi.org/10.1107/S0108768106046465
- J. Boronat, C. Cazorla, D. Colognesi and M. Zoppi, Phys. Rev. B 69 (2004)
  174302, https://doi.org/10.1103/PhysRevB.69.174302
- J. P. Vidal and G. Vidal-Valat, Acta Cryst. B 42 (1986) 131,
  https://doi.org/10.1107/S0108768186098476
- A. Togo, phonondb, mp-23703,
  https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-1a0a5b5229f1
