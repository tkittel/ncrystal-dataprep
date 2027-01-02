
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

"""Shared code: paths, nuclides, and scattering lengths from the resolved
resonance parameters (MF2 MT151) of ENDF files. Written from the formulas in
the ENDF-6 formats manual (BNL-203218-2018-INRE)."""

import functools
import os
import pathlib
import pickle
import re

import numpy as np

here = pathlib.Path(__file__).resolve().parents[1]
#Downloads and other large files stay outside the repository history:
workdir = pathlib.Path( os.environ.get( 'ATOMDATA_EDEP_WORKDIR' )
                        or here.parent / 'build' / 'atomdata_edep' )
endfdir = workdir / 'endf'
pendfdir = workdir / 'pendf'
sr88_b80 = workdir / 'n-038_Sr_088.endf' # from ENDF/B-VIII.0
# Highest energy (eV) of individual resonances, where it is not the one of ENDF.
# U235 has 1826 up to 1.2 keV, but NCrystal only needs their average.
LIMITS = { ( 92, 235 ) : 100.0 }
output = here / 'output'

E_THERMAL = 0.02529886 # eV (2200 m/s)
KBOLTZ = 8.617333262e-5 # eV/K
_k0 = 2.196807122623e-3 # k = _k0*A/(A+1)*sqrt(E), in 1/sqrt(barn), E in eV
# Im(b)=OPTICAL*x, x: cross section*sqrt(E) (barn*sqrt(eV)), b in sqrt(barn)
OPTICAL = 10 * np.sqrt( 1/2.07212e7 ) / ( 4*np.pi )
MT_ABSORPTION = ( 18, 102, 103, 104, 105, 106, 107, 113 )

def endf_files():
    """Path of the ENDF file of each nuclide (Z,A). These are for the ground
    states, except for Ta180: its ground state decays within hours, and natural
    Ta has an excited state of it."""
    res = {}
    for f in sorted( endfdir.rglob( 'n-*.endf' ) ):
        m = re.fullmatch( r'n-(\d+)_[A-Za-z]+_(\d+)(m1)?\.endf', f.name )
        if m:
            key = ( int( m[1] ), int( m[2] ) )
            if bool( m[3] ) == ( key == ( 73, 180 ) ):
                res[key] = f
    if not res:
        raise SystemExit( f'No ENDF files in {endfdir} (run fetch.py)' )
    return res

SYMBOLS = """
n H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V
Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc
Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu
Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi
Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm
"""
ELEMENTS = SYMBOLS.split()

def symbol( z ):
    return ELEMENTS[z]

# Tc, Pm and Ra do not occur naturally, and the values of NCrystal are for these
# isotopes.
ARTIFICIAL = { 43 : { 99 : 1.0 }, 61 : { 147 : 1.0 }, 88 : { 226 : 1.0 } }

@functools.cache
def _natural_abundances():
    res = dict( ARTIFICIAL )
    lines = ( here / 'data' / 'natural_abundances.csv' ).read_text()
    for line in lines.splitlines():
        if line[0].isdigit():
            z, element, a, fraction, _ = line.split( ',' )
            assert element == symbol( int( z ) )
            res.setdefault( int( z ), {} )[int( a )] = float(
                fraction.split( '(' )[0] )
    for z, d in res.items():
        total = sum( d.values() )
        assert abs( total - 1 ) < 2e-4
        res[z] = { a : w / total for a, w in d.items() }
    return res

def abundances( z ):
    """Natural abundances of an element as { A : fraction }, from
    data/natural_abundances.csv. Empty for elements which NCrystal does not
    have."""
    return _natural_abundances().get( z, {} )

def mass_ratio( key ):
    """Mass of a nuclide in units of the neutron mass."""
    return mass_ratio_of( endf_files()[key] )

def mass_ratio_of( path ):
    # Same for a file.
    with path.open() as fh:
        next( fh )
        return _num( next( fh )[11:22] )

