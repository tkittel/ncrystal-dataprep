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
  the VDOS of an own DFPT calculation (Quantum ESPRESSO, LDA, PAW
  pseudopotential made for LDA, `scripts/dft.py`, see Own calculation).
  **No candidate agrees with the measurements within their
  uncertainties**, this one included: its Cv is above the measured Cp at
  21 to 94 K, by 5 to 14% at 24 to 70 K (Cv can not exceed Cp), its msd at
  293 K is 16% above the X-ray Ueq (its own U33 44% high, from its bending
  branch near Gamma, which the 12x12x2 q-grid does not fix), and the rise
  of its msd from 300 K to 1150, 1750 and 2150 K is 24 to 48% above the
  upper ends of the rise measured by Ludsteck 1972, where ENDF/B-VIII.0 is
  at or just above them. It is proposed as the
  least bad: closest in Cv below 23 K, with ENDF/B-VIII.0 at 100 to 300 K
  (-1 to +6% against -4 to +3%) and in the rise of the cross section below
  the Bragg cut-off from 300 to 1020 K. Its intensities of the 002 to 008
  reflections are 1 to 12% below those with the measured U33, about as far
  as those of ENDF/B-VIII.0 are above (1 to 11%). The ENDF/B-VIII.0 curve
  is 7 to 42% low in Cv below 60 K and 13% low in msd, the force model of
  Nicklow et al. is best in msd (-2%) but 12 to 15% low in Cv at 200 to
  300 K, and mp-48 is 40 to 70% high below 30 K. Above 500 K the DFPT,
  ENDF/B-VIII.0 and mp-48 agree within 1% in Cv. A decision for the
  maintainer (`open.json`).
