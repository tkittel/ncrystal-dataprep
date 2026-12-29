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


# Phonons of the candidates, in output/: for each machine-learned potential
# (output/mlip_<model>/, from scripts/mlip.py), at the measured hcp cell and
# at its own relaxed cell, the VDOS (also per principal axis of the
# displacements), msd and uij at 293.15K, the zone-centre optical modes,
# sound velocities and branches along Gamma-M, Gamma-K and Gamma-A, and its
# fcc phonons against the Born-von Karman model of the dispersion measured
# in fcc Co0.92Fe0.08 by Svensson et al. 1979. Also the VDOS of that model
# itself (with the mass of Co), a candidate for hcp Co: the nearest
# neighbours of fcc and hcp are alike.

import csv
import json
import lzma
import sys

import numpy as np

from ncdataprep import bvk, matutils, phonons

MASS_CO = 58.933194
MASS_ALLOY = 0.92 * MASS_CO + 0.08 * 55.845
THZ2MEV = 4.135667696
site = { 'Co' : ( 1 / 3, 2 / 3, 1 / 4 ) }
shift = ( 0, 0, 0.25 )  # to the origin of the cells of scripts/mlip.py (ase)
temp = 293.15
THERMO_T = ( 100.0, 200.0, 250.0, 298.15 )
DIRECTIONS = { 'Gamma-M' : ( 0.5, 0, 0 ), 'Gamma-K' : ( 1 / 3, 1 / 3, 0 ),
               'Gamma-A' : ( 0, 0, 0.5 ) }

def svensson_shells():
    # Shells of input/svensson1979_table3.csv. The component of the 220
    # neighbour printed "yz" must vanish by symmetry (mirror z -> -z): read
    # as zz, the only other independent component of that neighbour.
    with ( matutils.subdir( 'input' ) / 'svensson1979_table3.csv' ).open() as f:
        rows = list( csv.DictReader( line for line in f
                                     if not line.startswith( '#' ) ) )
    comps = {}
    for r in rows:
        ij = 'zz' if ( r['m'], r['ij'] ) == ( '220', 'yz' ) else r['ij']
        comps.setdefault( r['m'], {} )[ij] = float( r['phi'] )
    return [ bvk.shell( tuple( int( c ) for c in m ), **c )
             for m, c in comps.items() ]

# Wave vectors (cartesian, 2pi/a) of the fcc comparison: the directions
# measured by Svensson et al. 1979, over the ranges of their Table 2.
FCC_PATHS = { '[00z]' : ( ( 0, 0, 1 ), 1.0 ), '[zzz]' : ( ( 1, 1, 1 ), 0.5 ),
              '[zz0]' : ( ( 1, 1, 0 ), 1.0 ) }

def fcc_points():
    return [ ( name, round( float( z ), 2 ), z * np.array( d ) )
             for name, ( d, zmax ) in FCC_PATHS.items()
             for z in np.arange( 0.1, zmax + 1e-9, 0.1 ) ]

def bvk_check( shells ):
    # The model at the zone boundary points of Table 2 of Svensson et al.
    # (X: T 5.80(10), L 8.1(4) THz, L point: T 3.87(5), L 8.10(25) THz), as a
    # check of the transcription.
    q = np.array( [ [ 0, 0, 1 ], [ 0.5, 0.5, 0.5 ] ] )
    f = bvk.energies( shells, MASS_ALLOY, q ) / THZ2MEV
    return { 'X' : f[0].round( 3 ).tolist(), 'L' : f[1].round( 3 ).tolist(),
             'measured_X' : [ 5.80, 5.80, 8.1 ],
             'measured_L' : [ 3.87, 3.87, 8.10 ] }

def load( fn ):
    import phonopy
    tmp = fn.with_name( '_tmp_' + fn.name.removesuffix( '.xz' ) )
    tmp.write_bytes( lzma.decompress( fn.read_bytes() ) )
    try:
        return phonopy.load( tmp, log_level = 0, produce_fc = True,
                             symmetrize_fc = True )
    finally:
        tmp.unlink()

