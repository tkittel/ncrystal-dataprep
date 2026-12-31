# Si_sg227

## Summary

- **Structure unchanged**: Wyckoff (1963), a=5.4307 Aa at 300K, one site
  (8a, -43m), isotropic by symmetry. Density 2.3295 g/cm3.
- **Header updated** in `results/Si_sg227.ncmat`: title and phase range in
  style (0 to 1685K, NIST-JANAF Si-001), the Wyckoff reference with its COD
  address (COD 9008565 is the copy of AMCSD 0011243, so it is the source,
  not an independent check), mp-149 added as compatible, the VDOS paper
  dated 2014 (not 2015) with its authors in full, that the curve is one of
  three volumes of Fig. 6, and its msd, heat capacity and entropy against
  measurements.
- **VDOS curves unchanged** in `results/` (Liu et al. 2014, PBEsol,
  digitised). Too soft at low energies: msd at 293K 0.00677 Aa^2, 19% above
  the 0.0057(1) Aa^2 recommended by Butt et al. (1988) and 15% above the
  X-ray value of Spackman (1986), Cv 7.7% above the measured Cp at 100K and
  33% at 30K, S(298.15K) 5.3% high.
- **Proposed** (`output/Si_sg227.ncmat`): the VDOS of the sixth-neighbour
  Born-von Karman model of Flensburg and Stewart (1999), fitted to 189
  measured phonon frequencies, the Raman line and the elastic constants
  (`scripts/bvk_diamond.py`). Against measurements: TA branches within
  1.2% rms of Nilsson and Nelin (1972) (all 41 points 1.2%), Raman 15.58
  against 15.595 THz, msd at 293K 0.00593 Aa^2 (+4% against Butt et al.,
  +1% against Spackman, within the error of neutron powder diffraction),
  S(298.15K)
  18.82 J/(K mol) against 18.815(38), Cv -1.8 to +3.6% from Cp from 30 to
  300K.
- **What changes with the proposal** (against NCrystal 4.4.6): at 293K the
  coherent elastic (Bragg) cross section rises by 6% at 1 Aa and 13% at
  0.5 Aa (smaller Debye-Waller damping), the inelastic
  one falls by 4 to 15% from 0.5 to 6 Aa (incoherent approximation), at
  20K by 4 to 33% (long wavelengths most). The comment of the msd plot
  gives the Bragg change against phonondb (6% at 1 Aa, 13% at 0.5 Aa).
- **Single crystal cross sections**: in raw numbers the DFT curves are
  closer (within 2% from 12 meV to 1 eV, the proposal 5 to 9% below the
  data), but the same data are 8 to 11% above all curves above 5 eV.
  Scaled to that level, the scattering of the proposal is flat within 4%
  from 40 meV to 1 eV, the DFT curves fall up to 15% below (see
  Validation). The choice stays with the proposal.
- **Not proposed**: phonondb and the Materials Project (mp-149), whose TA
  branches are 9.4 and 9.5% below the measured ones (12 to 13% at X), with
  msd 21% above Butt et al. and Cv 7% above Cp at 100K and 39 to 40% at
  30K, the same as the PBEsol curve of NCrystal 4.4.6 within 2%.
- **New validation data**: Cp from 7.7 to 288K and S(298.15K) of Flubacher
  et al. (1959), msd and B at room temperature (Butt et al. 1988, Spackman
  1986 and Baisheng et al. 1990 as quoted by Flensburg and Stewart), the
  measured dispersion (Nilsson and Nelin 1972, Tables I and II) with the
  Raman frequency, and the branches of the three calculations, all from
  tables or text: nothing was digitised.

## Review of the existing file

The file of NCrystal 4.4.6 cites AMCSD 0011243 (Wyckoff 1963) with the COD
mirror of the same entry as an "additional reference", and a VDOS curve
digitised by T. Kittelmann from Fig. 6 of Liu, Wang and Shang, Sci. Rep. 4
(2014) 7043 (the header says 2015). That figure has three curves (three
volumes, PBEsol): which one was digitised is not said. The header has no
title in the style, no phase range and no Materials Project entry.

