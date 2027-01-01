# LiF_sg225_LithiumFlouride

## Summary

- **Cell corrected**: a=4.0269 Aa (NBS Circular 539, 25C) instead of
  4.0173 Aa (COD 9008667, Wyckoff 1963), apparently a value in kX units
  (4.0254 Aa) taken as Aa.
  Volume +0.7%, density from 2.6575 to 2.6385 g/cm3, Bragg edges 0.24%
  longer in wavelength (e.g. (111) from 4.639 to 4.650 Aa).
- Header: cell source (with the precision values it agrees with) and the
  note on the old cell, mineral name,
  melting point 1121K (NIST-JANAF, was 1118K), COD 1010990 address
  completed, dead phonondb address replaced by the entry in the NIMS
  Materials Data Repository, tool name dropped, note that the sites are
  isotropic (no uij).
- VDOS curves unchanged (checked against phonondb, JANAF heat
  capacities and entropies, the measured phonon frequencies, the shell
  model of Dolling et al. 1968, the X-ray displacements of Howard and
  Khadake 1974 and the values recommended by Butt et al. 1993), and
  proposed to stay.
- Alternative: the VDOS of that shell model, which reproduces the
  measured frequencies and the LO top at 81.5 meV, and fits the thermal
  data as well. Its msd of F at 293K is 6% below the X-ray value of
  Howard and Khadake, where the file is 2% above it, but within 1% of the
  value recommended by Butt et al. 1993, where the file is 7% above it
  (`output/LiF_sg225_LithiumFlouride_dolling.ncmat`).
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
| Thewlis 1955 (natural LiF, 25C) | 4.0262 |
| Thewlis 1955 (7LiF and 6LiF, 25C) | 4.0263(1), 4.0271(1) |
| NBS Circular 539 vol. I (Swanson and Tatge 1953), 25C | 4.0269 |
| mp-1138 (Materials Project, DFT) | 4.0834 |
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
DOI, and in agreement with the precision measurements of Straumanis et al.
and Thewlis 1955 (the original papers of Moeller, Straumanis and Hutchison
were not read). Thewlis (X-ray powder, extrapolated, Cu Ka1 in Aa, at
25C) finds 4.0262 Aa for natural LiF, the value of Straumanis et al.,
0.017% below NBS. That would move the Bragg edges by 0.02%, less than the
spread of the measurements, so the NBS value is kept. The cell of 6LiF is
0.0008 Aa larger than that of 7LiF.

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
- J. Thewlis 1955: cells of natural LiF, 7LiF and 6LiF (p. 37-38).
- R. P. Lowndes and D. H. Martin 1969, Tables 2, 3 and 6: eps0, TO
  frequency (infrared transmission of thin films) and eps_inf of LiF at 2
  and 290 K (`input/lowndes1969_lif.csv`).
- G. Dolling et al. 1968: measured frequencies at the symmetry points
  (Table I), shell model parameters (Table III) and model frequencies
  (Table IV, to check the recalculation).
- C. J. Howard and R. G. Khadake, Acta Cryst. A30 (1974) 296: B of Li and
  F from X-ray diffraction (values in the text), in
  `input/howard1974_text.csv`.
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171:
  recommended B of Li and F at 293K and their sources (Table 1, row LiF),
  in `input/butt1993_table1_lif.csv`.
- F. Gehlhaar et al., J. Phys.: Condens. Matter 37 (2025) 235703:
  coherent scattering lengths of 6Li, 7Li and natural Li (abstract and
  Table 2).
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

Scattering length of Li: Gehlhaar et al. 2025 (neutron powder
diffraction on 6LiF, 7LiF and natural LiF, and neutron interferometry)
recommend b(natLi) = -1.93(2) fm (abstract, and p. 13), against the
-1.90(3) fm of the usual tables, which NCrystal 4.4.7 uses (from its own
element data, so the data file does not change). With b(F) = 5.654 fm
the structure factors of LiF, 4(b(Li) + b(F)) for even and 4(b(Li) -
b(F)) for odd hkl, change by -0.8% and +0.4%, so the Bragg intensities by
-1.6% (even) and +0.8% (odd). The coherent cross section of Li rises by
3.2% (0.454 to 0.468 b), small against its absorption (70.5 b at 25 meV).
The two values differ by 0.8 standard deviations. They also find b(7Li)
= -2.28(2) fm (NCrystal -2.22) and b(6Li) = 2.27(2) fm (NCrystal 2.0),
which matter for enriched lithium, not for this file. Recorded only: a
change of the element data is for NCrystal, not for this file.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
are close to those of the phonondb entry on NIMS MDR, analysed with
phonopy (Born charges included, `scripts/phonons.py`, no imaginary modes),
and to those of the shell model II of Dolling et al. 1968 (recalculated
with `scripts/shellmodel.py` from the parameters of their Table III and
the cell of 7LiF of Thewlis 1955, with natural Li for the VDOS and msd):

