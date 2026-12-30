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



# Phonons of Na2Ca3Al2F14 from phonondb (mp-555730, PBEsol, conventional cell
# of 84 atoms as supercell, no Born charges) and from the force constants of
# the Materials Project (mp-555730, VASP and pheasy, 2x2x2 supercell of the
# primitive cell of 42 atoms, with the Born effective charges of the same
# calculation, applied by phonons.load_mp): VDOS per element and
# per principal axis of the displacements of each site, the displacements
# (uij) at 293K, and the frequencies at Gamma. The sites are those of
# Courbion and Ferey 1988 (COD 1000236), found in the cells of phonopy in
# their setting (other origin, possibly other hand), also for the primitive
# cell of the Materials Project (through its conventional cell).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

# Courbion and Ferey 1988 (COD 1000236), I2_13 in the standard setting:
a = 10.257
sites = { 'Ca' : ( 0.4667, 0.0, 0.25 ), 'Al' : ( 0.2482, 0.2482, 0.2482 ),
          'Na' : ( 0.0847, 0.0847, 0.0847 ),
          'F1' : ( 0.1387, 0.3062, 0.1206 ),
          'F2' : ( 0.3640, 0.3627, 0.1873 ),
          'F3' : ( 0.4614, 0.4614, 0.4614 ) }

def info():
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 199 )
    c.set_atomsites( [ ( lbl.rstrip( '123' ), *p )
                       for lbl, p in sites.items() ] )
    for el in ( 'Ca', 'Al', 'Na', 'F' ):
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

class _Conventional:
    # The atoms of a phonopy object with a primitive body centred cell, in
    # the conventional cubic cell (for phonons.match_setting).
    def __init__( self, ph ):
        from phonopy.structure.atoms import PhonopyAtoms
        P = ph.primitive.cell
        self.cell = np.abs( P ).max() * 2 * np.eye( 3 )
        pos = np.concatenate( [ ph.primitive.positions,
                                ph.primitive.positions + 0.5
                                * self.cell.sum( axis = 0 ) ] )
        self.unitcell = PhonopyAtoms(
            symbols = list( ph.primitive.symbols ) * 2, cell = self.cell,
            scaled_positions = ( pos @ np.linalg.inv( self.cell ) ) % 1.0 )

def gamma( ph ):
    # Frequencies (THz) at Gamma, without the acoustic modes.
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    f = np.sort( ph.qpoints.frequencies[0] )[3:]
    return [ round( float( x ), 3 ) for x in f ]

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    nc = info()
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-555730_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-555730_force_constants.json.xz' ) ) ):
        if len( ph.unitcell ) == 84:
            rot, shift = phonons.match_setting( ph, nc )
            kw = {}
        else:
            conv = _Conventional( ph )
            rot, shift = phonons.match_setting( conv, nc )
            kw = { 'cell' : conv.cell,
                   'shift' : np.linalg.solve( ph.unitcell.cell.T,
                                              conv.cell.T @ shift ) }
            kw['shift'] = kw['shift'] - np.round( kw['shift'] )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             rotation = rot, **( kw or { 'shift' : shift } ) )
        r['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                         'shift' : shift.round( 5 ).tolist() }
        r['a'] = round( float( np.linalg.norm( ph.primitive.cell[0] )
                               * 2 / np.sqrt( 3 ) ), 5 )
        r['gamma'] = gamma( ph )
        res[key] = r
    for key, title in ( ( 'phonondb', 'Na2Ca3Al2F14 from phonondb mp-555730 '
                          '(PBEsol)' ),
                        ( 'mp', 'Na2Ca3Al2F14 from the force constants of '
                          'mp-555730 (Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
