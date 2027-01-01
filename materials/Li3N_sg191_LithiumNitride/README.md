# Li3N_sg191_LithiumNitride

## Summary

- **Structure unchanged** (Kawada et al. 1986, COD 1544904, neutron at
  20C: a=3.652, c=3.866 Aa).
- **No uij** (unchanged): the displacements are anisotropic and the
  calculated ones unreliable (both calculations have unstable modes, see
  Structure). The X-ray values of Schulz and Schwarz 1978 are
  precise (1-4%) and give the shape of both Li sites (N is isotropic).
  **Decision for the maintainer**: add uij for Li1 and Li2 from them (see
  `open.json`).
- **Header**: phase range corrected ("0 to 1000K" -> up to the melting
  point near 1086K), DOI added, COD 4311893 (a by-phase in a study of
  Li-Cr oxide nitrides) and mp-2251 (volume -2.6%) dropped from the
  compatible entries, COD 4002499 added, dead phonondb address, tool name
  and OCLIMAX authors fixed, notes on the dynamics and on the missing uij.
- **VDOS curves unchanged**, and no replacement proposed: the NIMS
  phonondb entry and the Materials Project calculation give nearly the
  same curves, from the same kind of unstable calculation. Decision for
  the maintainer: keep the file as it is
  (`output/Li3N_sg191_LithiumNitride_phonondb.ncmat` has the NIMS
  phonondb curves for comparison only).
- The measured phonons (Kress et al. 1980) are all stable. The unstable
  mode of the calculations is the silent B2g mode (Li at 1/3,2/3,0 along
  c), whose branch near Gamma gives most of the calculated U33 of that Li
  (2.3 times the X-ray value) and so a Li msd 22% above the X-ray value
  (twice the neutron value of Kawada et al., which has few reflections).
  It also gives too much weight to low phonon energies: the harmonic Cv of
  the curves is up to 90% above the Cp measured by Osborne and Flotow
  1978 near 12K (apparent Debye temperature 530K, measured 654K), 49% at
  30K, 25% at 50K and 5% at 100K. The calculated elastic constants are
  within 9% of the measured c44 and 12 to 28% above c11, c33, c66. Header
  notes this.

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Li-N [Aa] | Bragg, mean diff. to COD 1544904 |
| --- | --- | --- | --- | --- | --- |
| COD 1544904 (Kawada 1986, neutron, 20C), old file | 3.652 3.866 | 44.65 | 1.2952 | 1.933, 2.108 | |
| COD 4002499 (Gregory et al. 2002, neutron powder) | 3.6576 3.8735 | 44.88 | 1.2682 (Li2 0.96) | 1.937, 2.112 | 1.49% |
| COD 4311893 (Cabana et al. 2004, by-phase) | 3.6768 3.8805 | 45.43 | 1.2730 | 1.940, 2.123 | 2.09% |
| mp-2251 (relaxed) | 3.6097 3.8546 | 43.50 | 1.3296 | 1.927, 2.084 | 2.77% |
| new file | 3.652 3.866 | 44.65 | 1.2952 | 1.933, 2.108 | 0.15% |

(The comparison uses COD 1544904 with the U33 of the paper, see below.)

Review findings, checked:

- msd about twice the room temperature neutron values: confirmed for Li
  against Kawada et al. (0.0217 Aa^2 at 293K, against Ueq 0.0106 averaged
  over the sites from their Table 1), not for N (0.0091 against 0.0083).
  The review used the Biso of COD 1544904, which come from U33 values ten
  times too small (`UPSTREAM_ERRORS.md`). The values of Kawada et al. are
  uncertain: only 18 reflections (h00 and 00l) at room temperature, and Li
  scatters weakly (Li1: U11 0.005(4), U33 0.007(4) Aa^2). The X-ray
  refinement of Schulz and Schwarz 1978 (125 reflections, three
  temperatures) gives a Li Ueq of 0.01781(15) Aa^2 at 20C: the file is
  22% above it, not twice (see Dynamics).
- VDOS from an unstable calculation: confirmed. The NIMS phonondb
  calculation has 577 imaginary modes on its mesh (lowest -2.87 THz, the
  silent B2g mode at Gamma), the Materials Project one 661 (-2.96 THz).
  Symmetrising the force constants does not remove them. The imaginary
  modes are left out of the curves.
