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



# Phonons of SrH2 from phonondb (mp-23714, PBEsol, with Born charges) and
# from the force constants of the Materials Project (mp-23714, VASP and
# pheasy, without Born charges): VDOS per element and per principal axis of
# the displacements of each site, the displacements (uij) at 293K and the
# frequencies at Gamma. Also, with the mass of deuterium for H, the msd and
# uij at the temperatures of the measurements of SrD2 (293 and 298K), and the
# VDOS curves of SrD2. Sites in the setting of Verbraeken et al. 2009 (COD
# 7200688), with its labels: H1 has four Sr neighbours (D1 there), H2 five
# (D2 there).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 6.3673, 'b' : 3.86291, 'c' : 7.30892, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Sr' : ( 0.2399, 0.25, 0.11074 ), 'H1' : ( 0.3542, 0.25, 0.4265 ),
          'H2' : ( 0.9742, 0.25, 0.678 ) }
temps_d = ( 293.0, 298.0 )

def element( lbl ):
    return lbl.rstrip( '12' )

def info():
    # The structure of COD 7200688, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '62:abc' )
    c.set_atomsites( [ ( element( lbl ), *p ) for lbl, p in sites.items() ] )
    for el in ( 'Sr', 'H' ):
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( key, masses = None ):
    inp = matutils.subdir( 'input' )
    if key == 'phonondb':
        return phonons.load( inp / 'phonondb_mp-23714_phonopy_params.yaml.xz',
                             masses = masses )
    return phonons.load_mp( inp / 'mp-23714_force_constants.json.xz',
                            masses = masses )

def setting( ph ):
    # The cell of the sites (rows, in the cartesian axes of phonopy: the cell
    # of phonopy times the rotation of phonons.match_setting) and the shift
    # for phonons.analyse. The cell of the Materials Project has a along y
    # and b along x, and its match has a flipped.
    rot, shift = phonons.match_setting( ph, info() )
    return ( ph.unitcell.cell.T @ rot ).T, shift, rot

def gamma( ph ):
    # Frequencies (THz) at Gamma, as the limit along a*, b* and c* (with the
    # non-analytic term of phonondb, the LO modes of each direction split
    # off).
    ph.run_qpoints( [ [ 1e-4, 0, 0 ], [ 0, 1e-4, 0 ], [ 0, 0, 1e-4 ] ] )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def deuterated( key, cell, shift, out ):
    # With the mass of D for H: msd per element and uij (CIF convention,
    # setting of COD 7200688) per site at temps_d, and the VDOS curves at
    # the last (written to vdos_<key>_D.txt).
    ph = load( key, masses = { 'H' : phonons.MASS_D } )
    res = {}
    for t in temps_d:
        last = t == temps_d[-1]
        r = phonons.analyse( ph, temperature = t, sites = sites,
                             cell = cell, shift = shift,
                             labels = { 'H' : 'D' },
                             dos_qmax = 1e6 if last else 1 )
        if last:
            phonons.write_curves( out / f'vdos_{key}_D.txt', r,
                                  f'SrD2 from the force constants of {key}'
                                  ' mp-23714, with the mass of D for H' )
        res[f'{t:g}'] = { 'elements' : { k : v['msd'] for k, v
                                         in r['elements'].items() },
                          'sites' : { k : v['uij'] for k, v
                                      in r['sites'].items() } }
    return res

def main():
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, title in (
            ( 'phonondb', 'SrH2 from phonondb mp-23714 (PBEsol, with Born'
              ' charges)' ),
            ( 'mp', 'SrH2 from the force constants of mp-23714 (Materials'
              ' Project, pheasy)' ) ):
        ph = load( key )
        cell, shift, rot = setting( ph )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             cell = cell, shift = shift, dos_qmax = 1e6 )
        r['cell'] = ph.unitcell.cell.round( 5 ).tolist()
        r['cell_lengths'] = np.linalg.norm( ph.unitcell.cell, axis = 1
                                            ).round( 5 ).tolist()
        r['rotation'] = rot.tolist()
        r['shift'] = [ round( float( x ), 5 ) for x in shift ]
        r['gamma_THz'] = gamma( load( key ) )
        r['deuterated'] = deuterated( key, cell, shift, out )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
