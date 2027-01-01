# Al4C3_sg166_AluminiumCarbide

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found that a quick fix could
  correct.
- **Proposed, not applied** (`output/Al4C3_sg166_AluminiumCarbide.ncmat`,
  questions in `open.json`):
  - the VDOS curves of the phonondb calculation of mp-1591 (PBEsol, with
    Born charges) as calculated with phonopy, instead of the curves made
    with OCLIMAX from the 2018 version of the same entry. The harmonic Cv
    of the file is 74%, 36% and 12% above the measured Cp of Furukawa et
    al. 1965 at 30, 50 and 100 K, that of phonondb 9.7%, 7.4% and 3.7%.
    The harmonic entropy at 298.15 K is 94.75 (file) and 90.57 (phonondb)
    J/(K mol Al4C3), measured 88.969. The msd at 293 K go down by 16% (Al)
    and 12% (C).
  - the structure of the single crystal refinement of Gesing and Jeitschko
    1995 (R = 0.033) instead of the powder study of von Stackelberg and
    Schnorrenberg 1934: positions differ by up to 0.042 Aa, which changes
    the Bragg cross sections by 6.5% on average (31% at most) in the same
    cell. Lattice parameters a = 3.335 (+0.18%), c = 24.967 Aa (-0.05%),
    density 2.9821 g/cm3 (-0.3%).
  - shapes of the anisotropic displacements (uij) of all four sites from
    phonondb at 293 K (anisotropy 0.07 to 0.46). They change the Bragg
    cross sections by only 0.07% on average (0.2% at most).
  - a header following `docs/ncmat_style.md`, with the decomposition at
    2425 K (Deffrennes et al. 2019) instead of 2470 K.
- An alternative with the force constants of the Materials Project and
  their Born charges (`output/Al4C3_sg166_AluminiumCarbide_mp.ncmat`) is
  closer to the measured heat capacity below 100 K (Cv 5.0%, 5.7% and 3.5%
  above Cp at 30, 50 and 100 K, against 9.7%, 7.4% and 3.7% for
  phonondb), with msd within 1% of phonondb. It is shown as an extra data
  file. Whether to propose it instead is a question for the maintainer
  (`open.json`).
- The measured displacements of Gesing and Jeitschko 1995 (X-ray) agree
  with phonondb for C (Ueq 0.0042 against 0.0043 Aa^2), but are 60% larger
  for Al (0.0070 against 0.0044 Aa^2), which the heat capacity rules out.

## Review of the existing file

Structure: COD 1540874 (von Stackelberg and Schnorrenberg 1934, powder
X-ray diffraction), R-3m, a = 3.329, c = 24.98 Aa, Al at z = 0.128 and
0.293, C at 0 and 0.217, density 2.9913 g/cm3. The data file matches the
entry. The publication is "Die Struktur des Aluminiumcarbids Al4C3", Z.
Phys. Chem. 27B (1934) 37-49, https://doi.org/10.1515/zpch-1934-0107
(Crossref). COD gives the title without "Al4C3". The positions are given to
three digits only, and differ from the single crystal refinement of Gesing
and Jeitschko 1995 by 0.0017 (Al at 0.128, 24 standard deviations of the
refinement), 0.0012 (Al at 0.293) and 0.0002 (C at 0.217). Gesing and
Jeitschko compare their lattice parameters with those of von Stackelberg
and Schnorrenberg converted from kX units (a = 3.332, c = 24.99 Aa): the
cell of the COD entry (3.329, 24.98 Aa) is close to that, so it is not a
cell left in kX units.

mp-1591 (Materials Project, R-3m, a = 3.3330, c = 24.9156 Aa) is cited and
has the same structure.

Header, against `docs/ncmat_style.md`:

- "Structure converted with ncrystal_onlinedb2ncmat from:" names a tool
  which no longer exists, the title of the reference is incomplete, and
  journal and DOI are missing.
- The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer answers. The
  entry is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/476a167f-09d6-4154-95b2-61e7296f901c).
- The OCLIMAX reference has a third author (Kolesnikov): Crossref (doi
  10.1021/acs.jctc.0c00569) has only Y. Q. Cheng and A. J.
  Ramirez-Cuesta. Its line 27 has 81 characters. No DOI.
