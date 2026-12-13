# Li3N_sg191_LithiumNitride

## Summary

- **Structure unchanged** (Kawada et al. 1986, COD 1544904, neutron at
  20C: a=3.652, c=3.866 Aa).
- **No uij**, deliberately: the displacements are anisotropic, but the
  measured ones are uncertain and the calculated ones unreliable (both
  calculations have unstable modes; see Structure).
- **Header**: phase range corrected ("0 to 1000K" -> up to the melting
  point near 1086K), DOI added, COD 4311893 (a by-phase in a study of
  Li-Cr oxide nitrides) and mp-2251 (volume -2.6%) dropped from the
  compatible entries, COD 4002499 added, dead phonondb address, tool name
  and OCLIMAX authors fixed, notes on the dynamics and on the missing uij.
- **VDOS curves unchanged**, and no replacement proposed: the current
  phonondb and Materials Project calculations give nearly the same curves,
  from the same kind of unstable calculation. Decision for the maintainer:
  keep the file as it is (`output/` has the current phonondb curves for
  comparison only).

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
  calculation has 577 imaginary modes on its mesh (lowest -2.87 THz, an
  optical mode at Gamma), the Materials Project one 637 (-2.97 THz).
  Symmetrising the force constants does not remove them. The imaginary
  modes are left out of the curves.
- False compatible claims: COD 4311893 (a=3.677, c=3.880, a by-phase of a
  synthesis of Li-Cr oxide nitrides, with zero displacements) dropped;
  mp-2251 dropped too (2.8% in Bragg cross section, cell too small).
- Phase range: the melting point is 813C (1086K) in the CRC Handbook (as
  quoted by WebElements; not checked in the book). NIST-JANAF (Li-034) has
  no melting point; its table goes to 1300K.

## Sources

- COD 1544904 and 1544905: I. Kawada et al., Mineral. J. 13, 28 (1986),
  neutron time of flight (KENS), single crystal at 20C and 400C. Table 1
  of the paper (free PDF at J-STAGE): u11, u33 [Aa^2] at 20C N 0.008(1),
  0.009(1); Li1 0.005(4), 0.007(4); Li2 0.010(4), 0.019(6); at 400C N
  0.027, 0.037; Li1 0.024, 0.036; Li2 0.036, 0.047.
- COD 4002499: D. H. Gregory et al., Chem. Mater. 14, 2063 (2002).
- COD 4311893: J. Cabana et al., Inorg. Chem. 43, 7050 (2004).
- mp-2251 (CC BY 4.0): CIF and force constants (pheasy, PBE, supercell
  4x4x4).
- phonondb mp-2251 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e,
  supercell 3x3x3.
- NIST-JANAF table Li-034: Cp and S.
- EXFOR: no Li3N data. Searched (all processes) for
  `LI3N|LI3-N|LITHIUM.?NITR` and `3-LI-CMP`, `7-N-CMP`.

## Structure

![Structures compared](results/plots/structures.svg)

Calculated and measured displacements at room temperature (U11, U33 in
Aa^2; phonopy at 293K):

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
within 2% in phonon energy up to 500K and Cv/Cp within 5% up to 300K;
above, Cp rises far above Cv (-0.32 at 1000K: Li3N is a fast Li ion
conductor). Only the msd of Li disagrees with the measurement, which is
itself uncertain. Without measured phonons (Kress et al. 1980,
`PAPERS_WANTED.md`) or a stable calculation there is nothing better.

## Validation

No measured cross sections (EXFOR). The file and the file with the
current phonondb curves at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity (up to 1000K) and the phonondb VDOS curves.

## Open issues

- Decision: keep the VDOS curves (no better ones without new
  calculations or measured phonons).
- Measured phonon dispersion (Kress et al. 1980) and the displacements of
  Schulz and Schwarz 1978 were not read (`PAPERS_WANTED.md`).

## References

- I. Kawada et al., Mineral. J. 13, 28 (1986),
  https://doi.org/10.2465/minerj.13.28, COD 1544904.
- D. H. Gregory et al., Chem. Mater. 14, 2063 (2002), COD 4002499.
- J. Cabana et al., Inorg. Chem. 43, 7050 (2004),
  https://doi.org/10.1021/ic049138z, COD 4311893.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  Li-034.
- A. Togo, phonondb, mp-2251,
  https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