def nuclides():
    """The nuclides considered: those of NCrystal's atom database, and those
    which its elements consist of."""
    import NCrystal as nc
    have = endf_files()
    return [ k for k in sorted( have )
             if k[1] in abundances( k[0] )
             or nc.atomDB( *k, throwOnErrors = False ) is not None ]

def _num( t ):
    # Number in the ENDF format, which can leave out the "e" ("1.23-4").
    t = t.replace( ' ', '' )
    return float( re.sub( r'(?<=[\d.])([+-])', r'e\1', t ) ) if t else 0.0

def _records( path, mfmt ):
    with path.open() as fh:
        return [ [ _num( line[i:i+11] ) for i in range( 0, 66, 11 ) ]
                 for line in fh if line[70:75] == mfmt ]

def _channel( j, spin, radius, kind, er, gn, gg, f1 = None, f2 = None ):
    # One s-wave spin channel: energies and widths (eV) of its resonances.
    zero = 0.0 * er
    return { 'J' : j, 'g' : ( 2*j + 1 ) / ( 2 * ( 2*spin + 1 ) ),
             'radius' : radius, 'kind' : kind, 'ER' : er, 'GN' : gn,
             'GG' : gg, 'GF1' : zero if f1 is None else f1,
             'GF2' : zero if f2 is None else f2 }

def _spins( spin ):
    return [ spin - 0.5, spin + 0.5 ] if spin > 0 else [ 0.5 ]

def _rmatrix_limited( path ):
    # LRF=7, parsed directly. Of the two radii of a channel, the first one
    # (APE) is for the phase shift, and the second only for penetrabilities.
    rec = _records( path, ' 2151' )
    npairs = int( rec[4][5] ) // 2
    pairs = [ rec[5+q] + rec[6+q] for q in range( 0, 2*npairs, 2 ) ]
    mt = [ int( p[9] ) for p in pairs ]
    elastic = mt.index( 2 )
    spin = abs( pairs[elastic][5] )
    awr = pairs[elastic][1] / pairs[elastic][0]
    pos = 5 + 2*npairs
    res = []
    for _ in range( int( rec[3][4] ) ):
        head = rec[pos]
        nch = int( head[5] )
        chans = rec[pos+1:pos+1+nch]
        pos += 1 + nch
        nres, nlines = int( rec[pos][3] ), int( rec[pos][5] )
        d = np.array( rec[pos+1:pos+1+nlines] )[:nres].reshape( nres, 6 )
        pos += 1 + nlines
        # Background terms are left out. Only Sr88 has one in its s-wave, and
        # it goes to infinity like log(E) at zero energy.
        for _ in range( int( head[2] ) ):
            if int( rec[pos][3] ) != 2:
                raise ValueError( 'background R-matrix not supported' )
            pos += 3
        if head[3] != 0:
            raise ValueError( 'tabulated phase shifts not supported' )
        pair = [ int( c[0] ) - 1 for c in chans ]
        swave = [ i for i in range( nch )
                  if pair[i] == elastic and chans[i][1] == 0 ]
        if not swave:
            continue
        w = [ d[:,1+i] for i in range( nch ) ]
        capture = sum( ( w[i] for i in range( nch ) if mt[pair[i]] == 102 ),
                       0.0 * d[:,0] )
        other = [ w[i] for i in range( nch )
                  if mt[pair[i]] not in ( 2, 102 ) ]
        res.append( _channel( abs( head[0] ), spin, chans[swave[0]][4], 'RM',
                              d[:,0], w[swave[0]], capture, *other[:2] ) )
    return res, awr

