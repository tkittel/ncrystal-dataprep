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
# structures compared, the heat capacity and entropy of NIST-JANAF, total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files). No phonons from DFT are used (see README.md).

import json

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
ARBLASTER = ( '10.1007/s11669-024-01144-5', (
    'J. W. Arblaster, J. Phase Equilib. Diffus. 46 (2025) 8' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )
SHAW = ( '10.1103/PhysRevB.4.969', (
    'W. M. Shaw and L. D. Muhlestein, Phys. Rev. B 4 (1971) 969' ) )

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Cr: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Cr,0.26(1),0.099(1),524(10)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Cr (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (p), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Cr,51.996,9.71,466,1.502,2.443,1.428,0.594,0.263(8),0.26(1)
''' ),
    'arblaster2025_table2.csv' : ( *ARBLASTER, '''\
# Arblaster, "Thermodynamic properties of chromium",
# J. Phase Equilib. Diffus. 46 (2025) 8,
# Table 2 (p. 10): heat capacity Cp and entropy S of chromium (J/(K mol)),
# the selected values including the electronic part. Columns T, Cp
# and S of the table (the others left out), copied from the text of
# the PDF of the publisher.
T_K,Cp,S
5,0.00823,0.00748
10,0.0254,0.0177
15,0.0568,0.0333
20,0.109,0.0562
25,0.193,0.0887
30,0.326,0.135
40,0.911,0.301
50,1.877,0.6
60,3.242,1.058
70,4.865,1.678
80,6.609,2.44
90,8.353,3.32
100,9.997,4.286
110,11.503,5.311
120,12.892,6.372
130,14.186,7.456
140,15.296,8.549
150,16.285,9.639
160,17.175,10.719
170,17.949,11.784
180,18.627,12.83
190,19.236,13.853
200,19.843,14.855
210,20.437,15.838
220,20.931,16.8
230,21.362,17.741
240,21.762,18.659
250,22.114,19.554
260,22.433,20.428
270,22.773,21.281
280,23.079,22.114
290,23.361,22.929
298.15,23.587,23.58
''' ),
    'shaw1971_table1.csv' : ( *SHAW, '''\
# Shaw and Muhlestein, Phys. Rev. B 4 (1971) 969, Table I (p. 973): force
# constants Phi^s_ab (10^3 dyn/cm) of the fourth neighbour Born-von Karman
# model of chromium fitted to the phonons measured at room temperature
# (about 300 K), columns the neighbour shells 1 to 4 (atoms at a/2 (1,1,1),
# (2,0,0), (2,2,0), (3,1,1)). An entry such as "Phi_xx" is printed as the
# symbol: equal to that component of the same column.
component,shell1,shell2,shell3,shell4
Phi_xx,13.526,35.915,2.042,-1.257
Phi_yy,Phi_xx,-1.564,Phi_xx,0.432
Phi_zz,Phi_xx,Phi_yy,-0.050,Phi_yy
Phi_xy,6.487,0.0,2.871,0.007
Phi_xz,Phi_xy,0.0,0.0,Phi_xy
Phi_yz,Phi_xy,0.0,0.0,0.516
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Cr in EXFOR (see README.md for the search).
EXFOR = [ '30311002', '30468002', '32927002', '20813008' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Cr_sg229.ncmat' )
    fetch.cod_cif( p, 9008531, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 5000220, note = 'Swanson et al. 1955, NBS Circular 539' )
    fetch.mp_cif( p, 90, note = 'DFT' )
    fetch.janaf( p, 'Cr-002', note = 'Cp and S of crystalline Cr' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
