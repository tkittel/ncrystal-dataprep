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


# Fetches the input files: the data file as it was, the CIF files of the
# structure (COD 9009004, the only BaF2 entry of COD, and mp-1029), the
# phonons of phonondb and of the Materials Project (VDOS candidates), the
# NIST-JANAF table, and the tables of publications used (transcribed). EXFOR
# has no total cross sections of BaF2 (see README.md). The Materials Project
# files need an API key: without one, earlier copies and their provenance
# are kept.

import os

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172): recommended temperature factors of cubic compounds at
# room temperature (293 K), row BaF2: B of the cation (B+), of the anion
# (B-), their mass weighted mean and the Debye temperature, weighted means
# of the values of Cooper, Rouse and Willis (1968), Beg et al. (1974) and
# Srinivasan and Girirajan (1982), with esd in the last digits.
quantity,value,esd
B+ (Ba),0.64,0.01
B- (F),0.99,0.01
B mean,0.72,0.01
Theta_K,287,2
"""

hurrell = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 1 (p. 464): phonon energies (meV) of BaF2 at room temperature from
# inelastic neutron scattering along [0,0,zeta], [zeta,zeta,0] and
# [zeta,zeta,zeta] (zeta in units of 2 pi/a), with their uncertainties and
# the branch labels of the column headers (Greek letters spelled out, the
# optic labels printed with a glyph like a zero: (02), (01), (0)). One row
# per value. Delta5(A) at 0.4 is printed with one decimal (6.0). The text
# layer of the PDF gives 0.32 for Lambda1(A) at 0.125, the page 6.32.
block,zeta,branch_label,value,err
"[0,0,zeta]",0.0,Delta5(02),23.07,0.11
"[0,0,zeta]",0.0,Delta5(01),30.10,0.05
"[0,0,zeta]",0.0,Delta1(0),43.94,0.70
"[0,0,zeta]",0.2,Delta5(A),3.23,0.02
"[0,0,zeta]",0.2,Delta1(A),5.72,0.04
"[0,0,zeta]",0.2,Delta5(01),30.24,0.19
"[0,0,zeta]",0.2,Delta2',29.19,0.18
"[0,0,zeta]",0.2,Delta1(0),42.88,0.89
"[0,0,zeta]",0.4,Delta5(A),6.0,0.01
"[0,0,zeta]",0.4,Delta1(A),11.00,0.03
"[0,0,zeta]",0.4,Delta5(02),22.53,0.09
"[0,0,zeta]",0.4,Delta5(01),30.07,0.20
"[0,0,zeta]",0.4,Delta2',26.92,0.14
"[0,0,zeta]",0.5,Delta1(0),41.35,0.67
"[0,0,zeta]",0.6,Delta5(A),8.79,0.01
"[0,0,zeta]",0.6,Delta1(A),15.22,0.04
"[0,0,zeta]",0.6,Delta5(02),22.28,0.07
"[0,0,zeta]",0.6,Delta5(01),29.44,0.21
"[0,0,zeta]",0.6,Delta2',23.43,0.18
"[0,0,zeta]",0.6,Delta1(0),41.84,1.22
"[0,0,zeta]",0.8,Delta5(A),10.86,0.06
"[0,0,zeta]",0.8,Delta1(A),18.21,0.10
"[0,0,zeta]",0.8,Delta5(02),21.86,0.06
"[0,0,zeta]",0.8,Delta2',20.01,0.11
"[0,0,zeta]",0.9,Delta2',19.00,0.11
"[0,0,zeta]",1.0,Delta5(A),11.67,0.12
"[0,0,zeta]",1.0,Delta1(A),19.32,0.28
"[0,0,zeta]",1.0,Delta5(02),21.50,0.08
"[0,0,zeta]",1.0,Delta5(01),29.32,0.16
"[0,0,zeta]",1.0,Delta2',18.64,0.09
"[0,0,zeta]",1.0,Delta1(0),38.56,0.76
"[zeta,zeta,0]",0.25,Sigma3(A),5.67,0.01
"[zeta,zeta,0]",0.25,Sigma1(A),9.71,0.04
"[zeta,zeta,0]",0.25,Sigma3(02),23.32,0.22
"[zeta,zeta,0]",0.25,Sigma1(02),30.59,0.21
"[zeta,zeta,0]",0.25,Sigma3(01),29.14,0.21
"[zeta,zeta,0]",0.25,Sigma1(01),41.71,0.67
"[zeta,zeta,0]",0.50,Sigma3(A),11.52,0.03
"[zeta,zeta,0]",0.50,Sigma1(A),15.84,0.07
"[zeta,zeta,0]",0.50,Sigma3(02),22.36,0.20
"[zeta,zeta,0]",0.50,Sigma1(02),30.83,0.30
"[zeta,zeta,0]",0.50,Sigma3(01),25.03,0.17
"[zeta,zeta,0]",0.50,Sigma1(01),32.55,1.07
"[zeta,zeta,0]",0.75,Sigma3(A),16.93,0.13
"[zeta,zeta,0]",0.75,Sigma1(A),14.95,0.25
"[zeta,zeta,0]",0.75,Sigma3(02),20.60,0.25
"[zeta,zeta,0]",0.75,Sigma1(02),30.04,0.46
"[zeta,zeta,0]",0.75,Sigma3(01),22.25,0.21
"[zeta,zeta,zeta]",0.125,Lambda3(A),3.38,0.03
"[zeta,zeta,zeta]",0.125,Lambda1(A),6.32,0.03
"[zeta,zeta,zeta]",0.125,Lambda3(02),23.30,0.14
"[zeta,zeta,zeta]",0.125,Lambda3(01),29.88,0.10
"[zeta,zeta,zeta]",0.125,Lambda1(02),29.42,0.14
"[zeta,zeta,zeta]",0.250,Lambda3(A),6.06,0.01
"[zeta,zeta,zeta]",0.250,Lambda1(A),11.89,0.04
"[zeta,zeta,zeta]",0.250,Lambda3(02),23.83,0.18
"[zeta,zeta,zeta]",0.250,Lambda3(01),28.95,0.18
"[zeta,zeta,zeta]",0.250,Lambda1(02),28.41,0.10
"[zeta,zeta,zeta]",0.250,Lambda1(01),41.98,1.44
"[zeta,zeta,zeta]",0.375,Lambda3(A),7.84,0.02
"[zeta,zeta,zeta]",0.375,Lambda1(A),16.69,0.18
"[zeta,zeta,zeta]",0.375,Lambda3(02),24.57,0.20
"[zeta,zeta,zeta]",0.375,Lambda3(01),27.86,0.13
"[zeta,zeta,zeta]",0.375,Lambda1(02),27.93,0.10
"[zeta,zeta,zeta]",0.500,Lambda3(A),8.47,0.04
"[zeta,zeta,zeta]",0.500,Lambda1(A),18.42,0.21
"[zeta,zeta,zeta]",0.500,Lambda3(02),25.25,0.50
"[zeta,zeta,zeta]",0.500,Lambda3(01),27.50,0.50
"[zeta,zeta,zeta]",0.500,Lambda1(02),28.32,0.21
"""

