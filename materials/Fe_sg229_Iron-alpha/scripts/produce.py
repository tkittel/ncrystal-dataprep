#!/usr/bin/env python3


################################################################################
##                                                                            ##
##  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   ##
##                                                                            ##
##  Copyright 2015-2026 NCrystal developers                                   ##
##                                                                            ##
##  Licensed under the Apache License, Version 2.0 (the "License");           ##
##  you may not use this file except in compliance with the License.          ##
##  You may obtain a copy of the License at                                   ##
##                                                                            ##
##      http://www.apache.org/licenses/LICENSE-2.0                            ##
##                                                                            ##
##  Unless required by applicable law or agreed to in writing, software       ##
##  distributed under the License is distributed on an "AS IS" BASIS,         ##
##  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  ##
##  See the License for the specific language governing permissions and       ##
##  limitations under the License.                                            ##
##                                                                            ##
################################################################################


# Writes results/Fe_sg229_Iron-alpha.ncmat: the data file of NCrystal 4.4.6
# with its header rewritten (lattice parameter of Seki and Nagata 2005 at
# 300K, VDOS digitised from Minkiewicz et al. 1967, its heat capacity above
# the measured one at 40 to 100K), and the comment on the lattice parameter
# in its data lines corrected (four decimals, not five).

from ncdataprep import matutils

fn = 'Fe_sg229_Iron-alpha.ncmat'

header = """
Alpha iron (alpha-Fe, ferrite, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 1184K, and again as
delta-iron from 1665 to 1809K [1]. It is ferromagnetic below its Curie point
at 1042K [1]. NCrystal does not model magnetic scattering: for unpolarised
neutrons the magnetic Bragg scattering adds about 8% to the (110) peak and 3%
to the (200) peak (estimated with a moment of 2.2 Bohr magnetons and the
magnetic form factor of Fe), and the scattering by spin waves and, over the
Curie point, the paramagnetic scattering are missing: at 1100K the measured
cross section below the Bragg cut-off exceeds the calculated one by 19% [2].

Can be used to model low-carbon steel, where it is the primary phase.

The crystal structure (229, bcc) is well known and available from many
sources. The only parameter to determine is the lattice parameter, which
affects d-spacings and material density. It is the value at 300K, a=2.8676Aa,
of the parameterisation a=1.602e-8 T^2 + 2.059e-5 T + 2.860 (a in Aa, T in K,
for 295 to 1183K) of:

   "Lattice Constant of Iron and Austenite Including Its Supersaturation
    Phase of Carbon"
   I. Seki and K. Nagata, ISIJ International 45 (2005) 1789
   https://doi.org/10.2355/isijinternational.45.1789

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008536.html
   https://www.crystallography.net/cod/9006588.html
   https://www.crystallography.net/cod/9013414.html
   https://www.crystallography.net/cod/9013463.html
   https://www.materialsproject.org/materials/mp-13

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 5 of:

   "Phonon Dispersion Relation for Iron"
   V. J. Minkiewicz, G. Shirane and R. Nathans
   Phys. Rev. 162 (1967) 528
   https://doi.org/10.1103/PhysRev.162.528

The VDOS curve was validated with experimental data in:

   "Inelastic nuclear resonant scattering with sub-meV energy resolution"
   T. S. Toellner, M. Y. Hu, W. Sturhahn, K. Quast and E. E. Alp
   Appl. Phys. Lett. 71 (1997) 2112
   https://doi.org/10.1063/1.120448

The VDOS curve was also compared with the one of the alpha-iron scattering
kernel of ENDF/B-VIII.0 [5] (a distribution due to Stedman, Almqvist and
Nilsson): the two are roughly compatible in shape, and the curve of
Minkiewicz et al. is more detailed.

The mean squared displacement of the curve at 293K, 0.00431Aa^2
(B=0.340Aa^2), is 2.8% below the measured B=0.35(1)Aa^2 [3]. Its harmonic
heat capacity is 14 to 18% above the recommended Cp [4] less the electronic
part (gamma=4.942mJ/(K^2 mol) [4]) at 40 to 60K, 5% at 80K and 2.6% at 100K,
far beyond the uncertainty of 1.7%: the curve has too many phonons below
about 20meV. Its Debye temperature at 0K is 458K (465(3)K [4]). The entropy
[4] less the electronic part implies phonon energies 1.7 to 1.9% higher than
those of the curve at 100 to 200K, and 0.9% higher at 298K.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: NIST-JANAF Thermochemical Tables, table Fe-004,
      https://janaf.nist.gov/tables/Fe-004.html
 [2]: H. Palevsky and D. J. Hughes, "Magnetic Inelastic Scattering of
      Slow Neutrons", Phys. Rev. 92 (1953) 202 (abstract), EXFOR
      11714002
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [4]: P. D. Desai, "Thermodynamic Properties of Iron and Silicon",
      J. Phys. Chem. Ref. Data 15 (1986) 967,
      https://doi.org/10.1063/1.555761
 [5]: D. A. Brown et al., "ENDF/B-VIII.0: The 8th Major Release of the
      Nuclear Reaction Data Library with CIELO-project Cross Sections, New
      Standards and Thermal Scattering Data", Nucl. Data Sheets 148 (2018)
      1, https://doi.org/10.1016/j.nds.2018.02.001
"""

def main():
    # Only the header changes, and the comment on the lattice parameter in
    # the data lines (the value 2.8676 has four decimals, not five, and the
    # line had 86 characters).
    src = matutils.subdir( 'input' ) / fn
    text = matutils.with_header( src, header )
    old = ( '  #Value calculated (to five decimals) as a0=1.602e-8*T**2'
            '+2.059e-5*T+2.860 with T=300\n  #which is a formula from'
            ' https://doi.org/10.2355/isijinternational.45.1789\n' )
    assert old in text
    text = text.replace( old, (
        '  #a0=1.602e-8*T**2+2.059e-5*T+2.860 at T=300 (to four decimals),\n'
        '  #a formula from https://doi.org/10.2355/isijinternational.45.1789\n'
    ) )
    matutils.write_ncmat_text( text, fn )

if __name__ == '__main__':
    main()
