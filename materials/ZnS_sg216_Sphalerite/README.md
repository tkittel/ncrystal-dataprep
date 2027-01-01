# ZnS_sg216_Sphalerite

## Summary

- **Lattice parameter**: a=5.4093(2) Aa at 25C for pure synthetic ZnS
  (Skinner 1961, COD 9000107) instead of 5.4145(90) Aa (Jumpertz 1955, COD
  1100043, an electron density study with a less precise cell). Density
  from 4.078 to 4.090 g/cm3, Bragg edges 0.10% shorter in wavelength (first
  edge (111) from 6.252 to 6.246 Aa).
- Header: cell source, dead phonondb address replaced, OCLIMAX authors
  corrected, tool name dropped, note that both sites are cubic and that the
  VDOS curves are too soft at low energies.
- **VDOS, proposed** (`output/ZnS_sg216_Sphalerite.ncmat`, a decision for
  the maintainer): the curves of phonondb mp-10695 (PBEsol, with Born
  charges) instead of those of NCrystal 4.4.6 (phonondb of 2018 through
  OCLIMAX). Against the adiabatic calorimetry of Gurevich et al. 2016,
  their harmonic Cv is 2.3% above the measured Cp at 50 K (NCrystal 4.4.6:
  5.6%, uncertainty 0.6%) and 5.9% at 20 K (17.5%, uncertainty 1.2%), and
  their entropy at 300 K is 0.2% low (1.2% high, uncertainty 0.7%). The
  phonon frequencies measured by Vagelatos, Wehe and King 1974 are +0.0%
  from its branches on average (rms 2.4%). Its msd at 285 K is 3.6% (Zn)
  and 6.4% (S) below that measured by Moss, McMullan and Koetzle 1980
  (NCrystal 4.4.6: 5.2% and 1.2% above). Its elastic constants give a
  Debye temperature at 0 K of 362 K, the measured ones 344 K (NCrystal
  4.4.6: 311 K, from the E^2 law below the first point of its curves).
  Neither passes all checks (Choice). `results/` keeps the curves of
  NCrystal 4.4.6 until the maintainer decides.
- **Own calculation** (DFPT, PBE, at the measured cell, q-points 6x6x6,
  `output/ZnS_sg216_Sphalerite_dfpt.ncmat`): its q-points are not
  converged. The interpolated TA frequencies are 4.4% below a direct
  calculation halfway to L, 13.5% with the 3x3x3 subgrid, and from 3x3x3
  to 6x6x6 its Cv at 20 K falls from 24.6% to 10.6% above the measured Cp
  and its msd at 285 K from 11% above the measured one to +0.9% (Zn) and
  -2.3% (S). Its msd and low temperature heat capacity are thus no basis
  for the choice: it is kept for comparison, not as a candidate, and is
  not on the validation page.
- No measured total cross sections of ZnS were found in EXFOR.

## Review of the existing file

The file of NCrystal 4.4.6 cites Jumpertz (Z. Elektrochem. 59 (1955) 419,
COD 1100043), a=5.4145(90) Aa. Its uncertainty (0.17%) is large.
Precision measurements give 5.406-5.409 Aa:

| Source | a [Aa] |
| --- | --- |
| COD 1100043 (Jumpertz 1955, NCrystal 4.4.6) | 5.4145(90) |
| COD 1538617 (Juza, Rabenau and Pascher 1956) | 5.404 |
| COD 9000107 (Skinner 1961, pure synthetic, 25C, proposed) | 5.4093(2) |
| NBS Circular 539 vol. II (1953), 26C, 0.01-0.1% Cu | 5.4060 |
| Robie and Hemingway 1995, molar volume 23.83 cm3 | 5.4094 |
| mp-10695 (Materials Project) | 5.3874 |
| phonondb mp-10695 (PBEsol) | 5.3551 |

Skinner (Am. Mineral. 46 (1961) 1399, read in the original) measured
natural and synthetic sphalerites at 25C and gives 5.4093+-0.0002 Aa for
pure ZnS, consistent with the molar volume of Robie and Hemingway. It is
used.

Phase range: Robie and Hemingway give "cubic crystals to 1300 K",
wurtzite above. NBS Circular 539 has the transition at 1020C (1293K). The
file's 1293K is kept.

## Sources

- COD 1100043, 1538617, 9000107 (CC0), mp-10695 (CC BY 4.0).
- SG15 ONCV pseudopotentials of Zn and S (version 1.2, CC BY-SA 4.0),
  `input/*.upf`, for the own calculation.