def _load( path ):
    # The s-wave channels and the mass ratio of a nuclide.
    import endf
    mat = endf.Material( path ).section_data[2,151]
    none = np.array( [] )
    for iso in mat['isotopes']:
        for r in iso['ranges']:
            if r['LRU'] == 0: # only a scattering radius
                s = r['SPI']
                return ( [ _channel( j, s, r['AP'], 'RM', none, none, none )
                           for j in _spins( s ) ],
                         _num( path.read_text().split( '\n' )[1][11:22] ) )
            if r['LRU'] != 1 or r['EL'] > 1:
                continue
            if r['LRF'] == 7:
                return _rmatrix_limited( path )
            sec = next( x for x in r['sections'] if x['L'] == 0 )
            s = abs( r['SPI'] )
            radius = r['AP']
            if not radius and 'APE' in r: # energy dependent: use lowest
                radius = float( np.atleast_1d( r['APE'].y )[0] )
            rm = r['LRF'] == 3
            if rm and sec['APL'] > 0:
                radius = sec['APL']
            res = []
            for j in _spins( s ):
                q = np.abs( np.abs( sec['AJ'] ) - j ) < 0.01
                f = [ sec['GFA'][q], sec['GFB'][q] ] if rm \
                    else [ sec['GF'][q] ]
                res.append( _channel( j, s, radius, 'RM' if rm else 'BW',
                                      sec['ER'][q], sec['GN'][q],
                                      sec['GG'][q], *f ) )
            return res, sec['AWRI']
    raise ValueError( 'no resolved resonance range' )

_cache = {}
def channels( key ):
    """The s-wave spin channels of nuclide (Z,A), and its mass in units of the
    neutron mass. Raises ValueError if the file has none we can use."""
    if key not in _cache:
        cf = workdir / 'channels' / f'{key[0]}_{key[1]}.pkl'
        if not cf.exists():
            try:
                res = _load( endf_files()[key] )
            except ( ValueError, StopIteration ) as e:
                res = str( e )
            cf.parent.mkdir( parents = True, exist_ok = True )
            cf.write_bytes( pickle.dumps( res ) )
        _cache[key] = pickle.loads( cf.read_bytes() )
    if isinstance( _cache[key], str ):
        raise ValueError( _cache[key] )
    return _cache[key]

def _neutron_widths( ch, ekin ):
    return np.outer( np.sqrt( ekin ),
                     ch['GN'] / np.sqrt( np.abs( ch['ER'] ) ) )

def _amplitude( ch, k, ekin ):
    # Free scattering length i(U-1)/(2k) in sqrt(barn), U: S-matrix element.
    phase = np.exp( -2j * k * ch['radius'] )
    er = ch['ER']
    if not len( er ):
        return 1j * ( phase - 1 ) / ( 2*k )
    gn = _neutron_widths( ch, ekin )
    de = er - ekin[:,None]
    if ch['kind'] == 'BW': # multi-level Breit-Wigner
        width = gn + ch['GG'] + ch['GF1'] + ch['GF2']
        u = phase * ( 1 + ( 1j * gn / ( de - 0.5j*width ) ).sum( 1 ) )
    else: # Reich-Moore, with up to two more channels (e.g. fission)
        den = 1 / ( de - 0.5j*ch['GG'] )
        amp = [ np.sqrt( np.abs( gn ) ) * np.sign( gn ) ] + [
            np.broadcast_to( np.sign( f ) * np.sqrt( np.abs( f ) ), gn.shape )
            for f in ( ch['GF1'], ch['GF2'] ) ]
        m = np.empty( ( len( ekin ), 3, 3 ), complex )
        for i in range( 3 ):
            for j in range( 3 ):
                m[:,i,j] = ( i == j ) - 0.5j*( amp[i]*amp[j]*den ).sum( 1 )
        u = phase * ( 2 * np.linalg.inv( m )[:,0,0] - 1 )
    return 1j * ( u - 1 ) / ( 2*k )

def _absorption( ch, k, ekin, b ):
    # Contribution to the absorption cross section (without the factor g).
    if not len( ch['ER'] ):
        return 0.0 * ekin
    if ch['kind'] == 'BW': # not unitary: sum of single level terms
        gn = _neutron_widths( ch, ekin )
        ga = ch['GG'] + ch['GF1'] + ch['GF2']
        return np.pi / k**2 * ( gn * ga / (
            ( ekin[:,None] - ch['ER'] )**2 + ( gn + ga )**2 / 4 ) ).sum( 1 )
    return -4*np.pi/k*b.imag - 4*np.pi*np.abs( b )**2

