# Ba_sg229

## Summary

- **Dynamics replaced**: Debye model of 89.6K, fitted to the Debye-Waller
  factors of Ba tabulated by Peng et al. 1996 (calculated there from a
  phonon density of states from measured phonons), instead of the VDOS
  curve of a theoretical report (Oli 1988). The old curve gave a msd 1.82
  times too large (0.0706 instead of 0.0388 Aa^2 at 293.15K) and an
  entropy 8% too high at 298.15K. The model of Sears and Shelley 1991,
  fitted to the VDOS from the phonons measured by Mizuki et al. 1985,
  gives B=3.04 Aa^2 at 293K (msd 0.0385 Aa^2), within 1% of the new file. The old curve, with the new header, is
  kept in `output/` for comparison: a decision for the maintainer (see
  Dynamics).
- Cell unchanged (a=5.025 Aa, Wyckoff 1963 at 300K, COD 9008529).
  COD 9012729 (Hirst et al. 1956, 5.013 Aa at 25C, the value adopted by
  Alcock et al. 1993) is 0.24% smaller.
- Header rewritten: title with crystal system and space group, phase
  range (0 to 1000K, Alcock et al. 1993), structure source as COD entry
  (the AMCSD entry number dropped), compatible structures, origin of the
  Debye temperature and its check against measured entropies, isotropic
  site (no uij).

## Review of the existing file

The file had a VDOS curve "at 295K" from B. A. Oli, "Microscopic theory
of the phonon frequencies in BCC barium", IAEA/ICTP report IC/88/322
(1988), a calculation (pseudopotential theory), digitised, with the low
energy part forced to E^2 below 2.4 meV. The report was not read. The
curve ends at 9.2 meV. The header itself named the Debye temperature of
89.6K from Peng et al. 1996 as the "catalogued value", without using it.

The review found the dynamics clearly wrong. Confirmed:

| | old file | new file | measured |
| --- | --- | --- | --- |
| msd at 280K [Aa^2] | 0.0674 | 0.0371 | 0.0371 (Peng et al. 1996: B=2.9279 Aa^2) |
| msd at 293K [Aa^2] | 0.0705 | 0.0388 | 0.0385 (Sears and Shelley 1991: B=3.042 Aa^2) |
| Debye temperature from the msd (85-280K) | 66.4K | 89.6K | 89.5-90.5K (Peng et al.) |
| Debye temperature from the entropy at 298.15K | 78.2K | 89.6K | 96.2K (Alcock et al. 1993) |
| Debye temperature from the entropy at 50-100K | 77-78K | 89.6K | 101K (Alcock et al. 1993) |

The energies of the old curve would have to be raised by 23% to match the
entropy at 298.15K, and by 35% to match the msd.

Structure: the file has a=5.025 Aa from Wyckoff 1963 (COD 9008529, "300K",
via AMCSD 0011207). Other values:

| Source | T | a [Aa] | volume per atom [Aa^3] |
| --- | --- | --- | --- |
| COD 9008529 (Wyckoff 1963), file | 300K | 5.025 | 63.44 |
| COD 9012729 (Hirst, King and Kanda 1956, J. Phys. Chem. 60, 302) | 25C | 5.013 | 62.99 |
| Pearson's Handbook, adopted by Alcock et al. 1993 (Table 1-1) | 298K | 5.013 | 62.99 |
| COD 9008528 (Wyckoff 1963) | 5K | 5.000 | 62.50 |
| mp-122 (Materials Project, PBE) | | Cmcm, near bcc | 65.00 |

The 0.24% between the two room temperature values is not enough to
replace the cell (the source of the value of Wyckoff is not known here),
so the cell is kept, and COD 9012729 is listed as compatible. mp-122 is
not bcc (a slightly distorted Cmcm cell with 2.5% more volume) and is not
listed.

Phase range: bcc Ba is the stable phase at normal pressure from 0K to the
melting point at 1000K (Alcock et al. 1993). The NIST-JANAF table Ba-002
has alpha, beta and gamma phases with transitions at 582 and 768K, which
the review of Alcock et al. does not adopt (they come from early,
impure samples). JANAF agrees with Alcock et al. below 300K (S(298.15K)
62.475 against 62.352 J/(K mol)), and is not used here.

## Sources

- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1,
  https://doi.org/10.1063/1.555935 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555935.pdf): lattice parameter
  (Table 1-1), adopted Cp and entropy of Ba from 5 to 298.15K (Table 6-4,
  typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity coefficient gamma=2.7 mJ/(K^2 mol), melting
  point 1000K.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X (free copy at
  https://rengroup.lbl.gov/page5/assets/1996-ACTA-A2.pdf): Table 1, B of
  Ba from 85 to 280K, typed into `scripts/produce.py`. They are
  calculated from the phonon density of states compiled by Sears and
  Shelley 1991.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: Table 1, the coefficients
  of their Debye-Waller factor model for Ba (nu_m 2.28 THz, T_m 109K,
  f_-2 4.429, f_2 0.471, typed into `scripts/plots.py`, checked against
  the page image), and the source of its VDOS (ref. gg: J. Mizuki, Y.
  Chen, K. M. Ho and C. Stassis, Phys. Rev. B 32 (1985) 666, phonons of
  Ba measured by neutron scattering, not read here).
- COD 9008529, 9008528, 9012729 (CC0), mp-122 (CC BY 4.0), NIST-JANAF
  Ba-002.
- Phonons: phonondb has no entry for Ba, and the Materials Project has
  no phonons of mp-122.
- EXFOR: searched for `56-BA-` targets (all reactions below 1 eV, 106
  subentries) and "BARIUM". The only total cross sections of Ba metal at
  thermal energies are Havens 1952 (11361007, see Validation).

## Structure

bcc (Im-3m), Ba at (0,0,0), a=5.025 Aa, unchanged:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

Debye temperatures from the measured entropies (electronic part gamma T
removed) and from the B factors of Peng et al., and those of the old
file:

![Debye temperatures](results/plots/debye.svg)

The B factors of Peng et al. are harmonic (proportional to T above about
100K) and give 89.5 to 90.5K. The entropy gives 101K at low temperatures
(the calorimetric value at 0K is 110.5K, Alcock et al.) and 96K at
298.15K. A single Debye model cannot match both: bcc Ba has low
transverse modes, which weigh more in the msd (mean of 1/E^2) than in the
entropy (mean of ln E). The new file follows the msd, which sets the
Debye-Waller factors and the elastic scattering. With the entropy value
(96.2K) the msd at 293K would be 13% smaller.

![VDOS](results/plots/vdos.svg)

The model of Sears and Shelley (fitted to the same VDOS, with zero point
motion) gives B=3.042 Aa^2 at 293K: the msd of the new file is 0.6%
larger, that of the old file 83% larger. It is not an independent check
of Peng et al. (same VDOS), but confirms their values and the source of
the VDOS:

![msd](results/plots/msd.svg)

Heat capacity: the new file is closer to the measurements at low
temperatures (the old curve has 2.4 times the measured Cv at 10K). At
room temperature both are 9% below Cp - gamma T, the part from thermal
expansion and anharmonicity:

![Heat capacity](results/plots/heatcapacity.svg)

Choice for the maintainer: the Debye model (new file), or the old curve
(`output/Ba_sg229.ncmat`, the new header does not describe it). A VDOS
curve from the measured phonons (Mizuki et al. 1985) would be better than
both.

## Validation

Total cross sections of the old and new file at 293.15 and 77K. Bragg
edges are unchanged. Off Bragg peaks the new file has less inelastic
scattering:

![Cross sections](results/plots/xs.svg)

EXFOR has one set of total cross sections of Ba at thermal energies,
Havens 1952 (subentry 11361007, 0.024 to 0.96 eV, "read from curve for
BNL-325", no sample details). The values (17 to 9.4 barn) are 2.4 to 3.9
times those of the file. At 1 eV a Ba atom scatters about 3.3 barn and
absorbs about 0.2 barn, so the data cannot be of pure Ba (Ba reacts with
air and water: a hydride or hydroxide layer would explain it). Not used,
no validation plot definition:

![EXFOR](results/plots/xs_exfor.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the Cp of Ba of
Alcock et al. 1993 (id `alcock1993_Ba`).

## Open issues

- Debye model or the old curve: for the maintainer (see Dynamics).
- A VDOS curve from the Born-von Karman force constants of Mizuki et al.
  1985 (PAPERS_WANTED.md).
- The source of a=5.025 Aa in Wyckoff 1963 (0.24% larger than Hirst et
  al. 1956).
