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
# printed, in CSV files), and the provenance of points digitised from a
# figure. No phonons from DFT are used (see README.md).

import json

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
ARBLASTER = ( '10.1007/s11669-016-0514-7', (
    'J. W. Arblaster, J. Phase Equilib. Diffus. 38 (2017) 51' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row V: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
V,0.55(3),0.145(4),358(10)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row V (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (o), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
V,50.942,8.10,389,5.424,3.845,1.655,0.506,0.58(2),0.55(3)
''' ),
    'arblaster2017_table17.csv' : ( *ARBLASTER, '''\
# Arblaster, "Thermodynamic properties of vanadium",
# J. Phase Equilib. Diffus. 38 (2017) 51,
# Table 17 (p. 59): heat capacity Cp and entropy S of vanadium (J/(K mol)),
# the selected values including the electronic part. Columns T, Cp
# and S of the table (the others left out), copied from the text of
# the PDF of the publisher.
T_K,Cp,S
6,0.0647,0.0603
10,0.131,0.107
15,0.272,0.185
20,0.501,0.292
25,0.827,0.437
30,1.245,0.623
40,2.402,1.129
50,4.064,1.833
60,6.215,2.761
70,8.280,3.876
80,10.166,5.107
90,11.884,6.405
100,13.440,7.739
110,14.845,9.087
120,16.107,10.434
130,17.236,11.769
140,18.241,13.084
150,19.130,14.373
160,19.913,15.633
170,20.599,16.862
180,21.196,18.056
190,21.714,19.217
200,22.086,20.340
210,22.427,21.426
220,22.729,22.476
230,23.000,23.492
240,23.244,24.477
250,23.466,25.430
260,23.672,26.354
270,23.866,27.251
280,24.053,28.123
290,24.238,28.970
298.15,24.390,29.644
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

def digitised( p ):
    # Points digitised once from a figure (see the header of the file).
    doi = '10.1103/PhysRevB.78.020301'
    f = p.add( 'bosak2008_fig2a.csv', origin = 'A. Bosak, M. Hoesch, D.'
               ' Antonangeli, D. L. Farber, I. Fischer and M. Krisch, Phys.'
               ' Rev. B 78 (2008) 020301(R)', url = f'https://doi.org/{doi}',
               doi = doi, terms = 'publication-values',
               retrieved = '2027-01-01', note = 'points digitised from Fig.'
               ' 2(a) (marker centres extracted from the vector graphics of'
               ' the PDF by a script), see the header of the file' )
    assert f.exists(), f

# Total cross sections of V in EXFOR (see README.md for the search).
EXFOR = [ '40294002', '11663002', '11653002', '20369004', '12840002',
          '11652002', '11634003', '21278002', '20965003', '22241012' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'V_sg229.ncmat' )
    fetch.cod_cif( p, 9008557, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 9012770, note = 'James and Straumanis 1960, 298K' )
    fetch.mp_cif( p, 146, note = 'DFT' )
    fetch.janaf( p, 'V-002', note = 'Cp and S of crystalline V' )
    fetch.exfor( p, EXFOR )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
