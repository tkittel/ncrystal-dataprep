# Bi_sg166

## Summary

Bi_sg166.ncmat is used for single crystal filters of cold neutrons. Against
the file of NCrystal 4.4.6, the proposed file (`output/Bi_sg166.ncmat`)
changes:

- VDOS: below 3.0 meV the curve of Keinert et al. 1992 is replaced by the
  Debye limit of the heat capacity measured by Cetas et al. 1969 (Debye
  temperature 120 K at 0 K) up to 2.1 meV, joined by a straight line to the
  curve at 3.0 meV. 2.1 meV is fitted to the heat capacity measured from 1
  to 30 K (2.2% rms, from -3.6 to +7.8%, against the stated accuracy of
  0.5%). The mean squared displacement (msd) then agrees with
  the single crystal X-ray Ueq of Wei et al. 2019 within 1.6% (298 K) and
  0.8% (100 K), without having been fitted to it. The curve of NCrystal
  4.4.6 gives 18 and 20% too much, and its heat capacity is 87% too high at
  2 K. Above 3.0 meV the curve keeps its shape (scaled by 1.009 so that
  the whole has unit area).
- uij added, shape from Wei et al. 2019 at 298 K (U33/U11 = 0.845).
- Header: phase range (melting point 544.55 K instead of "0 to 500K"),
  VDOS reference (Keinert et al. 1992 in Kerntechnik 57, with DOI, not
  "1987"), mp-23152 cited (the header said no Materials Project entry
  matches), "Structure converted from:", and a statement of the incoherent
  approximation limit below the Bragg cut-off, with numbers.
- Format: NCMAT v8 with `@ATOMSITES` (NCrystal 4.4.6 has v5 with the six
  positions listed), as in the NCrystal development sources.

`results/Bi_sg166.ncmat` has the same header changes and uij with the
VDOS curve of NCrystal 4.4.6, until the VDOS is decided.

The main limit of the file for its main use is not the VDOS: below the
Bragg cut-off (7.9 Aa) NCrystal's incoherent approximation gives 2.0 times
the inelastic cross section measured on polycrystals at 300 K (1.6 at
100 K, 1.8 at 500 K), and all VDOS candidates give ratios within 10% of
each other at 300 K (1.96 to 2.15, 13% at 100 K).

## Review of the existing file

- The VDOS curve is Fig. 3 of Keinert, Kaefer and Mattes, Kerntechnik 57
  (1992) 233, https://doi.org/10.1515/kern-1992-570412 (cited as 1987 in
  the file), an average they derived from the phonon spectra compiled by
  W. Kress (Physik Daten 26-1, Fachinformationszentrum Karlsruhe, 1987).
  Their table of effective temperatures (77, 293.6, 500 K: 88.87, 296.85,
  501.91 K) matches what NCrystal gives for the file (88.85, 296.85,
  501.91 K), so the file has their curve.
- Below 2 meV the curve lies above the Debye limit of the measured heat
  capacity: linear in E from 0.2 to 0.8 meV (5.2, 2.6, 1.7 and 1.3 times
  the limit at 0.2, 0.4, 0.6 and 0.8 meV), then rising faster than E^2,
  to 1.5 times the limit at 1.0 meV and 1.8 to 2.0 times from 1.4 to
  2 meV. The linear part gives the excess msd, the factor of about 2 near
  2 meV the excess heat capacity at 2 to 8 K. Its heat capacity is
  +207% (1 K), +87% (2 K), +43% (4 K), +32% (5 K), +11% (8 K), +5% (10 K)
  against Cetas et al. 1969, and within 1% from 15 to 30 K.
- msd at 100 and 298 K: 0.00764 and 0.02227 Aa^2, against the Ueq
  0.00636(14) and 0.01890(12) of Wei et al. 2019 (+20%, +18%).
- Keinert et al. give Debye-Waller integrals (I_DW/M 2.55, 9.31 and 15.83
  1/(eV u)) which correspond to msd 0.00533, 0.01947 and 0.03308 Aa^2, 11%
  below those of the same curve in NCrystal (0.00598, 0.02194, 0.03729).
  Their integral is reproduced when the curve is cut below about 0.4 meV
  with no E^2 extension: the low-energy end decides the msd.
- Header: phase range "0 to 500K" (Bi melts at 544.55 K, 271.4 C, Wei et
  al. 2019), the VDOS reference year, and the claim that no Materials
  Project structure matches (mp-23152 does).

## Sources

