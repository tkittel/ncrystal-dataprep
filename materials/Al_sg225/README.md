# Al_sg225

## Summary

- **Data file unchanged** (`results/Al_sg225.ncmat`): it keeps the VDOS
  digitised from a figure of Togo and Tanaka 2015.
- **Proposed, not applied:** a VDOS calculated here from the 300K
  force constants of Gilat and Nicklow 1966 (`output/Al_sg225.ncmat`).
  Its msd at 293K is 0.01092 Aa^2, as measured by Butt et al. 1988
  (0.01089(13)), against 0.00981 for the file (-10%). Its entropy at 298K
  agrees with the measured one (Giauque and Meads 1941). Against it: the
  phonons stiffen on cooling, so its heat capacity is above the measured
  one by 16 to 19% below 21K, 11% at 30K, 7% at 50K and 1 to 2% at 100K.
  Near room temperature the heat capacity does not tell the candidates
  apart. A decision for the maintainer (see Open issues).
- The phonon dispersion measured by Stedman and Nilsson 1966 at 300K
  (digitised, not fitted by either model) is within 1.8% (rms, mean 0.0%) of
  the branches of the proposed force constants, and 3.1% (mean +1.1%) of
  those of Kresch et al., whose transverse branch at X is 4.6% low and
  whose [xi xi 0] branches near Gamma are 4% off. This separates the two
  room temperature candidates, in favour of the proposal (see Dynamics).
- Absolute B from 80 to 880K (Chipman 1960, X-rays, McDonald 1967,
  neutrons, digitised): near 300K both 300K models agree within the 5%
  uncertainty of the data. Above room temperature the data rise faster
  than any harmonic curve (proposal 11% low at 485K, 32% at 863K).
- The slope of the msd measured by X-ray diffraction from 100 to 290K
  (Nicklow and Young 1966, digitised from a figure) confirms both sides:
  near 290K it is 2% below that of the proposed curve and 6% above that
  of the 80K force constants of Gilat and Nicklow, near 100K it is that
  of the 80K force constants (1%) and 7% below that of the proposed
  curve.
- Alternative at room temperature: the 300K force constants of Kresch et
  al. 2008, fitted to a measured phonon DOS
  (`output/Al_sg225_kresch300.ncmat`). Its msd at 293K is 1.6% below Butt
  et al. (0.01072), its slope near 290K is that of Nicklow and Young
  (0.0%), its entropy at 298K 0.13 J/(K mol) above the measured one, and
  its heat capacity 3 to 7% high below 21K, 8 to 11% at 30 to 50K and 2%
  at 100K. Its single crystal cross section is 3.1% below that of Grabcev et
  al. (proposed curve 2.3%). Its better heat capacity at low temperatures
  does not come from better phonons at 300K: its sound velocities give a
  Debye temperature of 425.6K, that measured at 0K (427.7K), while the
  300K model of Gilat and Nicklow, held to the elastic constants at 300K,
  gives 407.3K. The measured dispersion at 300K is against it. A decision
  for the maintainer.
- Two later heat capacity measurements (Dickson et al. 2019, Morishita et
  al. 2011, from the ThermoML archive of NIST TRC) agree with Berg 1968
  and Giauque and Meads 1941 within 2.3% and 3.7% (lattice parts from
  10K) and change no conclusion.
- The own DFPT curve (`output/Al_sg225_dfpt.ncmat`) is not proposed:
  it is close to the low temperature models (msd 0.01011).
- Al approaches the free atom cross section from below at eV energies
  (-0.09% at 1 eV). This comes from the coherent elastic part, not from
  element data (see Validation).

## Review of the existing file

- VDOS digitised from Fig. 1 of A. Togo and I. Tanaka, Scripta Mater.
  108 (2015) 1, doi:10.1016/j.scriptamat.2015.07.021 (a calculation). It
  has too little weight below about 10 meV: the Debye temperature of its
  heat capacity is 483K at the lowest temperatures, against 427.7(10)K
  measured (Phillips 1959), and its Cv is 0.70 of the measured lattice
  heat capacity at 2.77K and 0.77 to 0.91 at 10 to 20K (Berg 1968).
- Its msd at 293K (0.00981 Aa^2) is 10% below the measured one, and its
  entropy at 298.1K is 0.62 J/(K mol) below the measured one (Giauque and
  Meads 1941, phonon energies 2.5% too high for room temperature). From 30
  to 100K its heat capacity is within 3.5% of the measured one.
- The header says that a DFPT calculation made here confirms the curve
  (msd 3% apart). This is true, but both describe the phonons at low
  temperatures.
- Structure: see Structure. Element data: the review of the element data
  of Al kept b and sigma_inc.

Corrections to the previous version of this README:

- "Both give the same heat capacities": not below 20K (file 0.70, DFPT
  1.05 of the measured value at 2.77K).
- "The entropies of Kresch et al. imply energies 5.4% below the file at
  300K": their measured phonon entropy at 300K (3.462 kB/atom) is 0.09
  kB/atom above NIST-JANAF minus the electronic part gamma T (3.370).
  With JANAF the shift is 2.5%.
