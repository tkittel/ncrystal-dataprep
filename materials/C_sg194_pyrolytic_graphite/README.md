# C_sg194_pyrolytic_graphite

## Summary

- Data file (`results/`): anisotropic `uij` added to both sites, with the
  shape of the X-ray refinement at 300 K quoted by Chen and Trucano (Acta
  Cryst. A34 (1978) 979, doi:10.1107/S0567739478002004): U11 0.0030 and
  0.0033, U33 0.0140 Å². Structure, cell and VDOS unchanged. Header
  rewritten: name, uses (oriented crystals and polycrystalline reactor
  graphite), compatible COD and Materials Project entries, references, and
  the measured deficits of the VDOS. The `lcaxis` comment is kept.
- Proposed, not in the data file: a hybrid VDOS (force model of Nicklow et
  al. 1972 below 20 meV, ENDF/B-VIII.0 above 40 meV) which fixes the msd at
  300 K and the heat capacity below 45 K, but overshoots Cp at 50 to 300 K
  by 1 to 8%. A decision for the maintainer (`open.json`).
- One file serves both uses: nothing found needs a second file now. The
  one limit is the single `uij` shape (see Open issues).
- VDOS per axis (c and basal plane) of the force model and of mp-48 are in
  `output/vdos_nicklow.txt` and `output/vdos_mp.txt`, for NCrystal once it
  takes per-axis VDOS.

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
  - "Sites strongly anisotropic": yes, U33/U11 = 4.2 to 4.7 at 300 K.
  - "msd at 293 K 21-24% below Ueq of COD 9011577": the numbers are right
    (0.00587 against 0.0076 Å²), but COD's U11 is not a measurement:
    Trucano and Chen fixed it at 0.0031 Å² (from Ludsteck 1972). Against the
    X-ray Ueq at 300 K (0.00677 Å²), the file is 13% low.
  - "Cross section below the Bragg cut-off far below measurements": yes,
    and true for all candidates. At room temperature polycrystalline
    samples range from 0.55 b (Palevsky) to 10 b (granular samples), from
    small angle scattering, so this tests the samples more than the VDOS.
    The rise from 300 to 1020 K (Palevsky) is reproduced by all
    candidates, with a constant excess of 0.3 to 0.5 b.
  - "Header incomplete": yes, rewritten.

## Sources

Read for this material:

- Trucano and Chen, Nature 258 (1975) 136, doi:10.1038/258136a0 (all):
  neutron, natural single crystal, temperature not stated, extinction
  neglected, U11 fixed at 0.0031 Å², U33 0.016(2) and 0.017(2) Å²
  (Table 2, four refinements). Structure source of the file.
- Chen and Trucano, Acta Cryst. A34 (1978) 979,
  doi:10.1107/S0567739478002004 (all): Table 1 gives U11 and U33 at 300 K
  of the X-ray charge density refinement of Chen, Trucano and Stewart
  (Acta Cryst. A33 (1977) 823, small natural crystals, with and without
  extinction corrections, U33 changes by 2%), and the values from
  Ludsteck and from a phonon spectrum (Young and Koppel). Source of the
  `uij` shape.
- Ludsteck, Acta Cryst. A28 (1972) 59, doi:10.1107/S0567739472000130
  (all, German): neutron powder diffraction on extruded Iso-AMT graphite,
  25 to 1850 °C. Only changes of the msd between temperatures, as
  effective Debye temperatures (Table 1). Thermal diffuse scattering not
  corrected, 002 and 004 disagree above 1750 K.
- Nicklow, Wakabayashi and Smith, Phys. Rev. B 5 (1972) 4951,
  doi:10.1103/PhysRevB.5.4951 (text, Figs. 1 to 10, Tables I to III,
  appendix skimmed): phonons of pyrolytic graphite (mosaic 0.4°) measured
  along [001] and [100] (Fig. 6 only, no table), the fourth-neighbour
  axially symmetric force model fitted to them (Table II), elastic
  constants of the model and measured by sound velocity (Table III), TO
  along c at Gamma about 1.35 THz (text), electronic γ 0.6e-5
  cal/(K² mol).