- False compatible claims: COD 4311893 (a=3.677, c=3.880, a by-phase of a
  synthesis of Li-Cr oxide nitrides, with zero displacements) dropped,
  and mp-2251 dropped too (2.8% in Bragg cross section, cell too small).
- Phase range: the melting point is 813C (1086K) in the CRC Handbook (as
  quoted by WebElements, not checked in the book). NIST-JANAF (Li-034) has
  no melting point. Its table goes to 1300K.

## Sources

- COD 1544904 and 1544905: I. Kawada et al., Mineral. J. 13, 28 (1986),
  neutron time of flight (KENS), single crystal at 20C and 400C. Table 1
  of the paper (free PDF at J-STAGE): u11, u33 [Aa^2] at 20C N
  0.008(1)/0.009(1), Li1 0.005(4)/0.007(4), Li2 0.010(4)/0.019(6), and at
  400C N 0.027/0.037, Li1 0.024/0.036, Li2 0.036/0.047.
- COD 4002499: D. H. Gregory et al., Chem. Mater. 14, 2063 (2002).
- COD 4311893: J. Cabana et al., Inorg. Chem. 43, 7050 (2004).
- mp-2251 (CC BY 4.0): CIF, force constants (pheasy, supercell of 64
  cells), and the Born effective charges and dielectric tensor of the same
  calculation.
- phonondb mp-2251 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e,
  supercell 3x3x3.
- NIST-JANAF table Li-034: Cp and S.
- D. W. Osborne and H. E. Flotow, J. Chem. Thermodynamics 10, 675 (1978):
  Cp of Li3N measured by adiabatic calorimetry from 5 to 350K (Table 1,
  63 points, corrected for 1.55 mass% Li2O, probable errors 1% at 15K and
  0.2% above 25K, in `input/osborne1978_table1.csv`), and their smoothed
  Cp and entropy from 15 to 350K (Table 2, in
  `input/osborne1978_table2.csv`). The six points below 10K are left out:
  the authors believe them too high (helium desorbed from the powder) and
  use a T^3 law, 2.759e-5 (T/K)^3 J/(K mol), below 10K. Cell of their
  sample: a=3.655, c=3.876 Aa (about 298K).
- H. Schulz and K. H. Schwarz, Acta Cryst. A34, 999 (1978): X-ray (Mo K
  alpha) refinements on single crystals at -120, -40 and 20C, U11 and U33
  of the three sites and occupations of the Li sites (Table 2, for the
  N3- scattering factor of the best Watson radius, 1.39 Aa, in
  `input/schulz1978_table2.csv`), and cells (text, in
  `input/schulz1978_cells.csv`). Thermal diffuse scattering is accounted
  for only through the scale factor, the displacements depend strongly on
  the Watson radius (p. 1005), and residual densities around Li2 at 20C
  indicate anharmonic vibrations, not refined. The Wyckoff position of
  Li(2), blank in the print, is 2(c).
- W. Kress, H. Grimm, W. Press, J. Lefebvre, Phys. Rev. B 22, 4620 (1980):
  phonon dispersion of a 7Li3N single crystal at room temperature
  (coherent inelastic neutron scattering, Fig. 3, figures only), elastic
  constants from the acoustic slopes (Table II, used), and a shell model
  fitted to them (Table III). No phonon DOS.
- EXFOR: no Li3N data. Searched (all processes) for
  `LI3N|LI3-N|LITHIUM.?NITR` and `3-LI-CMP`, `7-N-CMP`.

## Structure

![Structures compared](results/plots/structures.svg)

The cell of the file (Kawada et al., a=3.652(3), c=3.866(2) Aa at 20C)
has a within the spread of the other measurements at room temperature
(Schulz and Schwarz 3.649(1), Osborne and Flotow 3.655, Gregory et al.
3.6576), but c 0.2-0.3% below them (3.877(1), 3.876 and 3.8735 Aa), about
five times its esd. The Bragg edges with l other than 0 are shifted by up
to that much. Kept, as a single crystal time of flight setting is less
accurate for the absolute cell than a powder refinement, and noted in
`open.json`.

Calculated and measured displacements at room temperature (U11, U33 in
Aa^2, phonopy at 293K, Schulz and Schwarz at 20C):

