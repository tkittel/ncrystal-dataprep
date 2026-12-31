# Fe3C_sg62_Cementite

A new material: cementite, Fe3C (orthorhombic, Pnma, 16 atoms per cell),
the iron carbide of steels and cast irons, requested for McStas (NCrystal
issue 385) and of use for Bragg edge imaging of steels. Parked: the VDOS
waits for the own spin-polarised DFT phonons (`scripts/dft.py`), which are
not run yet. No data file is proposed until then.

## Summary

- **Structure**: the time-of-flight neutron powder refinement at 300K of
  Wood et al. 2004 (COD 2300076): a=5.08395, b=6.7558, c=4.51728 Aa,
  density 7.687 g/cm3. Their displacements are isotropic, with one value
  for both Fe sites, and that of C falls with temperature, so they give no
  uij (see Structure).
- **Magnetism**: cementite is a ferromagnetic metal below its Curie
  temperature, Tc about 480K (Wood et al. 2004, abstract: 472(3)K from
  their fit to the cell volume, 483(5)K from the magnetisation of Tsuzuki
  et al. 1984 as quoted by them). Its magnetic structure was not
  determined (Wood et al. 2004). The data file will not model magnetic
  scattering (magnetic Bragg scattering on the nuclear reflections, spin
  waves, paramagnetic scattering above Tc), and its header will say so.
- **Dynamics**: no usable candidate yet. phonondb has no entry for Fe3C.
  The Materials Project entry mp-510623 may have phonons, but checking
  needs an API key (`open.json`). Harmonic phonons of MACE-OMAT-0 were not
  usable (cell 6% too small, as for non-magnetic cementite, see
  Dynamics). An own spin-polarised DFPT calculation is planned
  (`scripts/dft.py`, Quantum ESPRESSO), but every sound setting needs more
  than a day and a half on four cores: the options and their run times
  are in Own calculation, the choice in `open.json`.
- **Validation data found**: the Fe partial phonon DOS measured by nuclear
  resonant inelastic X-ray scattering (Mauger et al. 2017, closed access,
  `papers_wanted`), ultrasonic sound velocities at room temperature
  (elastic Debye temperature 484K), the heat capacity from about 102 to 323K
  derived from steels (Andes 1935), and the cell from 4.2 to 600K (Wood et
  al. 2004). No heat capacity below 100K was found (`papers_wanted`), and
  EXFOR has no cross sections of cementite.

## Review of the existing file

None: NCrystal 4.4.6 has no cementite file.

## Sources

- I. G. Wood, L. Vocadlo, K. S. Knight, D. P. Dobson, W. G. Marshall, G.
  D. Price and J. Brodholt, "Thermal expansion and crystal structure of
  cementite, Fe3C, between 4 and 600K determined by time-of-flight neutron
  powder diffraction", J. Appl. Cryst. 37 (2004) 82,
  https://doi.org/10.1107/S0021889803024695 (read): HRPD at ISIS, 1.3g of
  Fe3C made at 1.5 GPa, with traces of wuestite (strongest impurity peak
  2.5% of the strongest Fe3C peak). Cells at 4.2K and every 20K from 20
  to 600K, all in COD (2300061 to 2300091, CC0). Rietveld refinements with
  isotropic displacements, those of the two Fe sites constrained equal,
  and the magnetic scattering ignored (no features of it seen in the
  difference patterns). Tc about 480K, Debye temperature 604(44)K and
  volume 153.60(2) Aa^3 of the paramagnetic phase at 0K from a fit to the
  volume. COD 2300076 (300K) **used**, 2300061 (4.2K) and 2300091 (600K)
  compared.
- COD 9016584: F. H. Herbstein and J. Smuts, Acta Cryst. 17 (1964) 1331,
  https://doi.org/10.1107/S0365110X64003346, X-ray and neutron powder
  refinements (not read). COD 1008725: D. Fruchart, P. Chaudouet, R.
  Fruchart, A. Rouault and J. P. Senateur, J. Solid State Chem. 51 (1984)
  246, https://doi.org/10.1016/0022-4596(84)90340-2, neutron powder
  diffraction (not read). Compared.
