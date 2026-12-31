# Zr_sg194

Header only: the data lines of NCrystal 4.4.6 are kept, with the known
deficit of the VDOS stated in the header.

## Summary

Changes of `results/Zr_sg194.ncmat` against Zr_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, phase, lattice system and space group, phase range
  0 to 1135K (alpha-beta transition, NIST-JANAF Zr-002).
- Structure: one reference, COD 9008523 (Wyckoff 1963, the same entry as
  AMCSD 0011201, which 4.4.6 cited twice). Compatible: mp-131.
- VDOS reference with all authors, and what the curve is: the phonon
  density of states of the embedded atom potential no. 2 of Mendelev and
  Ackland, Phil. Mag. Lett. 87 (2007) 349 (Fig. 1 of Crocombette et al.
  2015).
- The deficit with numbers: Cv at 100K 19.15 J/(K mol), 2.8% above Cp of
  NIST-JANAF (18.62, with the electronic part), msd at 293K 6% above the
  Sears and Shelley 1991 model of the dispersion measured by Stassis et
  al. 1978. Why the site is isotropic. Lines within 80 characters.

## Review

Triage found the VDOS too soft, confirmed here:

- Cell and density (6.5063 g/cm3) as COD 9008523. mp-131 same pattern.
- VDOS (1.9 to 22.9 meV, mean 15.3 meV): Cv at 100, 200, 298.15K 19.15,
  23.27, 24.17 J/(K mol), NIST-JANAF Cp 18.62, 23.87, 25.20. Entropy 6.0%
  above JANAF at 100K, 1.2% at 298K. msd B 0.606 Aa^2 at 293.15K against
  0.570 (Sears and Shelley 1991, +6.2%, same ratio from 100 to 1000K).
  Energies 5.5% higher would change the total cross section above the
  Bragg cut-off by at most 0.8% (293K) and 1.4% (600K), below it by -0.7
  to -3%.
- Materials Project: own phonopy run on the mp-131 force constants
  (`scripts/phonons.py`) gives 54 imaginary modes on a 29x29x17 mesh
  (transverse acoustic near Gamma along a*, lowest -0.31 THz), msd
  0.01190 Aa^2 at 293.15K, anisotropy 0.043 (U33 smaller). The triage
  numbers (0.00977, 0.051, "no imaginary modes") are not reproduced.
  Either way softer than the file, not usable.
- No measured uij of Zr found (not in Gopi Krishna and Sirdeshmukh
  1998). No uij.

## Sources

COD 9008523 (CC0), mp-131 structure and force constants (CC BY 4.0),
NIST-JANAF Zr-002, EXFOR (see `input/provenance.json`).

## Validation data (`results/datalib/`)

- Total cross sections: Salama et al. 1973 (30468008), Joki et al. 1961
  (11635006, within 3%), Egelstaff 1952 (21144003, 4 to 10% above),
  Rapeanu et al. 1973 (30726002), Koester et al. 1981 and Malik et al.
  1970 on request (within 1.2%). Below the Bragg cut-off: Palevsky 1955
  (11782006) +10% at 300K, +26% at 120K, +40% at 1039K (median,
  `plots/xs_cold.svg`). 14225003 (zirconia) stays out.
- Heat capacity and entropy: NIST-JANAF Zr-002, electronic part not
  removed (no evaluated gamma at hand).
- Missing: a measured Debye-Waller factor of Zr.

## Open issues

The VDOS should be replaced by one from the measured force constants of
Stassis et al. 1978 (or own DFPT), which needs a re-evaluation of the
dynamics outside this header update. Not raised in `open.json`: the
header update needs no decision.