- B. J. Skinner, Am. Mineral. 46 (1961) 1399 (read in the original).
- phonondb mp-10695 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
- Materials Project phonon DOS of mp-10695.
- V. M. Gurevich et al., Thermochim. Acta 641 (2016) 14: the ThermoML
  file of the publication in the ThermoML archive of NIST TRC
  (https://trc.nist.gov/ThermoML/10.1016/j.tca.2016.08.006.html, licence
  https://www.nist.gov/open/license: works of NIST employees are not
  subject to copyright in the US, elsewhere NIST grants the right to
  publish and distribute them, with acknowledgement), fetched by
  `scripts/fetch.py` into `input/gurevich2016_thermoml.json`. Adiabatic
  calorimetry of 99.99% ZnS: data set 1 the 75 measured Cp from 13.23 to
  312.85 K, data sets 2 to 4 the smoothed Cp, entropy and enthalpy from 1
  to 320 K, per mol of ZnS, with expanded uncertainties (95%) evaluated by
  NIST TRC. The publication itself is not held.
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://pubs.usgs.gov/bul/2131/report.pdf (public domain):
  sphalerite, p. 170, Cp and S from 298.15 to 1300K (typed into
  `scripts/plots.py`).
- M. Cardona et al., Phys. Rev. B 81 (2010) 075207, arXiv:0911.5022 (read
  on arXiv): Cp of ZnS from 2 to 280 K (PPMS), only in figures, so not
  used. Gurevich et al. find these data low above 150 K. Its Table II
  gives measured mode Grueneisen parameters (TA: -1.2 at X, -1.5 at L),
  and its Table I the measured bulk modulus, 76.9 GPa (from
  Landolt-Boernstein), for Cp - Cv.
- Y. S. Touloukian, R. K. Kirby, R. E. Taylor and T. Y. R. Lee, Thermal
  Expansion: Nonmetallic Solids, Thermophysical Properties of Matter 13
  (IFI/Plenum, 1977): Table 337R (p. 1232), recommended linear expansion
  coefficient of hot-pressed polycrystalline ZnS (Irtran 2, within 5%)
  from 60 to 335K, for Cp - Cv.
- N. Vagelatos, D. Wehe and J. S. King, J. Chem. Phys. 60 (1974) 3613,
  https://doi.org/10.1063/1.1681581 (read in the original): phonon
  frequencies of ZnS measured at room temperature by inelastic neutron
  scattering (triple axis, the acoustic branches on a natural crystal, the
  optic ones on a vapour grown crystal), Table II (p. 3613), transcribed
  twice independently from the page image and compared (no difference)
  into `input/vagelatos1974_table2.csv`. The publication shows no measured
  phonon spectrum, only the spectra of its fitted models. Its Table IV (p.
  3615) quotes the elastic constants measured by Berlincourt, Jaffe and
  Shiozawa 1963 at room temperature: C11 10.45, C12 6.53, C44 4.613 (at
  constant field) and 4.643 (at constant displacement) in 1e11 dyn/cm2,
  typed into `scripts/plots.py` (read from the page image).
- B. Moss, R. K. McMullan and T. F. Koetzle, J. Chem. Phys. 73 (1980) 495,
  https://doi.org/10.1063/1.439845 (read in the original): single crystal
  neutron diffraction on natural sphalerite (0.8218 Aa, corrected for
  absorption, extinction and thermal diffuse scattering) from 285 to 1173
  K. Lattice parameters of Table I (p. 498) and the harmonic parameters
  alpha and B = 8 pi^2 kT / alpha of Zn and S of Table III (p. 499),
  transcribed twice independently and compared (no difference) into
  `input/moss1980_tables1_3.csv`. The refinement with a one-particle
  potential (OPP) is used, the quantum form of Mair and Wilkins (QS) and
  that of Matsubara (M) at 285 K as checks. Their Table XI quotes
  Cooper, Rouse and Fuess 1973 (X-ray diffraction, 295 K): B 0.879(5)
  (Zn) and 0.724(4) Aa^2 (S).
- J. S. Reid, Acta Cryst. A39 (1983) 1,
  https://doi.org/10.1107/S010876738300001X (read in the original): B of
  Zn and S from 1 to 1000 K calculated from the valence shell model
  VSM(Ia) that Vagelatos et al. fitted to their phonons, the table in Fig.
  9 (p. 7), transcribed twice independently and compared (no difference)
  into `input/reid1983_fig9.csv`. A calculation, used as a reference only.
- EXFOR search (`ncdataprep exfor`): `'ZNS\b|ZN-S\b|ZINC.?SULF|SPHALER|
  BLENDE|WURTZ'` (10 subentries, none a total cross section of ZnS),
  `'30-ZN-CMP'` and `'16-S-CMP'` (none). No total cross section of ZnS.