def bands( ph ):
    # Branches (THz) along DIRECTIONS, xi 0 to 1 (of the vector given) in
    # steps of 0.025, followed through crossings by phonopy's band
    # connection, and the largest second difference of any branch.
    xi = np.round( np.arange( 0, 1.0001, 0.025 ), 3 )
    out = {}
    for name, h in DIRECTIONS.items():
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : ( xi * max( h ) ).round( 4 ).tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def sound_velocities( ph ):
    # Acoustic velocities (m/s) along [100] (Gamma-M) and [001] (Gamma-A)
    # from the frequencies at 1% of the way to the zone boundary.
    rec = np.linalg.inv( ph.primitive.cell ).T * 2 * np.pi  # rows, 1/Aa
    out = {}
    for name, h in ( ( 'Gamma-M', ( 0.005, 0, 0 ) ),
                     ( 'Gamma-A', ( 0, 0, 0.005 ) ) ):
        ph.run_qpoints( [ h ], with_eigenvectors = True )
        f = ph.qpoints.frequencies[0][:3]
        ev = ph.qpoints.eigenvectors[0][:, :3]
        qn = np.linalg.norm( np.asarray( h ) @ rec ) * 1e10
        v = 2 * np.pi * f * 1e12 / qn
        qdir = np.asarray( h ) @ rec
        qdir /= np.linalg.norm( qdir )
        lab = []
        for i in range( 3 ):
            u = ev[:3, i].real + ev[3:, i].real
            u = u / np.linalg.norm( u ) if np.linalg.norm( u ) else u
            lab.append( 'LA' if abs( u @ qdir ) > 0.7 else 'TA' )
        out[name] = [ { 'branch' : b, 'velocity_m_per_s' : round( float(
            x ), 1 ) } for b, x in zip( lab, v, strict = True ) ]
    return out

def _directions( n = 1000 ):
    # Nearly uniform unit vectors (Fibonacci sphere).
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    p = np.pi * ( 1 + 5**0.5 ) * i
    r = np.sqrt( 1 - z**2 )
    return np.c_[ r * np.cos( p ), r * np.sin( p ), z ]

def debye_elastic( v, volume ):
    # Debye temperature (K) of the acoustic velocities v (m/s, shape (n,3),
    # n directions sampled uniformly) and the volume per atom (Aa^3).
    vm = ( 3 / ( 1 / v**3 ).sum( axis = 1 ).mean() )**( 1 / 3 )
    return float( 6.62607015e-34 / 1.380649e-23 * ( 3 / ( 4 * np.pi * volume
                                                         * 1e-30 ) )**( 1 / 3 )
                  * vm )

def theta_elastic( ph ):
    # Debye temperature of the sound velocities of the phonons (wave vectors
    # of 0.01/Aa in 1000 directions).
    n = _directions()
    q = 0.01 * n  # 1/Aa, cartesian, with 2pi
    ph.run_qpoints( q @ ph.primitive.cell.T / ( 2 * np.pi ) )
    v = 2 * np.pi * ph.qpoints.frequencies[:, :3] * 1e12 / 0.01e10
    return debye_elastic( v, ph.primitive.volume / len( ph.primitive ) )

def gamma_optical( ph ):
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    return [ round( float( x ), 4 ) for x in ph.qpoints.frequencies[0][3:] ]

