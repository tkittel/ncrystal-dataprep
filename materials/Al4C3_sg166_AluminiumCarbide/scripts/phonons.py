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



# Phonons of Al4C3 from the force constants of phonondb (PBEsol) and of the
# Materials Project (pheasy), both with Born charges, to check and
# replace the VDOS curves of the data file: VDOS per element and per
# principal axis of the displacements of each site (output/vdos_*.txt),
# msd per element (also on finer meshes, extrapolated linearly in 1/mesh),
# uij of the sites at 293K, harmonic Cv and entropy from mode sums, and the
# frequencies at Gamma. phonondb also without the non-analytic term, as the
# curves of the data file were made from the 2018 version of that entry.
# Sites as in the data file (von Stackelberg and Schnorrenberg 1934); those
# of Gesing and Jeitschko 1995 are the same atoms. phonondb has the
# hexagonal cell (setting found with phonons.match_setting), the Materials
# Project the rhombohedral primitive cell (conventional cell built from it).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 3.329, 'b' : 3.329, 'c' : 24.98, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Al1' : ( 0, 0, 0.293 ), 'Al2' : ( 0, 0, 0.128 ),
          'C1' : ( 0, 0, 0 ), 'C2' : ( 0, 0, 0.217 ) }
# Small meshes for the analysis, as memory is limited to well below 1 GB:
# the VDOS curves from a symmetry-reduced mesh of up to 1.5e6 q-points
# times atoms, smeared accordingly.
dos_qmax = 1.5e6

def info():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '166:h' )
    c.set_atomsites( [ ( lbl[:-1], *p ) for lbl, p in sites.items() ] )
    for el in ( 'Al', 'C' ):
        c.set_dyninfo_debyetemp( el, 500 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( which, nac = True ):
    inp = matutils.subdir( 'input' )
    if which == 'mp':
        return phonons.load_mp( inp / 'mp-1591_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-1591_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def conventional( ph ):
    # Hexagonal cell (rows, Aa) of the obverse setting of the rhombohedral
    # primitive cell a1, a2, a3 of phonopy: a1-a2, a2-a3, a1+a2+a3.
    a1, a2, a3 = ph.primitive.cell
    return np.array( [ a1 - a2, a2 - a3, a1 + a2 + a3 ] )

def run( ph, which ):
    kw = { 'temperature' : 293.0, 'sites' : sites, 'dos_qmax' : dos_qmax,
           'labels' : {} }
    if which == 'mp':
        kw['cell'] = conventional( ph )
    else:
        rot, shift = phonons.match_setting( ph, info() )
        kw.update( rotation = rot, shift = shift )
    res = phonons.analyse( ph, **kw )
    for lbl, s in res['sites'].items():
        ev = [ a['U'] for a in s['axes'] ]
        s['anisotropy'] = matutils.anisotropy( ev )
        s['label'] = lbl
    return res

def converged( ph, temperature = 293.0, meshes = ( 15, 21, 29 ) ):
    # msd per element (Aa^2) of phonopy on Gamma-centred n^3 meshes of the
    # primitive cell, and extrapolated to an infinite mesh from the last two
    # (linear in 1/n). Modes below 0.05 THz left out, as in analyse.
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        ph.run_mesh( [ n ] * 3, is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in ( 'Al', 'C' ):
            sel = np.array( ph.primitive.symbols ) == el
            out.setdefault( el, [] ).append( float( d[sel].mean() ) )
    n1, n2 = meshes[-2:]
    for el in ( 'Al', 'C' ):
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def thermal( ph, temperatures, n = 29 ):
    # Harmonic Cv and entropy (J/(K mol Al4C3)) from mode sums on an n^3
    # mesh of the primitive cell (one formula unit).
    ph.run_mesh( [ n ] * 3, is_gamma_center = True )
    ph.run_thermal_properties( temperatures = temperatures, cutoff_frequency
                               = 0.05 )
    tp = ph.thermal_properties
    return { 'temperatures' : [ float( t ) for t in tp.temperatures ],
             'cv' : [ float( x ) for x in tp.heat_capacity ],
             'entropy' : [ float( x ) for x in tp.entropy ] }

def gamma( ph ):
    # Frequencies (THz) at Gamma: q=0 and the limits along c and along a
    # direction in the basal plane (LO split from TO with the non-analytic
    # term, given as the direction of approach). Both cells have c along z.
    out = []
    for d in ( None, ( 0, 0, 1 ), ( 1, 0, 0 ) ):
        ph.run_qpoints( [ [ 0, 0, 0 ] ], nac_q_direction = None if d is None
                        else ph.primitive.cell @ np.asarray( d ) )
        out.append( [ round( float( x ), 4 )
                      for x in ph.qpoints.frequencies[0] ] )
    return out

temps = [ 10, 20, 30, 40, 50, 60, 80, 100, 150, 200, 250, 298.15, 400, 600,
          1000 ]

def candidate( which, nac = True ):
    out = matutils.subdir( 'output', create = True )
    res = run( load( which, nac ), which )
    if nac:
        title = { 'phonondb' : 'Al4C3 from phonondb mp-1591 (PBEsol)',
                  'mp' : 'Al4C3 from the Materials Project mp-1591'
                  ' (pheasy)' }[which]
        phonons.write_curves( out / f'vdos_{which}.txt', res, title )
    del res['curves']
    res['msd_meshes'] = converged( load( which, nac ) )
    res['thermal'] = thermal( load( which, nac ), temps )
    res['gamma_THz'] = gamma( load( which, nac ) )
    res['cell'] = ( conventional( load( which, nac ) ) if which == 'mp'
                    else load( which ).unitcell.cell ).round( 5 ).tolist()
    return res

def main():
    out = matutils.subdir( 'output', create = True )
    res = { 'phonondb' : candidate( 'phonondb' ),
            'phonondb_without_nac' : candidate( 'phonondb', nac = False ),
            'mp' : candidate( 'mp' ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
