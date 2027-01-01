# MgF2_sg136_MagnesiumFlouride

## Summary

- **Cell corrected**: c=3.0519 instead of 3.0159 Aa (a misprint in Table 1
  of the cited paper, copied by COD 9007534). a=4.6213 Aa is kept. Volume
  +1.2%, density from 3.212 to 3.175 g/cm3, Bragg edges of reflections with
  l>0 up to 1.2% longer in wavelength (e.g. (101) from 5.051 to 5.093 Aa).
- **uij added** for both sites: shapes of the displacements at 293K from
  phonondb (PBEsol phonons of mp-1249). The single crystal neutron uij of
  Vidal-Valat et al. (1979) at 300K have the same shapes.
- F listed at (.3028,.3028,0) as in the CIF, instead of (.1972,.8028,1/2).
- Header: notes the cell fix, adds journal and mineral name, drops the
  dead phonondb address, the tool name and COD 1526229 (a structure at 1.7
  GPa) from the compatible list, and gives the heat capacity and msd of
  the VDOS against measurements.
- **VDOS curves unchanged** in `results/` (phonondb 2018 and OCLIMAX).
  Too soft at low energies: Cv is 9 to 11% above the measured Cp of Todd
  (1949) from 54 to 80K, and the entropy gain from 51 to 298K 2.8% above
  the measured one.
- **No candidate passes all checks**: every one has Cv above the measured
  Cp somewhere from 54 to 95K, beyond its accuracy of 0.3%, none is within
  0.3% of the measured entropy gain from 51 to 298K, and all give msd at
  300K above the two refinements that agree with each other (neutron
  1979, X-ray 1981). The proposal is the best compromise (see Choice), by
  a small margin over the Materials Project.
- **Proposed** (`output/MgF2_sg136_MagnesiumFlouride.ncmat`): the VDOS of
  our own DFPT (LDA, semicore Mg, with Born charges) at the measured cell,
  where the LDA gives -26 kbar (see Own calculation). Best against the
  measured phonons: dispersion mean +2.1%, rms 3.6% (Materials Project
  +2.4%, 7.3%), sound velocities within -0.5 to +2.5% apart from the soft
  [110] shear wave (+8%, imaginary in the Materials Project), B1g at 2.64
  THz (measured 2.68 to 2.76) and the LO-TO splitting (highest LO 18.40
  THz, infrared 18.51). msd at 300K Mg +23% and F +12% above the neutron
  values (Materials Project +40% and +19%). Single crystal cross sections
  at 293K within 1% of the Materials Project above 0.65 nm (0.45 to 2 nm:
  1 to 5% above the monochromatic data, 2% above to 7% below the time of
  flight data). Against: Cv 2.6 to 5.2% above the measured Cp from 54 to
  115K (Materials Project 2.3 to 4.3%), so too soft at low energies, the
  entropy gain from 51 to 298K 0.8% high (Materials Project 0.6%), thermal
  neutrons at 293K (0.1 to 0.3 nm) 5 to 9% below the time of flight data
  (Materials Project and 4.4.6 within 3%), and cross sections at 373 and
  523K 2 to 6% low above 1 nm, as for all candidates.
- **Materials Project** (mp-1249, pheasy, with Born charges,
  `output/MgF2_sg136_MagnesiumFlouride_mp.ncmat`, extra file): closest to
  the heat capacity (+2.3 to +4.3% from 54 to 115K), the entropy gain
  (+0.6%) and the thermal neutron cross section at 293K, with the LO-TO
  splitting (highest LO 18.38 THz), but its force constants are unstable:
  the [110] shear branch is imaginary along Gamma-M up to xi=0.22 (down to
  -1.48 THz), the dispersion rms is 7.3% and the msd at 300K are 7% (F)
  and 14% (Mg) above those of the proposed file.
- **Own DFPT at the relaxed cell** (`output/..._dfpt.ncmat`, extra
  file): at the LDA volume, 2.5% below the measured one, the B1g mode is
  20% low and the modes above 8 THz 1 to 7% high, so Cv is 2.4 to 3.2%
  below Cp above 150K (more than Cp - Cv) while still up to 3.2% above it
  from 54 to 95K, and the entropy gain from 51 to 298K is 1.7% low. Its
  msd are the closest to the neutron values (Mg +19%, F +11%).
- All candidates share one limitation: at 77K the measured cross section
  from 0.3 to 1.5 nm is 18 to 33% below them. The incoherent elastic
  scattering of Mg alone is larger than all the scattering measured, so the
  incoherent approximation for the coherent inelastic scattering cannot
  be the only cause (see Cross sections).
- **Validation data**: Cp (Todd 1949), S(298K), msd and uij at 52 and
  300K (Vidal-Valat et al. 1979, Vidal et al. 1981, Baur 1976, Baur and
  Khan 1971, msd also from the lattice dynamics of Galtier, as extra),
  single crystal cross sections at 77 to 523K (Barker et al. 2008, digitised), zone
  centre frequencies, sound velocities (Almairac and Benoit 1974) and
  their measured dispersion (Fig. 4, digitised).

## Review of the existing file

The file cites COD 9007534 (via AMCSD 0009407): W. H. Baur and A. A. Khan,
"Rutile-type compounds. IV. SiO2, GeO2 and a comparison with other
rutile-type structures", Acta Cryst. B 27, 2133 (1971). Its c is not that
of MgF2:

| Source | a [Aa] | c [Aa] | c/a | F x |
| --- | --- | --- | --- | --- | --- |
| COD 9007534 (NCrystal 4.4.6) | 4.6213 | 3.0159 | 0.6526 | 0.3028 |
| NBS Circular 539 vol. IV (1955), 27C | 4.623 | 3.052 | 0.6602 | |
| COD 9007434 (Baur 1956) | 4.625 | 3.052 | 0.6599 | 0.303 |
| COD 9009075 (Wyckoff 1963) | 4.623 | 3.052 | 0.6602 | 0.303 |
| COD 1526229 (Haines et al. 2001, 1.7 GPa) | 4.5967 | 3.0376 | 0.6608 | 0.3018 |
| Baur 1976, X-ray | 4.6213 | 3.0519 | 0.6604 | 0.30293 |
| Vidal et al. 1981, X-ray, 300K | 4.628 | 3.045 | 0.6580 | 0.3032 |
| Simoni et al. 2025, neutron, sintered, RT | 4.6389 | 3.0420 | 0.6558 | 0.3024 |
| mp-1249 (Materials Project) | 4.6152 | 3.0478 | 0.6604 | 0.3029 |
| phonondb mp-1249 (PBEsol) | 4.6358 | 3.0647 | 0.6611 | 0.3033 |

1. All other sources have c/a=0.656-0.661, the file of NCrystal 4.4.6
   0.653 (1.2% less).
