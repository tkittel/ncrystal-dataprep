# Li3N_sg191_LithiumNitride

## Summary

- **Structure unchanged** (Kawada et al. 1986, COD 1544904, neutron at
  20C: a=3.652, c=3.866 Aa).
- **No uij**, deliberately: the displacements are anisotropic, but the
  measured ones are uncertain and the calculated ones unreliable (both
  calculations have unstable modes, see Structure).
- **Header**: phase range corrected ("0 to 1000K" -> up to the melting
  point near 1086K), DOI added, COD 4311893 (a by-phase in a study of
  Li-Cr oxide nitrides) and mp-2251 (volume -2.6%) dropped from the
  compatible entries, COD 4002499 added, dead phonondb address, tool name
  and OCLIMAX authors fixed, notes on the dynamics and on the missing uij.
- **VDOS curves unchanged**, and no replacement proposed: the current
  phonondb and Materials Project calculations give nearly the same curves,
  from the same kind of unstable calculation. Decision for the maintainer:
  keep the file as it is
  (`output/Li3N_sg191_LithiumNitride_phonondb.ncmat` has the current
  phonondb curves for comparison only).
- The measured phonons (Kress et al. 1980) are all stable. The unstable
  mode of the calculations is the silent B2g mode (Li at 1/3,2/3,0 along
  c), whose branch near Gamma gives most of the calculated Li msd along c
  and so the Li msd twice the measured one. The calculated elastic
  constants agree for c44 and differ by -4 to +34% for c11, c33, c66.
  Header notes this.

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
  (0.0217 Aa^2 at 293K, against Ueq 0.0106 averaged over the sites from
  Table 1 of Kawada et al.), not for N (0.0091 against 0.0083). The review
  used the Biso of COD 1544904, which come from U33 values ten times too
  small (`UPSTREAM_ERRORS.md`). The measured values are uncertain: only
  18 reflections (h00 and 00l) at room temperature, and Li scatters
  weakly (Li1: U11 0.005(4), U33 0.007(4) Aa^2).
- VDOS from an unstable calculation: confirmed. The current phonondb
  calculation has 577 imaginary modes on its mesh (lowest -2.87 THz, the
  silent B2g mode at Gamma), the Materials Project one 637 (-2.97 THz).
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
- mp-2251 (CC BY 4.0): CIF and force constants (pheasy, PBE, supercell
  4x4x4).
- phonondb mp-2251 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e,
  supercell 3x3x3.
- NIST-JANAF table Li-034: Cp and S.
- W. Kress, H. Grimm, W. Press, J. Lefebvre, Phys. Rev. B 22, 4620 (1980):
  phonon dispersion of a 7Li3N single crystal at room temperature
  (coherent inelastic neutron scattering, Fig. 3, figures only), elastic
  constants from the acoustic slopes (Table II, used), and a shell model
  fitted to them (Table III). No phonon DOS.
- EXFOR: no Li3N data. Searched (all processes) for
  `LI3N|LI3-N|LITHIUM.?NITR` and `3-LI-CMP`, `7-N-CMP`.

## Structure

![Structures compared](results/plots/structures.svg)

Calculated and measured displacements at room temperature (U11, U33 in
Aa^2, phonopy at 293K):

| Site | Kawada 1986 | phonondb | Materials Project |
| --- | --- | --- | --- |
| Li1 (1b) | 0.005, 0.007 | 0.0192, 0.0093 | 0.0195, 0.0116 |
| Li2 (2c) | 0.010, 0.019 | 0.0104, 0.0713 | 0.0106, 0.1383 |
| N (1a) | 0.008, 0.009 | 0.0075, 0.0087 | 0.0075, 0.0110 |

The calculated Li2 displacements along c are 4-7 times the measured ones
(the soft modes), and Li1 has the opposite shape. With uncertainties of
40-80% on the measured Li values, neither is good enough for uij, so
the file has none.

## Dynamics

