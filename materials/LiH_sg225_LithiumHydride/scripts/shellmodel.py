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

# Phonons of 7LiD and LiH from the shell model IV of Verble, LA-3750 (1967),
# Table 4, fitted there to the phonon frequencies of 7LiD measured at 300 K
# (Tables 1 to 3), to its elastic constants C11 and C44 and to its high
# frequency dielectric constant (Table 5). The model is that of
# ncdataprep.rocksalt (Cowley et al. 1963, with the parameters of Buyers
# 1967), which gives the C11, C12, C44 and eps_inf of Table 5 for all four
# models of Table 4. Writes:
# - output/vdos_shellmodel.txt and output/shellmodel.json: VDOS per element
#   and msd of LiH from the same force constants (masses of natural Li and
#   H), a candidate for the data file,
# - output/dispersion_7lid.json: the branches of 7LiD (masses of 7Li and D)
#   along the directions of Tables 1 to 3, of the model and of phonondb
#   mp-23703, named by their polarisation, and the elastic constants from
#   the slopes of their acoustic branches.

import csv
import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons, rocksalt

# The cubic cell of 7LiD at 300 K (Verble 1967, p. 40), at which the model
# was fitted.
a0 = 4.0693
# The directions of Tables 1 to 3: wave vector at zeta = 1 (units 2 pi/a0),
# largest zeta, and the polarisations of the branches (pure along these
# lines): irreducible representation, directions spanned, names of the
# acoustic and optic branches as in the tables.
paths = {
    'Delta' : ( ( 1, 0, 0 ), 1.0, (
        ( ( ( 1, 0, 0 ), ), 'Delta1(LA)', 'Delta1(LO)' ),
        ( ( ( 0, 1, 0 ), ( 0, 0, 1 ) ), 'Delta5(TA)', 'Delta5(TO)' ) ) ),
    'Sigma' : ( ( 0, 1, 1 ), 1.0, (
        ( ( ( 0, 1, 1 ), ), 'Sigma1(LA)', 'Sigma1(LO)' ),
        ( ( ( 1, 0, 0 ), ), 'Sigma3(TA2)', 'Sigma3(TO2)' ),
        ( ( ( 0, 1, -1 ), ), 'Sigma4(TA1)', 'Sigma4(TO1)' ) ) ),
    'Lambda' : ( ( 1, 1, 1 ), 0.5, (
        ( ( ( 1, 1, 1 ), ), 'Lambda1(LA)', 'Lambda1(LO)' ),
        ( ( ( 1, -1, 0 ), ( 1, 1, -2 ) ), 'Lambda3(TA)',
          'Lambda3(TO)' ) ) ) }

def model( masses ):
    # Model IV of Table 4 (alpha in units of v, see input/), at a0.
    f = matutils.subdir( 'input' ) / 'verble1967_table4.csv'
    with f.open() as fh:
        r = next( r for r in csv.DictReader( ln for ln in fh
                                              if not ln.startswith( '#' ) )
                  if r['Model'] == 'IV' )
    keys = { 'A' : 'A', 'B' : 'B', 'A1' : 'A1', 'B1' : 'B1', 'A2' : 'A2',
             'B2' : 'B2', 'Z' : 'Z', 'alpha1' : 'alpha+', 'd1' : 'd+',
             'alpha2' : 'alpha-', 'd2' : 'd-' }
    return dict( el1 = 'Li', el2 = 'H', a = a0,
                 **{ k : float( r[c] ) for k, c in keys.items() }, **masses )

def label( f, v, groups ):
    # {branch: frequency} of the modes (frequencies f, eigenvectors v with
    # one column per mode) at a wave vector of a path with the polarisation
    # groups of paths: each mode goes to the group of its polarisation, the
    # lower half of a group is acoustic, the upper half optic (the mean of
    # degenerate transverse modes).
    w = np.array( [ [ sum( abs( np.asarray( d, float ) / np.linalg.norm( d )
                                @ v[3*i:3*i+3,j] )**2
                           for i in range( 2 ) for d in dirs )
                      for dirs, _, _ in groups ] for j in range( 6 ) ] )
    out = {}
    for k, ( dirs, ac, op ) in enumerate( groups ):
        modes = sorted( f[j] for j in range( 6 ) if np.argmax( w[j] ) == k )
        n = len( dirs )
        assert len( modes ) == 2 * n
        out[ac] = float( np.mean( modes[:n] ) )
        out[op] = float( np.mean( modes[n:] ) )
    return out

