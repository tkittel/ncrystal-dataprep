# Th3N4_sg166_ThoriumNitride

## Summary

- Data file unchanged (`results/` holds the file of NCrystal as it is): no
  error in cell, density or positions was found that a quick fix could
  correct.
- **Proposed, not applied** (`output/Th3N4_sg166_ThoriumNitride.ncmat`,
  questions in `open.json`):
  - the VDOS curves of the phonondb calculation of mp-467 (PBEsol) with its
    Born charges, as calculated with phonopy, instead of the curves made
    with OCLIMAX from the 2018 version of the same entry. The curves of the
    file were made from the same force constants without the Born charges:
    then 1050 of the modes at the 15625 points of a 25^3 mesh are
    imaginary (below -0.05 THz, down to -0.68 THz), and the weight below
    5 meV of Th is 2.1 times that of the calculation with Born charges
    (4.69% against 2.21%), which has no imaginary mode. The harmonic
    entropy at 298.15 K is 188.84 (file) and 184.83 (proposed) J/(K mol
    Th3N4), against 182.8 +- 2.1 recommended by Konings et al. (2010)
    (source of the value unclear) and 155.7 derived by Ono et al. (1973)
    from formation data. Both are calculated at the PBEsol cell of
    phonondb, 2.6% smaller in volume than the measured one, which lowers
    their entropies by about 5 J/(K mol), more than the 4.0 between them.
    So the entropy supports the proposed curves only weakly, and the
    choice rests on the stability of the force constants with Born
    charges. The msd at 293 K go down by 23% (Th) and 18% (N).
  - shapes of the anisotropic displacements (uij) of all four sites from
    the same calculation at 293 K (anisotropy 0.33, 0.16, 0.26 and 0.01:
    NCrystal takes uij for all sites of an element or none, and N at
    0,0,0.132 is anisotropic). They change the Bragg cross sections by
    0.17% on average (0.8% at most).
  - a header following `docs/ncmat_style.md`: decomposition to ThN at about
    2230 K under 1 atm of nitrogen (Benz et al. 1967, Tagawa 1970) instead
    of "0 to 3093K" (the melting point of ThN), the full reference of
    Bowman and Arnold 1971 with its DOI, the NIMS address of phonondb.
- Two other candidates were judged: the force constants and Born charges
  of the Materials Project (pheasy, no imaginary modes, entropy 185.21
  J/(K mol Th3N4), 0.38 above the proposed curves and so slightly further
  from Konings et al.), shown as an extra data file, and the curves of NCrystal 4.4.6 with a new header alone
  (`output/Th3N4_sg166_ThoriumNitride_oclimax.ncmat`, the fallback if the
  curves are kept).
- The data are scarce: no phonon, Raman, infrared or neutron scattering
  measurements and no cross sections of Th3N4 were found. The only value
  that bears on the choice is the entropy at 298.15 K recommended by
  Konings et al. 2010, and only weakly (see Heat capacity and entropy).
  Its source is unclear (the caption of their table names the IAEA
  reviews of Chiotti et al. 1981 and Holley et al. 1984, the text Rand
  1975, and it mentions low temperature calorimetry of Th3N4 without
  naming it). The other value, 155.7 J/(K mol) of Ono et
  al. 1973 from formation data, is 15% lower and below every harmonic
  candidate by 18 to 21%: it would need phonon energies 23% higher on
  average than the proposed ones, which no calculation gives. The heat
  capacity of Ono et al. (500 to 800 K) is above the classical limit and
  does not tell the candidates apart, and the single overall B of Bowman
  and Arnold (0.9(2) Aa^2) favours larger displacements than all
  candidates.

## Review of the existing file

Structure: COD 2107066 (Bowman and Arnold 1971, neutron powder diffraction
at the Omega West reactor, wavelength 1.3366 Aa, R = 0.090), R-3m
(hexagonal axes), a = 3.875, c = 27.39 Aa, Th at z = 0 and 0.2221, N at
0.132 and 0.3766, density 10.5197 g/cm3. The data file matches the paper:
a = 3.875(2), c = 27.39(4) Aa, Th z = 0.2221(4), N z = 0.1320(4) and
0.3766(5). No error in cell, positions or density.

