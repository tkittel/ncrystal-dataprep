# First findings

Results of a quick first look at ENDF/B-VIII.1, evaluated with `scripts/endfres.py` and cross-checked against NJOY. The numbers come from `scripts/first_look.py` (see `output/first_look.txt`) and `scripts/bragg_sums.py` (see `output/bragg_sums.txt`). **These are not design decisions.** The element lists, sizes, energy limits and tolerances are only indications, and are to be replaced by the results of the data collection. Suggestions in the text have not been agreed to by the maintainer. The design itself is in [design.md](design.md).

## 1. Summary

- **Size is not a problem.** All relevant nuclides together (about 240) fit in one table of about 58 kB (as 4 byte numbers), for energies up to 20 eV. This is the total, not per element.
- **Parameterisation:** a smooth background plus a few poles, one per resonance. Doppler broadening is then an exact formula, so one table serves all temperatures.
- **Keep the existing atom data as the reference at 2200 m/s**, possibly with a few updated absorption values (section 4.3). The new table describes only the change with energy.
- **A relative factor is right for absorption, but not for the coherent scattering length.** That needs an additive, complex shift.
- **Coherent Bragg scattering in multi-element crystals can be exact.** It needs four cumulative sums per plane list instead of one.

## 2. Which elements matter

Largest change below the given energy, natural elements at 293.15 K (absorption) and 0 K (scattering). "abs" is the deviation from 1/v. "b shift" is the change in the coherent scattering length since 2200 m/s.

| Element | abs <0.1 eV | abs <1 eV | abs <5 eV | b shift <0.1 eV | b shift <1 eV |
|---|---|---|---|---|---|
| Sm | 475% | 475% | 475% | 8.8 fm | 9.3 fm |
| Lu | 312% | 921% | x140 | 0.09 fm | 0.2 fm |
| Cd | 185% | 698% | 698% | 1.5 fm | 5.6 fm |
| Gd | 62% | 100% | 100% | 11.6 fm | 13.7 fm |
| Eu | 45% | 967% | 967% | 1.2 fm | 13.4 fm |
| Er | 36% | x61 | x61 | 0.09 fm | 2.9 fm |
| Rh | 13% | x20 | x230 | 0.04 fm | 2.3 fm |
| In | 11% | 864% | >x1000 | 0.12 fm | 4.5 fm |
| Hf | 8% | x43 | x818 | 0.08 fm | 4.1 fm |
| Hg | 7% | 52% | 90% | 0.05 fm | 0.5 fm |
| Dy | 6% | 36% | x23 | 0.5 fm | 5.2 fm |
| Ir | 1% | x61 | x97 | 0.22 fm | 8.1 fm |
| Yb | 2% | x22 | x32 | 0.02 fm | 0.3 fm |

- **Smaller below 1 eV, large below 5 eV:** Ag, Te, Cs, Xe, Sb, Tb, Ho, Tm, Ta, W, Re, Os, Au, Nd, Pd, U, Th, Pa, Sr (Sr87).
- **Small everywhere below 5 eV** (absorption within 5% of 1/v): H He Li Be B C N O F Ne Na Mg Al Si P Ar K Ca Sc Ti V Cr Mn Fe Ni Cu Zn Ga Ge Br Rb Y Zr Tl Pb Bi.
- The remaining elements (S Cl Co As Se Kr Nb Mo Ru Sn I Ba La Ce Pr Pt) deviate by more than 5% somewhere below 5 eV.
- U is dominated by U238 and U235 above 1 eV. Pure isotopes are covered through their own nuclide entries. Pu is not in the atom database of NCrystal and is not counted.
- **Bundled materials containing affected elements:** AgBr, Ag, Au, Dy2O3, HfO2, Ho2O3, Kr gas, LaBr3, Lu2O3, Lu2SiO5, Sr, SrF2, SrH2, Th, Th3N4, ThO2, Tm2O3, UF6, UO2, W, Xe gas. No bundled material has Gd, Cd, Sm or Eu yet.

