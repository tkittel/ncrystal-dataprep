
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

def analyse( ph, *, temperature, sites, labels = None, shift = ( 0, 0, 0 ),
             rotation = None, cell = None, length = 80.0, de = 0.0005,
             sigma_thz = 0.08, dos_qmax = 3e6, freq_min = 0.05 ):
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
    # unstable calculation).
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
    syms = [ labels.get( s, s ) for s in prim.symbols ]
    kT = _kB * temperature
    good = f > freq_min

    def msd_along( k, v ):
        w = np.abs( np.einsum( 'a,qab->qb', v, ev[:, 3*k:3*k+3, :] ) )**2
        return w, float( _hbar2_2amu / ph.masses[k] * (
            w[good] / nq / E[good] / np.tanh( E[good] / ( 2 * kT ) ) ).sum() )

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
            'min_frequency_THz' : float( f.min() ), 'elements' : {},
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