2. The NBS powder pattern (Swanson, Fuyat and Ugrinic, read in the
   original) has measured d(002)=1.526 and d(101)=2.545 Aa. The corrected
   cell gives 1.526 and 2.547, that of NCrystal 4.4.6 1.508 and 2.526. NBS
   gives a density of 3.172 g/cm3 from its cell (corrected cell 3.175,
   NCrystal 4.4.6 3.212).
3. 3.0159 is a misprint in Table 1 of the paper, copied by COD: the c/a
   of that table (0.66040) and Table 5 of the paper (c=3.0519(1), V=65.18
   Aa^3) need c=3.0519, as does the later refinement of Baur (1976): a=
   4.6213(1), c=3.0519(1) Aa, F x=0.30293(6). Vidal et al. (1981) have
   a=4.628(5), c=3.045(3) Aa (X-ray), x=0.3032(2) (neutron).
4. Simoni et al. 2025 (Rietveld of neutron powder data) give a density of
   3.17 g/cm3 for their MgF2.

COD 1526229 (Haines et al. 2001) is their refinement at 1.7 GPa (Table
I of the paper, not stated in the entry), hence its cell 0.5% smaller
than the others: dropped from the "also compatible" list. mp-1249 and the
two COD entries with c=3.052 stay.

Other header points: the phase range 0 to 1536K agrees with NIST-JANAF
(melting at 1536K). The phonondb address
(phonondb.mtl.kyoto-u.ac.jp) no longer resolves: replaced by the entry in
the NIMS Materials Data Repository, a later calculation of the same entry.
"Structure converted with ncrystal_onlinedb2ncmat" names a tool which no
longer exists.

## Sources

- COD 9007534, 9007434, 9009075, 1526229 (CC0), mp-1249 (CC BY 4.0).
- phonondb mp-1249 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5.
  The repository has moved to UUID addresses, so `scripts/fetch.py` has
  its own fetch for it (see Open issues).
- Materials Project force constants of mp-1249 (VASP, fitted with pheasy
  on a 3x3x4 supercell, CC BY 4.0), with the Born charges and dielectric
  tensor of the same calculation (`input/mp-1249_born.json`, applied by
  `phonons.load_mp`), fetched with its API (`fetch.mp_force_constants`,
  `fetch.mp_born`). The Materials Project recalculated these force
  constants in December 2026, at the same cell and supercell. The earlier
  ones had no imaginary modes (msd at 293K from phonopy Mg 0.0056, F
  0.0083 Aa^2, Cv/Cp-1 +1.2 to +3.9% from 54 to 115K, [110] shear wave
  34% fast, dispersion rms 5.4%). The recalculated ones without Born
  charges have imaginary modes along [100] and [110] near Gamma (52 of a
  24x24x36 mesh, down to -1.77 THz, msd Mg 0.0062, F 0.0091), and with
  them 34 (down to -1.47 THz, msd Mg 0.0073, F 0.0103): the
  recalculation makes them unstable, and the Born charges raise the msd
  of the soft modes further.
- NIST-JANAF table F-072 (MgF2, crystal), Cp and S per mol of MgF2. Its
  values below 298K come from Todd (1949).
- S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115, Table I: Cp of a MgF2
  powder from 54 to 296K, adiabatic calorimetry, accuracy 0.3%, and the
  entropy at 298.16K, 13.68(7) cal/(K mol), of which 0.54 is extrapolated
  below 51K (`input/todd1949_table1.csv`).
- G. Vidal-Valat, J.-P. Vidal, C. M. E. Zeyen, K. Kurki-Suonio, Acta
  Cryst. B 35 (1979) 1584: single crystal neutron diffraction (D9, ILL) at
  300 and 52K, Tables 3 and 4 (uij, x, extinction for three extinction
  models) and Table 9 (principal msd, with the X-ray values of Niederauer
  and Gottlicher 1970 and Baur and Khan 1971, and the lattice dynamics of
  Galtier 1978) (`input/vidalvalat1979_*.csv`). Extinction is strong (y
  down to 0.47), and the Ueq depend on its model: their model (1), the
  authors' result (with a third of the model range in its errors),
  gives the largest values, model (3) (as good a fit) 5 to 14% less,
  model (2) (rejected, worst fit) 18 to 77% less. Thermal diffuse
  scattering is negligible there (0.01%).
- J. P. Vidal, G. Vidal-Valat, M. Galtier, K. Kurki-Suonio, Acta Cryst. A
  37 (1981) 826, Table 2: X-ray uij at 300K (values typed into
  `scripts/plots.py`).
- W. H. Baur, Acta Cryst. B 32 (1976) 2200, Table 4: X-ray beta at room
  temperature (typed into `scripts/plots.py`).
- J. G. Barker, D. F. R. Mildner, J. A. Rodriguez, P. Thiyagarajan, J.
  Appl. Cryst. 41 (2008) 1003: total cross sections of single crystals,
  Fig. 2 (time of flight, 293 and 77K) and Fig. 3 (monochromatic beams,
  77, 293, 373 and 523K), digitised (`input/barker2008_fig*.csv`, see
  Digitising). Table 3 gives the mean Sigma/lambda above 0.8 nm, A =
  6.32(13) (293K) and 1.49(7) 1/(m nm) (77K), and Table 2 N = 3.071 MgF2
  per barn and metre.
- R. Almairac, C. Benoit, J. Phys. C 7 (1974) 2614, Table 4 (zone centre
  frequencies: Raman, infrared, neutron) and Table 5 (sound velocities:
  ultrasonic, neutron) (`input/almairac1974_table*.csv`), and Fig. 4
  (measured dispersion at room temperature, with the points of Kahn et al.
  1968, digitised: `input/almairac1974_fig4.csv`, see Digitising).
- S. P. S. Porto, P. A. Fleury, T. C. Damen, Phys. Rev. 154 (1967) 522,
  Table I: Raman frequencies at room temperature
  (`input/porto1967_table1.csv`), B1g 92, Eg 295, A1g 410 and B2g 515
  1/cm. Table 4 of Almairac and Benoit quotes them as 2.76, 8.85, 12.30
  and 15.45 THz, converted with 1/cm = 0.03 THz: 0.002 to 0.011 THz above
  the exact conversion (2.758, 8.844, 12.291, 15.439 THz).
- EXFOR 21660011 and 21660023: L. Koester, K. Knopf, W. Waschkowski, Z.
  Phys. A 292 (1979) 95, MgF2 powder, per formula unit. A full search of
  the EXFOR JSON for Mg and F compound targets found no other MgF2 total
  cross sections.
- H. E. Swanson, R. K. Fuyat, G. M. Ugrinic, NBS Circular 539, vol. IV, 33
  (1955), https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v4.pdf