def wavenumber( ekin, awr ):
    """Wavenumber (1/sqrt(barn)) in the centre of mass system."""
    return _k0 * awr / ( awr + 1 ) * np.sqrt( ekin )

def evaluate( key, ekin, path = None ):
    """Bound coherent scattering length (complex, sqrt(barn), i.e. 10 fm),
    bound scattering and absorption cross sections (barn) at 0 K, from s-wave
    resonances. Negative imaginary parts mean absorption. The path is only
    needed for a file from another library."""
    chans, awr = channels( key ) if path is None else _load( path )
    k = wavenumber( ekin, awr )
    b = [ _amplitude( c, k, ekin ) for c in chans ]
    bound = ( awr + 1 ) / awr
    coh = sum( c['g'] * x for c, x in zip( chans, b, strict = True ) )
    sca = 4*np.pi*sum( c['g'] * np.abs( x )**2
                       for c, x in zip( chans, b, strict = True ) )
    absn = sum( c['g'] * _absorption( c, k, ekin, x )
                for c, x in zip( chans, b, strict = True ) )
    return coh*bound, sca*bound**2, absn

def resonances( key ):
    """Energies and total widths (eV) of the s-wave resonances."""
    ch = [ c for c in channels( key )[0] if len( c['ER'] ) ]
    if not ch:
        return np.zeros( 0 ), np.zeros( 0 )
    return ( np.concatenate( [ c['ER'] for c in ch ] ),
             np.concatenate( [ sum( np.abs( c[n] ) for n in
                                    ( 'GN', 'GG', 'GF1', 'GF2' ) )
                               for c in ch ] ) )

def level_strengths( key, poles ):
    """For each of the poles (eV) of swave_poles, the factor a (barn*eV^1.5) in
    a*Im(1/(pole-E)), the absorption cross section times sqrt(E) from this level
    alone."""
    chans, awr = channels( key )
    chans = [ c for c in chans if len( c['ER'] ) ]
    er = np.concatenate( [ c['ER'] for c in chans ] )
    area = np.concatenate( [
        c['g'] * np.abs( c['GN'] ) / np.sqrt( np.abs( c['ER'] ) )
        * ( np.abs( c['GG'] ) + np.abs( c['GF1'] ) + np.abs( c['GF2'] ) )
        for c in chans ] ) * np.pi / wavenumber( 1.0, awr )**2
    nearest = [ np.abs( er - p.real ).argmin() for p in poles ]
    return area[nearest] / -poles.imag

def _eigenvalue_near( d, g, shift ):
    # Eigenvalue closest to shift of diag(d) - i/2 g g^T, by inverse iteration
    # (Woodbury formula, so the time is linear in the number of levels).
    shift = shift * ( 1 + 1e-9 ) # not exactly at an eigenvalue
    r = 1 / ( d - shift )
    gr = g * r[:,None]
    small = np.linalg.inv( np.eye( g.shape[1] ) - 0.5j * g.T @ gr )
    x, last = r / np.abs( r ).max(), None
    for _ in range( 500 ):
        y = r * x
        y = y + 0.5j * gr @ ( small @ ( g.T @ y ) )
        i = np.abs( y ).argmax()
        ev = shift + x[i] / y[i]
        x = y / y[i]
        if last is not None and abs( ev - last ) < 1e-9 * abs( ev ):
            return ev
        last = ev
    raise RuntimeError( f'no convergence near {shift}' )