- The 10K set of Kresch et al. is not a third independent low temperature
  model (see Dynamics).
- Heat capacities against JANAF are compared after removing gamma T:
  the file is 0.7%, 2.3% and 4.2% low at 100, 200 and 298K, not 2% and 4%
  at 100 and 200K.
- Palevsky et al. 1955 are 5% above all curves at 100 and 300K, not in
  agreement. Their 800K data are 7.7% above the file, not 10%.

## Sources

Transcribed tables (`scripts/fetch.py`, provenance `publication-values`):

- G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487,
  doi:10.1103/PhysRev.143.487: Table I, force constants of 8-neighbour
  Born-von Karman models fitted to the dispersion measured at 80K
  (Stedman and Nilsson) and 300K (Yarnell et al.), with the elastic
  constants as constraints (`input/gilat1966_table1.csv`).
- W. T. Berg, Phys. Rev. 167 (1968) 583, doi:10.1103/PhysRev.167.583:
  Table II, Cp at 2.7 to 21K (`input/berg1968_table2.csv`).
- N. E. Phillips, Phys. Rev. 114 (1959) 676, doi:10.1103/PhysRev.114.676:
  Table II, normal state heat capacity in a field, 0.4 to 4.6K
  (`input/phillips1959_table2.csv`), and gamma = 1.350(10) mJ/(K^2 mol),
  Theta_D(0) = 427.7(10)K (p. 683).
- W. F. Giauque and P. F. Meads, J. Am. Chem. Soc. 63 (1941) 1897,
  doi:10.1021/ja01852a027: Table I, Cp of single crystal Al at 15 to 302K
  (`input/giauque1941_table1.csv`), and Table III, smoothed Cp, Cv and S
  (`input/giauque1941_table3.csv`). Their Cv is Cp minus A T Cp^2 with A
  from thermal expansion and compressibility at room temperature (p. 1899).
  Stated accuracy 0.1 to 0.2% above 35K, 1% at 20K, 2 to 3% at 15K.

From the ThermoML archive of NIST TRC (`scripts/fetch.py`, provenance
`publication-values`, with the expanded uncertainties (95%) evaluated by
NIST TRC):

- M. S. Dickson, J. J. Calvin, P. F. Rosen and B. F. Woodfield, J. Chem.
  Thermodyn. 136 (2019) 170, doi:10.1016/j.jct.2019.05.009: Cp of
  commercial aluminium (purity 99% as estimated by NIST TRC), relaxation
  calorimetry, 92 points from 1.86 to 302.8K, uncertainty 5.3 to 5.4%
  below 10K and 4.1% above (`input/dickson2019_thermoml.json`, data set 2).
- M. Morishita et al., Thermochim. Acta 526 (2011) 90,
  doi:10.1016/j.tca.2011.08.025: Cp of aluminium (99.99%), relaxation
  calorimetry, 70 points from 5.28 to 303.8K, measured with AlNd2 and Nd
  for entropies of formation (`input/morishita2011_thermoml.json`, data
  set 10). Values below 20K have two or three digits, and the
  uncertainties of the file (0.001 to 0.01 J/(K mol)) are those of the
  last digit, not of the measurement.

Digitised from figures (no tables exist, points traced from the page
scans, or taken from the vector graphics, by a script, not by eye,
provenance `publication-values`, method and checks in the headers of the
files):

- R. M. Nicklow and R. A. Young, Phys. Rev. 152 (1966) 591,
  doi:10.1103/PhysRev.152.591: Fig. 4, Theta_M' (Debye temperature of
  the slope (dM/dT)_V of the Debye-Waller exponent) at 100 to 290K
  (`input/nicklow1966_fig4.csv`).
- P. A. Flinn and G. M. McManus, Phys. Rev. 132 (1963) 2458,
  doi:10.1103/PhysRev.132.2458: Fig. 1, X-ray Debye temperatures at 4.2,
  77, 200, 300 and 400K (`input/flinn1963_fig1.csv`).
- D. L. McDonald, Acta Cryst. 23 (1967) 185,
  doi:10.1107/S0365110X67002439: Fig. 4, Debye temperature of B (neutron
  diffraction, single crystals, extinction and TDS corrected) at 12
  temperatures from 297 to 863K, with error bars
  (`input/mcdonald1967_fig4.csv`).
- D. R. Chipman, J. Appl. Phys. 31 (1960) 2012, doi:10.1063/1.1735487:
  Fig. 3, X-ray Debye temperature of B (422 of annealed filings, TDS
  corrected, scaled to 390(10)K at 300K) at 11 temperatures from 78 to
  874K (`input/chipman1960_fig3.csv`).