Dynamics: VDOS per element made by K. Ramic with OCLIMAX from the 2018
version of phonondb mp-467, grids from 3.5 meV (Th) and 5.5 meV (N) to
80.5 meV, E^2 below. The archive of that version (kept by the WMD group,
`input/phonondb_2018_*`) gives the same frequencies as the force constants
of the NIMS entry without Born charges (largest difference 1e-13 THz on a
9^3 mesh), and its `phonopy.conf` has only `DIM` and `PRIMITIVE_AXIS`, no
non-analytical correction. Without it these force constants are unstable
near Gamma: 1050 imaginary modes (below -0.05 THz) at the 15625 points
of a 25^3 mesh, down to -0.68 THz, and the msd of phonopy does not converge with the mesh
(Th 0.00616 to 0.00688 Aa^2 from mesh 15 to 37). The curves of the file
have the extra low energy modes this gives (weight below 5 meV, E^2
below the grid included: Th 4.69%, N 0.30%, against 2.21% and 0.12% with
Born charges).

Header:

- "Under usual conditions this phase exists from 0 to 3093K": 3093 K is
  2820 C, the congruent melting point of ThN (Benz et al. 1967). Th3N4
  loses nitrogen and forms ThN: Benz et al. still found Th3N4 (N:Th 1.28)
  after equilibration at 1960 C under 920 torr of nitrogen, and Tagawa
  1970 (Table 1) gives decomposition at 1960 C under 1 atm. Konings et al.
  2010: "Th3N4 decomposes to ThN before melting". Below about 1000 C Th3N4
  is stoichiometric, at higher temperature it loses some nitrogen (N:Th
  1.33 at 1603 C, 1.28 at 1960 C, Benz et al. 1967).