Inputs are listed in `input/provenance.json` (fetched by `scripts/fetch.py`).

- Structure: Cucka and Barrett, Acta Cryst. 15 (1962) 865,
  https://doi.org/10.1107/S0365110X62002297, COD 2310889 (room
  temperature, a 4.546, c 11.862 Aa, z 0.23389), kept. Also COD 5000215,
  9008576, and Wei et al. 2019 (COD 7123351 at 100 K, 7123352 at 298 K:
  a 4.5481, c 11.8600 Aa, z 0.23391). mp-23152 (PBE): a 4.538 Aa (-0.2%),
  c 12.308 Aa (+3.8%, as usual for PBE in this layered structure), z 0.2320.
- Heat capacity: Cetas, Holste and Swenson, Phys. Rev. 182 (1969) 679,
  https://doi.org/10.1103/PhysRev.182.679, Tables III, IV (1 to 30 K) and
  VI (Debye temperature at 0 K: 120.4 Phillips, 120.6 Taylor, 123.4 Cetas
  et al., and 120.5 K from Table III at 1 K). Anderson, J. Am. Chem. Soc.
  52 (1930) 2720, https://doi.org/10.1021/ja01370a019, Tables II (60 to
  298 K) and III. NIST-JANAF has no Bi table.
- Displacements: Wei, Dubceac, Petrukhina and Dikarev, Chem. Commun. 55
  (2019) 5717, https://doi.org/10.1039/C9CC02820J (uij in the CIF files).
- Phonons: Yarnell, Warren, Wenzel and Koenig, IBM J. Res. Dev. 8 (1964)
  234, https://doi.org/10.1147/rd.83.0234, Table 1 (trigonal axis, 75 and
  300 K) and Table 2 (interplanar force constants fitted to it). Their
  abstract gives 1.89, 1.12 and 2.03 (1e13 rad/s, at 75 K) for the zone
  centre LO, zone boundary LA and LO modes, where Table 1 has 1.90, 1.13
  and 2.04 (Table 1 used). Smith, Lattice dynamics of bismuth, Los Alamos report LA-3773
  (1967), https://doi.org/10.2172/4497956 (free at OSTI), Tables 1, 8, 9
  (binary axis and Gamma-X at 75 K), 12 and 13 (force constant models).
  Mao et al., Phys. Rev. Mater. 9 (2025) 125403, https://doi.org/10.1103/6487-2cfr
  (accepted manuscript free at OSTI 3009254): inelastic neutron scattering
  from 2 to 480 K, phonons soften by about 5% from 2 to 300 K. Energies only
  in figures, not used (no values read off figures).
- Total cross sections from EXFOR (see Validation).
- All tables were transcribed as printed and checked against the pages.
  Anderson's Table II has a row printed "63.4 4.851" between 64.7 and
  71.1 K. It is kept as printed in `input/`, and left out of the plots: its
  heat capacity fits 68.4 K (4.93 interpolated) rather than 63.4 K (4.72).
- Not available: phonondb has no entry for mp-23152, and the Materials
  Project has no phonons of Bi. Diaz-Sanchez, Romero and Gonze, Phys. Rev.
  B 76 (2007) 104302, https://doi.org/10.1103/PhysRevB.76.104302 (DFT with spin-orbit coupling) give interatomic force
  constants without the longitudinal-transverse coupling terms, not enough
  for a VDOS. An own DFPT calculation (two atoms, spin-orbit coupling) was
  not made.

## Structure

Kept: Cucka and Barrett (COD 2310889), which agrees with Wei et al. 2019 at
298 K within 0.05% in a and c and 0.0002 in z. The site (6c, 3m) has
U22 = U11, U12 = U11/2, U13 = U23 = 0.

uij: the only measured ones are those of Wei et al. 2019, single crystal
X-ray (Mo K alpha, mu 124 /mm, numerical absorption correction,
transmission 0.4 to 5%, R 0.010 to 0.012):

| T | U11 | U33 | Ueq | U33/U11 | anisotropy |
|---|-----|-----|-----|---------|------------|
| 100 K | 0.00718(15) | 0.00472(18) | 0.00636(14) | 0.657 | 0.387 |
| 298 K | 0.01993(13) | 0.01684(15) | 0.01890(12) | 0.845 | 0.163 |

