# Al

Decided: all values kept as in Sears 1992 (coherent scattering length
3.449 fm, incoherent cross section 0.0082 b, absorption 0.231 b).

![measurements](measurements.svg)

- The free cross sections of Al measured at eV energies are 1.0 to 1.5%
  above that of the element data: Koester et al. 1979 1.4134(10) b,
  Dilg 1974 1.417(3) b, Triftshaeuser 1965 1.4083(11) b, against 1.3967 b.
  Mughabghab 2018 adopts 1.4134 b, and with b 3.449 fm derives an
  incoherent cross section of 0.0098 b from it.
- Most of the gap is the neutron-electron term, which NCrystal leaves
  out: b_ne = -1.32(4)e-3 fm per electron adds Z |b_ne| = 0.017 fm to the
  scattering length at large momentum transfer, +0.0139 b (+1.0%) on the
  free cross section (Koester et al. 1979 and 1991,
  doi:10.1016/0092-640X(91)90012-S). With it, the measurements are within
  -0.2 to +0.5% of the element data, inside the error of b (0.3%).
- Fitting the eV totals without that term would need an incoherent cross
  section of 0.024 b. The measurements of the spin incoherence of 27Al
  (pseudomagnetic precession, which the neutron-electron term does not
  enter) give 0.0076 to 0.0083 b, direct incoherent scattering 0.010 b
  (an upper limit). 0.024 b would also raise cold-neutron totals of
  Al_sg225 by 1.5 to 1.9% at 6 to 8 Aa, where the neutron-electron term is
  nearly absent.
- The coherent scattering length is measured four times at zero momentum
  transfer (interferometry, Christiansen filter), all within 0.002 fm of
  3.449 fm.

Open:

- Modelling the neutron-electron term in NCrystal, for all elements: about
  +1% at eV energies for Al and Ca, +2.3% for Pb, and a rise of Bragg
  intensities with momentum transfer (+0.3 to +0.8% for Al). A decision
  on the code, not on element data.