| | msd at 293K, file | phonondb curve | phonopy | shell model | mean energy, file | phonondb | shell model |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Li | 0.01203 | 0.01141 | 0.01125 | 0.01190 Aa^2 | 47.80 | 48.41 | 47.64 meV |
| F | 0.00883 | 0.00779 | 0.00762 | 0.00816 Aa^2 | 33.50 | 34.22 | 33.86 meV |

(msd from NCrystal for the curves, and directly from phonopy.)

![VDOS](results/plots/vdos.svg)

Dolling et al. measured the dispersion of 7LiF at 298K by inelastic
neutron scattering. Only the frequencies at the symmetry points are
tabulated (Table I, the rest is in figures). Against the shell model and
phonondb (THz, 1 THz = 4.136 meV):

| | measured | shell model | phonondb |
| --- | --- | --- | --- |
| Gamma TO, LO | 9.15(12), 19.70(25) | 9.20, 19.59 | 9.63, 19.45 |
| X TA, TO | 7.70(8), 10.35(20) | 7.39, 10.18 | 7.33, 10.78 |
| X LA, LO | 10.50(20), 13.70(20) | 10.54, 13.62 | 10.73, 14.04 |
| L TA, TO | 6.20(6), 9.00(15) | 6.17, 8.85 | 6.52, 9.10 |
| L LA, LO | 11.60(12), 18.90(30) | 11.51, 18.70 | 11.51, 18.20 |

The recalculated model gives the frequencies of their Table IV to 0.01
THz. It is a fit to these data: all within 2% except TA at X (-4%).
phonondb is off by up to 5% (TO at Gamma, TA at X and L), at its PBEsol
cell, 0.8% smaller than measured. The LO top at 19.7 THz (81.5 meV) is
missing in the file: its Li curve ends at 76.5 meV with a peak at 69 meV.
This carries little weight: the mean energies of the three curves agree
within 2%, and the msd of the shell model lies between those of the file
and phonondb (Li 1% and F 8% below the file, phonondb 5% and 12%).

Lowndes and Martin 1969 measured the TO frequency by infrared
transmission of thin films of natural LiF (0.5%), and eps0 and eps_inf
(Tables 2, 3 and 6). The LO frequency follows from the
Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf)
(about 0.6%). Against the shell model and phonondb with the masses of
natural Li and F (THz):

| | 290 K | 2 K | shell model | phonondb | file |
| --- | --- | --- | --- | --- | --- |
| TO | 9.144 | 9.533 | 9.234 (+1.0%, -3.1%) | 9.635 (+5.4%, +1.1%) | no force constants |
| LO (Lyddane-Sachs-Teller) | 19.745 | 20.007 | 19.665 (-0.4%, -1.7%) | 19.446 (-1.5%, -2.8%) | no LO-TO splitting, top 18.50 (-6.3%, -7.5%) |

(Differences against 290 K, then 2 K.) At room temperature the infrared
values agree with the neutron ones of Dolling et al. (TO 9.15(12), LO
19.70(25) THz at 298 K). The TO frequency falls by 4.1% from 2 to 290 K.
The shell model, fitted at 298 K, matches the 290 K values within 1%.
phonondb is 5.4% high in TO at 290 K but within 1.1% of the 2 K value, as
expected of a static lattice calculation, and its eps_inf (2.09) is 8%
above the measured 1.93, which lowers its LO. The curves of the file end
6.3% below the LO frequency. This confirms the comparison with Dolling et
al. and changes no conclusion: one mode at the zone centre carries little
weight in the msd and the thermal data.

Measured displacements: Howard and Khadake 1974 (X-ray, Mo Ka, 285
reflections up to theta = 40 deg, on a sphere of radius 0.14 mm cut from a
single crystal, very nearly free of extinction) give B of Li 1.011(6) and
of F 0.683(3) Aa^2 with the scattering factors of Li+ and F- of
International Tables (R 0.003), which they prefer. Those of Cromer and
Waber give a poorer fit (R 0.012) with Li 0.90(1) and F 0.67(1) Aa^2, so
the Li value depends on the scattering factors by 11%, that of F by 2%.
The temperature is not stated (taken as room temperature, 293K), and no
correction for thermal diffuse scattering was made (it would raise B).

Butt, Bashir and Khan 1993 (Table 1, p. 172) recommend B of Li 1.05(1)
and of F 0.65(1) Aa^2 at 293K, combined from five diffraction studies:
Witte and Woelfel 1958, Merisalo and Inkinen 1966, Zachariasen 1968,
Howard and Khadake 1974 and Martin and O'Connor 1978. Of these only
Howard and Khadake was read. Butt et al. combine
data with and without the correction for thermal diffuse scattering (p.
171), and say that the TDS corrected data alone give much the same. So
the recommended values are not independent of Howard and Khadake, and
probably a little low. As msd B/(8 pi^2), against the curves at 293K:

