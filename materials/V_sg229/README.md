# V_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.024 Aa, density 6.1179 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2201K (Arblaster 2017), its use for
  normalisation, structure reference in the usual form with its address,
  COD 9012770 and mp-146 as compatible entries, title and full author list
  of the VDOS reference, the inconsistency of the VDOS with the measured
  heat capacity and entropy and its (small) effect on cross sections, with
  numbers.

## Review of the existing file

The triage found the VDOS thermodynamically inconsistent. Checked and
confirmed, against Arblaster 2017 (Table 17, Cp and S with the electronic
part, gamma 9.67 mJ/(K^2 mol)):

| T (K) | Cv file | Cp | Cp - gamma T | Cv/Cp - 1 | Cv/(Cp - gamma T) - 1 | S file | S |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 4.654 | 4.064 | 3.581 | +14.5% | +30.0% | 1.725 | 1.833 |
| 100 | 14.235 | 13.440 | 12.473 | +5.9% | +14.1% | 8.135 | 7.739 |
| 150 | 19.076 | 19.130 | 17.679 | -0.3% | +7.9% | 14.949 | 14.373 |
| 200 | 21.358 | 22.086 | 20.152 | -3.3% | +6.0% | 20.788 | 20.340 |
| 298.15 | 23.226 | 24.390 | 21.507 | -4.8% | +8.0% | 29.730 | 29.644 |

(J/(K mol).) The harmonic Cv exceeds even the total Cp from 35 to 145K,
and the entropy exceeds the measured one from 60 to 298K. The entropy
implies phonon energies 2.9% (electronic part left in) to 10.6% (gamma T
removed) higher than the curve at 100K, 0.4% to 13.8% at 298K. The
triage's numbers against NIST-JANAF V-002 (+8.5% at 100K) agree in sign:
Arblaster 2017 has Cp 13.440 at 100K where JANAF has 13.12, and S(298.15)
29.644 where JANAF has 28.94.

The curve has a tail from 33.5 to 49.3 meV (2.5% of the modes) beyond the
highest phonon energy of vanadium (8.10 THz, 33.5 meV, Sears and Shelley
1991), probably resolution or multiphonon scattering in the measured
spectrum. Its mean energy is 23.1 meV.

Yet the msd at 293K, 0.00696 Aa^2 (B 0.550), equals B=0.55(3) of Butt et
al. 1988, and is 5.4% below the model of Sears and Shelley 1991 (fitted
to the spectrum of Page 1967). Phonon energies 13.8% higher (all scaled,
as the entropy at 298K implies with gamma T removed) would lower the msd
at 293K by 22%, and change the total cross section by at most 0.16% from
0.5 to 12 Aa (-0.08% at 4 Aa, -0.16% at 12 Aa), since vanadium scatters
almost only incoherently and elastically. So the VDOS is kept (decided
with the maintainer), and the inconsistency is stated in the header with
numbers.

Other checks: cell 3.024 Aa as COD 9008557 (Wyckoff 1963, = AMCSD
0011235) and COD 9012770 (W. J. James and M. E. Straumanis, J.
Electrochem. Soc. 107 (1960) 69, 3.0241 at 298.15K).
mp-146: 2.9824 (-1.4%, Bragg cross sections 6% apart). The VDOS is the
bottom panel of Fig. 1 of Munoz et al., Phys. Rev. Lett. 107 (2011)
115501 (pure V, ARCS at SNS, incident energy 80 meV, cold-rolled V of
99.8% purity, temperature not stated). The paper gives a vibrational
entropy of 3.64(1) kB/atom for pure V (30.26 J/(K mol), temperature not
stated).

## Sources

- COD 9008557 and 9012770 (CC0), Materials Project mp-146 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 0.986). Its phonons (pheasy) are
  not used, as the dynamics are not re-evaluated.
- J. A. Munoz, M. S. Lucas, O. Delaire, M. L. Winterrose, L. Mauger, C. W.
  Li, A. O. Sheets, M. B. Stone, D. L. Abernathy, Y. Xiao, P. Chow and B.
  Fultz, Phys. Rev. Lett. 107 (2011) 115501 (authors checked).
