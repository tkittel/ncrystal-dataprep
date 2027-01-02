# Resonances in the cross section tables

How energy dependent scattering lengths can enter the scattering processes of NCrystal without spoiling the cross section tables (`IsoXSTable`), and at what price. Measured with C++ test programs using the real processes of NCrystal 4.4.7 (in development). **Everything marked as a proposal is not agreed to by the maintainer.** What is agreed is in [design.md](design.md).

Two concerns started this study:

1. The table format makes the usual processes exact (e.g. powder Bragg diffraction) or easy to describe. Do resonances spoil that?
2. The effective temperature is easy to apply to incoherent processes. What about coherent ones?

## 1. Short answers

- **The tables survive.** No refit is needed. A table is multiplied by an energy factor piece by piece, with an error bound that is known without sampling. Processes and energy ranges with a constant factor keep exactly the table they have.
- **Bragg diffraction stays exact at the edges**, in compounds too. Where b(E) varies, only the smooth part between edges becomes approximate, with a chosen precision.
- **Materials without resonances pay next to nothing.** Of the 133 materials of the standard library, 38 change by less than 0.001% below 5 eV, and 17 of these are exactly as without resonances there. They only take a fraction of a ms longer to load.
- **The upper limit hardly matters for speed.** One lookup in the final table costs the same for 10 eV and 1 keV. Only the time for building the curves depends on it, and the size of the data.
- **Loading gets hardly slower** (section 4): with resonances up to 1 keV, 106 of the 128 solids and liquids of the standard library take less than 1% longer to load than without resonances. The median is 0.2%.
- **Coherent scattering** uses the effective temperature of each atom inside the structure factor. This is exact for a harmonic crystal except for a small dependence on the scattering angle, which is quantified in section 5. A correction which costs nothing at runtime removes most of it.
- **An independent review** of the approach confirmed the above and found flaws elsewhere (section 9). The most important ones:
  - The first rule for incoherent scattering at 2200 m/s, a factor when it has to decrease, removes most of the scattering in some strong resonances.
  - Part of the resonance scattering was counted as elastic, but is inelastic.
- **Another data format (agreed):** one complex scattering length per spin state, plus absorption (section 8). This solves both flaws, and needs fewer numbers. The test programs use it, and all measurements here are with it.

## 2. Products of tables and factors

The table stores e times the cross section between two energies as `P(u) + sqrt(e)*Q(u)` with cubic P and Q. The energy factors (e.g. all scattering of the element, or |b|^2) are described by piecewise cubics as well.

- Table piece times factor piece has degree 6 in u. It is replaced by the cubic with the same values and slopes at both ends. What is left out is exactly `u^2*(1-u)^2*q(u)` with a quadratic q, so the error is at most max|q|/16, and max|q| is bounded by the Bernstein coefficients of q.
- An interval is only halved if this bound is above the tolerance (2e-5 used, much less than the limits of the curves). No sampling, no fit, no iterations.
- Where either of them is constant, q is zero: no error and no extra points.
- If all factors of a material are constant up to more than 5 eV, the table and processes of NCrystal are used as they are up to there. This is so for 17 of the 133 materials.
- The product is the definition of the cross section of the process, so the table and the direct evaluation agree to rounding, as `createIsoXSTable()` requires.
- Sampling is passed on to the unchanged process, since the factor does not change the distributions (agreed: inelastic scattering uses the factor at the incoming energy).

Points in the final table against the tolerance of the products, from `output/strong_elements.txt`:

| Crystal | without | 1e-3 | 1e-4 | 1e-5 | 1e-6 | 1e-8 |
|---|---|---|---|---|---|---|
| Cd | 1316 | 3203 | 3217 | 3283 | 3609 | 7276 |
| Gd | 2252 | 5776 | 5792 | 5855 | 6454 | 13597 |
| EuO | 1215 | 3951 | 3974 | 4050 | 4351 | 8147 |

So the products can be made far more precise than the curves at a modest cost. Nearly all of the added points describe the resonances themselves.

**One sum for all.** The products are not calculated for each process. Each one keeps its table, together with a short table of factors. The products only appear when all processes of the material are added up, which NCrystal does anyway:

- The energies of all tables are merged once, and the position in each table only moves forward, so there are no searches. NCrystal adds up tables in the same way (`mergeIsoXSTables`), and its function is used wherever all factors are constant.
- The table of Bragg diffraction can have 100 times more energies than the others. These are therefore added up first, so that only two tables are left where there are many energies.
- When sampling, the process is chosen by its own cross section times its factor.

**Building the curves.** The method in `prototype/tables.cc`:

1. All curves of an element are one linear sum over the resonances of all its isotopes and spin states: absorption times sqrt(E), both parts of b, and all scattering. For the latter, the product of a resonance and the smooth background is split in two: the background at the (complex) energy of the resonance goes into the strength of the resonance, and the rest is smooth.
2. The energy range is split into windows. Resonances which are not close to a window are summed once, as a polynomial with 10 terms. Only those close to it are evaluated one by one. Windows with more than 6 close resonances are halved.
3. The curves become cubics between energies with known values and slopes. The error is at most step^4/384 times the fourth derivative. The sums also give an upper bound for this derivative, and so the step to the next energy, without trying. Only where the curves change faster than expected is an extra energy needed.
4. From the lowest energy to where a curve has changed by half its tolerance, it is exactly constant and equal to the value of NCrystal. This is only done in the test programs. The curves in NCrystal follow the sum over resonances at all energies, and it is up to the processes to decide where a curve is constant.

