# Sn_sg141

## Summary

- **Cell in Aa**: a=5.83146, c=3.18129 Aa (Straumanis 1949, 25C, COD
  9012005) instead of 5.8197, 3.17488. The old values are the same
  measurement in kX units (factor 1.00202), from COD 9008570 (Wyckoff
  1963). Density from 7.331 to 7.287 g/cm3, Bragg edges 0.2% longer in
  wavelength (first edge (200) from 5.820 to 5.832 Aa).
- **New VDOS curve**: phonopy from the force constants of the Materials
  Project (mp-84). The old curve (theory of Brovman and Kagan 1966,
  digitised from a figure) is too soft: from the measured entropy at
  298.15K, its phonon energies are 8% too low, the new curve's 4% too high.
  msd at 293K from 0.0260 to 0.0199 Aa^2 (from the entropy: about 0.022).
- **uij added** (shape from the same phonopy calculation): U33/U11=1.13,
  in line with the measured anisotropy of the Mossbauer effect.
- Header: phase range (beta-Sn is stable from 286 to 505K, metastable
  below), the reference of the cell, full references.
- Total cross sections from EXFOR checked, a validation plot definition
  added. Measurements of cold neutrons are 12-18% below the model, which
  points to the absorption cross section (see Validation).

Decisions for the maintainer: the new VDOS curve and uij (Dynamics), and
the cold neutron data (Open issues).

## Review of the existing file

The old file cites AMCSD 0011248 and Wyckoff, Crystal Structures vol. 1
(1963) via COD 9008570, with a=5.8197 and c=3.17488. These are the values
of M. E. Straumanis, J. Appl. Phys. 20, 726 (1949) in kX units:
5.83146/1.00202=5.81970 and 3.18129/1.00202=3.17488. COD 9012005 (the same
paper) states this in its changelog (2018: cell converted from kX, c and
space group fixed). All other measurements agree with the converted cell:

| Source | T | a [Aa] | c [Aa] | c/a |
| --- | --- | --- | --- | --- |
| COD 9008570 (Wyckoff 1963, old file) | | 5.8197 | 3.17488 | 0.5455 |
| COD 9012005 (Straumanis 1949, new file) | 25C | 5.83146 | 3.18129 | 0.5455 |
| COD 1534488 (Lee and Raynor 1954) | | 5.8317 | 3.1813 | 0.5455 |
| COD 7040217 (Allison et al. 2016, neutron powder) | 298K | 5.8323(6) | 3.1823(6) | 0.5456 |
| COD 7222460 (Oehl et al. 2015) | | 5.8393(7) | 3.1876(4) | 0.5459 |
| mp-84 (Materials Project, structure) | | 5.880 | 3.199 | 0.5440 |
| mp-84 (phonon calculation) | | 5.837 | 3.155 | 0.5406 |

The old header names neither a temperature nor a phase range. White tin is
the stable form from 286K (13C, below which grey tin, alpha-Sn, is stable)
up to the melting point 505K. The transformation is so slow that beta-Sn
is usually found at lower temperatures as well, so the file is still used
there. The header of the new file says so. The old VDOS paragraph names only three of
the six authors of Barla et al. (2000), and the curve is not their
measurement but the theory curve shown with it (Brovman and Kagan 1966).

## Sources

- COD 9012005, 9008570, 1534488, 7040217, 7222460 (CC0), mp-84 structure,
  phonon DOS and force constants (CC BY 4.0, Materials Project, method
  pheasy). phonondb has no entry for Sn.
- CODATA key values (Cox, Wagman and Medvedev 1989): S(298.15K)=51.18(8)
  J/(K mol) for white tin. No NIST-JANAF table exists for Sn.
- Electronic heat capacity coefficient 1.80 mJ/(K^2 mol): C. A. Bryant and
  P. H. Keesom, Phys. Rev. 123, 491 (1961),
  https://doi.org/10.1103/PhysRev.123.491 (abstract).
- Mossbauer anisotropy f(001)/f(100)=0.65(2) at zero pressure: A. A.
  Opalenko and A. A. Kornilova, Phys. Status Solidi B 150, 25 (1988),
  https://doi.org/10.1002/pssb.2221500104 (abstract).
- Debye temperature 161K of large-grained beta-Sn (X-ray, 77 and 293K):
  L. B. Hong, C. C. Ahn and B. Fultz, J. Mater. Res. 10, 2408 (1995),
  https://doi.org/10.1557/JMR.1995.2408 (abstract).
- EXFOR total cross sections (`scripts/fetch.py`): 30592002 (Mayer et al.
  1981, 20C), 11355003 and 11355004 (Palevsky 1954, 298 and 478K),
  11795003 (Havens et al. 1948), 41323007 (Zhitarev et al. 1981, 22C),
  22451016 (Knopf et al. 1997). Searched in the EXFOR JSON: targets
  `50-SN-(0|NAT)?(` below 1 eV (9 subentries), all `50-SN-` targets
  without process filter (182) and `TIN|SN` in any field (411). The
  others are isotopes, capture or resonance data.

## Structure

