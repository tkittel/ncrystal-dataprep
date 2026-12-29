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



# Phonons of NaI in phonondb (PBEsol, with Born charges): VDOS per element,
# msd and mean phonon energies, to check the VDOS curves of the data file,
# and the same without the non-analytic term (the calculation behind the
# curves of the data file lacked it), as a check. Also the elastic
# constants of the force constants (from the slopes of the acoustic
# branches) and the Debye temperature for T -> 0 they give. Both sites are
# cubic (m-3m), so the displacements are isotropic and no per-axis curves
# are kept. Last, the scaling of the energies of the curves below e1,
# tapering to no change at e2, that fits the heat capacity measured by
# Berg and Morrison 1957 from 3 to 30K (their Table 2), for
# NaI_sg225_SodiumIodide_scaled.ncmat (see fit_scaling()).

import csv
import json

import numpy as np
from scipy.optimize import minimize_scalar

from ncdataprep import compare, matutils, phonons

THZ = 1e12
AMU = 1.66053906660e-27
HBAR = 1.054571817e-34
KB = 1.380649e-23

def elastic( ph ):
    # Elastic constants (GPa) from the sound velocities along [100] (LA:
    # C11, TA: C44) and [110] (LA: (C11+C12+2C44)/2), from the frequencies
    # at |q| = 0.01 (2 pi/a) of the conventional cell, at the density of
    # the cell of the calculation.
    a = ph.unitcell.cell[0][0]
    rho = ph.unitcell.masses.sum() * AMU / ( a * 1e-10 )**3
    def v( h ):
        h = np.asarray( h, float )
        q = 0.01 * h / np.linalg.norm( h )
        qp = q @ ph.primitive.cell.T / a  # reduced, primitive reciprocal
        ph.run_qpoints( [ qp ] )
        f = np.sort( ph.qpoints.frequencies[0][:3] )
        k = 2 * np.pi * 0.01 / ( a * 1e-10 )
        return 2 * np.pi * f * THZ / k
    v100, v110 = v( [ 1, 0, 0 ] ), v( [ 1, 1, 0 ] )
    c11 = rho * v100[2]**2
    c44 = rho * v100[0]**2
    c12 = 2 * rho * v110[2]**2 - c11 - 2 * c44
    return { 'density_g_cm3' : rho * 1e-3, 'C11' : c11 * 1e-9,
             'C12' : c12 * 1e-9, 'C44' : c44 * 1e-9,
             'v100_m_s' : v100.tolist(), 'v110_m_s' : v110.tolist() }

def debye0( c11, c12, c44, rho, natoms_per_volume ):
    # Debye temperature (K) for T -> 0 of a cubic crystal with elastic
    # constants (GPa) and density (g/cm3): sound velocities from the
    # Christoffel equation, averaged as 1/v^3 over directions (Fibonacci
    # sphere of 20000 directions). natoms_per_volume in 1/m^3.
    n = 20000
    i = np.arange( n ) + 0.5
    th = np.arccos( 1 - 2 * i / n )
    ph = np.pi * ( 1 + 5**0.5 ) * i
    u = np.c_[ np.sin( th ) * np.cos( ph ), np.sin( th ) * np.sin( ph ),
               np.cos( th ) ]
    c11, c12, c44 = ( x * 1e9 for x in ( c11, c12, c44 ) )
    G = np.empty( ( n, 3, 3 ) )
    for a in range( 3 ):
        for b in range( 3 ):
            G[:, a, b] = ( ( c12 + c44 ) * u[:, a] * u[:, b] if a != b else
                           c11 * u[:, a]**2 + c44 * ( 1 - u[:, a]**2 ) )
    v = np.sqrt( np.linalg.eigvalsh( G ) / ( rho * 1e3 ) )
    vm = ( np.mean( ( v**-3 ).sum( axis = 1 ) ) / 3 )**( -1 / 3 )
    return float( HBAR / KB * ( 6 * np.pi**2 * natoms_per_volume )**( 1 / 3 )
                  * vm )

# Elastic constant C44 measured at 4.2K (GPa), Claytor and Marshall 1960
# (abstract). The scaling of the low energies tapers off to no change at
# E2 (eV), below the LA mode at L (9.6meV), which phonondb gives within
# 1.3% of the frequency measured by Woods et al. 1963 (as its frequencies at
# Gamma and the other modes at L), and starts at the one of E1S (eV) that
# fits best.
C44_MEASURED = 7.81
E1S = ( 0.004, 0.005, 0.006, 0.007, 0.008 )
E2 = 0.010
CAL = 4.184

