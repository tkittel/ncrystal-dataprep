# Mg_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Mg_sg194.ncmat` against Mg_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  923K (melting point, NIST-JANAF Mg-002).
- Structure: one reference, COD 9008506 (Wyckoff 1963, the same entry as
  AMCSD 0011183, which 4.4.6 cited twice, once as "Additonal reference"),
  with the source of its cell: Straumanis, J. Appl. Phys. 20 (1949) 726,
  Table VI at 25C (3.20280, 5.19983 kX, times 1.00202 gives the cell of
  the file, 3.20927, 5.21033 Aa). Compatible: COD 9012001 (Straumanis
  1949) and mp-153.
- VDOS: the Mg section of Landolt-Boernstein III/13A (Schober and
  Dederichs, pp. 82-86, DOI 10.1007/10201666_26), instead of the volume
  with editors and ISBN.
- Notes with numbers: msd at 300K against Pathak and Desai 1981 and Gopi
  Krishna and Sirdeshmukh 1998, heat capacity against NIST-JANAF at 100K,
  why the site is isotropic. Lines within 80 characters.

The heat capacity and entropy adopted by Alcock et al. 1993 below 298.15K
(Table 3-7) test the VDOS from 5K (section "Heat capacity below
298.15K"). The phonons of mp-153 fit them better from 30 to 100K, the
curve of the file at room temperature (entropy, msd), where the file is
used, so the file stays as it is.

## Review

Triage (`triage.json`) found no physics problem, checked here:

- Cell and density (1.7369 g/cm3) are those of Straumanis 1949 at 25C.
  mp-153 (DFT) is 1% smaller, same pattern (`plots/structures.svg`).
- VDOS (290K, 4.1 to 30.2 meV, mean 20.7 meV): Cv at 100, 200, 298.15K
  15.75, 22.02, 23.56 J/(K mol) against NIST-JANAF Cp 15.76, 22.72, 24.87,
  less gamma T with gamma 1.265 mJ/(K^2 mol) (Alcock, Chase and Itkin,
  J. Phys. Chem. Ref. Data 22 (1993) 1): +0.7%, -2.0%, -3.8%. Entropy at
  298.15K within 0.6%. Own phonopy run on the mp-153 force constants
  (`scripts/phonons.py`, no imaginary modes): msd at 293.15K 0.01477 Aa^2
  against 0.01551 (file 5% larger), Cv 15.39, 21.86, 23.48.
- Debye-Waller factors: Pathak and Desai, phys. stat. sol. (a)
  64 (1981) 741, Table 2, B 1.278 Aa^2 at 300K, equal along a and c (file
  1.251, -2.1%). The whole table (300 to 900K, B_a, B_c and their mean,
  transcribed and checked against the page) shows B/T rising by 57% from
  300 to 900K (B_c 2.8% above B_a at 900K), while a harmonic crystal keeps
  it nearly constant. The file (phonons of 290K, cell of room temperature,
  at all temperatures) gives 0.979, 0.927, 0.855, 0.780, 0.725, 0.667 and
  0.606 of their mean B at 300 to 900K in steps of 100K: it can not follow
  the softening and thermal expansion of Mg on heating, which a fixed VDOS
  in NCrystal can not describe. Not changed in a header-only pass. Gopi Krishna and Sirdeshmukh, Acta Cryst. A54 (1998) 513,
  Table 1, recommend B_a 1.34, B_c 1.58, mean 1.42 Aa^2 at 295(3)K (file
  1.232, -13%), from older X-ray studies, without uncertainties. The
  model of Sears and Shelley 1991 (1.86 at 300K, from the 1964 model
  spectrum of Young and Koppel) is far above all and inconsistent with
  Cp, as the triage said. The file is kept: it fits Cp at 100K and the
  most precise B.
- Anisotropy: Pathak and Desai equal at 300K, Gopi Krishna 18% larger
  along c, mp-153 5% smaller along c (0.047, below 0.05). With either
  shape the Bragg cross section changes by under 0.1% on average, the
  total by under 0.25% (293.15K). No uij added.

## Heat capacity below 298.15K

Against the values adopted by Alcock, Chase and Itkin 1993 (Table 3-7,
p. 31, `input/alcock1993_table3-7.csv`, checked against the page), less
gamma T (1.265(10) mJ/(K^2 mol)). The table comes from Eqs. 3-1 to 3-4:
gamma and Debye temperature 403(4)K of Rayne 1958 (1.5 to 4K) below 4K, a
fit to Smith 1955 (mostly) and Craig et al. 1954 from 4 to 20K, and fits
to Craig et al. 1954 (smoothed values, 12 to 320K, no uncertainty given,
agreeing within 0.5% with the hydrogen-free sample of Mannchen and
Bornkessel 1959) from 20 to 100 and 100 to 298.15K. The fits do not join
smoothly: Cp jumps by 10% at 20K (0.3592 and 0.396 J/(K mol)), 0.1% at
100K, 0.2% at 298.15K, so the rows at 20 to 30K (Cv/T^3 of 25K falls
below both neighbours) are uncertain by about 10%. H-H0 at 5K is printed
0.020 J/mol, the equations give 0.0208 (S is not affected). Alcock et
al. give 0.2 J/(K mol) for S(298.15K) (0.6%, 0.8% in phonon energies).
NIST-JANAF Mg-002 is within 0.7% in Cp and 0.5% in S at 100 and 298.15K.

Cv against Cp - gamma T, mean over the rows (range in brackets):

| Data | T [K] | Mg_sg194.ncmat (NCrystal 4.4.6) | mp-153 (DFT, phonopy) |
| --- | --- | --- | --- |
| fit to Smith 1955 | 5 to 20 | -11% (-16 to -8%) | -14% (-25 to -6%) |
| near the join at 20K | 20 to 30 | +5% (-3 to +13%) | +5% (-1 to +12%) |
| fit to Craig et al. 1954 | 30 to 100 | +2.6% (+1.0 to +4.1%) | -1.0% (-2.3 to +0.8%) |
| fit to Craig et al. 1954 | 100 to 298.15 | -1.5% (-3.4 to +1.4%) | -2.4% (-3.8 to -0.9%) |

Entropy S/(S - gamma T) - 1, and the change of the phonon energies it
implies (positive: the measured energies are higher):

| T [K] | 20 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- |
| S, file | -7.0% | +2.8% | +2.5% | +0.8% | -0.2% |
| phonon energies, file | -2.0% | +1.0% | +1.5% | +0.8% | -0.2% |
| S, mp-153 | -5.9% | -0.6% | -0.8% | -1.3% | -1.8% |
| phonon energies, mp-153 | -1.7% | -0.2% | -0.5% | -1.4% | -2.5% |

Debye temperature at 0K: 405K for the E^2 fill of the file (grid from
4.1 meV), 418K for mp-153 (sound velocities of its force constants, at
its cell 1% smaller), 403(4)K measured by Rayne 1958.

![Heat capacity and entropy against Alcock et al. 1993](results/plots/calorimetry.svg)

What it means:

- Cp - Cv = T V beta^2 K_T (expansion of NBS Monograph 29, bulk modulus
  34.1 GPa of Naimon 1970) is 0.1% of Cp - gamma T at 50K, 0.7% at 100K,
  2.1% at 200K and 3.4% at 298K. It is not removed in the table and plots.
  Removed, the file is +1.4 to +4.3% at 30 to 100K and 0.0 to +2.1% at 100
  to 298K, mp-153 -2.3 to +0.9% and -0.6 to -0.2%: the ranking stays.
- 5 to 15K: both curves follow the T^3 law of Rayne (Debye temperatures
  405 and 418K against 403(4)K), while the fit to Smith lies 19% and 11%
  above it at 5 and 10K (its Cv/T^3 rises by 15% from 4 to 5K). The lattice
  part is only 41% of Cp at 5K, so an error of 3% in Cp, or the
  uncertainty of gamma (1.1% of the lattice part at 5K), moves it a lot.
  This range does not tell the curves apart. The mp-153 curve, smeared by
  0.05 THz, has spurious modes below 1.5 meV (Cv/T^3 rises below 4K).
- 30 to 100K, where Cp - Cv is small: the file is 1.0 to 4.1% above the
  measured Cp, so its low energy phonons are too soft by about 1% there
  (the excess is a lower bound of the error). mp-153 is within 2.3%.
- Room temperature: the entropy implies phonon energies 0.2% below those
  of the file (within 0.8%) and 2.5% below those of mp-153. The msd of
  mp-153 is 5% below that of the file, which is 2% below Pathak and Desai
  1981 at 300K. So the file fits where it is used, mp-153 at 30 to 100K:
  as for a VDOS of 290K, one curve can not fit both ends.

## Sources

COD 9008506, 9012001 (CC0), mp-153 structure and force constants (CC BY
4.0), NIST-JANAF Mg-002, EXFOR (see `input/provenance.json`), and the
publications cited in the header and validation. For Cp - Cv:

- R. J. Corruccini and J. J. Gniewek, "Thermal expansion of technical
  solids at low temperatures", NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29: Table 2.1 (p. 5), mean linear
  expansion coefficient of Mg from 10 to 300K (from Ebert 1928, Goens and
  Schmid 1936 and Head and Laquer 1952, values up to 70K Grueneisen
  estimates).
- E. R. Naimon, "The second and third order elastic constants of
  magnesium", report COO-1198-756, University of Illinois (1970),
  https://www.osti.gov/servlets/purl/4103605: Table 5 (p. 18), isothermal
  linear compressibilities at 25C, 0.962e-12 and 1.006e-12 cm^2/dyn,
  bulk modulus 1/(2 K1 + K3) = 34.1 GPa (used at all temperatures).

## Validation data (`results/datalib/`)

- Total cross sections: Koester and Knopf 1979 (21660014, within 0.3% at
  1.26 and 5.19 eV), Rainwater et al. 1948 (11145004, read from a curve
  in BNL-325), Rayburn and Wollan 1965 (11026008), Singh et al. 1974
  (10500008, on request, 5 to 9% above at 4 to 37 eV). Palevsky 1955
  (11782003) below the Bragg cut-off at 298K (+0.7% median), 101K (+11%)
  and 781K (+6.5%) on request (`plots/xs_cold.svg`). Steyerl (20582002,
  ultracold neutrons) not shown.
- Heat capacity and entropy: Alcock et al. 1993 (Table 3-7, 5 to
  298.15K) and NIST-JANAF Mg-002 (from 100K), evaluations shown as
  calculated, with gamma from Alcock et al. 1993 (studies 1.224 to 1.360
  mJ/(K^2 mol)).
- Debye-Waller factors: Pathak and Desai 1981 (mean of B_a and B_c, 300
  to 900K, B_a and B_c separately in `plots/msd.svg`), Gopi Krishna and
  Sirdeshmukh 1998.
- Missing: the measured Cp behind the adopted values (Smith 1955 only in
  figures, Craig et al. 1954 smoothed values in Table 3-15 of Alcock et
  al.), which would replace the evaluation in the plots.

## Open issues

- Keep the file although mp-153 fits the heat capacity better from 30 to
  100K (question in `open.json`).
- The conflicting room temperature B (1.278 and 1.42 Aa^2) is stated in
  the header.
- Above room temperature the B of the file falls below Pathak and Desai
  1981 (39% at 900K), as for any fixed phonon spectrum of a strongly
  anharmonic metal: shown on the validation page, not changed.