Both are above the Debye temperature (about 100 to 120 K) where, in the
harmonic approximation, the shape hardly changes with temperature (and
zero-point motion would make it more isotropic at 100 K, not less), so the
two shapes disagree. The shape of 298 K is used: there the displacements
are three times larger, so an error of the absorption correction of the
same size in Aa^2 changes U33/U11 three times less, and 298 K is where the
file is mostly used. The Ueq agree with each other as Debye models (105.0
and 106.2 K). Smith's force constant models give U33/U11 0.60 at both
temperatures, but their in-plane longitudinal branches are up to 39% too
soft (Dynamics), which makes U11 too large, so they do not decide.
The shape matters little: against isotropic displacements, the coherent
elastic cross section at 293.15 K changes by 0.13% rms (0.33% at most)
with the shape of 298 K, 0.48% (1.52%) with that of 100 K. A neutron
measurement of the displacements of Bi exists (Fischer, Sosnowska and
Szymanski, J. Phys. C 11 (1978) 1043,
https://doi.org/10.1088/0022-3719/11/6/011) and was not checked.

In the file the uij are those of the CIF at 298 K, with U12 = 0.009965
(CIF 0.00996(6)) so that U12 = U11/2 holds with the digits of U11.

With the proposed VDOS, the file gives U11 0.01961, U33 0.01657 Aa^2 at
298 K (Wei et al. 0.01993, 0.01684) and 0.00676, 0.00571 at 100 K
(0.00718, 0.00472).

## Dynamics

![VDOS](results/plots/vdos.svg)

Candidates (numbers from `scripts/plots.py`, msd against Wei et al. 2019,
heat capacity against Cetas et al. 1969 with gamma T removed, inelastic
part below the Bragg cut-off against Hughes and Palevsky 1953 at 300 K):

| VDOS | msd 100 K | msd 298 K | Cv 2 K | Cv 5 K | Cv 20 K | below cut-off |
|------|-----------|-----------|--------|--------|---------|---------------|
| Keinert et al. 1992 (NCrystal 4.4.6) | +20.1% | +17.8% | +87% | +32% | 0% | 2.02 |
| proposed: Keinert et al. with Debye limit below 2.1 meV | +0.8% | -1.6% | 0% | +3% | -2% | 1.96 |
| Debye model of 105.0 K (fitted to the msd at 298 K) | +2.3% | -0.1% | +46% | -11% | +14% | 2.08 |
| Smith 1967, 4NN axially symmetric model | +31.1% | +28.9% | +100% | +52% | +16% | 2.15 |
| Smith 1967, 2NN Born-von Karman model | +34.3% | +32.0% | +109% | +62% | +19% | (no file) |

- Construction of the proposed curve (`scripts/produce.py`): on the grid
  of the file (0.2 to 17.6 meV), the Debye limit 3E^2/(k 120K)^3 up to
  e_a, a straight line to the curve of Keinert et al. at e_b = 3.0 meV,
  and that curve above, scaled so that the whole has unit area (by
  1.009). e_a was scanned from 1.0 to 2.9 meV against the 38 heat
  capacities of Cetas et al. (1 to 30 K): 2.1 meV gives 2.2% rms (7.8% at
  most, at 1 K), 2.0 and 2.2 meV give 2.9 and 3.1%. The heat capacity
  is NCrystal's, with the curve linear between the points of the 0.2 meV
  grid: at 1 K (kT 0.086 meV) this raises it by 4.3% above that of an
  exact E^2 law, and the file gives an equivalent Debye temperature of
  118.3 K at 1 K and 119.0 K at 2 K. Against Cetas et al. the proposed
  curve is +7.8% (1 K), +4.4% (1.5 K), 0.0% (2 K), -3.6% (3 K), +3.4%
  (6 K), -2.1% (13 to 16 K) and -0.1% (30 K). So its Cv lies above the
  measured Cp, beyond the stated accuracy of 0.5%, at 1 to 1.5 K and
  4 to 8 K. At 1 K the electronic term matters: with gamma 7 or
  51 uJ/(K^2 mol) (Table VI) instead of 29, the deviation is +5.7 or
  +10.1%. e_b from 2.4 to 3.4 meV changes
  the msd at 298 K by less than 0.2%. 120 K is the Debye temperature at
  0 K of Phillips and Taylor as quoted in Table VI of Cetas et al. (120.4,
  120.6 K) and of their Table III at 1 K (120.5 K). Their own fit from 1.1
  to 2 K gives 123.4 K, with which the heat capacity at 1 to 2 K would be
  8% lower.
- The msd was not used to make the curve, so its agreement with Wei et
  al. (within 1.6%) is an independent test. The Debye model of 105.0 K is
  fitted to it and agrees as well, but fails the heat capacity (+54% at
  1 K, -28% at 8 K, +22% at 30 K) and has no phonon structure.
- Smith's force constants (`scripts/bifc.py`, written for the two-atom
  rhombohedral cell from the geometry of Smith's Table 6 and the matrices
  of Tables A-1 and A-2, neighbours of the second atom by inversion) were
  fitted by Smith to the trigonal branches of Yarnell et al. only. They
  reproduce those (4NN: 4.1% rms, 2NN: 10.4%), but are 15.9% (4NN) and 19.0% (2NN) from the phonons measured
  along the binary axis, and 14.7%, 13.9% along Gamma-X. The longitudinal
  acoustic branch along the binary axis is up to 39% too low. Smith
  states that neither model fits these directions. Their VDOS is too soft
  (msd 29 to 34% too large), so they are not candidates, only the most
  direct test of what a force constant model fitted to part of the
  measured phonons gives.
