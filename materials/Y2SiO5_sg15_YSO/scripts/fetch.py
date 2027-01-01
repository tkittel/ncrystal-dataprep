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
# structures compared (Maksimov et al. 1970 for the cell), the phonons of
# phonondb (positions and uij), its files of 2018-04-17 (those of the VDOS
# curves of NCrystal 4.4.6, kept by the WMD group), the phonon DOS of the
# Materials Project, and the heat capacity of Serrano et al. 2026 traced
# from their figure (scripts/serrano_fig2.py). Also the tables of
# publications used (transcribed as printed). NIST-JANAF has no table of
# Y2SiO5, and EXFOR no measurements of it (see README.md).

import serrano_fig2

from ncdataprep import fetch

LEONYUK = ( '10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2',
            'N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175' )
SUN = ( '10.1016/j.jeurceramsoc.2008.07.026',
        'Z. Sun, M. Li and Y. Zhou, J. Eur. Ceram. Soc. 29 (2009) 551' )

TABLES = {
    'leonyuk1999_table4.csv' : ( *LEONYUK, '''\
# Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175, Table 4 (p. 1179):
# cell of Cr:Y2SiO5 at room temperature (single crystal X-ray), space group
# B2/b, lengths in Aa, angles in degrees, volume in Aa^3, errors as printed.
a,b,c,alpha,beta,gamma,V
14.371(3),10.388(3),6.710(4),90,90,122.17(4),848(1)
''' ),
    'leonyuk1999_table5.csv' : ( *LEONYUK, '''\
# Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175, Table 5 (p. 1179):
# fractional coordinates (B2/b) and Beq (Aa^2) of Cr:Y2SiO5, digits and
# errors as printed. Two misprints, fixed by scripts/plots.py: y of Y(1)
# is printed .3458 (.03458 gives the distances of their Table 6), and the
# Beq column has lost its leading decimal points (39 for 0.39, 7 for 0.7).
site,x,x_err,y,y_err,z,z_err,Beq,Beq_err
Y1,.46301,7,.3458,8,.7449,1,39,1
Y2,.35843,7,.16502,9,.3772,1,42,2
Si,.3185,2,.1925,3,.9102,4,38,5
O1,.4826,5,.1031,6,.4032,9,36,13
O2,.3806,6,.1801,7,.7150,11,7,2
O3,.2040,5,.1751,7,.8538,10,6,1
O4,.2996,6,.0636,8,.0662,9,7,1
O5,.0887,6,.1410,7,.4998,11,8,2
''' ),
    'sun2009_eq4.csv' : ( *SUN, '''\
# Sun, Li and Zhou, J. Eur. Ceram. Soc. 29 (2009) 551, Eq. (4) (p. 554):
# fit to their Cp of Y2SiO5 (laser flash, about 470 to 1170K, points only
# in Fig. 4), Cp = A + B T + C / T^2 in J/(mol K) per mol of Y2SiO5.
A,B,C
177.48,29.68e-3,-59.2e5
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y2SiO5_sg15_YSO.ncmat' )
    fetch.cod_cif( p, 1542007, note = 'Maksimov et al. 1970, cell used' )
    fetch.cod_cif( p, 1001838, note = ( 'Michel et al. 1967, cell 3.8% '
                                        'larger, poor Si-O distances' ) )
    fetch.mp_cif( p, 3520, note = ( 'DFT, relaxation of the Materials '
                                    'Project (V=858.4Aa^3, NCrystal 4.4.6 '
                                    'has one with 890.0Aa^3)' ) )
    fetch.phonondb( p, 3520, '941d3c98-49cb-4c0f-84f0-6d7b6292752b',
                    note = 'positions and uij used' )
    phonondb_2018( p, '3520-y2sio5-c2-c-15', 'source of the VDOS curves of '
                   'NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.mp_phonon_dos( p, 3520, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    serrano_fig2.serrano( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
