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


# Fetches the input files: the data file as it was, CIF files of the
# structures compared (the cited one, those listed as compatible, the NBS
# cell, and cells of Fiquet et al. 1999 up to 3073K), the phonons of
# phonondb (a VDOS candidate), the NIST-JANAF tables of CaO, and tables of
# publications, and the structure and force constants of the Materials
# Project (mp-2605, another VDOS candidate). EXFOR has no total cross
# sections of CaO (see README.md).

from ncdataprep import fetch

# Tables of publications, transcribed as printed (decimal points printed
# raised are written ".", thousands spaces left out), in CSV files.

gmelin4 = """\
# E. Gmelin, Z. Naturforsch. A 24 (1969) 1794, heat capacity table (p.
# 1799; the text calls it Table 4, the captions of Tables 4 and 5 are
# interchanged on the page): smoothed heat capacity Cp of CaO (column
# headed "~ CaO") in mJ/(mol K), adiabatic calorimetry on a sintered powder
# (0.7896 mol, impurities below 300 ppm), total uncertainty of the smoothed
# curve below 0.8% (Table 2). T = 6 is printed on two rows (same CaO
# value). The value printed at 50 K, 263, breaks the trend (1354 at 40 K,
# 4720 at 60 K) and is a misprint: it is kept here as printed and left
# out (flag misprint). The value at 8 K is printed with five digits
# (8.8852), its neighbours with four: kept as printed (flag digits).
T_K,Cp_mJ_per_K_mol,flag
4,1.121,
5,2.191,
6,3.805,
6,3.805,
7,5.950,
8,8.8852,digits
9,13.21,
10,18.55,
15,63.82,
20,150.5,
25,300.5,
30,552.0,
40,1354,
50,263,misprint
60,4720,
70,7090,
80,9610,
90,12020,
100,14700,
110,17200,
120,19580,
130,21820,
140,24070,
150,26050,
160,27830,
170,29540,
180,31000,
190,32430,
200,33610,
210,34800,
220,35810,
230,36790,
240,37720,
250,38590,
260,39390,
270,40080,
280,40800,
290,41500,
300,42210,
"""

gmelin_text = """\
# E. Gmelin, Z. Naturforsch. A 24 (1969) 1794: Debye temperature of CaO at
# 0 K from the T^3 law fitted from 1.2 to 4.2 K (p. 1797), and the entropy
# of CaO at 273.15 K (entropy table, p. 1798, captioned there "Table 4";
# the same value in the abstract), J/(mol K).
quantity,value,error,unit
Theta0,605,2,K
S_273.15K,38.3,0.1,J/(K mol)
"""

saunderson1 = """\
# D. H. Saunderson and G. E. Peckham, J. Phys. C 4 (1971) 2009, Table 1
# (p. 2011): phonon frequencies of CaO measured at 293 K by inelastic
# neutron scattering (triple-axis spectrometer at DIDO, Harwell, single
# crystal of about 4x3x3 cm). zeta = q/qmax with qmax = 2 pi/a along
# [100], 2 sqrt(2) pi/a along [110] (X), sqrt(3) pi/a along [111] (L).
# Frequencies nu and errors dnu in THz. Points measured twice are listed
# twice, as printed.
direction,branch,zeta,nu_THz,dnu_THz
[q00],LA,0.3,5.20,0.09
[q00],LA,0.4,6.48,0.07
[q00],LA,0.5,7.45,0.13
[q00],LA,0.6,8.15,0.11
[q00],LO,0.2,16.40,0.25
[q00],LO,0.2,16.3,0.5
[q00],LO,0.4,15.6,0.2
[q00],LO,0.4,15.2,0.5
[q00],LO,0.6,14.2,0.6
[q00],LO,0.6,14.05,0.15
[q00],LO,0.8,12.60,0.09
[q00],LO,1.0,12.00,0.22
[q00],TA,0.3,3.10,0.02
[q00],TA,0.3,3.02,0.04
[q00],TA,0.4,3.90,0.03
[q00],TA,0.4,3.89,0.01
[q00],TA,0.6,5.27,0.02
[q00],TA,0.6,5.05,0.05
[q00],TA,0.8,5.90,0.09
[q00],TA,0.8,6.10,0.06
[q00],TA,1.0,6.48,0.11
[q00],TO,0,8.8,0.4
[q00],TO,0.2,8.9,0.2
[q00],TO,0.2,9.1,0.6
[q00],TO,0.4,9.0,0.3
[q00],TO,0.6,9.5,0.2
[q00],TO,0.6,9.4,0.3
[q00],TO,0.8,9.75,0.20
[q00],TO,1.0,9.4,0.5
[qq0],LA,0.3,6.55,0.25
[qq0],LA,0.8,7.8,0.3
[qq0],LA,0.9,7.15,0.25
[qq0],LA,1.0,6.50,0.20
[qq0],LO,0.4,15.4,0.4
[qq0],LO,0.6,13.1,0.2
[qq0],LO,0.8,10.8,0.5
[qq0],T2A,0.2,2.91,0.02
[qq0],T2A,0.3,4.33,0.04
[qq0],T2A,0.4,5.64,0.05
[qq0],T2A,0.5,6.82,0.07
[qq0],T2A,0.6,8.00,0.25
[qq0],T2A,0.7,8.70,0.15
[qq0],T2A,0.8,8.9,0.6
[qq0],T2A,1.0,8.8,0.3
[qq0],T2O,0,9.0,0.3
[qq0],T2O,0.3,9.50,0.14
[qq0],T2O,0.6,10.75,0.07
[qqq],LA,0.2,3.33,0.06
[qqq],LA,0.4,5.88,0.11
[qqq],LA,0.6,8.33,0.07
[qqq],LA,0.8,10.30,0.16
[qqq],LO,0.4,16.1,0.4
[qqq],LO,0.4,16.6,0.4
[qqq],LO,0.8,14.6,0.4
[qqq],LO,0.8,14.6,0.3
[qqq],TA,0.4,3.46,0.02
[qqq],TA,0.6,4.75,0.02
[qqq],TA,0.8,5.65,0.04
[qqq],TO,0.2,9.20,0.25
[qqq],TO,0.4,9.15,0.45
[qqq],TO,0.6,9.55,0.45
[qqq],TO,0.8,9.60,0.30
"""

