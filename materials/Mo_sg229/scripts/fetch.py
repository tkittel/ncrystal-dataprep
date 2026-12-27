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
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Mo: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Mo,0.25(2),0.098(4),388(15)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Mo (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (aa), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Mo,95.94,7.96,382,1.841,2.607,1.461,0.578,0.220(7),0.25(2)
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Mo in EXFOR (see README.md for the search).
EXFOR = [ '30413002', '21278015', '21376005', '31594002', '11915002',
          '30795002', '31603002' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Mo_sg229.ncmat' )
    fetch.cod_cif( p, 9008543, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 9012432, note = 'Jette and Foote 1935, 298K' )
    fetch.mp_cif( p, 129, note = 'DFT' )
    fetch.janaf( p, 'Mo-002', note = 'Cp and S of crystalline Mo' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