The triage found the VDOS too soft at low energy from the JANAF heat
capacity and entropy. With the measured heat capacity below 100K and the
measured dispersion and Debye-Waller factor this is confirmed and
quantified: see Dynamics.

## Sources

- Structure: COD 9008565 (Wyckoff 1963, AMCSD 0011243), `input/`. mp-149
  (relaxed, a=5.4437 Aa, +0.24%) agrees.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- VDOS candidates: the curve of NCrystal 4.4.6 (`input/Si_sg227.ncmat`),
  phonondb mp-149 (PBEsol, 64-atom supercell, a=5.4346 Aa, CC-BY-4.0,
  https://mdr.nims.go.jp/datasets/634c64a4-2849-47ae-9011-f53d1cf6bcac),
  Materials Project mp-149 force constants (pheasy, 128 atoms), and
  the Born-von Karman model of C. Flensburg and R. F. Stewart, Phys. Rev. B
  60 (1999) 284, https://doi.org/10.1103/PhysRevB.60.284 (Table I).
- Measurements: G. Nilsson and G. Nelin, Phys. Rev. B 6 (1972) 3777,
  https://doi.org/10.1103/PhysRevB.6.3777 (Tables I and II, 300 and 80K),
  P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4 (1959)
  273, https://doi.org/10.1080/14786435908233340 (Appendix I, Tables 2, 3
  and 5), N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst.
  A44 (1988) 396, https://doi.org/10.1107/S0108767387011929 (Table 1), the
  values of M. A. Spackman, Acta Cryst. A42 (1986) 271,
  https://doi.org/10.1107/S0108767386099312, Zhang Baisheng et al., Acta
  Cryst. A46 (1990) 435, https://doi.org/10.1107/S0108767389013401, and
  J. H. Parker, D. W. Feldman and M. Ashkin, Phys. Rev. 155 (1967) 712,
  https://doi.org/10.1103/PhysRev.155.712, as quoted by Flensburg and
  Stewart, NIST-JANAF Si-001, and 13 EXFOR subentries of total cross
  sections.
- Tables were transcribed from the publications (`input/*.csv`, with
  headers citing table and page). Values used here were checked against
  the page: the Flubacher Appendix (138.00 K 2.603, 213.38 K 3.924, 12.649
  K 0.004151), Nilsson Table I, Flensburg and Stewart Table I (which also
  reproduces their Tables II and III, see below).

## Structure

Unchanged. The diamond structure has one free parameter, a=5.4307 Aa
(Wyckoff, 300K). The site is cubic (-43m), so the displacements are
isotropic: no uij.

## Dynamics

![VDOS](results/plots/vdos.svg)

### Born-von Karman model of Flensburg and Stewart

