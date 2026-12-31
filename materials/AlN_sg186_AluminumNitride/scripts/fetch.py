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




# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared, the phonons of phonondb and the force constants
# of the Materials Project (VDOS candidates), and NIST-JANAF Al-071. Also
# writes the values typed from the text and tables of publications: the
# single crystal X-ray refinement of Schulz and Thiemann 1977, the entropy
# and enthalpy from the relaxation calorimetry of Sedmidubsky et al. 2009,
# the zone centre frequencies and sound velocities quoted by Nipko and Loong
# 1998, the values from other calorimetry given in the text of NIST-JANAF
# Al-071, and the Raman energies and elastic constants of McNeil, Grimsditch
# and French 1993. EXFOR has no cross sections of AlN (see README.md).

from ncdataprep import fetch

schulz = """\
# H. Schulz and K. H. Thiemann, Solid State Commun. 23 (1977) 815.
# Single crystal X-ray diffraction (automatic diffractometer, absorption
# corrected by Gaussian integration, isotropic extinction refined,
# R = 0.015 and R(w) = 0.020 with anisotropic displacements, 0.015 and
# 0.021 with isotropic ones). Temperature not stated (room temperature).
# Table 1 (362 reflections measured, 186 averaged): lattice parameters (Aa)
# from 25 reflections, a = 3.110(1), c = 4.980(1). Table 2, rows of AlN: Al
# at (1/3,2/3,0), N at (1/3,2/3,z), U (isotropic refinement), U11 and U33
# (anisotropic refinement) in Aa^2 (the table gives them times 100, as the
# notes below it state, no unit printed), U22 = U11 = 2 U12, U13 = U23 = 0.
# Standard deviations of the last digits in a separate column. Transcribed
# from the page images, digits as printed.
site,z,z_err,U,U_err,U11,U11_err,U33,U33_err
Al,0,,0.0038,2,0.0037,2,0.0040,2
N,0.3821,3,0.0044,2,0.0044,2,0.0046,4
"""

sedmidubsky = """\
# D. Sedmidubsky, J. Leitner, P. Svoboda, Z. Sofer and J. Machacek, J. Therm.
# Anal. Calorim. 95 (2009) 403, Table 1: entropy and relative enthalpy at
# 298.15 K of AlN from the integration of their heat capacities measured by
# relaxation calorimetry (PPMS) from 2 to 300 K on a sintered pellet of
# 99.99% AlN powder (the accuracy of the Cp is claimed not to exceed 3%,
# with caveats on the thermal coupling of porous samples). No uncertainties
# of S298 and H298-H0 are printed. Transcribed from the page image.
quantity,value,unit
S298,20.89,J/(K mol)
H298-H0,3.992,kJ/mol
"""

nipko = """\
# J. C. Nipko and C.-K. Loong, Phys. Rev. B 57 (1998) 10550, Table II:
# measured zone centre optical phonon energies of AlN (meV), from the Raman
# data of L. E. McNeil, M. Grimsditch and R. H. French, J. Am. Ceram. Soc.
# 76 (1993) 1132, and longitudinal and shear sound velocities (km/s) of
# polycrystalline AlN, from D. Gerlich, S. L. Dole and G. A. Slack, J. Phys.
# Chem. Solids 47 (1986) 437 (refs. 18 and 42 of the caption), as quoted
# there, in the printed order. The B1 modes (silent) have no measured value.
# E2(high) and E2(low) are printed as E2 with superscripts 2 and 1. The
# model column of the table is left out (fitted to these Raman energies).
# Text: Debye temperature at 0 K of 800 to 825 K estimated from specific
# heat data (their refs. 7 and 43). Transcribed from the page image.
quantity,label,value,unit
energy,A1(LO),110.7,meV
energy,A1(TO),76.1,meV
energy,B1(high),,meV
energy,B1(low),,meV
energy,E1(LO),113.6,meV
energy,E1(TO),83.4,meV
energy,E2(high),81.8,meV
energy,E2(low),31.2,meV
velocity,longitudinal,10.1,km/s
velocity,shear,6.3,km/s
"""

janaf_text = """\
# NIST-JANAF Thermochemical Tables, 4th edition (1998), table Al-071,
# aluminum nitride (crystal), text (December 1979): S(298.15 K) = 20.14 +-
# 0.21 J/(K mol), adopted heat capacities from the adiabatic calorimetry of
# A. D. Mah, E. G. King, W. W. Weller and A. U. Christensen, U.S. Bur. Mines
# RI 5716 (1961), 53 to 296 K, merged with their drop calorimetry from 399
# to 1799 K, the entropy based on S(50 K) = 0.0692 cal/(K mol). Independent
# heat capacity measurements from 55 to 330 K by A. F. Demidenko, V. I.
# Koshchenko, L. D. Sabanova and Yu. M. Gran, Zh. Fiz. Khim. 49 (1975) 1585,
# as quoted in the text (complete data not available): S(298.15 K) = 4.804
# cal/(K mol) and H(298.15 K) - H(0) = 925 cal/mol.
source,quantity,value,unit
JANAF,S298_uncertainty,0.21,J/(K mol)
Mah1961,S50,0.0692,cal/(K mol)
Demidenko1975,S298,4.804,cal/(K mol)
Demidenko1975,H298-H0,925,cal/mol
"""

