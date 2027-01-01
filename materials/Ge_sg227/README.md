# Ge_sg227

A header update with the Materials Project reference (see "Quick fixes" in
`docs/process.md`): the data lines of NCrystal 4.4.6 are kept as they are
(`matutils.with_header`). Germanium has the structure of Si (see
`materials/Si_sg227`).

## Summary

Changes of `results/Ge_sg227.ncmat` against Ge_sg227.ncmat of NCrystal
4.4.6:

- **Header** rewritten in the usual style: title with formula and space
  group, the phase range (melting point 1211K, 938C), the Wyckoff reference
  with its COD address (COD 9008567 is the copy of AMCSD 0011245, so not an
  additional reference), the precision cells it agrees with, mp-32 as
  compatible, a note that the site (0,0,1/2) of the file is equivalent to
  (0,0,0) of the entry, and the VDOS against the measured displacement and
  entropy, against the Materials Project phonons, and the epithermal
  scattering against the measured free atom value. Lines of at most 80
  characters.
- **Data lines unchanged**: cell a=5.65735 Aa, density 5.3288 g/cm3, VDOS.
  No cross section or Bragg edge changes. Hence no `nctest_reason`.

## Review of the existing file

The triage of 2026-12-17 found no physics problem. Its claims were
checked:

- Cell: COD 9011050 (Cooper 1962, 5.65754 Aa at 297.75K), 9011629
  (Smakula and Kalnajs 1955, 5.65745 Aa) and 9011999 (Hom et al. 1975,
  5.65782 Aa) agree within 0.01%. mp-32 (DFT) has 5.6749 Aa (+0.31%).
  Bragg cross sections differ by 0.00 to 0.01% (COD) and 1.40% (mp-32) on
  average (`results/plots/structures.svg`). The Ge entries COD 1563565,
  1563567, 7101738 and 7101739 put Ge on 16c, not 8a (as the triage says):
  not used.
- One site (8a, -43m), so isotropic by symmetry.
- VDOS: digitised by T. Kittelmann from Fig. 3 of Nelin and Nilsson 1972
  (80K), mean energy 24.2 meV, 12% of the modes below 10 meV.
- Melting point: 1211.4K (938.25C, CRC Handbook of Chemistry and Physics),
  1211K in the header.

## Sources

- COD 9008567 (used), 9011050, 9011629, 9011999 (CC0), mp-32 structure
  and phonon DOS (pheasy, CC BY 4.0, Materials Project).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation of
  temperature factors of cubic elements", Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: Table 1, Ge at 293K, B =
  0.57(1) Aa^2 (from Batterman and Chipman 1962, Ludewig 1973 and Ghezzi,
  Merlini and Pace 1967), checked against the page.
- P. Flubacher, A. J. Leadbetter and J. A. Morrison, "The heat capacity
  of pure silicon and germanium and properties of their vibrational
  frequency spectra", Phil. Mag. 4 (1959) 273,
  https://doi.org/10.1080/14786435908233340: Table 5, entropy of Ge at
  298.15K, 7.432(15) cal/(g atom K), checked against the page (CODATA
  gives 31.09(15) J/(K mol)), and Table 2 (p. 279), smoothed Cp from 2.5
  to 300K and Cp - Cv from 90K, transcribed and checked against the page,
  converted with 1 cal = 4.184 J. Stated accuracy 2% at the lowest
  temperatures, 0.5% from 10 to 20K, 0.2% above 20K. The samples (rods of
  59 ohm cm) have a negligible electronic heat capacity: no gamma T.
- L. Koester, K. Knopf and W. Waschkowski, "Neutron interactions with
  germanium isotopes and amorphous and crystalline GeO2", Z. Phys. A 327
  (1987) 129, https://doi.org/10.1007/BF01292400: free atom scattering
  cross section 8.53(2) b at 1.26 and 5.19 eV, from EXFOR
  22046018 (its EN-MIN/EN-MAX columns are not read by `compare.exfor`, so
  the value is compared in `scripts/plots.py` directly).
- EXFOR (`ncdataprep exfor '32-GE-0\(' --emax 10`, EXFOR of 2026-09-08, 18
  subentries): single crystals of Suetomi et al. 1985 (22036002), Grabcev
  et al. 1979 (30528006), Maayouf et al. 1983 (30668003), Fulfaro 1971
  (30231002) and Zhitarev et al. 1981 (41323006, 13 to 21 Aa),
  polycrystals of Suetomi et al. (22036004), Maayouf et al. (30668002)
  and Salama 1983 (30905002). Left out: Palmer 1953, Wu 1947 and Harvey
  1980 (resonance region above 2 eV, where phonons do not matter), Dunning
  1935 and Vertebnyj 1987 (one point each), the derived Maxwellian values
  of Salama 1983, and 22036003, which EXFOR marks as superseded by
  22036004 (the same data, with every value above 10 b ten times too
  small).

