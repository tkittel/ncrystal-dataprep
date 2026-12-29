# NaF_sg225_SodiumFlouride

## Summary

- **Cell corrected**: a=4.634 Aa at 29.6C (Deshpande 1961, COD 9007457)
  instead of 4.62 Aa (COD 9008679, Wyckoff 1963), apparently a value in
  kX units (4.629 Aa) taken as Aa. Volume +0.9%, density from 2.8282 to
  2.8026 g/cm3, Bragg edges 0.3% longer in wavelength (e.g. (111) from
  5.335 to 5.351 Aa).
- Header: structure source and the note on the old cell, mineral name,
  melting point 1269K (NIST-JANAF, was 1266K), COD 1562978 added to the
  compatible structures, dead phonondb address replaced by the entry in
  the NIMS Materials Data Repository, tool name dropped, note that the
  sites are isotropic (no uij). F listed at (1/2,1/2,1/2) as in the CIF.
- VDOS curves unchanged (checked against phonondb, JANAF heat capacities
  and entropies, the Uiso of a CIF file, the measured phonon frequencies
  and the shell model of Buyers 1967).
- **Proposed, not applied**: the VDOS of that shell model, which
  reproduces the measured frequencies (LO top 52.3 meV, the file ends at
  43.2 meV) and fits the JANAF entropy best
  (`output/NaF_sg225_SodiumFlouride_buyers.ncmat`).
- The file name misspells Fluoride (listed in FILE_NAMES.md).

## Review of the existing file

The file cites COD 9008679 (Wyckoff, Crystal Structures vol. 1, 1963,
via AMCSD), a=4.62 Aa. The measurements give 4.633-4.639 Aa:

| Source | a [Aa] |
| --- | --- |
| COD 9008679 (Wyckoff 1963, old file) | 4.62 |
| COD 1011141 (Barth and Lunde 1927, villiaumite) | 4.614 |
| Straumanis, Ievins and Karlsons 1939 (4.62345 kX at 25C, in Aa in NBS Circular 539) | 4.63279 |
| NBS Circular 539 vol. I (Swanson and Tatge 1953), 25C | 4.6342 |
| COD 9007457 (Deshpande 1961, Acta Cryst. 14, 794), 29.6C | 4.634 |
| COD 1562978 (Shirako et al. 2012, synchrotron powder), 300K | 4.6391(5) |
| mp-682 (Materials Project, DFT) | 4.5718 |
| phonondb mp-682 (PBEsol) | 4.6282 |

COD 9008679 is 0.3% below the measurements. With 1 kX = 1.00202 Aa (as
used by NBS) it is 4.629 Aa, close to the kX value of Straumanis et al.
(4.62345 kX), so it is apparently a kX value taken as Aa, as in the LiF
entry of the same book (see LiF_sg225_LithiumFlouride). The book was not
checked. It is listed in UPSTREAM_ERRORS.md. COD 1011282 (Bragg 1920,
4.78 Aa) is not considered.

Deshpande 1961 (COD 9007457, one of a series of entries from 29.6 to
254C) is used: a database entry with a DOI and the temperature stated,
in agreement with NBS and Straumanis et al. (within 0.02% once their
values at 25C are expanded to 29.6C). The paper itself (behind Cloudflare) was not read.
Shirako et al. 2012 (from a study of NaNiF3) is 0.1% larger than all
others and is listed as compatible. NBS gives a density of 2.799 g/cm3
from its cell (new file 2.8026 from a=4.634, the CIF 2.803, old file
2.8282).

Other header points: the melting point is 1269K in NIST-JANAF (table
F-033), the file said 1266K. The phonondb address
(phonondb.mtl.kyoto-u.ac.jp) no longer resolves: replaced by the entry in
the NIMS Materials Data Repository, a later calculation of the same entry.
"Structure converted with ncrystal_onlinedb2ncmat" names a tool which no
longer exists.

## Sources

- COD 9007457, 9008679, 1562978, 1011141 (CC0), mp-682 (CC BY 4.0).
- H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 63 (1953),
  https://doi.org/10.6028/NBS.CIRC.539v1: NaF section (cell, density and
  earlier values, read in the original).
