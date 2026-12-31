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


# Phonons of aragonite from phonondb (mp-4626, PBEsol) and from the force
# constants of the Materials Project (mp-4626, VASP and pheasy): VDOS
# per element and per principal axis of the displacements of each site, and
# the displacements (uij) at 293K, in the setting of Antao and Hassan (2009,
# Pmcn).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 4.96062, 'b' : 7.97006, 'c' : 5.74181, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Ca' : ( 0.25, 0.415, 0.7596 ), 'C' : ( 0.25, 0.7619, -0.0849 ),
          'O1' : ( 0.25, 0.9224, -0.0956 ), 'O2' : ( 0.4738, 0.6804, -0.0871 ) }
spacegroup = '62:bca'

def element( lbl ):
    return lbl.rstrip( '12' )

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( element( lbl ), *p ) for lbl, p in sites.items() ] )
    for el in ( 'Ca', 'C', 'O' ):
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def candidates():
    # (key, phonopy object, title) of the two calculations.
    inp = matutils.subdir( 'input' )
    ph = phonons.load( inp / 'phonondb_mp-4626_phonopy_params.yaml.xz' )
    yield 'phonondb', ph, 'CaCO3 from phonondb mp-4626 (PBEsol)'
    ph = phonons.load_mp( inp / 'mp-4626_force_constants.json.xz' )
    # Symmetrised, so that the uij obey the site symmetry exactly on the
    # dense mesh of main() (they deviate by up to 1.5e-4 Aa^2).
    ph.symmetrize_force_constants_by_space_group()
    yield 'mp', ph, ( 'CaCO3 from the force constants of mp-4626 (Materials '
                      'Project, pheasy)' )

def main():
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph, title in candidates():
        rot, shift = phonons.match_setting( ph, info() )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             rotation = rot, shift = shift )
        if key == 'mp':
            # The lowest branch is imaginary at 7% of the wave vectors,
            # along a* and b* (to -1.9 THz), so the msd and uij of phonopy
            # depend on the mesh: on 15x17x11 the principal values are up to
            # 12% below those of 43x49x31, on 57x65x41 within 5% of them.
            # The element curves are kept from the default mesh.
            d = phonons.analyse( ph, temperature = 293.0, sites = sites,
                                 rotation = rot, shift = shift,
                                 length = 240.0 )
            r['uij_mesh'] = d['mesh']
            r['sites'] = d['sites']
            r['curves'] = { k : v for k, v in r['curves'].items()
                            if '[' not in k } | {
                k : v for k, v in d['curves'].items() if '[' in k }
            for el, v in d['elements'].items():
                r['elements'][el]['msd'] = v['msd']
        r['cell'] = ph.unitcell.cell.round( 5 ).tolist()
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