- The structure reference has no journal or DOI (Acta Cryst. B 27,
  243-244, https://doi.org/10.1107/S0567740871001973).
- The phonondb address (`phonondb.mtl.kyoto-u.ac.jp`) is dead: the entry
  is in the NIMS Materials Data Repository
  (https://mdr.nims.go.jp/datasets/dadeedff-7e62-47ef-b592-8fb73e4ab494).
- The OCLIMAX paper has two authors, Cheng and Ramirez-Cuesta (not
  Kolesnikov), https://doi.org/10.1021/acs.jctc.0c00569.
- One line has 81 characters. The tool name `ncrystal_onlinedb2ncmat` is
  not wanted in headers.
- The header does not say that the curves come from force constants
  without Born charges.

None of these is an error of the data, so they are not quick fixes.

Sources (upstream):

- COD 2107066 gives `_atom_site_U_iso_or_equiv` 0.0 for all atoms, while
  the paper refined one overall B = 0.9 +- 0.2 Aa^2 (text, p. 243), and
  `_journal_page_last` 243 (the paper is pages 243-244). Candidate for
  `UPSTREAM_ERRORS.md`.
- COD 2310341 (Benz and Zachariasen 1966, X-ray) has N at z = 0.137 and
  0.389: in the cell of the data file these positions change the Bragg
  cross sections by 57% on average (284% at most). X-rays hardly see N
  next to Th, and the neutron refinement agrees with DFT (mp-467: 3.0% on
  average, 14.8% at most), so the neutron positions are kept.

Element data: the total cross section of Th metal measured by Kobayashi et
al. (EXFOR 21964002 and 21759002) is 2 to 5% below that of NCrystal's Th
(free scattering cross section 13.24 b) from 0.1 to 1 eV, as already
noted for `Th_sg225`. This affects all Th files and is not changed
here.

## Sources

Fetched by `scripts/fetch.py` (see `input/provenance.json`):

- the data file of NCrystal 4.4.6,
- COD 2107066 (Bowman and Arnold 1971) and COD 2310341 (Benz and
  Zachariasen 1966),
- mp-467 of the Materials Project: structure, force constants of its
  phonons (pheasy, at its relaxed cell), their Born charges and dielectric
  tensor and the elastic tensor,
- phonondb mp-467 in the NIMS repository (`phonopy_params.yaml.xz`, with
  Born charges and dielectric tensor), and the 2018 archive of the same
  entry kept by the WMD group (source of the curves of NCrystal 4.4.6),
- `values.json`: values from publications, each with where it is printed.

Publications used (open access unless said otherwise):

- Bowman and Arnold 1971: lattice parameters, positions, the overall B.
- Benz, Hoffman and Rupert 1967 (J. Am. Chem. Soc. 89, 191): phase
  equilibria, stability limit.
- Tagawa 1970 (J. At. Energy Soc. Japan 12, 658, open on J-STAGE):
  decomposition at 1960 C under 1 atm.
- Ono, Kanno and Mukaibo 1973 (J. Nucl. Sci. Technol. 10, 391, open on
  J-STAGE): heat capacity of Th3N3.93 (less than 2% ThO2) from 450 to
  850 K, adiabatic calorimetry relative to ThO2. Their fit (text, p. 394):
  Cp = 41.30 + 8.47e-3 T - 6.37e5 T^-2 cal/(K mol), and Table 1 of
  thermal functions from it (298.15 to 900 K, of which only 500 to 800 K
  lie within the measured range and are used for Cp). Their entropy at
  298.15 K (37.22 cal/(K mol) = 155.7 J/(K mol)) is derived from the Gibbs
  energy and enthalpy of formation (text), not from calorimetry. It is
  shown, as calculated, with their entropies at higher temperatures. Their
  Cp at 298.15 K (an extrapolation of the fit, 153.3 J/(K mol)) is 4%
  above that of Rand.
- Konings, Morss and Fuger 2010 (chapter 19 of "The Chemistry of the
  Actinide and Transactinide Elements", DOI 10.1007/978-94-007-0211-0_19,
  not open access): S(298.15 K) = 182.8 +- 2.1 J/(K mol) (Table 19.34,
  not marked as estimated, the thorium values from the IAEA reviews of
  Chiotti et al. 1981 and Holley et al. 1984 according to the caption,
  while the text names Rand 1975 for the enthalpies of ThN and Th3N4) and
  Cp = a T^-2 + b + c T up to 2000 K (Table 19.35, Rand 1975, marked as
  estimated). The text notes low temperature heat capacity measurements
  of Th3N4, which were not identified (requested, see `open.json`). So the
  provenance of 182.8 is unclear.
- Peterson and Curtis 1973 (ORNL-4503 Vol. II, revised, OSTI 4405583,
  open): compilation, Table 6 with the lattice parameters of Benz and
  Balog (1971) up to 1905 C, used for the thermal expansion. Also the old
  drop calorimetry of Sato (1939), on a sample with 21.87% ThO2 (Ono et
  al.), not used.

Searched without result: phonon dispersion, inelastic neutron scattering,
Raman, infrared and elastic constants of Th3N4 (only DFT studies were
found, e.g. Sahoo et al. 2020, https://doi.org/10.1063/1.5145070). EXFOR
(searched for TH3N4, TH-N, nitrides of thorium, 90-TH-CMP and 7-N-CMP)
has no data for Th3N4 or any Th-N compound. NIST-JANAF has no thorium
compound.

## Structure

![structures](results/plots/structures.svg)

The data file and mp-467 (DFT) differ by 2.95% on average (14.8% at
most) in their Bragg cross sections in the same cell, which supports the
neutron positions. COD 2310341 (X-ray) differs much more (see above). The
DFT cells: mp-467 a = 3.8754, c = 27.461 Aa (+0.0%, +0.3%), phonondb
(PBEsol) a = 3.8564, c = 26.937 Aa (-0.5%, -1.7%).

Th3N4 is stoichiometric only below about 1000 C (Benz et al. 1967): the
lattice parameters of preparations vary a little (3.869 to 3.875 Aa, 27.38
to 27.40 Aa). The data file keeps those of Bowman and Arnold.

## Dynamics

![vdos](results/plots/vdos.svg)

![vdos at low energies](results/plots/vdos_low.svg)

![branches](results/plots/branches.svg)

Candidates (phonopy, `scripts/phonons.py`, VDOS from a 59^3 mesh, msd and
uij from a 25^3 mesh at 293 K):

| candidate | imaginary (25^3 mesh) | msd Th / N at 293 K, VDOS [Aa^2] | S(298.15 K) [J/(K mol)] |
| --- | --- | --- | --- |
| NCrystal 4.4.6 (OCLIMAX, no Born charges) | (1050 modes, -0.68 THz) | 0.00616 / 0.01025 | 188.84 |
| phonondb with Born charges (proposed) | none | 0.00476 / 0.00844 | 184.83 |
| Materials Project (pheasy, with Born charges) | none | 0.00487 / 0.00859 | 185.21 |

Mean energies agree within 3% for all (Th 14.4 to 14.8 meV, N 48.3 to
48.6 meV), so the candidates differ only at low energies (plot of VDOS/E^2):
the file has about twice the low energy density of the proposed curves
(weight of Th below 5 meV 4.69% against 2.21%, of N 0.30% against
0.12%), the Materials Project nearly the same (2.28% and 0.12%). The Born charges of Th3N4 (an ionic compound)
make the force constants of phonondb and of the Materials Project stable:
with them the lowest branches near Gamma are real along all directions
(lowest frequency at 0.002 of a* 0.012 THz in both). The msd of phonopy with Born charges still changes by up to 6%
with the mesh (Th 0.00466, 0.00477, 0.00493, 0.00483 Aa^2 at 15, 21, 29,
37), with uij anisotropies 0.317 to 0.331 (Th at 0,0,0), 0.156 to 0.193
(Th at 0,0,0.2221), 0.238 to 0.255 (N at 0,0,0.132) and 0.011 to 0.029 (N
at 0,0,0.3766) from mesh 15 to 33. The Materials Project force constants
give a similar msd (Th 0.00498 to 0.00533 Aa^2), but uij anisotropies that
depend more on the mesh (Th at 0,0,0 0.219 to 0.345).

The uij of the proposed file (shapes only, CIF convention, site symmetry
-3m or 3m: U22 = U11, U12 = U11/2): Th at 0,0,0 larger along c (U33/U11
1.37), Th at 0,0,0.2221 smaller along c (0.85), N at 0,0,0.132 larger
along c (1.28), N at 0,0,0.3766 nearly isotropic (0.99). The structure
factors of the file agree with an independent sum over the sites within
0.03%.

### Heat capacity and entropy

![thermo](results/plots/thermo.svg)

- Entropy at 298.15 K: Konings et al. 2010 recommend 182.8 +- 2.1
  J/(K mol Th3N4) (provenance unclear, see Sources). Harmonic: file 188.84
  (+3.3%, 2.9 standard deviations), proposed 184.83 (+1.1%, 1.0),
  Materials Project 185.21 (+1.3%, 1.1). Two effects move these numbers.
  Thermal
  expansion adds at most 1.15 J/(K mol) to the measured value (the
  integral of (Cp - Cv)/T with Cp - Cv = T V beta^2 K and beta constant,
  beta = 1.98e-5 /K from Benz and Balog, V of the data file and the
  Reuss bulk modulus of mp-467, 137.9 GPa): without it every candidate is
  further off (proposed 1.5, file 3.4 standard deviations). And the
  calculations are made at compressed cells: that of phonondb is 2.6%
  smaller in volume than the measured one (a -0.5%, c -1.7%), that of the
  phonons of the Materials Project 2.7%. With the thermodynamic Grueneisen
  parameter beta K V / Cv = 1.34 (same inputs, harmonic Cv of the
  proposed curves), the harmonic entropies at the measured volume would
  be about 5.1 J/(K mol) higher (dS = Cv gamma dlnV): proposed about 190
  (3.4 standard deviations above 182.8), file about 194. The shift is
  alike for all candidates, so their order stays, but it is larger than
  the 4.0 J/(K mol) between the file and the proposed curves, and the
  agreement of the proposed curves within one standard deviation owes
  much to the compressed cell. So the entropy supports the proposed
  curves only weakly. The case for them is the stability of the force
  constants with Born charges (no imaginary modes, against 1050 without),
  confirmed by the independent force constants of the Materials Project.
  Ono et al. 1973 give 155.7 J/(K mol), from formation
  data: file +21.3%, proposed +18.7%, Materials Project +19.0%. Their value
  would need phonon energies 23% higher on average than the proposed
  curves (the scale of all their energies that gives this entropy), while
  the candidates differ from each other by a few percent at most, so it
  rules out all of them equally and does not choose between them. It
  rests on an enthalpy and a Gibbs energy of formation (-310.0 and -282.4
  kcal/mol, 1297 and 1182 kJ/mol), whose difference sets the entropy, so small errors in either move
  it much (1 kJ/mol in their difference changes S by 3.4 J/(K mol)).
- Heat capacity: at 298.15 K Rand's Cp (147.25) is 0.8% above the
  harmonic Cv of the proposed curves, as thermal expansion gives (1.15
  J/(K mol)). From 400 to 600 K the difference grows to 2.4 to 4.5%,
  against an estimated 1.0 to 1.3%. Rand's coefficients are marked as
  estimated. The harmonic Cv is 9.4% (500 K) to 13.8% (800 K) below Ono
  et al. (Table 1, 500 to 800 K), whose values are above the classical
  limit 3NR (174.6 J/(K mol)) over the whole measured range. All candidates give the same Cv there (within
  0.1%), so these data do not tell them apart. The excess may be from
  nitrogen vacancies forming on heating, or from the sample (Th3N3.93),
  but is not explained by thermal expansion.
- Harmonic Cv at 10, 20 and 50 K: file 1.48, 9.02, 40.33, proposed 0.82,
  7.02, 38.73, Materials Project 0.86, 7.11, 38.82 J/(K mol Th3N4). The
  low temperature calorimetry noted by Konings et al. would decide these
  directly (requested).

### Displacements

![msd](results/plots/msd.svg)

Bowman and Arnold refined one overall B = 0.9 +- 0.2 Aa^2 for all atoms
(temperature not stated, room temperature assumed). The b^2-weighted mean
of 8 pi^2 msd at 293 K is 0.655 (file), 0.528 (proposed) and 0.539 Aa^2
(Materials Project): all below, the proposed curves by 1.9 standard
deviations. An overall B of a powder refinement (R = 0.090, absorption
modelled by a transmission factor) also takes up static disorder and
systematic errors,
and Th3N4 easily loses some nitrogen, so this is weak evidence, but it is
the one measurement that favours softer curves. It is not shown on the
validation page (an overall B can not be compared per element).

## Validation

![xs](results/plots/xs.svg)

No measured cross sections of Th3N4 exist (EXFOR, see Sources). Between
the data file and the proposed one, the total cross section changes by at
most 0.30% from 0.5 to 10 Aa at 293.15 K (0.15% rms, near Bragg edges),
0.07% at 20 K. The cross
section without Bragg diffraction changes by -2.1% at 0.3 Aa and -0.8% at
4 Aa at 293.15 K, the inelastic part alone by -12% at 4 Aa (293.15 K) and
-50% (20 K, where it is very small). The coherent elastic cross section
goes up by 11% at 1 Aa and 3.4% at 2 Aa at 293.15 K (smaller msd).

The validation page (`results/datalib/`) is written for the proposed file:
entropy (Konings et al. 2010 and Ono et al. 1973), heat capacity (Ono et
al. 1973, and Rand 1975 shown on request), phonon spectra (no measured data), and the Materials Project
curves as an extra data file.

## Open issues

- Replace the VDOS curves and add uij (first question in `open.json`).
- If the curves are kept, only the header (second question).
- The provenance of the entropy of Konings et al. 2010 and the low
  temperature calorimetry of Th3N4 they mention, and Rand 1975 itself,
  were not found (papers wanted). The entropy of Ono et al. 1973 from
  formation data conflicts with it by 15%.
- COD 2107066: Uiso 0.0 and last page 243 (see Sources).
- Th element data: 2 to 5% above the Th metal measurements at 0.1 to 1 eV.

## References

- A. L. Bowman and G. P. Arnold, Acta Cryst. B 27 (1971) 243-244,
  https://doi.org/10.1107/S0567740871001973
- R. Benz and W. H. Zachariasen, Acta Cryst. 21 (1966) 838-840,
  https://doi.org/10.1107/S0365110X66004018 (COD 2310341)
- R. Benz, C. G. Hoffman and G. N. Rupert, J. Am. Chem. Soc. 89 (1967)
  191-197, https://doi.org/10.1021/ja00978a001
- H. Tagawa, J. At. Energy Soc. Japan 12 (1970) 658-665,
  https://doi.org/10.3327/jaesj.12.658
- F. Ono, M. Kanno and T. Mukaibo, J. Nucl. Sci. Technol. 10 (1973)
  391-395, https://doi.org/10.1080/18811248.1973.9733036
- M. H. Rand, Atomic Energy Review, Special Issue 5 (IAEA, Vienna, 1975)
- R. J. M. Konings, L. R. Morss and J. Fuger, in "The Chemistry of the
  Actinide and Transactinide Elements" (Springer, 2010), chapter 19,
  https://doi.org/10.1007/978-94-007-0211-0_19
- S. Peterson and C. E. Curtis, ORNL-4503 Vol. II, revised (1973),
  https://www.osti.gov/biblio/4405583
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212-5217, https://doi.org/10.1021/acs.jctc.0c00569
- Kobayashi et al., EXFOR 21964002 and 21759002 (Th metal)
