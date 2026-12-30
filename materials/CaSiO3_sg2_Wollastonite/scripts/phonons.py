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

# Phonons of wollastonite-1A from the force constants of the Materials
# Project (mp-4429, VASP and pheasy, with the Born effective charges of the
# same calculation, applied by phonons.load_mp): VDOS per element and per
# principal axis of the displacements of each site, and the displacements
# (uij) at 293K of the sites of Ohashi 1984 (scripts/produce.py), which the
# relaxed structure matches within 0.06Aa. Also the VDOS per element of
# phonondb for wollastonite-2M (mp-5733, PBEsol), for comparison.

import json

import NCrystal as NC
from produce import cell, element, ohashi

from ncdataprep import matutils, phonons

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load_mp( inp / 'mp-4429_force_constants.json.xz' )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 2 )
    c.set_atomsites( [ ( element( lbl ), *p )
                       for lbl, p in ohashi.items() ] )
    for el in ( 'Ca', 'Si', 'O' ):
        c.set_dyninfo_debyetemp( el, 500 )
    rot, shift = phonons.match_setting( ph, c.load( 'comp=bragg' ).info )
    # Fewer q-points for the element curves than by default (30 atoms, P-1:
    # the default needs too much memory).
    res = phonons.analyse( ph, temperature = 293.0, sites = ohashi,
                           rotation = rot, shift = shift, dos_qmax = 4e5 )
    phonons.write_curves( out / 'vdos_mp.txt', res,
                          'Wollastonite-1A from the force constants of '
                          'mp-4429 (Materials Project, pheasy)' )
    del res['curves']
    ph = phonons.load( inp / 'phonondb_mp-5733_phonopy_params.yaml.xz' )
    r = phonons.analyse( ph, temperature = 293.0, sites = {},
                         dos_qmax = 4e5 )
    phonons.write_curves( out / 'vdos_phonondb_2M.txt', r,
                          'Wollastonite-2M from phonondb mp-5733 (PBEsol)' )
    res['phonondb_mp-5733'] = { k : r[k] for k in (
        'mesh', 'n_imaginary', 'min_frequency_THz', 'elements' ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
