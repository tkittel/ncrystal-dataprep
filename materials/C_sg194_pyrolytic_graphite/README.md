# C_sg194_pyrolytic_graphite

## Summary

- Data file (`results/`): anisotropic `uij` added to both sites, with the
  shape of the X-ray refinement at 293 K of Chen, Trucano and Stewart
  (Acta Cryst. A33 (1977) 823) as quoted by Chen and Trucano (Acta Cryst.
  A34 (1978) 979, doi:10.1107/S0567739478002004): U11 0.0030 and 0.0033,
  U33 0.0140 Å². Structure, cell and the VDOS of ENDF/B-VIII.0 unchanged.
  Header rewritten: name, uses (oriented crystals and polycrystalline
  reactor graphite), compatible COD and Materials Project entries,
  references, and the measured deficits of the VDOS. The `lcaxis` comment
  is kept.
- Proposed (`output/C_sg194_pyrolytic_graphite.ncmat`): the same file with
  the VDOS of an own DFPT calculation (Quantum ESPRESSO, LDA, cell relaxed
  in LDA, `scripts/dft.py`). **No candidate agrees with the measurements
  within their uncertainties**, this one included: its Cv is above the
  measured Cp by 5 to 13% at 25 to 70 K and by 1.5 to 5% at 75 to 300 K
  (Cv can not exceed Cp), and its msd at 293 K is 7% above the X-ray Ueq.
  It is proposed as the least bad: the ENDF/B-VIII.0 curve is 25 to 42%
  low in Cv below 25 K and 13% low in msd at 293 K, the force model of
  Nicklow et al. is 13 to 15% low in Cv at 200 to 300 K, and mp-48 is 40
  to 70% high below 30 K. Above 500 K the DFPT, ENDF/B-VIII.0 and mp-48
  curves agree within 0.4% in Cv. A decision for the maintainer
  (`open.json`).
- A hybrid VDOS (force model of Nicklow et al. below 20 meV,
  ENDF/B-VIII.0 above 40 meV) is not proposed: its Cv is above the
  measured Cp by 8% at 60 K and by 1.3 to 1.7% at 100 to 300 K.
- One file serves both uses (see Dynamics).
- VDOS per axis (c and basal plane) of each calculation with force
  constants are in `output/vdos_dfpt.txt`, `output/vdos_nicklow.txt` and
  `output/vdos_mp.txt`, for NCrystal once it takes per-axis VDOS.
- The phonons measured by Nicklow et al. 1972 (their Fig. 6, no table) are
  digitised by a script from the page scan into
  `input/nicklow1972_fig6.csv` (57 points, provenance in
  `input/provenance.json`), and shown in the dispersion plots.

## Review of the existing file

- Header cited AMCSD 0014675 without address and Trucano and Chen 1975
  without title or DOI. Both are the same structure as COD 9011577.
  It told the history of the file (versions 2.0.0, 2.6.0) and speculated
  on the low cross section below the Bragg cut-off. The Materials Project
  entry (mp-48) was not cited.
- The structure matches COD 9011577 (a 2.464, c 6.711 Å, sites 2b and 2c
  at z = 1/4). Density 2.261 g/cm³ (the pyrolytic sample of EXFOR
  21016002 has 2.24, reactor graphite 1.5 to 1.8 g/cm³ after Hawari and
  Gillete: users of porous graphite set `density` themselves).
- Sites were isotropic. Triage claims checked:
  - "Sites strongly anisotropic": yes, U33/U11 = 4.2 to 4.7 at 293 K.
  - "msd at 293 K 21-24% below Ueq of COD 9011577": the numbers are right
    (0.00587 against 0.0076 Å²), but COD's U11 is not a measurement:
    Trucano and Chen fixed it at 0.0031 Å² (from Ludsteck 1972). Against the
    X-ray Ueq at 293 K (0.00677 Å²), the file is 13% low.
  - "Cross section below the Bragg cut-off far below measurements": yes,
    and true for all candidates. At room temperature polycrystalline
    samples range from 0.55 b (Palevsky) to 10 b (granular samples), from
    small angle scattering, so this tests the samples more than the VDOS.
    The rise from 300 to 1020 K (Palevsky) is reproduced by all
    candidates, with an excess of 0.1 to 0.6 b.
  - "Header incomplete": yes, rewritten.

