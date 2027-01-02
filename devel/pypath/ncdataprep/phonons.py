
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


"""Phonon analysis with phonopy: VDOS per element and per principal axis of
the displacements of a site, displacements (uij), msd and mean energies."""

import itertools
import json
import math

import numpy as np

MASS_D = 2.01410178
THZ2EV = 4.135667696e-3
_kB = 8.617333262e-5
_hbar2_2amu = 1.054571817e-34**2 / ( 2 * 1.66053906660e-27 ) \
    / 1.602176634e-19 * 1e20  # eV Aa^2
_ij = ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) )

def load( path, masses = None ):
    # A phonopy object, with masses replaced by symbol (e.g. {'H':MASS_D}).
    import phonopy
    return _set_masses( phonopy.load( path, log_level = 0 ), masses )

def load_mp( path, masses = None, nac = True ):
    # A phonopy object from the force constants of the Materials Project
    # (fetch.mp_force_constants), with masses replaced as in load. With nac,
    # the Born effective charges and dielectric tensor of mp-<id>_born.json
    # next to it (fetch.mp_born) are applied, if that file exists.
    import lzma
    import pathlib

    import phonopy
    from phonopy.interface.calculator import get_physical_units
    from phonopy.structure.atoms import PhonopyAtoms
    path = pathlib.Path( path )
    with lzma.open( path ) as f:
        d = json.load( f )
    ph = phonopy.Phonopy( PhonopyAtoms( symbols = d['species'],
                                        cell = d['lattice'],
                                        scaled_positions = d['frac_coords'] ),
                          supercell_matrix = d['supercell_matrix'],
                          primitive_matrix = d['primitive_matrix'] )
    ph.force_constants = np.asarray( d['force_constants'] )
    fb = path.parent / path.name.replace( '_force_constants.json.xz',
                                          '_born.json' )
    if nac and fb.is_file():
        b = json.loads( fb.read_text() )
        dx = np.asarray( b['frac_coords'] ) - np.asarray( d['frac_coords'] )
        if b['species'] != d['species'] or np.abs( dx - dx.round() ).max() \
           > 1e-6:
            raise RuntimeError( f'{fb.name}: atoms differ from {path.name}' )
        if len( b['born'] ) != len( ph.primitive ):
            raise RuntimeError( f'{fb.name}: not one charge per atom of the'
                                ' primitive cell' )
        ph.nac_params = { 'born' : np.asarray( b['born'] ),
                          'dielectric' : np.asarray( b['epsilon'] ),
                          'factor' : get_physical_units().Hartree
                          * get_physical_units().Bohr }
    return _set_masses( ph, masses )

def _set_masses( ph, masses ):
    if masses:
        ph.masses = [ masses.get( s, m ) for s, m
                      in zip( ph.primitive.symbols, ph.primitive.masses,
                              strict = True ) ]
    return ph

def mesh_numbers( ph, length = 80.0 ):
    # Odd Gamma-centred mesh of about this length (Aa), so q and -q pair up.
    rl = np.linalg.norm( np.linalg.inv( ph.primitive.cell ), axis = 0 )
    return [ int( max( 1, round( length * x ) ) ) | 1 for x in rl ]

def _smear( E, w, egrid, sigma ):
    out = np.zeros_like( egrid )
    Ef, wf = E.ravel(), w.ravel()
    sel = Ef > 1e-6
    Ef, wf = Ef[sel], wf[sel]
    for i in range( 0, len( Ef ), 20000 ):
        e, ww = Ef[i:i+20000], wf[i:i+20000]
        out += ( ww[None,:] * np.exp( -0.5 * ( ( egrid[:,None] - e[None,:] )
                                               / sigma )**2 ) ).sum( axis = 1 )
    return out / ( sigma * math.sqrt( 2 * math.pi ) )

def _normalised( egrid, y ):
    return y / np.trapezoid( y, egrid )

def _uvw_label( v ):
    # E.g. "110" or "1-10" if v is close to a direction with small indices.
    v = np.asarray( v ) / np.abs( v ).max()
    for n in range( 1, 7 ):
        r = np.round( v * n )
        if np.abs( v * n - r ).max() < 0.02 * n:
            if r[np.nonzero( r )[0][0]] < 0:
                r = -r
            return ''.join( str( int( x ) ) for x in r )
    return None