- R. Stedman and G. Nilsson, Phys. Rev. 145 (1966) 492,
  doi:10.1103/PhysRev.145.492: Fig. 2, phonon energies along [q00],
  [qq0] and [qqq] at 80K (102 points) and 300K (83 points)
  (`input/stedman1966_fig2.csv`). No tables are printed (frequency
  tables "available on request", p. 498). Three 80K values printed by
  Stedman, Almqvist and Nilsson, Phys. Rev. 162 (1967) 549,
  doi:10.1103/PhysRev.162.549 (T at L and X,
  L at (0.6,0.6,0)) agree within 0.7%. Two markers merged with the frame
  at the zone boundary are left out.
- M. Kresch, M. Lucas, O. Delaire, J. Y. Y. Lin and B. Fultz, Phys. Rev.
  B 77 (2008) 024301, doi:10.1103/PhysRevB.77.024301: Fig. 2, phonon DOS at
  10, 150, 300, 525 and 775K (`input/kresch2008_fig2.csv`, from the
  vector graphics, 82 to 90 points per temperature, each curve integrates
  to 1.000). Below 8 meV not measured (Eq. 10), so not used there.

Used as before: Kresch et al. 2008 (force constants and entropies), N.
M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44 (1988)
396, doi:10.1107/S0108767387011929 (B at 293K, from three measurements,
Table 2), V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
doi:10.1107/S0108767391002970 (msd model), NIST-JANAF (Al-001, only as a
check: its Cp is 0.3%, 1.1% and 0.5% below Giauque and Meads at 100, 200
and 298K, its entropy at 298.15K 0.05 J/(K mol) below), EXFOR cross
sections.

Misprints found: Berg Table II has a point at T = 14.581K whose Cp fits
14.851K (digits swapped, Debye temperature 437.7K like its neighbours).
Phillips Table II has T = 3.0774K, Cn = 4.689 mJ/(K mol), which gives a
Debye temperature of 473K against 427 to 431K for its neighbours. Both
points are left out of the plots.

Not checked (would add detail only): the 300K dispersion of Yarnell,
Warren and Koenig (Lattice Dynamics, 1965), the elastic constants of
Kamm and Alers 1964, the technical report behind Nicklow and Young, two of
the three measurements behind the B of Butt et al. (DeMarco 1967, Pathak
and Shah 1979, their Table 2), and later absolute B (Dingle and Medlin
1972, Martin and O'Connor 1978, Sternemann et al. 2001, compiled with
others by Nakashima, arXiv:2002.01562, Appendix C). At room temperature
the compiled values scatter from 0.74 to 0.90 Aa^2, wider than the 2%
between the 300K models. The 80K frequency distribution of Stedman,
Almqvist and Nilsson 1967 (Fig. 1, interpolated from measured
frequencies) is a figure only, and the dispersion it comes from is
compared directly.

## Structure

The cited COD entries have a=4.04958 (9008460, Wyckoff 1963), 4.04961
(9012002), 4.046 (9011602) and 4.0413 Aa (9012428). mp-134 (a=4.0389 Aa,
-0.3%) was added to the compatible structures. The header and cell are
kept. No uij: the site is cubic (m-3m), so displacements are isotropic.

## Dynamics

Candidates, all as VDOS in NCrystal (`scripts/produce.py`,
`scripts/plots.py`, and `ncdataprep.bvk` for the force constant models:
64^3 q points with a 4 times finer mesh near q=0, and 192^3 for the curves
of the data files, against the noise of the histogram):

- the file (Togo and Tanaka 2015, digitised),
- Gilat and Nicklow 1966, 300K model: **proposed**,
- own DFPT (`scripts/dft.py`: QE 7.6, PBE, SG15 ONCV at 80 Ry, 16^3 k,
  8^3 q, phonopy, relaxed a=4.0433 Aa, no imaginary modes, VDOS on a 141^3
  mesh),
- Gilat and Nicklow 1966, 80K model,
- Kresch et al. 2008, 300K set (Table II).

Our evaluation of the Gilat and Nicklow models reproduces their moments
(Table II) within 0.3%, for example omega_0 5.207 and 5.052 against 5.207
and 5.051 (1e13 rad/s, 80 and 300K). Their omega_-3 is 1% above ours
(Debye temperatures from the sound velocities 427.7 and 407.3K).

![VDOS](results/plots/vdos.svg)

The DOS measured by Kresch et al. (polycrystal, time of flight, digitised
from Fig. 2, resolution not removed) is shown at 10 and 300K from 8 meV.
With the curves broadened by the resolution (Eq. 9) and scaled to the
area of the data, the measured mean energy above 8 meV over that of each
curve is:

| | 10K | 150K | 300K | 525K | 775K |
| --- | --- | --- | --- | --- | --- |
| file | 0.991 | 0.982 | 0.959 | 0.937 | 0.942 |
| **GN 300K (proposed)** | 1.008 | 0.999 | 0.975 | 0.953 | 0.958 |
| own DFPT | 0.987 | 0.979 | 0.955 | 0.934 | 0.939 |
| GN 80K | 0.983 | 0.974 | 0.952 | 0.930 | 0.934 |
| Kresch 300K | 1.020 | 1.012 | 0.987 | 0.965 | 0.971 |

