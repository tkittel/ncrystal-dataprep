# KF_sg225_PotassiumFlouride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found, so there is no quick fix.
- **Proposed, not applied**: the VDOS curves of the phonondb calculation
  of mp-463 in the NIMS Materials Data Repository with the non-analytic
  term (LO-TO splitting), with a header following `docs/ncmat_style.md`
  (`output/KF_sg225_PotassiumFlouride.ncmat`). It fits the measured
  entropy, heat capacity, optical frequencies at Gamma and temperature
  factor better than the curves of the file, but is itself still a little
  soft at low energies. The validation page is written for this proposed
  file as the data file.
- Header problems of the file, to fix with any change of it: dead phonondb
  address, a third author (Kolesnikov) wrongly given for the OCLIMAX paper,
  a line of 81 characters, the name of a tool which no longer exists, no
  book title in the Wyckoff reference, the start of the VDOS grid at
  7.25meV and the missing LO-TO splitting not stated, F written at
  (0,0,1/2) instead of (1/2,1/2,1/2) of the CIF file (same orbit 4b).
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

Structure: COD 9008652 (Wyckoff, Crystal Structures vol. 1, 1963, p.
85-237, via AMCSD 0011330) has a=5.347 Aa and density 2.524 g/cm3. Both
are the values of the NBS powder pattern at 26C (H. E. Swanson and E.
Tatge, NBS Circular 539 vol. I (1953), p. 64, read in the original), so
the cell is a room temperature cell in angstrom (not in kX units, as the
Wyckoff cells of LiF and NaF were). NBS lists earlier values converted to
angstrom: 5.37 (Posnjak and Wyckoff 1922), 5.344 (Broch, Oftedal and Pabst
1929), 5.367 (Finch and Fordham 1938, electron diffraction), 5.34 (Mehmel
1948). COD 1010978 (Broch et al. 1929, a=5.3437(35)) agrees within 0.06%
and is listed as compatible in the file. These two are the only rock salt
KF entries of COD. The file density, 2.5242 g/cm3, follows from its cell.
The phase range, 0 to 1131K, agrees with the melting point of NIST-JANAF
(table F-017).

mp-463 (Materials Project, rock salt KF, a=5.3088 Aa from DFT, 0.7%
smaller than measured) is cited and compatible. Its phonondb entry has the
PBEsol cell a=5.3682 Aa, 0.4% larger than measured.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists. The Wyckoff reference has no book title (COD:
  Crystal Structures, vol. 1).
- The OCLIMAX reference gives three authors: Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J. Ramirez-Cuesta.
  Its first line has 81 characters.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves.
  The entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8),
  a calculation of the same entry made after 2018.
- The VDOS grid starts at 7.25 meV (NCrystal fills the part below with
  E^2), and the curves lack the LO-TO splitting: neither is stated.
- F is at (0,0,1/2), the CIF file has (1/2,1/2,1/2): the same orbit (4b),
  so nothing changes.

None of these is an error of the data, so the file stays as it is until
the maintainer decides on the VDOS (see `open.json`). The proposed file
fixes all of them.

## Sources