mcneil_raman = """\
# L. E. McNeil, M. Grimsditch and R. H. French, J. Am. Ceram. Soc. 76 (1993)
# 1132, Table II (p. 1134): Raman modes of single crystal AlN (cm^-1) at room
# temperature (514.5 nm, resolution 1 cm^-1), all measured with an error of
# +-1.0 cm^-1 (text, p. 1134). Symmetry as printed (the two E2 modes are
# not told apart in the table). Sample: amber single crystal grown by
# sublimation-recondensation at 2250 C, 343(17) ppm by weight of oxygen,
# platelets oriented by Laue diffraction (p. 1132).
frequency_invcm,symmetry
252,E2
614,A1(TO)
660,E2
673,E1(TO)
893,A1(LO)
916,E1(LO)
"""

mcneil_elastic = """\
# L. E. McNeil, M. Grimsditch and R. H. French, J. Am. Ceram. Soc. 76 (1993)
# 1132, Table IV (p. 1135): elastic constants of single crystal AlN (GPa)
# from Brillouin scattering at room temperature, with their uncertainties
# (for C33 and C13 set by fits to two data sets separately, otherwise the
# variation along high symmetry directions, p. 1135), and the values of
# Tsubouchi et al. 1981 (ref. 11, surface acoustic waves on thin films, no
# uncertainties) printed beside them. The density used, 3.255 g/cm^3, is in
# the text (p. 1135).
constant,value_GPa,err_GPa,ref11_GPa
C11,410.5,10.0,345
C33,388.5,10.0,395
C44,124.6,4.5,118
C12,148.5,10.0,125
C13,98.9,3.5,120
"""

def typed( p ):
    for fn, text, origin, url, doi, note in (
            ( 'schulz1977.csv', schulz, 'H. Schulz and K. H. Thiemann, Solid'
              ' State Commun. 23 (1977) 815',
              'https://doi.org/10.1016/0038-1098(77)90959-0',
              '10.1016/0038-1098(77)90959-0',
              'values transcribed from Tables 1 and 2 (page images)' ),
            ( 'sedmidubsky2009.csv', sedmidubsky, 'D. Sedmidubsky, J.'
              ' Leitner, P. Svoboda, Z. Sofer and J. Machacek, J. Therm.'
              ' Anal. Calorim. 95 (2009) 403',
              'https://doi.org/10.1007/s10973-008-9246-1',
              '10.1007/s10973-008-9246-1',
              'values transcribed from Table 1 (page image)' ),
            ( 'nipko1998.csv', nipko, 'J. C. Nipko and C.-K. Loong, Phys.'
              ' Rev. B 57 (1998) 10550',
              'https://doi.org/10.1103/PhysRevB.57.10550',
              '10.1103/PhysRevB.57.10550',
              'values transcribed from Table II (page image) and the text' ),
            ( 'janaf_Al-071_text.csv', janaf_text, 'NIST-JANAF'
              ' Thermochemical Tables (1998), text of table Al-071',
              'https://janaf.nist.gov/pdf/JANAF-FourthEd-1998-Aluminum.pdf',
              '10.18434/T42S31', 'values given in the text' ),
            ( 'mcneil1993_table2.csv', mcneil_raman, 'L. E. McNeil, M.'
              ' Grimsditch and R. H. French, J. Am. Ceram. Soc. 76 (1993)'
              ' 1132', 'https://doi.org/10.1111/j.1151-2916.1993.tb03730.x',
              '10.1111/j.1151-2916.1993.tb03730.x',
              'values transcribed from Table II and the text' ),
            ( 'mcneil1993_table4.csv', mcneil_elastic, 'L. E. McNeil, M.'
              ' Grimsditch and R. H. French, J. Am. Ceram. Soc. 76 (1993)'
              ' 1132', 'https://doi.org/10.1111/j.1151-2916.1993.tb03730.x',
              '10.1111/j.1151-2916.1993.tb03730.x',
              'values transcribed from Table IV and the text' ) ):
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'AlN_sg186_AluminumNitride.ncmat' )
    fetch.cod_cif( p, 9011657, note = ( 'AMCSD entry of Xu and Ching 1993,'
                                        ' cited by the data file' ) )
    fetch.cod_cif( p, 9008860, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 1010514, note = 'Ott 1924' )
    fetch.mp_cif( p, 661, note = 'DFT, compared' )
    fetch.phonondb( p, 661, 'ffea10fa-87bd-42ee-ae3c-aecfe5e0d7c9' )
    fetch.mp_force_constants( p, 661, note = ( 'DFT (pheasy), at its'
                                               ' relaxed cell' ) )
    fetch.mp_born( p, 661 )
    fetch.janaf( p, 'Al-071', note = 'Cp and S of crystalline AlN, per mol'
                 ' of AlN' )
    typed( p )
    p.write()

if __name__ == '__main__':
    main()