**The components.** Each element with a varying factor needs its own incoherent elastic and inelastic component, since the choice of the scattering atom depends on the factors. All constant elements stay together in the processes they have.

**No separate process for resonances.** The amplitudes of a resonance and of ordinary scattering must be added before squaring. For W186 at 2200 m/s, ENDF gives 9.1 fm (10.4 b) and -9.9 fm (12.3 b), so -0.8 fm (0.09 b) together, where published values are -0.72 fm and 0.065 b (`output/compare_published.txt`). Two processes would give 22.7 b. One for the resonances would also need negative cross sections, its own Bragg diffraction and phonons, and would count the tails of resonances twice, since they are part of the values at 2200 m/s.

## 3. Bragg diffraction in compounds

- Averaging each plane with the opposite one, `|F|^2 = sum over j,k of Re(b_j*conj(b_k))*Re(A_j*conj(A_k))`, with A_j the sum of phases and Debye-Waller factors of element j. For powders, K groups of atoms therefore need K(K+1)/2 sums, in all crystals and not only in centrosymmetric ones.
- All elements with constant b are one group. One resonant element gives 3 sums, two give 6.
- Each sum is a step function, which is exact in the table. Multiplied with its factor and added, it gives one table with the edges at the exact energies.
- A plane is picked by a binary search, where each step combines the sums. This is the one place with a price at runtime: picking a plane takes three to four times as long (table in section 4), and only in compounds with a resonant element.
- **An element needs its own sums only if it matters (proposal):** the change of its coherent scattering, times the elastic part of scattering at that energy, must be above 0.1% of all its scattering. Since little of the scattering is elastic at a few eV, only 10 of 133 materials need more than one sum. A simpler rule without the elastic part gives far more. Smaller changes are included in the incoherent elastic scattering, so the total is right on average over many planes, and within 0.07% at each energy. With 0.005% instead of 0.1%, all but three materials would be within 0.01% below 5 eV, but 31 materials would need more than one sum. Loading takes about the same time either way.
- Materials with one kind of atom need one sum and pay nothing.
- Splitting the structure factors into two groups of elements when making the list of planes costs 0.3-1 ms per 80000 planes (`prototype/plane_sums.cc`, `output/plane_sums.txt`).
- Averaging opposite planes is not allowed for single crystals without a centre of symmetry. There, the two directions differ slightly when absorption is strong.

**Limit for exact Bragg diffraction in compounds (proposal).** Tens of materials have elements which only vary at tens of eV or more. There, a neutron sees very many planes and the interference between elements averages out, so extra sums would be wasted. In the test program:

- Up to a limit (fading out between 5 and 7.5 eV), the exact sums are used.
- Beyond it, the diffraction of NCrystal is multiplied by one common factor, `sum over atoms of |b(E)|^2/msd`, divided by the same with constant b. With many planes the cross section is proportional to this sum (msd: mean square displacement), so the total stays right.
- An element which only varies beyond the limit adds no sums, and picking a plane is as fast as without resonances.
- The limit then only decides how far the individual peaks are exact, not whether cross sections are right. Its value is not critical.

A simpler idea fails: keeping b constant beyond the limit and adding the change to the incoherent elastic scattering. In the minima between resonances, elements scatter up to 100 times less than 4 pi b^2, so the incoherent part would have to be negative.

## 4. Price for the standard library

From `output/material_costs.txt`. All costs are relative to NCrystal without resonances.

Extra loading time of the 128 solids and liquids at 293 K:

| Resonances up to | 10 eV | 100 eV | 1 keV |
|---|---|---|---|
| Extra time (ms), median | 0.20 | 0.25 | 0.53 |
| Extra time (ms), 90% quantile | 0.74 | 1.04 | 3.56 |
| Extra time (ms), largest | 6.3 | 8.3 | 10.8 |
| Extra time (%), median | 0.11 | 0.12 | 0.23 |
| Extra time (%), 90% quantile | 0.46 | 0.71 | 2.34 |
| Extra time (%), largest | 1.92 | 2.89 | 4.41 |
| Materials with extra time below 1% | 125 | 119 | 106 |
| Materials with extra time 1-2% | 3 | 7 | 5 |
| Materials with extra time 2-5% | 0 | 2 | 17 |
| Materials with extra time above 5% | 0 | 0 | 0 |

- **What is included:** the curves of all atoms, the terms of Bragg diffraction, and the difference between the final table with and without factors. Each time is the shortest of five passes over all materials.
- **What is not included:** reading the data with the products of resonances (once per isotope, at most 0.2 ms, and 3 ms for all 292 together), and splitting the structure factors (section 3).
- **Longest at 1 keV:** HfO2 11 ms (3.6%), Lu2SiO5 10 ms (2.4%), Dy2O3 9 ms (3.5%), UO2 8 ms (4.2%), UF6 7 ms (2.0%). For metals, which load faster, it is e.g. Pd 4 ms (4.4%) and W 4 ms (4.3%).
- **Curves above 1 keV** are included. They add about 0.2 ms for the median material.
- **At 20 K** with resonances up to 1 keV, the median is 0.3%, and 95 of 126 materials stay below 1%. The largest are Th with 6 ms (6.2%), Pd with 4 ms (6.2%), HfO2 with 15 ms (6.0%), W with 4 ms (5.3%) and Pt with 4 ms (5.2%). Tables with several 100000 Bragg edges cost most.
- **Gases** load in 0.3 ms without resonances, and take 0.1-2.5 ms more with them.