- E. J. Fasiska and G. A. Jeffrey, "On the cementite structure", Acta
  Cryst. 19 (1965) 463, https://doi.org/10.1107/S0365110X65003602 (read):
  anisotropic X-ray refinement of a single crystal of (Fe2.7Mn0.3)C, not
  of Fe3C, not in COD. Not used.
- Materials Project mp-510623 (CC BY 4.0), from its public OPTIMADE
  interface (`input/mp-510623_optimade.json`): PBE, Pnma, 16 atoms, 0.056
  eV/atom above the convex hull. The phonons need the API key.
- M. Umemoto and H. Ohtsuka, "Mechanical properties of cementite", ISIJ
  Int. 62 (2022) 1313, https://doi.org/10.2355/isijinternational.isijint-2022-048
  (open access, read): a review with the measured sound velocities (Table
  2) and recommended values at room temperature (Table 1, Curie
  temperature 493K, range 453 to 513K). Measured elastic constants of
  single crystals are rarely reported (their ref. 35, not read).
- R. V. Andes, "The heat capacity of iron carbide", thesis, Iowa State
  College (1935), https://doi.org/10.31274/rtd-180813-14675 (open access,
  read): Cp of iron carbide from -171 to +50C (abstract, Table 10), extrapolated
  to 6.67% C from steels with 1.15 to 1.55% C (Table 1), and the entropy
  at 298K, 23.55 cal/(K mol), with Cp below 100K taken similar to that of
  iron.
- B. Chen et al., "Experimental constraints on the sound velocities of
  cementite Fe3C to core pressures", Earth Planet. Sci. Lett. 494 (2018)
  164, https://doi.org/10.1016/j.epsl.2018.05.002 (author manuscript,
  OSTI 1462754, read): nuclear resonant inelastic X-ray scattering at 300K
  up to 153 GPa. At 0 GPa its Debye sound velocity agrees with that of
  Gao et al. 2009 for a fine powder.
- K. D. Litasov et al., J. Geophys. Res. Solid Earth 118 (2013) 5274,
  https://doi.org/10.1002/2013JB010270: bulk modulus 192(3) GPa of the
  paramagnetic phase (abstract only, the full text could not be
  downloaded).
- Not read: L. Gao et al., Geophys. Res. Lett. 35 (2008),
  https://doi.org/10.1029/2008GL034817, and J. Synchrotron Rad. 16 (2009)
  714, https://doi.org/10.1107/S0909049509033731 (open access, but the
  publishers' bot checks refused the download), nuclear resonant
  scattering of Fe3C under pressure. Their sound velocities at 0 GPa are
  quoted by Umemoto and Ohtsuka 2022.
- Not held (closed access, `papers_wanted`): L. Mauger et al., "Phonons
  and elasticity of cementite through the Curie temperature", Phys. Rev.
  B 95 (2017) 024308, and B. Hallstedt et al., "Thermodynamic properties
  of cementite (Fe3C)", Calphad 34 (2010) 129.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08): `FE3C` and
  `CEMENTITE` with `--process ''` (no subentries), `6-C-CMP` and
  `26-FE-CMP` with `--process '' --emax 1` (no cementite or carbon steel).
- NIST-JANAF has no table of Fe3C.

## Structure

Pnma, Fe1 on 8d, Fe2 and C on 4c. The refinements of Wood et al. at 4.2,
300 and 600K:

| T [K] | a [Aa] | b [Aa] | c [Aa] | V [Aa^3] | Fe1 x, y, z | Fe2 x, z | C x, z | U Fe, C [Aa^2] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4.2 | 5.08493 | 6.73631 | 4.51400 | 154.621 | 0.18406, 0.05714, 0.33293 | 0.03362, 0.84089 | 0.89417, 0.45033 | 0.0141, 0.0406 |
| 300 | 5.08395 | 6.7558 | 4.51728 | 155.151 | 0.18459, 0.05938, 0.33402 | 0.0346, 0.83775 | 0.89836, 0.44669 | 0.0124, 0.0288 |
| 600 | 5.08990 | 6.7810 | 4.52797 | 156.281 | 0.19054, 0.05722, 0.33137 | 0.03453, 0.83714 | 0.90599, 0.44807 | 0.0228, 0.0163 |