| | file | phonondb | measured |
| --- | --- | --- | --- |
| msd Li at 293K [Aa^2] | 0.0217 | 0.0223 | 0.0106 (Kawada, 20C) |
| msd N at 293K [Aa^2] | 0.0091 | 0.0080 | 0.0083 (Kawada, 20C) |
| mean energy Li, N [meV] | 49.6, 48.3 | 50.5, 49.3 | |
| S at 298.15K [J/(K mol atoms)] | 15.91 | 15.39 | 15.65 (JANAF) |
| phonon energies from S, 100/298/500K | +1.5/+1.0/-1.4% | +0.6/-1.0/-3.7% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

All three sets of curves are close. They reproduce the measured entropy
within 2% in phonon energy up to 500K and Cv/Cp within 5% up to 300K.
Above, Cp rises far above Cv (-0.32 at 1000K: Li3N is a fast Li ion
conductor). Only the msd of Li disagrees with the measurement, which is
itself uncertain.

**Measured phonons** (Kress et al. 1980): all branches are real, with no
softening at the zone boundary. Elastic constants from the acoustic
slopes, against those of the calculations (slopes at q=0.002/Aa,
`kress_check` in `scripts/plots.py`):

| GPa | c11 | c33 | c44 | c66 |
| --- | --- | --- | --- | --- |
| Kress et al., Table II | 114 | 118 | 17 | 38 |
| phonondb | 128 | 152 | 18.0 (16.1 along a*) | 45 |
| Materials Project | 109 | 133 | 16.9 | 51 |

So the acoustic branches of the calculations are close to the measured
ones (velocities within 16%, phonondb breaks the hexagonal symmetry of
c44 by 12%). The unstable mode of both calculations (-2.87 and -2.97 THz
at Gamma) is the silent B2g mode, in which only the Li at 1/3,2/3,0 move,
along c. Kress et al. could not see it at Gamma (weak structure factor),
but measured a few points of its branch along Gamma-A, which confirm their
model, where it lies above the acoustic branches. In the calculations its
branch is imaginary for 4% of the wave vectors, and the modes below 4 THz
give 0.051 of the 0.071 Aa^2 (phonondb) and 0.119 of the 0.138 Aa^2
(Materials Project) of U33 of these Li at 293K, against 0.019(6) Aa^2
measured (Kawada et al.). The low frequency modes should therefore be the
acoustic ones (a little softer than calculated), without the soft B2g
branch: the Li VDOS of all curves has too much weight at low energies
along c, which is why their Li msd is twice the measured one. Curves
without it would need a stable calculation, the shell model of Table III
(Coulomb sums and an anisotropic N shell, not done here) or digitising
Fig. 3.

## Validation

No measured cross sections (EXFOR). The file and the file with the
current phonondb curves at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF Li-034
up to 300K (Cp rises far above the harmonic Cv above that), of the entropy
up to 1000K, of the msd of Li and N against the Ueq of Kawada et al. at 20C
and 400C, of the phonon dispersion (sound velocities from the elastic
constants of Kress et al. against the branches of phonondb, imaginary ones
drawn negative), and of the phonon spectra, with the phonondb variant as an
extra data file, and the summary of `results/summary.md`.

## Open issues

- Decision: keep the VDOS curves. Kress et al. 1980 show what is wrong
  with them (the soft B2g branch, Li msd too large), but give no curves to
  replace them: that needs a stable calculation or a VDOS from their shell
  model.
- The displacements of Schulz and Schwarz 1978 and the low temperature
  heat capacity of Osborne and Flotow 1978 were not read.

## References

- I. Kawada et al., Mineral. J. 13, 28 (1986),
  https://doi.org/10.2465/minerj.13.28, COD 1544904.
- D. H. Gregory et al., Chem. Mater. 14, 2063 (2002), COD 4002499.
- J. Cabana et al., Inorg. Chem. 43, 7050 (2004),
  https://doi.org/10.1021/ic049138z, COD 4311893.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Li-034.
- W. Kress, H. Grimm, W. Press, J. Lefebvre, Phys. Rev. B 22, 4620 (1980),
  https://doi.org/10.1103/PhysRevB.22.4620
- A. Togo, phonondb, mp-2251,
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
