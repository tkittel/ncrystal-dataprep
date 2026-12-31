# SiC-beta_sg216_BetaSiliconCarbide

## Summary

- **Lattice parameter**: a=4.3596 Aa at 25C (Sultan et al. 2022, Table 2:
  4.35962, and Taylor and Jones 1960: 4.3596 at 297K) instead of 4.348
  (Braekken 1930, COD 1010995). Density from 3.240 to 3.214 g/cm3, Bragg
  edges 0.27% longer in wavelength (first edge (111) from 5.021 to 5.034
  Aa).
- Header: reference of the cell, names the COD entries as older
  measurements, adds "3C-SiC", replaces the dead phonondb address, drops
  the tool name.
- VDOS curves unchanged: they agree with the later phonondb entry and
  with the heat capacity and entropy of NIST-JANAF.
- No measured total cross sections of SiC were found in EXFOR.

## Review of the existing file

The old file has a=4.348 Aa from Braekken (Z. Kristallogr. 75, 572
(1930), COD 1010995), quoted without uncertainty. The CIF gives 4.348(5).
Like other measurements of that time it is probably in kX units (4.357
Aa), within its uncertainty of the modern value. Modern measurements:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 1010995 (Braekken 1930, old file) | | 4.348(5) |
| COD 9008856 (Wyckoff 1963) | | 4.348 |
| COD 1011031 (Burdick and Owen 1918) | | 4.358 |
| Taylor and Jones 1960 (via the Ioffe database) | 297K | 4.3596 |
| Sultan et al. 2022, Table 2 (new file) | 25C | 4.35962 |
| mp-8062 (Materials Project) | | 4.3540 |
| phonondb mp-8062 (PBEsol) | | 4.3591 |

The abstract of Sultan et al. has "4.596 Aa" at 25C, a misprint of the
4.35962 in their Table 2 (see UPSTREAM_ERRORS.md). The lattice parameter
of Li and Bradt (J. Mater. Sci. 21 (1986) 4366) as digitised in the NIST
Structural Ceramics Database (4.3577 at 20C, 4.3596 at 1000C) does not fit
their own expansion coefficients (about 0.4% from 20 to 1000C), so it is not
used.

The phase range "0 to 1973K" is kept. 3C-SiC transforms slowly to
hexagonal polytypes at high temperatures. No better single number was
found. The old phonondb address no longer resolves.

## Sources

- COD 1010995, 1011031, 9008856 (CC0), mp-8062 structure and phonon DOS
  (CC BY 4.0).
- phonondb mp-8062 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0c24827c-bfb1-4e50-8312-c054ec2069cb
- NIST-JANAF table C-101 (SiC, beta, cubic).
- N. M. Sultan et al., "Thermal Expansion of 3C-SiC Obtained from In-Situ
  X-ray Diffraction at High Temperature and First-Principal
  Calculations", Materials 15, 6229 (2022),
  https://doi.org/10.3390/ma15186229 (CC BY 4.0, read in full).
- A. Taylor and R. M. Jones, in "Silicon Carbide - A High Temperature
  Semiconductor", Pergamon (1960), p. 147 (not read, quoted by the Ioffe
  database, https://www.ioffe.ru/SVA/NSM/Semicond/SiC/basic.html).
- EXFOR: searched the JSON for `SIC`, `SI-?C`, `SILICON.?CARBIDE`,
  `CARBORUND`, `CARBID`, and compound targets `14-SI-CMP`, `6-C-CMP`. The
  only SiC entries are of Agnew 1943 (2.8 MeV): no thermal data.

## Structure

Zincblende: Si at (0,0,0), C at (1/4,1/4,1/4). Both sites are -43m, so
the displacements are isotropic (no uij). Only the cell changes:

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves of the file (phonondb of 2015 and OCLIMAX, by K. Ramic)
agree with the later phonondb entry (NIMS, retrieved 2026-12-13),
analysed here with phonopy
(`scripts/phonons.py`, Born charges included). The C curve of the file
has its optical peaks a little higher:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Si | 0.00262 | 0.00257 | 0.00252 Aa^2 | 57.04 | 56.81 meV |
| C | 0.00320 | 0.00308 | 0.00303 Aa^2 | 89.90 | 89.10 meV |

The phonopy column (Gamma-centred 33^3 mesh) is about 1.5% low:
extrapolated in 1/mesh it gives Si 0.00256, C 0.00307 Aa^2.

The Materials Project DOS (total only) has a mean energy of 72.75 meV,
against 73.47 meV for the mean of the two curves of the file:

![VDOS](results/plots/vdos.svg)

Heat capacity (Cv per mol of atoms) against Cp of NIST-JANAF (C-101,
divided by 2): +11%, +2.7%, +0.4% and +0.1% at 100, 200, 298.15 and 500K
(phonondb curves: +8.0%, +2.9%, +1.0%, +0.5%). Cv cannot exceed Cp, so
both sets of curves have too much weight at low energy. Above, Cp-Cv and
anharmonicity grow. From the JANAF entropy, the phonon energies of the
curves are 1.1-1.4% too low from 200 to 500K:

![Heat capacity](results/plots/heatcapacity.svg)

No measured Debye-Waller factors of 3C-SiC were found. The curves are
kept. `output/SiC-beta_sg216_BetaSiliconCarbide_phonondb.ncmat` has the
phonondb curves instead, for comparison.

## Validation

Old and new file at 293.15 and 77K: the Bragg edges move by 0.27%, the
rest is unchanged:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 600K, where Cv falls
below Cp and the candidates differ by less than 0.3%) and entropy (to
1500K) against NIST-JANAF C-101, and of the phonon spectra, with the
phonondb variant as an extra data file, and the summary of
`results/summary.md`.

## Open issues

- The upper limit of the phase range (1973K) has no reference.
- Measured Debye-Waller factors, or the measured dispersion (Serrano et
  al. 2002, inelastic X-ray scattering), would allow a further check of
  the VDOS curves.

## References

- N. M. Sultan et al., Materials 15, 6229 (2022),
  https://doi.org/10.3390/ma15186229
- H. Braekken, Z. Kristallogr. 75, 572 (1930).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-8062,
  https://mdr.nims.go.jp/datasets/0c24827c-bfb1-4e50-8312-c054ec2069cb
