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




# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the structures compared, the phonons of phonondb and of the Materials
# Project (VDOS candidates and uij), EXFOR total cross sections of Zn and of
# MgF2 (checks of the element data), and tables of publications (transcribed
# as printed, in CSV files).

from ncdataprep import fetch

rimai = """\
# D. S. Rimai, Phys. Rev. B 16 (1977) 4069, abstract: elastic constants of
# single crystal ZnF2 at room temperature and 1 bar (pulse superposition),
# in units of 1e11 dyn/cm2 (10 GPa).
Cij,value_1e11_dyn_per_cm2
C11,12.55
C12,9.18
C13,8.30
C33,19.22
C44,3.95
C66,8.07
"""


def transcribed( p ):
    # Tables transcribed from publications (independent transcriptions,
    # checked against the page), placed in input/ by hand.
    for fn, origin, doi, what in (
            ( 'porto1967_table1.csv', 'S. P. S. Porto, P. A. Fleury and T. C. '
              'Damen, Phys. Rev. 154 (1967) 522', '10.1103/PhysRev.154.522',
              'Table I' ),
            ( 'stout1955_table1.csv', 'J. W. Stout and E. Catalano, J. Chem. '
              'Phys. 23 (1955) 2013', '10.1063/1.1740657', 'Table I' ),
            ( 'stout1955_table2.csv', 'J. W. Stout and E. Catalano, J. Chem. '
              'Phys. 23 (1955) 2013', '10.1063/1.1740657', 'Table II' ) ):
        f = p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
                   doi = doi, terms = 'publication-values',
                   retrieved = '2026-12-24',
                   note = f'values transcribed from {what}' )
        assert f.exists(), f

def abstracts( p ):
    # Values given in abstracts of publications (typed from the abstract).
    for fn, text, origin, doi in (
            ( 'rimai1977_abstract.csv', rimai, 'D. S. Rimai, Phys. Rev. B 16 '
              '(1977) 4069', '10.1103/PhysRevB.16.4069' ), ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values given in the abstract' ).write_text( text )

STEINER = ( '10.1103/PhysRevB.50.13355',
            'M. Steiner, W. Potzel, M. Koefferlein, H. Karzel, W. Schiessl, G.'
            ' M. Kalvius, D. W. Mitchell, N. Sahoo, H. H. Klauss, T. P. Das,'
            ' R. S. Feigelson and G. Schmidt, Phys. Rev. B 50 (1994) 13355' )

TABLES = {
    'steiner1994_table3.csv' : ( *STEINER, '''\
# M. Steiner et al., Phys. Rev. B 50 (1994) 13355, Table III (p. 13359):
# Lamb-Moessbauer factors f (%) of the 93.31 keV resonance of 67Zn in ZnF2.
# f_pow: powder absorber (their earlier work, ref. 12). fx, fy, fz
# measured on single crystals at 4.2 K along the principal axes of the
# electric field gradient at Zn (x along c, y and z in the ab plane, which
# of [110] and [1-10] each is is not fixed by the data), <f> the average
# over all directions. -Sc: centre shift (um/s) relative to its value at
# 4.2 K. Calculated: shell model (of Benoit and Giordano 1988), -S_SOD the
# second order Doppler shift relative to 4.2 K (-80.47 um/s there).
# Statistical errors only, in units of the last digit.
T(K),f_pow(%),f_pow_esd,fx_exp(%),fx_esd,fy_exp(%),fy_esd,fz_exp(%),fz_esd,\
<f_exp>(%),<f_exp>_esd,-Sc(um/s),-Sc_esd,fx_calc(%),fy_calc(%),fz_calc(%),<f_calc>(%),-S_SOD_calc(um/s),\
unsure
4.2,1.23,7,2.4,1,2.3,2,1.4,2,2.01,10,0.0,,2.98,1.74,1.03,1.81,0.0,0
20.0,1.09,8,,,,,,,,,-0.07,21,2.82,1.63,0.96,1.70,0.065,0
30.1,1.02,8,,,,,,,,,0.72,21,2.58,1.46,0.84,1.53,0.422,0
40.4,0.75,6,,,,,,,,,1.63,21,2.25,1.22,0.67,1.28,1.32,0
55.3,0.46,4,,,,,,,,,3.86,22,1.70,0.83,0.41,0.89,3.71,0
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
    fetch.upstream_ncmat( p, 'ZnF2_sg136_ZincFlouride.ncmat' )
    fetch.cod_cif( p, 9007539, note = ( 'Baur and Khan 1971 (via AMCSD), '
                                        'the structure of the data file' ) )
    fetch.cod_cif( p, 2103615, note = ( "O'Toole and Streltsov 2001, "
                                        'synchrotron X-ray, 293 K, uij' ) )
    fetch.cod_cif( p, 9009079, note = 'Wyckoff 1963' )
    fetch.phonondb( p, 1873, 'e9b6a153-cb57-4617-9c5d-51f828920c87' )
    fetch.mp_cif( p, 1873, note = 'DFT' )
    fetch.mp_force_constants( p, 1873, note = ( 'DFT (VASP, pheasy), at '
                                                'its relaxed cell, VDOS '
                                                'candidate' ) )
    fetch.mp_born( p, 1873 )
    fetch.exfor( p, [ '21980010' ], note = ( 'Koester et al. 1985, Zn metal '
                                             'and compounds, per Zn atom' ) )
    fetch.exfor( p, [ '20602017' ], note = 'Dilg et al. 1974, Zn metal' )
    fetch.exfor( p, [ '21660011' ], note = ( 'Koester et al. 1979, MgF2 '
                                             'powder' ) )
    transcribed( p )
    abstracts( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