def fcc_vs_bvk( ph, shells ):
    # Relative deviation of the fcc phonons of a potential from the model of
    # Svensson et al. at fcc_points() (sorted branches, all three).
    P = np.array( ph.primitive_matrix )
    pts = fcc_points()
    ph.run_qpoints( [ P.T @ q for _, _, q in pts ] )
    f = np.sort( ph.qpoints.frequencies, axis = 1 )
    ref = np.sort( bvk.energies( shells, MASS_ALLOY, [ q for _, _, q in pts ] )
                   / THZ2MEV, axis = 1 )
    # same mass for the comparison: frequencies of the potential with the
    # mass of the alloy
    f = f * np.sqrt( MASS_CO / MASS_ALLOY )
    d = f / ref - 1
    per = { name : round( float( d[[ i for i, p in enumerate( pts )
                                     if p[0] == name ]].mean() ), 4 )
            for name in FCC_PATHS }
    ph.run_mesh( [ 31, 31, 31 ], is_gamma_center = True,
                 with_eigenvectors = True, is_mesh_symmetry = False )
    ph.run_thermal_displacements( temperatures = [ temp ], freq_min = 0.05 )
    msd = float( ph.thermal_displacements.thermal_displacements[0][:3]
                 .mean() )
    return { 'thermal' : thermal( ph ),
             'mean' : round( float( d.mean() ), 4 ),
             'mean_abs' : round( float( np.abs( d ).mean() ), 4 ),
             'mean_transverse' : round( float( d[:, :2].mean() ), 4 ),
             'mean_longitudinal' : round( float( d[:, 2].mean() ), 4 ),
             'fcc_msd' : round( msd, 6 ),
             'per_direction' : per,
             'points' : [ { 'path' : p[0], 'z' : p[1],
                            'potential_THz' : f[i].round( 3 ).tolist(),
                            'model_THz' : ref[i].round( 3 ).tolist() }
                          for i, p in enumerate( pts ) ] }

def thermal( ph ):
    # Harmonic Cv and entropy (J/(K mol of atoms)) at THERMO_T from the
    # mesh set last (Cp of NIST-JANAF is given at these temperatures).
    ph.run_thermal_properties( temperatures = THERMO_T )
    tp = ph.thermal_properties
    n = len( ph.primitive )
    return { 'temperatures_K' : list( THERMO_T ),
             'cv' : [ round( float( x ) / n, 4 ) for x in tp.heat_capacity ],
             'entropy' : [ round( float( x ) / n, 4 ) for x in tp.entropy ] }

def hcp( ph, d, tag, model ):
    res = phonons.analyse( ph, temperature = temp, sites = site,
                           shift = shift )
    phonons.write_curves( d / f'vdos_hcp_{tag}.txt', res,
                          f'hcp Co from {model} (phonopy, {tag} cell)' )
    del res['curves']
    ax = res['sites']['Co']['axes']
    ic = int( np.argmax( [ abs( a['direction'][2] ) / np.linalg.norm(
        a['direction'] ) for a in ax ] ) )
    uc = ax[ic]['U']
    ua = np.mean( [ a['U'] for i, a in enumerate( ax ) if i != ic ] )
    ev = np.array( [ a['U'] for a in ax ] )
    res['U_plane'], res['U_c'] = ua, uc
    res['anisotropy'] = matutils.anisotropy( ev )
    res['gamma_optical_THz'] = gamma_optical( ph )
    res['sound_velocities'] = sound_velocities( ph )
    res['theta_elastic'] = round( theta_elastic( ph ), 1 )
    ph.run_mesh( res['dos_mesh'], is_gamma_center = True )
    res['thermal'] = thermal( ph )
    return res