def _lattice_axes( evals, V, A ):
    # Within a degenerate pair of principal axes (e.g. U11 = U22) any
    # direction is principal: choose a lattice direction with small indices
    # (A: cell vectors as columns), so that the axes keep their names.
    V = V.copy()
    if evals.max() - evals.min() <= 1e-6 * abs( evals ).max():
        return evals, np.linalg.qr( A )[0] * np.sign( np.diag(
            np.linalg.qr( A )[1] ) )
    for i in range( 2 ):
        if abs( evals[i + 1] - evals[i] ) > 1e-6 * abs( evals ).max():
            continue
        P = V[:, i:i + 2] @ V[:, i:i + 2].T
        cands = sorted( ( abs( u ) + abs( v ) + abs( w ), ( u, v, w ) )
                        for u in range( -2, 3 ) for v in range( -2, 3 )
                        for w in range( -2, 3 ) if ( u, v, w ) != ( 0, 0, 0 ) )
        for _, uvw in cands:
            d = A @ np.asarray( uvw, dtype = float )
            d /= np.linalg.norm( d )
            if np.linalg.norm( P @ d - d ) < 1e-6:
                k = 2 if i == 0 else 0
                V[:, i] = d
                V[:, i + 1] = np.cross( V[:, k], d )
                break
    return evals, V

def match_setting( ph, info, tol = 0.03 ):
    # Rotation R (a signed permutation of the axes, for cubic cells) and shift
    # t such that R @ p + t are the positions in the unit cell of phonopy of
    # the atoms at positions p of an NCrystal Info (same structure, possibly
    # in another setting, e.g. other origin or hand). For analyse().
    uc = ph.unitcell
    ours = [ ( a.atomData.displayLabel(), np.array( p ) )
             for a in info.atominfos for p in a.positions ]
    best = None
    for perm in itertools.permutations( range( 3 ) ):
        for signs in itertools.product( ( 1, -1 ), repeat = 3 ):
            R = np.zeros( ( 3, 3 ) )
            for i, j in enumerate( perm ):
                R[i, j] = signs[i]
            el0, p0 = ours[0]
            for q in uc.scaled_positions[ np.array( uc.symbols ) == el0 ]:
                t = q - R @ p0
                dev = 0.0
                for el, p in ours:
                    d = uc.scaled_positions[ np.array( uc.symbols ) == el ] \
                        - ( R @ p + t )
                    d -= np.round( d )
                    dev = max( dev, np.linalg.norm( d, axis = 1 ).min() )
                    if best and dev >= best[0]:
                        break
                if not best or dev < best[0]:
                    best = ( dev, R, t % 1.0 )
    if best[0] > tol:
        raise SystemExit( f'no setting of phonopy matches (deviation '
                          f'{best[0]:.3f})' )
    return best[1], best[2]

_FMIN_FINE = 1e-3 # THz

def _points( b ):
    # Integer points g with |g_i| <= b_i (rows).
    return np.stack( np.meshgrid( *( np.arange( -n, n + 1 ) for n in b ),
                                  indexing = 'ij' ), -1 ).reshape( -1, 3 )

def _oddceil( x ):
    return 2 * np.ceil( ( np.asarray( x ) - 1 ) / 2 ).astype( int ) + 1

def _dmat( ph, f, ev, w, temperature, fmin ):
    # Sum of the cartesian displacement matrices (Aa^2) of the atoms of the
    # primitive cell over q-points with frequencies f (THz, q by band),
    # eigenvectors ev (as phonopy's) and weights w, modes above fmin only.
    ev = ev.reshape( len( f ), len( ph.primitive ), 3, -1 )
    good = f > fmin
    E = np.where( good, f * THZ2EV, 1.0 )
    x = np.where( good, w[:, None] / E
                  / np.tanh( E / ( 2 * _kB * temperature ) ), 0.0 )
    return _hbar2_2amu / np.asarray( ph.masses )[:, None, None] * np.einsum(
        'qb,qkib,qkjb->kij', x, ev, ev.conj(), optimize = True ).real

def _step( ph ):
    # q-points per part (eigenvectors of about 2e6 numbers).
    return max( 1, int( 2e6 / 9 / len( ph.primitive )**2 ) )

def _qsum( ph, q, w, temperature, fmin ):
    # _dmat over the q-points q (reduced coordinates, rows) with weights w,
    # and the numbers of modes below -_FMIN_FINE and below -fmin THz.
    U = np.zeros( ( len( ph.primitive ), 3, 3 ) )
    nimag = nbad = 0
    step = _step( ph )
    for i in range( 0, len( q ), step ):
        ph.run_qpoints( q[i:i+step], with_eigenvectors = True )
        f = ph.qpoints.frequencies
        nimag += int( ( f < -_FMIN_FINE ).sum() )
        nbad += int( ( f < -fmin ).sum() )
        U += _dmat( ph, f, ph.qpoints.eigenvectors, w[i:i+step], temperature,
                    fmin )
    return U, nimag, nbad

