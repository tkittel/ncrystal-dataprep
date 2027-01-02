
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

"""First look at the data: which elements have energy dependent cross
sections, how well a few poles per resonance describe them, and how large
such a table is. Writes output/first_look.txt. The energy has a Gaussian
distribution, which is less accurate than the average in collect.py."""

import warnings

import endfres
import numpy as np
from scipy.special import wofz

warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf

EMIN = 1e-3 # eV, lower end when looking for changes
LIMITS = ( 0.1, 1.0, 5.0, 20.0 ) # eV
RANGES = ( ( 5.0, 30.0 ), ( 20.0, 60.0 ), ( 100.0, 200.0 ) )

def basis( ekin, emax, poles ):
    return np.column_stack( [ np.ones( len( ekin ) ), np.sqrt( ekin / emax ),
                              ekin / emax, poles.real, poles.imag ] )

def fit_nuclide( key, emax, ecut, digits = 7 ):
    """Describe b (complex), the scattering cross section and absorption *
    sqrt(E) up to emax by a smooth background and poles for resonances up to
    ecut. Returns the number of poles, the largest relative errors at 0 K, and
    a function giving the absorption at a temperature."""
    e0, width = endfres.resonances( key )
    awr = endfres.channels( key )[1]
    near = ( e0 > 0 ) & ( e0 < emax )
    s = np.sinh( np.linspace( 0, 6, 25 ) ) / np.sinh( 6 ) * 60
    e = np.unique( np.concatenate(
        [ np.geomspace( 1e-4, emax, 250 ) ]
        + [ a + w * np.r_[s,-s]
            for a, w in zip( e0[near], width[near], strict = True ) ] ) )
    e = e[ ( e >= 1e-4 ) & ( e <= emax ) ]
    b, sca, absn = endfres.evaluate( key, e )
    use = np.abs( e0 ) < ecut
    e0, width = e0[use], width[use]
    x = basis( e, emax, 1 / ( e0 - e[:,None] - 0.5j*width ) )
    def fit( y, weight ):
        # Small singular values are cut, else rounded coefficients fail.
        w = x * weight[:,None]
        norm = np.linalg.norm( w, axis = 0 )
        norm[norm==0] = 1
        c = np.linalg.lstsq( w / norm, y * weight, rcond = 1e-6 )[0] / norm
        return np.array( [ float( f'{v:.{digits-1}e}' ) for v in c ] )
    wb = 1 / np.sqrt( sca )
    ya = absn * np.sqrt( e )
    has_abs = ya.max() > 1e-9
    ca = fit( ya, 1 / np.maximum( ya, 1e-300 ) ) if has_abs else None
    fb = x @ fit( b.real, wb ) + 1j * ( x @ fit( b.imag, wb ) )
    err = [ np.abs( x @ fit( sca, 1 / sca ) / sca - 1 ).max(),
            np.abs( fb - b ).max() / np.sqrt( np.mean( sca ) / ( 4*np.pi ) ),
            np.abs( x @ ca / ya - 1 ).max() if has_abs else 0.0 ]
    def absorption( ekin, temperature ):
        d = np.sqrt( 4 * endfres.KBOLTZ * temperature * ekin / awr )[:,None]
        z = ( ekin[:,None] - e0 + 0.5j*width ) / d
        p = 1j * np.sqrt( np.pi ) * wofz( z ) / d
        return basis( ekin, emax, p ) @ ca / np.sqrt( ekin )
    return len( e0 ), err, absorption

def curves( key, e ):
    """b, scattering (0 K) and absorption (293.15 K, NJOY). Without usable
    resonances, b is taken from the scattering cross section."""
    bound = 1 + 1/endfres.mass_ratio( key )
    sca = endfres.njoy_xs( key, (2,), e, broadened = False ) * bound**2
    absn = endfres.njoy_xs( key, endfres.MT_ABSORPTION, e, broadened = True )
    try:
        b = endfres.evaluate( key, e )[0]
    except ValueError:
        b = np.sqrt( sca / ( 4*np.pi ) ) + 0j
    return b, sca, absn

def elements( out, e, data ):
    import NCrystal as nc
    i0 = np.argmin( np.abs( e - endfres.E_THERMAL ) )
    sel = [ ( e > EMIN ) & ( e < lim ) for lim in LIMITS ]
    lims = ' '.join( f'{x:>7g}' for x in LIMITS )
    out( '\nNatural elements. Largest change below the given energies (eV)'
         ' of absorption/(1/v)\n(%, 293.15 K), scattering cross section (%,'
         ' 0 K) and coherent scattering length (fm),\nrelative to 2200 m/s.'
         ' Then the scattering length at 2200 m/s from ENDF (complex)\nand'
         ' NCrystal (fm), and the absorption from ENDF and NCrystal (barn).\n' )
    out( f'El | {lims} | {lims} | {lims} |' )
    for z in range( 1, 93 ):
        ab = { a : w for a, w in endfres.abundances( z ).items()
               if ( z, a ) in data }
        if not ab:
            continue
        b, sca, absn = ( sum( w * data[z,a][i] for a, w in ab.items() )
                         / sum( ab.values() ) for i in range( 3 ) )
        g = absn * np.sqrt( e / e[i0] ) / max( absn[i0], 1e-30 )
        cols = [ ' '.join( f'{min( f * np.abs( y )[s].max(), 1e6 ):7.4g}'
                           for s in sel )
                 for f, y in ( ( 100, g - 1 ), ( 100, sca / sca[i0] - 1 ),
                               ( 10, b - b[i0] ) ) ]
        db = nc.atomDB( z )
        out( f'{endfres.symbol(z):2} | ' + ' | '.join( cols )
             + f' | {10*b[i0].real:.2f}{10*b[i0].imag:+.2f}i'
             f' {db.coherentScatLenFM():.2f} | {absn[i0]:.4g}'
             f' {db.captureXS():.4g}' )