- Interplanar force constants of Yarnell et al. (Table 2, three sets for
  each branch pair and temperature): with the dispersion of their Fig. 4,
  every set gives the frequencies of Table 1 within 0.7 to 1.7%, and the
  three sets of a case agree within 0.03% (optic) and 0.74% (acoustic),
  "identical fits" as stated. The table is consistent. These constants
  describe the trigonal direction only, so they give no VDOS.
- Top of the curves: the highest measured phonon is at 13.56 meV (LO
  along Gamma-T at z=0.7, 75 K, and 12.51 meV along the binary axis
  and Gamma-X). The curve of Keinert et al., and so the proposed one, runs to
  17.4 meV with 4.0% of the modes above 13.56 meV. The measured directions
  need not hold the highest modes, and the compiled curve is broadened.
  Without that part (the rest scaled to unit area) the msd would rise by
  3.5% (100 K) and 3.6% (298 K), to +4.3% and +1.9% against Wei et al.,
  and Cv by 3.9% at 20 K and 1.0% at 60 K, within the margins of the
  comparison: the proposal stands.
- Heat capacity from 60 to 298 K: the proposed curve is within -4.0 to
  +1.8% of Anderson 1930 (his values scatter by about 2%). Cp - Cv is
  about 1% at 298 K (alpha_V about 40e-6/K, bulk modulus 31 GPa).
- Entropy: no measured absolute entropy is tabulated in the papers at
  hand. Anderson's S298 = 12.4(3) cal/(K mol) rests on a Debye
  extrapolation of 147 K below 56.2 K (3.13 cal/(K mol)), far stiffer than
  the measured heat capacity there, so it is not used. His measured part,
  S(298.1 K) - S(56.2 K) = 9.31 cal/(K mol) = 38.95 J/(K mol), against the
  harmonic 38.40 (proposed) and 38.43 (Keinert et al. alone): -1.4%, as
  expected from the softening of the phonons with temperature (about 5%
  from 2 to 300 K, Mao et al. 2025, -3R x 0.05 = -1.2 J/(K mol) at most at
  298 K). S(30 K) from Cp/T of Cetas et al. is 7.727 J/(K mol), against
  7.646 (proposed, -1.0%) and 7.900 (Keinert et al. alone, +2.2%).
- Trade-offs: a single harmonic VDOS can not follow the softening of about
  5% from 2 to 300 K (Mao et al. 2025). The low-energy end is fixed at
  0 K (heat capacity at 1 to 30 K), the rest is a room temperature
  compilation. The msd at 100 and 298 K agree within 1.6%, so the effect on
  Bragg intensities is below the uncertainty of the measured Ueq.

![Heat capacity](results/plots/heatcapacity.svg)

![msd and uij](results/plots/msd.svg)

![Dispersion](results/plots/dispersion.svg)

## Validation

Total cross sections (`scripts/plots.py`, input EXFOR files):

- Polycrystals below the Bragg cut-off, Hughes and Palevsky 1953 (Phys.
  Rev. 92 (1953) 1206, https://doi.org/10.1103/PhysRev.92.1206, EXFOR 12243002 at 300 K, 12243005 at 100 and
  500 K), from 9 Aa (clear of the edge at 7.9 Aa): 0.54 to 0.98 b at
  300 K, against 0.76 to 1.40 b (proposed), 0.79 to 1.42 b (Keinert et al.
  alone). The inelastic part (total minus absorption) is 1.96 times the
  measured one at 300 K (median 2.00), 1.64 at 100 K and 1.84 at 500 K
  (Keinert et al. alone: 2.02, 1.71, 1.89, Debye 2.08, 1.77, 1.95, Smith
  4NN 2.15, 1.85, 2.00). This is the incoherent approximation for a
  coherent scatterer (sigma_inc about 0.008 b): in a polycrystal below the
  cut-off, coherent one-phonon scattering is limited by momentum
  conservation, which the incoherent approximation ignores.