**Runtime** (median of all materials, resonances up to 1 keV, 293 K):

| | without | with |
|---|---|---|
| Cross section below 5 eV (ns) | 9 | 10 |
| Cross section at all energies (ns) | 9 | 9 |
| One scattering below 5 eV (ns) | 209 | 221 |
| Bragg scattering, several terms (ns) | 33 | 118 |

- Timings vary by 10-30% between runs. Below 5 eV, a cross section lookup takes about 1 ns longer.
- Scattering is slower because there are more components to choose from, and because of the plane sampling in compounds.

**Which materials change:**

- 46 of 133 materials have no change at all with resonances up to 10 eV. With resonances up to 1 keV and curves above, all change at high energy, but 38 change by less than 0.001% below 5 eV, and 17 of these not at all.
- 10 compounds need several Bragg terms at 293 K, and 17 at 20 K, where elastic scattering reaches to higher energies.
- Total scattering changes by more than 1% below 5 eV in 30 materials, and by more than 0.1% in 61.

**Precision** against full calculations by NCrystal, with its constants replaced by the values at the energy of each check (`output/material_check.txt`): above 5 eV all are within 0.30%, up to 16 MeV and including absorption. Below 5 eV, 117 of 133 are within 0.01%. The others are compounds with up to 0.07% (LaBr3), since small changes of scattering lengths are not in the sums of Bragg diffraction (section 3). For B4C, this is the constant imaginary part of the scattering length of B. Crystals with extreme elements, where the sums are exact, are within 0.01% below 5 eV and 0.64% above (`output/strong_elements.txt`). Errors are relative to the cross section, but at least to a tenth of that of bound atoms.

**U235 (agreed):** individual resonances only up to 100 eV, and an average above, in steps of 25% in energy. This leaves 217 resonances instead of 1826, which would take 13% of all data and dominate the time for uranium compounds. In natural uranium at 100-200 eV, U235 gives only about 0.25 b of the absorption and U238 about 19 b.

**Options to save more:**

- Calculate the part above about 10 eV only when it is first needed.
- Mark the elements where nothing changes, so that they cost nothing at all.

## 5. Doppler broadening in coherent scattering

For an atom vibrating harmonically, the average amplitude for elastic scattering by an angle theta is known exactly. It is the usual Debye-Waller factor times the resonance shape of that atom, broadened with `k^2*cos(theta)` instead of `k^2`. Consequences:

- Each atom gets its own b(E), broadened with its own effective temperature, inside the structure factor. There is no common effective temperature for coherent scattering.
- The forward direction is the one absorption follows through the optical theorem, so the same curves are used for all.
- For other angles the resonance is seen at a slightly lower energy and less broadened. To first order this is a function of energy times q^2 of the plane.

`scripts/coherent_broadening.py` compares with the exact result, for 18 elements with a Debye model. Largest errors below 5 eV, relative to all scattering of the element (from `output/coherent_broadening.txt`):

| Temperature | Ignoring the angle | Using the average q^2 |
|---|---|---|
| 293 K | Ir 2.8%, Rh 1.8%, Re 1.2%, W 0.4%, others below 0.2% | Ir 1.0%, Re 0.8%, Rh 0.6%, others below 0.25% |
| 20 K | Rh 6.7%, Ir 6.6%, Re 5.7%, W 3.7%, Ta 2.5%, others below 1.6% | Re 3.8%, W 3.0%, Ir 1.8%, Rh 1.6%, Ta 1.2%, others below 0.6% |

- The error sits on the flanks of the resonances (a shift of a few meV at most), and changes sign across them.
- It is an error in the division between elastic and inelastic scattering. The total of the two is given by the broadened scattering curve and is not affected.
- **Proposal:** use the average of q^2 at each energy, which only changes the numbers in the b(E) used for elastic scattering. b remains a common factor in materials with one kind of atom, and nothing is added at runtime. Exact treatment would need extra sums weighted with q^2, which does not seem worth it for powders. The correction is not in the test programs.

**A larger error of the same kind is in the incoherent part.** The atoms are in the same phonon states before and after elastic scattering, so its amplitude is the average <f> of the scattering length over the motion of the atom. All scattering has the average of |f|^2 instead. The difference, `4*pi*(<|f|^2>-|<f>|^2)`, is inelastic. Taking incoherent elastic scattering as all scattering minus the coherent part, times the usual elastic fraction, wrongly includes it. Largest share of all scattering in the wrong place, below 5 eV (`output/elastic_split.txt`):

| Temperature | |
|---|---|
| 293 K | Re 5.5%, Ir 3.9%, W 3.8%, Hf 1.9%, Rh 1.8%, Ta 1.2%, Sm 1.1%, others below 0.6% |
| 20 K | Re 9.1%, W 8.6%, Ir 3.7%, Ta 3.1%, Hf 3.1%, Rh 2.3%, Sm 1.2%, others below 1% |

- Again only the division between elastic and inelastic is wrong, not the total.
- The fix needs the scattering length of each spin state and isotope, which the first data format does not have. The one in section 8 does.
- **Proposal:** incoherent elastic scattering uses `sum of w_i*4*pi*|<b_i>|^2` minus the coherent part, with weights w_i of spin states and isotopes. The difference above, times the table of elastic scattering, is added to the table of inelastic scattering. This costs one more curve when loading, and nothing at runtime.
- **The test programs do this.** The share moved from elastic to inelastic scattering is as predicted: up to 5.5% in Re, 3.7% in Ir and 1.6% in Rh at 293 K, and 9.2%, 3.6% and 2.0% at 20 K. It is 2.1% (293 K) and 4.7% (20 K) for W in the standard library, less than in the table, since the atoms there vibrate more than in the Debye model.

