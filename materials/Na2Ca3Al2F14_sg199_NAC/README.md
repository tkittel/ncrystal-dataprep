# Na2Ca3Al2F14_sg199_NAC

A new material: NCrystal 4.4.6 has no file of it. Na2Ca3Al2F14 (NAC, the
mineral verneite) is a common standard for the calibration of neutron
powder diffractometers.

## Summary

`results/Na2Ca3Al2F14_sg199_NAC.ncmat`, proposed:

- **Structure** of Courbion and Ferey 1988 (COD 1000236, single crystal
  X-ray, R=0.024, temperature not stated): I2_13, a=10.257 Aa, six sites
  at their representative positions, density 2.9924 g/cm3 (measured in the
  CIF: 2.93(3)).
- **VDOS curves** of the Materials Project phonons of mp-555730 (VASP and
  pheasy, 2x2x2 supercell of the 42 atom primitive cell, 336 atoms), with
  their Born effective charges, analysed with phonopy here. msd at 293.15K
  5 to 7% below the Ueq of Courbion and Ferey.
- **uij** for all six sites (anisotropy 0.15 to 1.01), shapes at 293K from
  the same phonons. They change Bragg cross sections by 0.77% on average.
- Candidate not proposed (`output/Na2Ca3Al2F14_sg199_NAC_phonondb.ncmat`,
  shown on request on the validation page): VDOS and uij shapes of
  phonondb mp-555730 (PBEsol, 84 atom supercell), msd 3 to 12% above the
  Ueq, but with unstable acoustic branches.

There being no file to keep, the proposed file is in `results/`. Its
validation files are in `results/datalib/`.

## Review of the existing file

None: a new file.

## Sources

- COD 1000236 (CC0): G. Courbion and G. Ferey, J. Solid State Chem. 76
  (1988) 426. Read in December 2026: Mo Kalpha, 8785 reflections, final
  R=0.024 (1412 reflections, Laue group 23), no absorption correction
  (mu=19.15/cm, judged small), extinction and thermal diffuse scattering
  not mentioned, temperature not stated anywhere. Cell, positions and
  density as in the CIF, whose R_all 0.032 is the R of averaging the
  equivalent reflections. Its uij table (Table II) is in the order U11 U22
  U33 U23 U13 U12. The only entry of Na2Ca3Al2F14 in COD (COD search by
  elements Na, Ca, Al, F: four entries, the others NaCaAlF6 and
  Na4Ca4Al7F33).
- Materials Project mp-555730 (CC BY 4.0): structure (PBE, a=10.3726 Aa),
  phonon DOS and force constants (pheasy, a=10.2121 Aa, no imaginary
  modes, fit error 2%), and the Born effective charges and electronic
  dielectric tensor (epsilon 2.06) of the same phonon document
  (`mp-555730_born.json`, applied by `phonons.load_mp`). The LO-TO
  splitting raises the highest mode at Gamma from 79.9 to 83.8 meV.
- phonondb mp-555730 (A. Togo, PBEsol, CC BY 4.0, a=10.2018 Aa, no Born
  charges): https://mdr.nims.go.jp/datasets/47ba3351-ef85-4549-8f94-22cfa695ec26
- Balic-Zunic et al. 2018 (Minerals 8, 553, open access, read): natural
  verneite, a=10.264(1) Aa by Rietveld refinement with the positions of
  Courbion and Ferey, and the stability up to 719C (992K) from the
  synthetic work, as quoted there.
- Gheribi and Chartrand 2016 (arXiv:1609.08023, read): DFT only for NAC
  (Debye temperature 505K, Grueneisen parameter 1.41), no measurements.
- Fortes 2026 (STFC-TR-2026-012, read): NAC among the calibration
  standards of TOF-CT (d-spacings only).