- Left out: M. Simoni et al., J. Chem. Phys. 163 (2025) 164503
  (https://doi.org/10.1063/5.0294270): their msd of F (Table VI) is from
  Rietveld refinements of a sintered MgF2-AlF3 composite, and the table
  does not say which phase. Their cell (Table II) is in the table above.

## Structure

COD 9007534 with c=3.0519 Aa, F at (.3028,.3028,0) as in the CIF. The
Bragg cross sections with the corrected cell agree with those of the
entries with c=3.052 (COD 9007434, 9009075, mean difference 0.96%, 1.0% for
mp-1249), and the file of NCrystal 4.4.6 stands out at the reflections
with l>0 (1.85%):

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, odd Gamma-centred mesh 17x17x27, no
imaginary modes (`scripts/phonons.py`):

| Site | U11=U22 | U33 | U12 | Eigenvalues (axes) | Anisotropy |
| --- | --- | --- | --- | --- | --- |
| F (.3028,.3028,0) | 0.00955 | 0.007054 | -0.003984 | 0.0135 [1-10], 0.0071 [001], 0.0056 [110] | 0.91 |
| Mg (0,0,0) | 0.006431 | 0.004991 | -0.0005882 | 0.0070 [1-10], 0.0058 [110], 0.0050 [001] | 0.34 |
| F, neutron, 300K (Vidal-Valat et al. 1979) | 0.0087(2) | 0.0062(2) | -0.0034(2) | 0.0121 [1-10], 0.0062 [001], 0.0053 [110] | 0.86 |
| Mg, neutron, 300K | 0.0053(3) | 0.0036(3) | -0.0004(2) | 0.0057 [1-10], 0.0049 [110], 0.0036 [001] | 0.44 |
| F, neutron, 52K | 0.0041(2) | 0.0030(2) | -0.0005(2) | 0.0046 [1-10], 0.0036 [110], 0.0030 [001] | 0.43 |
| Mg, neutron, 52K | 0.0023(3) | 0.0020(3) | +0.0003(2) | 0.0026 [110], 0.0020 [1-10], 0.0020 [001] | 0.27 |
| F, COD 9007534 (X-ray) | 0.01287 | 0.01101 | -0.00281 | 0.0157 [1-10], 0.0110 [001], 0.0101 [110] | 0.46 |
| Mg, COD 9007534 (X-ray) | 0.00844 | 0.00751 | -0.00065 | 0.0091 [1-10], 0.0078 [110], 0.0075 [001] | 0.19 |

Both sites are well above `matutils.ANISO_THRESHOLD` (0.05). F moves most
perpendicular to its short (apical) bond to Mg along [110]. The single
crystal neutron uij of Vidal-Valat et al. (1979) at 300K (also in Table 2
of Vidal et al. 1981, whose X-ray uij at 300K agree with them) have the
same shapes: eigenvalues over Ueq 1.54, 0.79, 0.67 for F (phonondb 1.55,
0.81, 0.64) and 1.21, 1.04, 0.76 for Mg (1.18, 0.97, 0.84), with the same
sign of U12. At 52K the measured shapes are much rounder (F 1.24, 0.97,
0.81, Mg U12 of the other sign), as zero point motion is nearly isotropic.
NCrystal uses one shape at all temperatures, so the 293K shape of the file
exaggerates the anisotropy at low temperatures, a limitation of the
format. The lattice dynamics in Vidal et al. (1981, shell model fitted to
inelastic neutron data) gives Mg 0.0066, 0.0046, -0.0006 and F 0.0065,
0.0068, -0.0034 Aa^2 (U11, U33, U12, the text of its appendix prints
+0.0006 for Mg U12).

The uij of COD 9007534 come from the beta of Table 1 of Baur and Khan
(1971), a re-refinement of hk0 film data (49 reflections, R=6.2%): only
U11 and U12 were refined, beta33 is converted from an isotropic B, and COD
computed U33 with the misprinted c (0.01128 and 0.00769 with c=3.0519).
Baur (1976) refined isotropic ellipsoids (F U11=0.0104, U33=0.0101, U12=0,
Mg 0.0077, 0.0075, 0) from other X-ray data. Neither can set the shapes,
so the phonondb shapes are kept.
The choice hardly matters for cross sections: uij of phonondb, of the CIF,
or none change the Bragg cross section by at most 0.035 barn/atom (about
1%):

![uij compared](results/plots/uij.svg)

The uij belong to the listed positions: `check_uij` in `scripts/plots.py`
compares the structure factors of NCrystal (d>0.6 Aa) with an independent
sum over all 6 atoms with transformed uij (939 reflections, d>0.5 Aa).
They agree to 6e-9, while U12 of F negated gives deviations up to 9.
Listing F at (.1972,.8028,1/2) needs U12 negated.

## Dynamics

### Candidates

| Label | VDOS from | File |
| --- | --- | --- |
| NCrystal 4.4.6 | phonondb of 2018 (PBEsol) with OCLIMAX (K. Ramic) | `results/` (curves unchanged) |
| phonondb | phonondb mp-1249 (NIMS repository, PBEsol, Born charges), phonopy | `output/..._phonondb.ncmat` |
| Materials Project | force constants of mp-1249 (pheasy, Born charges, unstable), phonopy | `output/..._mp.ncmat` |
| own DFPT, relaxed | Quantum ESPRESSO, LDA, Born charges, at the relaxed cell (see Own calculation), phonopy | `output/..._dfpt.ncmat` |
| own DFPT, measured | the same at the measured cell (see Own calculation), phonopy | `output/MgF2_sg136_MagnesiumFlouride.ncmat` (proposed) |

All files have the same structure and uij shapes. The phonopy analysis
(`scripts/phonons.py`, mesh 17x17x27, no imaginary modes apart from 124
of the Materials Project, down to -1.45 THz, left out) gives the VDOS,
the uij, the frequencies at Gamma, the sound velocities (from the
acoustic branch of the right polarisation at 0.01 1/Aa) and the branches
along the measured directions.

![VDOS](results/plots/vdos.svg)

VDOS per principal axis of the displacements of phonondb
(`output/vdos_phonondb.txt`, for a future format, the msd from each curve
reproduces the eigenvalues of phonopy):

![VDOS per axis](results/plots/vdos_axes.svg)

### Against the measurements

Single crystal total cross sections first (what lenses, prisms and
windows of MgF2 depend on), then Bragg intensities (msd), then the
thermodynamics and phonons. Ratios are measured over calculated.

| | 4.4.6 | phonondb | Materials Project | own DFPT, relaxed | own DFPT, measured (proposed) |
| --- | --- | --- | --- | --- | --- |
| 293K, time of flight, 0.1-0.2 / 0.2-0.3 nm | 0.999 / 0.973 | 1.045 / 1.012 | 1.002 / 0.972 | 1.102 / 1.062 | 1.093 / 1.050 |
| 293K, time of flight, 0.3-0.45 / 0.45-0.65 / 0.65-0.9 / 0.9-1.5 nm | 0.930 / 0.948 / 0.990 / 1.045 | 0.954 / 0.964 / 1.003 / 1.057 | 0.939 / 0.966 / 1.013 / 1.069 | 0.989 / 0.994 / 1.032 / 1.087 | 0.975 / 0.979 / 1.016 / 1.070 |
| 293K, monochromatic, 0.45-0.65 / 0.65-0.9 / 0.9-1.5 / 1.5-2 nm | 0.920 / 0.964 / 0.969 / 0.945 | 0.935 / 0.977 / 0.981 / 0.956 | 0.938 / 0.986 / 0.992 / 0.967 | 0.964 / 1.005 / 1.008 / 0.982 | 0.949 / 0.989 / 0.992 / 0.966 |
| 373K, monochromatic, same bins | 0.953 / 1.003 / 1.016 / 1.032 | 0.967 / 1.016 / 1.028 / 1.043 | 0.972 / 1.025 / 1.038 / 1.055 | 0.997 / 1.045 / 1.057 / 1.072 | 0.980 / 1.027 / 1.038 / 1.053 |
| 523K, monochromatic, same bins | 0.834 / 0.914 / 1.000 / 1.040 | 0.846 / 0.925 / 1.011 / 1.051 | 0.850 / 0.933 / 1.021 / 1.061 | 0.870 / 0.950 / 1.038 / 1.078 | 0.856 / 0.935 / 1.021 / 1.060 |
| 77K, time of flight, 0.1-0.2 / 0.2-0.3 nm | 1.303 / 1.072 | 1.361 / 1.115 | 1.311 / 1.053 | 1.430 / 1.155 | 1.419 / 1.157 |
| 77K, time of flight, 0.3-0.45 / 0.45-0.65 / 0.65-0.9 / 0.9-1.5 nm | 0.685 / 0.673 / 0.743 / 0.816 | 0.698 / 0.679 / 0.748 / 0.820 | 0.679 / 0.676 / 0.748 / 0.823 | 0.709 / 0.685 / 0.753 / 0.825 | 0.708 / 0.685 / 0.753 / 0.825 |
| Powder, 1.26 and 5.19 eV (Koester) | 1.001, 1.004 | 1.001, 1.004 | 1.001, 1.004 | 1.001, 1.004 | 1.001, 1.004 |
| msd at 300K, Mg / F [Aa^2] (neutron 0.0047(3) / 0.0079(2), X-ray 1981 0.0049 / 0.0079, Baur 1976 0.0076 / 0.0103) | 0.0063 / 0.0096 | 0.0063 / 0.0091 | 0.0066 / 0.0094 | 0.0056 / 0.0088 | 0.0058 / 0.0088 |
| msd at 300K over neutron - 1, Mg / F | +33 / +22% | +33 / +15% | +40 / +19% | +19 / +11% | +23 / +12% |
| msd at 52K, Mg / F [Aa^2] (neutron 0.0022(3) / 0.0037(2)) | 0.0027 / 0.0039 | 0.0027 / 0.0038 | 0.0028 / 0.0039 | 0.0025 / 0.0037 | 0.0026 / 0.0038 |
| Cv/Cp - 1 at 54 / 62 / 80 / 115K | +10.8 / +11.1 / +9.3 / +5.4% | +7.4 / +8.1 / +7.0 / +4.0% | +2.5 / +3.9 / +4.0 / +2.3% | +2.4 / +3.1 / +2.0 / -0.8% | +3.4 / +4.8 / +4.8 / +2.6% |
| Cv/Cp - 1 at 156 / 206 / 256 / 296K | +2.5 / +0.9 / -0.6 / -0.9% | +1.6 / +0.3 / -1.0 / -1.3% | +0.5 / -0.4 / -1.5 / -1.6% | -2.4 / -2.6 / -3.2 / -3.0% | +0.7 / -0.3 / -1.4 / -1.6% |
| Entropy gain 51 to 298.16K, J/(K mol MgF2) (Todd, measured, 54.98) | 56.54 (+2.8%) | 55.99 (+1.8%) | 55.30 (+0.6%) | 54.06 (-1.7%) | 55.43 (+0.8%) |
| S(298.16K), J/(K mol MgF2) (Todd 57.24(29), 2.26 of it extrapolated below 51K) | 58.70 (+2.6%) | 58.04 (+1.4%) | 57.26 (+0.0%) | 55.97 (-2.2%) | 57.33 (+0.2%) |
| Sound velocities, 8 waves (ultrasonic) | not known | -0.7 to -4.2% | -0.7 to +3.6%, [100] longitudinal and [110] shear [1-10] imaginary | 0.0 to +6.3%, [110] shear [1-10] +6.3% | -0.5 to +2.5%, [110] shear [1-10] +8.3% |
| Gamma, B1g / B1u / Eg (neutron 2.68 / 6.30 / 8.77 THz) | not known | 2.45 / 5.95 / 8.67 | 2.33 / 6.04 / 8.77 | 2.19 / 6.08 / 9.12 | 2.64 / 6.06 / 8.73 |
| Dispersion, 126 points above 1 THz, mean / rms of f/f_calc-1 (nearest branch) | not known | +4.0 / 5.4% | +2.4 / 7.3% | +2.5 / 6.4% | +2.1 / 3.6% |
| Same, 48 points from 1 to 4 THz | not known | +5.3 / 6.8% | +3.1 / 11.1% | +4.2 / 9.3% | +1.7 / 3.6% |
| LO along a, highest (infrared 18.51 THz) | not known | 18.28 | 18.38 | 19.02 | 18.40 |

The 4.4.6 curves come from an earlier version of the phonondb calculation
and behave like it, with a little more F weight below 20 meV (msd of F
6% higher). Sound velocities, Gamma frequencies and branches of 4.4.6 are
not known (only its VDOS is).

Notes on the comparison:

- At 293K the two kinds of measurement of Barker et al. differ: the time
  of flight data (SAND) have A = 6.32(13), the monochromatic ones about
  5.8 1/(m nm) above 0.8 nm (squares of Fig. 3, scatter 5.1 to 6.3). The
  candidates are between them (Sigma/lambda at 1 nm: 4.4.6 6.15,
  phonondb 6.07, Materials Project 6.00, own DFPT 5.91 at the relaxed and
  6.00 at the measured cell, in 1/(m nm)). For 50 mm of MgF2 at 1 nm and
  293K this is a transmission of 0.735, 0.738, 0.741, 0.744 and 0.741,
  against 0.729 (time of flight) and 0.74 to 0.76 (monochromatic). At 77K
  all give 0.910 to 0.912.
- Thermal neutrons (time of flight, 0.1-0.3 nm): at 293K 4.4.6 and the
  Materials Project are within 3% of the data, phonondb 1 to 5%, the own
  DFPT 5 to 9% (measured cell) and 6 to 10% (relaxed) below them. At 77K
  the data are 5 to 43% above all
  curves. Barker et al. saw no Bragg dips and fit this part with an extra
  lambda^-4 term meant for anharmonic effects in the Debye-Waller factor.
  The cause is not clear (unresolved Bragg dips in the coarse 0.03 nm bins
  at 77K are possible), so these wavelengths weigh less than the cold ones.
- At 77K absorption alone (Sigma/lambda 1.40 1/(m nm), dotted line) is
  close to the measured 1.49(7) (A of Barker et al., the mean above 0.8
  nm). In Sigma (time of flight, proposed file) from 0.5 to 1.5 nm, the
  measurements exceed absorption by 0.01 to 0.16 1/m, the curves by 0.41
  to 0.56: incoherent elastic scattering of Mg 0.25 (0.08(6) b) and
  inelastic scattering 0.16 to 0.31. The incoherent elastic part alone
  is larger than all the scattering measured, so the incoherent
  approximation for the coherent inelastic scattering cannot explain the
  difference alone. Possible further causes: a smaller incoherent cross
  section of Mg (the data allow at most about 0.03 b if the inelastic
  part were zero) or a smaller absorption (5% is 0.07 1/m at 1 nm, the
  uncertainty of the absorption cross section of Mg, 0.063(3) b), or the
  measurement. This is shared by all candidates.
- At 523K the measured Sigma/lambda is flat from 0.6 to 1.6 nm, while all
  curves fall with the wavelength: 13 to 17% above the data at 0.45-0.65
  nm, 4 to 8% below at 1.5-2 nm.
- Displacements at 300K: the neutron refinement of Vidal-Valat et al.
  (1979, model (1), corrected for strong extinction) and the X-ray one of
  Vidal et al. (1981) agree (Mg 0.0047(3) and 0.0049, F 0.0079(2) and
  0.0079 Aa^2), in shape too, and are below every candidate: Mg +19%
  (own DFPT, relaxed) to +40% (Materials Project), F +11 to +22%. The
  X-ray values are not independent of the neutron ones: their scale and
  extinction were fitted with the neutron displacements fixed (Vidal et
  al. 1981, p. 828). The other extinction models of the neutron study
  give less (model (3) 6 to 14% for Mg, 5 to 8% for F), further from all
  candidates. Baur (1976), whose refinement of the data of Niederauer and
  Gottlicher (1970) was processed like his MnO2 data, with absorption and
  extinction corrections (p. 2201), gives more (Mg 0.0076, F 0.0103), with
  nearly spherical ellipsoids against the anisotropic ones of the two
  others. Baur and Khan (1971, film data, no extinction correction) give
  0.0082 and 0.0123: uncorrected extinction lowers refined displacements,
  so it can not explain values that are high. All candidates lie between
  these two groups. On the two refinements that agree, all candidates are
  too soft at low energies, as their Cv above Cp from 54 to 115K also
  shows, and the stiffer ones (own DFPT, either cell) come closest. The
  lattice dynamics of Galtier (1978, in Table 9 of Vidal-Valat et al.)
  gives Mg 0.0059, F 0.0083 Aa^2, that of the same group in Vidal et al.
  (1981, Table 2) 0.0059 and 0.0066: shell models, not measurements, not
  consistent for F, and not used for the choice. For Bragg intensities
  the differences between candidates are small: the powder Bragg cross
  section of the Materials Project is within 0.2% of 4.4.6 from 0.6 to
  6.5 Aa at 293K, that of the own DFPT at the measured cell 0.4 to 0.7%
  above it from 3 to 6.5 Aa, 0.7 to 2.4% from 1.5 to 3 Aa and 2.4 to 7.8%
  from 0.6 to 1.5 Aa.
- Heat capacity: Cv must stay below Cp, by about 1% at 300K (Cp-Cv) and less
  below. No candidate does from 54 to 95K, beyond the accuracy of 0.3%.
  Cv/Cp - 1 from 54 to 115K: 4.4.6 +5.4 to +11.3%, phonondb +4.0 to
  +8.1%, own DFPT at the measured cell +2.6 to +5.2%, Materials Project
  +2.3 to +4.3%, own DFPT at the relaxed cell -0.8 to +3.2%. Above 150K
  the Materials Project and the own DFPT at the measured cell agree (+0.7
  to -1.6%), the own DFPT at the relaxed cell is 2.4 to 3.2% below Cp
  (too stiff there). JANAF (from Todd below 298K) gives the same
  (`thermo.svg`).
- Entropy: S(298.16K) of Todd, 13.68(7) cal/(K mol), holds 0.54
  extrapolated below 51K with Debye and Einstein functions (Table II).
  The candidates put 0.456 to 0.515 there, although their Cv is above Cp
  at 54K, so the extrapolation is probably too high. The measured gain
  from 51.00 to 298.16K (13.14 cal/(K mol), Table II) is the better test:
  4.4.6 +2.8%, phonondb +1.8%, own DFPT at the measured cell +0.8%,
  Materials Project +0.6%, own DFPT at the relaxed cell -1.7%. A harmonic
  gain should be a little below the measured one (by about 0.5% if Cp-Cv
  is 1% at 300K and scales as T Cv^2), so none is within the 0.3%
  accuracy of the data.
- Sound velocities: phonondb is 1 to 4% soft in all eight waves, the
  Materials Project has imaginary frequencies for the soft shear wave
  along [110] (2.81 km/s, polarised along [1-10], set by C11-C12) and for
  the longitudinal wave along [100] (from a slightly imaginary branch
  near Gamma, down to -0.09 THz), the others within -0.7 to +3.6%, the
  own DFPT at the measured cell within -0.5 to
  +2.5% apart from that shear wave (+8%), at the relaxed cell all within
  0 to +6%.
- Dispersion (Almairac and Benoit, room temperature): the nearest branch
  is an optimistic match, but the trend is clear. phonondb is 4 to 5%
  soft, the own DFPT at the relaxed cell 2 to 3% soft on average (with
  the B1g branch 20% low), the Materials Project 2% soft on average but
  with a larger scatter (rms 7.3%). The own DFPT at the
  measured cell is 2% soft on average with the smallest scatter (rms
  3.6%, 1.7% soft and rms 3.6% from 1 to 4 THz). The lowest branch along
  Gamma-M (Sigma3, the [110] shear wave) is imaginary up to xi=0.22 in
  the Materials Project.
- Own DFPT: at its relaxed volume (2.5% below the measured one) the modes
  above 8 THz are 1 to 7% stiff and the soft B1g mode (2.19 THz, measured
  2.68 to 2.76) 20% low: the B1g mode of rutile-type crystals softens under
  compression. Its Cv is thus 2 to 3% above Cp at 54 to 80K and 2 to 3%
  below it above 150K, where Cv should be about 1% below. At the measured
  cell (with the LDA at -26 kbar) B1g is at 2.64 THz, the modes above 8
  THz drop by 1 to 6% (Eg 8.73, B2g 15.02, highest LO 18.40 THz, against
  8.85, 15.45 and 18.51 measured), Cv above 150K is +0.7 to -1.6% of Cp
  (Cp-Cv is about 1% at 300K), and the entropy gain from 51 to 298K is
  0.8% high. Cv from 54 to 115K is 2.6 to 5.2% above Cp: at the measured
  cell the low modes are slightly too soft.

![Dispersion](results/plots/dispersion.svg)

![Heat capacity](results/plots/heatcapacity.svg)

![Heat capacity and entropy against NIST-JANAF](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

![Barker et al. 2008](results/plots/xs_barker.svg)

Powder cross sections of Koester et al. (1979, divided by 3): 10.68(3)
and 10.71(2) barn per formula at 1.26 and 5.19 eV, within 0.4% of all
candidates. Their 2.3(1) barn at 0.676 meV is 6 to 9% above the curves,
but the sample held water (their measured absorption, 0.12 b, is 50%
above that of MgF2), so it is an extra data set:

![EXFOR](results/plots/xs_exfor.svg)

Old and proposed file at 293.15 and 77K: the Bragg edges with l>0 move,
the inelastic part changes by 1 to 3%:

![Cross sections](results/plots/xs.svg)

### Choice

No candidate passes all checks, so none agrees with the measurements
within their uncertainties as docs/process.md asks for a proposal. All
have Cv above the measured Cp somewhere from 54 to 95K beyond its
accuracy of 0.3%, none is within 0.3% of the measured entropy gain from
51 to 298K, and all give msd above the two refinements that agree
(neutron 1979, X-ray 1981). The own DFPT at the measured cell is
proposed as the best compromise. Each check, for every candidate:

- Cross sections, what lenses, prisms and windows depend on. Cold
  neutrons at 293K: the time of flight data are 3 to 8% above the
  monochromatic ones. From 0.65 to 1.5 nm all candidates are between them
  or within 1% of them, at 1.5 to 2 nm (monochromatic only) 2 to 6% above
  them. From 0.3 to 0.65 nm all are above both, the own DFPT by 1 to 5%,
  the Materials Project by 3 to 6%, 4.4.6 by 5 to 8%. The proposed file
  and the Materials Project are within 1% of each other above 0.65 nm and
  4% from 0.3 to 0.65 nm, so the cold neutrons do not pick between them.
  Thermal neutrons at 293K (0.1 to 0.3 nm, time of flight only): 4.4.6
  and the Materials Project within 3% of the data, phonondb 1 to 5%, the
  proposed file 5 to 9% and the own DFPT at the relaxed cell 6 to 10%
  below them. This favours the Materials Project and 4.4.6, unless the
  data hold unresolved Bragg scattering, which would raise them (at 77K
  they are 5 to 43% above all curves there). At 373K 4.4.6 is closest
  (within 5%), the others within 4 to 7%. At 77K and 523K all are off
  alike (incoherent approximation, harmonic model).
- Bragg intensities (msd at 300K against the neutron values): own DFPT at
  the relaxed cell Mg +19%, F +11%, proposed +23%, +12%, phonondb +33%,
  +15%, 4.4.6 +33%, +22%, Materials Project +40%, +19%. Baur (1976) is
  above all of them. The proposed file differs from 4.4.6 and the
  Materials Project by up to 8% in the powder Bragg cross section (0.6 to
  1.5 Aa).
- Heat capacity (accuracy 0.3%), Cv/Cp - 1 from 54 to 115K: Materials
  Project +2.3 to +4.3%, proposed +2.6 to +5.2%, phonondb +4.0 to +8.1%,
  4.4.6 +5.4 to +11.3%, own DFPT at the relaxed cell -0.8 to +3.2% but
  2.4 to 3.2% below Cp above 150K. Above 150K the Materials Project and
  the proposed file agree (+0.7 to -1.6%).
- Entropy gain from 51 to 298K (measured part of Todd's entropy):
  Materials Project +0.6%, proposed +0.8%, phonondb +1.8%, 4.4.6 +2.8%,
  own DFPT at the relaxed cell -1.7%.
- Phonons: the proposed file fits the measured dispersion best (rms 3.6%
  against 5.4 to 7.3%), gets the B1g mode, the sound velocities (the
  [110] shear wave 8% fast, imaginary in the Materials Project) and the
  LO-TO splitting. The force constants of the Materials Project are
  unstable.
- Shared by all: 18 to 33% too much at 77K from 0.3 to 1.5 nm (incoherent
  approximation, incoherent cross section of Mg or absorption), one uij
  shape at all temperatures, and no anharmonicity (523K).

The trade-off is with the Materials Project. It is better by up to 1% in
the heat capacity from 54 to 115K, by 0.2% in the entropy gain, and for
thermal neutrons at 293K (within 3% against 5 to 9% low). The proposed
file is better in the msd (Mg 23% against 40%, F 12% against 19% above
the neutron values), the dispersion and the stability of its force
constants. The own DFPT at the relaxed cell has the closest msd and the
lowest Cv at 54 to 95K, but is too stiff above 150K, has the B1g mode
20% low and is 6 to 10% low for thermal neutrons. The cold neutron cross
sections, first in weight, do not decide, so the choice rests on the msd
and the phonons against the heat capacity, the entropy and the thermal
neutrons: a close call for the maintainer.

No spliced curves: every candidate has Cv at least 2.4% above Cp at 54K,
so none can supply a low energy part that passes.

## Own calculation

Two DFPT calculations, the same but for the cell. The phonons of the
proposed `output/MgF2_sg136_MagnesiumFlouride.ncmat` come from
`scripts/dft_measured.py` (at the measured cell), those of
`output/MgF2_sg136_MagnesiumFlouride_dfpt.ncmat` from `scripts/dft.py`
(at the relaxed cell). Both are slow scripts, about 2 hours each on 4
cores, run with `ncdataprep run MgF2_sg136_MagnesiumFlouride --full`:

- Code: Quantum ESPRESSO 7.6 (pw.x, ph.x, q2r.x, ld1.x, conda-forge build,
  versions in `output/tools_dft.lock`), and phonopy for the analysis.
- Functional: LDA (Perdew-Zunger). PBEsol (phonondb) is soft against the
  measurements (Cv 7 to 8% above Cp at 54 to 80K, sound velocities 1 to
  4% low, B1g and B1u 9 and 6% low), and LDA binds more.
- Pseudopotentials: scalar relativistic norm-conserving
  (Troullier-Martins), generated by the script with ld1.x of the same QE
  from the inputs in it, for the same functional and for the ions (Mg2+,
  F-). Mg: 2s and 2p semicore states as valence, radii 1.10 bohr, local
  part from the all-electron potential (radius 1.0 bohr). F: 2s and 2p,
  radii 1.10 and 1.20 bohr, local radius 1.1 bohr. Checks with ld1.x
  test configurations: excitation energies within 0.9 and 5.9 mRy (Mg)
  and 2.4, 0.6 and 0.04 mRy (F) of the all-electron ones. Valence-only Mg
  (3s, 3p, with a nonlinear core correction) was rejected: the pressure
  at the measured cell went from -33 to -66 kbar with its radii. With
  semicore Mg, three Mg and three F radii sets give -20 to -37 kbar, a
  spread of about 0.5% in volume.
- Convergence of the relaxation (SCF at the measured cell): pressure
  -34.3, -27.4 and -26.4 kbar at 200, 300 and 400 Ry, so 400 Ry (about 1
  kbar, 0.1% in volume). k-grids 3x3x5, 4x4x6 and 6x6x9 give the same
  pressure to 0.01 kbar, so 3x3x5.
- Convergence of the phonons (at the relaxed cell, forces after moving
  one F by 0.01 Aa, which give a column of force constants): 150 Ry is
  within 0.4% of 200 Ry (largest force), 120 Ry 1.8%, so 150 Ry. A 2x2x3
  k-grid is 3% off 3x3x5, so 3x3x5. Dielectric tensor at 150 Ry: 2.016
  and 2.049 (3x3x5), 2.021 and 2.065 (2x2x3).
- Cell: relaxed (vc-relax, cell and positions, 400 Ry, residual pressure
  under 0.1 kbar): a = 4.5775, c = 3.0338 Aa, 0.95% and 0.59% below the
  measured cell at room temperature (Baur and Khan 1971), 0.8% and 0.3%
  below the one at 52K (Vidal-Valat et al.), volume 2.5% below. F x =
  0.30311 (measured 0.3028 and 0.30293).
- DFPT (150 Ry, at the relaxed cell and positions, tr2_ph 1e-16): q-grid
  2x2x3 (6 irreducible wave vectors), dielectric tensor (2.016 and 2.049)
  and Born charges
  (Mg 1.95 and 2.04, F -0.97 and -1.02 along a and c, with off-diagonal
  terms 0.03 and 0.19) at Gamma. Before the acoustic sum rule the
  acoustic modes at Gamma are at 1.0 to 1.06 THz. q2r.x (zasr crystal)
  and phonopy impose it. Force constants with q2r.x twice: with the dipole
  part removed (`x.fc`) and without the dielectric data, kept for phonopy
  (`x_nonac.fc`), which adds the non-analytic term itself from the Born
  charges and the dielectric tensor. Both, with the SCF input, are in
  `output/dfpt_fc.tar.xz`.
- q-grid check: a direct DFPT at A (1/2, 1/2, 1/2, not on the 2x2x3 grid)
  gives frequencies within 0.8% (rms 0.33%, at most 0.065 THz) of those
  interpolated from the force constants. A 3x3x4 q-grid at 200 Ry would
  have taken about a day.
- Analysis: as for the other candidates (`scripts/phonons.py`), giving
  `output/vdos_dfpt.txt` and `output/dfpt.json`.
- At the measured cell (`scripts/dft_measured.py`, same pseudopotentials,
  cutoffs and grids): the cell of the data file (a = 4.6213, c = 3.0519
  Aa), where the LDA gives a pressure of -26.1 kbar (at 400 Ry), with the
  position of F relaxed there at fixed cell (relax, 400 Ry): x = 0.30317
  (measured 0.3028 and 0.30293). DFPT at 150 Ry as above: dielectric
  tensor 2.011 and 2.044, no imaginary modes. A direct DFPT at A gives
  frequencies within 0.9% (at most 0.068 THz) of the interpolated ones.
  Outputs: `output/vdos_dfpt_measured.txt`, `output/dfpt_measured.json`
  and `output/dfpt_measured_fc.tar.xz`. Calculating phonons at the
  measured volume instead of the relaxed one is a common way to correct
  the overbinding of the LDA (here 2.5% in volume): the bonds then have
  their measured lengths, at the cost of a residual pressure.

## Validation

`results/datalib/validation/MgF2_sg136_MagnesiumFlouride.toml` (new, for
the proposed file), with the Materials Project, phonondb and own DFPT
(relaxed cell) files as extra data files:

- total_xs, single crystals, time of flight (Barker et al. 2008, Fig. 2,
  293 and 77K, `bragg=0` curves). Nothing left out.
- total_xs, single crystals, monochromatic (Fig. 3, closed symbols, 293,
  373 and 523K, 77K extra). The open symbols of Fig. 3 are the points of
  Fig. 2.
- total_xs, powders: Koester et al. 1979 (EXFOR 21660011, 21660023 with
  water extra). No other MgF2 total cross sections are in EXFOR.
- heat_capacity: Todd 1949, 54 to 296K. No measurement below 54K was
  found. NIST-JANAF is from Todd below 298K and is not shown.
- entropy: Todd 1949, S(298.16K), one point. The comment gives the
  measured gain from 51 to 298.16K of each data file, as the point holds
  an extrapolation below 51K.
- msd of Mg and of F: Vidal-Valat et al. 1979 (neutrons, 52 and 300K),
  Vidal et al. 1981 and Baur 1976 (X-rays, 300K and room temperature),
  Baur and Khan 1971 (extra, no extinction correction), and the lattice
  dynamics of Galtier 1978 (from their Table 9, extra: a model, not a
  measurement, and the lattice dynamics of the same group in Vidal et al.
  1981 gives 0.0066 against its 0.0083 Aa^2 for F). The comments give the value of the latter
  and set out which refinements agree.
- vdos: no measured phonon spectrum of MgF2 was found.
- uij of Mg and of F (U11, U33, U12): Vidal-Valat et al. 1979 (neutrons,
  52 and 300K, model (1) of Tables 3 and 4), with Vidal et al. 1981 and
  Baur 1976 (X-rays, U11 and U33) and Baur and Khan 1971 (U11 and U12, from
  COD 9007534) extra. F is given at (x,x,0), as published and as listed in
  the data file.
- dispersion: Almairac and Benoit 1974 (Fig. 4, room temperature,
  digitised, without its points at Gamma) against the branches of the
  own DFPT at the measured cell, the Materials Project and phonondb. At Gamma the infrared and neutron
  frequencies of Table 4, the Raman ones of Porto et al. 1967 (Table I,
  in 1/cm, not as quoted in Table 4), and the ultrasonic sound velocities of
  Table 5 (Aleksandrov et al. 1969, without the neutron omega/q of the
  table). The branches of the own DFPT at the relaxed cell are
  compared in this README only.

## Digitising

Figs. 2 and 3 of Barker et al. (2008) were digitised from the raster
images of the PDF (250 dpi) by a script, not by eye. Axes were calibrated
on the frame, grid lines and tick marks (residuals at most 0.005 1/m and
0.0012 nm). Marker centres were found by template matching of each symbol
shape (square, disk, diamond, triangle), with the fit lines and the frame
masked, in passes that mask the markers already found. Overlays of the
found centres on the figures were checked. Centres are good to about 1.5
pixels (Fig. 2: 0.003 nm and 0.02 1/m). Fig. 2: 49 points at 293K and 45
at 77K. Missing are markers hidden by the fit lines or by other markers
(one at 77K near 0.75 nm, a few at 293K from 0.2 to 0.35 nm). Fig. 3:
closed symbols only (the open ones are the data of Fig. 2): 13 at 293K, 4
at 77K, 6 at 373K, 5 at 523K. The triangle at 2.0 nm (523K) is hidden by
the frame, the lower square at 0.8 nm is good to about 0.1 1/(m nm). As a
check, the mean Sigma/lambda above 0.8 nm of the Fig. 2 points is 6.32
(293K) and 1.49 (77K), the A of the text, 6.32(13) and 1.49(7). Error bars
were not digitised. The headers of `input/barker2008_fig*.csv` give the
details.

Fig. 4 of Almairac and Benoit (1974) was digitised the same way from the
page image (250 dpi). Axes were calibrated on the tick marks (residuals
at most 0.0008 in xi and 0.013 THz). Markers were found by template
matching with the frame and the line at Gamma masked, then classed as
filled or open from their interior, and as square or round from their
corners (filled) or the bulge and length of their sides (open). An
overlay of the classes on the figure, and the symbols against a 1200 dpi
render, were checked. 129 markers were found, centres good to about 1
pixel (0.0015 in xi, 0.015 THz). 7 have an unclear shape
(`symbol_unsure` in the file), mostly where a curve crosses them or on
the frame. Markers hidden by others (near xi=0 in the acoustic branches,
and three near 2.7, 4.0 and 5.0 THz) are missing. The symbols of Kahn et
al. differ from the others only by a small stroke and are not told
apart. Fig. 5 shows the same points.

## Upstream errors

- Baur and Khan (1971), Table 1, and COD 9007534: c=3.0159 Aa for
  c=3.0519 Aa (see Review of the existing file).
- Vidal-Valat et al. (1979), Table 3: U11 of F for model (2) at 300K is
  printed 0.074(3), for 0.0074 (as in Table 9). Kept as printed in
  `input/vidalvalat1979_tables3-4.csv`.
- Vidal-Valat et al. (1979), Table 9, 52K, lattice dynamics of Galtier,
  Mg: U parallel 0.0027, U perpendicular 0.0024, Uz 0.0023 give a mean of
  0.0025, not the printed 0.0027, and 1/2(U perpendicular - U parallel)
  is printed +0.0002, which needs the two swapped. Which entry is wrong is
  not clear.

## Open issues

- No candidate passes the heat capacity and entropy tests (see Choice):
  the choice of VDOS is left to the maintainer, with the trade-off.
- The focus list of release 5.0.0 has this material as a quick fix (no
  re-evaluation of the dynamics). `results/` holds that quick fix alone,
  the VDOS proposal goes beyond it.
- All candidates overestimate the 77K cross section of single crystals
  from 0.3 to 1.5 nm (measured 18 to 33% below them). The incoherent
  elastic scattering of Mg alone exceeds all the scattering measured, so
  the incoherent cross section of Mg or the absorption cross sections are
  suspect, besides the incoherent approximation of the coherent inelastic
  scattering. Another VDOS cannot fix it.
- The representations of the digitised dispersion are those of the
  symbols. 7 of 129 symbols are unclear (square or round), and the
  points of Kahn et al. (1968) are not told apart from the others.
  Labelling the calculated branches by representation would allow a
  branch by branch comparison.
- Renaming the file to MgF2_sg136_MagnesiumFluoride.ncmat (FILE_NAMES.md).
- The misprint of c (paper and COD 9007534, possibly AMCSD 0009407)
  could be reported.

## References

- W. H. Baur, A. A. Khan, Acta Cryst. B 27 (1971) 2133,
  https://doi.org/10.1107/S0567740871005466
- W. H. Baur, Acta Cryst. B 32 (1976) 2200,
  https://doi.org/10.1107/S0567740876007371
- W. H. Baur, Acta Cryst. 9 (1956) 515,
  https://doi.org/10.1107/S0365110X56001388
- G. Vidal-Valat, J.-P. Vidal, C. M. E. Zeyen, K. Kurki-Suonio, Acta
  Cryst. B 35 (1979) 1584, https://doi.org/10.1107/S0567740879007184
- J. P. Vidal, G. Vidal-Valat, M. Galtier, K. Kurki-Suonio, Acta Cryst. A
  37 (1981) 826, https://doi.org/10.1107/S0567739481001824
- J. G. Barker, D. F. R. Mildner, J. A. Rodriguez, P. Thiyagarajan, J.
  Appl. Cryst. 41 (2008) 1003, https://doi.org/10.1107/S0021889808032858
- S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115,
  https://doi.org/10.1021/ja01180a068
- R. Almairac, C. Benoit, J. Phys. C 7 (1974) 2614,
  https://doi.org/10.1088/0022-3719/7/15/011
- S. P. S. Porto, P. A. Fleury, T. C. Damen, Phys. Rev. 154 (1967) 522,
  https://doi.org/10.1103/PhysRev.154.522
- R. Kahn, J. P. Trotin, D. Cribier, C. Benoit, Neutron Inelastic
  Scattering vol. 1 (IAEA, Vienna, 1968) 289 (as cited by Almairac and
  Benoit)
- J. Haines, J. M. Leger, F. Gorelli, D. D. Klug, J. S. Tse, Z. Q. Li,
  Phys. Rev. B 64 (2001) 134110, https://doi.org/10.1103/PhysRevB.64.134110
- L. Koester, K. Knopf, W. Waschkowski, Z. Phys. A 292 (1979) 95,
  https://doi.org/10.1007/BF01434635
- M. Simoni et al., J. Chem. Phys. 163 (2025) 164503,
  https://doi.org/10.1063/5.0294270
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-1249,
  https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5
- Materials Project, mp-1249,
  https://www.materialsproject.org/materials/mp-1249
- H. E. Swanson, R. K. Fuyat, G. M. Ugrinic, NBS Circular 539, vol. IV
  (1955), https://doi.org/10.6028/NBS.CIRC.539v4
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data, Monograph 9 (1998), table F-072,
  https://doi.org/10.18434/T42S31
