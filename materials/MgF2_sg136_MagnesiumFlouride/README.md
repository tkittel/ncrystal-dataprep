# MgF2_sg136_MagnesiumFlouride

## Summary

- **Cell corrected**: c=3.0519 instead of 3.0159 Aa (a misprint in Table 1
  of the cited paper, copied by COD 9007534). a=4.6213 Aa is kept. Volume +1.2%,
  density from 3.212 to 3.175 g/cm3, Bragg edges of reflections with l>0
  up to 1.2% longer in wavelength (e.g. (101) from 5.051 to 5.093 Aa).
- **uij added** for both sites: shapes of the displacements at 293K from
  phonondb (PBEsol phonons of mp-1249). The single crystal neutron uij of
  Vidal-Valat et al. (1979) have the same shapes.
- F listed at (.3028,.3028,0) as in the CIF, instead of (.1972,.8028,1/2).
- Header: notes the cell fix, adds journal and mineral name, drops the
  dead phonondb address and the tool name, keeps the "also compatible"
  entries (checked).
- VDOS curves unchanged (checked against phonondb, JANAF heat capacities,
  measured msd and the single crystal cross sections of Barker et al.
  2008).
- The file name misspells Fluoride. It is kept (renaming needs aliases).

## Review of the existing file

The file cites COD 9007534 (via AMCSD 0009407): W. H. Baur and A. A. Khan,
"Rutile-type compounds. IV. SiO2, GeO2 and a comparison with other
rutile-type structures", Acta Cryst. B 27, 2133 (1971). Its c is not that
of MgF2:

| Source | a [Aa] | c [Aa] | c/a | F x |
| --- | --- | --- | --- | --- |
| COD 9007534 (old file) | 4.6213 | 3.0159 | 0.6526 | 0.3028 |
| NBS Circular 539 vol. IV (1955), 27C | 4.623 | 3.052 | 0.6602 | |
| COD 9007434 (Baur 1956) | 4.625 | 3.052 | 0.6599 | 0.303 |
| COD 9009075 (Wyckoff 1963) | 4.623 | 3.052 | 0.6602 | 0.303 |
| COD 1526229 (Haines et al. 2001) | 4.5967 | 3.0376 | 0.6608 | 0.3018 |
| Baur 1976, X-ray | 4.6213 | 3.0519 | 0.6604 | 0.30293 |
| Vidal et al. 1981, X-ray, 300K | 4.628 | 3.045 | 0.6580 | 0.3032 |
| Simoni et al. 2025, neutron, sintered, RT | 4.6389 | 3.0420 | 0.6558 | 0.3024 |
| mp-1249 (Materials Project) | 4.6152 | 3.0478 | 0.6604 | 0.3029 |
| phonondb mp-1249 (PBEsol) | 4.6358 | 3.0647 | 0.6611 | 0.3033 |

1. All other sources have c/a=0.656-0.661, the old file 0.653 (1.2% less).
2. The NBS powder pattern (Swanson, Fuyat and Ugrinic, read in the
   original) has measured d(002)=1.526 and d(101)=2.545 Aa. The new cell
   gives 1.526 and 2.547, the old one 1.508 and 2.526. NBS gives a density
   of 3.172 g/cm3 from its cell (new file 3.175, old 3.212).
3. 3.0159 is a misprint in Table 1 of the paper, copied by COD: the c/a
   of that table (0.66040) and Table 5 of the paper (c=3.0519(1), V=65.18
   Aa^3) need c=3.0519, as does the later refinement of Baur (1976): a=
   4.6213(1), c=3.0519(1) Aa, F x=0.30293(6). Vidal et al. (1981) have
   a=4.628(5), c=3.045(3) Aa (X-ray), x=0.3032(2) (neutron).
4. Simoni et al. 2025 (Rietveld of neutron powder data) give a density of
   3.17 g/cm3 for their MgF2.