| Site | Schulz 1978 (X-ray) | Kawada 1986 (neutron) | phonondb | Materials Project |
| --- | --- | --- | --- | --- |
| Li1 (1b) | 0.0189(3), 0.0107(4) | 0.005(4), 0.007(4) | 0.0192, 0.0093 | 0.0195, 0.0094 |
| Li2 (2c) | 0.0126(2), 0.0307(4) | 0.010(4), 0.019(6) | 0.0104, 0.0713 | 0.0106, 0.0644 |
| N (1a) | 0.0093(1), 0.0095(1) | 0.008(1), 0.009(1) | 0.0075, 0.0087 | 0.0075, 0.0088 |

And against the temperature, from -120 to 20C (Schulz and Schwarz, filled
squares) and at 20 and 400C (Kawada et al., open circles), with phonopy
(phonondb solid, Materials Project dashed, unstable modes left out, the
U33 of Li2 leaving the panel above 420K and 470K):

![U11 and U33](results/plots/uij.svg)

The X-ray values are far more precise than the neutron ones, and agree
with them within 2.5 of their esd, except U11 of Li1 (0.0189 against
0.005(4)). Phonopy reproduces U11 and U33 of Li1 (U11 within 2%, U33
6-13% low, phonondb) at all three temperatures, and U33 of N within 8%,
but is 15-19% low for U11 of Li2 and of N, and 2.2-2.3 times (phonondb)
or 2.0-2.1 times (Materials Project) too high for U33 of Li2: the soft
B2g branch. The measured shapes are strongly anisotropic for Li (U33/U11
0.54-0.57 for Li1, 2.06-2.44 for Li2, rising with temperature), and
isotropic for N (anisotropy 0.00-0.06, under the threshold of 0.05 at
-40 and 20C). As NCrystal scales the uij of each site to the msd of its
element, uij of Li1 and Li2 from Schulz and Schwarz would give both the
measured shape with a common Ueq (measured 0.01617 and 0.01863 Aa^2 at
20C, 15% apart). The file has none for now: a decision for the maintainer
(`open.json`).

## Dynamics

| | file | phonondb | measured |
| --- | --- | --- | --- |
| msd Li at 293K [Aa^2] | 0.0217 | 0.0222 | 0.01781(15) (Schulz, 20C), 0.0106(24) (Kawada, 20C) |
| msd N at 293K [Aa^2] | 0.0091 | 0.0080 | 0.00936(7) (Schulz, 20C), 0.0083(7) (Kawada, 20C) |
| mean energy Li, N [meV] | 49.6, 48.3 | 50.5, 49.3 | |
| S at 298.15K [J/(K mol atoms)] | 15.91 | 15.39 | 15.65 (JANAF) |
| phonon energies from S, 100/298/500K | +7.1/+1.5/-1.5% | +3.0/-1.4/-4.1% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

Against the Ueq of Schulz and Schwarz the Li msd of the file is 17%, 22%
and 22% too large at -120, -40 and 20C (phonondb 20%, 25% and 25%), the N
msd 5%, 2% and 3% too small (phonondb 14%, 13% and 15%).

All three sets of curves are close. They reproduce the measured entropy
within 7.1% in phonon energy from 100 to 500K and Cv/Cp within 5% from 100
to 300K. Above, Cp rises far above Cv (-0.32 at 1000K: Li3N is a fast Li
ion conductor). Below 100K they are far off: against the measured Cp of
Osborne and Flotow 1978 (from 10K, Cv/Cp - 1 below):

![Heat capacity below 120K](results/plots/heatcapacity_low.svg)

| Cv/Cp - 1 | 11.9K | 19.6K | 30.2K | 48.5K | 98.9K | 201K | 301K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| file | +90% | +69% | +49% | +25% | +5.0% | -1.5% | -3.4% |
| phonondb | +114% | +61% | +32% | +13% | -0.6% | -3.4% | -4.4% |

From 11.82 to 13.75K, where the authors fit their T^3 law, the measured
Cp gives an apparent Debye temperature of 654K, the file 530K and
phonondb 514K. The entropy of the file is 81% and 38% above their
smoothed entropy (Table 2) at 20 and 50K (phonondb 93% and 26%): theirs
implies phonon energies 21% and 12% above those of the file there
(phonondb 28% and 8.6%). At 100 and 298.15K it implies energies 7.1% and
1.5% above those of the file (phonondb 3.0% and -1.4%), as NIST-JANAF
does. So the low energy part of the VDOS has
too much weight in both calculations, as the soft B2g branch suggests
(below).