BOUND = -0.5 # eV, levels above this vary fast at low energies
def swave_poles( key, *, emax = 2500.0, broad = 1e-4 ):
    """The complex poles (eV) of the s-wave scattering lengths: E0 - i*width/2.
    Neutron widths are taken at the resonance energies, except for poles
    between 0 and emax with a relative width above broad, or between BOUND and
    0, where the variation of the widths of all resonances with energy is
    accounted for."""
    res = [ np.zeros( 0, complex ) ]
    for c in channels( key )[0]:
        if not len( c['ER'] ):
            continue
        def levels( energy, c = c ):
            # Diagonal and factors g of the level matrix diag(d) - i/2 g g^T,
            # which has the poles as eigenvalues (no g for Breit-Wigner)
            scale = 1.0 if energy is None else np.sqrt(
                energy / np.abs( c['ER'] ) + 0j )
            if c['kind'] == 'BW':
                return c['ER'] - 0.5j * ( scale * np.abs( c['GN'] ) + c['GG']
                                          + c['GF1'] + c['GF2'] ), None
            return c['ER'] - 0.5j * c['GG'], np.column_stack( [
                x * np.sign( c[n] ) * np.sqrt( np.abs( c[n] ) ) for n, x in
                ( ( 'GN', np.sqrt( scale + 0j ) ), ( 'GF1', 1.0 ),
                  ( 'GF2', 1.0 ) ) ] )
        d, g = levels( None )
        p = d if g is None else np.linalg.eigvals( np.diag( d )
                                                   - 0.5j * g @ g.T )
        for k in np.flatnonzero( ( p.real > BOUND ) & ( p.real < emax )
                                 & ( -2*p.imag > broad*p.real ) ):
            for _ in range( 6 ):
                d, g = levels( p[k] )
                q = ( d[ np.abs( d - p[k] ).argmin() ] if g is None
                      else _eigenvalue_near( d, g, p[k] ) )
                done = abs( q - p[k] ) < 1e-6 * abs( q )
                p[k] = q
                if done:
                    break
        res.append( p )
    return np.concatenate( res )

def _other_rml( path ):
    # Higher partial waves of LRF=7, as a list of energies and widths.
    rec = _records( path, ' 2151' )
    npairs = int( rec[4][5] ) // 2
    elastic = [ int( rec[6+q][3] ) for q in range( 0, 2*npairs, 2 ) ].index( 2 )
    shifted = rec[6+2*elastic][2] == 1
    awr = mass_ratio_of( path )
    pos = 5 + 2*npairs
    res = []
    for _ in range( int( rec[3][4] ) ):
        nch, nbackground = int( rec[pos][5] ), int( rec[pos][2] )
        chans = rec[pos+1:pos+1+nch]
        pos += 1 + nch
        nres, nlines = int( rec[pos][3] ), int( rec[pos][5] )
        d = np.array( rec[pos+1:pos+1+nlines] )[:nres].reshape( nres, 6 )
        pos += 1 + nlines
        for _ in range( nbackground ): # skip background R-matrix elements
            pos += 3 if rec[pos][3] in ( 2, 3 ) else 1
        if not any( int( c[0] ) - 1 == elastic and c[1] == 0 for c in chans ):
            er = d[:,0].copy()
            if shifted:
                # With shift factor S, boundary condition B and penetrability P,
                # resonances move by -G*(S-B)/(2*P). That is -G/(2*x) for l=1
                # and B=-1, with x the wave number times the radius.
                q = next( i for i, c in enumerate( chans )
                          if int( c[0] ) - 1 == elastic )
                if chans[q][1] == 1 and chans[q][3] == -1:
                    x = wavenumber( np.abs( er ), awr ) * chans[q][4]
                    er -= np.abs( d[:,1+q] ) / ( 2*x )
            res.append( er - 0.5j*np.abs( d[:,1:1+nch] ).sum( axis = 1 ) )
    return res

def other_poles( key ):
    """Poles (eV) of the resonances which are not s-wave."""
    import endf
    path = endf_files()[key]
    res = [ np.zeros( 0, complex ) ]
    for iso in endf.Material( path ).section_data[2,151]['isotopes']:
        for r in iso['ranges']:
            if r['LRU'] != 1:
                continue
            if r['LRF'] == 7:
                res += _other_rml( path )
                continue
            for x in r['sections']:
                if x['L'] > 0:
                    names = ( ( 'GN', 'GG', 'GFA', 'GFB' ) if r['LRF'] == 3
                              else ( 'GN', 'GG', 'GF' ) )
                    res.append( x['ER'] - 0.5j * sum( np.abs( x[n] )
                                                      for n in names ) )
    return np.concatenate( res )