`scripts/bvk_diamond.py` builds the dynamical matrix of the diamond
structure from the 21 force constants of Table I (first to sixth
neighbours, Herman's notation). The paper does not print the matrix of each
shell, so the assignment of the symbols to the components allowed by the
site symmetry was found by testing the candidates against the measured
dispersion and Tables II and III of the paper (the matrices are listed in
the script, which checks each shell against the symmetry of the site and
the completeness of the shells). The result reproduces the paper:

- equivalent Debye frequencies nu_D(n) of Table II within 0.03 to 0.10% for
  n=-1 to 8 (0.25% for n=-2, which is sensitive to the sampling near
  Gamma),
- B(293K) 0.4669 Aa^2 (paper 0.4691(16)), msd 0.00591 Aa^2 on the mesh,
  0.00593 Aa^2 from the VDOS curve in NCrystal (paper 0.005941(21)),
- the derivatives dB/dP of Table III with the same signs and within 5 to
  10% (32^3 mesh), apart from the small delta' (0.0048 against 0.0028).

The force constants then go to phonopy (conventional 3x3x3 supercell,
frequencies within 2e-6 THz of the dynamical matrix), which makes the VDOS
curve, the msd and the branches in the same way as for phonondb and the
Materials Project (`scripts/phonons.py`).

### Candidates against measurements

![dispersion](results/plots/dispersion.svg)

| | TA rms | TA(X) | Gamma optical | msd 293K | Cv/Cp-1 30K, 100K | S(298K) |
|---|---|---|---|---|---|---|
| measured | | 4.51 THz | 15.595 THz | 0.0057(1) Aa^2 | | 18.815(38) J/(K mol) |
| proposed (Flensburg and Stewart) | 1.2% | +0.7% | 15.58 | 0.00593 | +3.1%, +0.9% | +0.0% |
| NCrystal 4.4.6 (Liu et al.) | (no branches) | | | 0.00677 | +32.9%, +7.7% | +5.3% |
| phonondb | 9.4% low | -11.7% | 15.29 | 0.00688 | +39.4%, +6.9% | +4.7% |
| Materials Project | 9.5% low | -11.0% | 15.25 | 0.00690 | +39.7%, +7.0% | +4.8% |

TA rms: the 25 transverse acoustic phonons of Table I of Nilsson and Nelin
(Delta5, Lambda3, Sigma4), calculated over measured. TA(X): calculated
against the measured 4.51 THz.

![msd](results/plots/msd.svg)

The measured msd at room temperature: B=0.45(1) Aa^2 at 293K recommended by
Butt et al. (msd 0.00570), 0.005866(14) Aa^2 from X-rays (Spackman, 293 to
298K, a range which alone spreads the value by 0.000099 Aa^2), B=0.45(2)
Aa^2 at 284K from neutron powder diffraction (Baisheng et al.). The
proposal is within 4%, 1% and 1 standard deviation of them, the DFT curves
15 to 21% above.

![heat capacity](results/plots/heatcapacity.svg)

Measured Cp of Flubacher et al. (Cp-Cv is at most 0.004 cal/(K mol) at
300K, Table 2, and Si has no electronic part). The proposal is -1.8 to
+3.6% from it from 30 to 300K: its force constants describe the phonons at
300K, and Nilsson and Nelin measured the TA phonons 1.1% stiffer at 80K
(TA(X) 4.56 against 4.51 THz), enough for the 3% excess near 40K. Below
20K the measured values scatter by up to 6% (as printed). The DFT curves
and the curve of NCrystal 4.4.6 are 33 to 40% above at 30K.

![thermo](results/plots/thermo.svg)

Against NIST-JANAF the proposal gives the phonon energies of the entropy
within 0.3% from 100 to 298K, and 0.8% low at 500K, 3.9% at 1000K
(anharmonic softening on heating, which no fixed VDOS follows).

### Choice

The proposal is the only candidate which agrees with all measurements of
the phonons near room temperature: dispersion, msd, heat capacity and
entropy. The DFT calculations of phonondb and the Materials Project put
the TA branches 9 to 12% low. An own DFPT would be judged against the
same measurements, which the fitted force constants already reproduce, so
none was run.

## Validation

![single crystals](results/plots/xs_crystals.svg)

Single crystal total cross sections against the curves without Bragg
scattering (measured over calculated). Above 5 eV, where the phonons no
longer matter and all curves agree, the measurements are 8 to 11% above
the curves (Brugger et al. 1979 +10 to +11%, Harvey and Mook 1982 +8%, the
high resolution Larson et al. 1976 +3%, Alexandrov et al. 2003 +1%). From
12 meV to 1 eV they are, against the proposal and against NCrystal 4.4.6:

| set | proposal | NCrystal 4.4.6 | above 5 eV |
|---|---|---|---|
| Brugger 21K | +5.1% (sd 4.8%) | +1.3% (sd 4.6%) | +10.0% |
| Brugger 77K | +6.3% (sd 3.8%) | +0.7% (sd 4.1%) | +10.0% |
| Brugger 298K | +8.6% (sd 2.4%) | +1.6% (sd 4.1%) | +10.9% |
| Harvey and Mook 293K | +6.4% (sd 3.1%) | -0.1% (sd 4.4%) | +8.0% |

In raw numbers the DFT curves (Liu et al., phonondb and the Materials
Project alike, within 2%) are closer from 12 meV to 1 eV. But the same
measurements are 8 to 11% above all curves above 5 eV, and this excess is
in the scattering, not in the normalisation of the transmission: at 21 K
below 20 meV, where absorption is 97% of the cross section, they agree
with all curves (0.99 to 1.00), which a thickness error of 10% would not
allow. The measured scattering (total minus the absorption of NCrystal)
over the calculated one, relative to its mean from 5 to 40 eV, in bins
from 40 meV to 1 eV (`scripts/plots.py`):

| set | proposal | NCrystal 4.4.6 (Liu et al.) | phonondb |
|---|---|---|---|
| Brugger 21K | -3.6 to +0.9% | -10.0 to -2.2% | -10.2 to -2.3% |
| Brugger 77K | -2.2 to +2.1% | -11.1 to -3.2% | -11.9 to -3.4% |
| Brugger 298K | -1.9 to -0.8% | -12.9 to -2.5% | -14.4 to -2.7% |
| Harvey and Mook 293K | -4.2 to -0.5% | -13.4 to -2.5% | -14.7 to -2.7% |

So scaled to its own level above 5 eV, the scattering of the proposal is
flat within 4%, while the DFT curves fall 10 to 15% below it near 50 to
150 meV: their raw agreement comes from a too soft VDOS (more inelastic
scattering) compensating the excess of these measurements. Below 40 meV
the scattering is a small part of the total and the incoherent
approximation is poor for a single crystal, so that range is not used.
This is stated in the comments of the website plots and in the summary,
which also say where the raw data favour the DFT curves. The coherent
inelastic scattering of Si is treated in the incoherent approximation in
all curves. Aizawa et al. (1985, a rod) and Grabcev et al. (1979) are 10
to 25% below the other measurements from 25 meV to 0.3 eV.

![polycrystal](results/plots/xs.svg)

Datalib files (`results/datalib/`): the proposal as the data file of the
material, phonondb as a data file shown by default, the Materials Project
and the curve of NCrystal 4.4.6 (labelled by its source, "Liu et al. 2014
(PBEsol)", as the website shows the file being replaced only in review
builds) as extra data files. Plots:

- dispersion: Nilsson and Nelin at 300K (80K extra), Raman, branches
  of the proposal, phonondb and the Materials Project. The curve of
  NCrystal 4.4.6 has no branches (digitised VDOS).
- msd: Butt et al., Spackman, Baisheng et al., Flensburg and Stewart
  (calculated), all near room temperature: no measured msd at low or high
  temperatures was found in the papers held.
- heat_capacity: Flubacher et al. 7.7 to 288K (NIST-JANAF starts at 100K
  and above room temperature Cp-Cv and anharmonicity dominate, so not
  shown).
- entropy: Flubacher et al. at 298.15K and NIST-JANAF 100 to 1000K
  (calculated).
- vdos: no measured data in numbers (Kim et al. 2015 has figures only, and
  Si scatters coherently), with a reason.
- total_xs: single crystals at 21 and 77K, single crystals at room
  temperature (868K extra), powders, above 1 eV. EXFOR 13759002
  (Harvey and Larson, 5910 points) is left out: too large for the
  repository (150 kB).

`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- Adopt the proposed VDOS (a decision for the maintainer).
- The measured epithermal cross sections are 1 to 11% above the free atom
  cross section of NCrystal (2.020 b from the bound coherent length 4.1491
  fm), 3% for the high resolution data of Larson et al.: worth a look at
  the scattering length of Si, beyond this material.
- The harmonic curve cannot follow the stiffening of the TA phonons on
  cooling (Cv up to 3.6% high at 30 to 50K) or the softening on heating
  (msd and entropy at high temperature).
