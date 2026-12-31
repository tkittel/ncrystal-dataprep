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
# structures compared, the phonons of MgH2 in phonondb, and tables of
# publications (transcribed as printed, in CSV files).

from ncdataprep import fetch

BORTZ = ( '10.1016/S0925-8388(99)00028-6',
          'M. Bortz, B. Bertheville, G. Boettger and K. Yvon, J. Alloys Compd.'
          ' 287 (1999) L4' )

TABLES = {
    'bortz1999_table1.csv' : ( *BORTZ, '''\
# Bortz et al., J. Alloys Compd. 287 (1999) L4, Table 1 (p. L5): cells (Aa),
# positions and Biso (Aa^2) of gamma-MgD2 and alpha-MgD2 at 260 K, neutron
# powder diffraction (D1A, ILL, 1.911 Aa) of one sample of about equal parts
# of both phases with traces of MgO, refined together (Rp 12.1, Rwp 10.5,
# chi2 2.8, p. L5). Cell, space group and R values of each phase repeated on
# each of its rows, b = a of alpha-MgD2 by symmetry (not printed). Errors
# (sd) as printed in parentheses, in the units of the value. Columns as
# printed (without spaces), unsure (0: read without doubt).
phase,space_group(no.),Z,a,sd_a,b,sd_b,c,sd_c,atom,site,x/a,sd_x,y/b,sd_y,z/c,sd_z,Biso,sd_Biso,R_Bragg_%,R_F_%,unsure
gamma-MgD2,Pbcn(60),4,4.5051,0.0002,5.4197,0.0002,4.9168,0.0002,Mg,4c,0,,0.3313,0.0006,0.25,,0.18,0.06,4.0,3.4,0
gamma-MgD2,Pbcn(60),4,4.5051,0.0002,5.4197,0.0002,4.9168,0.0002,D,8d,0.2727,0.0005,0.1089,0.0004,0.0794,0.0004,1.30,0.06,4.0,3.4,0
alpha-MgD2,P42/mnm(136),2,4.5010,0.0001,4.5010,0.0001,3.0100,0.0001,Mg,2a,0,,0,,0,,0.56,0.05,4.3,2.9,0
alpha-MgD2,P42/mnm(136),2,4.5010,0.0001,4.5010,0.0001,3.0100,0.0001,D,4f,0.3040,0.0002,x,,0,,1.69,0.04,4.3,2.9,0
''' ),
    'bortz1999_table2.csv' : ( *BORTZ, '''\
# Bortz et al., J. Alloys Compd. 287 (1999) L4, Table 2 (p. L5): distances
# (Aa) and angles (degrees) of gamma-MgD2 and alpha-MgD2 at 260 K, around Mg
# and around D. Angles fixed by symmetry have no error. Columns: phase,
# central atom, neighbours or angle, value, error (sd), unsure (0: read
# without doubt).
phase,central atom,neighbour or angle,value,sd,unsure
gamma-MgD2,Mg,2 D,1.915,0.003,0
gamma-MgD2,Mg,2 D,1.943,0.003,0
gamma-MgD2,Mg,2 D,2.004,0.003,0
gamma-MgD2,Mg,D-Mg-D,101.9,0.1,0
gamma-MgD2,Mg,D-Mg-D,97.6,0.1,0
gamma-MgD2,Mg,D-Mg-D,94.5,0.1,0
gamma-MgD2,Mg,D-Mg-D,169.7,0.1,0
gamma-MgD2,Mg,D-Mg-D,87.8,0.1,0
gamma-MgD2,D,Mg,1.915,0.003,0
gamma-MgD2,D,Mg,1.943,0.003,0
gamma-MgD2,D,Mg,2.004,0.003,0
gamma-MgD2,D,D,2.489,0.003,0
alpha-MgD2,Mg,2 D,1.9351,0.0009,0
alpha-MgD2,Mg,4 D,1.9549,0.0006,0
alpha-MgD2,Mg,D-Mg-D,90.0,,0
alpha-MgD2,Mg,D-Mg-D,180.0,,0
alpha-MgD2,D,Mg,1.9351,0.0009,0
alpha-MgD2,D,2 Mg,1.9549,0.0006,0
alpha-MgD2,D,D,2.495,0.001,0
''' ),
    'kohlmann2008_table1.csv' : ( '10.1524/zkri.2008.1126', (
        'H. Kohlmann, Y. Zhao, M. F. Nicol and J. McClure, Z. Kristallogr.'
        ' 223 (2008) 706' ), '''\
# Kohlmann et al., Z. Kristallogr. 223 (2008) 706, Table 1 (p. 707): cell
# (pm), x of D and distances (pm) of alpha-MgD2 at room temperature and four
# pressures (GPa, 10^-4 is ambient), time-of-flight neutron powder
# diffraction (HIPD, LANSCE) in a Paris-Edinburgh cell, P42/mnm, Mg at 2a
# (0, 0, 0), D at 4f (x, x, 0). Multiplicities of the distances in the row
# labels. Errors (sd) as printed in parentheses, in the units of the value.
# Columns: parameter, value and error at each pressure, unsure (0: read
# without doubt).
parameter,col1,sd_col1,col2,sd_col2,col3,sd_col3,col4,sd_col4,unsure
p/GPa,10^-4,,3.91,,6.07,,9.33,,0
a(MgD2)/pm,450.75,0.04,439.2,0.2,433.8,0.4,424,1,0
c(MgD2)/pm,301.49,0.04,296.2,0.2,293.6,0.4,290,1,0
DeltaV/V0,0,,-0.0674,,-0.0981,,-0.1493,,0
x(D),0.3056,0.0005,0.294,0.001,0.282,0.003,,,0
d(Mg-D_equatorial)/pm (x4),195.1,0.1,195.7,0.3,199,1,,,0
d(Mg-D_apical)/pm (x2),194.8,0.2,182.6,0.4,173,1,,,0
d(Deq-Deq)/pm (first),301.5,0.1,296.2,0.2,293.6,0.4,,,0
d(Deq-Deq)/pm (second),247.8,0.3,255.9,0.6,268,2,,,0
d(Deq-Dap)/pm,275.7,0.3,267.7,0.5,263,2,,,0
R_P,0.023,,0.026,,0.024,,0.025,,0
R_WP,0.036,,0.042,,0.038,,0.037,,0
chi^2,1.29,,1.08,,1.07,,1.08,,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgD2_sg136_MagnesiumDeuteride.ncmat' )
    fetch.cod_cif( p, 2310994, note = 'Zachariasen et al. 1963, used' )
    fetch.cod_cif( p, 2310000, note = ( 'Zachariasen et al. 1963, with the '
                                        'cell of MgH2, used before' ) )
    fetch.cod_cif( p, 4124639, note = 'MgH2, Ellinger et al. 1955' )
    fetch.mp_cif( p, 23710, note = 'MgH2, DFT' )
    fetch.phonondb( p, 23710, '2cb18663-55e1-413f-8819-63887550d29f',
                    note = 'MgH2' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