## 6. Upper end of the resonances

What can be used beyond the end of the individual resonances is compared in `output/above_limit.txt`. Factor between the average of ENDF from the limit to 2 keV, and what is used there (median and 90% of the elements):

| Limit | Absorption: average of last part | Absorption: 1/v from 2200 m/s | Scattering: average of last part | Scattering: value at 2200 m/s |
|---|---|---|---|---|
| 25 eV | 2.5 / 94 | 14 / 130 | 1.4 / 5.4 | 1.7 / 4.5 |
| 100 eV | 1.8 / 22 | 12 / 128 | 1.4 / 3.6 | 1.7 / 4.6 |
| 1 keV | 1.3 / 8.4 | 10 / 77 | 1.1 / 2.9 | 1.6 / 4.8 |

- The curves fade over from the resonances to their own average between 0.7 times the limit and the limit, with a smooth function, so there is no step or kink.
- b and all scattering are faded, and the incoherent part follows. Then it cannot become negative, and all curves stay consistent.
- Ending in the background without the resonances is wrong: the resonances contribute most of the average.
- A limit of 5 eV is impractical, since strong resonances of e.g. W (4.2 eV) and Au (4.9 eV) are right there.

**Agreed:** individual resonances up to 1 keV. Compared with 100 eV, this is about 140 kB more data in the format of section 8, and longer loading for a few materials (section 4). The runtime is the same.

**Above 1 keV,** the average of the last part of the resonances is a poor choice, since a single resonance can decide its value. For Cu, the one at 579 eV makes absorption at 1-2 keV 30 times too large. ENDF is known above 1 keV as well, so a few numbers can be deduced from it there. `scripts/high_energy.py` fits smooth curves with a few points up to 16 MeV. They start at 707 eV, to be well defined where they take over.

- **What is fitted:** the average cross section in windows of energy, evenly in log(E), so each resonance counts with its area. The curve is averaged over the same windows. Windows are a factor of 2 wide, and also a factor of 1.19 to get the shape right.
- **Curves:** cubic splines in a log-log plot. A small penalty on bends, larger where resonances are dense, keeps them smooth.
- **Points:** placed individually for each curve, where they help most. A curve gets another point only if that improves the fit enough, so the number of points varies.

Factor by which averages over a factor of 2 in energy are wrong for natural elements: average, and median / 90% in two ranges (`output/high_energy.txt`):

| | Size | Absorption | 1-10 keV | 1-16 MeV | Scattering | 1-10 keV | 1-16 MeV |
|---|---|---|---|---|---|---|---|
| Value at 2200 m/s (1/v for absorption) | | 18 | 11 / 91 | 26 / 1600 | 1.9 | 1.6 / 4.1 | 2.4 / 6.1 |
| Average of 0.5-1 keV (1/v for absorption) | | 3.9 | 1.4 / 6.3 | 4.6 / 720 | 2.2 | 1.2 / 3.1 | 4.0 / 10 |
| 5 points for all | 14 kB | 1.29 | 1.10 / 2.3 | 1.22 / 1.9 | 1.12 | 1.04 / 1.5 | 1.07 / 1.2 |
| 10 points for all | 30 kB | 1.11 | 1.04 / 1.6 | 1.02 / 1.1 | 1.04 | 1.02 / 1.2 | 1.01 / 1.0 |
| 20 points for all | 58 kB | 1.06 | 1.02 / 1.3 | 1.00 / 1.0 | 1.02 | 1.01 / 1.1 | 1.00 / 1.0 |
| 50 points for all | 147 kB | 1.05 | 1.01 / 1.3 | 1.00 / 1.0 | 1.02 | 1.01 / 1.1 | 1.00 / 1.0 |
| Flexible, 11 on average | 33 kB | 1.06 | 1.02 / 1.3 | 1.01 / 1.0 | 1.04 | 1.02 / 1.1 | 1.02 / 1.1 |
| Flexible, 15 on average | 45 kB | 1.06 | 1.02 / 1.3 | 1.01 / 1.0 | 1.03 | 1.02 / 1.1 | 1.01 / 1.0 |

- **Size** is for both curves of all nuclides, with 4 bytes per value and 1 per position. In the final data, positions take 4 bytes as well, which gives 55 kB. Loading time hardly depends on the number of points.
- More than about 15 points per curve bring next to nothing. The remaining errors come from single resonances, which smooth curves average out.
- With 11 points on average, smooth curves (e.g. absorption of Au197 and Ta181) need 7 or 8, while Na23, Al27 and Fe56 get about 20. The largest number is 26.
- b is not needed above 1 keV, since hardly any scattering is elastic there. It only has to be consistent with all scattering.
- Scattering which excites the nucleus and (n,2n) reactions are not included, although they matter in the MeV range: at 2 MeV, the scattering described for U238 is 3.6 b, but its total cross section is about 7 b.

**Agreed:** the flexible number of points, about 11 on average. The test programs use them:

- The curves replace the resonances gradually between 707 eV and 1 keV. There are no steps in values or slopes there (`output/upper_end.txt`).
- They are changed like the resonances to agree with NCrystal at 2200 m/s: absorption by the factor which the change of the 1/v part gives at 1 keV, scattering by what the constant added to the scattering length does there (at least 0.5).
- For 72 of 87 elements, both factors are within 10% of 1 at 1 keV. The largest are Sc 1.70, Ar 0.70, P 0.76, Pm 1.25, K 0.82 and Sr 1.19 for scattering, and Be 0.89 and S 0.90 for absorption. Some isotopes need far more: e.g. Ti49 10.8, Gd152 5.0, Fe58 4.1 and Sm147 3.4 for scattering, and Sr88 12 and Os184 0.13 for absorption (`output/high_energy_factors.txt`).
- **Agreed:** the factors change gradually to 1 between 1 and 100 keV, with a smooth function of log(E). They come from the scattering length and absorption of slow neutrons, which have no meaning in the MeV range. ENDF is used as it is there.
- **Why 100 keV:** much later is wrong, since a constant scattering length no longer describes the scattering. For a hard sphere with the size of a nucleus, the s-wave part is 4-10% below that of slow neutrons at 100 keV, and 36-69% at 1 MeV. Much earlier is wrong as well: with the same change of the scattering lengths at all energies, most elements need about the same factor at 10 keV as at 1 keV, e.g. He 1.12 at both, and P 0.76 and 0.79. Sc is the main exception (1.70 and 1.05). The exact value is a choice.
- Scattering is split into its coherent and incoherent part, and b, as in an average around 750 eV with a weight falling to half at 500 eV and 1 keV (a Lorentzian). This average costs no more than one energy: all resonances are made wider by 250 eV.
- Every element varies at these energies, so no material is completely unchanged. This costs a fraction of a ms when loading, and nothing below 707 eV.
- Right above 1 keV, a smooth curve cannot follow single strong resonances. Averaged over 1-1.4 keV, absorption of Fe is 6 times too low, since its resonance at 1.15 keV is spread out, and that of Zr 24 times too high, between two resonances. The median error there is 6%.

## 7. Alternatives considered

| Idea | Verdict |
|---|---|
| Refit of the final table with a general method | Needs many samples per Bragg edge, and no guarantee between them. The products need neither. |
| Degree 6 in the table | Exact products, but larger tables for all materials, including those without resonances. |
| Two lookups at runtime (table and factor) | Exact, but one extra lookup per element, and no common table for the material. |
| Extra process with only the change of the cross section | Fails where the change is negative. |
| Common free-atom tables per element at high energy | Would save loading time where many materials share an element. Not needed at the measured times. |
| Table for high energy built only when first used | Not needed either, and complicates thread safety. |
| One complex b per spin state as data format, all else calculated from it | Works for scattering, but not for absorption, which is the small difference of large numbers. ENDF also has absorption that is not in the resonances. With absorption stored separately it works well (section 8). |
| Constant b in Bragg diffraction beyond the limit, the change added to incoherent scattering | Must be negative between resonances (section 3). |

## 8. Another data format

Agreed. The first format had, for each s-wave resonance, energy, width and two numbers for each of absorption, scattering and b: 8 numbers. The other one stores one complex scattering length per spin state J of the nucleus (at most two, I-1/2 and I+1/2) and absorption:

    b_J(E) = background + sum over resonances of r/(p-E),   p = E0-i*width/2

- **6 numbers instead of 8** for each s-wave resonance: p, r and two for absorption, plus which J it belongs to.
- b is the average of b_J. All scattering is 4 pi times the average of |b_J|^2, plus a small smooth part.
- **Doppler broadening** (see below) needs no other numbers. The product of two resonances is again a sum of resonances, so |b_J|^2 is a sum of the same terms as b_J with other coefficients, which do not depend on temperature.
- **Consistent by construction:** scattering can never be less than its coherent part, for each isotope and at any temperature.
- **Elastic and inelastic parts** can be separated correctly (section 5).
- r and p are exact, from integrals around each resonance in the complex plane. Only the background is a fit.

**Doppler broadening.** The average over the thermal motion is that of a free gas with the effective temperature of the atom, as in NJOY and most other codes. With v = sqrt(E), s = sqrt(p) and a = kT/A, a resonance 1/(p-E) is a sum of 1/(s-v) and 1/(s+v). Their averages follow from `G(v) = i*sqrt(pi/a)*w((v-s)/sqrt(a))`, with the Faddeeva function w:

- absorption times sqrt(E): `(G(v)-G(-v))/(2*v)`
- scattering: `(s*(G(v)+G(-v))/2-1)/(E+a/2)`, relative to the average for a constant cross section. The latter increases at low energy, but this is part of thermal scattering, which NCrystal has already.
- The smooth background is not averaged, but evaluated at E+a for absorption, and at E+2a for scattering (the square of the average relative speed). Where it multiplies a resonance, its slope is included.

A Gaussian distribution of the energy is simpler, but ignores that a neutron collides more often with atoms which move towards it. On the flanks of strong resonances this is wrong by up to 0.9% at 293.15 K and 3.2% at 1200 K. With the formulas above, absorption and scattering agree with NJOY within 0.007% around 14 strong resonances at 20 and 293.15 K, except scattering of U238 (0.015%), and within 0.03% at 1200 K (`output/check_broadening.txt`). NJOY has a tolerance of 0.003% itself.

b has the average for scattering, so that incoherent scattering cannot become negative. The optical theorem would ask for the one for absorption, since a coherent wave does not count collisions. The difference is at most 0.5% at 293.15 K and 2% at 1200 K for Sm149, and less for others. This is much less than the dependence on the scattering angle (section 5).

**Precision.** The limits are 0.01% below 5 eV, 0.1% from 5 to 20 eV and 1% above, for everything together. Half of each is for the data, and the other half for the cubics between energies.