- EXFOR (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process '' --emax
  0`): `'NA2CA3AL2F14|NA2-CA3|NACALF|CA3AL2F14|CA3-AL2'`,
  `'NA.?CA.?AL.?F|NACAALF|VERNEITE|CRYOLITHIONITE'`, `11-NA-CMP`,
  `20-CA-CMP`, `13-AL-CMP`, `9-F-CMP`: nothing on Na2Ca3Al2F14.
- No NIST-JANAF table. OpenAlex searches (Na2Ca3Al2F14 with Raman, heat
  capacity, neutron, thermal expansion, and NaCaAlF, verneite): no
  measured heat capacity, phonon spectrum, Raman or IR spectrum, elastic
  constants or displacements at other temperatures. Sayetat, Fertey and
  Kessler 1998 (J. Appl. Cryst. 31, 121, closed access, not held) measured
  the thermal expansion of NAC from low temperatures as a calibration
  standard, with a Debye temperature from a Debye-Grueneisen fit (10%
  uncertainty).

## Structure

I2_13 (standard setting, as COD 1000236): Ca 12b (0.4667, 0, 1/4), Al 8a
(x=0.2482), Na 8a (x=0.0847), F1 and F2 24c, F3 8a (x=0.4614). The
structures compared, all with the dynamics of the proposed file:

| Structure | a [Aa] | Density | Al-F [Aa] | Ca-F | Na-F | Bragg, mean diff. to COD 1000236 |
| --- | --- | --- | --- | --- | --- | --- |
| COD 1000236 (uij of the CIF) | 10.257 | 2.9924 | 1.783-1.824 | 2.324-2.489 | 2.191-2.577 | |
| proposed file | 10.257 | 2.9924 | | | | 0.65% |
| mp-555730 (PBE) | 10.373 | 2.8935 | 1.811-1.853 | 2.349-2.512 | 2.221-2.599 | 3.50% |
| proposed, a=10.264 (verneite) | 10.264 | 2.9863 | | | | 0.82% |

![Structures compared](results/plots/structures.svg)

mp-555730 is the same structure with a 1.1% larger PBE cell: listed as
compatible. The cells of the phonon calculations (10.212 and 10.202 Aa)
are 0.4 and 0.5% smaller than that of Courbion and Ferey.

**uij.** All sites are anisotropic (`matutils.ANISO_THRESHOLD` 0.05). The
shapes of the Materials Project phonons at 293K (symmetrised to the site,
`review.symmetrised_uij`), against those of Courbion and Ferey and of COD
1000236 (anisotropy, then the angles between their principal axes and
those of the Materials Project):

| Site | MP | phonondb | COD 1000236 | angles | Courbion and Ferey | angles |
| --- | --- | --- | --- | --- | --- | --- |
| Ca 12b (2) | 0.17 | 0.25 | 0.16 | 3 (unique axis) | 0.16 | 3 |
| Al 8a (3) | 0.15 | 0.10 | 0.08 | 0 ([111]) | 0.08 | 0 |
| Na 8a (3) | 0.98 | 0.95 | 0.97 | 0 ([111]) | 0.97 | 0 |
| F1 24c | 0.72 | 0.65 | 0.65 | 15, 70, 72 | 0.64 | 1, 5, 5 |
| F2 24c | 1.01 | 0.96 | 0.90 | 81, 45, 86 | 0.91 | 1, 2, 2 |
| F3 8a (3) | 0.43 | 0.42 | 0.40 | 0 ([111]) | 0.40 | 0 |

The measured shapes of Courbion and Ferey agree with both calculations
(independent of each other) within 6 degrees and 0.1 in anisotropy
(the Materials Project within 5 degrees). COD
1000236 has U12 and U23 of F1 and F2 exchanged relative to the paper
(read off in the paper's column order U23 U13 U12), and then does not
agree. For sites on the 3-fold axis (U12=U13=U23) and Ca (U12=U13=0 by
symmetry, U23=0) the exchange changes nothing. The file takes its uij
shapes from the phonons. Bragg cross sections with the uij shapes of
Courbion and Ferey differ from the proposed file by 0.08% on average,
with those of COD 1000236 by 0.65%, without uij by 0.77%:

![uij compared](results/plots/uij.svg)

`check_uij` (structure factors of NCrystal against an independent sum with
the operations of hall number 493): 5e-14 for 2160 hkl (d>0.8 Aa), 2.9 with
the off-diagonal uij of F negated. Na moves least along [111] (U12/U11
-0.33, measured -0.32). At 20K NCrystal warns that the Na uij can not be
fully reproduced from its VDOS in inelastic scattering (ratio 2.8 instead
of 3.8): a limit of the format, Bragg scattering is not affected.

## Dynamics

### Candidates

Both calculations are at nearly the same cell (phonondb PBEsol, the
Materials Project with its Born charges, phonondb without), analysed here
with the same phonopy pipeline (`scripts/phonons.py`, sites mapped by
`phonons.match_setting`, through the conventional cell for the primitive
cell of the Materials Project):

| | supercell | imaginary modes (11^3 mesh) | lowest optical at Gamma | mean energy Na, Ca, Al, F [meV] |
| --- | --- | --- | --- | --- |
| Materials Project (pheasy) | 336 atoms | 0 | 2.41 THz | 20.32, 27.92, 57.17, 37.02 |
| phonondb | 84 atoms | 12 (lowest -0.20 THz) | 2.34 THz | 20.10, 27.59, 56.87, 36.87 |

The curves agree above 6 meV (mean energies within 1%):

![VDOS](results/plots/vdos.svg)

They differ at low energy, where the msd is most sensitive (1/E^2). The
84 atom supercell of phonondb (the conventional cell, 10.2 Aa) truncates the
force constants: near Gamma one transverse acoustic branch is imaginary
and the others are slow. Sound velocities at q=0.03/Aa (km/s, TA, TA, LA):

| | [100] | [110] | [111] |
| --- | --- | --- | --- |
| Materials Project | 3.05, 3.28, 5.23 | 3.02, 3.24, 5.20 | 3.02, 3.21, 5.19 |
| Materials Project without Born charges | 3.34, 3.71, 4.87 | 3.08, 3.54, 5.17 | 3.21, 3.27, 5.24 |
| phonondb | 2.53, 3.29, 4.26 | 1.68, 2.99, 4.65 | 1.79, 2.56, 4.81 |

The Born charges make the sound velocities of the Materials Project
nearly isotropic, and lower the transverse ones along [100] by 9 and 12%.
The VDOS/E^2 of phonondb is 1.5 to 1.8 times that of the Materials
Project from 2 to 6 meV (1.8 to 2.0 times without the Born charges):

![VDOS over E^2](results/plots/vdos_low.svg)

Below 6 meV lies 6 to 22% of the 1/E^2 weight of the Materials Project
curves (5 to 19% without the Born charges) and 10 to 34% of that of
phonondb. Without measured elastic
constants or a measured phonon spectrum, the Materials Project calculation
is the numerically sound one. A cross-check with Euphonic was not made (not
installed). An own DFPT was not run (42 atoms in the primitive cell, well
beyond a few hours on 4 cores): it would add a third calculation, not a
measurement.

### Against the measurements

The only measured dynamics are the displacements of Courbion and Ferey
(temperature not stated, shown at 293K). msd per element at 293.15K (F:
mean of its sites by multiplicity, 0.0122, 0.0144, 0.0104 Aa^2):

| | Na | Ca | Al | F |
| --- | --- | --- | --- | --- |
| Ueq, Courbion and Ferey [Aa^2] | 0.0273 | 0.00823 | 0.0075 | 0.01289 |
| proposed (Materials Project) | 0.02566 (-6.0%) | 0.00771 (-6.3%) | 0.00696 (-7.2%) | 0.01228 (-4.7%) |
| Materials Project without Born charges | 0.02559 (-6.3%) | 0.00751 (-8.8%) | 0.00679 (-9.5%) | 0.01212 (-6.0%) |
| phonondb | 0.02799 (+2.5%) | 0.00871 (+5.8%) | 0.00839 (+11.8%) | 0.01370 (+6.3%) |

![msd](results/plots/msd.svg)

The mean distance is 6.1% (proposed, 7.7% without the Born charges) and
6.6% (phonondb), on opposite sides: the measurement does not decide. Per F
site, the Materials Project Ueq (phonopy, 11^3 mesh) are 6.5, 7.2 and 8.9%
below the measured ones (element mean 7.1%): the pattern of the sites is
reproduced. A harmonic calculation at 0K for a cell 1.3% smaller
in volume than the measured one is expected to be too stiff at room
temperature: with the Grueneisen parameter 1.41 of Gheribi and Chartrand
(DFT), the volume alone softens the phonons by about 2%, raising the msd by
about 4%, and anharmonicity adds to it. X-ray Ueq of 1988 can be off by
several %: no absorption correction (judged small by the authors),
extinction and thermal diffuse scattering not mentioned, and the paper
does not state the temperature.

At 20K the candidates differ by 3 to 5% in msd (zero-point motion). Cv
differs by +61% at 10K, +19% at 20K, +2.5% at 50K and +0.1% at 298K
(phonondb against proposed), entropy at 298.15K 23.12 against 22.89 J/(K
mol atoms). No measured heat capacity exists to test this:

![Heat capacity](results/plots/heatcapacity.svg)

Cross sections: total cross sections of the polycrystal differ by less
than 0.6% (1 to 8 Aa, 20 and 293K), the inelastic part (`bragg=0`) at
293K by up to 8.3% (1.8 Aa) and at 20K by up to 2.7%:

![Cross sections](results/plots/xs.svg)

### Choice

Proposed: the Materials Project phonons, for VDOS and uij shapes. They have
no imaginary modes, a supercell four times larger and the Born charges of
the same calculation. Their msd are 5 to 7% below the single measurement, by about what the harmonic, small-cell
calculation is expected to lack at room temperature. phonondb is as far
above, with an acoustic region shown to be wrong. A decision for the
maintainer (`open.json`).

Limits of the file: harmonic phonons of 0K, so the msd at and above room
temperature is likely too low by several %, more when hot (no measurement
above room temperature to tell by how much). Inelastic scattering in the
incoherent approximation.

## Validation

`results/datalib/` (checked with `ncdatalibtool check -n biome` in a clone
of ncrystal-datalib): the msd plot with the Ueq of Courbion and Ferey per
element, a uij plot of Na (U11 and U12), a vdos plot without data, and the phonondb candidate
as an extra data file. No total cross section, heat capacity, entropy or
dispersion plots: there is no data for them.

## Upstream errors

COD 1000236 has U12 and U23 of F1 and F2 exchanged relative to Table II
of Courbion and Ferey (see Structure).

## Open issues

- The choice of the VDOS (`open.json`): no measurement decides.
- The cell at 293K is not known better than that of Courbion and Ferey
  (verneite 0.07% larger, a natural sample with impurities).

## References

- G. Courbion and G. Ferey, J. Solid State Chem. 76 (1988) 426,
  https://doi.org/10.1016/0022-4596(88)90239-3, COD 1000236.
- T. Balic-Zunic, A. Garavelli, D. Pinto and D. Mitolo, Minerals 8 (2018)
  553, https://doi.org/10.3390/min8120553
- A. E. Gheribi and P. Chartrand, arXiv:1609.08023 (2016),
  https://doi.org/10.48550/arXiv.1609.08023
- D. Fortes, STFC Technical Report STFC-TR-2026-012 (2026),
  https://doi.org/10.5286/stfctr.2026012
- F. Sayetat, P. Fertey and M. Kessler, J. Appl. Cryst. 31 (1998) 121,
  https://doi.org/10.1107/S0021889897006936 (not held).
- Materials Project, mp-555730,
  https://www.materialsproject.org/materials/mp-555730
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-555730,
  https://mdr.nims.go.jp/datasets/47ba3351-ef85-4549-8f94-22cfa695ec26
