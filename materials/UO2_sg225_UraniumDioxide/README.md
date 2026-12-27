# UO2_sg225_UraniumDioxide

A header update with the Materials Project reference (see "Quick fixes" in
`docs/process.md`): the data lines of NCrystal 4.4.6 are kept as they are
(`matutils.with_header`).

## Summary

Changes of `results/UO2_sg225_UraniumDioxide.ncmat` against
UO2_sg225_UraniumDioxide.ncmat of NCrystal 4.4.6:

- **Header** rewritten in the usual style: title with formula, mineral name
  and space group, the phase range (melting point 3138(15)K, Fink et al.
  1977) and the antiferromagnetic order below 30.4K (Huntzicker and Westrum
  1971), the Wyckoff reference with its COD address (COD 9009049 is the copy
  of AMCSD 0011728, so not an additional reference), the cell against that
  of stoichiometric UO2, mp-1597 as compatible, the VDOS curves at 600K
  against those at 300K of the same paper and against the measured
  displacements of Willis 1963, and what NCrystal leaves out: the magnetic
  scattering of the U ions and the anharmonic displacements of O along
  <111> above about 600K. Lines of at most 80 characters.
- **Data lines unchanged**: cell a=5.4682 Aa, density 10.9694 g/cm3, VDOS
  curves of U and O at 600K. No cross section or Bragg edge changes. Hence
  no `nctest_reason`.

## Review of the existing file

The triage of 2026-12-17 asked for the header to say what NCrystal leaves
out (magnetic order below about 30K, the cubic O sites). Its claims were
checked:

- Cell: 5.4682 Aa (Wyckoff) is 0.06% below the 5.47127(8) Aa of
  stoichiometric UO2 at 20C (Leinders et al. 2015, from the abstract, not
  checked against the page) and above the 5.465 Aa of natural uraninite (COD
  1541665, Wasserstein 1951, not stoichiometric UO2: not listed as
  compatible). COD 2310001 is at 993K (5.512 Aa, +0.8%). mp-1597 (DFT) has
  5.4540 Aa (-0.26%). Bragg cross sections differ by 0.24% (uraninite),
  1.19% (mp-1597) and 3.5% (993K) on average
  (`results/plots/structures.svg`).
- U on 4a (m-3m), O on 8c (-43m): both cubic, so harmonic displacements
  are isotropic (no uij), as the triage says.
- VDOS: the curves of Noguere et al. 2020 at 600K, with authors checked
  on Crossref. The paper gives curves from 300 to 1675K, and data files
  with each are in ncrystal-extra (Apache-2.0), from which the 300K file is
  taken (`input/UO2_sg225_UraniumOxide_vdos300K.ncmat`).
- Magnetism: U4+ moments order antiferromagnetically below 30.4K
  (Huntzicker and Westrum 1971, title checked, value not checked against
  the page). Above, the paramagnetic scattering of the U ions remains.
  NCrystal has no magnetic scattering.
- Anharmonicity: Willis 1963 found the O atoms displaced along <111> from
  about 600K (325C) upwards, which an isotropic harmonic model can not
  describe.

## Sources

- COD 9009049 (used), 1541665, 2310001 (CC0), mp-1597 structure (CC BY
  4.0, Materials Project, no phonon DOS for UO2).
- G. Noguere et al., Phys. Rev. B 102 (2020) 134312,
  https://doi.org/10.1103/PhysRevB.102.134312 (VDOS curves), and the
  ncrystal-extra data file at 300K.
- B. T. M. Willis, "Neutron diffraction studies of the actinide oxides II.
  Thermal motions of the atoms in uranium dioxide and thorium dioxide
  between room temperature and 1100 C", Proc. R. Soc. A 274 (1963) 134,
  https://doi.org/10.1098/rspa.1963.0118: Table 2 (page 138), B of U
  0.31(4) Aa^2 and of O 0.49(6) Aa^2 at 20C, checked against the page.
- J. K. Fink, M. G. Chasanov and L. Leibowitz, "Thermophysical properties
  of thorium and uranium systems for use in reactor safety analysis",
  report ANL-CEN-RSD-77-1 (1977), https://doi.org/10.2172/5291605: melting
  point 3138(15)K (Latta and Fryxell) and Cp at 298K, 63.6 J/(K mol).
- CODATA Key Values for Thermodynamics (J. D. Cox, D. D. Wagman and V. A.
  Medvedev, 1989): standard entropy 77.03(20) J/(K mol).