- The measured spectrum softens by 3.2% from 10 to 300K, as the
  dispersion of Stedman and Nilsson does (2.5% at 80 to 300K).
- But it is 1.7% softer at 10K than GN 80K and 2.5% softer at 300K
  than GN 300K, both fitted to dispersion measured on single crystals.
  Even the force constants Kresch et al. fitted to it are 1.3% stiffer
  at 300K. Al scatters coherently (sigma_inc 0.008 b), so a DOS from a
  polycrystal relies on averaging over Q, and its absolute scale is less
  sure than that of the dispersion. The DOS does not tell the candidates
  apart, and the msd it implies depends on the part below 8 meV, which
  is a model.

Phonon dispersion: Stedman and Nilsson 1966 measured it at 80 and 300K
(triple-axis, one single crystal). Gilat and Nicklow fitted their 300K
model to Yarnell et al. along [q00] and [qq0], and along [qqq] to the
80K data of Stedman and Nilsson (preliminary, 1965) shifted by the mean
80 to 300K shift (p. 488). So the 300K points of Stedman and Nilsson
were not fitted, and along [q00] and [qq0] they are an independent
test. Branches along the three directions, measured/curve - 1 against
the nearest branch, mean and rms:

| | 300K, all (83) | Gamma-X | Gamma-K-X | Gamma-L | 80K, all (102) |
| --- | --- | --- | --- | --- | --- |
| **GN 300K (proposed)** | -0.0% / 1.8% | +0.4% / 2.0% | -0.3% / 1.8% | +0.1% / 1.7% | +2.5% / 3.5% |
| Kresch 300K | +1.1% / 3.1% | +2.8% / 3.2% | +0.8% / 3.3% | +0.0% / 2.4% | +3.6% / 4.2% |
| own DFPT | -2.1% / 3.6% | -3.4% / 4.6% | -1.4% / 3.3% | -2.5% / 3.3% | -0.3% / 2.8% |
| GN 80K | -2.4% / 3.1% | -1.5% / 2.4% | -2.5% / 3.4% | -2.8% / 3.0% | -0.1% / 1.5% |

- At 300K GN 300K fits best. Kresch 300K, fitted to a DOS, gets the
  directions wrong: its transverse branch at X is 22.3 meV against 23.3
  measured (-4.6%, GN 300K 23.8), and near Gamma along [qq0] its lower
  transverse branch is 4% too stiff and its longitudinal branch 4% too
  soft. Its sound velocities are those of 0K (Debye temperature 425.6K),
  which explains its lower heat capacity below 50K.
- At 80K GN 80K fits best (it was fitted to these data), and DFPT is
  within 0.3% on average: both describe the phonons at low temperatures.
- The digitising error is about one pixel: 0.03 meV in energy and 0.001
  in xi.

![Dispersion](results/plots/dispersion.svg)

| | msd 293.15K [Aa^2] | msd 20K | Cv/C 2.77K | Cv/C 10-20K | S-S_m 298K |
| --- | --- | --- | --- | --- | --- |
| file | 0.00981 | 0.00342 | 0.698 | 0.77-0.91 | -0.62 |
| **GN 300K (proposed)** | 0.01092 | 0.00356 | 1.174 | 1.17-1.19 | -0.03 |
| own DFPT | 0.01011 | 0.00344 | 1.039 | 0.96-0.98 | -0.67 |
| GN 80K | 0.01011 | 0.00343 | 0.999 | 0.99-1.02 | -0.73 |
| Kresch 300K | 0.01072 | 0.00356 | 1.030 | 1.04-1.07 | +0.13 |
| measured | 0.01089(13) | | 1 | 1 | 0 |

C is the lattice heat capacity Cp - gamma T of Berg. S_m is the entropy
at 298.1K of Giauque and Meads (Table III) minus gamma T, in J/(K mol).
It needs no Cp - Cv correction: the entropy at T is that of the phonons at
T (quasiharmonic). The msd is measured by Butt et al. 1988 (B=0.86(1) Aa^2
at 293K). Sears and Shelley 1991 give 0.01019.

Butt et al. compile values at 293K only. Absolute B at other
temperatures, corrected for thermal diffuse scattering, digitised (see
Sources), as msd of the curve over the measured one:

| | Chipman 78K | Chipman 300K | McDonald 297K | McDonald 485K | McDonald 656K | McDonald 863K |
| --- | --- | --- | --- | --- | --- | --- |
| measured msd [Aa^2] | 0.00400(24) | 0.01096(56) | 0.01110(55) | 0.01974(87) | 0.03008(116) | 0.04552(193) |
| file | 1.014 | 0.915 | 0.893 | 0.795 | 0.700 | 0.606 |
| **GN 300K (proposed)** | 1.090 | 1.019 | 0.994 | 0.888 | 0.782 | 0.677 |
| own DFPT | 1.034 | 0.944 | 0.921 | 0.820 | 0.722 | 0.625 |
| GN 80K | 1.033 | 0.943 | 0.921 | 0.820 | 0.722 | 0.625 |
| Kresch 300K | 1.078 | 1.000 | 0.976 | 0.871 | 0.768 | 0.665 |