- The phase range, 0 to 2470 K: Deffrennes et al. 2019 confirm by thermal
  analysis the peritectic decomposition at 2425 +- 15 K, close to the
  thermal analyses of Gitlesen et al. (2408 K) and Oden et al. (2428 K),
  and discuss lower values from slope breaks of solubilities. NIST-JANAF
  C-139 gives no transition.
- The VDOS grids start at 16.5 meV (Al) and 18.7 meV (C), with E^2 below:
  not stated.

None of these is an error of the data. The proposed file fixes all of
them.

## Sources

- COD 1540874 and 2310414 (CC0), mp-1591 (CC BY 4.0).
- T. M. Gesing and W. Jeitschko 1995: lattice parameters of Al4C3 from
  Guinier powder data with alpha-quartz as internal standard (a = 333.5(1),
  c = 2496.7(3) pm, text p. 196) and the refinement of single crystal X-ray
  data (four-circle diffractometer, MoKa, empirical absorption and
  isotropic secondary extinction corrections, R = 0.033 for 135 structure
  factors, 11 variables): positions, anisotropic B of Al and isotropic B
  of C (Table II), temperature not stated. Not in COD. The refinement of
  the occupancy of C2 gave 112.4(1.3)%, which the authors put down to N or
  O impurities but did not keep. The interatomic distances of their Table
  IV differ by up to 1.0 pm from those computed from their a, c and z,
  mostly the ones that depend on c, as if computed with c near 25.08 Aa
  (perhaps the cell of the four-circle diffractometer, which they say has
  systematic errors from absorption). The proposed file takes the powder
  cell of Table I and the text, which agrees with von Stackelberg and
  Schnorrenberg (converted, 24.99 Aa), phonondb (24.984 Aa) and the
  Materials Project (24.916 Aa). In `input/gesing1995.csv`.
- G. A. Jeffrey and V. Y. Wu 1966 (COD 2310414): the structure in R3m
  (rhombohedral axes, a = 8.52 Aa, alpha = 22.54 degrees), positions to
  three digits, compared only.