def bragg_relevance( out, e, data ):
    i0 = np.argmin( np.abs( e - endfres.E_THERMAL ) )
    out( '\nNatural elements whose b shifts by more than 1% from its value at'
         ' 2200 m/s, relative to\n|b| or to 3 fm if |b| is smaller.\n' )
    for lim in ( 0.05, 0.1, 0.3, 1.0 ):
        s = ( e > EMIN ) & ( e < lim )
        found = []
        for z in range( 1, 93 ):
            ab = { a : w for a, w in endfres.abundances( z ).items()
                   if ( z, a ) in data }
            if not ab:
                continue
            b = sum( w * data[z,a][0] for a, w in ab.items() )
            x = np.abs( b - b[i0] )[s].max() / max( 0.3, abs( b[i0] ) )
            if x > 0.01:
                found.append( ( -x, endfres.symbol( z ) ) )
        out( f'Up to {lim:g} eV: {len(found)}: '
             + ' '.join( f'{n} ({-100*x:.0f}%)' for x, n in sorted( found ) ) )

def strong_absorbers( out, data ):
    import NCrystal as nc
    out( '\nNuclides absorbing more than 500 barn at 2200 m/s: NCrystal'
         ' and ENDF at 0 K (NJOY).\n' )
    e = np.array( [ endfres.E_THERMAL ] )
    for z, a in data:
        db = nc.atomDB( z, a, throwOnErrors = False )
        if db is None or db.captureXS() < 500:
            continue
        x = endfres.njoy_xs( ( z, a ), endfres.MT_ABSORPTION, e,
                             broadened = False )[0]
        out( f'{endfres.symbol(z)}{a}: {db.captureXS():g}, {x:.5g}'
             f' ({100*(x/db.captureXS()-1):+.1f}%)' )

def sizes( out, e, data ):
    i0 = np.argmin( np.abs( e - endfres.E_THERMAL ) )
    out( '\nPole description (10 numbers per resonance, 12 per nuclide, 7'
         ' digits). Only nuclides\nchanging by more than 1% are counted.'
         ' Errors: largest over energies at 0 K, against the\nENDF'
         ' resonance formulas, for scattering, b and absorption.\n' )
    for emax, ecut in RANGES:
        s = ( e > EMIN ) & ( e < emax )
        n, nres, errs = 0, 0, []
        for key, ( _, sca, absn ) in data.items():
            g = absn * np.sqrt( e / e[i0] ) / max( absn[i0], 1e-30 )
            if max( np.abs( sca / sca[i0] - 1 )[s].max(),
                    ( absn[i0] > 0.01 ) * np.abs( g - 1 )[s].max() ) < 0.01:
                continue
            try:
                np_, err, _ = fit_nuclide( key, emax, ecut )
            except ValueError:
                continue
            n, nres = n + 1, nres + np_
            errs.append( ( max( err ), key ) )
        num = 10*nres + 12*n
        v = [ x[0] for x in errs ]
        out( f'Up to {emax:g} eV: {n} nuclides, {nres} resonances, {num}'
             f' numbers, {num*4/1000:.0f} kB as float32. Error: median'
             f' {np.median(v):.1e}, 90% below {np.quantile(v,0.9):.1e}, worst '
             + ', '.join( f'{endfres.symbol(k[0])}{k[1]} {x:.2g}'
                          for x, k in sorted( errs )[:-5:-1] ) )

def doppler( out ):
    out( '\nLargest error (%) of the absorption at 293.15 K from the pole'
         ' description, against NJOY,\n0.01 eV to the given energy, and the'
         ' same without Doppler broadening (0 K, from the\nresonance'
         ' formulas).\n' )
    for key, emax in ( ( (45,103), 5 ), ( (48,113), 5 ), ( (49,115), 5 ),
                       ( (62,149), 5 ), ( (63,151), 5 ), ( (64,155), 5 ),
                       ( (64,157), 5 ), ( (66,161), 5 ), ( (68,167), 5 ),
                       ( (71,176), 5 ), ( (72,177), 5 ), ( (77,191), 5 ),
                       ( (79,197), 18 ), ( (92,238), 4 ) ):
        e = endfres.njoy_grid( key )
        e = e[ ( e > 0.01 ) & ( e < emax ) ]
        ref = endfres.njoy_xs( key, (102,), e, broadened = True )
        r = [ 100 * np.abs( x / ref - 1 ).max()
              for x in ( fit_nuclide( key, 20, 60 )[2]( e, 293.15 ),
                         endfres.evaluate( key, e )[2] ) ]
        out( f'{endfres.symbol(key[0])}{key[1]} to {emax} eV:'
             f' {r[0]:.2g}, without broadening {r[1]:.2g}' )

def main():
    lines = []
    e = np.geomspace( 1e-4, 100, 6000 )
    data = { k : curves( k, e ) for k in endfres.nuclides() }
    lines.append( 'Made by first_look.py from ENDF/B-VIII.1' )
    elements( lines.append, e, data )
    bragg_relevance( lines.append, e, data )
    strong_absorbers( lines.append, data )
    sizes( lines.append, e, data )
    doppler( lines.append )
    endfres.output.mkdir( exist_ok = True )
    ( endfres.output / 'first_look.txt' ).write_text(
        '\n'.join( lines ) + '\n' )

if __name__ == '__main__':
    main()