- J. W. Arblaster, "Thermodynamic Properties of Vanadium", J. Phase
  Equilib. Diffus. 38 (2017) 51-64, doi 10.1007/s11669-016-0514-7:
  melting point 2201(6)K, gamma 9.67 (9.64 to 9.82 in its Table 1),
  superconducting below 5.4K, Table 17 (Cp, S from 6 to 298.15K) in
  `input/arblaster2017_table17.csv`.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, and V. F. Sears
  and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970 (tables in `input/*.csv`).
- NIST-JANAF V-002 (fetched, superseded by Arblaster 2017 below 298K).
- A. Bosak, M. Hoesch, D. Antonangeli, D. L. Farber, I. Fischer and M.
  Krisch, Phys. Rev. B 78 (2008) 020301(R),
  https://doi.org/10.1103/PhysRevB.78.020301: phonon dispersion of a
  single crystal measured by inelastic X-ray scattering (resolution 3.0
  meV, p. 1, temperature not stated, presumably room temperature), in Fig.
  2(a) only (p. 2). Digitised by a script from the vector graphics of the
  PDF into `input/bosak2008_fig2a.csv` (86 points, two independent
  extractions identical within 0.001 meV, except the triangles, see
  Dynamics). Reference slips: the text and the caption of Fig. 2(b)
  attribute the earlier dispersion from thermal diffuse scattering to Ref.
  8 (a calculation), it is Ref. 17 (Colella and Batterman 1970), and the
  caption of Fig. 2(a) attributes the ultrasonic moduli to Ref. 12 (on
  tantalum), where the text gives Ref. 22.
- EXFOR search (`ncdataprep exfor '23-V-0' --emax 10` and `'23-V-51'`,
  EXFOR of 2026-09-08): 16 and 12 subentries. Used: 40294002 (Vertebnyi
  et al. 1973), 22241012 (Koester et al. 1993), 11634003 (Schmunk et al.
  1960), 20965003 (Dilg and Mannhart 1974), 12840002 (Polo and Robson
  1983), and on request 21278002 (Egelstaff 1953, a powder of 92% V with
  1.9% Fe and 0.4% Si), 11663002 (Palevsky 1953), 11653002 (Brockhouse
  1953), 11652002 (Bendt 1953), 20369004 (Ceulemans and Poortmans 1970).
  Not used: single points (thermal values, 1.44 and 2 eV), resonance
  parameters and empty subentries.

## Structure

![Structures compared](results/plots/structures.svg)

Bragg scattering is tiny in vanadium (0.01 barn at 1 to 1.8 Aa).

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 2.50 to 49.32 meV. The 0.06% of modes below the grid carry 7.9%
of the msd at 293K.

### Phonon dispersion of Bosak et al. 2008

The file has a measured spectrum, with no branches to compare. So a
Born-von Karman model is fitted to the 86 measured energies
(`dispersion_numbers` in `scripts/plots.py`, `ncdataprep.bvk`): tensor
force constants of five neighbour shells (13 constants), linear least
squares on E^2 relative to E^2 of each point, each point on the branch of
its polarisation (fixed by symmetry along these directions, checked as an
eigenvector of the dynamical matrix). Branches as labelled in the figure
and in Table I of the paper: along [xi,xi,0] the circles (T1) are taken as
polarised along [1,-1,0] and the squares (T2) along [0,0,1], since the
ultrasonic lines drawn in the panel have slopes of 57.3 and 50.8 meV per
unit xi (C' and C44, C' the larger) and the circles start on the steeper
one. The three points at H are drawn once and counted once. rms of the
fit: 10.6% with 4 constants (two shells), 5.7% with 7, 3.6% with 11, 3.2%
with 13.

![Phonon dispersion](results/plots/dispersion.svg)

| Branch (points) | rms | mean |
| --- | --- | --- |
| Gamma-H L (18) | 2.0% | -0.1% |
| Gamma-H T (11) | 4.6% | -1.7% |
| Gamma-P-H L (16) | 2.9% | +0.3% |
| Gamma-P-H T (13) | 3.4% | +1.4% |
| Gamma-N L (12) | 1.3% | -0.6% |
| Gamma-N T2 [0,0,1] (10) | 4.9% | -1.4% |
| Gamma-N T1 [1,-1,0] (6) | 1.6% | -0.7% |

(model/measured - 1.) The initial slopes of the model along [xi,xi,0],
49.0 and 56.8 meV per unit xi, are 3.5% and 0.9% below the ultrasonic
lines of the figure. The largest residuals (5 to 9%) are on T along
Gamma-H and T2 along Gamma-N, whose anomalous upward bending the paper
notes (p. 3), and which five shells do not follow.