- phonondb mp-1591 (A. Togo, PBEsol, 2x2x1 supercell of the hexagonal cell,
  84 atoms, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/476a167f-09d6-4154-95b2-61e7296f901c
- Materials Project phonons of mp-1591 (pheasy, 2x2x2 supercell of the
  rhombohedral cell, 56 atoms), force constants fetched with
  `fetch.mp_force_constants`, Born charges and dielectric tensor with
  `fetch.mp_born` (applied by `phonons.load_mp`).
- G. T. Furukawa, T. B. Douglas, W. G. Saba and A. C. Victor 1965:
  adiabatic calorimetry from 18.4 to 376.4 K (observed heat capacities, Table
  3) and smoothed thermodynamic functions (Appendix, in joules), on a
  sample of 94.8 wt% Al4C3 with 1.0 wt% free Al, 1.0 wt% free C, 1.3 wt%
  AlN, 2.2 wt% Al2O3 and 0.06 wt% Fe (Table 2, specimen 3), corrected by
  the authors for the impurities. Below 18 K their values come from a Debye
  function. In `input/furukawa1965_table3.csv` (108 points, runs 1 to 14,
  as printed) and `input/furukawa1965_appendix.csv` (0 to 400 K).
- NIST-JANAF table C-139 (Al4C3), based on Furukawa et al. 1965 and drop
  calorimetry to 1173 K.
- G. Deffrennes et al. 2019 (Calphad, open access at HAL): review of the
  Al-C system. It lists no heat capacity measurements of Al4C3 below room
  temperature other than Furukawa et al. 1965 (above 300 K: drop
  calorimetry of Binford et al. and DSC of Pisch et al.), and gives the
  decomposition temperature.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'\bAL4C3\b'`, `'AL.?4.?C.?3'`, `'ALUMIN.*CARBID'`,
  `'CARBID.*ALUMIN'`, `'CARBIDE'`, `'13-AL-CMP'`, `'6-C-CMP' 'AL'`. Hits:
  other carbides (U, B, Pu, Ba, Sr), Al alloys and compounds other than
  Al4C3. No cross sections of Al4C3.
- Searched without result (Crossref, OpenAlex): inelastic neutron
  scattering, phonon dispersion, elastic constants, thermal expansion and
  neutron diffraction of Al4C3. Kioseoglou et al. 2019 (phys. stat. sol.
  (b), https://doi.org/10.1002/pssb.201900037) measured Raman spectra of
  single crystals: not open access, not read (it would test the optical
  frequencies at Gamma, which phonondb and the Materials Project give
  within 3% of each other, not the low energy modes that matter here).

## Structure

R-3m, all sites at (0,0,z): Al1 6c, Al2 6c, C1 3a (0,0,0), C2 6c. Bragg
cross sections of the structures, all with the dynamics of the file:

![Structures compared](results/plots/structures.svg)

| | a [Aa] | c [Aa] | density [g/cm3] | z Al1, Al2, C2 |
| --- | --- | --- | --- | --- |
| COD 1540874 (data file) | 3.329 | 24.98 | 2.9913 | 0.293, 0.128, 0.217 |
| Gesing and Jeitschko 1995 (proposed) | 3.335 | 24.967 | 2.9821 | 0.29422, 0.12967, 0.2168 |
| COD 2310414 (Jeffrey and Wu 1966) | 3.3302 | 24.9007 | 2.9987 | R3m, 0.296/0.295, 0.129/0.131, 0.217/0.219 |
| mp-1591 (DFT) | 3.3330 | 24.9156 | 2.9918 | 0.29349, 0.12995, 0.21672 |
| phonondb mp-1591 (PBEsol) | 3.3388 | 24.984 | | 0.29349, 0.12995, 0.21664 |

In the cell of Gesing and Jeitschko, the positions of the data file change
the Bragg cross sections (0.5 to 7 Aa, 293.15 K) by 6.5% on average and
31% at most, those of mp-1591 by 0.5% and 1.6%. Summed over reflections
(d > 0.5 Aa) the intensity-weighted change of |F|^2 is 11% for the
positions of the data file. The refinement of Gesing and Jeitschko has
standard deviations of 0.00006 to 0.0002 in z, ten times smaller than
the earlier studies (their own remark), so the proposed file takes it.

**uij** (Aa^2, before NCrystal scales them to the msd of the VDOS), from
phonopy at 293 K (`scripts/phonons.py`), site symmetry 3m (U22 = U11,
U12 = U11/2, U13 = U23 = 0, kept exact after rounding), against the
refinement of Gesing and Jeitschko (B/(8 pi^2)):

| Site | phonondb U11, U33 | anisotropy | Gesing U11, U33 | anisotropy |
| --- | --- | --- | --- | --- |
| Al1 (z 0.294) | 0.00538, 0.00325 | 0.46 | 0.0070, 0.0061 | 0.13 |
| Al2 (z 0.130) | 0.00377, 0.00438 | 0.16 | 0.0051, 0.0119 | 0.93 |
| C1 (0) | 0.00453, 0.00485 | 0.07 | isotropic 0.0068 | |
| C2 (z 0.217) | 0.00424, 0.00357 | 0.17 | isotropic 0.0029 | |

Both find Al1 flattened along c and Al2 elongated along c, but with
different strength, and Gesing and Jeitschko refined C isotropically.
The Materials Project force constants give the same shapes as phonondb
(anisotropy 0.45, 0.19, 0.08, 0.15). All sites are above
`matutils.ANISO_THRESHOLD`, so all get uij. The uij change the Bragg cross
sections by 0.07% on average (0.2% at most), so the choice of shape hardly
matters: the proposed file takes those of phonondb, consistent with its
VDOS, rather than the X-ray ones, whose magnitudes do not agree with the
heat capacity (see Dynamics).

## Dynamics

The VDOS curves of the file come from phonondb (version of 2018-04-17)
through OCLIMAX (K. Ramic). Their grids start at 16.5 meV (Al) and 18.7
meV (C), and they have more weight at low energy than phonopy gives for
the same phonondb entry (Al 6.0% and C 2.0% of the curves below 20 meV,
against 3.8% and 1.4%).

Candidates (`scripts/phonons.py`, phonopy, no imaginary modes in any):

| | msd Al, C at 293 K [Aa^2] | mean energy Al, C [meV] | Cv/Cp-1 at 30, 50, 100, 200, 298.15 K | S at 298.15 K [J/(K mol)] |
| --- | --- | --- | --- | --- |
| data file (NCrystal 4.4.6) | 0.00516, 0.00484 | 43.51, 73.43 | +74.5, +36.3, +11.6, +3.3, +0.8% | 94.75 |
| phonondb, with Born charges (proposed) | 0.00435, 0.00425 | 44.57, 74.41 | +9.7, +7.4, +3.7, +1.1, -0.3% | 90.57 |
| Materials Project (pheasy, with Born charges) | 0.00431, 0.00421 | 44.64, 74.40 | +5.0, +5.7, +3.5, +1.1, -0.3% | 90.42 |
| measured | Al 0.0070(4), C 0.0042(6) (Gesing 1995) | | (Furukawa 1965) | 88.969 |

phonopy msd of phonondb on meshes of 15^3, 21^3, 29^3 extrapolated in
1/mesh: Al 0.00436, C 0.00425 Aa^2 (the curves: 0.00435, 0.00425).
Without the non-analytic term phonopy gives 2.8% more (Al 0.00448, C
0.00437 Aa^2), so part of the excess of the file comes from the missing
LO-TO splitting. Splittings at Gamma (THz): 9.79 to 11.07, 16.54 to
17.88 and 21.95 to 25.31 along c, 5.03 to 5.15, 12.79 to 15.78 and 21.73
to 25.33 in the basal plane. The Materials Project with its Born charges
gives all frequencies at Gamma, LO modes included, within 0.16 THz of
these.

![VDOS](results/plots/vdos.svg)

### Heat capacity and entropy

Cv per mol of atoms against the smoothed Cp and S of Furukawa et al. 1965
(Appendix, divided by 7), and the change of the phonon energies implied
by the entropy:

![Heat capacity](results/plots/heatcapacity.svg)

A harmonic Cv can not exceed Cp. The curves of the file have far too much
weight at low energies (Cv 74% above Cp at 30 K), as the triage found.
The phonondb curves are much closer, but still above Cp from 30 to 200 K,
by 7.4% at 50 K and 3.7% at 100 K, and their entropy at 298.15 K is 1.8%
above the measured one. The uncertainty of the measurement at 50 K is set
mostly by the correction for free Al: with the heat capacity of Al at 50 K
(about 9 J/(K mol)), 1.0 wt% of free Al gives about 10% of the heat
capacity of the sample there, free C about 1%, AlN and Al2O3 less. The
three analysed specimens had 1.0 to 1.3 wt% free Al (Table 2 of the
publication, specimen 3 used for the correction), so the correction is
uncertain by about 2 to 3% of Cp at 50 K, less than the excess of the
calculation. More free Al than assumed would lower Cp further. So phonondb
is also a little too soft at low energies. The Materials Project force
constants (other supercell and fit, with their Born charges) are closer,
but still above Cp: by 5.0% at 30 K, 5.7% at 50 K and 3.5% at 100 K.
The phonondb force constants without their Born charges give 20.4%,
12.2% and 4.2% (phonopy mesh sums, 9.4%, 7.3% and 3.7% with them):
phonopy adds the dipole-dipole term of the Born charges over the whole
Brillouin zone, and for Al4C3 it also stiffens the low energy modes. Both supercells span
only two lattice parameters in the basal plane (6.7 Aa), which may limit
the low energy modes.

A check, not proposed: the phonondb curves with all energies scaled by
1.02 give Cv/Cp-1 of +0.7% at 50 K and -0.1% at 100 K, entropy -0.8% at
298.15 K, msd 0.00420 (Al) and 0.00412 Aa^2 (C). Scaled by 1.03: Cv 2.4%
below Cp at 50 K. A larger calculation should decide this rather than a
scale factor (`open.json`).

At 400 K Cp exceeds the harmonic Cv by 1.4% (phonondb) and 0.8% (file),
from thermal expansion and anharmonicity. No measured thermal expansion
or elastic constants were found to give Cp - Cv.

### Displacements

The only measured displacements are those of the X-ray refinement of
Gesing and Jeitschko 1995 (temperature not stated, room temperature
assumed): Ueq per element, averaged over the sites by multiplicity, Al
0.0070(4), C 0.0042(6) Aa^2:

![msd](results/plots/msd.svg)

For C the phonondb value (0.00425) agrees, though the refinement has C1
(0.0068) and C2 (0.0029) much more different than phonondb (0.0046,
0.0040). For Al the refined value is 60% above phonondb and 35% above the
file. Displacements that large would need Al modes softer by about a
fifth (msd scales as 1/E^2 at room temperature), which would raise Cv far
above Cp at all temperatures below room temperature: the refined Al
displacements are not thermal ones (X-ray refinements often carry
systematic errors in displacement parameters, for example from the
absorption and extinction corrections). They are shown on the validation page with that
comment.

## Validation

The proposed file against the file of NCrystal 4.4.6: the cross section
without Bragg diffraction changes by -3.2% at 4 Aa and -1.7% at 10 Aa at
293.15 K (the inelastic part by -10% and -7%), and by less than 2% at
20 K, where absorption and incoherent elastic scattering dominate it
(the inelastic part goes down by 47% and 46% there). The coherent elastic cross section changes
by +4.6% (1 Aa), +5.0% (2 Aa) and -1.0% (4 Aa) at 293.15 K, through the
structure and the msd, and the Bragg edges move with the cell:

![Cross sections](results/plots/xs.svg)

No measured cross sections of Al4C3 (see Sources). The scattering lengths
of Al and C are tested by other materials (the triage found Al totals at 1
to 10 eV within 0 to 2% of NCrystal).

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as the data file: plots of the
heat capacity against the observed Cp of Furukawa et al. 1965 (18.4 to 376.4
K, with NIST-JANAF C-139 on request) up to 300 K, where Cp - Cv becomes
larger than the differences between the candidates, of the entropy against
the smoothed values of Furukawa et al. from 20 to 400 K (NIST-JANAF on
request) up to 1000 K, of the msd of Al and C against the Ueq of Gesing
and Jeitschko 1995, and of the phonon spectra, with the Materials Project
alternative as an extra data file, and the summary of
`results/summary.md`. The uij of Gesing and Jeitschko are not shown on
the website, as the plot of uij needs the data file to have uij of the
same kind for each site, and C was refined isotropically: the table in
Structure compares them.

## Open issues

- The proposed file (VDOS, structure, uij, header): decisions for the
  maintainer in `open.json`.
- The phonondb curves are still a little soft at low energies (Cv above
  Cp at 30 to 200 K). A calculation with a larger supercell in the basal
  plane would test whether that comes from the small supercells of both
  DFT sets. Not run here (no DFT on this machine at present).
- The measured displacements of Al (Gesing and Jeitschko 1995) disagree
  with all candidates and with the heat capacity. No other measurement
  (neutron diffraction, several temperatures) was found.

## References

- M. von Stackelberg and E. Schnorrenberg, Z. Phys. Chem. 27B (1934)
  37-49, https://doi.org/10.1515/zpch-1934-0107, COD 1540874.
- T. M. Gesing and W. Jeitschko, Z. Naturforsch. B 50 (1995) 196-200,
  https://doi.org/10.1515/znb-1995-0206
- G. A. Jeffrey and V. Y. Wu, Acta Cryst. 20 (1966) 538-547, COD 2310414.
- G. T. Furukawa, T. B. Douglas, W. G. Saba and A. C. Victor, J. Res.
  Natl. Bur. Stand. 69A (1965) 423-438, https://doi.org/10.6028/jres.069a.045
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table C-139.
- G. Deffrennes, B. Gardiola, M. Allam, D. Chaussende, A. Pisch, J.
  Andrieux, R. Schmid-Fetzer and O. Dezellus, Calphad 66 (2019) 101648,
  https://doi.org/10.1016/j.calphad.2019.101648
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-1591,
  https://mdr.nims.go.jp/datasets/476a167f-09d6-4154-95b2-61e7296f901c
- Materials Project, mp-1591, https://www.materialsproject.org/materials/mp-1591
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