The cell at 300K (COD 2300076) is used: neutron data at a stated
temperature, near the temperatures of use (steels at room temperature).
Below Tc the thermal expansion is small (the volume grows by 0.34% from
4.2 to 300K, the a axis shrinks), so the choice between 4.2 and 300K
matters little. The other refinements agree on the cell within 0.2% in
volume (COD 9016584: 155.35 Aa^3, COD 1008725: 155.4 Aa^3), but put C at
x=0.890 (Herbstein and Smuts) and 0.8764(22) (Fruchart et al.), against
0.894 to 0.906 of Wood et al. mp-510623 has a volume of 152.24 Aa^3, 1.5%
below the measured one at 4.2K, and C at x=0.877 (in Pnma axes).

Displacements: Wood et al. refined isotropic values only, with the two Fe
sites constrained equal, for lack of counts (1.3g of sample) and because
the magnetic scattering was ignored. The value of C falls from 0.041 to
0.016 Aa^2 between 4.2 and 600K while that of Fe rises, which is not
physical. So no measured uij or msd is usable: the data file will take
the uij shapes and msd from the phonons.

## Dynamics

No VDOS is proposed until the own calculation is run.

- phonondb: no entry. The phonondb collection of the NIMS Materials Data
  Repository has none for Fe3C, Fe2C, Fe5C2 or Fe7C3 (searched on
  2026-12-31, the same search finds the FeS2 entries).
- Materials Project mp-510623: whether it has phonons, and whether they
  are spin-polarised, needs the API key (`open.json`). Its volume is that
  of a magnetic calculation: non-magnetic DFT gives 143.5 Aa^3 (Vocadlo et
  al. 2002, as quoted by Wood et al. 2004), 7.5% below the measured volume
  at 300K.
- Machine-learned potentials (survey of December 2026, `STATUS.md`): the
  harmonic phonons of MACE-OMAT-0 are not usable. Its equilibrium volume
  is 6% below the measured one (146 against 155 Aa^3), as for
  non-magnetic cementite, and C moves by 0.12 Aa on relaxation. The
  phonons of this ferromagnet need a magnetic calculation.

### Own calculation (planned)

`scripts/dft.py`, not run yet: DFPT with Quantum ESPRESSO
(`ncdataprep.qe`), PBE, collinear spin-polarised (starting magnetisation
0.3 on Fe), SG15 ONCV pseudopotentials (Fe with 3s and 3p semicore
states, 16 electrons, C 4 electrons, 208 electrons per cell), 80 Ry (the
potentials are optimised up to wave vectors of 8.56 and 8.59 1/bohr,
73 and 74 Ry), Marzari-Vanderbilt smearing 0.02 Ry, at the measured cell
at 300K (COD 2300076) with the atoms relaxed in it (the symmetry is kept).
It writes the force constants, the VDOS per element and per principal
axis of the uij of each site, the relaxed positions, the pressure, the
magnetisation and the uij at 293.15K. The inputs were checked without
running pw.x: 16 atoms, space group Pnma found from the generated
positions, nearest distances Fe-C 1.90 to 2.11 Aa and Fe-Fe 2.49 to 2.53
Aa, and phonopy reads the SCF input.

Run time on four cores, estimated from the DFPT runs of
materials/ZnS_sg216_Sphalerite (2 atoms, 80 Ry, about 3.6 s per k-point
and irreducible q) and materials/Cs_sg229 (1 atom, about 0.5 s), scaled
by the perturbations (48 against 6 and 3), the bands (about 110 per spin
channel, both channels, against 13 and 5), the plane waves (about 12650
against 3200) and the projectors (248 against 26 and 18): about 45
minutes per k-point and irreducible q, within a factor of about two
(the two calibrations differ by 1.6 against this scaling). All q-points
of a 2x2x2 or 2x1x2 grid are zone-boundary points left invariant by the
whole point group, so each needs all irreducible k-points: 48 for 6x4x6
(spacing 0.21 to 0.23 1/Aa), 18 for 4x3x5 (0.28 to 0.31 1/Aa).