- McDonald 1967: neutrons (1.10 Aa), two single crystal cylinders,
  99.995%, 300 to 860K, extinction corrected (only reflections with
  little extinction used), TDS corrected (Eq. 2). Error bars 7 to 10K in
  Theta (4 to 5% in B). At 300K Theta_m = 386(10)K (p. 189). He finds,
  as here, that the 300K frequency distribution of Gilat and Nicklow
  gives B at 300K (0.890 Aa^2, his Table 1) and the 80K one is 9% off,
  the reverse at 80K (p. 189).
- Chipman 1960: X-rays (Cu Ka, 422), annealed filings, 99.996%, 78 to
  900K, TDS corrected, extinction not discussed. Only ratios to 300K are
  measured: the scale is the Theta chosen at 300K, 390(10)K by the shape
  of the curves (his absolute measurement gave 407(10)K). Uncertainties:
  the error bars plus 10K in quadrature (5% in B).
- Near 300K both agree with Butt et al. and with both 300K models within
  their 5%: they do not separate GN 300K from Kresch 300K (2% apart).
- Above 300K the measured msd rises faster than any harmonic curve: GN
  300K is 11% low at 485K, 22% at 656K and 32% at 863K. McDonald shows
  that harmonic models from the dispersion fall short there
  (anharmonicity, thermal expansion), as does Chipman's T dependence of
  Theta (Fig. 3). A single VDOS can not follow this. Palevsky et al.
  at 800K (cross sections) show the same.
- The point at 78K (Chipman, +-15K in Theta) is 3% below GN 80K and DFPT
  and 9% below GN 300K, within its 6% uncertainty.
 The COD entries of Al that could
be fetched have no usable displacements: none, or those of Al refined as a
side phase (Uiso 0.001, 0.0025 and -0.0044 Aa^2). Two X-ray studies give
changes of the Debye-Waller factor between temperatures, in figures only
(digitised, see Sources):

- Nicklow and Young 1966 (Fig. 4): Theta_M', the Debye temperature of the
  slope (dM/dT)_V, at 100, 120, 140, 160, 200, 240 and 290K. From
  d(ln I)/dT of about 30 reflections up to h^2+k^2+l^2 = 108 (Mo Ka, two
  single crystal spheres of about 0.5mm), corrected for thermal diffuse
  scattering (4 to 7% of the slope at 290K) and for thermal expansion (Eq.
  13, Grueneisen constant). Extinction was negligible (low and high orders
  agree). Error bars (half the mean deviation between reflections) 0.5 to
  0.9%, and the TDS correction could shift all points by less than 0.5%.
  A slope has no zero-point part and no static disorder. The msd rises as
  1/Theta_M'^2.
- Flinn and McManus 1963 (Fig. 1): X-ray Debye temperatures of 2M (with
  zero-point motion) at 4.2, 77, 200, 300 and 400K, from differences of
  ln I between temperatures ((600) to (1600) of a flat single crystal, Ag
  Kb). Theta at 4.2K was chosen by iteration, so only the changes from
  4.2K are measured. No correction for thermal diffuse scattering or
  extinction is stated. Error bars 2.2 to 2.4%.

Theta_M' [K] of the candidates (`scripts/plots.py`: the Debye temperature
of a Debye model with the same dmsd/dT, with NCrystal's Debye msd):

| | 100K | 120K | 140K | 160K | 200K | 240K | 290K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nicklow and Young | 404.5(34) | 405.4(35) | 405.8(32) | 403.5(31) | 400.4(23) | 395.9(22) | 393.5(20) |
| file | 414.2 | 413.2 | 412.8 | 412.5 | 412.4 | 412.3 | 412.2 |
| **GN 300K (proposed)** | 389.8 | 389.6 | 389.6 | 389.6 | 389.6 | 389.6 | 389.6 |
| own DFPT | 406.6 | 406.1 | 405.9 | 405.8 | 405.7 | 405.7 | 405.7 |
| GN 80K | 406.5 | 406.0 | 405.9 | 405.8 | 405.7 | 405.7 | 405.7 |
| Kresch 300K | 394.4 | 393.9 | 393.6 | 393.5 | 393.5 | 393.4 | 393.4 |

- The measured Theta_M' falls by 2.7% from 100 to 290K: the phonons
  soften. Nicklow and Young show that this is the 80K model of Gilat and
  Nicklow with thermal expansion (their curve (b)).
- From 100 to 160K the data agree with GN 80K and DFPT (0.0 to 0.6%,
  within 0.8 error bars) and are 3.6 to 4.2% above GN 300K (4 to 5 error
  bars): there the slope of GN 300K is 7 to 8% too high. The file is 2%
  too stiff.
