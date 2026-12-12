# LiF_sg225_LithiumFlouride

## Summary

- **Cell corrected**: a=4.0269 Aa (NBS Circular 539, 25C) instead of
  4.0173 Aa (COD 9008667, Wyckoff 1963), apparently a value in kX units
  (4.0254 Aa) taken as Aa.
  Volume +0.7%, density from 2.6575 to 2.6385 g/cm3, Bragg edges 0.24%
  longer in wavelength (e.g. (111) from 4.639 to 4.650 Aa).
- Header: cell source and the note on the old cell, mineral name,
  melting point 1121K (NIST-JANAF, was 1118K), COD 1010990 address
  completed, dead phonondb address replaced by the entry in the NIMS
  Materials Data Repository, tool name dropped, note that the sites are
  isotropic (no uij).
- VDOS curves unchanged (checked against phonondb and JANAF heat
  capacities).
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

The file cites COD 9008667 (Wyckoff, Crystal Structures vol. 1, 1963,
via AMCSD), a=4.0173 Aa. All measurements give 4.026-4.029 Aa:

| Source | a [Aa] |
| --- | --- |
| COD 9008667 (Wyckoff 1963, old file) | 4.0173 |
| COD 1010990 (Ott 1926, Z. Kristallogr. 63, 222) | 4.028(2) |
| Moeller 1937 (at 25C, in NBS Circular 539) | 4.0286 |
| Straumanis, Ievins and Karlsons 1939 (at 25C, in NBS Circular 539) | 4.02620 |
| Hutchison and Johnston 1940 (at 25C, in NBS Circular 539) | 4.0255 |
| NBS Circular 539 vol. I (Swanson and Tatge 1953), 25C | 4.0269 |
| mp-1138 (Materials Project, PBE) | 4.0834 |
| phonondb mp-1138 (PBEsol) | 3.9953 |

NBS gives a density of 2.638 g/cm3 from its cell (old file 2.6575, new
2.6385). The value of COD 9008667 is 0.2% below all measurements (the
precision ones agree to 0.03%). In kX units (1 kX = 1.00202 Aa, as used by
NBS) it is 4.0254 Aa, the value of Hutchison and Johnston (4.0255 Aa), so
it is apparently a kX value taken as Aa (the book was not checked). It is
listed in UPSTREAM_ERRORS.md. The cited NaF entry of the same book has the
same problem (see NaF_sg225_SodiumFlouride). No modern single crystal
study of LiF is in COD (only the two entries above), so the NBS value is
used: measured on a characterised sample, at a stated temperature, with a
DOI, and in agreement with the precision measurement of Straumanis et al.
(the original papers of Moeller, Straumanis and Hutchison were not read).

Other header points: the melting point is 1121.3K in NIST-JANAF (table
F-021), the file said 1118K. The phonondb address
(phonondb.mtl.kyoto-u.ac.jp) no longer resolves: replaced by the entry in
the NIMS Materials Data Repository, a later calculation of the same entry.
"Structure converted with ncrystal_onlinedb2ncmat" names a tool which no
longer exists.

## Sources