COD 1526229 (high pressure study, no pressure given in the entry) has a
cell 0.5% smaller than the others. It is kept in the "also compatible"
list, as are mp-1249 and the two COD entries with c=3.052.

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
- NIST-JANAF table F-072 (MgF2, crystal), Cp per mol of MgF2.
- EXFOR 21660011 and 21660023: L. Koester, K. Knopf, W. Waschkowski, Z.
  Phys. A 292, 95 (1979), MgF2 powder, per formula unit. A full search of
  the EXFOR JSON for Mg and F compound targets found no other MgF2 total
  cross sections.
- H. E. Swanson, R. K. Fuyat, G. M. Ugrinic, NBS Circular 539, vol. IV, 33
  (1955), https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v4.pdf
- M. Simoni et al., "Thermal neutron cross sections of aluminum and
  magnesium fluorides and quantum kinetic energy of fluorine", J. Chem.
  Phys. 163, 164503 (2025), https://doi.org/10.1063/5.0294270 (CC BY-NC-ND):
  cell (Table II) and msd of F from 10 to 370K (Table VI, values typed into
  `scripts/plots.py`). Their cross sections are only in figures (not used).

## Structure

COD 9007534 with c=3.0519 Aa, F at (.3028,.3028,0) as in the CIF. The
Bragg cross sections of the new file agree with those of the entries with
c=3.052 (COD 9007434, 9009075), and the old file stands out at the
reflections with l>0:

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, odd Gamma-centred mesh 17x17x27, no
imaginary modes (`scripts/phonons.py`):

| Site | U11=U22 | U33 | U12 | Eigenvalues (axes) | Anisotropy |
| --- | --- | --- | --- | --- | --- |
| F (.3028,.3028,0) | 0.00955 | 0.007054 | -0.003984 | 0.0135 [1-10], 0.0071 [001], 0.0056 [110] | 0.91 |
| Mg (0,0,0) | 0.006431 | 0.004991 | -0.0005882 | 0.0070 [1-10], 0.0058 [110], 0.0050 [001] | 0.34 |
| F, neutron (Vidal et al. 1981) | 0.0087(2) | 0.0062(2) | -0.0034(2) | 0.0121 [1-10], 0.0062 [001], 0.0053 [110] | 0.86 |
| Mg, neutron (Vidal et al. 1981) | 0.0053(3) | 0.0036(3) | -0.0004(2) | 0.0057 [1-10], 0.0049 [110], 0.0036 [001] | 0.44 |
| F, COD 9007534 (X-ray) | 0.01287 | 0.01101 | -0.00281 | 0.0157 [1-10], 0.0110 [001], 0.0101 [110] | 0.46 |
| Mg, COD 9007534 (X-ray) | 0.00844 | 0.00751 | -0.00065 | 0.0091 [1-10], 0.0078 [110], 0.0075 [001] | 0.19 |

Both sites are well above `matutils.ANISO_THRESHOLD` (0.05). F moves most
perpendicular to its short (apical) bond to Mg along [110]. The single
crystal neutron uij of Vidal-Valat et al. (1979, quoted in Table 2 of
Vidal et al. 1981, whose X-ray uij at 300K agree with them) have the same
shapes: eigenvalues over Ueq 1.54, 0.79, 0.67 for F (phonondb 1.55, 0.81,
0.64) and 1.21, 1.04, 0.76 for Mg (1.18, 0.97, 0.84), with the same sign of
U12. The lattice dynamics of the same paper (shell model fitted to
inelastic neutron data) gives Mg 0.0066, 0.0046, -0.0006 and F 0.0065,
0.0068, -0.0034 Aa^2 (U11, U33, U12, the text of its appendix prints +0.0006
for Mg U12).