saunderson2 = """\
# D. H. Saunderson and G. E. Peckham, J. Phys. C 4 (1971) 2009, Table 2
# (p. 2012): macroscopic parameters of CaO used in their fits. Elastic
# constants in 1e12 dyn/cm^2 (100 GPa) from Hite and Kearney (1967),
# static and high frequency dielectric constants from Jacobson and Nixon
# (1968).
quantity,value,error,source
C11,2.03,0.01,Hite and Kearney 1967
C12,0.61,0.01,Hite and Kearney 1967
C44,0.76,0.01,Hite and Kearney 1967
eps0,11.1,0.3,Jacobson and Nixon 1968
eps_inf,3.33,0.10,Jacobson and Nixon 1968
"""

saunderson3 = """\
# D. H. Saunderson and G. E. Peckham, J. Phys. C 4 (1971) 2009, Table 3
# (p. 2013): force constants (1e3 dyn/cm) and polarisabilities (1e-24
# cm^3) of the shell models I and II of CaO, and of MgO (from Sangster et
# al. 1970). A, B: nearest neighbours. B_nc: the non-central part of B
# (B + 2B' + 1.166 Z^2, text p. 2015). A1, B1 (A', B'): second neighbour
# anions. k1, k2: core-shell springs of cation and anion (printed
# infinity written inf). Y1, Y2: shell charges (e). alpha1, alpha2:
# polarisabilities of cation and anion. Errors (d...) as printed, empty
# where none is printed. Model I: rigid Ca, D' = B', fitted to the elastic
# and dielectric constants and the infrared frequency. Model II: both
# ions polarisable, fitted to the neutron data (without the 8 points
# below 5 THz), the elastic and the dielectric constants. Z = 2 in both.
model,A,dA,B,dB,B_nc,dB_nc,A1,dA1,B1,dB1,k1,dk1,k2,dk2,Y1,dY1,Y2,dY2,alpha1,dalpha1,alpha2,dalpha2
I,145.0,,-22.2,,1.96,,-11.2,,2.23,,inf,,522.0,,0,,-3.00,,0,,2.89,
II,146.5,0.3,-18.7,0.1,6.6,0.2,-8.94,0.17,2.89,0.10,42200,15000,559,8,-7.60,0.80,-2.91,0.01,0.32,0.18,2.51,0.05
MgO,180.8,,-21.8,,10.25,,-8.38,,1.59,,inf,,942.0,,0,,-3.04,,0,,1.73,
"""