- At 290K the data are 1.0% above GN 300K (2 error bars, 1.4 with the
  shift of the TDS correction added), 3.0% below GN 80K (6 error bars),
  3.0% below DFPT and 4.5% below the file. Kresch 300K matches (0.0%).
  In slopes: 2% below GN 300K, 6% above GN 80K. Independently of Butt
  et al., this puts the msd at room temperature near the phonons at
  300K.
- Check of the method: at 290K the Theta_M' of GN 80K (405.7K) is the
  high temperature limit hbar omega_-2/k of our evaluation (omega_-2 =
  5.312e13 rad/s), 0.2% above that of Table II of Gilat and Nicklow
  (405.1K).

msd(T) - msd(4.2K) [Aa^2], Flinn and McManus with their error bars:

| | 77K | 200K | 300K | 400K |
| --- | --- | --- | --- | --- |
| Flinn and McManus | 0.00082(12) | 0.00390(31) | 0.00624(45) | 0.01102(65) |
| file | 0.00064 | 0.00368 | 0.00662 | 0.00967 |
| **GN 300K (proposed)** | 0.00082 | 0.00432 | 0.00764 | 0.01107 |
| own DFPT | 0.00071 | 0.00388 | 0.00693 | 0.01008 |
| GN 80K | 0.00071 | 0.00388 | 0.00693 | 0.01009 |
| Kresch 300K | 0.00077 | 0.00418 | 0.00743 | 0.01079 |

Their change to 300K is 18% below GN 300K, 10% below GN 80K and 6% below
the file, their change to 400K matches GN 300K and is 9% above GN 80K.
Their Theta rises from 390K at 4.2K to 419K at 300K and falls to 391K at
400K, which no softening lattice does. Without a TDS correction the
changes at high temperatures come out low, as at 300K but not at 400K.
They do not tell the candidates apart, and are left out of the
validation plots of ncrystal-datalib.

![Changes of the msd](results/plots/debyewaller.svg)

From 20 to 300K, against Giauque and Meads (Table I, the measured points
nearest to 20, 30, 50, 100, 200 and 300K), Cv/(Cp - gamma T), and at 200
and 300K also against their Cv (Table III), Cv/(Cv_m - gamma T):

| | 20.08K | 31.61K | 51.11K | 97.97K | 199.45K | 301.6K | Cv_m 200K | Cv_m 300K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | 0.894 | 0.966 | 0.992 | 0.984 | 0.964 | 0.949 | 0.989 | 0.992 |
| **GN 300K (proposed)** | 1.145 | 1.115 | 1.072 | 1.009 | 0.970 | 0.952 | 0.995 | 0.995 |
| own DFPT | 0.953 | 0.969 | 0.987 | 0.980 | 0.963 | 0.949 | 0.988 | 0.992 |
| GN 80K | 0.972 | 0.970 | 0.985 | 0.977 | 0.961 | 0.948 | 0.986 | 0.991 |
| Kresch 300K | 1.051 | 1.084 | 1.079 | 1.021 | 0.975 | 0.954 | 1.000 | 0.997 |

- Near room temperature all candidates are 4.6 to 5.2% below the measured
  Cp - gamma T. This is Cp - Cv: Cp is 2.4% above Cv at 200K and 4.1% at
  300K (Table III). Against Cv, all are within 1.4% (0.986 to 1.000), so
  the heat capacity there does not tell them apart. The entropy does.
- From 20 to 100K the data separate the candidates: GN 300K is 15, 11, 7
  and 1% high (2% at 100K against Cv), Kresch 300K up to 11%. GN 80K
  is 1 to 4% low, DFPT 0 to 5%. The file is within 3.5% from 30 to 100K.
- The overlap with Berg 1968 agrees within the stated accuracy: Giauque and
  Meads are 3.5% below at 15.29K, 0.2% at 17.68K and 1.4% above at 20.08K.

![msd](results/plots/msd.svg)

![Heat capacity](results/plots/heatcapacity.svg)

The phonons of Al soften by about 3% from 80 to 300K (Gilat and Nicklow
p. 491, Kresch et al. Table I), which raises the msd at 293K by 8% (GN 80K
0.01011, GN 300K 0.01092). A single VDOS can not fit both ends:

- GN 80K fits the low temperature heat capacity of Berg within 2% (2.8
  to 21K) and is 1 to 4% low from 20 to 100K (Giauque and Meads), but
  its msd at 293K is 7% below Butt et al.
