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


# Phonons of KOH in phonondb (PBEsol, with Born charges): for the ordered
# DFT structure (mp-626716, sites below: its positions, in the cell of
# Ibers et al. 1960), VDOS per element and per principal axis of the
# displacements of each site, and the displacements (uij) at 293K. For the
# antiferroelectric low temperature phase (mp-642817), VDOS per element,
# for comparison. phonondb has another origin and hand than the setting
# used here (found by phonons.match_setting), and its own cell (beta 111
# instead of 103.6 degrees): the uij are given relative to its lattice
# vectors.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

sites = { 'K' : ( .1428, .2583, .2780 ), 'O' : ( .3861, .2395, .7943 ),
          'H' : ( .4666, .4016, .9362 ) }
cell = { 'a' : 3.95, 'b' : 4.00, 'c' : 5.73, 'alpha' : 90, 'beta' : 103.6,
         'gamma' : 90 }

def main():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '4:b' )
    c.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-626716_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'KOH from phonondb mp-626716 (PBEsol)' )
    del res['curves']
    ph = phonons.load( inp / 'phonondb_mp-642817_phonopy_params.yaml.xz' )
    afe = phonons.analyse( ph, temperature = 293.0, sites = {} )
    phonons.write_curves( out / 'vdos_phonondb_mp-642817.txt', afe,
                          'KOH from phonondb mp-642817 (PBEsol)' )
    del afe['curves']
    res['mp-642817'] = afe
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
