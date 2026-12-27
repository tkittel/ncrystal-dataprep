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
ARBLASTER = ( '10.1007/s11669-017-0557-4', (
    'J. W. Arblaster, J. Phase Equilib. Diffus. 38 (2017) 707' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Nb: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Nb,0.49(2),0.136(2),285(3)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Nb (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (z), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Nb,92.906,6.50,312,3.668,3.544,1.637,0.511,0.45(1),0.49(2)
''' ),
    'arblaster2017_table15.csv' : ( *ARBLASTER, '''\
# Arblaster, "Thermodynamic properties of niobium",
# J. Phase Equilib. Diffus. 38 (2017) 707,
# Table 15: heat capacity Cp and entropy S of niobium (J/(K mol)),
# the selected values including the electronic part. Columns T, Cp
# and S of the table (the others left out), copied from the text of
# the PDF of the publisher.
T_K,Cp,S
10,0.223,0.124
15,0.517,0.264
20,0.974,0.468
25,1.718,0.761
30,2.694,1.157
40,5.118,2.252
50,7.798,3.682
60,10.373,5.335
70,12.643,7.109
80,14.544,8.926
90,16.089,10.731
100,17.377,12.495
110,18.447,14.203
120,19.339,15.847
130,20.094,17.426
140,20.698,18.938
150,21.222,20.384
160,21.678,21.768
170,22.073,23.095
180,22.420,24.366
190,22.727,25.587
200,23.004,26.760
210,23.254,27.888
220,23.473,28.975
230,23.665,30.023
240,23.834,31.034
250,23.980,32.010
260,24.109,32.953
270,24.222,33.865
280,24.322,34.748
290,24.412,35.603
298.15,24.481,36.280
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Nb in EXFOR (see README.md for the search).
EXFOR = [ '30591002', '30591003', '30591004', '11751005', '11751021',
          '10404006', '31668002', '23605002', '23605003' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Nb_sg229.ncmat' )
    fetch.cod_cif( p, 9008546, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 1539041, note = 'Roberge 1975' )
    fetch.mp_cif( p, 75, note = 'DFT' )
    fetch.janaf( p, 'Nb-002', note = 'Cp and S of crystalline Nb' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