hurrell2 = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 2 (p. 464): shell model parameters from a least squares fit to the
# neutron data, notation of Dolling, Cowley and Woods, Can. J. Phys. 43
# (1965) 1397, with their uncertainties.
group,symbol,value,err,unit
short-range barium-fluorine,A1,33.28,0.70,e^2/2v
short-range barium-fluorine,B1,-4.04,0.28,e^2/2v
short-range Fluorine 1-fluorine 2,A2,0.74,0.28,e^2/2v
short-range Fluorine 1-fluorine 2,B2,-0.02,0.02,e^2/2v
short-range barium-barium,A3,-0.10,0.12,e^2/2v
short-range barium-barium,B3,0.28,0.20,e^2/2v
electrical polarizability barium,alpha1,0.026,0.004,v
electrical polarizability fluorine,alpha2,0.016,0.002,v
displacement polarizability barium,d1,0.05,0.02,e
displacement polarizability fluorine,d2,0.14,0.03,e
Ionic charge,Z,1.89,0.04,e
"""

hurrell3 = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 3 (p. 466): elastic and dielectric constants and zone centre
# frequencies of BaF2: previous measurements (reference numbers: 3 Kaiser
# et al., Phys. Rev. 127 (1962) 1950, 4 Gerlich, Phys. Rev. 135 (1964)
# A1331, 5 Warrier and Krishnan, Naturwiss. 51 (1964) 8), present results
# (neutron) and the shell model. Empty cells are empty in print.
quantity,unit,previous,previous_ref,present,present_err,theory
C11,10^11 dyne/cm^2,8.91,4,,,9.4
C12,10^11 dyne/cm^2,4.00,4,,,3.9
C44,10^11 dyne/cm^2,2.54,4,,,2.6
eps_inf,,2.16,3,,,1.96
eps_0/eps_inf,,3.33,3,3.6,0.1,2.96
nu_TO,cm^-1,184,3,186,1,188
nu_LO,cm^-1,326,3,353,6,323
nu_R,cm^-1,244,5,243,0.5,242
"""