- DeSorbo and Tyler, J. Chem. Phys. 21 (1953) 1660,
  doi:10.1063/1.1698640 (all): Cp of polycrystalline Acheson graphite
  (grade CS, crystallites about 230 Å along c) from 13 to 301 K, all points
  (Table I). Accuracy 2 to 3% below about 30 K, 0.1% above. Cp ∝ T² from 13
  to 54 K.
- Hawari and Gillete, Nucl. Data Sheets 118 (2014) 176,
  doi:10.1016/j.nds.2014.04.030 (all): molecular dynamics of porous
  reactor graphite (the 10P and 30P evaluations of ENDF/B-VIII.0). It does
  not describe the crystalline graphite VDOS of the file.

Tables in `input/` (via `scripts/fetch.py`, terms publication-values):
Table I of DeSorbo and Tyler, Table 1 of Ludsteck, Table 1 of Chen and
Trucano, Table 2 of Trucano and Chen, Tables II and III of Nicklow et al.
Also COD 9011577, 9000046, 9008569, 1200017, mp-48 (CIF and pheasy force
constants), NIST-JANAF C-002, and 11 EXFOR subentries. phonondb has no
graphite (P6_3/mmc) entry (only mp-990448, P6/mmm).

Not checked:

- How the ENDF/B-VIII.0 crystalline graphite VDOS was calculated (its c,
  its treatment of the interlayer binding): the data file is kept anyway.
- Measured VDOS or generalised DOS of graphite (inelastic neutron
  scattering) and the double differential data of Whittemore (EXFOR
  14216002 to 006): none is in the validation.
- Cp above 300 K (only NIST-JANAF, an evaluation): above 500 K the
  file, the hybrid and mp-48 agree within 0.2% in Cv, so no decision
  depends on it.
- Cp below 13 K (DeSorbo and Nichols 1958): the candidates already
  differ by 20 to 40% at 13 to 20 K.

## Structure

Kept: Trucano and Chen 1975 (COD 9011577), neutron, the source of the
file. COD 9000046 (Fmmm setting) and 9008569 (P6_3mc) describe the same
structure with a 0.3% smaller cell (Bragg cross sections within 3 to
4.5%, `plots/structures.svg`) and are listed as compatible. mp-48
(PBE, c = 7.80 Å) only matches in topology.

`uij`: the site symmetry of 2b and 2c (-6m2) gives U22 = U11,
U12 = U11/2, U13 = U23 = 0 (checked with `review.symmetrised_uij`, and the
structure factors of the file against an independent sum: 1e-14). The
shape is from the X-ray refinement with extinction corrections (Chen and
Trucano 1978, Table 1), the only one with a measured U11. Anisotropy 1.7
(threshold 0.05). NCrystal scales both sites to the msd of C.

Disorder of the samples:

- Trucano and Chen 1975 and Chen, Trucano and Stewart 1977: natural
  crystals (stacking faults possible). Static disorder along c would
  raise U33. The X-ray U33 (0.0140) is within 3% of the force model of
  Nicklow et al. at 300 K (0.0144, dynamics only), so the static part
  is small (below about 0.001 Å²). The neutron U33 (0.016 to 0.017) is
  higher, at an unstated temperature.
- Ludsteck: extruded Iso-AMT (nuclear) graphite, nearly isotropic.
- Nicklow et al.: pyrolytic graphite (turbostratic in the basal plane).
- DeSorbo and Tyler: polycrystalline Acheson graphite, small crystallites.
- Cross sections: see Validation.

## Dynamics

Candidates (all with the `uij` shape of the file, in `output/`):

| | msd 293 K | Cv/Cp-1 at 20 K, 42 K, 60 K, 100 K, 300 K | c (Å) |
|---|---|---|---|
| file (ENDF/B-VIII.0) | 0.00587 | -33%, -17%, -4.4%, -3.7%, +0.8% | ? |
| hybrid (proposed) | 0.00679 | -14%, +1%, +8%, +1.3%, +1.4% | |
| Nicklow model | 0.00661 | -14%, +1%, +7.5%, -2.5%, -13.7% | 6.70 |
| mp-48 (pheasy) | 0.00985 | +59%, +37%, +28%, +7.1%, +1.4% | 7.08 |
| measured | 0.00677 (X-ray Ueq) | DeSorbo and Tyler, γT removed | 6.71 |