## Sources

Read for this material:

- Trucano and Chen, Nature 258 (1975) 136, doi:10.1038/258136a0 (all):
  neutron, natural single crystal, temperature not stated, extinction
  neglected, U11 fixed at 0.0031 Å², U33 0.016 to 0.017 Å² (Table 2,
  four refinements). Structure source of the file. Table 2 heads its
  first column "P1", but the text says that refinement had a centre of
  symmetry at the origin (P-1): a misprint, noted in
  `input/trucano1975_table2.csv`.
- Chen, Trucano and Stewart, Acta Cryst. A33 (1977) 823 (all): X-ray
  charge density refinements (Mo Kα, natural crystal 0.2 x 0.4 x 0.04 mm,
  mosaic 0.4 to 0.8°, 293 K, sinθ/λ up to 1.2 Å⁻¹, cell a 2.461(4),
  c 6.706(2) Å). Table 2 gives U11 and U33 of both sites for six
  refinements: U33 is 0.0126 to 0.0148 in all of them, so it hardly
  depends on the charge density model. No correction for thermal diffuse
  scattering. The values quoted by Chen and Trucano 1978 are column 6
  (with extinction). Their "no extinction" values mix columns 4 and 5.
- Chen and Trucano, Acta Cryst. A34 (1978) 979 (all): Table 1 gives U11
  and U33 "at 300 K" of the X-ray refinement above, and values from
  Ludsteck and from a phonon spectrum (Young and Koppel). Source of the
  `uij` shape (via `input/chen1978_table1.csv`).
- Ludsteck, Acta Cryst. A28 (1972) 59, doi:10.1107/S0567739472000130
  (all, German): neutron powder diffraction on extruded Iso-AMT graphite,
  25 to 1850 °C. Only changes of the msd between temperatures, as
  effective Debye temperatures (Table 1). The inelastic background under
  the reflections was interpolated from the wings (his Fig. 5), so the
  thermal diffuse scattering peaked at the reflections is not removed,
  which lowers the measured rise. 002 and 004 disagree above 1750 K.
- Nicklow, Wakabayashi and Smith, Phys. Rev. B 5 (1972) 4951,
  doi:10.1103/PhysRevB.5.4951 (all, with the appendix): phonons of
  pyrolytic graphite (c axes within 0.4°, a axes random) along [001] and
  in the basal plane (Fig. 6 only), the fourth-neighbour axially
  symmetric force model fitted to them (Table II), elastic constants of
  the model and measured by sound velocity (Table III), TO along c at
  Gamma about 1.35 THz after correction for resolution (text, Fig. 2),
  electronic γ 0.6e-5 cal/(K² mol). TA and TO along [001] in Fig. 6 are
  uncorrected maxima. In the basal plane the wave vector of the
  longitudinal data is not well defined (constant-energy scans near
  three rings), and the authors trust them only below about 12 THz.
- DeSorbo and Tyler, J. Chem. Phys. 21 (1953) 1660,
  doi:10.1063/1.1698640 (all): Cp of polycrystalline Acheson graphite
  (grade CS, crystallites about 230 Å along c) from 13 to 301 K, all points
  (Table I). Stated accuracy 2 to 3% below about 30 K, 0.1% above, but
  neighbouring points scatter by about 2% up to 300 K (e.g. 293 and
  295 K). Cp ∝ T² from 13 to 54 K.
- Hawari and Gillete, Nucl. Data Sheets 118 (2014) 176,
  doi:10.1016/j.nds.2014.04.030 (all): molecular dynamics of porous
  reactor graphite. It does not describe the crystalline graphite VDOS of
  the file.
