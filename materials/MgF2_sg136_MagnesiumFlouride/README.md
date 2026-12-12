# MgF2_sg136_MagnesiumFlouride

## Summary

- **Cell corrected**: c=3.0519 instead of 3.0159 Aa (two digits swapped in
  COD 9007534, the cited source). a=4.6213 Aa is kept. Volume +1.2%,
  density from 3.212 to 3.175 g/cm3, Bragg edges of reflections with l>0
  up to 1.2% longer in wavelength (e.g. (101) from 5.051 to 5.093 Aa).
- **uij added** for both sites: shapes of the displacements at 293K from
  phonondb (PBEsol phonons of mp-1249).
- F listed at (.3028,.3028,0) as in the CIF, instead of (.1972,.8028,1/2).
- Header: notes the cell fix, adds journal and mineral name, drops the
  dead phonondb address and the tool name, keeps the "also compatible"
  entries (checked).
- VDOS curves unchanged (checked against phonondb, JANAF heat capacities
  and measured msd of F).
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
| Simoni et al. 2025, neutron, sintered, RT | 4.6389 | 3.0420 | 0.6558 | 0.3024 |
| mp-1249 (Materials Project) | 4.6152 | 3.0478 | 0.6604 | 0.3029 |
| phonondb mp-1249 (PBEsol) | 4.6358 | 3.0647 | 0.6611 | 0.3033 |

1. All other sources have c/a=0.656-0.661, the old file 0.653 (1.2% less).
2. The NBS powder pattern (Swanson, Fuyat and Ugrinic, read in the
   original) has measured d(002)=1.526 and d(101)=2.545 Aa. The new cell
   gives 1.526 and 2.547, the old one 1.508 and 2.526. NBS gives a density
   of 3.172 g/cm3 from its cell (new file 3.175, old 3.212).
3. 3.0159 is 3.0519 with two digits swapped. The paper itself (behind
   Cloudflare) and AMCSD (not reachable) could not be checked, so 3.0519
   (rather than 3.052) is an inference, consistent with all of the above.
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
| F, COD 9007534 (X-ray) | 0.01287 | 0.01101 | -0.00281 | 0.0157 [1-10], 0.0110 [001], 0.0101 [110] | 0.46 |
| Mg, COD 9007534 (X-ray) | 0.00844 | 0.00751 | -0.00065 | 0.0091 [1-10], 0.0078 [110], 0.0075 [001] | 0.19 |

Both sites are well above `matutils.ANISO_THRESHOLD` (0.05). F moves most
perpendicular to its short (apical) bond to Mg along [110]. The measured
uij of COD 9007534 have the same axes and order, but are 35-40% larger
than the phonons and the neutron msd of Simoni et al. (see Dynamics), and
less anisotropic. As that entry also carries the wrong c, and its uij can
not be traced to a refinement we could read, the phonondb shapes are used.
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

(msd from NCrystal for the curves, and directly from phonopy.)

![VDOS](results/plots/vdos.svg)

VDOS per principal axis of the displacements (`output/vdos_phonondb.txt`,
for a future format, the msd from each curve reproduces the eigenvalues of
phonopy):

![VDOS per axis](results/plots/vdos_axes.svg)

The msd of F from the Rietveld refinements of Simoni et al. (neutron
powder diffraction, 10 to 370K) is close to both curves from 200K up: the
file is 2-3% off at 200 to 280K and 6-8% high at 320 and 370K, the
phonondb curve 4-9% low at 200 to 280K and within 1% at 320 and 370K
(0.0089 Aa^2 at 280K: file 0.0091, phonondb 0.0086). Below 200K the
measured values stay well above the zero point motion, as usual for
Rietveld displacements. The X-ray Ueq of the COD entries are much larger:

![msd](results/plots/msd.svg)

The curves are kept: neither is shown better by the measurements. The file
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

- uij from phonondb or from COD 9007534 (X-ray): a decision for the
  maintainer. The neutron single crystal study of Vidal-Valat et al.
  (1979) and the refinement of Baur (1976) would settle it (see
  PAPERS_WANTED.md).
- Renaming the file to MgF2_sg136_MagnesiumFluoride.ncmat (with an alias).
- The typo in COD 9007534 (and possibly AMCSD 0009407) could be reported.
- Single crystal transmission at 293 and 77K (Barker et al. 2008) is not
  in EXFOR.

## References

- W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971),
  https://doi.org/10.1107/S0567740871005466
- W. H. Baur, Acta Cryst. 9, 515 (1956),
  https://doi.org/10.1107/S0365110X56001388
- J. Haines et al., Phys. Rev. B 64, 134110 (2001),
  https://doi.org/10.1103/PhysRevB.64.134110
- L. Koester, K. Knopf, W. Waschkowski, Z. Phys. A 292, 95 (1979).
- A. Togo, phonondb, mp-1249,
  https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5