srinivasan = """\
# R. Srinivasan and K. S. Girirajan, Pramana 19 (1982) 203, Table 1
# (p. 210): B factors (Aa^2) of Ba++ and F- in BaF2 against T (K),
# experimental without and with correction for thermal diffuse scattering
# (TDS) and theoretical (harmonic, quasi-harmonic). Rows 1 to 8: X-ray
# powder diffraction of the publication. Rows 9 to 15: single crystal
# neutron diffraction of Cooper et al. (1968), footnote a, printed on the
# B(Ba++) values only (the F values attributed from the text). The last
# column is not printed, it follows from the footnote. _5? marks a small
# subscript digit after the second decimal, probably 5. Row 13 harmonic
# B(Ba++) 1.09 has a damaged last digit. Column names: B without and
# with TDS, harmonic and quasi-harmonic, and the source of the row.
No,T_K,Ba_noTDS,Ba_TDS,F_noTDS,F_TDS,Ba_har,Ba_qhar,F_har,F_qhar,source
1,78.2,0.16,0.17,0.43,0.44,0.17,0.17,0.40,0.40,present x-ray powder
2,101.0,0.20,0.21,0.46,0.47,0.21,0.21,0.44,0.44,present x-ray powder
3,125.8,0.22,0.23_5?,0.47,0.48,0.25,0.25,0.49,0.49,present x-ray powder
4,166.1,0.28_5?,0.30,0.59,0.60,0.32,0.32,0.58,0.59,present x-ray powder
5,200.2,0.36_5?,0.38,0.68,0.69,0.38,0.38,0.67,0.68,present x-ray powder
6,230.8,0.45,0.47,0.79,0.80,0.43,0.44,0.75,0.76,present x-ray powder
7,258.7,0.51_5?,0.54,0.89,0.89,0.48,0.49,0.83,0.84,present x-ray powder
8,298.0,0.57,0.60,0.93,0.94,0.55,0.56,0.93,0.96,present x-ray powder
9,293.0,,0.68^a,,1.05,0.55,0.55,0.94,0.94,Cooper et al. (1968) neutron
10,361.0,,0.79^a,,1.24,0.67,0.68,1.11,1.17,Cooper et al. (1968) neutron
11,432.0,,0.98^a,,1.54,0.80,0.82,1.33,1.39,Cooper et al. (1968) neutron
12,512.0,,1.24^a,,1.92,0.94,0.98,1.54,1.69,Cooper et al. (1968) neutron
13,590.0,,1.44^a,,2.26,1.09,1.15,1.77,2.00,Cooper et al. (1968) neutron
14,671.0,,1.72^a,,2.68,1.23,1.34,2.00,2.38,Cooper et al. (1968) neutron
15,879.0,,2.26^a,,3.68,1.62,1.98,2.61,3.77,Cooper et al. (1968) neutron
"""

koester = """\
# L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 322 (1985) 105,
# Table 4 (p. 110), rows 1 to 3 (BaF2): cross sections (barn) per Ba atom
# at 1.26, 5.19, 18.8 and 132 eV with their uncertainties (u, in units of
# the last digit). Row 1: total per Ba atom, calculated with
# sigma(F2) = 7.28(2) b assumed constant (footnote a). Row 2: scattering of
# the free atom. Row 3: scattering per bound atom (the b of sigma_s^b is
# the symbol of p. 109, not footnote b), with absorption and
# neutron-electron scattering removed.
No,sample,label,E1.26,u1.26,E5.19,u5.19,E18.8,u18.8,E132,u132
1,BaF2,"sigma_t/atom^a",3.48,6,3.47,6,3.49,6,3.46,5
2,BaF2,"sigma_s (free)",3.32,7,3.39,7,3.44,6,3.44,5
3,BaF2,"sigma_s^b",3.29,7,3.35,7,3.40,6,3.40,5
"""

def tables( p ):
    for fn, text, origin, doi, note in (
            ( 'butt1993_table1.csv', butt, 'N. M. Butt, J. Bashir and M. '
              'Nasir Khan, Acta Cryst. A49 (1993) 171', '10.1107/'
              'S0108767392006974', 'values transcribed from the table' ),
            ( 'hurrell1970_table1.csv', hurrell, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'hurrell1970_table2.csv', hurrell2, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'hurrell1970_table3.csv', hurrell3, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'srinivasan1982_table1.csv', srinivasan, 'R. Srinivasan and K. '
              'S. Girirajan, Pramana 19 (1982) 203', '10.1007/BF02875462',
              'values transcribed from the table' ),
            ( 'koester1985_table4.csv', koester, 'L. Koester, K. Knopf and W. '
              'Waschkowski, Z. Phys. A 322 (1985) 105', '10.1007/BF01412022',
              'values transcribed from the table' ), ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BaF2_sg225_BariumFluoride.ncmat' )
    fetch.cod_cif( p, 9009004, note = ( 'Wyckoff 1963, used (cell of Swanson '
                                        'and Tatge 1953)' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 1029, note = 'DFT' )
        fetch.mp_force_constants( p, 1029, note = 'VDOS candidate' )
        fetch.mp_born( p, 1029 )
    else:
        for f in ( 'mp-1029.cif', 'mp-1029_force_constants.json.xz',
                   'mp-1029_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 1029, '6b7104fb-a7cb-45e1-8654-6833b0cc6a8f',
                    note = 'VDOS candidate' )
    fetch.janaf( p, 'Ba-019', note = ( 'Cp of crystalline BaF2, per mol of '
                                       'BaF2' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
