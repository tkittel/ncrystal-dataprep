# ZnO_sg186_ZincOxide

## Summary

- **Room temperature structure**: Kihara and Donnay (1985) at 293K (COD
  9004178: a=3.2494, c=5.2038 Aa, O z=0.3821) instead of their structure
  at 473K (COD 9004179: a=3.2533, c=5.2073, z=0.382). Density from 5.664
  to 5.681 g/cm3, Bragg edges up to 0.12% shorter in wavelength (first
  edge (100) from 5.635 to 5.628 Aa).
- Header: mineral name, phase range "0 to 2242K" (melting point of Robie
  and Hemingway 1995, was "Valid temperatures ... 0 to 2200 K"), more
  compatible entries, dead phonondb address replaced, OCLIMAX authors
  corrected, tool name dropped, note on the omitted uij.
- No uij: both sites are nearly isotropic in phonondb (largest and
  smallest msd differ by 2.3% for Zn and 0.6% for O, below
  `matutils.ANISO_THRESHOLD`).
- VDOS curves unchanged. They are about 4% too soft against the measured
  entropy, and the msd of Zn is 28-33% above the X-ray displacements.
  The later phonondb entry (PBEsol, with Born charges) is not better.
  Noted as an open issue.
- No measured total cross sections of ZnO were found in EXFOR.

## Review of the existing file

The file of NCrystal 4.4.6 cites model 2-c "at T = 473 K" of Kihara and
Donnay (Can. Mineral. 23 (1985) 647, COD 9004179). The same paper has the
structure at 293K (COD 9004178), in agreement with the other room
temperature structures:

| Source | T | a [Aa] | c [Aa] | z(O) |
| --- | --- | --- | --- | --- |
| COD 9004179 (Kihara and Donnay 1985, NCrystal 4.4.6) | 473K | 3.2533 | 5.2073 | 0.382 |
| COD 9004178 (Kihara and Donnay 1985, proposed) | 293K | 3.2494 | 5.2038 | 0.3821 |
| COD 2300112 (Sowa and Ahsbahs 2006, single crystal) | 293K | 3.2494(2) | 5.2054(2) | 0.3823(10) |
| COD 2300450 (Schreyer et al. 2014, powder) | 298K | 3.249308(18) | 5.205709(38) | 0.3790(6) |
| NBS Circular 539 vol. II (1953) | 26C | 3.249 | 5.205 | |
| mp-2133 (Materials Project) | | 3.2374 | 5.2221 | |
| phonondb mp-2133 (PBEsol) | | 3.2375 | 5.2266 | |

COD 9004178 is used (same source as before, at room temperature). The
uij of both Kihara entries look wrong (U11 three times U33, Ueq about
twice the other values, nearly equal for Zn and O. See UPSTREAM_ERRORS.md,
the paper was not checked). The file does not use them.

Phase range: Robie and Hemingway give hexagonal crystals to 1800K and a
melting point of 2242K. No other phase of ZnO exists at ambient
pressure.

## Sources

- COD 9004178, 9004179, 2300112, 2300450 (CC0), mp-2133 (CC BY 4.0).
- phonondb mp-2133 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/b6e707f8-ae4c-4315-a365-12c1de2a7a9e
- Materials Project phonon DOS of mp-2133.
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://pubs.usgs.gov/bul/2131/report.pdf (public domain):
  zincite, p. 227, Cp and S from 298.15 to 1800K (typed into
  `scripts/plots.py`). Their S(298.15K)=43.20 J/(K mol) is from the
  low-temperature calorimetry of Robie, Haselton and Hemingway (1989).
- EXFOR search (`ncdataprep exfor`): `'ZNO\b|ZN-O\b|ZINC.?OX|ZINCITE'` (17
  subentries, none a total cross section of ZnO), `'30-ZN-CMP'` and
  `'8-O-CMP'` (none). No total cross section of ZnO.

## Structure

Wurtzite (P6_3mc), Zn at (1/3,2/3,0), O at (1/3,2/3,0.3821):

![Structures compared](results/plots/structures.svg)