vidalvalat = """\
# G. Vidal-Valat, J. P. Vidal and K. Kurki-Suonio, Acta Cryst. A34 (1978)
# 594: X-ray diffraction (Mo Ka) on single crystals at 293 K, data
# corrected for thermal diffuse scattering and anomalous dispersion, no
# extinction correction (at most 1-2%). Table 1 (p. 595): cell parameter
# (Aa). Table 2 (p. 596): Fourier-refined Debye-Waller factors B+ (cation)
# and B- (oxygen) in Aa^2. MgO: data of Sanger (1969), reanalysed, no
# uncertainties printed. Repeating the refinement with cut-offs from 0.6 to
# 1.1 1/Aa in sin(theta)/lambda changed the B by +-5 to 7% (p. 596), "the
# inaccuracy of the B values due to random errors".
compound,a_AA,da_AA,Bplus_AA2,dBplus_AA2,Bminus_AA2,dBminus_AA2
MgO,4.2147,0.0002,0.420,,0.343,
CaO,4.819,0.001,0.35,0.01,0.44,0.01
SrO,5.176,0.003,0.43,0.02,1.93,0.06
BaO,5.539,0.003,0.79,0.02,1.19,0.03
"""

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171, Table
# 1 (p. 172), row CaO: recommended temperature factors B (Aa^2) at room
# temperature (293 K) of the cation (Ca), the anion (O), their mass weighted
# mean, and the Debye temperature (K) from it, with esd in the last digits.
# Combined from all diffraction data of the sources (with and without
# correction for thermal diffuse scattering, p. 171), as means weighted by
# 1/sigma^2 (p. 174): [9] Baldwin and Tompson 1964, [129] Vidal-Valat, Vidal
# and Kurki-Suonio 1978.
quantity,value,esd
B+ (Ca),0.35,0.01
B- (O),0.44,0.01
B mean,0.38,0.01
Theta_K,596,8
"""

def tables( p ):
    gmelin = ( 'E. Gmelin, Z. Naturforsch. A 24 (1969) 1794',
               '10.1515/zna-1969-1120' )
    saunderson = ( 'D. H. Saunderson and G. E. Peckham, J. Phys. C 4 (1971) '
                   '2009', '10.1088/0022-3719/4/14/016' )
    for fn, text, ( origin, doi ) in (
            ( 'gmelin1969_table4.csv', gmelin4, gmelin ),
            ( 'gmelin1969_text.csv', gmelin_text, gmelin ),
            ( 'saunderson1971_table1.csv', saunderson1, saunderson ),
            ( 'saunderson1971_table2.csv', saunderson2, saunderson ),
            ( 'saunderson1971_table3.csv', saunderson3, saunderson ),
            ( 'vidalvalat1978.csv', vidalvalat,
              ( 'G. Vidal-Valat, J. P. Vidal and K. Kurki-Suonio, Acta '
                'Cryst. A34 (1978) 594', '10.1107/S0567739478001254' ) ),
            ( 'butt1993_table1_cao.csv', butt,
              ( 'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49'
                ' (1993) 171', '10.1107/S0108767392006974' ) ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables and text'
               ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaO_sg225_CalciumOxide.ncmat' )
    fetch.cod_cif( p, 7200686, note = ( 'Verbraeken et al. 2009, cited by '
                                        'the data file: CaO refined as a '
                                        'secondary phase of CaD2, neutron '
                                        'powder diffraction at 298K' ) )
    fetch.cod_cif( p, 9008605, note = ( 'Wyckoff 1963 (AMCSD 0011283), the '
                                        'cell of NBS Circular 539' ) )
    for codid, note in ( ( 1000044, 'Primak et al. 1948' ),
                         ( 1011094, 'Oftedal 1927' ),
                         ( 1011095, 'Natta and Passerini 1929' ),
                         ( 1011327, 'Gerlach 1922' ),
                         ( 9006694, 'Fiquet et al. 1999, 298K' ),
                         ( 9006712, 'Fiquet et al. 1999, 300K' ),
                         ( 9006731, 'Fiquet et al. 1999, 298K' ) ):
        fetch.cod_cif( p, codid, note = f'{note}, listed as compatible by '
                       'the data file' )
    # Cells of Fiquet et al. 1999 of the run from 300 to 664K (thermal
    # expansion near room temperature, for Cp-Cv), and of solid CaO at
    # 3073K, the highest temperature of the study (phase range).
    for codid in ( 9006713, 9006714, 9006715, 9006746 ):
        fetch.cod_cif( p, codid, note = ( 'Fiquet et al. 1999, X-ray powder '
                                          'diffraction at high temperature' ) )
    fetch.mp_cif( p, 2605, note = 'DFT' )
    fetch.mp_force_constants( p, 2605 )
    fetch.mp_born( p, 2605 )
    fetch.phonondb( p, 2605, '36b17b1b-02dc-41de-b6d0-436ed08644b9' )
    fetch.janaf( p, 'Ca-027', note = 'Cp and S of crystalline CaO, per mol '
                 'of CaO' )
    fetch.janaf( p, 'Ca-029', note = 'CaO crystal and liquid: melting point' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