def branches( fmodes ):
    # {path: {'zeta': [...], branch: [THz]}} in steps of 0.025 (1e-3 instead
    # of 0, with the LO-TO splitting along the path).
    out = {}
    for name, ( h, zmax, groups ) in paths.items():
        z = np.round( np.arange( 0, zmax + 1e-9, 0.025 ), 3 )
        f, v = fmodes( np.outer( np.maximum( z, 1e-3 ), h ) )
        lab = [ label( f[i], v[i], groups ) for i in range( len( z ) ) ]
        out[name] = { 'zeta' : z.tolist(), **{ b : [ round( x[b], 4 )
                                                     for x in lab ]
                                               for b in lab[0] } }
    return out

def elastic( fmodes, mass ):
    # C11, C12, C44 (1e11 dyn/cm^2) from the slopes of the acoustic branches
    # at zeta = 0.005 (Delta1(LA): C11, Delta5(TA): C44, Sigma4(TA1):
    # (C11 - C12)/2), at a0 and with the mass of a formula unit (u).
    rho = 4 * mass * 1.66053906660e-27 / ( a0 * 1e-10 )**3
    z = 0.005
    def c( path, br ):
        h, _, groups = paths[path]
        f, v = fmodes( z * np.array( [ h ], float ) )
        q = 2 * np.pi / a0 * 1e10 * z * np.linalg.norm( h )
        return rho * ( 2 * np.pi * 1e12 * label( f[0], v[0], groups )[br]
                       / q )**2 / 1e10
    c11, c44 = c( 'Delta', 'Delta1(LA)' ), c( 'Delta', 'Delta5(TA)' )
    return { 'C11' : round( float( c11 ), 4 ),
             'C12' : round( float( c11 - 2 * c( 'Sigma', 'Sigma4(TA1)' ) ),
                            4 ),
             'C44' : round( float( c44 ), 4 ) }

def phonopy_modes( masses ):
    # Frequencies (THz) and eigenvectors of phonondb mp-23703 with masses
    # {symbol: u}, at wave vectors hs (units of 2 pi/a of its cubic cell).
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-23703_phonopy_params.yaml.xz', masses )
    A = ph.primitive.cell
    def f( hs ):
        ph.run_qpoints( hs @ A.T / ( 2 * A[0][1] ), with_eigenvectors = True )
        return ph.qpoints.frequencies, ph.qpoints.eigenvectors
    return f

def main():
    m7, md = ( NC.atomDB( s ).averageMassAMU() for s in ( 'Li7', 'D' ) )
    p7 = model( { 'm1' : m7, 'm2' : md } )
    calcs = { 'shellmodel' : lambda hs: rocksalt.modes(
        p7, 2 * np.pi / a0 * hs ),
              'phonondb' : phonopy_modes( { 'Li' : m7, 'H' : md } ) }
    res = { 'a0' : a0, 'masses' : { '7Li' : m7, 'D' : md },
            'model' : p7, 'branches_THz' : {}, 'elastic' : {} }
    for k, fm in calcs.items():
        res['branches_THz'][k] = branches( fm )
        res['elastic'][k] = elastic( fm, m7 + md )
    out = matutils.subdir( 'output', create = True )
    ( out / 'dispersion_7lid.json' ).write_text( json.dumps( res, indent = 1 )
                                                 + '\n' )
    print( 'elastic constants (1e11 dyn/cm^2):', res['elastic'] )
    mli, mh = ( NC.atomDB( s ).averageMassAMU() for s in ( 'Li', 'H' ) )
    rocksalt.write( model( { 'm1' : mli, 'm2' : mh } ), 'shellmodel',
                    'LiH from the shell model IV of Verble 1967, fitted to'
                    ' 7LiD at 300 K',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-23703_phonopy_params.yaml.xz',
                    rocksalt.symmetry_points( a0 ), n = 40 )

if __name__ == '__main__':
    main()