def main():
    out = matutils.subdir( 'output' )
    shells = svensson_shells()
    summary = { 'temperature' : temp, 'bvk_check' : bvk_check( shells ) }
    Ew = bvk.mesh_energies( shells, MASS_CO, 'fcc', 64, 8, 4 )
    x, g = bvk.vdos( Ew, 0.1 )
    np.savetxt( out / 'vdos_svensson1979.txt', np.c_[x, g],
                fmt = '%.5f %.5g', header = (
                    'VDOS of the Born-von Karman model of fcc Co0.92Fe0.08 '
                    '(Svensson et al. 1979, 297K) with the mass of Co\n'
                    'Columns: E (eV), density (1/eV), bins of 0.1 meV' ) )
    n = _directions()
    a = 3.5442  # Aa, fcc Co (COD 9010968), close to that of the alloy
    v = 2 * np.pi * bvk.energies( shells, MASS_CO, 0.01 * n * a / ( 2 * np.pi )
                                  ) / THZ2MEV * 1e12 / 0.01e10
    summary['svensson1979'] = { 'theta_elastic' : round( debye_elastic(
        v, a**3 / 4 ), 1 ), 'msd' : round( bvk.msd( Ew, MASS_CO, temp ),
                                               6 ),
                                'msd_alloy_mass' : round( bvk.msd(
                                    bvk.mesh_energies( shells, MASS_ALLOY,
                                                       'fcc', 64, 8, 4 ),
                                    MASS_ALLOY, temp ), 6 ),
                                'emax_meV' : round( float( Ew[0].max() ),
                                                    3 ) }
    models = sys.argv[1:] or sorted( p.name.removeprefix( 'mlip_' )
                                     for p in out.glob( 'mlip_*' ) )
    summary['models'] = {}
    for model in models:
        d = out / f'mlip_{model}'
        r = json.loads( ( d / 'result.json' ).read_text() )
        s = { 'volume_per_atom_relaxed' :
              r['structures']['hcp']['relaxed']['volume_per_atom'],
              'cell_relaxed' : r['structures']['hcp']['relaxed']['cell'][:3:2],
              'stress_measured_GPa' :
              r['structures']['hcp']['measured']['stress_GPa'][:3],
              'hcp_minus_fcc_meV' : round( 1000 * (
                  r['structures']['hcp']['relaxed']['energy_per_atom']
                  - r['structures']['fcc']['relaxed']['energy_per_atom'] ),
                                           2 ) }
        for k in ( 'magmoms', ):
            if k in r['structures']['hcp']['measured']:
                s[k] = r['structures']['hcp']['measured'][k]
        for tag in ( 'measured', 'relaxed' ):
            ph = load( d / f'phonopy_params_hcp_{tag}.yaml.xz' )
            s[tag] = hcp( ph, d, tag, model )
            s[tag]['bands'] = bands( ph )
            phf = load( d / f'phonopy_params_fcc_{tag}.yaml.xz' )
            s[tag]['fcc_vs_svensson1979'] = fcc_vs_bvk( phf, shells )
        summary['models'][model] = s
        m = s['measured']
        print( f'{model}: V {s["volume_per_atom_relaxed"]:.3f} Aa^3, '
               f'msd {m["elements"]["Co"]["msd"]:.5f} (relaxed '
               f'{s["relaxed"]["elements"]["Co"]["msd"]:.5f}), aniso '
               f'{m["anisotropy"]:.3f}, thetaE {m["theta_elastic"]:.0f} '
               f'({s["relaxed"]["theta_elastic"]:.0f}), imag '
               f'{m["n_imaginary"]}, fcc vs '
               f'BvK {m["fcc_vs_svensson1979"]["mean"]:+.3f} (relaxed '
               f'{s["relaxed"]["fcc_vs_svensson1979"]["mean"]:+.3f}), T/L '
               + ' '.join( f'{s[t]["fcc_vs_svensson1979"][k]:+.3f}'
                           for t in ( 'measured', 'relaxed' ) for k in
                           ( 'mean_transverse', 'mean_longitudinal' ) )
               + ' fcc msd ' + ' '.join(
                   f'{s[t]["fcc_vs_svensson1979"]["fcc_msd"]:.5f}'
                   for t in ( 'measured', 'relaxed' ) ) )
    ( out / 'phonons.json' ).write_text( json.dumps( summary, indent = 1 )
                                         + '\n' )
    print( 'BvK:', summary['svensson1979'], summary['bvk_check'] )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