- COD 9008667, 1010990 (CC0), mp-1138 (CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 61 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: LiF section (cell, density and
  the table of earlier values above, read in the original).
- phonondb mp-1138 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-ed2efcc0bbb4
- NIST-JANAF table F-021 (LiF, crystal), Cp per mol of LiF.
- EXFOR 11139013 and 11139015 (with 11139003, 11139014): W. W. Havens and
  J. Rainwater, Phys. Rev. 70, 154 (1946), transmission of LiF powder in
  an Al container.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'LIF|LITHIUM.?FLUOR|LI-F\b' --process ''` (91 subentries, all sample
  lines read), `'3-LI-CMP' --process ''` (none), `'3-LI-(0|6|7)\('
  --emax 1` (22, none on LiF besides those below). LiF total cross
  sections in the thermal range: only Havens and Rainwater 1946, and a
  single Maxwellian average of Dunning et al. 1935 (12634004, 45 b per Li,
  not used). The rest are LiF used as targets, monitors or for
  scattering lengths.

## Structure

Rock salt (Fm-3m), Li at (0,0,0), F at (0,0,1/2), a=4.0269 Aa. Bragg
cross sections of the structures compared (the old cell moves the edges
by -0.24%, mp-1138 by +1.4%):

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
are close to those of the current phonondb entry, analysed here with
phonopy (Born charges included, `scripts/phonons.py`, no imaginary modes):

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Li | 0.01203 | 0.01141 | 0.01125 Aa^2 | 47.80 | 48.41 meV |
| F | 0.00883 | 0.00779 | 0.00762 Aa^2 | 33.50 | 34.22 meV |

(msd from NCrystal for the curves, and directly from phonopy.)

![VDOS](results/plots/vdos.svg)

The file has more weight below 30 meV (msd of F +13%, of Li +5%). The
current phonondb has the LO band of Li up to 80 meV (Born charges), the
file up to 76 meV with a peak at 69 meV. The phonondb calculation is made
at its PBEsol cell, 0.8% smaller than measured, which makes the phonons
stiffer than at the measured cell, so its lower msd is no evidence
against the file. No tabulated measured Debye-Waller factors or msd of
LiF could be obtained (see PAPERS_WANTED.md), nor the tables of the
measured phonon dispersion (Dolling et al. 1968). The curves are kept.
The file `output/LiF_sg225_LithiumFlouride.ncmat` has the phonondb curves
instead, for comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2). At 100, 200 and 298K the file is +2.3%, -2.3% and -3.8% off, the
phonondb curves -1.7%, -3.3% and -4.3%. Above, the difference grows with
Cp-Cv and anharmonicity. Neither curve is shown better:

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections: Havens and Rainwater 1946 measured the
transmission T of LiF powder (4.85 and 0.862 g/cm2) in Al (0.418 g/cm2).
EXFOR has T (11139013, 11139015) and cross sections per Li with the F and
Al parts taken out (11139003, 11139014), both digitised from figures by
the EXFOR compiler, who notes that the cross section scale is less
certain than the transmissions. The plot shows (-ln T - n(Al) sigma(Al))
/ n(LiF) / 2 per atom, with sigma(Al) from Al_sg225.ncmat. From 0.018
to 0.5 eV the thin sample is -5% to +9% off the file (mostly +3 to +5%).
Above, the two samples disagree with each other (thick 1-38% below the
file, thin 9-16% above, and 17% below at 986 eV), where the model is
close to free atoms with 1/v absorption, so the data are off there. The
cross section is
dominated by the absorption of Li-6 (70.5 b at 25 meV) and hardly tests
the dynamics:

![EXFOR](results/plots/xs_exfor.svg)

Old and new file at 293.15 and 77K: only the Bragg edges move:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF Cp per mol
of atoms, and the phonondb VDOS curves. No validation plot definition:
the only total cross sections in EXFOR are per Li with F taken out (not
expressible with `divide_by`), and are off above 1 eV.

## Open issues

- Measured Debye-Waller factors and phonon dispersion (Dolling et al.
  1968) to check the msd of the curves (see PAPERS_WANTED.md).
- Renaming the file to LiF_sg225_LithiumFluoride.ncmat (FILE_NAMES.md).
- A total cross section measurement of LiF (Li-7 enriched, to see the
  scattering) would be a better validation. None was found.

## References

- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- H. Ott, Z. Kristallogr. 63, 222 (1926),
  https://doi.org/10.1524/zkri.1926.63.1.222
- W. W. Havens and J. Rainwater, Phys. Rev. 70, 154 (1946),
  https://doi.org/10.1103/PhysRev.70.154
- A. Togo, phonondb, mp-1138,
  https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-ed2efcc0bbb4