- Frikkee, Nucl. Instrum. Methods 125 (1975) 307,
  doi:10.1016/0029-554X(75)90284-0 (abstract, tables, the measurement):
  pyrolytic graphite as a tunable filter, transmission only in figures.
  Nothing on structure or dynamics.

Tables in `input/` (via `scripts/fetch.py`, terms publication-values):
Table I of DeSorbo and Tyler, Table 1 of Ludsteck, Table 1 of Chen and
Trucano, Table 2 of Trucano and Chen, Tables II and III of Nicklow et al.,
and the points digitised from Fig. 6 of Nicklow et al. Also COD 9011577,
9000046, 9008569, 1200017, mp-48 (CIF and pheasy force constants), the
SG15 pseudopotential of C, NIST-JANAF C-002, and 11 EXFOR subentries.
phonondb has no graphite (P6_3/mmc) entry (only mp-990448, P6/mmm).

Fig. 6 of Nicklow et al. was digitised once from the page scan with
`devel/pypath/ncdataprep/digitise.py` (axes calibrated on the tick marks,
residuals 0.016 THz and 0.001 in xi) and a marker detector written for it
(open markers as enclosed white areas, filled circles by erosion, bars by
their end ticks), outside the repository. The branch labels are those of
the figure. One point (a vertical bar at M near 14 THz, on the frame
among the model lines) is left out. The header of the CSV file says how
each kind of marker was read.

Publications with phonon energies or measured spectra of graphite, not
held:

- Maultzsch et al., Phys. Rev. Lett. 92 (2004) 075501, and Mohr et al.,
  Phys. Rev. B 76 (2007) 035439 (inelastic X-ray scattering, in-plane
  branches up to 200 meV): would test the in-plane optical modes of the
  calculations. Not asked for: Cv above 300 K (where those modes count)
  is the same within 0.4% for DFPT, ENDF/B-VIII.0 and mp-48.
- Bosak et al., Phys. Rev. B 75 (2007) 153408 (elastic constants of
  single crystals by inelastic X-ray scattering): C44 of a single crystal,
  against the 0.40 of pyrolytic graphite used here. Not asked for: C44 of
  the DFPT (0.76) is above both values.
- Dolling and Brockhouse, Phys. Rev. 128 (1962) 1120 (branches along c,
  superseded by Nicklow et al.), and inelastic neutron spectra of
  graphite powders (figures only). Not asked for.
- DeSorbo and Nichols, J. Phys. Chem. Solids 6 (1958) 352 (Cp from 1 to
  20 K): would test the lowest phonons below 13 K. Not asked for: the
  candidates already differ at 13 to 20 K.
- Cp measured above 300 K (needed to compare Cv up to 2000 K with
  measurements rather than NIST-JANAF): not asked for, as the candidates
  differ by under 0.4% there, less than Cp - Cv.

## Structure

Kept: Trucano and Chen 1975 (COD 9011577), neutron, the source of the
file. COD 9000046 (Fmmm setting) and 9008569 (P6_3mc) describe the same
structure with a 0.3% smaller cell (Bragg cross sections within 3 to
4.5%, `results/plots/structures.svg`) and are listed as compatible.
mp-48 (PBE, c = 7.80 Å) only matches in topology. The cell of Chen,
Trucano and Stewart at 293 K (a 2.461(4), c 6.706(2) Å) agrees within
0.1%.

`uij`: the site symmetry of 2b and 2c (-6m2) gives U22 = U11,
U12 = U11/2, U13 = U23 = 0 (checked with `review.symmetrised_uij`, and the
structure factors of the file against an independent sum: 1e-14). The
shape is from the X-ray refinement with extinction corrections at 293 K,
the only one with a measured U11. Anisotropy 1.7 (threshold 0.05).
NCrystal scales both sites to the msd of C.

Disorder of the samples:

- Trucano and Chen 1975 and Chen, Trucano and Stewart 1977: natural
  crystals (stacking faults possible). Static disorder along c would
  raise U33. The X-ray U33 (0.0140) is 3% below the force model of
  Nicklow et al. at 293 K (0.0144, dynamics only) and 13% below the DFPT
  (0.0161), so the static part is small. No TDS correction, which lowers
  U slightly. The neutron U33 (0.016 to 0.017) is higher, at an unstated
  temperature.
- Ludsteck: extruded Iso-AMT (nuclear) graphite, nearly isotropic.
- Nicklow et al.: pyrolytic graphite (turbostratic in the basal plane).
- DeSorbo and Tyler: polycrystalline Acheson graphite, small crystallites.
- Cross sections: see Validation.

## Dynamics

### Own calculation

`scripts/dft.py` (slow, about 4 hours on 4 cores): Quantum ESPRESSO 7.6,
SG15 pseudopotential (PBE) used with LDA, 80 Ry, Marzari-Vanderbilt
smearing 0.04 Ry, 12x12x4 k-points, cell relaxed in LDA, DFPT on a 6x6x2
q-grid, force constants to phonopy (`output/dfpt_fc.tar.xz`, read by
`scripts/phonons.py`).

Functional, by the measured c (6.711, 6.706 at 293 K) and interlayer
modes (relaxed at 80 Ry, 12x12x4 k-points):

| | a (Å) | c (Å) | interlayer modes |
|---|---|---|---|
| LDA | 2.463 | 6.625 to 6.647 | stable, close to measured |
| PBE | 2.463 | 7.504 | (layers hardly bound) |
| rVV10 | 2.467 | 6.707 | imaginary in DFPT (-1.1 THz at Gamma) |
| vdW-DF2-B86R | 2.462 | 6.620 | imaginary in DFPT and in frozen phonons |
| vdW-DF-optB86b | 2.462 | 6.610 | not run |
| vdW-DF2-C09 | 2.462 | 6.530 | not run |
| LDA at the measured cell | | 6.711 | compression mode at Gamma 3.05 THz (own cell 3.40, both at 12x12x4 k-points, 0.02 Ry) |

Convergence, interlayer modes at Gamma (shear TO, compression LO):
k-points 12x12x4 against 18x18x4 with 0.04 Ry smearing within 1%. With
0.02 Ry, 16x16 to 24x24 in-plane scatter by ±3% (12x12 is 10% low).
kz 4 against 6 and 8: no change. Cut-off 80 against 100 Ry: compression
mode -1%, shear mode -6%, with the error of the acoustic sum rule at
Gamma (0.62 THz at 80 Ry, 0.42 at 100 Ry). So the shear modes and C44
may be somewhat lower at a higher cut-off. q-grid: direct DFPT at
q = (1/4, 0, 0) and (1/4, 0, 1/4), off the 6x6x2 grid, against the
interpolated force constants: all 12 modes within 0.7% (bending and
interlayer modes interpolated 0.5 to 0.7% high, the others within 0.3%).

Against the measurements:

| | DFPT | Nicklow model | mp-48 | measured |
|---|---|---|---|---|
| a, c (Å) | 2.463, 6.647 | 2.45, 6.70 (fixed) | 2.460, 7.079 (CIF: 7.80) | 2.461, 6.706 (293 K) |
| C33, C44 (1e11 dyn/cm²) | 3.23, 0.76 | 3.69, 0.49 | 1.42, 0.15 | 3.65(10), 0.40(4) |
| C11, C66 | 108, 43 | 142, 45 | 110, 43 | 106(2), 44(2) |
| TO, LO along c at Gamma (THz) | 1.45, 3.49 | 1.40, 3.82 | 0.87, 2.28 | 1.35 (corrected), 3.76 |
| TA/TO, LA/LO at A (THz) | 1.14, 2.52 | 0.99, 2.71 | 0.57, 1.60 | 1.03 (uncorrected), 2.64 |