def resolved_limit( key ):
    """Energy (eV) where the individual resonances end, or for nuclides without
    them, where averages of unresolved ones start (0 if neither)."""
    if key in LIMITS:
        return LIMITS[key]
    import endf
    mat = endf.Material( endf_files()[key] ).section_data[2,151]
    rs = [ r for iso in mat['isotopes'] for r in iso['ranges'] ]
    return max( ( r['EH'] for r in rs if r['LRU'] == 1 ), default =
                min( ( r['EL'] for r in rs if r['LRU'] == 2 ), default = 0.0 ) )

def tabulated( key, ekin ):
    """Absorption cross section times sqrt(E) and bound scattering cross section
    (barn) from the tables of cross sections in the file, which it adds to those
    from its resonance parameters."""
    lines = _tables( key )
    def parts( mt ):
        # Reactions with charged particles can be given for each state of the
        # nucleus only, e.g. MT=600-649 instead of MT=103
        if mt in lines or not 103 <= mt <= 107:
            return ( mt, )
        return range( 600 + 50*( mt - 103 ), 650 + 50*( mt - 103 ) )
    def total( mts ):
        return sum( ( _table( lines[i], ekin ) for mt in mts
                      for i in parts( mt ) if i in lines ), 0.0 * ekin )
    return ( total( MT_ABSORPTION ) * np.sqrt( ekin ),
             total( ( 2, ) ) * ( 1 + 1/mass_ratio( key ) )**2 )

def _tables( key ):
    # Records of all tables of cross sections in the file
    lines = {}
    with endf_files()[key].open() as fh:
        for line in fh:
            if line[70:72] == ' 3':
                lines.setdefault( int( line[72:75] ), [] ).append(
                    [ _num( line[i:i+11] ) for i in range( 0, 66, 11 ) ] )
    return lines

def _table( rec, ekin ):
    # Interpolation in a one-dimensional table of the ENDF format
    nr, n = int( rec[1][4] ), int( rec[1][5] )
    k = 2 + -( -nr // 3 )
    last, law = np.concatenate( rec[2:k] )[:2*nr].reshape( nr, 2 ).T
    x, y = np.concatenate( rec[k:] )[:2*n].reshape( n, 2 ).T
    i = np.clip( np.searchsorted( x, ekin, side = 'right' ) - 1, 0, n - 2 )
    law = law[ np.searchsorted( last, i + 2 ) ]
    with np.errstate( divide = 'ignore', invalid = 'ignore' ):
        u = np.where( np.isin( law, ( 3, 5 ) ),
                      np.log( ekin/x[i] ) / np.log( x[i+1]/x[i] ),
                      ( ekin - x[i] ) / ( x[i+1] - x[i] ) )
        linear = y[i] + ( y[i+1] - y[i] ) * u
        res = np.where( np.isin( law, ( 4, 5 ) ) & ( y[i]*y[i+1] > 0 ),
                        y[i] * np.abs( y[i+1]/y[i] )**u, linear )
    res = np.where( law == 1, y[i], res )
    return np.where( ( ekin >= x[0] ) & ( ekin <= x[-1] ), res, 0.0 )

def njoy_xs( key, mts, ekin, *, broadened ):
    """Sum of the cross sections of reactions mts from run_njoy.py, at 293.15 K
    or 0 K."""
    pre = 'T' if broadened else 'Z'
    with np.load( pendfdir / f'{key[0]}_{key[1]}.npz' ) as z:
        return sum( ( np.interp( ekin, z[f'{pre}{mt}_E'], z[f'{pre}{mt}_x'],
                                 left = 0, right = 0 )
                      for mt in mts if f'{pre}{mt}_E' in z ), 0.0 * ekin )

def njoy_grid( key, *, broadened = True, mt = 102 ):
    with np.load( pendfdir / f'{key[0]}_{key[1]}.npz' ) as z:
        return z[ ( 'T' if broadened else 'Z' ) + f'{mt}_E' ]