`scripts/export_amplitudes.py` writes all 292 nuclides in this format and compares them with the numerically broadened ENDF curves at 1, 20, 293.15 and 1200 K (`output/amplitude_curves.txt`):

| Median / 90% of the nuclides / number above the limit | Limit | absorption | scattering | b |
|---|---|---|---|---|
| Below 5 eV | 0.01% | 0.001% / 0.003% / 4 | 0.001% / 0.006% / 19 | 0.001% / 0.004% / 7 |
| 5-20 eV | 0.1% | 0.003% / 0.015% / 4 | 0.005% / 0.015% / 3 | 0.003% / 0.009% / 0 |
| 20 eV - 1 keV | 1% | 0.10% / 0.43% / 9 | 0.10% / 0.31% / 4 | 0.06% / 0.11% / 0 |

- The 25% on each side of the energy where the individual resonances of a nuclide end are left out (see below).
- Errors above half of a limit are given more weight, and the fit is repeated.
- At high temperature, the background changes a little within the width of the broadening. Treating it as constant gives errors of up to 5% in the deep minima next to strong resonances. Treating it as linear adds one simple term to |b_J|^2 and removes this.
- **Smooth part:** a cubic spline of sqrt(E) through as few points as the target allows, and with 4 byte numbers. Half of the curves need at most four points, and none more than 30. All 292 nuclides together need 64 kB.
- **Where the individual resonances of a nuclide end** and averages start, ENDF has a step, even in the middle of a peak. It is made smooth: the averages fade in from 10% below the step to 10% above it, and the tails of the last resonances fade out within 25%.
- **The last resonances:** a fit would use them to describe the step, with up to twice the right strength. So the absorption of s-wave resonances within 10% of the step is calculated from the ENDF parameters. For fissile nuclides it follows from the scattering lengths and the optical theorem, since their levels also interfere in absorption.
- Levels below zero energy are kept like resonances. Those just below (Eu151 and Pa231) are not smooth. The others are, so a fit cannot tell their absorption from the background, and it is calculated from the ENDF parameters instead.

**Only resonances change anything below 20 eV (agreed).** ENDF adds two parts: a list of resonances with a nuclear radius, and tables of cross sections for what these do not describe. The tables are replaced by constant scattering and 1/v absorption below 20 eV, continuing from their values there (`flat_tables` in `scripts/collect.py`).

- **Why:** the neutron wavelength is much longer than a nucleus, so only a resonance nearby can change b and absorption times sqrt(E) at low energy. The tables of some elements change without one. Largest changes from replacing them, at equal values at 2200 m/s (`output/low_energy_tables.txt`):

  | | Element | Below 0.1 eV | Below 5 eV | In barn | Nuclides |
  |---|---|---|---|---|---|
  | Scattering | Sr | -8.38% | 9.02% | 0.61 | 88 |
  | Scattering | Na | -3.62% | 4.90% | 0.17 | 23 |
  | Scattering | Li | 0.00% | -1.79% | -0.023 | 7 |
  | Absorption | S | -1.45% | -16.56% | -0.0074 | 32, 33 |
  | Absorption | P | 1.91% | 2.74% | 0.00032 | 31 |
  | Absorption | Cr | -1.62% | -2.53% | -0.006 | 50, 52, 53 |
  | Absorption | O | -0.11% | -2.17% | -4.1e-07 | 16 |
  | Absorption | Be | -0.52% | -2.01% | -1.2e-05 | 9 |
  | Absorption | Mn | 0.00% | -0.93% | -0.009 | 55 |
  | Absorption | Ar | -0.79% | -0.79% | -0.015 | 36 |
  | Absorption | Hg | -0.01% | -0.73% | -0.02 | 204 |
  | Absorption | Na | -0.10% | -0.54% | -0.00021 | 23 |

- **What is known about the origin:** Sr88 has an additional term in its R-matrix, only in ENDF/B-VIII.1, which goes to infinity like log(E) at zero energy. Its scattering length falls from 8.3 fm at 0.1 meV to 7.5 fm at 5 eV, although the lowest resonance is at 13.8 keV. Cr50 and Cr53 have one point per decade with straight lines between them, where ENDF/B-VIII.0 has zero. S32, S33 and Hg204 have constant cross sections instead of 1/v. Nothing is claimed for the others.
- **Measurements support this:** Koester et al. measured the total cross sections of Na and Sr at 1.26 and 5.19 eV. For Na, constant scattering agrees within the uncertainty of 1%, while ENDF is 4-5% too low. For Sr, ENDF is 8-13% too low, and constant scattering 2-5% (`output/compare_measured.txt`).
- **Limit:** 5 eV instead of 20 eV gives practically the same results below 5 eV.
- **Exception:** the additional term of Sr88 is left out, although it belongs to the first part.
- **He3, Li6 and B10 keep their tables.** They have no resonances at low energy, but absorb so strongly that absorption really falls slightly below 1/v, by `2*k*|Im(b)|*(A/(A+1))^2` for each spin state (the next order of the same formula). At 5 eV, this gives 0.30% for He3 if all is in one spin state, and ENDF has 0.34%. For B10 ENDF has 0.11% and for Li6 0.04%.
- **What is lost:** absorption of O is 2% above 1/v at 5 eV in ENDF, which can be real, but it is only 4e-7 b there.
- **Side effect for S and P:** their tables at 20 eV are well above 1/v. To agree with NCrystal at 2200 m/s, a 1/v part is subtracted at all energies. Compared with ENDF, this lowers absorption by 28% (S) and 40% (P) at 20 eV, and by 12% and 8% at 700 eV. It is never more than 0.008 b.
- The precision is judged by comparing with ENDF after this replacement.