## 3. Parameterisation

For each nuclide, three quantities: coherent scattering length b (complex), total scattering cross section, and absorption times sqrt(E). Each is

    X(E) = c0 + c1*sqrt(E) + c2*E + sum over resonances [ p*Re(P) + q*Im(P) ],   P = 1/(E0 - E - i*G/2)

E0 and G are shared by all three quantities. Cost: 10 numbers per resonance plus 12 per nuclide.

**Doppler broadening** replaces P with a Faddeeva function: `i*sqrt(pi)*w(z)/D`, `z = (E-E0+i*G/2)/D`, `D = sqrt(4*k*Teff*E/A)`. Teff can be the effective temperature from the VDOS. NCrystal has `ncerf` and `ncdawson`, but not w(z) for complex arguments, so that would be a new clean-room function. (This is for a Gaussian distribution of the energy. The final method is slightly different, see section 8 of [process_study.md](process_study.md).)

Total size (from `output/first_look.txt`), only counting nuclides that change by more than 1%:

| Valid up to | Nuclides | Resonances | Numbers | As 4 byte numbers |
|---|---|---|---|---|
| 5 eV | 214 | 644 | 9 008 | 36 kB |
| 20 eV | 239 | 1 166 | 14 528 | 58 kB |
| 100 eV | 261 | 2 893 | 32 062 | 128 kB |

Accuracy:

- Up to 20 eV, the largest error against the ENDF resonance formulas at 0 K is 0.05% for the median nuclide, and below 1.3% for 90% of them. U233 and U235 are worst, with errors up to 20-40% at isolated points, because fission channels interfere. They need extra terms.
- 7 significant digits are enough, but only with a regularised fit. An unregularised fit fails completely when rounded.
- Doppler broadened absorption against NJOY at 293.15 K, 0.01-5 eV: worst point below 1% for Gd155, Gd157, Cd113, Sm149, Eu151, In115, Dy161, Er167, Lu176, Hf177, Ir191 and Rh103. For Au197 (up to 18 eV) it is 1.2%, for U238 (up to 4 eV) 0.3%.
- Without broadening, the worst errors are about 3% for Cd113, 53% for In115 and 71% for Sm149 (all up to 5 eV).

## 4. Relation to existing atom data

| Quantity | Rule | Reason |
|---|---|---|
| Absorption | sigma_DB * factor(E) | Always positive, so a relative factor works |
| Coherent length | Re(b_DB) + shift(E), plus imaginary part from the table | b can pass through zero and is complex |
| Incoherent | sigma_DB + change(E), clipped at 0 | Clipping is needed only for Cd, Ir, Kr and Tm |

Reasons to keep the current numbers rather than take everything from ENDF: ENDF reproduces measured thermal scattering lengths poorly for many nuclides, since its spin-dependent background is only approximate. The energy-dependent part does not have this problem.

### 4.1 The imaginary part of b, ignored by NCrystal 4.4.6

The imaginary part is the absorption. The optical theorem ties them together:

    Im(b) = sigma_abs/(2*lambda)     (sign and a tiny scattering contribution ignored)

For Gd, 49700 b at 1.798 Aa gives 13.8 fm. For a 1/v absorber Im(b) does not depend on energy.

The same amplitude also determines the scattering, since the coherent cross section is 4*pi*|b|^2 and |b|^2 includes the imaginary part. For natural Gd at 2200 m/s:

| | Coherent cross section |
|---|---|
| Real part only, as in NCrystal 4.4.6: 4*pi*(6.5 fm)^2 | 5.3 b |
| With imaginary part: 4*pi*(6.5^2 + 13.8^2) fm^2 | 29 b |