- COD 9008652, 1010978 (CC0), mp-463 (CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 64 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: KF section (cell, density and
  earlier values).
- phonondb mp-463 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8
- NIST-JANAF table F-017 (KF, crystal and liquid), Cp and S per mol of KF.
  Below 323 K from the adiabatic calorimetry of Westrum and Pitzer 1949
  (16 to 323 K, quoted by NIST-JANAF, not read), tabulated at 100, 200,
  298.15 and 300 K only, with S(298.15 K) = 66.547 +- 0.21 J/(K mol).
- R. P. Lowndes and D. H. Martin 1969: TO frequency at Gamma (far infrared
  transmission of thin films, Table 3), static (Table 2) and
  high-frequency (Table 6) dielectric constants of KF at 2 and 290 K, from
  which the LO frequency follows by the Lyddane-Sachs-Teller relation.
  The values of KF, from an independent transcription of the tables, are
  in `input/lowndes1969_tables.csv`.
- N. M. Butt, J. Bashir and M. Nasir Khan 1993, Table 1: the recommended
  temperature factor of KF at 293 K. Only the mass-weighted mean of those
  of K and F is given, Bbar = 1.21(2) Aa^2 (and a Debye temperature of
  316(3) K), from Beg et al. 1981 (concentration dependence of the Debye
  temperature of KxRb1-xF) and Buhrer 1970 (lattice dynamics of KF),
  neither read. The compilation takes values with and without correction
  for thermal diffuse scattering, which lowers refined temperature factors
  when left out. In `input/butt1993_table1.csv` (from an independent
  transcription of the table).
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''`):
  `'\bKF\b'`, `'\bK-F\b'`, `'POTASSIUM.?FLUOR'`, `'19-K-CMP'`,
  `'9-F-CMP'`, all below 100 eV. Found: one Maxwellian-averaged K
  scattering cross section from a KF sample (Goldhaber 1937, 22518027),
  K41Cl and K metal transmissions (Guber 2007, 14155004) and F compounds
  other than KF (Teflon, fluoropolymers, MgF2). The triage also found MeV
  totals of KF (Abfalterer et al., 13753013, 13794006). No total cross
  sections of KF in the thermal or epithermal range.
- Searched without result for open access tables: measured phonon
  dispersion of KF (Buhrer 1970 is the only measurement found), low
  temperature heat capacity tables (Westrum and Pitzer 1949), inelastic
  spectra of KF powder, temperature factors of K and F separately. The
  elastic constants of KF (Lewis, Lehoczky and Briscoe 1967, at 4.2 and
  300 K) were not read.

## Structure

Rock salt (Fm-3m), K at (0,0,0), F at (1/2,1/2,1/2), a=5.347 Aa. Bragg
cross sections of the two COD structures and of mp-463:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file come from phonondb (version of 2018-04-17)
through OCLIMAX (K. Ramic), on a grid from 7.25 to 33.25 meV. The triage
showed that they match the phonondb entry of the NIMS repository without
the non-analytic term, shifted down by about half their grid step (0.12
meV), and that the excess of their msd over phonopy comes from the missing
LO-TO splitting (about 2%), the E^2 filling below 7.25 meV and extra
weight of the OCLIMAX curves up to about 10 meV.

The phonondb entry of the NIMS repository is analysed with phonopy
(`scripts/phonons.py`, Born charges included, no imaginary modes, PBEsol
cell 0.4% larger than measured). Its curves (Gaussian smearing on a 109^3
mesh) are the candidate
`output/KF_sg225_PotassiumFlouride_phonondb.ncmat`:

| | msd at 293K, file | phonondb curve | phonopy (extrapolated) | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| K | 0.01758 | 0.01577 | 0.01571 Aa^2 | 16.79 | 17.06 meV |
| F | 0.01883 | 0.01740 | 0.01735 Aa^2 | 23.14 | 23.40 meV |

The phonopy msd converge slowly with the mesh (31^3, 41^3, 61^3: K
0.01532, 0.01542, 0.01551 Aa^2), so they are extrapolated linearly in
1/mesh from the last two. Without the non-analytic term phonopy gives
1.8% more (27^3 mesh: K 0.01555 against 0.01526, F 0.01721 against
0.01690 Aa^2). The curves of phonondb reach 40.5 meV, those of the file
end at 33.25 meV:

![VDOS](results/plots/vdos.svg)

### Optical modes at Gamma

Lowndes and Martin 1969 give the TO frequency and the dielectric
constants, so the LO frequency follows from w_LO = w_TO sqrt(e0/einf):

| | TO | LO |
| --- | --- | --- |
| Lowndes and Martin, 290 K | 194 cm-1, 24.05 meV | 334.5 cm-1, 41.47 meV |
| Lowndes and Martin, 2 K | 201.5 cm-1, 24.98 meV | 334.0 cm-1, 41.41 meV |
| phonondb with Born charges | 23.25 meV | 39.19 meV |
| phonondb without (as the file) | 23.25 meV | 23.25 meV |

phonondb is 3.3% (TO) and 5.5% (LO) below the measurements at 290 K, and
7% (TO) below those at 2 K. The file lacks the LO branch beyond 33 meV
altogether:

![Dispersion](results/plots/dispersion.svg)

The measured dispersion of KF (inelastic neutron scattering at room
temperature, Buhrer 1970) is in a publication that could not be obtained
(`open.json`). It would show where the phonondb branches are soft, and
gives a model fitted to the measurements (as the shell model of Buyers
1967 for NaF, see NaF_sg225_SodiumFlouride).

### Displacements

The only measured displacements found are the mass-weighted mean
temperature factor of Butt et al. 1993 at 293 K, Bbar = 1.21(2) Aa^2,
against 1.421 Aa^2 from the curves of the file (+17.4%, 10.5 sigma) and
1.287 Aa^2 from those of phonondb (+6.4%, 3.9 sigma, phonopy extrapolated
1.283):

![msd](results/plots/msd.svg)

Both are higher. Neglected thermal diffuse scattering lowers refined
temperature factors, and anharmonicity raises the true displacements over
harmonic ones at 293 K, so the measurement points to curves still stiffer
than those of phonondb, as do the optical frequencies and the heat capacity
at 100 K (see Validation).

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2). At 100, 200 and 298.15K the file is +2.3%, -2.1% and -3.6% off, the
phonondb curves +1.5%, -2.3% and -3.7%. A harmonic Cv can not exceed Cp:
both are too soft at low energies, the file more. The mean phonon energies
that give the entropy of NIST-JANAF are higher than those of the curves by
2.6%, 2.6% and 1.5% (file) and 1.2%, 0.9% and -0.3% (phonondb) at 100, 200
and 298.15 K. At 298.15 K the harmonic entropy is 67.27 J/(K mol KF) for
the file (+3.5 sigma of the stated 0.21 J/(K mol)) and 66.40 for phonondb
(-0.7 sigma), against 66.547. At higher temperatures anharmonic
softening raises the measured entropy over harmonic ones:

![Heat capacity](results/plots/heatcapacity.svg)

A check, not proposed: the phonondb curves with all energies scaled by
1.02 give Cv/Cp-1 of -0.1% at 100 K, entropies -0.2% (100 K) and -1.6%
(298.15 K, where anharmonicity is expected to raise the measured value)
from NIST-JANAF, and Bbar = 1.238 Aa^2 (+1.4 sigma). Scaled by 1.035 (the
TO frequency at 290 K): Bbar 1.204 Aa^2, but Cv 1.3% and entropy 2.4%
below at 100 K. A measured dispersion should decide this rather than a
scale factor.

No measured total cross sections (see Sources). The proposed file against
the file of NCrystal 4.4.6: the total cross section changes by -0.4% to
+0.4% below 6 Aa and -0.2% at 10 Aa at 293.15K, the coherent elastic one
by +7.8% at 1 Aa and +3.0% at 2 Aa (through the msd), Bragg edges do not
move:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file
(`output/KF_sg225_PotassiumFlouride.ncmat`, VDOS of phonondb with the
LO-TO splitting) as the data file: plots of the heat capacity against
NIST-JANAF F-017 up to 300K (where Cp - Cv exceeds the differences between
the candidates), of the entropy up to 1100K, of the phonon dispersion (the
optical frequencies at Gamma of Lowndes and Martin 1969, against the
branches of phonondb with the non-analytic term, tied to the data file)
and of the phonon spectra, and the summary of `results/summary.md`. No
extra data file: the file of NCrystal 4.4.6 is not shipped, and the
comments and the summary give the numbers of its curves (OCLIMAX,
phonondb input files of 2018, without the LO-TO splitting) by their
source. The branches without the non-analytic term are in the dispersion
plot of the Dynamics section only. The temperature factor of Butt et al. 1993 is a
mean over both elements, which the msd plots of the website can not show:
it is in the msd plot of the Dynamics section, and in the comment of the
entropy plot.

## Open issues

- The VDOS: keep the curves of the file, or take those of phonondb with
  the LO-TO splitting (proposed). Both are soft at low energies against
  the heat capacity at 100 K, the optical frequencies and the temperature
  factor.
- Measured phonon dispersion (Buhrer 1970) and low temperature heat
  capacities (Westrum and Pitzer 1949): requested in `open.json`.
- The header problems listed in the Summary, if the VDOS is kept.
- Renaming the file to KF_sg225_PotassiumFluoride.ncmat (FILE_NAMES.md).

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1, 2nd ed. (1963), COD 9008652.
- E. Broch, I. Oftedal and A. Pabst, Z. Phys. Chem. B 3 (1929) 209, COD
  1010978.
- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table F-017.
- E. F. Westrum and K. S. Pitzer, J. Am. Chem. Soc. 71 (1949) 1940,
  https://doi.org/10.1021/ja01174a012 (as quoted by NIST-JANAF).
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  https://doi.org/10.1098/rspa.1969.0021
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
  https://doi.org/10.1107/S0108767392006974
- W. Buhrer, Phys. Status Solidi B 41 (1970) 789,
  https://doi.org/10.1002/pssb.19700410235 (not read).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-463,
  https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-bd3c4b0834e8
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
