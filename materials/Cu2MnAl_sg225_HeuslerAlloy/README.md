# Cu2MnAl_sg225_HeuslerAlloy

## Summary

- **New material**, parked: the Heusler alloy Cu2MnAl (L2_1, Fm-3m), a
  ferromagnet (Curie point 622K as quoted by Neubauer et al. 2012) used
  for polarising neutron monochromators, and as a test powder in the
  examples of McStas (NCrystal issue 385). There is no file of it in
  NCrystal 4.4.6.
- **Structure**: L2_1 with Al on 4a, Mn on 4b and Cu on 8c, cell
  a=5.95Aa of Wyckoff 1931 (COD 5910083, the only COD entry, temperature
  not stated). No measured displacements or degree of order are held
  (papers in `open.json`).
- **Dynamics**: no candidate VDOS exists. phonondb has no entry for
  Cu2MnAl, and the open data of the Materials Project hold no phonons of
  mp-3574. The own spin-polarised DFPT (`scripts/dft.py`, about 14 hours
  on four cores) is queued. Until it has run, no VDOS is proposed and no
  data file is made.
- **Not modelled by any data file**: magnetic scattering and
  polarisation. For unpolarised neutrons the magnetic Bragg intensity
  adds 61% to the nuclear one at (111), 21% at (311), 11% at (200) and 7%
  at (220) (300K, moments in random directions, section "Magnetic
  scattering").
- **Validation data**: none on Cu2MnAl in EXFOR, no measured phonon
  dispersion or elastic constants found, the low temperature heat
  capacity of Fenander et al. 1968 not held (`open.json`).

## Review of the existing file

None: Cu2MnAl is not in the standard library of NCrystal 4.4.6.

## Sources

- COD 5910083: R. W. G. Wyckoff, The Structure of Crystals, 2nd edition (The
  Chemical Catalog Company, New York, 1931), p. 260, entered in COD by Portland
  State University. Fm-3m, a=5.95Aa, Al (0,0,0), Cu (1/4,1/4,1/4), Mn
  (1/2,1/2,1/2). No temperature, no displacements, three figures of the cell
  (the unit, kX or Aa, can not be told from the entry: they differ by 0.2%).
  **Used** (cell of the own calculation). It is the only COD entry with exactly
  the elements Cu, Mn and Al.
- A. Neubauer et al., Nucl. Instrum. Methods A 688 (2012) 66,
  https://doi.org/10.1016/j.nima.2012.06.012 (open copy arXiv:1207.2803, read):
  single crystals grown by optical floating zone. Magnetisation saturates at 3.6
  Bohr magnetons per formula unit at 4K and 3.2 at 300K (all samples within 3%).
  Neutron diffraction of the (111), (400) and (333) reflections (mosaic only, no
  structure refinement). The (111) reflection used for polarisation exists only
  with the order of Al and Mn of L2_1. The (111) angle was set for a=5.996Aa,
  with no source given and no measured cell in the paper. Cu2MnAl crystallises
  in L2_1 near 1125K, is metastable, and decomposes below about 923K (into
  Cu9Al4, Cu3Mn2Al and beta-Mn) so slowly that fast cooled samples keep L2_1 at
  room temperature. **Used** (moment, order).
- Materials Project mp-3574 (CC BY 4.0), from its open data on AWS (database
  release 2025-09-25, no API key needed): the magnetism document (ferromagnetic,
  3.50 Bohr magnetons per formula unit, 3.4 on Mn, cell volume 51.91Aa^3,
  a=5.922Aa) and the elasticity document (a=5.936Aa, moments 3.41 on Mn, 0.05 on
  Cu, -0.04 on Al, C11=143, C12=117 and C44=103 GPa). Both are spin-polarised
  DFT. The functional is not stated in the documents. The CIF and phonons of
  mp-3574 need MATERIALSPROJECT_USER_API_KEY, which was not set:
  `scripts/fetch.py` fetches them when it is.
- phonondb: no entry. The NIMS Materials Data Repository was searched for
  AlCu2Mn, Cu2MnAl and the Materials Project number 3574.
- Materials Project phonons: the phonon collection of its open data (release
  2025-09-25, 1513 entries, all DFPT) has no mp-3574. Whether the newer phonons
  (pheasy) cover it needs the API key (not checked).
- Magnetic form factor: <j0> of Mn2+ and of the neutral Mn atom (P. J. Brown,
  International Tables for Crystallography C, section 4.4.5), as listed in the
  periodictable package (public domain).
- SG15 pseudopotentials of Cu, Mn and Al (CC BY-SA 4.0, M. Schlipf and F. Gygi,
  Comput. Phys. Commun. 196 (2015) 36), for the own calculation.
- EXFOR (`ncdataprep exfor`, any process, below 100 eV): no subentry matches
  CU2MNAL, CU-2-MN-AL or HEUSLER, and the matches of CU.*MN.*AL and MN.*AL.*CU
  are other samples that list these elements as impurities. For the element data
  of Mn, in no data file of NCrystal 4.4.6, there are total cross sections of
  Mn-55 below 10 eV: Cote et al. 1964 (11678003), Adib et al. 1976 (30469005),
  Koester et al. 1993 (22241013). Not fetched until there is a data file to
  compare.

Searched (Crossref, OpenAlex, titles with Cu2MnAl) and not found: a
measured phonon dispersion of Cu2MnAl, measured elastic constants, a
structure refinement with displacements, heat capacities other than the
low temperature measurement of Fenander et al. 1968. Papers known only by
their titles (not held): Johnston and Hall 1968 (X-ray structure),
Felcher et al. 1963 (neutron diffraction), Fenander et al. 1968 (specific
heat), Kimura et al. 1962 (partial order at high temperature), Rakhecha
et al. 1978 (polarised neutrons, moment density), Mavrodiev et al. 1990
(thermal expansion), Tajima et al. 1977 (spin waves).

## Structure

L2_1 (Fm-3m, sg 225): Al 4a (0,0,0), Mn 4b (1/2,1/2,1/2), Cu 8c
(1/4,1/4,1/4). All sites are cubic (m-3m for Al and Mn, -43m for Cu), so
the displacements are isotropic and the file will have no uij.

| Source | a [Aa] | Density [g/cm3] | Note |
| --- | --- | --- | --- |
| COD 5910083 (Wyckoff 1931) | 5.95 | 6.591 | used, temperature not stated |
| mp-3574, magnetism document | 5.922 | | spin-polarised DFT |
| mp-3574, elasticity document | 5.936 | | spin-polarised DFT |

The cell of COD 5910083 has three figures and no temperature. A precise
cell at room temperature (Johnston and Hall 1968) and a neutron
refinement (Felcher et al. 1963) are requested in `open.json`: they also
give the degree of order and possibly displacements.

Order: with Al and Mn mixed on 4a and 4b (B2 order) the reflections with
odd h, k, l, (111), (311), (331), lose their nuclear and magnetic parts,
as their nuclear structure factor is 4(b_Al - b_Mn) per conventional cell
(the Cu terms cancel). The polarising use of the (111) reflection
(Neubauer et al. 2012) shows L2_1 order in monochromator crystals. The
file will assume full L2_1 order. Samples quenched from above the
order-disorder transition, or partly decomposed, differ.

### Magnetic scattering

NCrystal has no magnetic scattering, and a data file can not describe
polarisation. `scripts/magnetic.py` estimates what is missing for
unpolarised neutrons: the magnetic over the nuclear Bragg intensity per
reflection, with the whole moment on Mn (3.2 Bohr magnetons per formula
unit at 300K, 3.6 at 4K, Neubauer et al. 2012), magnetic amplitude 2.695
fm per Bohr magneton times the <j0> form factor of Mn2+, the scattering
lengths of NCrystal (Al 3.449, Mn -3.730, Cu 7.718 fm), and no
Debye-Waller factors. Orientation factor 2/3 for moments in random
directions (no field), 1 for moments saturated perpendicular to Q (a
monochromator in a field).

| hkl | d [Aa] | \|F_N\| [fm] | 300K, random | 300K, saturated | 4K, random |
| --- | --- | --- | --- | --- | --- |
| 111 | 3.435 | 28.7 | 0.610 | 0.915 | 0.772 |
| 200 | 2.975 | 62.9 | 0.110 | 0.165 | 0.139 |
| 220 | 2.104 | 60.6 | 0.068 | 0.102 | 0.086 |
| 311 | 1.794 | 28.7 | 0.206 | 0.309 | 0.261 |
| 222 | 1.718 | 62.9 | 0.038 | 0.057 | 0.048 |
| 400 | 1.488 | 60.6 | 0.025 | 0.038 | 0.032 |
| 331 | 1.365 | 28.7 | 0.080 | 0.120 | 0.101 |
| 420 | 1.331 | 62.9 | 0.015 | 0.022 | 0.019 |
| 422 | 1.214 | 60.6 | 0.010 | 0.015 | 0.013 |

With the form factor of the neutral Mn atom the ratios are 5 to 10% lower down
to d=1.2Aa (0.582 against 0.610 at (111)), 12% at d=1Aa. The odd reflections
carry the large magnetic parts, as their nuclear amplitude is small. In
saturation the magnetic amplitude at (111), 27.5 fm, is close to the nuclear
one, 28.7 fm: hence the use as a polariser, where one spin state is reflected
with amplitude F_N + F_M and the other with F_N - F_M. Spin wave scattering is
missing too. The full table (to d=1Aa) is in `results/magnetic.json`.

## Dynamics

### Candidates

None exists yet:

- phonondb: no entry for Cu2MnAl.
- Materials Project: mp-3574 is a ferromagnetic spin-polarised
  calculation (3.50 Bohr magnetons per formula unit), so its phonons would
  be magnetic too, but none are in its open data. The pheasy phonons are
  to be checked with the API key (`scripts/fetch.py` fetches them if they
  exist, as a candidate).
- Measured phonons: none found.

So no VDOS is proposed until the own DFPT has run.

### Own calculation

`scripts/dft.py`, queued, not run (another DFPT run occupies the
machine). Quantum ESPRESSO (DFPT), PBE, spin-polarised (collinear),
SG15 norm-conserving pseudopotentials with semicore states (Cu 19, Mn 15,
Al 11 electrons, 64 per cell), in the primitive cell of 4 atoms at the
measured cell a=5.95Aa:

- cutoff 80 Ry: the SG15 potentials are optimised up to wave vectors of 8.82
  (Cu), 7.86 (Mn) and 10.30 (Al, 2s channel) 1/bohr, i.e. 78, 62 and 106 Ry, and
  materials/Al_sg225 uses 80 Ry with the same Al potential.
- Marzari-Vanderbilt smearing 0.02 Ry, k-points 6x6x6 unshifted (864 per atom of
  the cell).
- q-points 4x4x4 (8 irreducible), with X, L, the midpoints of Gamma-X and
  Gamma-L, and (1/2,1/2,0)2pi/a along Gamma-K on the grid. Force constants on a
  4x4x4 supercell (256 atoms).
- starting moment on Mn only. The script stops before ph.x if the SCF gives a
  total moment outside 3.0 to 4.2 Bohr magnetons per cell (measured 3.6 at 4K,
  mp-3574 3.50 at a=5.922Aa).
- analysis with phonopy (`ncdataprep.phonons.analyse`): VDOS per element, msd
  and mean energies at 293K, into `output/vdos_dfpt.txt` and `output/dft.json`,
  with the force constants in `output/dfpt_fc.tar.xz`.

Static checks done: the pw.x input (species Cu, Mn, Al with the masses of
NCrystal, starting magnetisation on species 2, Mn), 64 valence electrons,
the 48 operations of Fm-3m found by spglib for the cell with its
magnetic species, and the parser of the moments and pressure on text in
the output format of the pw.x of QE 7.6 (its format strings).

Run time on four cores: ph.x works on k and k+q for each irreducible q,
counted with spglib for the little group of each q (the method gives
exactly the k-points of the ph.x runs of materials/Ba_sg229 and the 10^3
k-point run of materials/Cs_sg229): 16, 112, 64, 96, 252, 150, 60 and 82,
832 in all. Calibrated on materials/ZnS_sg216_Sphalerite (2 atoms, 80 Ry,
13 bands, about 3.6 s per k-point) and materials/Ba_sg229 (1 atom, 50 Ry,
0.54 s per k-point): per k-point twice the perturbations of ZnS, about
35 bands per spin against 13, 1.33 times the plane waves and two spins,
so 50 to 67 s. Total 12 to 16 hours, about 14, above the aim of 12 hours.
Other choices: q-points 2x2x2 with k-points 6x6x6 (140 k-points, about
2.5 hours) or 8x8x8 (277, about 5 hours) fold the force constants beyond
about 4Aa (the Mn-Mn distance is 4.2Aa). k-points 8x8x8 with q-points
4x4x4 (1795, about 30 hours) would test the k-point convergence: the
Materials Project elastic constants give a small C' = (C11 - C12)/2 =
13 GPa, i.e. a soft transverse branch along [110], which can be sensitive
to the k-points (as for Cs in materials/Cs_sg229).

## Validation

For the VDOS of the own calculation, once run:

- heat capacity: only the low temperature specific heat of Fenander et
  al. 1968 is known (not held, `open.json`). Measured Cp contains an
  electronic part (gamma T) and a spin wave part (T^3/2), to remove
  before comparing with the harmonic Cv.
- elastic constants and phonon dispersion: no measurements found
  (`open.json` asks for any). The Materials Project elastic constants are
  a calculation, a comparison only.
- displacements: no measured Debye-Waller factors found.
- total cross section: no EXFOR data on Cu2MnAl. The element data of Mn
  can be checked against the Mn-55 data named in Sources.

## Open issues

- The cell at room temperature, the degree of order and any measured
  displacements (Johnston and Hall 1968, Felcher et al. 1963).
- The own DFPT (about 14 hours), and its k-point convergence (about 30
  hours with 8x8x8 k-points).
- Magnetic Bragg and spin wave scattering, and polarisation, are outside
  what NCrystal models. A data file can only state them in its header.

## References

- R. W. G. Wyckoff, The Structure of Crystals, 2nd edition (1931),
  p. 260, COD 5910083.
- A. Neubauer, F. Jonietz, M. Meven, R. Georgii, G. Brandl, G. Behr, P.
  Boeni and C. Pfleiderer, Nucl. Instrum. Methods A 688 (2012) 66,
  https://doi.org/10.1016/j.nima.2012.06.012, arXiv:1207.2803.
- G. B. Johnston and E. O. Hall, J. Phys. Chem. Solids 29 (1968) 193,
  https://doi.org/10.1016/0022-3697(68)90062-0 (not held).
- G. P. Felcher, J. W. Cable and M. K. Wilkinson, J. Phys. Chem. Solids
  24 (1963) 1663, https://doi.org/10.1016/0022-3697(63)90112-4 (not held).
- N. G. Fenander, L. Wiktorin and H. P. Myers, J. Phys. Chem. Solids 29
  (1968) 1973, https://doi.org/10.1016/0022-3697(68)90047-4 (not held).
- P. J. Brown, International Tables for Crystallography C, section 4.4.5
  (magnetic form factors).
- M. Schlipf and F. Gygi, Comput. Phys. Commun. 196 (2015) 36,
  https://doi.org/10.1016/j.cpc.2015.05.011 (SG15).
- Materials Project mp-3574,
  https://next-gen.materialsproject.org/materials/mp-3574