## Structure

Unchanged: Wyckoff (1963), a=5.65735 Aa.

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curve is kept. Against the Materials Project phonons (mp-32,
pheasy, DFT) and the measurements:

![VDOS](results/plots/vdos.svg)

| | NCrystal 4.4.6 (Nelin and Nilsson, 80K) | Materials Project mp-32 | measured |
| --- | --- | --- | --- |
| mean energy | 24.2 meV | 22.9 meV | |
| modes below 10 meV | 12% | 22% | |
| msd at 293.15K | 0.00692 Aa^2 (-4.1%) | 0.00840 Aa^2 (+16.4%) | 0.00722(13) Aa^2 (Butt et al.) |
| msd at 20K | 0.00165 Aa^2 | 0.00180 Aa^2 | |
| S at 298.15K | 30.83 J/(K mol) | 32.36 J/(K mol) | 31.10(6) J/(K mol) (Flubacher et al.) |
| phonon energies from S | +1.2% | -5.7% | |

![msd](results/plots/msd.svg)

The curve measured at 80K is about 1% stiffer than the phonons at room
temperature, as expected of the thermal softening of Ge, and gives a msd
4% below the X-ray value (about 3 sigma). This is a small deficit, stated in
the header. The Materials Project phonons are clearly too soft (DFT at a
cell 0.3% too large).

Heat capacity against Table 2 of Flubacher et al., as Cv/(Cp - (Cp - Cv))
- 1 with their Cp - Cv (`results/plots/heatcapacity.svg`):

| T [K] | 2.5 | 5 | 10 | 20 | 50 | 100 | 200 | 300 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kept (Nelin and Nilsson, 80K) | +0.198 | +0.135 | +0.037 | +0.012 | +0.002 | -0.005 | -0.011 | -0.016 |
| Materials Project mp-32 | +0.818 | +0.787 | +0.681 | +0.380 | +0.100 | +0.043 | +0.006 | -0.008 |

The kept curve is within 1.3% from 15 to 240K and 1.4 to 1.6% below from
260 to 300K, consistent with the entropy (phonon energies 1.2% too high at
298K, as expected of a spectrum measured at 80K: Flubacher et al. find
the apparent Debye temperature falling with temperature above about a
third of the Debye temperature, an anharmonic effect). At 2.5 to 10K it is 20 to 4% above (stated
accuracy 2% at the lowest temperatures): Cv there comes from the modes
below about 2 meV, under the first point of the curve (3.77 meV), where
NCrystal extends it as E^2. This part carries little of the msd. The
Materials Project curve is far too soft below 100K.

![Heat capacity](results/plots/heatcapacity.svg)

## Validation

On the validation page (`results/datalib/`):

- total cross sections of single crystals against the file without Bragg
  scattering: from 5 meV to 1 eV, Suetomi et al. 1985 1.004 on average
  (10 to 90% of the points from 0.93 to 1.06), Grabcev et al. 1.050,
  Maayouf et al. 1.078. Zhitarev et al. (13 to 21 Aa, below the Bragg
  cut-off, where absorption dominates) 1.007. Fulfaro 1971 (1.073) on
  request: measured along the (111) direction only, with points up to 33%
  high where Bragg reflections remove neutrons, and otherwise as Maayouf
  et al.
- polycrystals: Suetomi et al. (EXFOR 22036004) 0.894 on average
  (extinction in large grains, Bragg edges at the right energies: EXFOR
  describes a rod and powders of three grain sizes without saying which
  sample the data are of, and their calculation fits best with 74 micron
  grains), Maayouf et al. 1.146 (and twice the curve below 4 meV, near the
  Bragg cut-off at 1.92 meV). On request: the powder of Salama 1983 (0.75,
  from 0.25 to 0.95 below 0.1 eV).
- msd: Butt et al. 1988 at 293K. Heat capacity: Flubacher et al. 1959,
  Table 2, 2.5 to 300K. Entropy: Flubacher et al. 1959 at 298.15K.
- the Materials Project VDOS as an extra data file, with its reason.
- the VDOS (no measured spectrum in numbers).

![EXFOR](results/plots/xs_exfor.svg)

Above 1 eV: the scattering cross section of the file at 1.26 and 5.19 eV is
8.36 b, 1.9% below the 8.53(2) b of Koester et al. 1987. Neutron-electron
scattering accounts for about 1.0% of this (2 Z |b_ne| / b,
`docs/sources.md`). The remaining 0.9% (0.08 b, four times the stated
uncertainty) is a difference between the measurement and the scattering
lengths of NCrystal (b_coh 8.185 fm, sigma_inc 0.18 b), outside the scope
of a data file. Not on the page, since the EXFOR entry has no plain energy
column.

Missing: the temperature dependence of the msd, and a measured VDOS in
numbers.
`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

None for a header-only pass.