**Measured phonons** (Kress et al. 1980): all branches are real, with no
softening at the zone boundary. Elastic constants from the acoustic
slopes, against those of the calculations (slopes at q=0.002/Aa,
`kress_check` in `scripts/plots.py`):

| GPa | c11 | c33 | c44 | c66 |
| --- | --- | --- | --- | --- |
| Kress et al., Table II | 114 | 118 | 17 | 38 |
| phonondb | 128 | 152 | 18.0 (16.1 along a*) | 45 |
| Materials Project | 128 | 146 | 15.5 | 49 |

So the acoustic branches of the calculations are close to the measured
ones (velocities within 14%, phonondb breaks the hexagonal symmetry of
c44 by 12%). The unstable mode of both calculations (-2.87 and -2.96 THz
at Gamma) is the silent B2g mode, in which only the Li at 1/3,2/3,0 move,
along c. Kress et al. could not see it at Gamma (weak structure factor),
but measured a few points of its branch along Gamma-A, which confirm their
model, where it lies above the acoustic branches. In the calculations its
branch is imaginary for 4% of the wave vectors, and the modes below 4 THz
give 0.051 of the 0.071 Aa^2 (phonondb) and 0.045 of the 0.064 Aa^2
(Materials Project) of U33 of these Li at 293K, against 0.0307(4) Aa^2
measured (Schulz and Schwarz). The low frequency modes should therefore
be the acoustic ones (a little softer than calculated), without the soft
B2g branch: the Li VDOS of all curves has too much weight at low energies
along c, which is why their Li msd is 22-25% above the X-ray value and
their heat capacity up to twice the measured one below 20K. Curves
without it would need a stable calculation, the shell model of Table III
(Coulomb sums and an anisotropic N shell, not done here) or digitising
Fig. 3.

## Validation

No measured cross sections (EXFOR). The file and the file with the
NIMS phonondb curves at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against the measured Cp
of Osborne and Flotow (from 10K) and NIST-JANAF Li-034 up to 300K (Cp
rises far above the harmonic Cv above that), and below 50K against
Osborne and Flotow alone, of the entropy up to 1000K against NIST-JANAF
and the smoothed entropy of Osborne and Flotow (15 to 350K), of the msd of
Li and N against the Ueq of Schulz and Schwarz at -120, -40 and 20C and of
Kawada et al. at 20C and 400C (with the per-axis comparison of this README
summarised in the comments, as the website has no uij plot for a file
without uij), of the phonon dispersion (sound velocities from the elastic
constants of Kress et al. against the branches of phonondb, imaginary ones
drawn negative), and of the phonon spectra, with the phonondb variant as an
extra data file, and the summary of `results/summary.md`.

## Open issues

- Decision: keep the VDOS curves. Kress et al. 1980, Osborne and Flotow
  1978 and Schulz and Schwarz 1978 show what is wrong with them (the soft
  B2g branch: Cv up to 90% too high below 20K, U33 of Li2 2.3 times the
  X-ray value, Li msd 22% too large), but give no curves to replace them:
  that needs a stable calculation or a VDOS from the shell model of
  Kress et al.
- Decision: uij for Li1 and Li2 from Schulz and Schwarz (`open.json`).
- The c axis of the file is 0.2-0.3% shorter than in the other
  measurements (`open.json`).

## References

- I. Kawada et al., Mineral. J. 13, 28 (1986),
  https://doi.org/10.2465/minerj.13.28, COD 1544904.
- D. H. Gregory et al., Chem. Mater. 14, 2063 (2002),
  https://doi.org/10.1021/cm010718t, COD 4002499.
- J. Cabana et al., Inorg. Chem. 43, 7050 (2004),
  https://doi.org/10.1021/ic049138z, COD 4311893.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Li-034.
- W. Kress, H. Grimm, W. Press, J. Lefebvre, Phys. Rev. B 22, 4620 (1980),
  https://doi.org/10.1103/PhysRevB.22.4620
- D. W. Osborne, H. E. Flotow, J. Chem. Thermodynamics 10, 675 (1978),
  https://doi.org/10.1016/0021-9614(78)90109-X
- H. Schulz, K. H. Schwarz, Acta Cryst. A34, 999 (1978),
  https://doi.org/10.1107/S0567739478002041
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2251,
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