| Option | q-points | k-points | Run time |
| --- | --- | --- | --- |
| a | 2x2x2 (8 irreducible) | 6x4x6 | about 300 h (7 to 25 days) |
| b | 2x1x2 (4 irreducible) | 6x4x6 | about 150 h (3.5 to 12 days) |
| c | 2x1x2 (4 irreducible) | 4x3x5 | about 57 h (1.4 to 5 days), k-points untested |
| d | finite displacements, 2x1x2 supercell (64 atoms, 14 displacements) | 3x4x3 (15 to 19 irreducible) | about 150 h, as b |

Times include a few hours for the relaxation and the k+q points. A
2x2x2 supercell (128 atoms) would take about 500 hours, so DFPT is the
cheaper method for the same q-points, and `scripts/dft.py` uses it (with
option a as written). Only option a samples the zone boundary along b,
the longest axis (6.76 Aa). A q-grid of Gamma alone (about 36 hours) gives
the zone centre modes but no VDOS. All options exceed a day and a half on
four cores, so the choice, or a run on a larger machine, is left to the
maintainer (`open.json`).

## Validation

Measurements found for the comparisons, once there is a VDOS:

- **Phonon DOS**: Mauger et al. 2017 measured the Fe partial phonon DOS
  of cementite by nuclear resonant inelastic X-ray scattering at ambient
  pressure through Tc (closed access, `papers_wanted`). The only measured
  phonon spectrum of Fe3C at ambient pressure found, and the main test of
  the Fe part of the VDOS. No inelastic neutron scattering of cementite
  was found.
- **Sound velocities and elastic moduli**: ultrasonic VL=5770(11) and
  VS=3076(10) m/s on a sample of 98% density, 5870 and 3104 m/s corrected
  for its porosity (Umemoto, Kruger and Ohtsuka 2019, as tabulated by
  Umemoto and Ohtsuka 2022, Table 2). These give an elastic Debye
  temperature of 484K (480K uncorrected, with the cell of COD 2300076),
  which tests the acoustic part of the VDOS and the T^3 limit of Cv.
  Nuclear resonant scattering gives 5890 and 3050 m/s (Gao et al. 2008,
  few-crystal sample, 477K) and 5610 and 2630 m/s (Gao et al. 2009,
  powder, 413K), as quoted there. Bulk modulus 175(4) and 174(6) GPa
  from compression (Scott et al. 2001, Li et al. 2002, as quoted by Wood
  et al. 2004). Measured single crystal elastic constants are rarely
  reported (Umemoto and Ohtsuka 2022), none was found.
- **Heat capacity**: Andes 1935, Table 10, Cp from about 102 to 323K (8
  values), extrapolated from steels with at most 1.55% C to 6.67% C, so a
  weak test. Naeser 1934 measured pure Fe3C by drop
  calorimetry (from -195C, as cited by Andes, not held). No measurement below 100K
  was found: Hallstedt et al. 2010 should name the calorimetry of
  cementite and its electronic and magnetic parts (`papers_wanted`). The
  magnetic part of Cp grows towards Tc (about 480K), and the electronic
  part must be subtracted as for iron.
- **Thermal expansion**: Wood et al. 2004, the cell at 4.2K and every 20K
  from 20 to 600K (COD 2300061 to 2300091). Volume coefficient below
  1.8e-5 1/K below Tc, 4.1(1)e-5 1/K above. For Cp - Cv.
- **Total cross sections**: none in EXFOR.

Plots and the validation page follow once a VDOS exists.

## Open issues

- The run of `scripts/dft.py`: options a to d and their run times, or a
  larger machine (`open.json`).
- The Materials Project phonons of mp-510623, if any, as a candidate
  (needs the API key, `open.json`).
- Papers wanted: Mauger et al. 2017 (the measured phonon DOS) and
  Hallstedt et al. 2010 (the heat capacity measurements and their
  magnetic and electronic parts).
- Andes 1935, Table 10 (thesis p. 37 of the scan) is to be transcribed
  for the heat capacity comparison.
- Magnetic scattering will not be modelled: a note in the header, as for
  Fe_sg229_Iron-alpha.ncmat and Co_sg194.ncmat. The moments of the own
  calculation will give its size.
- The position of C differs between refinements by up to 0.11 Aa
  (x=0.8764 in COD 1008725, temperature not stated, 0.898 at 300K in COD
  2300076). The relaxed position of the own calculation will be
  compared.