def _symmetrised( ph, U, grids ):
    # Displacement matrices U (cartesian, per atom of the primitive cell)
    # averaged over the operations of the space group of the primitive cell
    # which map each grid of q-points (points per reciprocal lattice vector
    # along each axis, rows of grids) onto itself.
    ops = ph.primitive_symmetry.symmetry_operations
    L = ph.primitive.cell.T
    x = ph.primitive.scaled_positions
    K = np.asarray( grids, dtype = float )
    out = np.zeros_like( U )
    n = 0
    for r, t in zip( ops['rotations'], ops['translations'], strict = True ):
        Rq = np.linalg.inv( r ).T
        Rk = K[:, :, None] * Rq[None] / K[:, None, :]
        if np.abs( Rk - np.rint( Rk ) ).max() > 1e-6:
            continue
        n += 1
        R = L @ r @ np.linalg.inv( L )
        d = ( x @ r.T + t )[:, None, :] - x[None, :, :]
        d -= np.rint( d )
        out[np.argmin( np.linalg.norm( d, axis = 2 ), axis = 1 )] \
            += R @ U @ R.T
    return out / n

def gamma_plan( ph, mesh, *, block = 2, refine = 5, levels = 3 ):
    # The grids of gamma_correction for a Gamma-centred mesh: per level
    # (b, r), integer arrays per axis, for the 2b+1 cells around Gamma of
    # the grid before (the mesh at the first level) along each axis, each
    # divided into r. The cells are scaled per axis by the frequencies of
    # the three lowest modes (a branch each, in order) one cell from Gamma
    # along each axis, from their slopes next to Gamma (a step of 1/(n
    # refine) along each axis, n the largest of the mesh). For each branch,
    # b is raised where the cells are short for it, to (block+1/2)s/s_i-1/2
    # at the first level and s/(2s_i)-1/2 after (s_i: the frequency along
    # axis i, s: the largest), and r lowered, to the smallest odd number not
    # below refine s_i/(1.25 s). Per axis, the largest b (at most what the
    # grid before holds) and r of the branches are taken. A level with r
    # below refine along an axis is not counted in levels, and the next
    # level starts from block again, up to levels+3 levels in all (so fewer
    # than levels full levels if the cells stay anisotropic: gamma_correction
    # reports the number). Isotropic cells (e.g. cubic crystals) give b =
    # block at the first level and 0 after, r = refine.
    N = np.asarray( mesh )
    dq = 1.0 / ( N.max() * refine )
    ph.run_qpoints( np.eye( 3 ) * dq )
    s = np.sort( np.abs( ph.qpoints.frequencies ), axis = 1 )[:, :3].T / N
    s = np.maximum( s, 1e-6 * s.max() + 1e-12 )
    plan, cap, base, full = [], ( N - 1 ) // 2, block, 0
    while full < levels and len( plan ) < levels + 3:
        rel = s / s.max( axis = 1, keepdims = True )
        r = _oddceil( refine * rel / 1.25 ).max( axis = 0 )
        b = np.minimum( cap, np.rint( ( base + 0.5 ) / rel - 0.5 )
                        .astype( int ).max( axis = 0 ) )
        plan.append( ( b, r ) )
        cap, s = ( ( 2 * b + 1 ) * r - 1 ) // 2, s / r
        if np.all( r == refine ):
            full, base = full + 1, 0
    return plan

def _count( plan ):
    # Number of q-points of the finer grids of a plan (gamma_plan).
    return sum( int( np.prod( ( 2 * b + 1 ) * r ) ) - 1
                + ( int( np.prod( 2 * b + 1 ) ) - 1 if i else 0 )
                for i, ( b, r ) in enumerate( plan ) )