- **What is wrong in NCrystal 4.4.6:** not the absorption, but the extra elastic scattering that comes with strong absorption is missing.
- **Practical effect:** small, since 24 b of missing scattering sits next to 49700 b of absorption. It mostly matters for Bragg intensities from Gd compounds.
- **Affected:** only very strong absorbers, i.e. Gd, Sm (-1.6 fm), Eu (-1.3 fm), Cd (-0.7 fm) and pure isotopes such as He3 and B10 (1-1.5 fm). It is about 0.001 fm for Cu.
- **Data needed at 2200 m/s:** none, since it follows from the absorption values we already have. At other energies the resonance table provides it.

### 4.2 Compositions

The table is per nuclide. Natural elements are mixed from their isotopes at load time. This needs natural abundances, and isotopes which the atom database did not have (all of Ru, Xe and Ir, most of Hg and Kr).

### 4.3 Consistency with ENDF at 2200 m/s

Where the two sources disagree, scaling the ENDF curve to our thermal value shifts the whole curve, including peaks that ENDF may have right. We must therefore consider updating some of our numbers, to be consistent with both low energy neutron scattering and the ENDF world.

Among the strong absorbers, four nuclides cause nearly all of the disagreement:

| Nuclide | Ours | ENDF/B-VIII.1 (0 K) | Difference |
|---|---|---|---|
| Cd113 | 20600 b | 19860 b | -3.6% |
| Sm149 | 42080 b | 40140 b | -4.6% |
| Gd157 | 259000 b | 253300 b | -2.2% |
| Dy164 | 2840 b | 2650 b | -6.7% |

- **Agree within about 1.5%:** He3, Li6, B10, Eu151, Gd152, Gd155, Dy161, Er167, Lu176, Hf174, Os184, Hg196, Hg199, U233, U235.
- **Other differences:** Yb168 (+3.4%). For natural elements, see the element table in `output/first_look.txt`.
- **Suggestion:** update the absorption of the few strong absorbers and their natural elements once there is a published source for each. Leave the scattering lengths alone, since ours are the more reliable ones.

## 5. Use in the physics models

- **Absorption:** simple scaling. The 1/v model gets a tabulated alternative, built per material and temperature. The existing fast cross section tables may suit this.
- **Incoherent elastic, free gas, inelastic:** scale by the cross section at the incident energy. This is an approximation for inelastic scattering, since the resonance really sees the collision energy.
- **Coherent in mono-atomic materials:** simple scaling with |b(E)|^2, exact.
- **Coherent in compounds:** exact, see section 5.1.

### 5.1 Exact Bragg scattering in compounds

b(E) of a resonant element cannot be taken outside the sum over planes as one common factor. But the sum splits into a few pieces, each with its own b factor outside. For one plane, collect the atoms by element:

    F = b(E)*G + N

- G: sum over the atoms of the resonant element of the phase and Debye-Waller factors.
- N: the same sum over all other atoms, including their constant scattering lengths.

G and N depend on the plane but not on the energy. Squaring gives

    |F|^2 = |b|^2*|G|^2 + 2*Re(b)*Re(G*conj(N)) - 2*Im(b)*Im(G*conj(N)) + |N|^2

- **Cross section:** each of the four plane-dependent terms gets its own cumulative sum with the usual weights, made once at initialisation. At runtime, look up four numbers instead of one and combine them with b(E). The interference between the elements is kept exactly.
- **Centrosymmetric crystals:** with the origin at the inversion centre, G and N are real and three sums are enough.
- **Sampling a plane:** the same binary search as for constant b, where each step combines the four numbers.
- **Several resonant elements:** n elements need (n+1)^2 sums, or (n+1)*(n+2)/2 for centrosymmetric crystals. All other elements stay together in N, so Gd2SiO5 needs only four.
- **Check:** a toy GdN-like crystal agrees with direct summation to rounding error.

The formula is the easy part. Most of the work is around it: the plane list must carry the split structure factors, and the powder, single crystal and layered crystal models must all use them.

**Why not simpler.** In simple cubic toy crystals:

- Constant b: totals wrong by up to 73%.
- One overall factor on the curve for constant b: totals within 8% (within 1% in most cases), but up to 39% of the intensity in the wrong reflections (GdN 28% at 25 meV, CdTe 17% at 0.2 eV).