def berg():
    # Temperatures (K) and Cv = Cp - (Cp - Cv) (J/(K mol NaI)) of Berg and
    # Morrison 1957, Table 2 (Cp - Cv is given from 20K, where it is 0.1% of
    # Cp, and taken as 0 below).
    f = matutils.subdir( 'input' ) / 'berg1957_table2.csv'
    rows = list( csv.DictReader( line for line in f.read_text().splitlines()
                                 if not line.startswith( '#' ) ) )
    return ( np.array( [ float( r['T'] ) for r in rows ] ),
             CAL * np.array( [ float( r['Cp_NaI'].strip( '()' ) )
                               - float( r['CpmCv_NaI'] or 0 )
                               for r in rows ] ) )

def cv_curves( cv, T ):
    # Harmonic Cv per mol of NaI of VDOS curves (element -> (egrid,
    # density)) at temperatures T.
    full = [ compare.full_curve( *c ) for c in cv.values() ]
    return np.array( [ sum( compare.cv( E, g, t ) for E, g in full )
                       for t in T ] )

def fit_scaling():
    # For each e1 of E1S the scale s which fits the measured Cv from 3K (the
    # value at 2.5K is extrapolated, the measurements start at 2.8K) to 30K,
    # weighted by the limits of error of the publication (2% at 3K, 0.5%
    # from 10 to 20K, 0.2% above, interpolated in between), and the best
    # of these.
    from produce import curves
    base = curves()
    T, cv = berg()
    sel = ( T >= 3 ) & ( T <= 30 )
    T, cv = T[sel], cv[sel]
    w = 1 / np.interp( T, [ 3, 10, 20, 25 ], [ 0.02, 0.005, 0.005,
                                                0.002 ] )**2
    def warped( s, e1 ):
        return { el : phonons.warped( c, lambda E: phonons.warp(
            E, s, e1, E2 ) ) for el, c in base.items() }
    def cost( s, e1 ):
        return float( np.sum( w * ( cv_curves( warped( s, e1 ), T ) / cv
                                    - 1 )**2 ) )
    fits = []
    for e1 in E1S:
        r = minimize_scalar( lambda s, e1 = e1: cost( s, e1 ),
                             bounds = ( 1.0, 1.3 ), method = 'bounded',
                             options = { 'xatol' : 1e-4 } )
        s = round( float( r.x ), 3 )
        fits.append( { 'e1' : e1, 's' : s, 'cost' : cost( s, e1 ) } )
    best = min( fits, key = lambda x: x['cost'] )
    i10 = int( np.argmin( np.abs( T - 10 ) ) )
    return { 's' : best['s'], 'e1' : best['e1'], 'e2' : E2,
             'fits' : fits, 'c44_measured' : C44_MEASURED,
             'temperatures' : T.tolist(),
             'cv_ratio_phonondb' : ( cv_curves( base, T ) / cv ).tolist(),
             'cv_ratio_scaled' : ( cv_curves( warped( best['s'],
                                                      best['e1'] ), T )
                                   / cv ).tolist(),
             'cv10_excess' : float( cv_curves( base, T[i10:i10+1] )[0]
                                    / cv[i10] - 1 ) }

def main():
    path = ( matutils.subdir( 'input' )
             / 'phonondb_mp-23268_phonopy_params.yaml.xz' )
    ph = phonons.load( path )
    sites = { 'Na' : ( 0, 0, 0 ), 'I' : ( 0, 0, 0.5 ) }
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           length = 200.0 )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'NaI from phonondb mp-23268 (PBEsol)' )
    del res['curves']
    a = ph.unitcell.cell[0][0]
    res['a'] = float( a )
    el = elastic( ph )
    el['debye0_K'] = debye0( el['C11'], el['C12'], el['C44'],
                             el['density_g_cm3'], 8 / ( a * 1e-10 )**3 )
    res['elastic'] = el
    # The same force constants without the non-analytic term:
    ph0 = phonons.load( path )
    ph0.nac_params = None
    r0 = phonons.analyse( ph0, temperature = 293.0, sites = sites,
                          length = 200.0 )
    res['without_nac'] = { k : r0['elements'][k] for k in r0['elements'] }
    res['scaled'] = fit_scaling()
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    print( json.dumps( { k : res[k] for k in ( 'mesh', 'dos_mesh', 'elements',
                                                'without_nac', 'elastic' ) },
                       indent = 1 ) )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