The spectrum of the model against the curve (`vdos.svg`):

| | curve (Munoz et al.) | model fitted to Bosak et al. |
| --- | --- | --- |
| mean energy | 23.10 meV | 23.28 meV |
| highest energy | 49.32 meV | 32.47 meV (measured 32.68 at H) |
| modes above 33.5 meV | 2.5% | 0 |
| Debye temperature at 0K | 353K (E^2 law) | 377K (E^2 law at 0.244 meV), 376K (elastic limit) |
| msd at 293.15K | 0.00696 Aa^2 (Butt et al. -0.0 sigma) | 0.00627 (-9.9%, -1.8 sigma) |
| Cv/(Cp - gamma T) - 1 at 50, 100, 298K | +30.0%, +14.1%, +8.0% | +20.3%, +12.9%, +8.0% |
| energies from S at 100, 200, 298K | +2.9%, +2.1%, +0.4% | -0.2%, -0.1%, -1.7% |
| energies from S - gamma T at 100, 200, 298K | +10.6%, +12.0%, +13.8% | +7.1%, +9.5%, +11.4% |

The model removes the tail above the highest measured energy and 10 of the
30% excess heat capacity at 50K, but is 10% below the measured B at 293K.
The measured dispersion agrees with the entropy of Arblaster with the
electronic part left in (within 2% from 100 to 298K), and is 7 to 11% too
soft for that with gamma T (the value of the normal state at low
temperatures) removed: the electronic part at these temperatures is likely
smaller than gamma T, which makes the "gamma T removed" numbers above an
upper bound. The model is not clearly better than the curve (msd,
and a fit of 13 constants to one figure), and the effect on cross sections
is at most 0.16% either way, so it is not proposed.

Triangles (L along Gamma-N): the point of the marker that is the data
point is not stated. The box centre is used, the centroid is 0.12 meV
lower (0.67% on average, 2.0% at the lowest point, 5.83 meV). With the
centroids the rms of that branch goes from 1.3 to 1.5%, the force
constants change by at most 0.08 N/m, the mean energy of the spectrum by
-0.07%, the msd by +0.09% and the elastic limit by less than 0.1K: it does
not matter here.

![msd](results/plots/msd.svg)

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Vertebnyi et al. 1973:
0.996 (7-100 meV), 0.980 (0.1-1 eV), 0.982 (1-10 eV). Schmunk et al.
1960: 1.011, 1.016, 1.014. Egelstaff 1953: 1.060 below 5 meV, 1.029 at
5-72 meV. Dilg and Mannhart 1974: 1.002 (8 to 470 micro-eV). Polo and
Robson 1983: 1.011 (0.1 to 1.3 micro-eV). Palevsky 1953: 0.989, 0.990.
Brockhouse 1953: 1.030, 1.035, 1.013. Bendt 1953: 1.031, 1.022, 1.012.
Ceulemans and Poortmans 1970: 0.991, 0.992. Koester et al. 1993: 0.983
(1.26 and 5.19 eV), 0.981 (18.6 eV). The triage traces the 2% offset at
1 to 20 eV to the free scattering cross section (4.81 b from Koester et
al. against 4.90 b in NCrystal), element data rather than the file.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
from 0.1 micro-eV (5 sets shown, 5 on request: Egelstaff 1953, an impure
powder 3 to 6% high, and four older sets that repeat those shown within
3%), heat capacity and
entropy (Arblaster 2017, with gamma), msd (Butt et al., Sears and
Shelley), phonon dispersion (Bosak et al. 2008, digitised, data only).
Missing: a measured phonon spectrum as data (the curve is digitised
from a figure of Munoz et al.), heat capacity over 298K (not transcribed).

## Open issues

- The VDOS has too many modes at low energies (see the table). Replacing
  it (e.g. with DFT phonons of mp-146 or a fit to the measured dispersion)
  would make the heat capacity more consistent, at an effect on the total
  cross section of at most 0.16%. Decided with the maintainer: kept, not
  on the shortlist for a further round, as the effect is negligible. A
  fit to the dispersion of Bosak et al. 2008 (Dynamics) confirms the
  direction (no modes above 32.5 meV, Cv at 50K 20% instead of 30% above
  Cp - gamma T) but gives an msd 10% below the measured B, so it does not
  change that decision.