### 5.2 Which elements to treat as energy dependent (elaslux)

The number of sums grows with the square of the number of resonant elements, so only elements that matter should count.

**Decide per material at load time, not with a flag in the database.** The resonance table already gives the variation of b. Whether it matters depends on the material: 0.1% Gd on a site and pure Gd need different answers.

**Criterion.** Estimate how much the Bragg cross section changes if b of the element is kept constant. Consider only energies where the crystal has significant Bragg scattering: from its Bragg cutoff up to where Bragg becomes a minor part of the scattering. Below a tolerance, the element is treated as constant and adds no sums. The tolerance can follow the precision fraction that each `elaslux` level already has, used for dropping weak planes and for the automatic `dcutoff`.

**How many can qualify.** Natural elements where b shifts by more than 1% from its 2200 m/s value (relative to |b|, or to 3 fm if |b| is smaller):

| Up to | Count | Elements |
|---|---|---|
| 0.05 eV | 6 | Sm Gd Eu Cd Pm Dy |
| 0.1 eV | 11 | also In Ir Pa Lu Er |
| 0.3 eV | 25 | also Hf Rh Re Tm Os Ra Au Ho Hg Nd Ag W Ta Na |
| 1 eV | 33 | also Xe Cs Yb Tb Co Pr Tc Th |

The upper energy matters a lot. Most materials should have zero or one such element, and a few two or three. (Na needs a check, since the amplitude of Na23 was approximated.)

**Memory.** A plane family takes 32 bytes in NCrystal (with a space group). Extra cost without centrosymmetry:

| Resonant elements | Sums | Extra bytes per family |
|---|---|---|
| 1 | 4 | 24 |
| 2 | 9 | 64 |
| 3 | 16 | 120 |
| 5 | 36 | 280 |

This must count towards the existing `elaslux` memory limit on the plane list.

**If a material has many resonant elements.** Write b as its reference value plus a shift. The quadratic growth then comes only from products of two shifts, which are negligible when both are small. Dropping those leaves quadratic growth only for the strong elements (Gd, Sm, Eu, Cd), while each weak one adds two sums. Leave this out until a real material needs it.

## 6. Infrastructure

1. New component with the built-in table and an immutable per-nuclide object that evaluates the curves at a temperature.
2. `AtomData` holds an optional pointer to it. Mixtures combine their components. Its present accessors keep returning the 2200 m/s values, so existing callers are unaffected.
3. `FillHKL` provides G and N (section 5.1) per plane when a resonant element is present. The public plane list needs this too.
4. Overrides: an extra keyword in `@ATOMDB` and `atomdb` can later supply poles for an atom, or switch resonances off. Raw resonance parameters (energy, widths, spin) are the more natural user input.
5. A switch to turn resonances off is needed for comparisons.

Code that assumes 1/v absorption from the single 2200 m/s number does not benefit automatically. In McStas that is the Union component, `PowderN` and `Single_crystal`. `NCrystal_sample` and `NCrystal_filter` use our absorption process and do benefit.

## 7. Data source and gaps

- ENDF/B-VIII.1 has files for all nuclides in the atom database. The table would be generated by a script in `devel/`, which needs the ENDF files but no NJOY at build time.
- The evaluator covers only s-wave resonances. Six p-wave resonances lie below 5 eV: La139 (0.734), Sn117 (1.327), Pd108 (2.96), U238 (4.407), I127 (4.41) and Cd111 (4.563). They matter only for absorption, and need extra poles.
- For some light nuclides (e.g. K39, Ni58, Cr50) part of the absorption is a separate 1/v term in ENDF. Absorption should therefore be fitted to the reconstructed cross section and not to the resonance parameters.
- No resonance data for Na23, Te120, Ru96, Ru98 and Os184 could be used. This is unimportant.
- Not yet checked: comparison with measured or published energy-dependent scattering lengths (Lynn and Seeger 1990 tabulate the rare earths), and the size of the error in the inelastic approximation.

