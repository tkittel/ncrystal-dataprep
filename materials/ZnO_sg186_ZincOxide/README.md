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
  corrected, tool name dropped, note on the omitted uij, note that the
  VDOS curves are too soft at low energies (Ma et al. 2013).
- No uij: both sites are nearly isotropic in phonondb (largest and
  smallest msd differ by 2.3% for Zn and 0.6% for O, below
  `matutils.ANISO_THRESHOLD`).
- **VDOS, proposed** (`output/ZnO_sg186_ZincOxide.ncmat`, a decision for
  the maintainer): the curves of phonondb mp-2133 (PBEsol, with Born
  charges) instead of those of NCrystal 4.4.6 (phonondb of 2018 through
  OCLIMAX). Against the heat capacity of bulk ZnO measured by Ma et al.
  2013 (1.9 to 303K), both are too soft at low energies, those of NCrystal
  4.4.6 more: harmonic Cv above the measured Cp by 27% and 50% at 10K, 32%
  and 43% at 20K, 15% and 18% at 50K (uncertainty 2%), entropy 4.4% and
  5.4% above at 298.15K. The msd of phonondb at 293K is 5% (Zn) and 3% (O)
  smaller, closer to the X-ray values of Zn. `results/` keeps the curves of
  NCrystal 4.4.6 until then.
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

COD 9004178 is used (same publication as the file of NCrystal 4.4.6, at
room temperature). The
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
- C. Ma, Q. Shi, B. F. Woodfield and A. Navrotsky, J. Chem. Thermodyn. 60
  (2013) 191: heat capacity of bulk ZnO from 1.9 to 303K, from the
  ThermoML archive of NIST TRC (`input/ma2013_thermoml.json`, data sets 1
  to 4: measured Cp, smoothed Cp, enthalpy and entropy, with uncertainties
  evaluated by NIST TRC). The paper itself is not open access and was not
  read.
- J. D. Cox, D. D. Wagman and V. A. Medvedev, CODATA Key Values for
  Thermodynamics (Hemisphere, 1989), final values as tabulated by CODATA
  at https://www.codata.info/resources/databases/key1.html: S(298.15K) of
  crystalline ZnO, 43.65(40) J/(K mol).
- Y. S. Touloukian, R. K. Kirby, R. E. Taylor and T. Y. R. Lee, Thermal
  Expansion: Nonmetallic Solids, Thermophysical Properties of Matter 13
  (IFI/Plenum, 1977): Table 94R (p. 444), recommended linear expansion
  coefficient of polycrystalline ZnO from 10 to 1500K (within 7%), for
  Cp - Cv.
- P. Gopal and N. A. Spaldin, "Polarization, piezoelectric constants and
  elastic constants of ZnO, MgO and CdO", arXiv:cond-mat/0507217: Table
  III (p. 7) quotes the elastic constants of ZnO measured by Brillouin
  scattering on polycrystalline films (Carlotti et al. 1995), C11 206,
  C12 118, C13 118 and C33 211 GPa: Reuss bulk modulus 147.9 GPa, for Cp
  - Cv.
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

The VDOS curves of NCrystal 4.4.6 (phonondb of 2018 and OCLIMAX, by K.
Ramic) against phonondb entry mp-2133 as retrieved in 2026 (analysed
with phonopy, `scripts/phonons.py`, no imaginary modes, proposed) and the
total DOS of the Materials Project:

![VDOS](results/plots/vdos.svg)

| | msd at 293.15K, NCrystal 4.4.6 | phonondb curve | phonopy | mean energy, NCrystal 4.4.6 | phonondb |
| --- | --- | --- | --- | --- | --- |
| Zn | 0.00829 | 0.00785 | 0.00763 Aa^2 | 22.30 | 22.49 meV |
| O | 0.00759 | 0.00736 | 0.00715 Aa^2 | 54.71 | 54.98 meV |

The phonopy column (mesh 29x29x15) is 2.7 to 2.9% low: converged values
are Zn 0.00784, O 0.00736 Aa^2. The curves of NCrystal 4.4.6 start at 7.25
meV, with E^2 below, those of phonondb at 2 meV.

### Heat capacity and entropy

Ma et al. 2013 measured the heat capacity of bulk ZnO (commercial, 99.99%
as stated by the supplier, oven dried) from 1.906 to 302.585 K by
relaxation calorimetry (PPMS), 59 points. The ThermoML archive of NIST TRC
holds these and the smoothed Cp, enthalpy and entropy (1 to 300 K), with
expanded uncertainties (95%) evaluated by NIST TRC: 2% for Cp from 11 K,
4 to 25% below, 3% for the entropy (the publication gives 43.1(4) J/(K mol
ZnO) at 298.15 K, 0.9%). The sample is bulk: its entropy at 298.15 K is
the value the abstract gives for bulk ZnO, and the nanophase samples of
the same publication are not in the archive (only a solid solution with
17.6% CoO, not used). The measured Cp follows T^3 from 3 to 9 K with a
constant Debye temperature of 410 to 412 K, with no sign of extra low
energy modes (nanocrystals would raise the low temperature Cp, not lower
it). Its entropy at 298.15 K agrees with Robie and Hemingway (43.09 against
43.20 J/(K mol ZnO), from the adiabatic calorimetry of Robie, Haselton and
Hemingway 1989).