Measured elastic constants: Seldin by sound velocity, in Table III of
Nicklow et al. Measured modes: Fig. 6 of Nicklow et al. (digitised).
The DFPT branches follow the measured TA_perp (bending) branch in the
basal plane, and the in-plane LA and TA slopes, while the compression
modes (LO along c, TO_perp near Gamma) are 5 to 8% low. In-plane, the
DFPT is close to mp-48 and to the ENDF/B-VIII.0 curve above 25 meV
(`results/plots/vdos.svg`), while the force model of Nicklow et al. is
much stiffer there (in-plane optical modes not measured by them).

### Candidates

All with the `uij` shape of the file. Cv against DeSorbo and Tyler (γT
removed), msd against the X-ray Ueq at 293 K (0.00677 Å²):

| | msd 293 K | Cv/Cp-1: 13-20 K | 25-60 K | 60-100 K | 100-300 K | 300 K |
|---|---|---|---|---|---|---|
| ENDF/B-VIII.0 (`results/`) | 0.00587 | -42 to -33% | -25 to -8% | -6 to -3% | -4 to +3% | +0.8% |
| DFPT (proposed) | 0.00726 | -21 to -7% | +5 to +13% | +4 to +12% | +1.4 to +8% | +2.0% |
| Nicklow model | 0.00661 | -26 to -14% | -3 to +7% | -1 to +8% | -15 to +1% | -13.7% |
| mp-48 | 0.00985 | +40 to +59% | +26 to +65% | +9 to +28% | +1 to +11% | +1.4% |

The points of DeSorbo and Tyler scatter by about 2% from point to
point above 60 K (e.g. ENDF/B-VIII.0 +2.6% at 184 K, +0.3% at 190 K),
more than their stated 0.1%.

- Low temperatures (the lowest phonons, and the displacements along c):
  the DFPT is closest below 25 K, the force model of Nicklow et al. at 25
  to 100 K. The DFPT is above Cp at 25 to 70 K by up to 13%: its
  compression modes are too soft (C33 12% low, first VDOS peak at 14.5
  meV against 16 meV in the force model). The ENDF/B-VIII.0 curve has
  that peak at 20 meV, far too stiff.
- Room temperature (crystals): msd at 293 K DFPT +7%, Nicklow -2%,
  ENDF/B-VIII.0 -13%. Per axis (phonopy, C1): DFPT U11 0.0026, U33
  0.0161, Nicklow 0.0026, 0.0144, mp-48 0.0044, 0.0221, measured 0.0030
  to 0.0033, 0.0140. Cv at 300 K: ENDF/B-VIII.0 +0.8%, DFPT +2.0%,
  Nicklow -13.7%.
- High temperatures (reactor): Cv of the DFPT, ENDF/B-VIII.0 and mp-48
  within 0.4% at 500 to 2000 K (below NIST-JANAF Cp by 0.4% at 500 K and
  4.9% at 2000 K, which includes Cp - Cv). The rise of U33 from 300 to
  1150 K measured by Ludsteck, 0.022 (0.017 to 0.028) Å², is below all:
  ENDF/B-VIII.0 0.029, Nicklow 0.034, DFPT 0.038 (with the file shape),
  and DFPT 0.043 per axis. His method lowers the rise (TDS), so this is
  weak evidence. U11 rises as in the calculations (0.0054 measured,
  0.0047 DFPT).
- Per axis: the DFPT gives U33/U11 = 2.8 at 20 K, 6.2 at 300 K and 8.0
  at 1000 K, the file has 4.5: at the same msd U33 is 21% too high at
  20 K and 12% too low at 1000 K.
- Low energies: all VDOS rise slower than E² below 5 meV (bending modes),
  as the T² law of Cp at 13 to 54 K implies. The curves start at 0.5 meV
  (DFPT, Nicklow, mp-48) and 1 meV (ENDF/B-VIII.0).

