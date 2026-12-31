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
# structures compared, the phonons of phonondb and of the Materials Project,
# and the heat capacity from the NIST-JANAF tables. And (TABLES) the
# displacement parameters of Dickens et al. 1982, transcribed.

from ncdataprep import fetch

DICKENS = ( '10.1088/0022-3719/15/19/006',
            'M. H. Dickens, W. Hayes, M. T. Hutchings and C. Smith, J. Phys.'
            ' C 15 (1982) 4043' )

TABLES = {
    'dickens1982_table3.csv' : ( *DICKENS, '''\
# M. H. Dickens, W. Hayes, M. T. Hutchings and C. Smith, J. Phys. C 15
# (1982) 4043, Table 3 (p. 4051): parameters of the models of the disordered
# structure giving the best fit at each temperature, single crystal neutron
# diffraction (cylinder of about 1.5 mm diameter along [110], Czochralski
# grown, Harwell Mk VI and ILL D8), extinction and TDS corrected. B in Aa^2
# (msd = B/(8 pi^2)), -B_F_AN times 1e3 (anharmonic term of F), D% the
# fraction of F displaced from the regular sites, x and y the positions of
# the interstitial sites, B_F^R and B_F^I those of F on them, e the
# extinction parameter. Model I (298 and 473 K) has no disorder. '-' is a
# rule as printed, '+' marks B_F^I held equal to B_F^R. Errors in units of
# the last digits, as printed. The superionic transition is taken as 711 K.
T (K),B_Pb (A^2),B_Pb err,B_F (A^2),B_F err,-B_F_AN x 10^3,-B_F_AN err,\
D%,D% err,x,x err,B_F^R (A^2),B_F^R err,y,y err,B_F^I (A^2),B_F^I err,e,\
e err,Model,unsure
298,0.99,3,1.64,4,0.76,17,0,,-,,-,,-,,-,,0.017,1,I,0
473,1.96,5,3.38,8,2.4,5,0,,-,,-,,-,,-,,0.086,11,I,0
573,2.44,2,4.32,5,4.3,3,1.4,5,0.5,,4.2,,-,,-,,0.078,3,III,0
623,2.55,1,4.60,4,4.7,2,9.1,4,0.32,,3.7,3,0.06,1,3.7+,,0.052,2,VI,0
673,3.35,2,5.72,2,7.8,7,20.2,6,0.34,,7.6,5,0.10,1,7.6+,,0.072,5,VI,0
723,4.27,3,6.98,14,13.0,8,30.3,6,0.35,,10.4,9,0.09,1,10.4+,,0.091,7,VI,0
773,4.88,2,7.79,18,13.7,14,34.7,16,0.36,1,11.0,8,0.08,1,11.0+,,0.10,1,VI,0
823,4.98,4,8.09,14,14.1,17,29.0,12,0.37,1,10.1,10,0.07,1,9.7,19,0.15,2,VI,0
873,5.51,7,8.87,29,20.8,38,31.5,19,0.37,1,8.5,13,0.08,1,11.0,27,0.30,5,VII,0
923,6.35,7,9.17,34,16.4,32,40.7,23,0.36,1,10.4,10,0.07,1,15.2,37,0.45,5,VII,0
973,6.90,10,9.66,48,13.5,39,45.0,27,0.37,1,14.4,20,0.05,3,19.8,62,0.46,9,VI,0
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
    fetch.upstream_ncmat( p, 'PbF2-beta_sg225_BetaLeadFlouride.ncmat' )
    fetch.cod_cif( p, 9014557, note = ( 'Achary and Tyagi 2005, synthetic '
                                        'beta-PbF2, used' ) )
    fetch.cod_cif( p, 9015789, note = ( 'Mills et al. 2011, natural '
                                        'fluorocronite, cited by the old '
                                        'file' ) )
    fetch.cod_cif( p, 9009027, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 1530196, note = 'Koto et al. 1980' )
    fetch.mp_cif( p, 315, note = 'DFT' )
    fetch.phonondb( p, 315, 'acc82c86-f753-41e8-8e9a-628b2f7b91b3' )
    fetch.mp_phonon_dos( p, 315, note = 'total phonon DOS' )
    fetch.janaf( p, 'F-092', note = 'Cp and S of beta-PbF2, per mol of PbF2' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