| | Howard and Khadake 1974 | Butt et al. 1993 | file | phonondb | shell model |
| --- | --- | --- | --- | --- | --- |
| Li | 0.01280(8) | 0.01330(13) | 0.01202 (-6.1%, -9.6%) | 0.01141 (-10.9%, -14.2%) | 0.01190 (-7.1%, -10.5%) |
| F | 0.00865(4) | 0.00823(13) | 0.00882 (+2.0%, +7.2%) | 0.00778 (-10.0%, -5.5%) | 0.00816 (-5.7%, -0.9%) |

(Differences against Howard and Khadake, then against Butt et al.) The
two measured values of F differ by 5%, more than their uncertainties,
and bracket the file (+2.0% and +7.2%) and the shell model (-5.7% and
-0.9%). F no longer decides between the two, phonondb is below both
values (-10.0% and -5.5%). For Li all three are below both values, the
file closest, but with the 11% dependence on the scattering factors the
Li value does not decide either. Neither value is fully corrected for
thermal diffuse scattering, which would raise both: that would favour the
file, the softest of the three curves for both elements.

![msd](results/plots/msd.svg)

The curves of the file are kept, and proposed to stay: they fit the
thermal data as well as the shell model, and are the closest to both
measured msd of Li and to the value of F of Howard and Khadake (the shell
model is the closest to the value of F of Butt et al.).
The shell model curves (`output/LiF_sg225_LithiumFlouride_dolling.ncmat`)
reproduce the measured frequencies, the LO top included, and are the main
alternative. `output/LiF_sg225_LithiumFlouride_phonondb.ncmat` has the
phonondb curves, for comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2). At 100, 200 and 298K the file is +2.3%, -2.3% and -3.8% off, the
phonondb curves -1.7%, -3.3% and -4.3%, the shell model +2.3%, -2.1% and
-3.8%. Above, the difference grows with Cp-Cv and anharmonicity. The
mean phonon energies that give the JANAF entropy differ from those of the
curves by +2.8%, +0.6% and -0.5% (file), -1.0%, -1.8% and -2.7%
(phonondb) and +1.2%, +0.1% and -0.9% (shell model). The file and the
shell model fit equally well, phonondb is a little too stiff:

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

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF F-021
up to 300K, of the entropy up to 1100K, of the total cross section
derived from the transmissions of the thin sample of Havens and Rainwater
(EXFOR 11139015) up to 0.5 eV, where the two samples agree (the cross
sections per Li in EXFOR, with F taken out, are not used), of the msd of
Li and of F against the B of Howard and Khadake 1974 and those
recommended by Butt et al. 1993, of the phonon
dispersion (Table I of Dolling et al., and the TO and LO frequencies of
Lowndes and Martin 1969 at 2 and 290 K, against the branches of the shell
model and of phonondb, both with the mass of 7Li), and of the phonon
spectra, with the two variants as extra data files, and the summary of
`results/summary.md`.

## Open issues

- Displacements only at room temperature: Howard and Khadake 1974 (X-ray,
  temperature not stated) and the values Butt et al. 1993 recommend from
  five studies (Howard and Khadake among them), which differ by 5% for F.
  The other studies (Witte and Woelfel 1958, Merisalo and Inkinen 1966,
  Zachariasen 1968, Martin and O'Connor 1978, and Linkoaho and Merisalo
  1970 and Killean et al. 1972 cited by Howard and Khadake) were not
  read. None is corrected for thermal diffuse scattering throughout, and
  none is at other temperatures.
- Keep the curves of the file or take those of the shell model of
  Dolling et al. 1968: a choice for the maintainer, the default (keep)
  was taken and is proposed (see `open.json`).
- Renaming the file to LiF_sg225_LithiumFluoride.ncmat (FILE_NAMES.md).
- A total cross section measurement of LiF (Li-7 enriched, to see the
  scattering) would be a better validation. None was found.

## References

- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- H. Ott, Z. Kristallogr. 63, 222 (1926),
  https://doi.org/10.1524/zkri.1926.63.1.222
- J. Thewlis, Acta Cryst. 8, 36 (1955),
  https://doi.org/10.1107/S0365110X55000091
- G. Dolling, H. G. Smith, R. M. Nicklow, P. R. Vijayaraghavan and M. K.
  Wilkinson, Phys. Rev. 168, 970 (1968),
  https://doi.org/10.1103/PhysRev.168.970
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308, 473 (1969),
  https://doi.org/10.1098/rspa.1969.0021
- C. J. Howard and R. G. Khadake, Acta Cryst. A30, 296 (1974),
  https://doi.org/10.1107/S0567739474000623
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49, 171 (1993),
  https://doi.org/10.1107/S0108767392006974
- F. Gehlhaar, H. E. Fischer, H. Lemmel, K. Brix, R. Kautenburger, T. C.
  Hansen, V. Peterson and H. Kohlmann, J. Phys.: Condens. Matter 37,
  235703 (2025), https://doi.org/10.1088/1361-648X/add3a6
- W. W. Havens and J. Rainwater, Phys. Rev. 70, 154 (1946),
  https://doi.org/10.1103/PhysRev.70.154
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-1138,
  https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-ed2efcc0bbb4
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data, Monograph 9 (1998), table F-021,
  https://doi.org/10.18434/T42S31