The uij of COD 9007534 come from the beta of Table 1 of Baur and Khan
(1971), a re-refinement of hk0 film data (49 reflections, R=6.2%): only
U11 and U12 were refined, beta33 is converted from an isotropic B, and COD
computed U33 with the misprinted c (0.01128 and 0.00769 with c=3.0519).
Baur (1976) refined isotropic ellipsoids (F U11=0.0104, U33=0.0101, U12=0,
Mg 0.0077, 0.0075, 0) from other X-ray data. Neither can set the shapes,
so the phonondb shapes are kept.
The choice hardly matters for cross sections: uij of phonondb, of the CIF,
or none change the Bragg cross section by at most 0.03 barn/atom (about
1%):

![uij compared](results/plots/uij.svg)

The uij belong to the listed positions: `check_uij` in `scripts/plots.py`
compares the structure factors of NCrystal (d>0.6 Aa) with an independent
sum over all 6 atoms with transformed uij. They agree to 2e-8. Listing F
at (.1972,.8028,1/2) needs U12 negated (with the same uij, F^2(110)
changes from 1.642 to 1.724 barn).

## Dynamics

The VDOS curves of the file (phonondb of 2018 and OCLIMAX, by K. Ramic)
agree with those of the current phonondb entry, analysed here with phonopy
(Born charges included). The file has a little more F weight below 20 meV:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Mg | 0.00614 | 0.00614 | 0.00595 Aa^2 | 42.06 | 42.44 meV |
| F | 0.00945 | 0.00891 | 0.00872 Aa^2 | 37.45 | 37.80 meV |

(msd from NCrystal for the curves, and directly from phonopy.) The phonopy
column (mesh 17x17x27) is not converged: extrapolated in 1/mesh (up to
49x49x73) it gives Mg 0.00613, F 0.00889 Aa^2, so the file's F is 6% high.

![VDOS](results/plots/vdos.svg)

VDOS per principal axis of the displacements (`output/vdos_phonondb.txt`,
for a future format, the msd from each curve reproduces the eigenvalues of
phonopy):

![VDOS per axis](results/plots/vdos_axes.svg)

Measured displacements disagree with each other. The single crystal Ueq of
Vidal et al. (1981) at 300K (neutron: F 0.0079, Mg 0.0047, X-ray: F
0.0079, Mg 0.0049 Aa^2) are 18% (F) and 22-24% (Mg) below the msd of the
file at 300K (F 0.0096, Mg 0.0063), those of Baur (1976, X-ray: F 0.0103,
Mg 0.0076) 9% and 24% above. The msd of F from the Rietveld refinements of
Simoni et al. (neutron
diffraction on a sintered MgF2-AlF3 composite, 10 to 370K, Table VI does
not say which phase) is close to both curves from 200K up: the
file is 2-3% off at 200 to 280K and 6-8% high at 320 and 370K, the
phonondb curve 4-9% low at 200 to 280K and within 1% at 320 and 370K
(0.0089 Aa^2 at 280K: file 0.0091, phonondb 0.0086). Below 200K the
measured values stay well above the zero point motion, as usual for
Rietveld displacements. The X-ray Ueq of the COD entries are much larger:

![msd](results/plots/msd.svg)

The single crystal total cross sections of Barker et al. (2008) test the
one-phonon scattering directly: above 0.654 nm (twice d(110)) there is no
Bragg scattering, and Sigma/lambda is about constant. Their mean of
Sigma/lambda for lambda>=0.8nm (Table 3, A divided by N=3.071 MgF2 per barn
m of Table 2) is 2.058(42) barn/nm per MgF2 at 293K and 0.485(23) at 77K,
of which absorption is 0.457. The file gives 1.938 at 293K (0.8 to 2.0 nm,
6% low) and 0.601 at 77K (0.8 to 1.5 nm, 24% high), the phonondb curves
1.915 and 0.598. At 293K the model needs about 8% more inelastic
scattering: a softer, not a stiffer VDOS. Barker et al. find the same with
a Debye model (610K gives 5.06 instead of 6.32 1/(m nm), 520K fits). Their
fitted curve (Table 3, eq. 7) is within -8 to +6% of the model from 0.15
to 1.5 nm at 293K. At 77K the measurement leaves 0.03(2) barn/nm for
inelastic and incoherent scattering, the model about 0.07 for each, and
the model is 0.03-0.04 barn/atom above the fit from 0.3 to 1.5 nm. That
is about the incoherent cross section of Mg (0.08 b, 0.027 barn/atom),
which is poorly known (0.08(6) b, V. F. Sears, Neutron News 3 (1992) 26):

