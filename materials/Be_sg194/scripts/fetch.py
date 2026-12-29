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
# structures compared (with Gordon 1949 at 74, 95 and 147C for the thermal
# expansion), the structure and force constants of the Materials Project,
# the heat capacity of NIST-JANAF, the EXFOR data sets of total cross
# sections compared in the README, and values printed in publications
# (Table 1 of Stedman et al. 1976 and values in the text of others, in
# CSV files, see their headers).

from ncdataprep import fetch

LARSEN = ( '10.1107/S0108768184001932', (
    'F. K. Larsen and N. K. Hansen, Acta Cryst. B40 (1984) 169' ) )
STEDMAN = ( '10.1088/0305-4608/6/2/012', (
    'R. Stedman, Z. Amilius, R. Pauli and O. Sundin, J. Phys. F 6 (1976)'
    ' 157' ) )
ALCOCK = ( '10.1063/1.555935', (
    'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22'
    ' (1993) 1' ) )

# Free copy of the publisher (NIST reprint of J. Phys. Chem. Ref. Data).
URL = { ALCOCK[0] : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf' }

TABLES = {
    'larsen1984_uij.csv' : ( *LARSEN, '''\
# Larsen and Hansen, Acta Cryst. B40 (1984) 169, abstract (p. 169):
# anisotropic displacements of Be at room temperature (295K, p. 170), in
# Aa^2 (U11 = U22, U33, CIF convention), from neutron diffraction on a
# single crystal (Larsen, Lehmann and Merisalo 1980, Acta Cryst. A36, 159,
# https://doi.org/10.1107/S0567739480000356) and from the joint high-order
# refinement of their own X-ray data (Mo and Ag K-alpha), both corrected
# for thermal diffuse scattering. Uncertainties in the last digits.
method,U11,U11_err,U33,U33_err
neutron,0.00597,0.00003,0.00540,0.00003
xray,0.00619,0.00002,0.00543,0.00003
''' ),
    'alcock1993_cp_equations.csv' : ( *ALCOCK, '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Eqs. 2-1
# to 2-4 (pp. 8 and 9): heat capacity Cp of alpha-Be (J/(K mol)) as
# c0 + c1 T + c2 T^2 + c3 T^3 + c5 T^5 + cm2 T^-2. 2-1: the fit of Ahlers
# (1966, Phys. Rev. 145, 419) to his measurements from 1.4 to 30K on zone
# refined Be (gamma = 0.1714(8) mJ/(K^2 mol), Debye temperature 1481(16)K),
# 2-2: a cubic spline joining it to 2-3, 2-3 and 2-4: fits of the
# evaluation to the smoothed values of Hill and Smith (1953, Phil. Mag. 44,
# 636), which the evaluators consider probably too high.
eq,tmin_K,tmax_K,c0,c1,c2,c3,c5,cm2
2-1,0,30,0,1.714e-4,0,0.598e-6,0.185e-9,0
2-2,30,40,-0.99077,9.7344e-2,-3.1856e-3,3.5677e-5,0,0
2-3,40,100,2.946,-8.064e-2,7.052e-4,0,0,-1.215e3
2-4,100,298.15,-15.195,0.1576,-1.764e-4,0,0,2.937e4
''' ),
    'stedman1976_table1.csv' : ( *STEDMAN, '''\
# Stedman, Amilius, Pauli and Sundin, J. Phys. F 6 (1976) 157, Table 1 (p.
# 162): phonon frequencies of Be at the symmetry points (THz), measured at
# 80K by inelastic neutron scattering on a single crystal (printed as
# "20.28, 04" for 20.28 +/- 0.04), and calculated with the pseudopotential
# of King and Cutler (1970). Labels as printed (Gamma3+ for Gamma with
# subscript 3 and superscript +). The dagger of the calculated K3 and K5:
# "K5 here is the intersection of the lower T1 and the upper T4 branch, and
# K3 is on the lower T4 branch, unlike figure 2." Figures 4 and 5 of the
# publication put H3+ at about 19 THz and H1 at about 17.3 THz, so the
# labels H1 and H3+ of the table appear swapped (values as printed). In the
# text (p. 162): Gamma5+ is 13.64 +/- 0.03 THz at 300K, and the cell at 80K
# a = 2.2825(5), c = 3.579(1) Aa.
label,freq_THz,err_THz,calc_THz,dagger
Gamma3+,20.28,0.04,21.33,
Gamma5+,13.73,0.03,13.00,
M1+,17.79,0.04,17.92,
M2-,17.45,0.05,17.30,
M3-,16.73,0.03,16.31,
M3+,12.41,0.03,11.90,
M4-,16.90,0.03,17.83,
M4+,11.86,0.03,11.99,
K1,18.80,0.05,16.53,
K3,15.97,0.05,14.25,1
K5,14.65,0.05,15.43,1
K6,14.59,0.03,15.10,
A1,14.90,0.03,16.67,
A3,10.72,0.04,10.87,
L1+,19.04,0.04,19.79,
L1-,15.07,0.03,14.19,
L2,14.23,0.03,13.41,
H1,19.10,0.04,19.37,
H3+,17.30,0.04,15.22,
H3-,12.30,0.03,12.15,
''' ),
}

def tables( p ):
    # Values printed in publications, transcribed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        url = URL.get( doi, f'https://doi.org/{doi}' )
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

exfor = [ '11204003', '11204004', '11204005', '11258002', '11258003',
          '11258004', '13733002', '13874002', '21657002', '21657003',
          '21657004', '21657005', '22620002', '30776002', '30776014',
          '31178002', '32767002', '40207002', '40207003', '40207004',
          '40207005' ]

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Be_sg194.ncmat' )
    fetch.cod_cif( p, 9008488, note = ( 'Wyckoff 1963 (AMCSD 0011165), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9012007, note = 'Gordon 1949 at 24C, compared' )
    for cod, t in ( ( 9012010, 74 ), ( 9012011, 95 ), ( 9012012, 147 ) ):
        fetch.cod_cif( p, cod, note = ( f'Gordon 1949 at {t}C, thermal '
                                        'expansion' ) )
    fetch.cod_cif( p, 9012032, note = ( 'Yang and Coppens 1978, compared '
                                        '(uij)' ) )
    fetch.cod_cif( p, 9017314, note = 'Larsen and Hansen 1984, compared' )
    fetch.mp_cif( p, 87, note = 'DFT' )
    fetch.mp_force_constants( p, 87, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.janaf( p, 'Be-001', note = 'Cp and S of crystalline Be' )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
