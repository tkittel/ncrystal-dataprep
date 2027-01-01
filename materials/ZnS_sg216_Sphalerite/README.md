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
  5.6%, uncertainty 0.6%) and 5.7% at 20 K (17.5%, uncertainty 1.2%), and
  their entropy at 300 K is 0.2% low (1.2% high, uncertainty 0.7%).
  `results/` keeps the curves of NCrystal 4.4.6 until then.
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
with phonopy, `scripts/phonons.py`, no imaginary modes, proposed) and the
total DOS of the Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, NCrystal 4.4.6 | phonondb curve | phonopy | mean energy, NCrystal 4.4.6 | phonondb |
| --- | --- | --- | --- | --- | --- |
| Zn | 0.01153 | 0.01056 | 0.01031 Aa^2 | 18.60 | 18.84 meV |
| S | 0.00887 | 0.00821 | 0.00798 Aa^2 | 34.09 | 34.46 meV |

The phonopy column uses a 27^3 mesh and is 2 to 2.5% low: converged
(meshes to 81^3, extrapolated) it is 0.01052 (Zn) and 0.00818 (S) Aa^2, so
the curves of NCrystal 4.4.6 are 9.7% and 8.5% above. They are about 1%
softer overall, but much softer at low energies: their grid starts at 6.75
meV, with E^2 below, and they move TA weight from 12 to 8-10 meV.

### Heat capacity and entropy

The measured Cp of Gurevich et al. 2016 against the harmonic Cv of both
curves, Cv/Cp-1 with the uncertainty of the measurement, and the entropy
against the smoothed entropy of the same publication (per mol of atoms):

![Gurevich et al. 2016](results/plots/gurevich.svg)

| T [K] | Cv/Cp-1, phonondb | NCrystal 4.4.6 | uncertainty | S/S-1, phonondb | NCrystal 4.4.6 | uncertainty |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | +5.7% | +17.5% | 1.2% | -0.8% | +15.7% | 4.1% |
| 30 | +4.1% | +11.0% | 1.0% | +3.4% | +14.2% | 3.8% |
| 50 | +2.3% | +5.6% | 0.6% | +3.1% | +9.5% | 1.3% |
| 75 | +1.3% | +3.1% | 0.4% | +2.4% | +6.8% | 0.8% |
| 100 | +0.4% | +1.5% | 0.9% | +1.8% | +5.2% | 1.8% |
| 150 | -0.7% | -0.1% | 0.7% | +1.0% | +3.4% | 1.1% |
| 200 | -1.3% | -1.0% | 0.6% | +0.5% | +2.4% | 0.9% |
| 300 | -2.4% | -2.2% | 0.5% | -0.2% | +1.2% | 0.7% |

Against the smoothed values (data sets 2 and 3). The mean over the measured
points: phonondb +4.4% from 19 to 30 K, +2.5% from 30 to 60 K, +0.5% from 60
to 90 K, NCrystal 4.4.6 +14.0%, +6.4%, +2.4% (mean uncertainties 2.5%, 1.2%,
0.7%). The three lowest measured points (13.23, 16.01 and 17.97 K) are left
out: they are 48, 27 and 10% below the smoothed values of the same
publication, which do not follow them.

No Cp - Cv correction is applied: Cp - Cv = T V beta^2 K (expansion of
Touloukian et al. 1977, bulk modulus 76.9 GPa quoted by Cardona et al.
2010) is 0.02% of Cp at 100K, 0.1% at 150K and 0.5% at 300K, where both
Cv are still 1.7 to 1.9% below Cp - (Cp - Cv). Cardona et al. 2010 see the
thermal expansion term between their measured Cp and calculated Cv only
above about 600 K. From about 150 K both Cv are below the measured Cp by
more than they differ, as expected from thermal expansion and
anharmonicity, and tell the curves apart no longer.

Both curves are too soft at low energies, the curves of NCrystal 4.4.6 three
times as much. The remaining excess of phonondb (2 to 6% from 20 to 60 K)
may come from its PBEsol cell (a=5.3551 Aa, 1% below the measured one): the
TA modes of ZnS soften under compression (mode Grueneisen parameters -1.2
at X and -1.5 at L, Cardona et al. 2010), by 3 to 4% for this volume.

At higher temperatures, against Robie and Hemingway (lower panel: the change
of all phonon energies which would match the measured entropy, positive when
the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

At 298.15K the entropy of NCrystal 4.4.6 is 29.70 J/(K mol atoms), of
phonondb 29.29 and of the Materials Project DOS 29.40, measured 29.35: the
curves of NCrystal 4.4.6 are 1.6% too soft, phonondb 0.3% too stiff. At 500,
800 and 1300 K the entropy implies phonon energies 1.7%, 4.2% and 8.4% below
those of phonondb, and +0.1%, -2.5% and -6.8% from those of NCrystal 4.4.6:
thermal expansion softens the phonons, which the softer curves match by
accident, not by better low energy modes. Cv/Cp-1 at 298K is -0.017
(NCrystal 4.4.6) and -0.019 (phonondb).

### Choice

phonondb mp-10695 is proposed (`output/ZnS_sg216_Sphalerite.ncmat`): its
heat capacity from 20 to 100 K and its entropy up to room temperature are
much closer to the measurements, beyond their uncertainties, and the
curves of NCrystal 4.4.6 are better only above 400 K, where neither
harmonic curve holds. No measured displacements or phonon spectra are held
to check the msd (phonondb 8 to 9% smaller). Neither candidate agrees with
the measured heat capacity within its uncertainty from 20 to 60 K.
`results/ZnS_sg216_Sphalerite.ncmat` keeps the curves of NCrystal 4.4.6,
with a header note that they are too soft, until the maintainer decides.

## Validation

NCrystal 4.4.6, the same with the cell of Skinner 1961, and the proposed
file, at 293.15 and 77K. The cell moves the Bragg edges. The curves of
phonondb (smaller msd) lower the cross section without Bragg scattering
by 5 to 7% at 1 to 2 Aa and that beyond the Bragg cut-off by 2.5% at 8 Aa
(293.15K, 2.2% at 77K):

![Cross sections](results/plots/xs.svg)

No total cross section of ZnS is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`) for the proposed file
as final: plots of the heat capacity against the measured Cp of Gurevich
et al. 2016 (19.6 to 313 K, with uncertainties) and Robie and Hemingway
1995 (to 320 K: from about 150 K Cp - Cv and anharmonicity are larger than
the differences between the candidates), of the entropy against Gurevich et
al. (smoothed, from 14 K) and Robie and Hemingway (to 1300 K), and of the
phonon spectra, and the summary of `results/summary.md`.

## Open issues

- Question in `open.json`: the curves of phonondb mp-10695 (proposed) or
  those of NCrystal 4.4.6.
- Measured displacements (Moss, McMullan and Koetzle 1980) and the
  inelastic neutron scattering spectrum (Vagelatos, Wehe and King 1974)
  are not held, so the msd of the curves is not checked.
- Phonons at the measured cell (an own calculation, two atoms) could test
  whether the remaining excess of the heat capacity of phonondb comes from
  its PBEsol cell.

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
- S. C. Moss, R. K. McMullan and T. F. Koetzle, J. Chem. Phys. 73 (1980)
  495, https://doi.org/10.1063/1.439845 (not read)
- N. Vagelatos, D. Wehe and J. S. King, J. Chem. Phys. 60 (1974) 3613,
  https://doi.org/10.1063/1.1681581 (not read)
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-10695,
  https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