**All errors together.** `scripts/check_ncrystal.py` compares the finished curves of NCrystal with ENDF, for 292 isotopes (`output/check_ncrystal.txt`). At 1, 20 and 293.15 K:

| Median / 90% of the isotopes / number above the limit | Below 5 eV | 5-20 eV | 20-500 eV |
|---|---|---|---|
| Limit | 0.01% | 0.1% | 1% |
| Absorption | 0.003% / 0.004% / 4 | 0.020% / 0.034% / 3 | 0.30% / 0.44% / 6 |
| All scattering | 0.003% / 0.005% / 6 | 0.017% / 0.046% / 1 | 0.40% / 0.51% / 4 |
| Incoherent scattering | 0.002% / 0.004% / 6 | 0.004% / 0.027% / 0 | 0.26% / 0.32% / 2 |
| Re(b) | 0.001% / 0.002% / 2 | 0.008% / 0.015% / 0 | 0.13% / 0.16% / 0 |
| Im(b) | 0.001% / 0.001% / 0 | 0.003% / 0.013% / 0 | 0.13% / 0.19% / 1 |

- In total, 23 isotopes are above a limit somewhere. The largest error of each, in percent:
  - Below 5 eV: Ir191 0.035, Hf178 0.033, Dy161 0.029, U234 0.024, Hg201 0.018, Gd157 and Er167 0.014, Ra226 and Nd145 0.012, Pd108 0.011, S33 and Eu151 0.010.
  - 5-20 eV: S33 0.22, Os184 0.18, Hg204 0.12.
  - 20-500 eV: Zn64 4.4, Zr96 2.2, Nd143 1.9, Ru96 1.9, Te120 1.6, S33 1.5, Hf177 1.4, Lu176 1.2, Xe124 1.1, Gd152 1.0.
- Reasons: Zn64 and Nd143 have steps in their absorption. U234 and Hf178 are in deep minima of their scattering, where 0.0001 b is already 0.06% for U234.
- At 1200 K, more isotopes are slightly above 0.01% below 5 eV: 18 in all scattering, of which Hf178 (0.11%), U234 (0.06%), Ir191 (0.04%) and Eu151 (0.04%) are the largest.
- Energies around the end of the individual resonances are left out, and those above 500 eV, where the curves start to change into averages.

**In the C++ test programs:**

- Tables of 87 elements agree with a separate direct sum over all resonances (`output/check_prototype.txt`): below 5 eV, from 5 to 20 eV and above, the largest errors are 0.010%, 0.010% and 0.12% for total scattering, and 0.004%, 0.022% and 0.5% for absorption. A direct sum in C++ without tables agrees within 0.1% at all energies up to 1 keV.
- The coefficients for products of resonances are calculated from the others when loading. Their number of terms is the square of the number of resonances per spin state: at most about 50000 (Re185).
- **Size:** 327 kB in the binary library (4 bytes per number), for 292 nuclides: 201 kB for 8367 resonances, 64 kB for the smooth part, 55 kB for the curves above 1 keV, and the rest for masses, weights and counts. The C++ code is 1.0 MB, in 16 files with up to 8 elements and 89 kB each.

**Incoherent scattering at 2200 m/s (agreed).** This format also allows a better rule for incoherent scattering. Add constants to the b_J of all spin states and isotopes: `b_i + x*(Re(b_i)-Re(b))` with the values at 2200 m/s. This leaves b(E) as it is, cannot give anything negative, and a single number x per element gives the right incoherent cross section. Compared for the strong resonances (more than three times the scattering at 2200 m/s) of 58 elements, `output/adjust_incoherent.txt`:

| Rule | Median change of all scattering at strong resonances | Largest | Elements with more than 10% |
|---|---|---|---|
| Factor when it has to decrease (first rule) | 4.3% | 92% (Ir at 51 eV, 773 -> 64 b) | 21 |
| Factor only below the value at 2200 m/s, limited change above | 1.7% | 11% | 1 |
| Constants added to b_J | 1.4% | 37% (Pm), 18% (Eu) | 2 |
| None, only Re(b) is shifted | 1.0% | 18% (Pm), 10% (Ra) | 1 |

- The second rule works with the first data format too.
- The test programs use the third rule. The second is only used to remove what is too much where there is no spread (at most 0.05 b, for He, C, F, Ir and Pb).
- Most of what is left is from the shift of Re(b), which is part of all rules and agreed.
- Pm147 is special: its published incoherent cross section is 1.3 b, but ENDF gives 12.4 b.
- Constants are not enough for nine elements, where a constant cross section is added as well. For H (80 b), Na (1.62 b), Be and P (below 0.01 b), ENDF has no difference between the spin states. For Li (0.90 b), N and Tc (0.4 b), B and Rh (at most 0.06 b), it is too small.

**Absorption at 2200 m/s (agreed).** For 80 of 87 elements, NCrystal and ENDF agree within 10%. The others are P, O, S, Ru, Ce, Be and Os (10.3%). For P, S and Be this is only because the tables of ENDF are replaced below 20 eV. ENDF also tells what the absorption there comes from (`output/adjust_absorption.txt`), e.g.:

| | NCrystal/ENDF | Absorption at 2200 m/s comes from |
|---|---|---|
| Cd | 1.03 | the resonance at 0.18 eV |
| Te | 1.06 | 83% from the resonance at 2.3 eV |
| Dy | 1.05 | 79% from a level at -1.9 eV |
| Ru | 0.80 | many levels, the largest about 20% each |
| P | 0.60 | no level, 1/v |

Levels below zero energy cannot be measured directly, only their tail. They are chosen in the evaluations to give the right absorption at low energy.

The rule: with the contributions c_k at 2200 m/s, from each level and from the rest which varies like 1/v, and the mismatch d, multiply each contribution by `1+d*c_k/sum(c_j^2)` at all energies.

- It is the smallest change (least squares) if all c_k are equally uncertain relative to their size. That is the only assumption, and there is no free parameter.
- c_k falls with the energy of the resonance roughly as 1/E^2, so low resonances change more than high ones.
- Elements with only a 1/v part, such as Li, B and He, need no special treatment.
- Only the strengths change, once when loading, so it costs nothing afterwards.
- If a contribution got negative, it would be set to zero and the rest shared between the others. This never happens, not even for single isotopes.
- The rest is what remains without the levels up to 1 keV. It includes the interference between them.

Largest change of absorption at the strong resonances (above three times the value of absorption times sqrt(E) at 2200 m/s) of 64 elements:

| Rule | Median | Largest | Elements with more than 5% |
|---|---|---|---|
| A factor at all energies | 1.1% | 20% (Ru) | 8 |
| Factor only below the value at 2200 m/s, limited change above | 0.6% | 11% (Ru) | 3 |
| Shared between the contributions | 0.4% | 30% (Ru) | 6 |

- Changes above 5% are intended where the resonance itself provides much of the absorption at 2200 m/s: Te, Xe, Tm, Sr and Ga.
- Ru is the weak spot. The mismatch is large and no single level is responsible, so the resonances at 10-16 eV get almost 30% lower. This can be a sign that the value of NCrystal (2.56 b, against 3.21 b in ENDF) is too low.

## 9. Independent review

A second look at the whole approach was made independently, and its findings were checked. Confirmed as right: the amplitude and angle dependence in section 5, that all scattering does not depend on them, the optical theorem, the number of sums, the error bound of products, and the costs.

| Finding | Checked | What to do |
|---|---|---|
| Decreasing incoherent scattering by a factor removes strong resonances | yes, section 8 | another rule, in the test programs |
| Resonance scattering wrongly counted as elastic | yes, section 5 | fixed in the test programs with the format in section 8 |
| Interpolated curves can get slightly negative (e.g. incoherent scattering of 33 elements) | fixed in the test programs | limit the slopes, which costs nothing |
| Absorption of some isotopes at 2200 m/s does not come from their resonances (factor 0.04 for Mo94, 14 for Sr88), so a factor is wrong at the resonances | by the values at 2200 m/s | shared between the contributions (section 8), in the test programs |
| Partially occupied sites add incoherent scattering in proportion to the coherent cross section, which must then follow b(E) | in the code | include in the factor |
| Alloys and enriched mixtures: the agreement at 2200 m/s must be made for each component before mixing | reasoning only | as described |
| Single crystals: planes are grouped by d-spacing and squared structure factor, but planes where these are equal at one energy can differ at another | in the code | group by all parts of the squared structure factor |
| Elements with a constant but large imaginary part (B10, Li6, He3) got own Bragg sums for no reason | fixed in the test programs | only variation counts |
| Too many compounds got several Bragg sums | fixed in the test programs, section 3 | weight with the elastic part |
| Absorption of a resonance is changed, but not the matching part of Re(b): inconsistent by the size of the change (3.1% for Cd, 4.5% for Sm) | by the values at 2200 m/s | accept, or correct the values at 2200 m/s |

## 10. Other pitfalls

- **Weak planes.** NCrystal leaves out planes with a small |F|^2, judged by their share of the sum over all planes. With energy dependent b, this must be decided for the largest value over the relevant energies, and the same planes must be used in all sums. Separately from resonances: with this rule the first plane (111) of the EuO test structure disappears at 20 K, although it is the only one between 5.1 and 5.9 Aa and gives 1% of all scattering at 3.3 Aa. The same happens to the plane (200) of ThO2 at 20 K, 0.9% of all scattering at 4.5 Aa.
- **Judging errors.** The smooth part of a curve can be much larger than the curve itself, when resonances cancel most of it (absorption of Kr at 260 eV). Tolerances must be relative to the complete curve.
- **Isotopic composition.** Li in nature has 1.9-7.8% Li6. The middle of this range (4.85%) would give 45.5 b absorption. The representative composition of IUPAC has 7.59%, which gives 71.4 b and agrees with published values of natural Li.
- **Sharing.** The curves depend on the element and its effective temperature only, so they can be shared between materials.
- **Small-angle scattering** depends on the contrast in scattering length density, which follows b(E) as well. A common factor per process would do, as for one kind of atom.
- **Extinction** depends on the strength of each plane, so |F|^2 is needed at the energy of the neutron. The terms of section 3 provide it if they are kept for each plane, and beyond the limit the common factor can be applied to |F|^2 of each plane. Planes with the same d-spacing but different terms must not be merged.
- **Places in NCrystal that use b or the constant cross sections:** the list of planes (`NCFillHKL.cc`), the standard scattering and absorption factories, incoherent elastic scattering, small-angle scattering, free gas, and functions which only report values (dump, queries, C interface). The latter can keep reporting the values at 2200 m/s.