- phonondb mp-682 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96
- NIST-JANAF table F-033 (NaF, crystal), Cp per mol of NaF.
- W. J. L. Buyers 1967: measured frequencies (p. 925 text, Tables II and
  V), shell model parameters (Table III) and model frequencies (Table V,
  to check the recalculation).
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'NAF\b|NA-F\b|SODIUM.?FLUOR' --process ''` (26 subentries, all sample
  lines read), `'11-NA-CMP' --process ''` (4, all NaCl, Na2SO4 or NaNO3),
  `'9-F-CMP'` (2, MgF2), `'11-NA-23\('` with `--emax 1` (12, none on
  NaF). No total cross sections of NaF in the thermal range. NaF was
  used for single values only: Dunning et al. 1935 (12634010, F, one
  Maxwellian average), Goldhaber and Briggs 1937 (22518020, Na
  scattering), Koester et al. 1988 and 1990 (derived scattering lengths,
  and 22217019 at 1970 eV), Merzbacher et al. 1959 (11367, keV
  resonances). None is useful for validation.

## Structure

Rock salt (Fm-3m), Na at (0,0,0), F at (1/2,1/2,1/2), a=4.634 Aa. Bragg
cross sections of the structures compared:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
are compared with those of the current phonondb entry, analysed here with
phonopy (Born charges included, `scripts/phonons.py`, no imaginary modes,
PBEsol cell only 0.13% smaller than measured), and with those of the shell
model VI of Buyers 1967 (recalculated with `scripts/shellmodel.py` from the
parameters of his Table III):

| | msd at 293K, file | phonondb curve | phonopy | shell model | mean energy, file | phonondb | shell model |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.01256 | 0.01151 | 0.01122 | 0.01091 Aa^2 | 25.67 | 25.97 | 26.44 meV |
| F | 0.01214 | 0.01144 | 0.01115 | 0.01089 Aa^2 | 28.48 | 28.76 | 29.18 meV |

(msd from NCrystal for the curves, and directly from phonopy.)

![VDOS](results/plots/vdos.svg)

Buyers measured the dispersion of NaF at room temperature by inelastic
neutron scattering. Only a few frequencies are tabulated (the rest is in
figures). Against the shell model and phonondb (THz, 1 THz = 4.136 meV,
wave vectors in units of 2pi/a):

| | measured | shell model | phonondb |
| --- | --- | --- | --- |
| Gamma TO, LO (q to 0, Table II) | 7.51(8), 12.65(35) | 7.43, 12.44 | 7.34, 12.10 |
| TA (0,0,1) | 4.39(4) | 4.33 | 4.19 |
| LO (0,0,0.984) | 8.52(15) | 8.32 | 8.52 |
| LA (0,0,0.972) | 7.94(18) | 7.76 | 7.78 |
| TO (0.488,0.488,0.488) | 6.19(7) | 6.11 | 5.95 |
| LA (0.988,0.988,0) | 7.65(8) | 7.71 | 7.61 |

`scripts/plots.py` takes the phonondb mode of the same index as the model
mode nearest to the measurement. For the two LA rows that is another
branch: the phonondb LA frequencies are 7.62 at (0,0,0.972) and 7.78 at
(0.988,0.988,0) (mean deviation over all 20 then -2.6%, rms 3.9%).

and 13 frequencies off the symmetry directions (Table V). Over all 20, the
model is off by -0.5% on average (rms 2.4%, at most +7%), phonondb by
-2.5% (rms 3.6%, at most -7%). The model reproduces the model frequencies
of Table V within 0.012 THz only with a=4.62 Aa (with the measured 4.634
Aa they come out about 0.4% lower), so that cell is used. The LO branch
reaches 52.3 meV. The file ends at 43.2 meV with a peak at 41 meV, so the
calculation behind it probably lacked the LO-TO splitting (phonondb with
Born charges reaches 50 meV). The shell model curves are stiffer than
those of the file: msd 13% (Na) and 10% (F) lower, mean energies 3% and
2% higher.

The only measured displacements found with numbers are the Uiso at 300K
of COD 1562978 (Shirako et al. 2012, synchrotron powder): F 0.012(5) Aa^2
agrees with all curves, Na 0.005(3) Aa^2 is 2.0-2.6 sigma below them.
These uncertainties are too large to choose:

![msd](results/plots/msd.svg)

The curves of the file are kept. Proposed, not applied: the shell model
curves, as they reproduce the measured frequencies, the LO top included,
and fit the JANAF entropy best (see below). The file
`output/NaF_sg225_SodiumFlouride_buyers.ncmat` has them, and
`output/NaF_sg225_SodiumFlouride_phonondb.ncmat` the phonondb curves, for
comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
2). At 100, 200 and 298K the file is +4.7%, -1.0% and -3.4% off, the
phonondb curves +3.5%, -1.4% and -3.6%, the shell model +1.5%, -2.0% and
-3.9%. Above, the difference grows with Cp-Cv and anharmonicity. The mean
phonon energies that give the JANAF entropy are higher than those of the
curves by 2.4%, 3.0% and 2.2% (file), 1.4%, 1.8% and 0.9% (phonondb) and
0.5%, 0.3% and -0.7% (shell model). The file is too soft, the shell model
fits best:

![Heat capacity](results/plots/heatcapacity.svg)

No measured total cross sections (see Sources). Old and new file at 293.15
and 77K: only the Bragg edges move:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF F-033
up to 300K, of the entropy up to 1200K, of the phonon dispersion (the
frequencies of Buyers on the symmetry directions, against the branches of
the shell model and of phonondb, with the modes named by their
polarisation, the LA mode at (0.988,0.988,0) taken as the higher of the
two polarised along the wave vector), and of the phonon spectra, with the
two variants as extra data files, and the summary of `results/summary.md`.
The Uiso of COD 1562978 are not shown: NaF was a second phase in that
refinement of NaNiF3 samples, and the uncertainties are 40 to 60%.

## Open issues

- Measured Debye-Waller factors to check the msd of the curves
  (not asked for).
- Keep the curves of the file or take those of the shell model of Buyers
  1967 (or of phonondb): a choice for the maintainer, the default (keep)
  was taken.
- Renaming the file to NaF_sg225_SodiumFluoride.ncmat (FILE_NAMES.md).

## References

- V. T. Deshpande, Acta Cryst. 14, 794 (1961),
  https://doi.org/10.1107/S0365110X61002357
- H. E. Swanson and E. Tatge, Standard X-ray diffraction powder patterns,
  NBS Circular 539, vol. I (1953), https://doi.org/10.6028/NBS.CIRC.539v1
- W. J. L. Buyers, Phys. Rev. 153, 923 (1967),
  https://doi.org/10.1103/PhysRev.153.923
- Y. Shirako et al., J. Solid State Chem. 191, 167 (2012),
  https://doi.org/10.1016/j.jssc.2012.03.004
- A. Togo, phonondb, mp-682,
  https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96