- The sample of Hughes and Palevsky did not scatter as a powder. At the
  edge of the 012 reflection (6.56 Aa) the polycrystal curve rises by
  7.4 b, their cross section by 0.15 b at 300 K and 0.35 b at 100 K. From
  4.5 to 6.4 Aa they measured 1.0 to 2.1 b, against 5 to 9.5 b for a
  polycrystal (and 0.3 to 0.8 b without Bragg scattering), and from 6.6
  to 7.9 Aa, where only the weak 003 and 101 reflections remain, 9 to 25%
  below the polycrystal curve. So their sample was a single crystal or a
  few large grains (EXFOR gives no sample details, and the paper, about
  the absorption cross section, is not held). Below the cut-off this makes
  no difference in NCrystal, and the single crystal of Rustad et al. shows
  the same excess. Egelstaff 1953 (powder, shot, cast) shows the full
  Bragg scattering. The plot is titled "cold neutrons" and its comment says
  this.
- Single crystals (bragg=0 curves): Rustad et al. 1965 (EXFOR 12675002,
  297 K) below 1.3 meV 0.55 to 0.70 b against 0.71 to 0.87 b (same limit),
  above 2 meV peaks from Bragg reflections of the crystals. At 77 K
  (12675003) the lowest values, 0.30 to 0.35 b from 1.2 to 2.1 meV, are
  15 to 35% above the curve, and from 0.57 to 6.9 meV measured/calculated
  is 1.80 on average (NCrystal 4.4.6: 1.63). Grabcev et al. 1979 (EXFOR 30528008): at
  297 K measured/calculated 0.89 to 1.70 (proposed) and 0.83 to 1.47
  (Keinert et al. alone) from 2.3 to 84 meV, scattered by Bragg peaks,
  at 80 K 1.18 to 1.59 (0.99 to 1.34). With its smaller msd the proposed
  file gives 7 to 16% less inelastic scattering at 80 K. Whether the
  excess at 80 K is residual Bragg scattering or coherent effects is not
  decided by these data. EXFOR 30528008 holds both temperatures in one
  subentry, which ncrystal-datalib can not show yet.
- Epithermal: NCrystal gives 9.07 b from 0.3 to 10 eV, 2.0% and 2.3%
  below Waschkowski and Koester 1976 (EXFOR 20603008) at 1.26 and
  5.19 eV, and 2.3% below Koester et al. 1988 at 18.8 eV (EXFOR 22104004).
  NCrystal's coherent scattering length 8.532 fm is measured at zero
  momentum transfer and includes the neutron-electron scattering, which
  the free cross section at eV energies lacks: 2 Z |b_ne| / b = 2 x 83 x
  1.32e-3 / 8.532 = 2.6%. Koester et al. 1995 (Phys. Rev. C 51 (1995) 3363,
  https://doi.org/10.1103/PhysRevC.51.3363) derive b_ne from exactly this
  difference. Not a matter of this file.

Validation plots for ncrystal-datalib (`results/datalib/`, checked with
`ncdatalibtool check`): total cross sections of polycrystals with cold
neutrons, of single crystals and with epithermal neutrons, heat capacity,
msd, uij, VDOS (no measured spectrum as numbers), dispersion. No entropy
plot (no measured absolute entropy). Not shown, as ncrystal-datalib can not
read them yet: EXFOR 30528008 (two temperatures in one subentry), 22104004
(column EN-RSL-FW) and 22716006 (ASSUM and MISC columns).

## Open issues

- The incoherent approximation below the Bragg cut-off (factor 1.6 to 2.0
  on the inelastic cross section) is the main limit for filters. It needs
  coherent inelastic scattering in NCrystal, or a measured cross section.
- Shape of the uij: the two X-ray shapes of Wei et al. disagree (0.845 at
  298 K, 0.657 at 100 K). The neutron measurement of Fischer et al. 1978
  was not checked. The effect on cross sections is at most 1.5%.
- The phonons soften by about 5% from 2 to 300 K (Mao et al. 2025), which
  no single VDOS follows.