The sites have symmetry 3m, so their displacements could be anisotropic.
In phonondb (phonopy at 293K, `scripts/phonons.py`, and its structure has c
reversed and another origin, found by `phonons.match_setting`) the msd
along and across c are 0.00775 and 0.00757 Aa^2 (Zn), 0.00718 and
0.00714 Aa^2 (O): nearly isotropic, so no uij. The X-ray refinement of
Sowa and Ahsbahs agrees (U11 0.0068, U33 0.0061 for Zn).

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
against the later phonondb entry (no imaginary modes) and the total DOS
of the Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Zn | 0.00829 | 0.00785 | 0.00763 Aa^2 | 22.30 | 22.49 meV |
| O | 0.00759 | 0.00736 | 0.00715 Aa^2 | 54.71 | 54.98 meV |

The phonopy column (mesh 29x29x15) is 2.7 to 2.9% low: converged values
are Zn 0.00784, O 0.00736 Aa^2.

Heat capacity and entropy against Robie and Hemingway (per mol of atoms, and
the lower panel gives the change of all phonon energies which would match
the measured entropy, positive when the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

| | Cv/Cp-1 at 298K | 600K | phonon energies from S at 298K | 400K | 600K | 1000K |
| --- | --- | --- | --- | --- | --- | --- |
| file | -0.005 | -0.024 | +4.4% | +4.1% | +3.5% | +1.4% |
| phonondb | -0.007 | -0.025 | +3.6% | +3.3% | +2.6% | +0.4% |

At 298.15K the entropy of the file is 22.70 J/(K mol atoms), phonondb
22.49, the Materials Project DOS 22.46, measured 21.60 (CODATA's older
43.65 J/(K mol ZnO) would give 21.83, still 3.5% for the file). All
calculations are a few percent too soft. The measured displacements at
room temperature are smaller still:

![msd](results/plots/msd.svg)

Zn: file 0.0083, phonondb 0.0079 against Ueq 0.0065(4) (Sowa and Ahsbahs)
and Uiso 0.0062(2) (Schreyer et al.). O: file 0.0076, phonondb 0.0074
against 0.0075(11) and 0.0058(8). Scaling the phonon energies of the file
by 1.045 (to match the entropy at 298K) gives 0.0076 (Zn) and 0.0070 (O):
it removes a third of the difference for Zn. X-ray displacements can be
biased low (thermal diffuse scattering, absorption), and those of the
neutron study of Kisi and Elcombe (1989) and of Albertsson et al. (1989)
were not read. The evidence does not make the
curves clearly wrong, so they are kept. The phonondb variant is in
`output/ZnO_sg186_ZincOxide_phonondb.ncmat` for comparison.

## Validation

The file of NCrystal 4.4.6, the proposed file and the phonondb variant,
at 293.15 and 77K: the Bragg edges move slightly:

![Cross sections](results/plots/xs.svg)

No total cross section of ZnO is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`): plots of the heat
capacity (to 400K: Cp - Cv is larger than the differences between the
candidates from 298.15K) and entropy (to 1800K) against Robie and
Hemingway 1995, of the msd of Zn and O against the Ueq of Sowa and Ahsbahs
2006 (the Uiso of Schreyer et al. 2014, from a powder mixture, on
request), and of the phonon spectra, with the phonondb variant as an extra
data file, and the summary of `results/summary.md`. No heat capacities
below 298.15K and no neutron displacements are in `input/`, so they are
not shown.

## Open issues

- VDOS curves about 4% too soft (entropy) with Zn msd 28-33% above X-ray
  values: worth a look with the neutron displacements of Kisi and Elcombe
  1989 and Albertsson et al. 1989 (not read). A scaling of the
  phonon energies would be a simple fix if they confirm it.
- The uij of COD 9004178/9004179 (UPSTREAM_ERRORS.md).

## References

- K. Kihara and G. Donnay, Can. Mineral. 23 (1985) 647
- H. Sowa and H. Ahsbahs, J. Appl. Cryst. 39 (2006) 169,
  https://doi.org/10.1107/S0021889805042457
- M. Schreyer et al., J. Appl. Cryst. 47 (2014) 659,
  https://doi.org/10.1107/S1600576714003379
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131
- E. H. Kisi and M. M. Elcombe, Acta Cryst. C45 (1989) 1867,
  https://doi.org/10.1107/S0108270189004269 (not read)
- J. Albertsson, S. C. Abrahams and A. Kvick, Acta Cryst. B45 (1989) 34,
  https://doi.org/10.1107/S0108768188010109 (not read)
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2133,
  https://mdr.nims.go.jp/datasets/b6e707f8-ae4c-4315-a365-12c1de2a7a9e