COD 9012005: Sn on 4a of I4_1/amd, origin choice 1 (`141:1`), as in the
old file. The Bragg cross sections are those of the other measurements,
and the old file is off by the kX factor:

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS): site symmetry -4m2 allows U11=U22 and U33. From phonopy at 293K
(conventional cell of the calculation, mesh with 120 Aa length,
`scripts/phonons.py`): U11=0.01850, U33=0.02084 (U33/U11=1.126). The ratio
converges slowly with the mesh (1.20 at length 40, 1.16 at 80, 1.13 at
120). No measured uij were found: the neutron refinement of COD 7040217
has Uiso=0 (not refined). The Mossbauer anisotropy f(001)/f(100)=0.65
(Opalenko and Kornilova 1988, 23.88 keV) gives U33-U11=0.0029 Aa^2, the
phonons 0.0023. The effect of the uij on Bragg scattering is small:

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal with an independent sum over the 4 atoms of the cell: they agree
to 3e-15 (relative).

## Dynamics

The old curve (digitised by T. Kittelmann from Fig. 4 of Barla et al.,
Phys. Rev. B 61, R14881 (2000)) is the theory of Brovman and Kagan (1966),
not the measured DOS of that paper. The new curve is the DOS of phonopy
with the force constants of mp-84 (no imaginary modes). It agrees with the
DOS tabulated by the Materials Project (mean energies 10.64 and 10.63
meV):

![VDOS](results/plots/vdos.svg)

Entropy check (`ncdataprep.compare`, harmonic, at 298.15K, measured S
minus the electronic part 1.80e-3*T):

| | S harmonic [J/(K mol)] | measured | energies from S | msd 298K | scaled to S |
| --- | --- | --- | --- | --- | --- |
| old curve | 52.59 | 50.64 | +7.8% | 0.0265 | 0.0226 Aa^2 |
| new curve | 49.77 | 50.64 | -3.5% | 0.0203 | 0.0217 Aa^2 |

(Debye temperature from the entropy: 149K.) Anharmonicity is large in tin
(the phonons soften with temperature), so a harmonic curve from 0K DFT is
expected to be somewhat stiff at room temperature. The new curve is the
closer one, and it can be checked against a published calculation, unlike
the digitised theory curve. The msd of Hong et al. (Debye 161K: 0.0140
Aa^2 at 293K) is lower than both, but comes from an X-ray Debye-Waller
analysis of a different kind:

![msd](results/plots/msd.svg)

VDOS per axis (a-b plane and c axis, from the eigenvalues of the phonopy
displacements, for a future format):

![VDOS per axis](results/plots/vdos_axes.svg)

The file `output/Sn_sg141.ncmat` has the new cell with the old VDOS curve,
for comparison.

## Validation

Total cross sections (per atom). The data/model ratios with the new file
(old file in brackets where different):

| Data | below Bragg cut-off (2.4 meV) | 2.4-100 meV | 0.1-1 eV | 1-20 eV |
| --- | --- | --- | --- | --- |
| Mayer et al. 1981, 20C | 1.11 (1.08) | 1.00 | 1.02 | 1.02 |
| Palevsky 1954, 298K | 0.82 (0.81) | 0.41 | | |
| Palevsky 1954, 478K | 0.87 (0.85) | | | |
| Zhitarev et al. 1981, 22C | 0.82 | | | |
| Knopf et al. 1997 | 0.88 (0.87) | | | |
| Havens et al. 1948 | | 0.79 | 1.00 | 0.99 |

Mayer et al. agree with the model above the cut-off. Palevsky and Havens
lie between the curves with and without Bragg scattering, as expected for
samples of large crystals. Below the cut-off three independent data sets
are 12-18% below the model. At 0.5 meV the model has 4.97 barn, of which
4.45 is absorption (0.626 barn at 2200 m/s, NCrystal's value): Zhitarev
et al. measure 4.3 barn there, less than the absorption alone. The new
dynamics changes the result by only 1%, so the cause is the absorption
cross section (the data suggest about 0.55 barn) or the samples:

![EXFOR](results/plots/xs_exfor.svg)

Old and new file at 77, 293.15 and 450K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the validation plot
definition (cfg "" and "bragg=0", the six EXFOR sets). It replaces the one
in the datalib checkout (which has five of them, without Zhitarev et al.).

## Open issues

- Maintainer: new VDOS curve and uij from the Materials Project, or keep
  the digitised theory curve (and add no uij)? Both are 4-8% off the
  entropy, in opposite directions. A measured DOS (Barla et al. 2000) or
  a temperature dependent calculation would be better (not
  asked for).
- The cold neutron data are 12-18% below the model (absorption). Worth
  checking the absorption cross section of Sn in NCrystal's element data
  (0.626 barn) against nuclear data evaluations.
- Hong et al. give a Debye temperature (161K) that implies a msd 30% lower
  than the curves, but the paper itself could not be read.
- COD 9008570, 9017494 and 1540069 have wrong cells or space groups, COD
  9012005 a wrong density (see UPSTREAM_ERRORS.md).

## References

- M. E. Straumanis, J. Appl. Phys. 20, 726 (1949),
  https://doi.org/10.1063/1.1698520
- A. Barla, R. Rueffer, A. I. Chumakov, J. Metge, J. Plessel, M. M.
  Abd-Elmeguid, Phys. Rev. B 61, R14881 (2000),
  https://doi.org/10.1103/PhysRevB.61.R14881
- E. G. Brovman and Yu. Kagan, Sov. Phys. Solid State 8, 1120 (1966).
- J. D. Cox, D. D. Wagman and V. A. Medvedev, CODATA Key Values for
  Thermodynamics, Hemisphere, New York (1989).
- Materials Project, mp-84, https://next-gen.materialsproject.org/materials/mp-84