- Per axis at 293 K (phonopy): Nicklow model U11 0.0026, U33 0.0144,
  mp-48 U11 0.0044, U33 0.0221, measured (X-ray, 300 K) U11 0.0030 to
  0.0033, U33 0.0140. The file has no per-axis VDOS.
- Interlayer binding: mp-48 (PBE, no van der Waals) has c 5.5% long in its
  phonon cell (16% in its relaxed structure), so its interlayer modes are
  40% soft (at Gamma along c: TO 0.9 THz against 1.35 measured, LO 2.3
  THz against 3.8 in the model) and
  its Cv is 40 to 65% high at 15 to 30 K. The Nicklow model matches the
  measured TO along c at Gamma (1.40 against 1.35 THz) and the measured
  sound velocities (C33, C44, C11, C66), but its out-of-plane optical
  mode at Gamma is at 41.7 THz (infrared about 26 THz, mp-48 26 THz), so
  its in-plane part is too stiff (Cv 13% low at 300 K).
- High temperatures (reactor): Ludsteck's rise of U33 from 300 to 1150 K
  is 0.022 (0.017 to 0.028) Å², against 0.029 (file), 0.035 (hybrid) and
  0.034 (Nicklow model with the file shape). U11 rises as in the model
  (0.0054 measured, 0.0049 model). Ludsteck did not correct thermal
  diffuse scattering, which lowers the measured rise, so this is weak
  evidence for the file. Cv above 500 K is the same within 0.2% for the
  file, the hybrid and mp-48 (2.4% below NIST-JANAF Cp at 1000 K, which
  includes Cp - Cv).
- Low energies: all VDOS rise slower than E² below 5 meV (about E^1.4,
  bending modes), as the T² law of Cp at 13 to 54 K implies. The file
  grid starts at 1 meV, the hybrid at 0.5 meV. What NCrystal adds below
  as E² holds 8% (file) and 6% (hybrid) of the msd at 293 K. For the
  Nicklow model, whose curve also starts at 0.5 meV, the msd of its data
  file (0.00661 Å²) equals that of phonopy on the full mesh (0.0066), so
  E² is good enough there.
- No own DFT: a van der Waals calculation would be the natural next
  candidate (`open.json`).

Choice: the data file keeps the ENDF/B-VIII.0 curve. The hybrid is
proposed (`output/C_sg194_pyrolytic_graphite_hybrid.ncmat`): it gives the
measured msd at 300 K (0.00679 against 0.00677 Å²), which sets the
intensities of the 00l reflections of monochromators, and Cv within 4% at
24 to 45 K. Against it: Cv 8% above Cp at 50 to 60 K and 1.3 to 1.7% above
at 100 to 300 K (the file is 0.4 to 0.8% above at 200 to 300 K), and the
larger rise of U33 above.

Plots: `plots/vdos.svg`, `plots/heatcapacity.svg`, `plots/msd.svg`,
`plots/dispersion.svg`, `plots/xs.svg`.

## Validation

`results/datalib/validation/C_sg194_pyrolytic_graphite.toml`, for the
data file of `results/` as final, with the hybrid (shown), the Nicklow
model and mp-48 (on request) as `[[datafile]]`. From the existing plots:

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
  Nicklow et al.), msd (X-ray Ueq at 300 K, Chen and Trucano 1978),
  dispersion (Nicklow model and mp-48 branches, measured sound velocities
  near Gamma), vdos (no measured data).

Per-axis displacements cannot be shown on the website (msd plots are per
element): the msd plot comment points here, `plots/msd.svg` has them.

Check: `ncdatalibtool check -n biome` passes on a clone with these files,
once the temporary limits for this material are removed from
`_temporary_max_shown` in `devel/pypath/ncdatalib/cli.py`.

## Open issues

- One `uij` shape for all temperatures: U33/U11 is 2.8 at 20 K, 5.5 at
  300 K and 7.0 at 1000 K in the force model, so at the same msd U33 is
  21% too high at 20 K and 10% too low at 1000 K. Per-axis VDOS in
  NCrystal would fix it (curves ready in `output/`).
- NCrystal's incoherent approximation and the pores of real samples: the
  cross section below the Bragg cut-off is 0.3 to 0.5 b above all
  candidates at 300 to 1020 K (Palevsky).
- The measured phonons of Nicklow et al. are only in a figure.
- Questions for the maintainer: `open.json`.