def _refined( ph, N, plan, temperature, fmin ):
    # Sum over the grids of a plan (gamma_plan) for a mesh of N, less the
    # points of the grid before of each level after the first, with the
    # weights of that mesh (modes above fmin THz). Returns the sum, the
    # number of modes below -_FMIN_FINE THz on the grids, the numbers below
    # -fmin THz per level, and the number of q-points.
    N = np.asarray( N )
    nq = int( np.prod( N ) )
    add, sub = [], []
    M = np.ones( 3, dtype = int )
    for lev, ( b, r ) in enumerate( plan ):
        if lev:
            p = _points( b )
            sub.append( ( p[np.any( p != 0, axis = 1 )] / ( N * M ),
                          1.0 / ( nq * M.prod() ) ) )
        M = M * r
        g = _points( ( ( 2 * b + 1 ) * r - 1 ) // 2 )
        add.append( ( g[np.any( g != 0, axis = 1 )] / ( N * M ),
                      1.0 / ( nq * M.prod() ) ) )
    U = np.zeros( ( len( ph.primitive ), 3, 3 ) )
    nimag, nbad, n = 0, [], 0
    for sign, parts in ( ( 1, add ), ( -1, sub ) ):
        for q, w in parts:
            u, ni, nb = _qsum( ph, q, np.full( len( q ), w ), temperature,
                               fmin )
            U += sign * u
            n += len( q )
            if sign > 0:
                nimag += ni
                nbad.append( nb )
    return U, nimag, nbad, n

def _grids( meshes ):
    # Points per reciprocal lattice vector along each axis of the grids of
    # (mesh, plan) pairs, for _symmetrised.
    K = []
    for n, plan in meshes:
        K.append( np.asarray( n ) )
        for _, r in plan:
            K.append( K[-1] * r )
    return K

def _joint( plan, N, N2 ):
    # Plans for a mesh N and a coarser mesh N2 with the same cells around
    # Gamma, from a plan for N: per level and axis, the same b where the
    # cells hold at most half of the region of the level before on the
    # coarser mesh (b lowered to that), or the whole region on both where
    # it is whole on N.
    pN, p2 = [], []
    LN, L2 = np.asarray( N ), np.asarray( N2 )
    for b, r in plan:
        whole = 2 * b + 1 >= LN
        bs = np.maximum( 0, np.minimum( b, ( L2 // 2 - 1 ) // 2 ) )
        bN = np.where( whole, ( LN - 1 ) // 2, bs )
        b2 = np.where( whole, ( L2 - 1 ) // 2, bs )
        pN.append( ( bN, r ) )
        p2.append( ( b2, r ) )
        LN, L2 = ( 2 * bN + 1 ) * r, ( 2 * b2 + 1 ) * r
    return pN, p2

def _coarser( N, nmin ):
    # An odd mesh about half of N with nearly the same ratio along each
    # axis, or None if it would have fewer than nmin points along an axis.
    N = np.asarray( N )
    best = None
    for rho in np.linspace( 1.6, 2.4, 81 ):
        N2 = 2 * np.rint( ( N / rho - 1 ) / 2 ).astype( int ) + 1
        if N2.min() < nmin:
            continue
        lr = np.log( N / N2 )
        key = ( round( lr.max() - lr.min(), 6 ), abs( rho - 2 ) )
        if best is None or key < best[0]:
            best = ( key, N2 )
    return None if best is None else best[1]

def gamma_correction( ph, temperature, *, freq_min = 0.05, fmin_fine = None,
                      block = None, refine = 5, levels = 3,
                      richardson = True, richardson_nmin = 9,
                      umesh = None ):
    # Correction to the cartesian displacement matrices (Aa^2, per atom of
    # the primitive cell) of phonopy on the current mesh of ph (run_mesh
    # Gamma-centred, odd, without symmetry, modes above freq_min THz). The
    # mesh samples the 1/E of the acoustic modes poorly next to Gamma and
    # leaves them out at Gamma: an error of order 1/n in the msd for a mesh
    # of n (a few per cent at room temperature for a mesh of 80 Aa).
    # The cells around Gamma are sampled again on finer grids (gamma_plan
    # with block, refine and levels, without q = 0, modes above fmin_fine),
    # less the terms of the mesh in them. This alone leaves a share of the
    # error of the mesh, still of order 1/n: for Si and MgO at 293 K, 8.5%
    # with block 2 and 11% with block 1 (Si on a mesh of 25: -0.21% instead
    # of -2.47%, against a mesh of 201 extrapolated to infinity). With
    # richardson, the same is done for a mesh about half as fine (_coarser,
    # at least richardson_nmin points along each axis, else left out), with
    # the same cells around Gamma on both (_joint: cells that would hold
    # more than half of the coarser mesh, or of the region before, are cut
    # down to that on both), and the two corrected results are extrapolated
    # as c + a/n. This takes the error for Si on a mesh of 25 to -0.009%
    # (MgO on 33: below 0.001%, Al2O3 on 13 and 21: -0.015% to 0). At 10 K,
    # where the error is not quite of order 1/n, it is +0.024% instead of
    # -0.030%. Large cells at a mesh of 80 Aa (n below about 17) get no
    # step: CaSiO3 (30 atoms) on 11 keeps -0.59% to -0.08% per diagonal
    # component (-5.7% to -1.1% without any correction). A coarser mesh of
    # 5 or 7 does not help there: the cells that fit in half of it are too
    # few, and the step fails the test below. The step is not taken
    # (richardson None, the reason in richardson_skipped) if its grids have
    # imaginary modes, or if it would change a component of the matrix of
    # an atom by more than a quarter of the correction of that component
    # (plus 1% of the largest, both averaged as below), as it would outside
    # the range where the error goes as 1/n. umesh: the displacement
    # matrices of the mesh, if at hand (else computed again): they must
    # come from the current mesh of ph, the same temperature and freq_min
    # (only the shape is checked). The
    # correction is averaged over the operations of the space group that
    # map the mesh and the finer grids onto themselves, as the cells are not
    # a symmetric region. Modes below -fmin_fine are left out like the
    # others below fmin_fine, and counted per level (n_below_cut). On the
    # first finer grid, whose spacing is still on the scale of the mesh,
    # they mean an instability (as for PbS from the Materials Project): the
    # msd is not well defined and the correction would be arbitrary, so it
    # is not applied (zero, applied False, the reason in skipped). On the
    # deeper levels they are a small pocket at Gamma, such as a slight
    # breach of the acoustic sum rule, of small weight: the correction is
    # applied, without the Richardson step.
    # block: by default 2, or 1 if the finer grids of 2 would have more than
    # twice the q-points of the mesh and more than 40000/(atoms of the
    # primitive cell), as for large cells (phonopy takes a time per q-point
    # that grows with the cell). For isotropic cells the finer grids have
    # 15872 q-points with 2 and 3622 with 1, whatever the mesh.
    # fmin_fine: by default 1e-3 THz, or freq_min if raised above 0.05 (so
    # that modes left out of the mesh are left out near Gamma too).
    # Returns the correction and a dict: plan (the grids, [b, r] per level),
    # full_levels (levels refined along all axes, see gamma_plan), qpoints
    # (number of q-points computed), n_imaginary (number of modes below
    # -1e-3 THz on the finer grids: if not 0, the msd is not well defined),
    # n_below_cut, applied, skipped, richardson (the coarser mesh, or None) and
    # richardson_skipped.
    if int( refine ) != refine or refine < 1 or refine % 2 == 0:
        raise ValueError( f'refine must be a positive odd integer: {refine}' )
    if int( levels ) != levels or levels < 1:
        raise ValueError( f'levels must be an integer of at least 1: {levels}' )
    if block is not None and ( int( block ) != block or block < 0 ):
        raise ValueError( f'block must be a non-negative integer: {block}' )
    N = np.asarray( ph.mesh.mesh_numbers )
    nq = int( np.prod( N ) )
    if umesh is not None and np.shape( umesh ) != ( len( ph.primitive ), 3,
                                                    3 ):
        raise ValueError( 'umesh must have the shape (atoms of the primitive '
                          f'cell, 3, 3): {np.shape( umesh )}' )
    g = ph.mesh.qpoints * N
    if ( np.any( N % 2 == 0 ) or len( g ) != nq
         or np.abs( g - np.rint( g ) ).max() > 1e-6
         or np.any( ph.mesh.weights != 1 ) ):
        raise ValueError( 'gamma_correction needs an odd Gamma-centred mesh '
                          'without symmetry (weights 1/nq)' )
    if fmin_fine is None:
        fmin_fine = _FMIN_FINE if freq_min <= 0.05 else freq_min
    plan = gamma_plan( ph, N, block = 2 if block is None else block,
                       refine = refine, levels = levels )
    if block is None and _count( plan ) > max( 2 * nq,
                                               4e4 / len( ph.primitive ) ):
        plan = gamma_plan( ph, N, block = 1, refine = refine,
                           levels = levels )
    g = np.rint( g )
    g -= N * np.rint( g / N )
    zero = np.zeros( ( len( ph.primitive ), 3, 3 ) )

    def corrected( plan ):
        # correction of the mesh with a plan, numbers of modes below
        # -_FMIN_FINE and -fmin_fine THz, q-points
        U, nimag, nbad, n = _refined( ph, N, plan, temperature, fmin_fine )
        sel = np.all( np.abs( g ) <= plan[0][0], axis = 1 )
        return U - _dmat( ph, ph.mesh.frequencies[sel],
                          ph.mesh.eigenvectors[sel],
                          np.full( sel.sum(), 1.0 / nq ), temperature,
                          freq_min ), nimag, nbad, n

    def described( plan ):
        return [ [ [ int( x ) for x in b ], [ int( x ) for x in r ] ]
                 for b, r in plan ]

    dU, nimag, nbad, nqf = corrected( plan )
    info = { 'plan' : described( plan ),
             'full_levels' : sum( bool( np.all( r == refine ) )
                                  for _, r in plan ),
             'qpoints' : nqf, 'n_imaginary' : nimag, 'applied' : True,
             'skipped' : None, 'richardson' : None,
             'richardson_skipped' : None }
    info['n_below_cut'] = nbad
    if nbad[0]:
        info.update( applied = False, skipped = f'{nbad[0]} modes below '
                     f'-{fmin_fine:g} THz on the first finer grid' )
        return zero, info
    N2 = _coarser( N, richardson_nmin ) if richardson else None
    if richardson and N2 is None:
        info['richardson_skipped'] = 'mesh too coarse'
    grids = [ ( N, plan ) ]
    if N2 is not None:
        pN, p2 = _joint( plan, N, N2 )
        dN, nbadN = dU, [ 0 ]
        if any( np.any( x[0] != y[0] )
                for x, y in zip( pN, plan, strict = True ) ):
            dN, _, nbadN, n = corrected( pN )
            info['qpoints'] += n
        # the corrected result on the coarser mesh:
        p = _points( ( N2 - 1 ) // 2 )
        p = p[np.any( np.abs( p ) > p2[0][0], axis = 1 )]
        U2, _, _ = _qsum( ph, p / N2, np.full( len( p ), 1.0
                                               / np.prod( N2 ) ),
                          temperature, freq_min )
        R2, _, nbadR, n = _refined( ph, N2, p2, temperature, fmin_fine )
        info['qpoints'] += len( p ) + n
        if umesh is None:
            umesh = zero.copy()
            step = _step( ph )
            for i in range( 0, nq, step ):
                f = ph.mesh.frequencies[i:i+step]
                umesh += _dmat( ph, f, ph.mesh.eigenvectors[i:i+step],
                                np.full( len( f ), 1.0 / nq ), temperature,
                                freq_min )
        rho = ( nq / np.prod( N2 ) )**( 1 / 3 )
        K = _grids( [ ( N, pN ), ( N2, p2 ) ] )
        step = _symmetrised( ph, umesh + dN - U2 - R2, K ) / ( rho - 1 )
        sN = _symmetrised( ph, dN, K )
        tol = 0.25 * np.abs( sN ) + 0.01 * np.abs( sN ).max( axis = ( 1, 2 ),
                                                           keepdims = True )
        if sum( nbad ) or sum( nbadN ) or sum( nbadR ):
            info['richardson_skipped'] = 'modes below -fmin_fine on the ' \
                'finer grids'
        elif np.any( np.abs( step ) > tol ):
            info['richardson_skipped'] = 'step larger than a quarter of the ' \
                'correction'
        else:
            dU = dN + step
            info.update( plan = described( pN ),
                         richardson = [ int( x ) for x in N2 ] )
            grids = [ ( N, pN ), ( N2, p2 ) ]
    return _symmetrised( ph, dU, _grids( grids ) ), info

def analyse( ph, *, temperature, sites, labels = None, shift = ( 0, 0, 0 ),
             rotation = None, cell = None, length = 80.0, de = 0.0005,
             sigma_thz = 0.08, dos_qmax = 3e6, freq_min = 0.05,
             gamma_refine = True, gamma_block = None, freq_min_fine = None,
             gamma_richardson = True ):
    # Analyses phonons on a mesh (see mesh_numbers). sites maps labels to
    # fractional positions of the sites to analyse, which rotated and plus
    # shift are positions in the unit cell of phonopy (rotation: as from
    # match_setting, default same axes). cell: the cell (rows, Aa, same
    # cartesian axes) of the sites and uij, if not the unit cell of phonopy
    # (e.g. the conventional cell for a primitive one). The rotation acts on
    # fractional coordinates of that cell, so the cell of the sites is that
    # cell times the rotation (the cartesian displacements are not rotated,
    # which would be right only for cells along the cartesian axes). labels
    # maps phonopy symbols to our labels (e.g. H to D).
    # Returns a dict with mesh info, per-element msd and mean energy, and per
    # site uij (CIF convention), principal axes (with msd from their VDOS as a
    # check) and curves (normalised to 1/eV, on egrid in eV). Element curves
    # use a denser symmetry-reduced mesh (up to dos_qmax q-points times atoms),
    # as the low energy part matters for the msd. Modes below freq_min (THz)
    # are left out (raise it if phonopy's thermal displacements fail for an
    # unstable calculation). With gamma_refine, the displacements (uij, msd
    # per element and per axis) include gamma_correction of the cells around
    # Gamma (with freq_min, block gamma_block, fmin_fine freq_min_fine and
    # richardson gamma_richardson), the curves do not. Then msd_mesh of each
    # element is the msd without it, and gamma the dict of gamma_correction
    # (None without it). A line is printed if gamma_correction finds
    # imaginary modes (gamma n_imaginary, the msd is not well defined then),
    # and says if the correction was not applied for them.
    labels = labels or {}
    mesh = mesh_numbers( ph, length )
    ph.run_mesh( mesh, with_eigenvectors = True, is_mesh_symmetry = False,
                 is_gamma_center = True )
    f, ev = ph.mesh.frequencies, ph.mesh.eigenvectors
    E = f * THZ2EV
    nq = len( f )
    emax = math.ceil( E.max() * 1.05 / 0.01 ) * 0.01
    egrid = np.arange( 0.0, emax + 0.5 * de, de )
    sigma = sigma_thz * THZ2EV
    ph.run_thermal_displacement_matrices( temperatures = [ temperature ],
                                          freq_min = freq_min )
    Ucart = ph.thermal_displacement_matrices.thermal_displacement_matrices[0]
    prim, uc = ph.primitive, ph.unitcell
    dU, gam = np.zeros( ( len( prim ), 3, 3 ) ), None
    if gamma_refine:
        dU, gam = gamma_correction( ph, temperature, freq_min = freq_min,
                                    fmin_fine = freq_min_fine,
                                    block = gamma_block,
                                    richardson = gamma_richardson,
                                    umesh = Ucart )
        if gam['n_imaginary']:
            print( f'phonons.analyse: {gam["n_imaginary"]} imaginary modes '
                   'near Gamma, the msd is not well defined'
                   + ( '' if gam['applied'] else
                       ' (gamma correction not applied)' ) )
    Umesh, Ucart = Ucart, Ucart + dU
    syms = [ labels.get( s, s ) for s in prim.symbols ]
    kT = _kB * temperature
    good = f > freq_min

    def msd_along( k, v ):
        w = np.abs( np.einsum( 'a,qab->qb', v, ev[:, 3*k:3*k+3, :] ) )**2
        return w, float( _hbar2_2amu / ph.masses[k] * (
            w[good] / nq / E[good] / np.tanh( E[good] / ( 2 * kT ) ) ).sum()
                         + v @ dU[k] @ v )

    nat = len( syms )
    dl = length * ( dos_qmax / nat / np.prod( mesh ) )**( 1 / 3 )
    ph.run_mesh( mesh_numbers( ph, max( length, dl ) ),
                 with_eigenvectors = True, is_mesh_symmetry = True,
                 is_gamma_center = True )
    Ed = ph.mesh.frequencies * THZ2EV
    evd, qw = ph.mesh.eigenvectors, ph.mesh.weights
    # smearing scaled with the q spacing, but not below half a bin:
    sigd = max( 0.5 * de, sigma * mesh[0] / ph.mesh.mesh_numbers[0] )

    res = { 'mesh' : [ int( x ) for x in mesh ],
            'dos_mesh' : [ int( x ) for x in ph.mesh.mesh_numbers ],
            'temperature' : temperature,
            'n_imaginary' : int( ( f < -0.05 ).sum() ),
            'min_frequency_THz' : float( f.min() ), 'gamma' : gam,
            'elements' : {},
            'sites' : {}, 'curves' : { 'egrid' : egrid } }
    for el in dict.fromkeys( syms ):
        ks = [ k for k, s in enumerate( syms ) if s == el ]
        w = qw[:, None] * sum( ( np.abs( evd[:, 3*k:3*k+3, :] )**2 )
                               .sum( axis = 1 ) for k in ks )
        g = _normalised( egrid, _smear( Ed, w, egrid, sigd ) )
        res['curves'][el] = g
        msd = np.mean( [ np.trace( Ucart[k] ) / 3 for k in ks ] )
        res['elements'][el] = {
            'msd' : float( msd ),
            'msd_mesh' : float( np.mean( [ np.trace( Umesh[k] ) / 3
                                           for k in ks ] ) ),
            'mean_energy' : float( np.trapezoid( egrid * g, egrid ) ) }
    A = uc.cell.T if cell is None else np.asarray( cell ).T
    if rotation is not None:
        A = A @ np.asarray( rotation )
    Ainv = np.linalg.inv( A )
    Ninv = np.diag( 1.0 / np.linalg.norm( Ainv, axis = 1 ) )
    for lbl, pos in sites.items():
        p = np.linalg.solve( uc.cell.T, A @ np.asarray( pos ) )
        d = uc.scaled_positions - p - np.asarray( shift )
        d -= np.round( d )
        j = int( np.argmin( np.linalg.norm( d, axis = 1 ) ) )
        if np.linalg.norm( d[j] ) > 0.03:
            raise SystemExit( f'no atom of phonopy at {pos} (closest: '
                              f'{uc.scaled_positions[j]})' )
        df = ( uc.positions[j] - prim.positions ) @ np.linalg.inv( prim.cell )
        k = int( np.argmin( np.linalg.norm( df - np.round( df ), axis = 1 ) ) )
        Uc = Ucart[k]
        U = Ninv @ Ainv @ Uc @ Ainv.T @ Ninv
        evals, V = _lattice_axes( *np.linalg.eigh( Uc ), A )
        axes = []
        for i in range( 3 ):
            w, msd = msd_along( k, V[:, i] )
            lat = np.linalg.solve( A, V[:, i] )
            name = f'{lbl}[{_uvw_label( lat ) or i}]'
            res['curves'][name] = _normalised( egrid,
                                               _smear( E, w, egrid, sigma ) )
            axes.append( { 'name' : name, 'direction' : ( lat / np.abs(
                lat ).max() ).round( 4 ).tolist(), 'U' : float( evals[i] ),
                           'U_from_vdos' : msd } )
        res['sites'][lbl] = { 'position_phonopy' : uc.scaled_positions[j]
                              .round( 5 ).tolist(),
                              'uij' : [ float( U[a, b] ) for a, b in _ij ],
                              'axes' : axes }
    return res

def write_curves( path, res, title ):
    # Curves of analyse() as a text table (4 significant digits).
    c = res['curves']
    keys = [ k for k in c if k != 'egrid' ]
    lines = [ f'# {title}, VDOS per element and per principal axis of the',
              '# displacements of a site (each normalised to 1/eV).',
              '# Columns: E(eV) ' + ' '.join( keys ) ]
    for i, e in enumerate( c['egrid'] ):
        lines.append( f'{e:.4f} ' + ' '.join( f'{c[k][i]:.4g}'
                                              for k in keys ) )
    path.write_text( '\n'.join( lines ) + '\n' )

def ncmat_vdos( path, column = 1, emin = 0.002 ):
    # A curve of write_curves() for a data file: from emin (NCrystal
    # extrapolates as E^2 below), to the last non-zero point, with 5
    # significant digits. Returns egrid (emin,emax) and density.
    E, g = np.loadtxt( path, usecols = ( 0, column ), unpack = True )
    sel = emin - 1e-9 <= E
    E, g = E[sel], g[sel]
    n = np.nonzero( g > 1e-6 * g.max() )[0].max() + 1
    return ( float( E[0] ), float( E[n-1] ) ), [
        float( f'{x:.5g}' ) for x in g[:n] / g.max() ]

def warp( E, s, e1, e2 ):
    # Energies below e1 scaled by s, tapering linearly to 1 at e2.
    w = np.clip( ( e2 - E ) / ( e2 - e1 ), 0.0, 1.0 )
    return E * ( 1.0 + ( s - 1.0 ) * w )

def warped( curve, f ):
    # Curve ((emin,emax), density) of ncmat_vdos() with energies E mapped to
    # f(E) (increasing, e.g. warp()), resampled on a uniform grid of as many
    # points (density transformed with df/dE, normalised to max 1, 5
    # significant digits).
    ( e0, e9 ), g = curve
    E = np.linspace( e0, e9, len( g ) )
    Ew = f( E )
    gw = np.asarray( g ) / np.gradient( Ew, E )
    En = np.linspace( Ew[0], Ew[-1], len( g ) )
    gn = np.interp( En, Ew, gw )
    return ( float( En[0] ), float( En[-1] ) ), [
        float( f'{x:.5g}' ) for x in gn / gn.max() ]