- New measurements compared: Cp at 292 to 298 K (Picard et al.) and 1273
  to 2873 K (Pavlov et al., Razouk et al.), the entropy of DeSorbo and
  Tyler, the VDOS of nuclear graphite by inelastic neutron scattering
  (Al-Qasir et al. 2021, digitised), and the displacements of Ludsteck up
  to 2150 K in the validation.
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
- Chen, Trucano and Stewart, Acta Cryst. A33 (1977) 823,
  doi:10.1107/S0567739477001995 (all): X-ray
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
  thermal diffuse scattering peaked at the reflections is not removed
  (TDS only partly removed), which lowers the measured rise by an unknown
  amount. 002 and 004 disagree above 1750 K.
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
- DeSorbo and Tyler, Table II (p. 1662): Cp, H - H0 and S smoothed from
  13 to 300 K, S(298.16 K) = 1.372(5) cal/(K mol), 0.004 of it
  extrapolated below 13 K. Cp at 225 K is printed as 1.461, but the H
  and S of the table rise from 200 to 250 K as for 1.41 (Simpson's rule),
  as do the points of Table I (1.398 at 225.3 K): a misprint, noted in
  `input/desorbo1953_table2.csv`. Only S is used.
- Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem. Ref.
  Data Monograph 9 (1998), table C-002 (text p. 550): S(298.15 K) from
  CODATA, based on the Cp of DeSorbo and Tyler. Cp above 298 K fitted to
  drop calorimetry (McDonald, J. Chem. Eng. Data 10 (1965) 243, 341 to
  1723 K, and West and Ishihara 1965, 1191 to 2576 K) and pulse heating
  (Cezairliyan and Righini 1975, 1500 to 3000 K), within 3% to 2000 K
  and 3 to 5% above. So S and Cp of the table rest on calorimetry, but
  it is an evaluation: shown as calculated.
- Picard, Burns and Roger, Rapport BIPM-2006/01 (2006) (all): adiabatic
  calorimetry of ultra-pure polycrystalline graphite (Carbone Lorraine,
  1.78 g/cm³) at 19 to 25 °C: cp = 710.6 + 3.0 (T - 295.15 K) J/(kg K),
  standard uncertainty 0.7 (Eq. 17). 1.5% above NIST-JANAF and DeSorbo
  and Tyler: their Table 5 lists graphites from 639 (Ceylon natural) to
  716 J/(kg K) near 22 °C, so graphites differ by about 1.5% at room
  temperature, more than the uncertainty of each measurement.
- Pavlov et al., J. Nucl. Mater. 538 (2020) 152176,
  doi:10.1016/j.jnucmat.2020.152176 (author manuscript, the parts on cp):
  laser surface heating of unirradiated IM1-24 nuclear graphite, 1647 to
  2488 K in two directions (Tables A1, A2), 20% at two standard
  deviations. 3 to 11% below NIST-JANAF. Tables A3, A4 (750 to 1420 K)
  hold cp from a model: left out.
- Razouk, Beaumont, Hameury and Hay, Therm. Sci. Eng. Prog. 26 (2021)
  101130, doi:10.1016/j.tsep.2021.101130 (all): drop calorimetry of the
  isotropic graphite IG210 from 1300 to 3000 K. cp only as the derivative
  of a fit (Fig. 9, a straight line, digitised from the vector graphics),
  uncertainty a few percent (below 5%). 7% below NIST-JANAF at 1300 K,
  2.7% above at 2900 K.
- Al-Qasir et al., Ann. Nucl. Energy 161 (2021) 108437,
  doi:10.1016/j.anucene.2021.108437 (author manuscript, all): VDOS of the
  nuclear graphites PGA and G347A at room temperature by inelastic
  neutron scattering (ARCS, incident 30, 130 and 300 meV), corrected for
  multiphonon and multiple scattering, resolution deconvolved, in Fig. 4
  only. Single element, so this is the VDOS (incoherent approximation).
  PGA (9 times the sample mass, drawn on top) is digitised, G347A agrees
  with it except at 110 to 150 meV. The same method and G347A data as
  Al-Qasir et al., Carbon 168 (2020) 42, doi:10.1016/j.carbon.2020.05.027
  (Fig. 4(a)). Its low-energy part is too high for a VDOS: Cv 20 to 30%
  above Cp at 13 to 50 K, S 4.7% above at 298 K. The position of the
  interlayer peak (15.3 meV) is the robust test.
- Hawari, Ann. Nucl. Energy 135 (2019) 106940,
  doi:10.1016/j.anucene.2019.106940 (all): a generalised DOS of nuclear
  graphite (SEQUOIA) in Fig. 5, poorer resolution and corrections not
  stated: superseded by Al-Qasir et al. 2021.
- Csonka et al., Phys. Rev. B 79 (2009) 155107,
  doi:10.1103/PhysRevB.79.155107 (arXiv copy, tables): lattice constants
  and bulk moduli of diamond for LDA and PBE (3.532 and 3.569 Å, 467 and
  434 GPa), the reference for the pseudopotential test (Own calculation).
- Mohr et al., Phys. Rev. B 76 (2007) 035439,
  doi:10.1103/PhysRevB.76.035439 (arXiv version, the parts on graphite):
  inelastic X-ray scattering on a grain of a natural graphite flake,
  in-plane branches in figures only. Their own zone-centre energies in the
  text: E2g 196.0 meV and B2g 107.6 meV (other zone-centre values there are
  quoted from others, not used). DFPT 197.4 to 197.6 and 109.3 to 110.0
  meV, the force model of Nicklow et al. 172 meV for B2g.
- Read and not used: Mittal et al., Solid State Commun. 332 (2021) 114324
  (calculation only), Dean
  et al., Phys. Rev. B 82 (2010) 014533 (CaC6), Okita et al.,
  Radioisotopes 73 (2024) 233 (molecular dynamics), Tran et al., J. Chem.
  Phys. 144 (2016) 204120 (per-solid values only in the supplement).

Tables in `input/` (via `scripts/fetch.py`, terms publication-values):
Tables I and II of DeSorbo and Tyler, Table 1 of Ludsteck, Table 1 of
Chen and Trucano, Table 2 of Trucano and Chen, Tables II and III of
Nicklow et al., Tables A1 and A2 of Pavlov et al., Eq. (17) of Picard et
al., and the points digitised from Fig. 6 of Nicklow et al., Fig. 4 of
Al-Qasir et al. 2021 and Fig. 9 of Razouk et al. Also COD 9011577,
9000046, 9008569, 1200017, mp-48 (CIF and pheasy force constants),
NIST-JANAF C-002, and 11 EXFOR subentries. phonondb has no graphite
(P6_3/mmc) entry (only mp-990448, P6/mmm). The pseudopotential of the own
calculation is not kept: `scripts/dft.py` makes it when it runs.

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

- Maultzsch et al., Phys. Rev. Lett. 92 (2004) 075501 (inelastic X-ray
  scattering, in-plane branches up to 200 meV), and tables of the in-plane
  branches of Mohr et al. (figures only): would test the in-plane optical
  modes of the calculations. Not asked for: Cv above 300 K (where those modes count)
  is the same within 1% for DFPT, ENDF/B-VIII.0 and mp-48 from 500 K.
- Bosak et al., Phys. Rev. B 75 (2007) 153408 (elastic constants of
  single crystals by inelastic X-ray scattering): C44 of a single crystal,
  against the 0.40 of pyrolytic graphite used here. Not asked for: the
  DFPT gives 0.395, and its phonons are judged against those measured on
  pyrolytic graphite (Nicklow et al.).
- Dolling and Brockhouse, Phys. Rev. 128 (1962) 1120 (branches along c,
  superseded by Nicklow et al.), and Rols et al., Phys. Rev. Lett. 85
  (2000) 5222 (generalised DOS of a graphite powder, figure only). Not
  asked for: Al-Qasir et al. 2021 has the same kind of data.
- DeSorbo and Nichols, J. Phys. Chem. Solids 6 (1958) 352 (Cp from 1 to
  20 K): would test the lowest phonons below 13 K. Not asked for: the
  candidates already differ at 13 to 20 K.
- Cp above 300 K: the measurements behind NIST-JANAF (McDonald 1965,
  Cezairliyan and Righini 1975, Cezairliyan and Miiller, Int. J.
  Thermophys. 6 (1985) 285) and the evaluation of Butland and Maddison,
  J. Nucl. Mater. 49 (1973) 45. Not asked for: above 500 K the candidates
  differ in Cv by under 1%, less than Cp - Cv and the spread of the
  graphites measured (Validation).
- Measured displacements away from 293 K: Metzger, J. Appl. Cryst. 19
  (1986) 200 (U33 of HOPG against temperature, X-ray, with a TDS
  correction) and Hsieh and Colella, Solid State Commun. 63 (1987) 47
  (U33 from 4.2 to 296 K): not asked for, they would test the
  displacements along c at low and high temperatures, which only the
  biased changes of Ludsteck test among the data held, but the choice rests on 293 K.

## Structure

Kept: Trucano and Chen 1975 (COD 9011577), neutron, the source of the
file. COD 9000046 (Fmmm setting) and 9008569 (P6_3mc) describe the same
structure with a 0.3% smaller cell (Bragg cross sections within 3 to
4.5%, `results/plots/structures.svg`) and are listed as compatible.
mp-48 (c = 7.80 Å) only matches in topology. The cell of Chen,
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
  raise U33. The X-ray U33 (0.0140) is 5% below the force model of
  Nicklow et al. at 293 K (0.0148, phonopy, dynamics only), which follows
  the measured phonons along c and the bending branch, so the static part
  is small. No TDS correction, which lowers
  U slightly. Chen and Trucano 1978 (Discussion, p. 981) note that the
  Hartree-Fock core scattering factors of the refinement led to high
  thermal parameters for diamond (Stewart 1973) and that graphite shows a
  small discrepancy in the same direction, so the X-ray values are more
  likely high than low. The neutron U33 (0.016 to 0.017) is higher, at an unstated
  temperature.
- Ludsteck: extruded Iso-AMT (nuclear) graphite, nearly isotropic.
- Nicklow et al.: pyrolytic graphite (turbostratic in the basal plane).
- DeSorbo and Tyler: polycrystalline Acheson graphite, small crystallites.
- Cross sections: see Validation.

## Dynamics

### Own calculation

`scripts/dft.py` (slow, about 10 hours on 4 cores), Quantum ESPRESSO 7.6
(pw.x, ph.x, q2r.x, ld1.x), phonopy for everything after the force
constants (`scripts/phonons.py`).

- Functional: LDA (Perdew-Zunger), chosen by the measured c, C33, C44 and
  interlayer modes among those that work in DFPT (below).
- Pseudopotential: PAW, made with ld1.x for LDA from the generation
  input of pslibrary 1.0.0 (Dal Corso, Comput. Mater. Sci. 95 (2014) 337,
  in `C.pbe-n-kjpaw_psl.1.0.0.UPF` of SSSP 1.3.0, Materials Cloud Archive
  2023.65), with only the functional changed: 2s and 2p channels with two
  projectors each, nonlinear core correction. `dft.py` downloads the
  archive into a temporary folder, checks the file by its sha256 and
  makes the pseudopotential in `build/`: nothing of it is kept here.
- Tests of the pseudopotential: ld1.x against the all-electron atom in
  four configurations (2s2 2p2, 2s1 2p3, 2s2 2p1, 2s1 2p2): total energy
  differences within 1e-4 Ry, eigenvalues within 2.3e-4 Ry. The same
  recipe for LDA and PBE on diamond: a = 3.5348 and 3.5720 Å against the
  all-electron 3.532 and 3.569 Å of Csonka et al., Phys. Rev. B 79 (2009)
  155107 (+0.08%). Bulk moduli from an equation of state (not in
  `dft.py`): 466 and 434 GPa against 467 and 434.
- Settings: 60 Ry for the wave functions, 480 Ry for the density,
  k-points 12x12x4 (Gamma included) with Marzari-Vanderbilt smearing 0.04
  Ry, conv_thr 1e-12, tr2_ph 1e-16. 24x24x6 k-points would take about 15
  hours, so the smearing was chosen to reproduce them (below).
- Cell: vc-relax from the measured cell, a = 2.4470, c = 6.6105 Å
  (measured at 293 K 2.461, 6.706: -0.6% and -1.4%, about -1% in c
  against the cell near 0 K). 24x24x6 k-points with 0.02 Ry give 6.6071.
- DFPT on a 12x12x2 q-grid (38 irreducible points, 10 hours), q2r.x
  with the acoustic sum rule (crystal), force constants read by phonopy
  (`output/dfpt_fc.tar.xz`), VDOS and per-axis VDOS
  (`output/vdos_dfpt.txt`) as for the other candidates.

Choice of functional (60 Ry, 12x12x4 k-points, 0.02 Ry, cell relaxed
with each, vdW-DF2-B86R modes at the cell relaxed at 80 Ry, modes in THz,
shear and compression of the layers):

| | a, c (Å) | Gamma shear, compression | A shear, compression |
|---|---|---|---|
| LDA, DFPT | 2.447, 6.588 | 1.15, 3.43 | 0.74, 2.56 |
| LDA, frozen phonons | | 1.16, 3.45 | |
| vdW-DF2-B86R, DFPT, density 480 / 640 / 800 Ry | 2.465, 6.614 (2.465, 6.642 at 80 Ry) | 1.18 / 1.64 / 1.82, 3.78 / 4.10 / 4.14 | 0.80 / 1.39 / 1.61, 2.69 / 3.13 / 3.19 |
| vdW-DF2-B86R, frozen phonons, 480 / 640 / 800 / 960 Ry | | 1.18 / 1.13 / 1.14 / 1.13, 3.79 / 3.91 / 3.88 / 3.88 | |
| rVV10, DFPT | 2.470, 6.682 | 0.23, 4.59 | imaginary (-0.80), 3.56 |
| measured | 2.461, 6.706 (293 K) | 1.35, 3.76 | 1.03, 2.64 |

The vdW functionals use pseudopotentials made with the same recipe for
their semilocal parts (ld1.x 'sla+pw+b86r' and 'sla+pw+rw86+pbc', tested
like the LDA one), with the nonlocal correlation added by pw.x and ph.x.
vdW-DF2-B86R gives the better c and compression modes, and its pw.x
forces (frozen phonons, layers displaced by 0.01 Å) converge with the
density cut-off. But its DFPT does not: ph.x drifts away from the frozen
phonons as the density grid gets finer, and the acoustic modes at Gamma
before the sum rule move from -0.9 to +1.4 THz. rVV10 is unstable in
DFPT. So neither can give force constants by DFPT here, and LDA is used.
vdW-DF2-B86R by finite displacements (phonopy and pw.x supercells) is the
obvious next step (`open.json`).

Convergence (LDA, at the cell relaxed with 12x12x4 k-points, THz):

| | Gamma shear, compression | A shear, compression |
|---|---|---|
| 60 / 80 / 100 Ry (12x12x4) | 1.146 / 1.151 / 1.154, 3.428 / 3.436 / 3.436 | 0.737 / 0.742 / 0.740, 2.557 / 2.558 / 2.558 |
| k 12x12x4 / 18x18x6 / 24x24x6 (0.02 Ry) | 1.146 / 1.328 / 1.337, 3.428 / 3.564 / 3.606 | 0.737 / 0.920 / 0.957, 2.557 / 2.570 / 2.563 |
| smearing 0.01 Ry (24x24x6) | 1.290, 3.559 | 0.891, 2.561 |
| 12x12x4, 0.04 / 0.05 Ry | 1.323 / 1.342, 3.604 / 3.664 | 0.927 / 0.950, 2.565 / 2.560 |
| 16x16x4, 0.03 Ry | 1.374, 3.647 | 0.973, 2.570 |

The cut-off is converged within 0.7%. The interlayer modes depend on
the k-points and the smearing (graphite is a semimetal): from 18x18x6 to
24x24x6 within 1.2% at Gamma and 4% at A, and 0.01 Ry smearing lowers
them by 1.3 to 7%. 12x12x4 with 0.04 Ry (used) is within 1.1% of
24x24x6 with 0.02 Ry at Gamma and 3.2% at A. So the shear modes are
known to about 5%, the compression modes to about 2%.

q-grid: the interpolated branches follow the measured ones within 6%
from xi = 0.12 in the basal plane and along c, but the bending branch is
too low below xi = 0.1 (Against the measurements). Against 6x6x2 (14
irreducible points), at 293 K:

| q-grid | bending branch below xi = 0.1 | U33 (phonopy, 67x67x21 / 95x95x31) | msd of the VDOS curve | Cv/Cp-1: 13-23 K, 24-56 K |
|---|---|---|---|---|
| 6x6x2 | 15 to 61% low | 0.029 / 0.030 Å² | 0.00827 Å² | -14 to +5%, +6 to +14% |
| 12x12x2 (used) | 11 to 37% low | 0.0201 / 0.0201 Å² | 0.00785 Å² | -16 to +3%, +5 to +14% |

(bending branch against Nicklow et al., U33 with modes from 0.01 THz,
msd of the curve of the data file by NCrystal.) The denser grid raises
the branch near Gamma and lowers U33 by a third, but does not fix the
branch: ph.x gives it 13% low already at the first grid point, xi = 1/12
(0.626 against about 0.72 THz measured), and the interpolation below it
falls further (0.26 THz at xi = 0.05, 6x6x2: 0.22, measured about 0.37).
The DFPT's own C44 (0.395) and its branch at xi = 0.2 would give 0.13,
0.36, 0.72 and 0.95 THz at xi = 0.02, 0.05, 1/12 and 0.1 (ω² = C44 q²/ρ
+ (A ξ²)²), close to the measured 0.115, 0.37, 0.72 and 0.968 THz. A
direct ph.x calculation (same settings) at (0.05,0,0) gives 0.715 THz,
above the ph.x value at xi = 1/12 (a branch that can not fall with q
there) and twice the measured one: ph.x is not reliable at such small q
(cause not found), so a denser q-grid would not be either. At
(0.25,0,0), a point of the 12x12x2 grid, ph.x gives 4.77 THz for the
lowest branch (6x6x2 interpolated: 4.80).

Against the measurements:

| | DFPT | Nicklow model | mp-48 | measured |
|---|---|---|---|---|
| a, c (Å) | 2.447, 6.610 | 2.45, 6.70 (fixed) | 2.460, 7.079 (CIF: 7.80) | 2.461, 6.706 (293 K) |
| C33, C44 (1e11 dyn/cm²) | 3.09, 0.395 | 3.69, 0.49 | 1.42, 0.15 | 3.65(10), 0.40(4) |
| C11, C66 | 108, 43 | 142, 45 | 110, 43 | 106(2), 44(2) |
| TO, LO along c at Gamma (THz) | 1.30, 3.51 | 1.40, 3.82 | 0.87, 2.28 | 1.35 (corrected), 3.76 |
| TA/TO, LA/LO at A (THz) | 0.91, 2.50 | 0.99, 2.71 | 0.57, 1.60 | 1.03 (uncorrected), 2.64 |
| first VDOS peak (meV) | 14.5 | 16.0 | 9.5 | 15.3 (Al-Qasir et al., INS) |

Measured elastic constants: Seldin by sound velocity, in Table III of
Nicklow et al. Measured modes: Fig. 6 of Nicklow et al. (digitised). The
DFPT gives C44 within 1%, the shear modes 4% low at Gamma and 12% low
at A, the
compression modes 5 to 7% low and C33 15% low. In-plane it follows C11,
C66 and the measured in-plane branches. The bending branch (TA_perp, in
the basal plane, polarised along c) is within 6% of the measured one from
xi = 0.12 to 0.43, but too low near Gamma: by 37% at xi = 0.02, 32% at
0.04, 23% at 0.06, 13% at 0.08 and 11% at 0.10. There its slope is set
by C44, which the DFPT gets right, but the branch is 13% low at the first
point of the 12x12 in-plane q-grid (xi = 1/12) and the interpolation
below it does not follow C44 (Own calculation). This raises U33
(below). The force model of Nicklow et al. follows the bending branch,
but its in-plane optical modes (not measured by them) are much stiffer
than all calculations (`results/plots/vdos.svg`).

### Candidates

All with the `uij` shape of the file. Cv against DeSorbo and Tyler (γT
removed, all points), msd against the X-ray Ueq at 293 K (0.00677 Å²):

| | msd 293 K | Cv/Cp-1: 13-23 K | 24-56 K | 60-94 K | 100-300 K | 300 K |
|---|---|---|---|---|---|---|
| ENDF/B-VIII.0 (`results/`) | 0.00587 | -42 to -28% | -25 to -7% | -6 to -3% | -4 to +3% | +0.8% |
| DFPT (proposed) | 0.00785 | -16 to +4% | +5 to +14% | +2 to +11% | -1 to +6% | -0.2% |
| Nicklow model | 0.00661 | -26 to -7% | -3 to +7% | -1 to +8% | -15 to +1% | -13.7% |
| mp-48 | 0.00985 | +40 to +69% | +26 to +70% | +9 to +28% | +1 to +11% | +1.4% |

The points of DeSorbo and Tyler scatter by about 2% from point to
point above 60 K (e.g. ENDF/B-VIII.0 +2.6% at 184 K, +0.3% at 190 K),
more than their stated 0.1%. Picard et al. measured 1.5% more at 292 to
298 K on a purer graphite: the spread between graphites.

Entropy against DeSorbo and Tyler (Table II, ±0.005 cal/(K mol) at 298
K, 0.4%), S/S-1 at 50, 100, 200 and 298 K:

| | 50 K | 100 K | 200 K | 298 K |
|---|---|---|---|---|
| ENDF/B-VIII.0 | -23.3% | -9.8% | -3.2% | -1.2% |
| DFPT | +3.1% | +4.6% | +2.2% | +1.4% |
| Nicklow model | -4.9% | +0.3% | -5.5% | -9.2% |
| mp-48 | +44.0% | +24.1% | +10.6% | +6.8% |
| measured VDOS (Al-Qasir et al.) | +20.3% | +14.4% | +7.0% | +4.7% |

Above 300 K (Cv against NIST-JANAF Cp, which includes Cp - Cv, about
0.5% at 300 K and 1 to 2% at 2000 K): DFPT -1.8% at 500 K, -2.8% at
1000 K, -5.1% at 2000 K. ENDF/B-VIII.0 and mp-48 within 1% of it from 500
K, the Nicklow model 9.6% and 5.2% below NIST-JANAF at 500 and 1000 K. The measured Cp of
nuclear graphites (Pavlov et al., IM1-24, 1647 to 2488 K, and Razouk et
al., IG210, 1273 to 2873 K) lie 3 to 11% below NIST-JANAF up to 2200 K,
and Razouk et al. 2.7% above it at 2873 K. So above 500 K the calorimetry
can not tell the candidates apart: harmonic Cv can be compared with it
only below about 500 K, where Cp - Cv (under 1%) is smaller than the
differences between candidates.

Total cross sections (all candidates with the same structure and `uij`
shape):

- Below the Bragg cut-off (Palevsky, polycrystalline, 300 to 1020 K), the
  inelastic cross section: measured - calculated at 300 K is 0.24 (mp-48)
  to 0.31 b (Nicklow), mostly small angle scattering of the sample. Its
  rise from 300 K to 478, 720 and 1020 K is followed within 0.20, 0.10,
  -0.01 b by the DFPT, 0.21, 0.13, 0.03 b by ENDF/B-VIII.0, 0.17, 0.04,
  -0.12 b by mp-48, and only 0.26, 0.22, 0.18 b by the Nicklow model (too
  stiff).
- Above the cut-off, polycrystalline samples at room temperature (Neill,
  Harvey 1982): the candidates differ by under 1.3% (the DFPT within 0.4%
  of ENDF/B-VIII.0 and the Nicklow model at 2 to 10 meV).
- Pyrolytic samples with c along the beam (Harvey 1977, Egelstaff, with
  `bragg=0`): all candidates far below (5 to 95%), as these samples
  scatter more than an ideal crystal (Validation).

Per site and axis at 293 K (phonopy, on the 67x67x21 mesh of the VDOS
curves, `sites` of `output/phonons.json`): DFPT U11 0.0027, U33 0.0201,
Nicklow 0.0024, 0.0148, mp-48 0.0038, 0.0227, measured 0.0030 to 0.0033,
0.0140 (X-ray) and U33 0.016 to 0.017 (neutron). The DFPT U33 is 44%
above the X-ray value and 18 to 26% above the neutron ones. Of it, 56%
comes from wave vectors with an in-plane part below xi = 0.1 (Nicklow
model 44%) and 26% from modes below 1 meV (Nicklow 10%): these give 90%
and 70% of its excess over the Nicklow model, so it is the bending
branch near Gamma. Had that branch the measured energies, U33 would be
about 0.015 Å² (an estimate: the Nicklow model below xi = 0.1, the DFPT
above). The DFPT U33/U11 is 2.9 at 20 K, 7.5 at 293 K and 9.7 at 1000 K
(file: 4.5). The rise of U33 from 300 to 1150 K
measured by Ludsteck, 0.022 (0.017 to 0.028) Å², is below all phonopy
values per axis: Nicklow 0.039, mp-48 0.062, DFPT 0.055. U11 rises by
0.0054 (0.0039 to 0.0066), phonopy DFPT 0.0049, Nicklow 0.0041.

What the data files give (NCrystal, the shape of the file, Ueq =
(2 U11 + U33)/3 from Ludsteck's U11 and U33, range from his error
bounds), the rise of Ueq from 300 K in Å²:

| | 1150 K | 1750 K | 2150 K | dU11 to 1150 K |
|---|---|---|---|---|
| measured (Ludsteck) | 0.0110 (0.0081 to 0.0137) | 0.0190 (0.0158 to 0.0228) | 0.0292 (0.0239 to 0.0347) | 0.0054 (0.0039 to 0.0066) |
| ENDF/B-VIII.0 | 0.0138 | 0.0239 | 0.0307 | 0.0062 |
| DFPT (proposed) | 0.0196 | 0.0338 | 0.0432 | 0.0088 |
| Nicklow model | 0.0161 | 0.0278 | 0.0356 | 0.0073 |
| mp-48 | 0.0254 | 0.0437 | 0.0559 | 0.0114 |

ENDF/B-VIII.0 is at or just above the upper ends (+1% and +5% at 1150
and 1750 K, within at 2150 K), the DFPT 43%, 48% and 24% above them, the
Nicklow model 18%, 22% and 3% above. Ludsteck interpolated the background
under each reflection from its wings (his Fig. 5), so the thermal
diffuse scattering peaked at the reflections remains (TDS only partly
removed), which lowers the measured rise by an unknown amount. For the
DFPT file to agree at 1150 K, the measured rise (0.0110) would have to be
44% too low (its upper end 30%).

Convergence of these numbers (`sites` and `msd_axes` of
`output/phonons.json`, 67x67x21 mesh, modes from 0.01 THz): on 95x95x31
U33 of the DFPT is the same (0.0201) and U11 3% lower (0.0026), as U11
converges slowly with the in-plane mesh, probably as shear waves along c
are 10 to 16 times slower than in-plane sound. U33/U11 of the Nicklow
model is 6.5 at 300 K and 8.7 at 1000 K on 95x95x31 (6.3 and 8.2 on
67x67x21). The msd of the VDOS curve of the data file (0.00785 Å²,
NCrystal) is 8% below the phonopy Ueq of the same force constants
(0.0085): modes below 0.5 meV carry 20% of the latter, and NCrystal
extends the curve below its first point (0.5 meV) as E², which these
bending modes do not follow.

- Low temperatures (filters at 77 K, cold sources): the DFPT is closest
  below 23 K, the Nicklow model at 24 to 100 K. The DFPT is above Cp at
  21 to 94 K, by 5 to 14% at 24 to 70 K: its compression modes are 5 to
  7% low (first VDOS peak 14.5 against 15.3 meV measured), and its
  bending branch near Gamma is too low. ENDF/B-VIII.0 has that peak at 20 meV, far too stiff.
- Room temperature (crystals, Bragg scattering): msd at 293 K DFPT +16%,
  Nicklow -2%, ENDF/B-VIII.0 -13%. With the shape of the file, U33 is
  0.0162 (DFPT), 0.0137 (Nicklow) and 0.0121 Å² (ENDF/B-VIII.0) against
  0.0140 measured: the intensities of the 002, 004, 006 and 008
  reflections are 1, 3, 7 and 12% low with the DFPT, 1, 3, 6 and 11% high
  with ENDF/B-VIII.0, and within 2% with the Nicklow model. Cv at 200 to
  300 K: DFPT -0.7 to +1.6%, ENDF/B-VIII.0 -0.2 to +2.1%, Nicklow 12 to
  15% low. S at 298 K: +1.4%, -1.2% and -9.2%.
- High temperatures (reactor): Cv of the DFPT, ENDF/B-VIII.0 and mp-48
  within 1% at 500 to 2000 K, and the inelastic cross section below the
  cut-off of the DFPT and ENDF/B-VIII.0 follows Palevsky up to 1020 K.
  The rise of the msd from 300 K (Ludsteck, up to 2150 K) is at the upper
  end of the measured one with ENDF/B-VIII.0 and 24 to 48% above it with
  the DFPT.
- Low energies: all VDOS rise slower than E² below 5 meV (bending
  modes), as the T² law of Cp at 13 to 54 K implies. The curves start at
  0.5 meV (DFPT, Nicklow, mp-48) and 1 meV (ENDF/B-VIII.0).

Choice: none agrees within the uncertainties. The DFPT is proposed as the
least bad. The cross sections weigh most, and there it is as good as any:
above the Bragg cut-off all candidates agree within 1.3%, and below it the
DFPT and ENDF/B-VIII.0 follow the rise with temperature (Palevsky), the
Nicklow model does not. In the Bragg intensities of 00l (through the
msd) the DFPT (+16% msd, 1 to 12% low) and ENDF/B-VIII.0 (-13%, 1 to 11%
high) err by about as much in opposite directions, and the Nicklow model
is best. But the X-ray Ueq is more likely high than low (core scattering
factors, Structure), which favours the lower msd, and the DFPT physics
is further off than its file: its phonopy Ueq (0.0085 Å²) is 26% above
the X-ray value, the file 16% only because NCrystal extends the curve
below 0.5 meV as E². The DFPT is closest in Cv below 23 K, with
ENDF/B-VIII.0 at 100 to 300 K and in the entropy above 100 K, and it
equals ENDF/B-VIII.0 in Cv at high temperatures. Against it: U33 44%
high (its bending branch near Gamma), Cv above Cp at 21 to 94 K (up to
14%), and a rise of the msd from 300 K to 1150 to 2150 K 24 to 48% above
the upper ends of Ludsteck's, where ENDF/B-VIII.0 is at or just above
them (Ludsteck's TDS correction is partial, but the DFPT would need his
rise 44% too low at 1150 K). ENDF/B-VIII.0 is 7 to 42% low in Cv below
60 K. So both the DFPT and ENDF/B-VIII.0 are shown wrong, and the DFPT
is not clearly less wrong for neutron use at high temperatures, the
range of reactor graphite. docs/process.md keeps the curves of the file
unless shown wrong or clearly worse: which way this goes is for the
maintainer (`open.json`). The Nicklow model is best in msd and at 24 to 100 K,
but its in-plane modes are far too stiff (Cv 12 to 15% low at 200 to
300 K, inelastic cross section rising too slowly with temperature).

The 12x12x2 q-grid does not fix the bending branch near Gamma.
Compared with 6x6x2 it raises the branch below xi = 0.1 (11 to 37% low
instead of 15 to 61%) and lowers the msd of the file (16% instead of 22%
above Ueq) and the phonopy U33 (by a third), but ph.x is already 13% low
at xi = 1/12 and the interpolation below it does not follow C44 (Own
calculation). A denser grid would need ph.x at
smaller q, where it is not reliable. What remains: a splice (Nicklow
model below about 20 meV, DFPT above), which would combine the measured
low-energy modes with the calculated in-plane ones (a last resort, not
made), or vdW-DF2-B86R by finite displacements (`open.json`). One file
serves both uses: the candidates do not differ in Cv above 500 K, and
the one `uij` shape is the limit for reactors (Open issues).

Plots: `results/plots/vdos.svg`, `results/plots/heatcapacity.svg`, `results/plots/entropy.svg`,
`results/plots/msd.svg`, `results/plots/dispersion.svg`,
`results/plots/xs.svg`, `results/plots/structures.svg`.

## Validation

`results/datalib/validation/C_sg194_pyrolytic_graphite.toml`, for
`output/C_sg194_pyrolytic_graphite.ncmat` (DFPT) as final, with the
Nicklow model and mp-48 as extra `[[datafile]]` (on request). The
ENDF/B-VIII.0 curve is the existing stdlib file, shown in the builds for
the review. Against the plots of ncrystal-datalib for the file of NCrystal
4.4.6:

- Plot 1 (polycrystalline, `xmin` 1e-7): kept 14181002, 13733003 (on
  request), 23721003, 23721004 and 005 (on request), 11361002 (on
  request). Added 11359002
  (Walton, from plot 3, which applied temperatures to it although
  EXFOR gives none). 21016002 (pyrolytic) moved to the pyrolytic plot.
- Plot 2 (13761003, pyrolytic): with `bragg=0`, plus 21149003 and
  21016002 on request.
- Plot 3 (temperatures): only Palevsky (11782002), the one set with
  temperatures, with 300 and 1020 K shown and 478 and 720 K on request.
  21149003 has no temperature in EXFOR and moved to the pyrolytic plot.
- Left out: 13761002 (the same sample 3° off normal),
  21149002 (beam along the basal planes, texture of the sample not
  stated), 21016004 (electro-graphite foil, up to
  4000 b), 20311002 (glassy carbon with H), 23721002 (two cross sections
  in one table), and Bowman 2008 (14232002, 003: granular samples, 10 b
  of small angle scattering).
- Heat capacity to 300 K: DeSorbo and Tyler (all points, γ of Nicklow et
  al.) and Picard et al. (292 to 298 K, 1.5% higher, a purer graphite),
  with the Cv of the measured VDOS of Al-Qasir et al. on request.
- Heat capacity, 300 to 3000 K (new plot): Pavlov et al. (IM1-24) and
  Razouk et al. (IG210), with NIST-JANAF as calculated (an evaluation).
  How far Cv can be compared: Cp - Cv is about 0.5% at 300 K and 1 to 2%
  at 2000 K (from the thermal expansion and bulk modulus), while the
  candidates differ in Cv by under 1% above 500 K, and the measured
  graphites lie 3 to 11% below NIST-JANAF at 1300 to 2200 K (Razouk +2.7%
  at 2900 K). So above about 500 K the plot tells nothing between the
  candidates. It shows the expected order: harmonic Cv (DFPT, ENDF/B-VIII.0,
  mp-48) below Cp (NIST-JANAF) by 0.8 to 1.8% at 500 K, 2.4 to 2.8% at
  1000 K, 4.9 to 5.1% at 2000 K and 8% at 3000 K, more than Cp - Cv alone, the rest being anharmonic and other
  terms (vacancies near 3000 K).
- Entropy (new): DeSorbo and Tyler, Table II, from 50 K (below, the part
  extrapolated under 13 K is over 6%), and NIST-JANAF from 350 to 3000 K
  as calculated (its S(298 K) rests on DeSorbo and Tyler). Plots in
  `results/plots/entropy.svg`.
- msd: the X-ray Ueq at 293 K, and on request Ludsteck's rise from 300 K
  added to it at 1150, 1750 and 2150 K (likely too low: TDS only partly
  removed).
- vdos: the measured VDOS of PGA (Al-Qasir et al. 2021, digitised).
- dispersion: the measured phonons of Nicklow et al. (digitised), with
  labels of the branches, the DFPT branches tied to the data file, the
  Nicklow model and mp-48 tied to their data files on request. At Gamma
  (zone-centre energies): the corrected TO along c of Nicklow et al. (1.35
  THz, neutron) and E2g and B2g of Mohr et al. (IXS). Sound velocities
  (LA, TA along Gamma-A, Gamma-M and Gamma-K) from the elastic constants of
  Seldin in Table III of Nicklow et al., with a density of 2.26 g/cm³.
- uij (U11 and U33 of both sites, 5 to 500 K): the X-ray refinement with
  extinction corrections (Chen and Trucano 1978, Table 1), on request U33
  of the P6_3/mmc neutron refinement of Trucano and Chen (U11 was fixed,
  temperature not stated: shown at 293 K, as its Debye temperatures 490
  and 470 K give 290 to 295 K in the Debye model), and on request U11 and
  U33 of the DFPT phonons (phonopy, `msd_axes` of `output/phonons.json`,
  U11 0.0027, U33 0.0201 at 293 K), as calculated.
  NCrystal scales the shape of the file to the msd, so at 293 K the DFPT
  file gives U11 0.0035 and 0.0038, U33 0.0165 and 0.0160 Å² (14 to 18%
  above the X-ray values), the Nicklow model 0.0030, 0.0032,
  0.0139, 0.0135 and mp-48 0.0044, 0.0047, 0.0207, 0.0201 (ENDF/B-VIII.0:
  0.0026, 0.0028, 0.0123, 0.0120). Left out: the Ludsteck and Young and
  Koppel rows of Table 1 of Chen and Trucano (from Debye temperatures and
  a model), and Ludsteck's rise above 300 K (in the msd plot), so that the
  range stays where the 293 K values can be read. `max_shown` 8 (four
  curves, four measured values).
- The DFPT branches are literature data citing the section Own
  calculation of this README by its URL, with terms Apache-2.0, as there
  is no publication.

`results/plots/msd.svg` also has the per-axis displacements of the force
models up to 2200 K. All other plots show at most 6 curves and series by
default, so no other `max_shown` is set.

Checked with `ncdatalibtool check` (biome after `npm ci` in `web/`) and
`ncdatalibtool sitedata` on a clone of ncrystal-datalib with these files
copied in.

## Open issues

- No candidate agrees with the measurements within their uncertainties
  (Dynamics).
- One `uij` shape for all temperatures: U33/U11 is 2.8 at 20 K, 6.3 at
  300 K and 8.2 at 1000 K with the Nicklow model (2.9, 7.5 and 9.7 in the
  DFPT, whose U33 is too high), so at the same msd U33 is 20% too high at
  20 K and 13% too low at 1000 K. Per-axis VDOS in NCrystal would fix it
  (curves ready in `output/`).
- The DFPT bending branch near Gamma (U33 44% too high at 293 K), which
  the 12x12x2 q-grid does not fix: a splice with the Nicklow model below
  about 20 meV, or vdW-DF2-B86R by finite displacements (`open.json`).
- The VDOS curves start at 0.5 meV, below which the DFPT has 20% of its
  phonopy msd at 293 K, extended by NCrystal as E² (Dynamics).
- NCrystal's incoherent approximation and the pores of real samples: the
  cross section below the Bragg cut-off is 0.1 to 0.6 b above all
  candidates at 300 to 1020 K (Palevsky).
- Questions for the maintainer: `open.json`.