Choice: none agrees within the uncertainties. The DFPT is proposed as the
least bad: it is the closest below 25 K, second in msd at 293 K after the
force model of Nicklow et al. (whose in-plane modes are far too stiff,
Cv 13 to 15% low at 200 to 300 K), and it equals ENDF/B-VIII.0 at high
temperatures. Against it: Cv above Cp by up to 13% at 25 to 70 K and
1.5 to 5% at 75 to 300 K (ENDF/B-VIII.0: -42 to -3% below 100 K, and
+0.4 to +0.8% at 200 to 300 K). A splice (force model of Nicklow et al.
below about 20 meV, DFPT above) would mainly fix the compression modes,
but the force model is itself 7.5% above Cp at 50 to 70 K, so it was not
made. One file serves both uses: the candidates do not differ in Cv above
500 K, and the one `uij` shape is the limit for reactors (Open issues).

Plots: `results/plots/vdos.svg`, `results/plots/heatcapacity.svg`,
`results/plots/msd.svg`, `results/plots/dispersion.svg`,
`results/plots/xs.svg`, `results/plots/structures.svg`.

## Validation

`results/datalib/validation/C_sg194_pyrolytic_graphite.toml`, for
`output/C_sg194_pyrolytic_graphite.ncmat` (DFPT) as final, with the
Nicklow model and mp-48 as extra `[[datafile]]` (on request). The
ENDF/B-VIII.0 curve is the existing stdlib file, shown in the builds for
the review. From the existing plots:

- Plot 1 (polycrystalline, `xmin` 1e-7): kept 14181002, 13733003,
  23721003 to 005 (on request), 11361002 (on request). Added 11359002
  (Walton, from the old plot 3, which applied temperatures to it although
  EXFOR gives none). 21016002 (pyrolytic) moved to the pyrolytic plot.
- Plot 2 (13761003, pyrolytic): now with `bragg=0`, plus 21149003 and
  21016002 on request.
- Plot 3 (temperatures): now only Palevsky (11782002), the one set with
  temperatures, with 300 and 1020 K shown and 478 and 720 K on request.
  21149003 has no temperature in EXFOR and moved to the pyrolytic plot.
- Still left out: 13761002 (the same sample 3° off normal),
  21149002 (beam along the basal planes, texture of the sample not
  stated), 21016004 (electro-graphite foil, up to
  4000 b), 20311002 (glassy carbon with H), 23721002 (two cross sections
  in one table), and Bowman 2008 (14232002, 003: granular samples, 10 b
  of small angle scattering).
- New: heat capacity (DeSorbo and Tyler, all points, 10 to 300 K, γ of
  Nicklow et al.), msd (X-ray Ueq at 293 K), dispersion (the measured
  phonons of Nicklow et al., digitised, with labels of the branches, the
  DFPT branches tied to the data file, the Nicklow model and mp-48 tied
  to their data files on request, and the measured sound velocities near
  Gamma), vdos (no measured data with values).
- The DFPT branches are literature data with a reference to the
  ncrystal-dataprep repository and terms Apache-2.0, as there is no
  publication: see `open.json`.

Per-axis displacements cannot be shown on the website (msd plots are per
element): the msd plot comment points here, `results/plots/msd.svg` has
them. Heat capacity above 300 K: no measurement is held (NIST-JANAF is
an evaluation), and the candidates differ by under 0.4% there.

Checked with `ncdatalibtool check -n biome` on a clone of ncrystal-datalib
with these files copied in: passes once the entries of this material in
`_temporary_max_shown` (cli.py) are removed, which are no longer needed.

## Open issues

- No candidate agrees with Cp within its uncertainties (Dynamics).
- One `uij` shape for all temperatures: U33/U11 is 2.8 at 20 K, 6.2 at
  300 K and 8.0 at 1000 K in the DFPT, so at the same msd U33 is 21% too
  high at 20 K and 12% too low at 1000 K. Per-axis VDOS in NCrystal would
  fix it (curves ready in `output/`).
- NCrystal's incoherent approximation and the pores of real samples: the
  cross section below the Bragg cut-off is 0.1 to 0.6 b above all
  candidates at 300 to 1020 K (Palevsky).
- Questions for the maintainer: `open.json`.