The measured Cp against the harmonic Cv of both curves (log scales),
Cv/Cp-1 with the uncertainty of the measurement, and the entropy against
the smoothed entropy of the same publication (per mol of atoms):

![Ma et al. 2013](results/plots/ma.svg)

| T [K] | Cv/Cp-1, phonondb | NCrystal 4.4.6 | uncertainty | S/S-1, phonondb | NCrystal 4.4.6 | uncertainty |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | +24.4% | +51.3% | 4.3% | +26.6% | +53.5% | 8.7% |
| 10 | +26.7% | +50.0% | 2.1% | +25.5% | +51.2% | 3.2% |
| 20 | +32.0% | +42.9% | 2.0% | +30.2% | +46.1% | 3.0% |
| 30 | +26.2% | +32.1% | 2.0% | +29.4% | +39.2% | 3.0% |
| 50 | +15.2% | +17.8% | 2.0% | +21.9% | +27.1% | 3.0% |
| 75 | +8.2% | +9.5% | 2.0% | +15.8% | +19.0% | 3.0% |
| 100 | +4.4% | +5.3% | 2.0% | +12.1% | +14.5% | 3.0% |
| 150 | +2.4% | +2.9% | 2.0% | +8.2% | +9.8% | 3.0% |
| 200 | +1.5% | +1.9% | 2.0% | +6.4% | +7.7% | 3.0% |
| 298.15 | -0.6% | -0.4% | 2.0% | +4.4% | +5.4% | 3.0% |

Against the smoothed values (data sets 2 and 4). The mean over the
measured points (all 59 used), phonondb against NCrystal 4.4.6, with the
mean uncertainty:

| T [K] | 1.9-5 | 5-10 | 10-20 | 20-40 | 40-70 | 70-100 | 100-200 | 200-305 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| phonondb | +25.9% | +25.1% | +30.0% | +26.8% | +13.8% | +6.3% | +2.5% | +0.4% |
| NCrystal 4.4.6 | +52.7% | +51.0% | +46.8% | +33.5% | +16.2% | +7.4% | +3.1% | +0.7% |
| uncertainty | 10.3% | 4.2% | 2.1% | 2.0% | 2.0% | 2.0% | 2.0% | 2.0% |

The total DOS of the Materials Project (not a data file candidate, a
coarse histogram at low energies) gives -30%, -18%, +4%, +16%, +15% and
+5% at 5, 10, 20, 30, 50 and 100 K.

No Cp - Cv correction is applied: Cp - Cv = T V beta^2 K (expansion of
Touloukian et al. 1977, Reuss bulk modulus 147.9 GPa from the elastic
constants of Carlotti et al. 1995) is below 0.02% of Cp up to 150K, 0.07%
at 200K and 0.3% at 298K. From about 200 K both curves are within the
uncertainty of the measured Cp.

Both curves are too soft at low energies, and neither agrees with the
measurements within their uncertainty below 150 K. The T^3 limit of the Cv
of phonondb corresponds to a Debye temperature of 381 K (measured 410 K):
its acoustic phonons are about 7% too soft. The curves of NCrystal 4.4.6
give 358 K: they are extrapolated as E^2 below 7.25 meV from a point where
their VDOS already rises faster than E^2. The candidates differ by more
than the uncertainty only below about 50 K (heat capacity) and 60 K
(entropy). Near room temperature the entropy of both is too high (4.4% and
5.4% at 298.15 K, Robie and Hemingway: 4.1% and 5.1%).

At higher temperatures, against Robie and Hemingway (lower panel: the
change of all phonon energies which would match the measured entropy,
positive when the curves are too soft):

![Heat capacity and entropy](results/plots/thermo.svg)

| | Cv/Cp-1 at 298K | 600K | phonon energies from S at 298K | 400K | 600K | 1000K | 1800K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | -0.5% | -2.4% | +5.7% | +4.8% | +3.8% | +1.4% | -5.3% |
| phonondb | -0.7% | -2.5% | +4.6% | +3.8% | +2.8% | +0.5% | -6.1% |

At 298.15K the entropy of NCrystal 4.4.6 is 22.70 J/(K mol atoms),
phonondb 22.49, the Materials Project DOS 22.46, measured 21.60 (Robie and
Hemingway) and 21.55 (Ma et al.). The CODATA key value, 43.65(40) J/(K mol
ZnO), would give 21.83, still 3.5% for NCrystal 4.4.6. Above about 1200 K
the phonons soften with thermal expansion, which the softer curves of
NCrystal 4.4.6 match by accident.

