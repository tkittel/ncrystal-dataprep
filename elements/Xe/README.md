# Xe

Decided: incoherent cross section 1.30 b, so that the bound scattering
cross section is the measured 4.344 b (Fix 2 of `NCAtomDB.cc`). The
coherent scattering length stays at 4.92 fm. Sears 1992 has no measured
incoherent cross section for Xe (printed as 0). NCrystal 2.1.0 to 4.4.6
had 1.16133 b.

![measurements](measurements.svg)

- 1.16133 b = 4 pi (3.04 fm)^2 came from a misread table: in the HTML
  copy of the list of Sears 1992 that the element data were generated
  from, the Xe row puts "3.04" in the column of the incoherent length in
  fm. 3.04 b is the coherent cross section, 4 pi (4.92 fm)^2. cif2hkl has
  the same misreading, so its 1.16133 b is no independent check.
- Bound scattering cross section, both measured as a ratio to Ne (on the
  Ne value of the element data, 2.628 b bound):
  - Haddock et al. 2019 (doi:10.1103/PhysRevC.100.064002): 4.344(17) b,
    from small-angle scattering of the gas, with the neutron-electron term
    in their simulation (so the value is nuclear). Ar 0.683(5) b and Kr
    7.685(26) b of the same runs agree with the element data (0.683,
    7.675 b).
  - Krohn and Ringo 1966 (doi:10.1103/PhysRev.148.1303): free 4.30(2) b
    against free Ne 2.415(10) b, which is 4.310(20) b bound on the same Ne
    scale.
  - Older: Harris 1950 4.3 b (10%), Genin et al. 1963 4.6(5) b.
- The scale carries about 1% from Ne, common to all these gases.
- Coherent scattering length: the measurements scatter from 4.69(4) fm
  (Kaiser et al. 1979, interferometry) to 4.92(3) fm (Meier 1985,
  Christiansen filter, recommended by Koester et al. 1991,
  doi:10.1016/0092-640X(91)90012-S), 4.6 sigma apart. Weighted mean of
  all six 4.840(22) fm, chi2 23.9 for 5. 4.92 fm is kept: the free-gas
  file uses only the total, and the split between coherent and
  incoherent parts is not settled.
- Spin incoherence alone (Lu et al. 2024, doi:10.1103/PhysRevC.109.L011001,
  129Xe and 131Xe) is about 0.12 b. The rest of the 1.30 b would be
  isotopic incoherence, never measured: no isotope scattering lengths of
  Xe are known.
- Effect: scattering of Xe +3.35%. Totals of Xe_Gas_STP +0.5% at 25 meV,
  +0.9% at 0.1 eV, +1.7% at 1 eV (absorption dominates below). gasmix::Xe
  likewise.

Not changed:

- Absorption 23.9 b (Sears 1992, 23.9(12) b). Mughabghab 2018 has
  24.2(4) b capture. Within errors.
- Above about 0.5 eV the capture of Xe rises above 1/v (resonances of
  124Xe at 5.2 eV, 129Xe at 9.6 eV, 131Xe at 14.4 eV): +3% at 1 eV, +13%
  at 2 eV. Needs tabulated absorption in NCrystal.
