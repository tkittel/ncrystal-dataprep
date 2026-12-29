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


# Phonons of CaH2 from phonondb (mp-23713, PBEsol, with Born charges) and
# from the force constants of the Materials Project (mp-23713, VASP and
# pheasy, without Born charges): VDOS per element and per principal axis of
# the displacements of each site, the displacements (uij) at 293K, the msd
# per element on finer meshes (extrapolated linearly in 1/mesh), and the
# frequencies at Gamma. phonondb also without the non-analytic term (no
# LO-TO splitting), as the curves of the data file were made. Also, with
# the mass of deuterium for H, the uij and msd at the temperatures of the
# measurements of CaD2 (Wu et al. 2007: 9 and 298K, Verbraeken et al. 2009:
# 298K). Sites in the setting of Lang et al. 2010 (COD 4103660), with its
# labels: H1 has five Ca neighbours (D2 of the neutron studies of CaD2), H2
# four (D1 there).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 5.9696, 'b' : 3.6022, 'c' : 6.8336, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Ca' : ( 0.26043, 0.25, 0.39014 ), 'H1' : ( 0.029, 0.25, 0.672 ),
          'H2' : ( 0.138, 0.25, 0.072 ) }
temps_d = ( 9.0, 150.0, 298.0 )

def element( lbl ):
    return lbl.rstrip( '12' )

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '62:abc' )
    c.set_atomsites( [ ( element( lbl ), *p ) for lbl, p in sites.items() ] )
    for el in ( 'Ca', 'H' ):
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( key, masses = None, nac = True ):
    inp = matutils.subdir( 'input' )
    if key == 'phonondb':
        ph = phonons.load( inp / 'phonondb_mp-23713_phonopy_params.yaml.xz',
                           masses = masses )
        if not nac:
            ph.nac_params = None
        return ph
    return phonons.load_mp( inp / 'mp-23713_force_constants.json.xz',
                            masses = masses )

def gamma( ph ):
    # Frequencies (THz) at Gamma, as the limit along a*, b* and c* (with the
    # non-analytic term, the LO modes of each direction split off).
    ph.run_qpoints( [ [ 1e-4, 0, 0 ], [ 0, 1e-4, 0 ], [ 0, 0, 1e-4 ] ] )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def converged( ph, lengths = ( 60.0, 80.0, 100.0 ), temperature = 293.0 ):
    # msd per element (Aa^2) of phonopy on Gamma-centred meshes of these
    # lengths (phonons.mesh_numbers), extrapolated linearly in 1/n (n the
    # number of q-points along a*) from the last two.
    out = { 'meshes' : [] }
    syms = list( ph.primitive.symbols )
    for length in lengths:
        mesh = phonons.mesh_numbers( ph, length )
        ph.run_mesh( mesh, is_gamma_center = True, with_eigenvectors = True,
                     is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        out['meshes'].append( mesh )
        for el in dict.fromkeys( syms ):
            out.setdefault( el, [] ).append( float( np.mean(
                [ x for s, x in zip( syms, d, strict = True ) if s == el ] ) ) )
    n1, n2 = out['meshes'][-2][0], out['meshes'][-1][0]
    for el in dict.fromkeys( syms ):
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def deuterated( key, rot, shift, out ):
    # With the mass of D for H: VDOS curves per element (written to
    # vdos_<key>_D.txt) and uij (CIF convention, setting of the data file)
    # per site at temps_d. The msd at temps_d are those of the curves (as
    # NCrystal computes them, converged at low energy), see plots.py.
    ph = load( key, masses = { 'H' : phonons.MASS_D } )
    res = {}
    for t in temps_d:
        r = phonons.analyse( ph, temperature = t, sites = sites,
                             rotation = rot, shift = shift, labels = {
                                 'H' : 'D' }, dos_qmax = 1e6 if t == temps_d[-1]
                             else 1 )
        if t == temps_d[-1]:
            phonons.write_curves( out / f'vdos_{key}_D.txt', r,
                                  f'CaD2 from the force constants of {key}'
                                  ' mp-23713, with the mass of D for H' )
        res[f'{t:g}'] = { 'elements' : { k : v['msd'] for k, v
                                         in r['elements'].items() },
                          'sites' : { k : v['uij'] for k, v
                                      in r['sites'].items() } }
    return res

def main():
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, title in (
            ( 'phonondb', 'CaH2 from phonondb mp-23713 (PBEsol, with Born'
              ' charges)' ),
            ( 'mp', 'CaH2 from the force constants of mp-23713 (Materials'
              ' Project, pheasy)' ) ):
        ph = load( key )
        rot, shift = phonons.match_setting( ph, info() )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             rotation = rot, shift = shift, dos_qmax = 1e6 )
        r['cell'] = ph.unitcell.cell.round( 5 ).tolist()
        r['rotation'] = rot.tolist()
        r['shift'] = [ round( float( x ), 5 ) for x in shift ]
        r['gamma_THz'] = gamma( load( key ) )
        r['msd_meshes'] = converged( load( key ) )
        r['deuterated'] = deuterated( key, rot, shift, out )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    # phonondb without the non-analytic term, as the curves of the data file
    # were made:
    ph = load( 'phonondb', nac = False )
    rot, shift = phonons.match_setting( ph, info() )
    r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                         rotation = rot, shift = shift, dos_qmax = 1e6 )
    phonons.write_curves( out / 'vdos_phonondb_nonac.txt', r,
                          'CaH2 from phonondb mp-23713 (PBEsol, without the'
                          ' non-analytic term)' )
    del r['curves']
    r['gamma_THz'] = gamma( load( 'phonondb', nac = False ) )
    r['msd_meshes'] = converged( load( 'phonondb', nac = False ) )
    res['phonondb_nonac'] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