### Displacements

The measured displacements at room temperature are smaller still:

![msd](results/plots/msd.svg)

Zn: NCrystal 4.4.6 0.0083, phonondb 0.0078 against Ueq 0.0065(4) (Sowa and
Ahsbahs) and Uiso 0.0062(2) (Schreyer et al.). O: 0.0076 and 0.0074
against 0.0075(11) and 0.0058(8). Scaling the phonon energies to match the
entropy at 298K (by 1.057 for NCrystal 4.4.6, 1.046 for phonondb) gives
0.0074 and 0.0072 (Zn), 0.0069 and 0.0068 (O): it removes about half of the
difference for Zn. X-ray displacements can be biased low (thermal diffuse
scattering, absorption), and those of the neutron study of Kisi and
Elcombe (1989) and of Albertsson et al. (1989) were not read.

### Choice

phonondb mp-2133 is proposed (`output/ZnO_sg186_ZincOxide.ncmat`): its
heat capacity and entropy are closer to Ma et al. 2013 at all temperatures
measured, beyond the uncertainties below 50 to 60 K (half the excess of
the curves of NCrystal 4.4.6 from 2 to 10 K), and its msd is closer to the
measured displacements of Zn (O: both within the uncertainty of Sowa and
Ahsbahs). The curves of NCrystal 4.4.6 are closer only to the entropy of
Robie and Hemingway above about 1200 K, where neither harmonic curve holds.
Neither candidate agrees with the measurements within their uncertainties
below 150 K. `results/ZnO_sg186_ZincOxide.ncmat` keeps the curves of
NCrystal 4.4.6, with a header note that they are too soft, until the
maintainer decides.

## Validation

NCrystal 4.4.6, the same with the structure at 293K, and the proposed file,
at 293.15 and 77K. The structure moves the Bragg edges slightly. The curves
of phonondb (smaller msd) lower the cross section without Bragg scattering
by 3 to 4.3% at 1 to 2 Aa and that beyond the Bragg cut-off by 1.4% at 8
Aa (293.15K, 1.5% at 77K):

![Cross sections](results/plots/xs.svg)

No total cross section of ZnO is in EXFOR. Delivered to ncrystal-datalib
(`results/datalib/`, written by `scripts/plots.py`) for the proposed file
as final: plots of the heat capacity against the measured Cp of Ma et al.
2013 (1.9 to 303 K, with uncertainties) and Robie and Hemingway 1995 (to
310 K, the end of the measurements: from about 200 K both candidates are
within the uncertainty of the measured Cp), of the entropy against Ma et
al. (smoothed, from 3 K) and Robie and Hemingway (to 1800K), of the msd of
Zn and O against the Ueq of Sowa and Ahsbahs 2006 (the Uiso of Schreyer et
al. 2014, from a powder mixture, on request), and of the phonon spectra,
and the summary of `results/summary.md`. No neutron displacements are in
`input/`, so they are not shown.

## Open issues

- Question in `open.json`: the curves of phonondb mp-2133 (proposed) or
  those of NCrystal 4.4.6.
- Both candidates too soft: acoustic phonons about 7% too soft in
  phonondb (heat capacity from 2 to 150 K), entropy 4.4% too high at
  298.15K, Zn msd 21% above X-ray values. The neutron displacements of
  Kisi and Elcombe 1989 and Albertsson et al. 1989 (not read) could
  test the msd.
- The uij of COD 9004178/9004179 (UPSTREAM_ERRORS.md).

## References

- K. Kihara and G. Donnay, "Anharmonic thermal vibrations in ZnO", Can.
  Mineral. 23 (1985) 647 (no DOI)
- H. Sowa and H. Ahsbahs, J. Appl. Cryst. 39 (2006) 169,
  https://doi.org/10.1107/S0021889805042457
- M. Schreyer et al., J. Appl. Cryst. 47 (2014) 659,
  https://doi.org/10.1107/S1600576714003379
- R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
  (1995), https://doi.org/10.3133/b2131
- C. Ma, Q. Shi, B. F. Woodfield and A. Navrotsky, J. Chem. Thermodyn. 60
  (2013) 191, https://doi.org/10.1016/j.jct.2013.01.004 (values from the
  ThermoML archive of NIST TRC, paper not read)
- E. H. Kisi and M. M. Elcombe, Acta Cryst. C45 (1989) 1867,
  https://doi.org/10.1107/S0108270189004269 (not read)
- J. Albertsson, S. C. Abrahams and A. Kvick, Acta Cryst. B45 (1989) 34,
  https://doi.org/10.1107/S0108768188010109 (not read)
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2133,
  https://mdr.nims.go.jp/datasets/b6e707f8-ae4c-4315-a365-12c1de2a7a9e
