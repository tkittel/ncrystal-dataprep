# ZnS_sg216_Sphalerite

## Summary

- **Lattice parameter**: a=5.4093(2) Aa at 25C for pure synthetic ZnS
  (Skinner 1961, COD 9000107) instead of 5.4145(90) Aa (Jumpertz 1955, COD
  1100043, an electron density study with a less precise cell). Density
  from 4.078 to 4.090 g/cm3, Bragg edges 0.10% shorter in wavelength (first
  edge (111) from 6.252 to 6.246 Aa).
- Header: cell source, dead phonondb address replaced, OCLIMAX authors
  corrected, tool name dropped, note that both sites are cubic.
- VDOS curves unchanged, though about 1% softer than the later
  phonondb entry: the calorimetry of Gurevich et al. 2016 (Thermochim.
  Acta 641, 14, https://doi.org/10.1016/j.tca.2016.08.006) favours the
  phonondb curves (Cv at 50 K: file +5.6%, phonondb +2.3%, uncertainty
  0.6%).
- No measured total cross sections of ZnS were found in EXFOR.

## Review of the existing file

The file of NCrystal 4.4.6 cites Jumpertz (Z. Elektrochem. 59 (1955) 419,
COD 1100043), a=5.4145(90) Aa. Its uncertainty (0.17%) is large.
Precision measurements give 5.406-5.409 Aa:

| Source | a [Aa] |
| --- | --- |
| COD 1100043 (Jumpertz 1955, NCrystal 4.4.6) | 5.4145(90) |
| COD 1538617 (Juza, Rabenau and Pascher 1956) | 5.404 |
| COD 9000107 (Skinner 1961, pure synthetic, 25C, proposed) | 5.4093(2) |
| NBS Circular 539 vol. II (1953), 26C, 0.01-0.1% Cu | 5.4060 |
| Robie and Hemingway 1995, molar volume 23.83 cm3 | 5.4094 |
| mp-10695 (Materials Project) | 5.3874 |
| phonondb mp-10695 (PBEsol) | 5.3551 |

Skinner (Am. Mineral. 46 (1961) 1399, read in the original) measured
natural and synthetic sphalerites at 25C and gives 5.4093+-0.0002 Aa for
pure ZnS, consistent with the molar volume of Robie and Hemingway. It is
used.

Phase range: Robie and Hemingway give "cubic crystals to 1300 K",
wurtzite above. NBS Circular 539 has the transition at 1020C (1293K). The
file's 1293K is kept.

## Sources

- COD 1100043, 1538617, 9000107 (CC0), mp-10695 (CC BY 4.0).
- B. J. Skinner, Am. Mineral. 46 (1961) 1399 (read in the original).
- phonondb mp-10695 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
- Materials Project phonon DOS of mp-10695.
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://pubs.usgs.gov/bul/2131/report.pdf (public domain):
  sphalerite, p. 170, Cp and S from 298.15 to 1300K (typed into
  `scripts/plots.py`).
- EXFOR search (`ncdataprep exfor`): `'ZNS\b|ZN-S\b|ZINC.?SULF|SPHALER|
  BLENDE|WURTZ'` (10 subentries, none a total cross section of ZnS),
  `'30-ZN-CMP'` and `'16-S-CMP'` (none). No total cross section of ZnS.

## Structure

Zincblende (F-43m), Zn at (0,0,0), S at (1/4,1/4,1/4), a=5.4093 Aa:

![Structures compared](results/plots/structures.svg)

Both sites are cubic (-43m): displacements are isotropic, no uij.

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
against the later phonondb entry (analysed with phonopy,
`scripts/phonons.py`, no imaginary modes) and the total DOS of the
Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Zn | 0.01153 | 0.01056 | 0.01031 Aa^2 | 18.60 | 18.84 meV |
| S | 0.00887 | 0.00821 | 0.00798 Aa^2 | 34.09 | 34.46 meV |

The phonopy column uses a 27^3 mesh and is 2 to 2.5% low: converged
(meshes to 81^3, extrapolated) it is 0.01052 (Zn) and 0.00818 (S) Aa^2, so
the file is 9.7% and 8.5% above.

The file is about 1% softer. Heat capacity and entropy
against Robie and Hemingway (per mol of atoms, and the lower panel gives the
change of all phonon energies which would match the measured entropy,
positive when the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

At 298.15K the entropy of the file is 29.70 J/(K mol atoms), of phonondb
29.29 and of the Materials Project DOS 29.40, measured 29.35: the file is
1.4% too soft, phonondb 0.3% too stiff. At higher temperatures both
become too stiff, as expected from thermal expansion. Cv/Cp-1 at 298K is
-0.017 (file) and -0.019 (phonondb). The curves are kept. Measured
Debye-Waller factors (Moss et al. 1980) were not read.

## Validation

The file of NCrystal 4.4.6, the proposed file and the phonondb variant,
at 293.15 and 77K: only the Bragg edges move:

![Cross sections](results/plots/xs.svg)

No total cross section of ZnS is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity (to 400K: Cp - Cv is larger than the differences between the
candidates from 298.15K) and entropy (to 1300K) against Robie and Hemingway
1995, and of the phonon spectra, with the phonondb variant
(`output/ZnS_sg216_Sphalerite_phonondb.ncmat`) as an extra data file, and
the summary of `results/summary.md`. The low temperature calorimetry of
Gurevich et al. 2016, which tells the candidates apart, is not in `input/`
yet, so it is not shown.

## Open issues

- Question in `open.json`: the curves of NCrystal 4.4.6 or those of the
  later phonondb entry, which the calorimetry of Gurevich et al. 2016
  favours.
- Measured displacements (Moss, McMullan and Koetzle 1980) to check the
  msd of the curves (not read).

## References

- B. J. Skinner, Am. Mineral. 46 (1961) 1399
- E. A. Jumpertz, Z. Elektrochem. 59 (1955) 419,
  https://doi.org/10.1002/bbpc.19550590520 (COD 1100043)
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131
- V. M. Gurevich et al., Thermochim. Acta 641 (2016) 14,
  https://doi.org/10.1016/j.tca.2016.08.006
- S. C. Moss, R. K. McMullan and T. F. Koetzle, J. Chem. Phys. 73 (1980)
  495, https://doi.org/10.1063/1.439845 (not read)
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-10695,
  https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
