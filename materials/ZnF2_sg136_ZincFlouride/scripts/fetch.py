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

steiner = """\
# M. Steiner et al., Phys. Rev. B 50 (1994) 13355, abstract: anisotropy of
# the Lamb-Moessbauer factor of the 93.31 keV resonance of 67Zn in ZnF2
# single crystals, measured between 1.1 and 4.2 K, in percent, along the
# principal axes x, y, z of the electric field gradient at Zn (z normal to
# the c axis).
axis,f_percent,f_err_percent
x,2.4,0.1
y,2.3,0.2
z,1.4,0.2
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
              '(1977) 4069', '10.1103/PhysRevB.16.4069' ),
            ( 'steiner1994_abstract.csv', steiner, 'M. Steiner, W. Potzel, M. '
              'Koefferlein et al., Phys. Rev. B 50 (1994) 13355',
              '10.1103/PhysRevB.50.13355' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values given in the abstract' ).write_text( text )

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
    p.write()

if __name__ == '__main__':
    main()