- GN 300K fits the msd at 293K (+0.2%), its slope near 290K (Nicklow
  and Young 1966: 2% below) and the measured entropy at 298K (-0.03
  J/(K mol), the file -0.62). Gilat and Nicklow found the entropy
  Debye temperature at 300K to be 386(2)K from the measured entropy and
  386K from this model (p. 493). Nicklow and Young show that the
  softening up to 300K is quasiharmonic, so a harmonic curve for the
  phonons at 300K is a sound model there. Near 100K their slope of the
  msd is that of GN 80K, 7% below that of GN 300K. Kresch et al. fitted
  their 300K set independently to a measured DOS: it gives a msd 2%
  lower, and the slope of Nicklow and Young at 290K (0.0% in Theta_M').
- Against GN 300K: its heat capacity is 16 to 19% too high below 21K
  (Debye temperature 405 to 415K against 428 to 438K), and still 11% at
  30K, 7% at 50K and 1 to 2% at 100K. At 20K its msd is
  4% above GN 80K (0.00356 against 0.00343), which lowers Bragg
  scattering at 20K by 2.8% at 0.5 Aa and 1% at 1 Aa (against the file).
  Its [zeta zeta zeta] branch at 300K was not measured: Gilat and Nicklow
  shifted the 80K data by the shift of [zeta 0 0] (p. 488).

NCrystal files are mostly used near room temperature, where the proposal
fits the measured msd, entropy and dispersion, so GN 300K is proposed. GN 80K is the
alternative for low temperatures. Either is better than the digitised
curve, which fits neither end.

The heat capacity of Giauque and Meads 1941 (added after the proposal)
does not change the case near room temperature, where the heat capacity
does not separate the candidates and their measured entropy still favours
GN 300K. It widens the case against GN 300K at low temperatures: its heat
capacity is too high up to about 100K, not only below 20K.

Two later measurements are independent checks (crosses in the heat
capacity plot, `scripts/plots.py`):

- Dickson et al. 2019 (1.86 to 302.8K, uncertainty 4 to 5%): Cp is -1.7
  to +1.4% from Berg 1968 at 2.79 to 20.4K (44 points, mean +0.1%, Berg
  interpolated in its Debye temperature), its lattice part 0.0 to +1.2%
  from 10K. The lattice part is -2.3 to +0.4% from that of Giauque and
  Meads (Table III) at 26.7 to 302.8K, -1.0 to -0.5% from 150K.
- Morishita et al. 2011 (5.28 to 303.8K): Cp is +1.6 to +3.1% above Berg
  at its four points up to 18.5K, its lattice part +2.1 and +3.7% at 14.1
  and 18.5K. The lattice part is -1.7 to +2.1% from
  that of Giauque and Meads at 27.1 to 303.8K, -1.3 to -0.5% from 150K.

Cv/(Cp - gamma T) against them, at the points where the lattice part is
known to 10% (from 8.2K for Dickson et al., 9.7K for Morishita et al.):

| | Dickson 10-21K | Dickson 29-51K | Dickson 100.9K | Morishita 14-18K | Morishita 31-49K | Morishita 100.7K |
| --- | --- | --- | --- | --- | --- | --- |
| file | 0.761-0.911 | 0.980-1.005 | 0.994 | 0.806-0.859 | 0.969-0.990 | 0.989 |
| **GN 300K (proposed)** | 1.158-1.173 | 1.089-1.148 | 1.018 | 1.128-1.149 | 1.072-1.129 | 1.013 |
| own DFPT | 0.954-0.974 | 0.989-0.999 | 0.991 | 0.934-0.944 | 0.968-0.985 | 0.986 |
| GN 80K | 0.984-1.005 | 0.992-0.997 | 0.987 | 0.959-0.981 | 0.967-0.984 | 0.982 |
| Kresch 300K | 1.038-1.068 | 1.095-1.111 | 1.029 | 1.027 | 1.077-1.098 | 1.024 |

The entropy at 298.1K from their Cp/T is 28.19 J/(K mol) (Dickson et
al., 1.15 for fully correlated errors of 4%) and 28.23 (Morishita et
al.), against 28.32 of Giauque and Meads. With them, S - S_m at 298.1K
is +0.10 and +0.06 for GN 300K, +0.26 and +0.22 for Kresch 300K, -0.60
and -0.65 for GN 80K, -0.49 and -0.54 for the file. So both sets give
the same picture: GN 300K is too high up to 100K, GN 80K fits at low
temperatures, and GN 300K is still closest in entropy at room
temperature. No conclusion changes.

The 10K set of Kresch et al. has the 3xy and 3yy constants exchanged
with respect to their 150 and 300K sets and the models of Gilat and
Nicklow. Their Eq. 18 and Table III (L3 = -0.82) agree with the printed
values, so it is not a transcription error here. It gives a Debye
temperature of 395K and a msd at 293K of 0.01075 Aa^2. With the two
exchanged: 444.7K and 0.00983. So it does not show that the low
temperature models scatter from 0.0101 to 0.0107. The 525 and 775K sets
(three shells) give msd 39 and 53% above the file, far more than their
mean energy shifts (-7% and -10%), and are not used.

## Validation

Total cross sections (EXFOR), median of data over model:

| data | file | proposed | DFPT |
| --- | --- | --- | --- |
| Palevsky et al. 1955, 100K | 1.048 | 1.046 | 1.047 |
| Palevsky et al. 1955, 300K | 1.055 | 1.046 | 1.054 |
| Palevsky et al. 1955, 800K | 1.077 | 1.066 | 1.077 |
| Zhitarev 1981, 295K | 0.998 | 0.993 | 0.998 |
| Grabcev et al. 1979, single crystal, Bragg off | 1.053 | 1.023 | 1.048 |

Against Grabcev et al. (1.0 to 4.5 Aa), Kresch 300K gives 1.032 and GN 80K
1.048.

Below the Bragg cut-off, Palevsky et al. are 5% above Zhitarev and all
models at 100 and 300K (1 to 9% point by point). At 800K they are 4 to
14% above: the curves miss anharmonicity and thermal expansion. Within
about 0.1 Aa of the cut-off the measured edge is smeared by the
resolution (up to a factor 1.8 between data and curves):

![Cold neutrons](results/plots/xs_cold.svg)

Polycrystal (Brown and Bollinger 1958, Havens 1952, Bally 1962, Malik
1970), single crystal with Bragg scattering off (Grabcev et al. 1979) and
ultracold neutrons (Steyerl and Vonach 1972, at 33, 95.5 and 298K). The
polycrystal Bragg peaks of the data are higher than those of the model near
2 and 4 Aa, as expected from texture. Beyond the Bragg cut-off, Bally 1962
(shot aluminium) is 25% above the model and the other data, so it is not
in the validation plots of ncrystal-datalib. The single crystal data
favour the proposal. It lowers Bragg scattering at 293K by 10.4%, 6.4%,
2.1% and 0.9% at 0.5, 1, 2 and 4 Aa:

![Cross sections](results/plots/xs.svg)

The validation plots of ncrystal-datalib also compare the heat capacity
with Phillips 1959 (above 2K), Berg 1968 and Giauque and Meads 1941 up to
310K, and Dickson et al. 2019 on request (from 8.2K, where its lattice
part is known to 10%), with the electronic part of Phillips subtracted
(Morishita et al. 2011 is left out: it adds nothing to these), the msd with Butt
et al. 1988, Chipman 1960 and McDonald 1967 up to 900K, the VDOS with
Kresch et al. 2008 (300K, the other temperatures as extra series, from
8 meV), and the dispersion with Stedman and Nilsson 1966 (300K, 80K
extra) against the branches of GN 300K, Kresch 300K and GN 80K (extra),
each tied to its data file. The own DFPT can not be in that plot: its
branches have no publication to cite, so they are only in the README
plot. The files with the 80K force constants of Gilat and Nicklow, of
Kresch et al. and with own DFPT are extra data files, labelled by source
("Gilat and Nicklow 1966, 80K", "Kresch et al. 2008, 300K", "DFPT
(Quantum ESPRESSO, PBE)"), with reasons giving their numbers. The
summary says with numbers why each lost, the comments of the cold
neutron and single crystal plots give the numbers below, and the header
of the proposed file warns that above room temperature it underestimates
the msd (11% at 485K, 32% at 863K). The slopes of Nicklow and
Young 1966 have no format there yet: the `comment` of the msd plot gives
the numbers and points to the README of the material. The heat capacity
plot stops at room temperature, where Cp is 4.1% above Cv. NIST-JANAF is
not shown: it is an evaluation, and its four values up to 310K (100,
200, 298.15 and 300K) are all covered by the measurements.

EXFOR was searched with `ncdataprep exfor '13-AL-(0|27)\(N,TOT\)' --emax 1`
(EXFOR of 2026-09-08): the other hits are single points, resonance
parameters or data above 1 eV.

Epithermal limit: at 293K the total of the file is 0.094% below the free
atom cross section at 1 eV (0.075% at 1.257 eV, 0.033% at 5.19 eV, 0.009%
at 18.8 eV), while a free gas approaches it from above by recoil
(+0.047% at 1 eV). The cause is the powder Bragg sum. It is 0.9726 of its
incoherent approximation sigma_coh (1-exp(-4k^2 msd))/(4k^2 msd) at all
these energies (an own lattice sum gives 0.9728). There is no coherent
elastic scattering below the first reflection (Q = 2.69 Aa^-1), where the
static structure factor of a crystal is below 1. The deficit is 0.0022 b
at 1 eV. With the incoherent approximation instead, the total is 0.061%
above the free atom at 1 eV, as expected from recoil. The ratio falls
with the msd (0.990 at 20K, 0.947 at 600K), and dcutoff does not change
it. It is physical, not element data and not a bug. Epithermal free cross
sections should be compared with this in mind, after the
neutron-electron correction.

## Open issues

- Adopt the proposed VDOS (Gilat and Nicklow 300K model) for the data
  file, or the GN 80K model, or keep the digitised curve? Numbers in
  Dynamics.
- The Debye-Waller data of Nicklow and Young 1966, Flinn and McManus
  1963, McDonald 1967 and Chipman 1960, the dispersion of Stedman and
  Nilsson 1966 and the DOS of Kresch et al. 2008 are only in figures, and
  were digitised (see Sources).
- Harmonic curves miss the rise of the msd above room temperature (the
  proposal is 32% low at 863K), which one VDOS can not fix.
- ncrystal-datalib has no format for slopes or changes of the msd between
  temperatures, so the data of Nicklow and Young are shown only in a
  README plot.