![Barker et al. 2008](results/plots/xs_barker.svg)

The curves are kept: the cross sections at 293K, the heat capacities and
the msd of Simoni et al. favour neither a stiffer VDOS (as the Ueq of
Vidal et al. would need) nor the phonondb curves. The file
`output/MgF2_sg136_MagnesiumFlouride.ncmat` has the phonondb curves
instead, for comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
3). At 100, 200 and 298K the file is +7.0%, +1.1% and -1.0% off, the
phonondb curves +5.3%, +0.5% and -1.3%. Above, the difference grows with
Cp-Cv and anharmonicity:

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections of Koester et al. 1979 (MgF2 powder, divided by 3):
2.3(1) barn per formula at 0.676 meV (model 2.17, -6%, 1.3 sigma), and
10.68(3) and 10.71(2) barn at 1.26 and 5.19 eV (model 10.67). The
temperature is not given (room temperature assumed). Old and new file
agree there:

![EXFOR](results/plots/xs_exfor.svg)

Old and new file at 293.15 and 77K: the Bragg edges with l>0 move, the
rest is unchanged:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the validation plot
definition with the two EXFOR sets, the JANAF Cp per mol of atoms, and the
phonondb VDOS curves.

## Open issues

- The single crystal Ueq of Vidal et al. (1981) are 18-25% below the
  msd of the file, the cross sections of Barker et al. (2008) at 293K 6%
  above it. The temperature of the neutron data (Vidal-Valat et al. 1979)
  is not given in the 1981 paper. Measured dispersion (Almairac 1975,
  Kahn et al. 1968) could test the VDOS further.
- Renaming the file to MgF2_sg136_MagnesiumFluoride.ncmat (with an alias).
- The misprint of c (paper and COD 9007534, possibly AMCSD 0009407)
  could be reported.
- Single crystal transmission at 293 and 77K (Barker et al. 2008) is not
  in EXFOR, and only in figures (their Figs. 2, 3, 5).

## References

- W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971),
  https://doi.org/10.1107/S0567740871005466
- W. H. Baur, Acta Cryst. B 32, 2200 (1976),
  https://doi.org/10.1107/S0567740876007371
- J. P. Vidal, G. Vidal-Valat, M. Galtier, K. Kurki-Suonio, Acta Cryst. A
  37, 826 (1981), https://doi.org/10.1107/S0567739481001824 (Table 2: X-ray,
  neutron and lattice dynamics uij)
- G. Vidal-Valat, J. P. Vidal, C. M. E. Zeyen, K. Kurki-Suonio, Acta Cryst.
  B 35, 1584 (1979), https://doi.org/10.1107/S0567740879007184 (not read)
- J. G. Barker, D. F. R. Mildner, J. A. Rodriguez, P. Thiyagarajan, J.
  Appl. Cryst. 41, 1003 (2008), https://doi.org/10.1107/S0021889808032858
- W. H. Baur, Acta Cryst. 9, 515 (1956),
  https://doi.org/10.1107/S0365110X56001388
- J. Haines et al., Phys. Rev. B 64, 134110 (2001),
  https://doi.org/10.1103/PhysRevB.64.134110
- L. Koester, K. Knopf, W. Waschkowski, Z. Phys. A 292, 95 (1979).
- A. Togo, phonondb, mp-1249,
  https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5