- J. J. Huntzicker and E. F. Westrum, J. Chem. Thermodyn. 3 (1971) 61,
  https://doi.org/10.1016/S0021-9614(71)80067-8: Neel temperature 30.44K.
- EXFOR (EXFOR of 2026-09-08): `ncdataprep exfor
  'UO2|U-O2|URANIUM.?DIOX|URANIUM OXIDE' --process '' --emax 1` (134
  subentries, nearly all of Pu or U isotopes in oxide samples) and
  `'92-U-(OXI|CMP)' --emax 1` (3 subentries): Rodriguez et al. 1967
  (30168002, sintered, 1.3 to 82 meV), Beshai 1966 (20161004, sintered,
  digitised from a figure, not corrected for the resolution) and Adib et
  al. 1982 (30636004, powder, 293 and 483K). The U metal of Adib et al.
  (30636002) checks their normalisation.

## Structure

Unchanged: Wyckoff (1963), a=5.4682 Aa.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves at 600K are kept. Against the curves at 300K of the same
paper and the measurements:

![VDOS](results/plots/vdos.svg)

| | NCrystal 4.4.6 (600K) | Noguere et al. 300K | measured |
| --- | --- | --- | --- |
| mean energy U, O | 17.4, 46.2 meV | 18.6, 46.5 meV | |
| msd U at 293.15K | 0.00272 Aa^2 (-31%) | 0.00249 Aa^2 (-37%) | 0.0039(5) Aa^2 (Willis 1963) |
| msd O at 293.15K | 0.00605 Aa^2 (-3%) | 0.00600 Aa^2 (-3%) | 0.0062(8) Aa^2 (Willis 1963) |
| S + R ln3 at 298.15K | 77.25 J/(K mol) (+0.3%) | 75.72 J/(K mol) (-1.7%) | 77.03(20) J/(K mol) (CODATA) |
| Cv at 298.15K | 61.77 J/(K mol) | 61.50 J/(K mol) | Cp 63.6 J/(K mol) (Fink et al.) |
| scattering at 293.15K, 1 meV | | -1.7% | |

![msd](results/plots/msd.svg)

The entropy adds R ln3 (9.13 J/(K mol)) for the triplet ground state of
the U4+ ion, which carries the magnetic order and no phonon entropy. Cp - Cv
at 298K is about 1.3 J/(K mol) (T V beta^2 K_T, alpha about 1e-5/K, K_T
about 207 GPa), so the harmonic Cv of the kept curves is within about 1% of
the measured Cp. The curves at 300K give an entropy 1.7% too low (phonons too stiff) and
are further from the U msd of Willis, so the curves at 600K stay.
The U msd of Willis is 2.4 sigma above both. This is stated in the header,
not changed: only one measurement at 20C was found among the sources held,
and its B of U carries 13% uncertainty.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of sintered UO2 at room temperature: Rodriguez et
  al. 1967 1.3% below on average from 2.05 to 82 meV (scatter 4%, Bragg
  edges at the right energies), 7.2% above below the Bragg cut-off (2.05
  meV, 6.31 Aa, scatter 1.7%). NCrystal leaves out the paramagnetic
  scattering of the U ions, and the sample (10.45 g/cm3, 95% of the crystal
  density) may scatter from its pores. Beshai 1966 12% above on average,
  with a scatter of 20%, mostly at the Bragg edges (no resolution
  correction).
- the powder of Adib et al. 1982 on request: 23% below above 0.1 eV and
  erratic below, while their U metal (30636002) is 1.5% below free U atoms
  above 0.1 eV. The powder normalisation is in doubt.
- msd: Willis 1963 at 20C, for U and O.
- the curves at 300K as an extra data file, with their reason.
- the VDOS (the measured spectra are only in figures).

![EXFOR](results/plots/xs_exfor.svg)

Missing: the msd of Willis at higher temperatures (Table 2, 20 to 1087C),
the heat capacity and entropy from 5 to 350K (Huntzicker and Westrum 1971),
and heat capacity on the page (NCrystal gives the harmonic Cv per atom
only, and the magnetic and Schottky parts of UO2 are large below 50K).
`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- Table 2 of Willis 1963 (page 138: temperature, B of U, B of O, with
  standard deviations, 20 to 1087C) is wanted for the msd plot. Above about
  600K the O values include the anharmonic displacements.
- The smoothed heat capacity and entropy of Huntzicker and Westrum 1971
  (5 to 350K) would allow an entropy plot with the magnetic part shown.