## Structure

Zincblende (F-43m), Zn at (0,0,0), S at (1/4,1/4,1/4), a=5.4093 Aa:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (-43m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of NCrystal 4.4.6 (phonondb of 2018 and OCLIMAX, by K.
Ramic) against phonondb entry mp-10695 as retrieved in 2026 (analysed
with phonopy, `scripts/phonons.py`, no imaginary modes, proposed), the own
DFPT calculation (below) and the total DOS of the Materials Project. The
own DFPT is shown in this README for comparison only: its q-points are
not converged, so its numbers at low temperatures and its msd are no
basis for the choice (Own calculation).

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, Zn | S [Aa^2] | mean energy, Zn | S [meV] |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 0.01153 | 0.00887 | 18.60 | 34.09 |
| phonondb mp-10695 | 0.01056 | 0.00821 | 18.84 | 34.46 |
| phonondb, phonopy (27^3 mesh) | 0.01031 | 0.00798 | | |
| own DFPT | 0.01105 | 0.00857 | 18.42 | 33.68 |
| own DFPT, phonopy (27^3 mesh, 293 K) | 0.01078 | 0.00831 | | |

The phonopy values on a 27^3 mesh are 2 to 2.5% low: converged (meshes to
81^3, extrapolated) phonondb gives 0.01052 (Zn) and 0.00818 (S) Aa^2, so
the curves of NCrystal 4.4.6 are 9.7% and 8.5% above. They are about 1%
softer overall, but much softer at low energies: their grid starts at 6.75
meV, with E^2 below, and they move TA weight from 12 to 8-10 meV.

phonondb computed its force constants on a 2x2x2 supercell of the
conventional cell (64 atoms). How well they are converged with the
supercell is not known. phonopy uses its own masses (Zn 65.38, S 32.065)
for phonondb and the own DFPT, within 0.03% of those of NCrystal (65.396,
32.064).

### Own calculation

`scripts/dft.py`: DFPT with Quantum ESPRESSO 7.6 (`ncdataprep.qe`), PBE,
SG15 ONCV pseudopotentials (version 1.2, Zn with 3s, 3p and 3d semicore
states, 20 electrons, S 6 electrons), 80 Ry, k-points 6x6x6 (unshifted),
q-points 6x6x6 (16 irreducible), two atoms per primitive cell, at the
measured cell a=5.4093 Aa. ph.x gives the Born charges, +2.010 (Zn) and
-2.095 (S) (sum -0.085 e), +-2.052 after the acoustic sum rule of q2r.x,
and the dielectric tensor (epsilon_inf = 6.402) for the LO-TO splitting,
applied by phonopy. Force constants from
q2r.x (acoustic sum rule `crystal`), phonons and VDOS curves per element
with phonopy (`ncdataprep.phonons`, 109^3 mesh), no imaginary modes.
Writes `output/dfpt_fc.tar.xz`, `output/vdos_dfpt.txt` and
`output/dft.json`, versions in `output/versions_dft.json`. The run took
about 20 hours on four cores of a shared machine (times of its dynamical
matrix files: 17.5 hours for the first 14 q-points, interrupted in the
15th, and 2 hours after the restart).

PBE favours a larger cell: the pressure at the measured cell is 1.448 GPa
(14.48 kbar). The calculation is thus not at its own equilibrium, and the
phonons belong to the measured cell.

Interpolation check: direct DFPT runs halfway from Gamma to X
(0,0,1/2) and to L (1/4,1/4,1/4), not on the q-grid, against the
frequencies interpolated from the 6x6x6 grid (THz):

| | TA | LA | TO | LO |
| --- | --- | --- | --- | --- |
| halfway to X, direct | 2.334 | 4.369 | 8.663 | 9.910 |
| interpolated | 2.310 (-1.0%) | 4.258 (-2.5%) | 8.648 (-0.2%) | 9.943 (+0.3%) |
| measured (Vagelatos et al.) | 2.33 | 4.31 | | |
| halfway to L, direct | 1.786 | 4.181 | 8.364 | 9.961 |
| interpolated | 1.708 (-4.4%) | 4.130 (-1.2%) | 8.341 (-0.3%) | 9.990 (+0.3%) |
| measured (Vagelatos et al.) | 1.68 | 4.24 | | |

The interpolation lowers the TA branch halfway to L by 4.4%. The direct
value there is 6% above the measured one, the interpolated 1.6%: along
Gamma-L the interpolated branch agrees with the measurement partly through
this error.

**The q-points are not converged.** The 3x3x3 subgrid of the same run
(force constants by q2r.x from its 4 irreducible dynamical matrices,
`x.dyn1`, `x.dyn3`, `x.dyn10` and `x.dyn12` of the 6x6x6 run, phonons and
curves as above)
against 6x6x6:

| | 3x3x3 | 6x6x6 | measured |
| --- | --- | --- | --- |
| TA halfway to L, interpolated/direct-1 | -13.5% | -4.4% | |
| TA halfway to X, interpolated/direct-1 | -8.2% | -1.0% | |
| C44 of the acoustic slopes [GPa] | 31.2 | 38.5 | 46.13 |
| Debye temperature at 0 K of the Cij [K] | 273 | 322 | 344 |
| Cv/Cp-1 at 20 K (Gurevich et al.) | +24.6% | +10.6% | |
| Cv/Cp-1 at 50 K | +5.2% | +3.9% | |
| msd/U-1 at 285 K (Moss et al.), Zn | +11.5% | +0.9% | |
| the same, S | +11.4% | -2.3% | |

The change from 3x3x3 to 6x6x6 is larger than the differences between
the candidates, and the interpolation error of 6x6x6 is still several
percent, so the msd and the heat capacity at low temperatures of these
curves are no basis for the choice. Denser q-points are expensive: 8x8x8
has 29 irreducible q-points against 16, and the points of the direct
checks above lie on the 8x8x8 grid, so checks off that grid would be
needed too. A possible further step, much smaller, is direct DFPT at a
few small wave vectors along the acoustic branches only, against the
interpolated branches.

`output/ZnS_sg216_Sphalerite_dfpt.ncmat` (`scripts/produce.py`) holds
these curves with the cell of the data file, for comparison in this
README only.

### Phonon dispersion

The branches of phonondb and of the own DFPT (`scripts/branches.py`,
phonopy with the LO-TO splitting) against the frequencies measured at room
temperature by Vagelatos et al. (Table II):

![Phonon dispersion](results/plots/dispersion.svg)

Branch matching: along [00xi] and [xixixi] the modes are named by their
polarisation (the two modes with the largest displacement along the wave
vector are LA and LO, the others TA and TO), along [xixi0] by the
polarisation along [1-10] (Sigma2: TA and TO, the two modes with the
largest displacement along it) or in the plane of [110] and [001]
(Sigma1: A2, A1, O2 and O1 in the order of frequency), as Table II names
them. Modes of one kind do not cross, so the order of frequency follows
each branch. The zone centre values, printed for each direction, count
once. nu/nu_calc-1, mean and rms per branch:

| Direction | Branch | points | phonondb mean | rms | own DFPT mean | rms |
| --- | --- | --- | --- | --- | --- | --- |
| Gamma | TO | 1 | -1.2% | 1.2% | +2.0% | 2.0% |
| Gamma | LO | 1 | +2.4% | 2.4% | +4.2% | 4.2% |
| [00xi] | TA | 9 | +1.4% | 1.4% | +1.5% | 1.8% |
| [00xi] | LA | 9 | +0.4% | 1.5% | +1.9% | 2.2% |
| [00xi] | TO | 5 | -0.8% | 1.1% | +2.3% | 2.4% |
| [00xi] | LO | 5 | +1.8% | 1.9% | +3.6% | 3.7% |
| [xixixi] | TA | 9 | -2.4% | 3.9% | +0.6% | 1.7% |
| [xixixi] | LA | 9 | +0.2% | 1.4% | +0.6% | 1.9% |
| [xixixi] | TO | 5 | -1.7% | 1.7% | +1.9% | 2.0% |
| [xixixi] | LO | 5 | +1.2% | 1.6% | +3.2% | 3.3% |
| [xixi0] | TA (Sigma2) | 9 | -0.4% | 2.1% | +2.1% | 2.7% |
| [xixi0] | Sigma1A2 | 9 | +1.3% | 4.1% | +2.6% | 3.0% |
| [xixi0] | Sigma1A1 | 11 | -0.3% | 2.6% | +1.0% | 1.7% |
| [xixi0] | Sigma1O2 | 5 | -0.8% | 1.2% | +1.9% | 2.2% |
| [xixi0] | Sigma1O1 | 5 | +0.7% | 1.9% | +2.8% | 3.1% |
| all | | 97 | +0.0% | 2.4% | +1.9% | 2.5% |
| acoustic | | 65 | +0.0% | 2.7% | +1.5% | 2.2% |

The largest deviation is -7.2% for phonondb (TA along [xixixi] at small
wave vectors, where its branch is too stiff) and +6.2% for the own DFPT.
phonondb fits the measured frequencies on average, the own DFPT is 1.9%
too soft overall (PBE at a cell under 1.45 GPa, and for the acoustic
branches the interpolation error above). At Gamma the own DFPT gives TO
8.13 and LO 10.02 THz, phonondb 8.40 and 10.19 THz, measured 8.30 and
10.44 THz. At the zone boundary the measured TA frequencies (X 2.69 THz,
L 2.10 THz) are 1.1% above phonondb (2.661, 2.077 THz) and 1.1% and 0.8%
above the own DFPT (2.660, 2.084 THz).

### Elastic constants

The acoustic slopes near Gamma (phonopy, wave vectors of 0.01 times 2pi/a,
`scripts/plots.py`) against the elastic constants measured at room
temperature by Berlincourt, Jaffe and Shiozawa 1963, as quoted in Table
IV of Vagelatos et al. (p. 3615). C11 and C44 come from LA and TA along
[001], C12 from the TA mode along [110] polarised along [1-10]. The Debye
temperature at 0 K follows from the Cij (Christoffel equation over the
sphere, at the density of each calculation):

| | C11 [GPa] | C12 | C44 | theta0 [K] |
| --- | --- | --- | --- | --- |
| measured (Berlincourt et al. 1963) | 104.5 | 65.3 | 46.13 | 344 |
| phonondb mp-10695 | 108.2 | 55.1 | 44.9 | 362 |
| own DFPT (q-points 6x6x6) | 107.8 | 72.2 | 38.5 | 322 |

The curves of NCrystal 4.4.6 have no force constants. The E^2 law below
their first point (6.75 meV) gives 311 K, those of phonondb 361 K and of
the own DFPT 329 K (Cv at 1 K of the data files). Near Gamma the acoustic
branches of phonondb are thus stiffer than the measured ones (theta0 5%
high), while its Cv from 20 to 50 K is above the measured Cp: the excess
comes from modes further from the zone centre, not from the T^3 region.
The own DFPT is 6% low in theta0 (C44 17% low), largely through its
q-points (3x3x3: 273 K).

With Born charges alone, the non-analytic term stiffens the TA mode along
[110] polarised along [001] near Gamma: rho v^2 is 50.4 GPa against C44 =
38.5 GPa for the own DFPT (phonondb 54.0 against 44.9 GPa), where the
measured piezoelectric stiffening is 0.30 GPa (C44 at constant
displacement, 46.43 GPa, minus C44 at constant field, Table IV). This
only affects the lowest energies: theta0 of the slopes over the sphere is
330 K (own DFPT) and 368 K (phonondb), 2.3% and 1.7% above that of the
Cij.

### Heat capacity and entropy

The measured Cp of Gurevich et al. 2016 against the harmonic Cv of the
curves, Cv/Cp-1 with the uncertainty of the measurement, and the entropy
against the smoothed entropy of the same publication (per mol of atoms):

![Gurevich et al. 2016](results/plots/gurevich.svg)

| T [K] | Cv/Cp-1, phonondb | NCrystal 4.4.6 | own DFPT | uncertainty | S/S-1, phonondb | NCrystal 4.4.6 | own DFPT | uncertainty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | +5.9% | +17.5% | +10.6% | 1.2% | -0.4% | +15.8% | +7.5% | 4.1% |
| 30 | +4.2% | +11.0% | +6.4% | 1.0% | +3.6% | +14.3% | +7.9% | 3.8% |
| 50 | +2.3% | +5.6% | +3.9% | 0.6% | +3.2% | +9.5% | +5.6% | 1.3% |
| 75 | +1.3% | +3.1% | +3.3% | 0.4% | +2.4% | +6.8% | +4.6% | 0.8% |
| 100 | +0.4% | +1.5% | +2.4% | 0.9% | +1.9% | +5.2% | +4.0% | 1.8% |
| 150 | -0.7% | -0.1% | +0.7% | 0.7% | +1.0% | +3.4% | +3.0% | 1.1% |
| 200 | -1.3% | -1.0% | -0.4% | 0.6% | +0.5% | +2.4% | +2.2% | 0.9% |
| 300 | -2.4% | -2.2% | -1.9% | 0.5% | -0.2% | +1.2% | +1.2% | 0.7% |

Against the smoothed values (data sets 2 and 3). The mean over the measured
points: phonondb +4.6% from 19 to 30 K, +2.6% from 30 to 60 K, +0.5% from 60
to 90 K, NCrystal 4.4.6 +14.0%, +6.4%, +2.4%, own DFPT +8.1%, +4.2%, +2.5%
(mean uncertainties 2.5%, 1.2%, 0.7%). The three lowest measured points
(13.23, 16.01 and 17.97 K) are left out: they are 48, 27 and 10% below the
smoothed values of the same publication, which do not follow them.

No Cp - Cv correction is applied: Cp - Cv = T V beta^2 K (expansion of
Touloukian et al. 1977, bulk modulus 76.9 GPa quoted by Cardona et al.
2010) is 0.02% of Cp at 100K, 0.1% at 150K and 0.5% at 300K, where the Cv
of phonondb and of NCrystal 4.4.6 are still 1.7 to 1.9% below Cp - (Cp -
Cv), that of the own DFPT 1.4%. Cardona et al. 2010 see the thermal
expansion term between their measured Cp and calculated Cv only above
about 600 K. From about 150 K all Cv are below the measured Cp by more
than they differ and by more than Cp - Cv: the rest is anharmonicity, or
modes too stiff at high energies. There the heat capacity does not tell
the curves apart.

All curves have too many modes at low energies (excess of Cv at 20 K:
17.5% for NCrystal 4.4.6, 5.9% for phonondb). For phonondb
these are not the acoustic modes near Gamma, which are stiffer than the
measured elastic constants give (Elastic constants), but modes further out
(its TA frequencies at X and L are 1.1% below the measured ones). The
numbers of the own DFPT at low temperatures are not converged in the
q-points (Own calculation).

At higher temperatures, against Robie and Hemingway (lower panel: the change
of all phonon energies which would match the measured entropy, positive when
the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

At 298.15K the entropy of NCrystal 4.4.6 is 29.70 J/(K mol atoms), of
phonondb 29.29, of the own DFPT 29.71 and of the Materials Project DOS
29.40, measured 29.35: the curves of NCrystal 4.4.6 and of the own DFPT
are 1.6% too soft, phonondb 0.3% too stiff. At 500, 800 and 1300 K the
entropy implies phonon energies 1.6%, 4.2% and 8.4% below those of
phonondb, and +0.1%, -2.5% and -6.8% from those of NCrystal 4.4.6 (own
DFPT +0.3%, -2.3% and -6.6%): thermal expansion softens the phonons, which
the softer curves match by accident, not by better low energy modes.
Cv/Cp-1 at 298K is -0.017 (NCrystal 4.4.6), -0.019 (phonondb) and -0.014
(own DFPT).

### Displacements

The msd of the curves against U = B/8pi^2 measured by Moss et al. 1980
(OPP refinement, standard deviations 0.7% (Zn) and 0.9% (S) at 285 K),
harmonic (full symbols) and with all phonon energies changed as the
measured entropy implies (open symbols, quasi-harmonic:
`compare.softening_file` with the entropy of Gurevich et al. to 298.15 K
and of Robie and Hemingway above, the two-element form of
`compare.scaled_msd` in `scripts/plots.py`), with B of the model VSM(Ia) of
Reid 1983 (calculated):

![Displacements](results/plots/msd.svg)

Measured U [Aa^2]: Zn 0.01066, 0.01792, 0.02658, 0.03492, 0.04482 and
0.05216, S 0.00855, 0.01373, 0.02004, 0.02628, 0.03349 and 0.03775 at 285,
473, 676, 871, 1070 and 1173 K. msd/U-1, harmonic:

| T [K] | phonondb Zn | S | NCrystal 4.4.6 Zn | S | own DFPT Zn | S |
| --- | --- | --- | --- | --- | --- | --- |
| 285 | -3.6% | -6.4% | +5.2% | +1.2% | +0.9% | -2.3% |
| 473 | -6.0% | -6.5% | +2.7% | +1.3% | -1.6% | -2.3% |
| 676 | -9.8% | -9.4% | -1.4% | -1.8% | -5.6% | -5.3% |
| 871 | -11.7% | -11.3% | -3.4% | -3.8% | -7.5% | -7.3% |
| 1070 | -15.5% | -14.7% | -7.7% | -7.5% | -11.5% | -10.8% |
| 1173 | -20.5% | -17.1% | -13.0% | -10.1% | -16.7% | -13.3% |

With the phonon energies changed as the entropy implies (the change in
brackets: phonondb, NCrystal 4.4.6, own DFPT):

| T [K] | change | phonondb Zn | S | NCrystal 4.4.6 Zn | S | own DFPT Zn | S |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 285 | -0.1%, +1.7%, +1.7% | -3.3% | -6.1% | +1.8% | -2.0% | -2.5% | -5.5% |
| 473 | -1.4%, +0.3%, +0.5% | -3.3% | -3.8% | +2.0% | +0.7% | -2.5% | -3.2% |
| 676 | -3.1%, -1.4%, -1.2% | -4.0% | -3.5% | +1.3% | +1.0% | -3.2% | -2.9% |
| 871 | -4.8%, -3.1%, -3.0% | -2.6% | -2.2% | +2.9% | +2.4% | -1.8% | -1.6% |
| 1070 | -6.5%, -4.9%, -4.7% | -3.4% | -2.4% | +2.0% | +2.2% | -2.6% | -1.9% |
| 1173 | -7.4%, -5.7%, -5.6% | -7.3% | -3.5% | -2.1% | +1.2% | -6.6% | -2.9% |

The harmonic msd falls behind the measured one with temperature, by
17 to 20% at 1173 K for phonondb: thermal expansion softens the phonons.
B of Table III is the harmonic part 8 pi^2 kT / alpha of the potential
fitted at each temperature, without the anharmonic term of Eq. (10) of
Moss et al. With the energies
changed as the entropy implies, the deviations stay nearly constant up to
1070 K, as expected, which shows that the entropy and the displacements
measure the same softening. What remains is the shape of the curves: the
msd of phonondb is 2 to 4% (Zn) and 2 to 6% (S) below the measured one at
all temperatures, that of NCrystal 4.4.6 within -2 to +3%. That of the
own DFPT (2 to 3% and 2 to 6% below) moves by about 10% between the
q-points 3x3x3 and 6x6x6 (Own calculation), so it is not a converged
value. The quantum form of the same refinement
(QS) gives Zn 0.01057 and S 0.00874 Aa^2 at 285 K (-0.9% and +2.2% from
OPP, the authors use it for their further analysis).

Limits of the measurement: one natural crystal from Sonora (no chemical
analysis given), and the ratio of the msd of Zn and S, 1.25 at 285 K, is below that
of all three curve sets (1.29 to 1.30), so no single scaling fits both.
Cooper, Rouse and Fuess 1973 (X-ray, quoted by Moss et al.) have B 4.4%
(Zn) and 7.3% (S) above Moss et al., 1.0% and 4.0% after the change from
285 to 295 K (3.4% and 3.2%, from the model of Reid). Both diffraction
studies thus give larger msd than phonondb.

Against the model VSM(Ia) of Reid (fitted to the phonons of Vagelatos et
al.) at 300 K (B 0.8676 and 0.7477 Aa^2): phonondb -1.7% (Zn) and -11.5%
(S), NCrystal 4.4.6 +7.3% and -4.3%, own DFPT +2.9% and -7.6%. The model
is 1.9% below Moss et al. for Zn and 5.7% above for S at 285 K: the
frequencies fitted by the model leave the displacements per element
uncertain by several percent.

### Choice

The own DFPT is not a candidate: its q-points are not converged (Own
calculation). Of the two candidates, neither passes all checks:

| Check | phonondb | NCrystal 4.4.6 |
| --- | --- | --- |
| phonons, mean and rms of nu/nu_calc-1 | +0.0%, 2.4% | |
| Debye temperature at 0 K (measured 344 K) | 362 K (elastic constants) | 311 K (E^2 law below 6.75 meV) |
| Cv/Cp-1 at 20, 50, 100 K | +5.9%, +2.3%, +0.4% | +17.5%, +5.6%, +1.5% |
| S/S-1 at 300 K (uncertainty 0.7%) | -0.2% | +1.2% |
| msd/U-1 at 285 K, Zn and S | -3.6%, -6.4% | +5.2%, +1.2% |
| the same, quasi-harmonic, 285 to 1070 K | -2 to -4%, -2 to -6% | -2 to +3% |

phonondb stays proposed (`output/ZnS_sg216_Sphalerite.ncmat`): it
agrees best with the calorimetry of pure synthetic ZnS (heat capacity from
20 to 100 K, entropy at room temperature within its uncertainty) and with
the measured phonon frequencies. Its msd at room temperature is 4 to 6%
below the one measured on a natural crystal, well beyond the stated
standard deviations but within the 4 to 7% by which the two diffraction
studies differ, and its acoustic branches near Gamma are 5% too stiff in
theta0. The curves of NCrystal 4.4.6 fit the msd at high temperature
best, but are three times as far off as phonondb in the heat capacity at
20 K. This is a decision for the maintainer (`open.json`):
`results/ZnS_sg216_Sphalerite.ncmat` keeps the curves of NCrystal 4.4.6,
with a header note that they are too soft, until then.

## Validation

NCrystal 4.4.6, the same with the cell of Skinner 1961, the proposed file
and the own DFPT (not converged, for comparison), at 293.15 and 77K. The
cell moves the Bragg edges. The curves of phonondb (smaller msd) lower
the cross section without Bragg scattering by 5 to 7% at 1 to 2 Aa and
that beyond the Bragg cut-off by 2.5% at 8 Aa (293.15K, 2.2% at 77K):

![Cross sections](results/plots/xs.svg)

No total cross section of ZnS is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`) for the proposed file
as final: plots of the heat capacity against the measured Cp of Gurevich
et al. 2016 (19.6 to 313 K, with uncertainties) and Robie and Hemingway
1995 (to 320 K: from about 150 K the gap between Cp and the harmonic Cv
is larger than the differences between the candidates), of the entropy
against Gurevich et
al. (smoothed, from 14 K) and Robie and Hemingway (to 1300 K), of the
displacements of Zn and S against Moss et al. 1980 (and, on request, the
model of Reid 1983), of the phonon dispersion against Vagelatos et al.
1974 with the branches of phonondb, and of the phonon spectra (no
measured one). The own DFPT is not on the page (its q-points are not
converged). The summary of `results/summary.md` heads the page. The
elastic constants are not in the plots (no such kind of plot): the
comment of the heat capacity plot gives the Debye temperatures.

## Open issues

- Question in `open.json`: the curves of phonondb mp-10695 (proposed) or
  those of NCrystal 4.4.6. Neither passes all checks.
- The msd measured by Moss et al. 1980 (natural crystal) is 4 to 6% above
  that of phonondb at 285 K, and the two diffraction studies differ by 4
  to 7%. A measurement on pure ZnS would settle whether the calorimetry
  or the diffraction is right about the low energy modes.
- Own DFPT: the q-points 6x6x6 are not converged (TA halfway to L 4.4%
  below a direct calculation, 13.5% with 3x3x3). The 6x6x6 run took about
  20 hours on four cores, and 8x8x8 has 29 irreducible q-points against
  16, with direct checks needed off that grid. A possible further step is
  direct DFPT at a few small wave vectors along the acoustic branches
  only. Question in `open.json`.
- phonondb used a 2x2x2 supercell of the conventional cell: its
  convergence with the supercell is not known.
- The Table III values of Moss et al. at 1070 K: B of S (2.644 Aa^2) is
  1.1% below 8 pi^2 kT / alpha of the same column (2.673 Aa^2, 1.2 standard
  deviations of B), all other entries agree within 0.4%. Probably a
  misprint of B or alpha. The comparison uses B as printed.

## References

- B. J. Skinner, Am. Mineral. 46 (1961) 1399
- E. A. Jumpertz, Z. Elektrochem. 59 (1955) 419,
  https://doi.org/10.1002/bbpc.19550590520 (COD 1100043)
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131
- V. M. Gurevich, V. O. Osadchii, V. B. Polyakov, K. S. Gavrichev and
  E. G. Osadchii, Thermochim. Acta 641 (2016) 14,
  https://doi.org/10.1016/j.tca.2016.08.006 (values from the ThermoML
  archive of NIST TRC)
- M. Cardona, R. K. Kremer, R. Lauck, G. Siegle, A. Munoz, A. H. Romero
  and A. Schindler, Phys. Rev. B 81 (2010) 075207,
  https://doi.org/10.1103/PhysRevB.81.075207, arXiv:0911.5022
- B. Moss, R. K. McMullan and T. F. Koetzle, J. Chem. Phys. 73 (1980)
  495, https://doi.org/10.1063/1.439845
- N. Vagelatos, D. Wehe and J. S. King, J. Chem. Phys. 60 (1974) 3613,
  https://doi.org/10.1063/1.1681581
- D. Berlincourt, H. Jaffe and L. R. Shiozawa, Phys. Rev. 129 (1963)
  1009, https://doi.org/10.1103/PhysRev.129.1009 (as quoted by Vagelatos
  et al., not read)
- J. S. Reid, Acta Cryst. A39 (1983) 1,
  https://doi.org/10.1107/S010876738300001X
- M. Schlipf and F. Gygi, Comput. Phys. Commun. 196 (2015) 36,
  https://doi.org/10.1016/j.cpc.2015.05.011 (SG15)
- P. Giannozzi et al., J. Phys.: Condens. Matter 21 (2009) 395502,
  https://doi.org/10.1088/0953-8984/21/39/395502 (Quantum ESPRESSO)
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-10695,
  https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
