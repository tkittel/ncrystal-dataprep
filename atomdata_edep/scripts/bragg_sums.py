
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

"""Check on toy crystals (cubic, two elements) that Bragg cross sections with
an energy dependent scattering length follow exactly from cumulative sums over
planes, and what simpler treatments give. Writes output/bragg_sums.txt."""

import endfres
import numpy as np

MSD = 0.005 # mean squared displacement (Aa^2)
# Name, Z of the resonant element, lattice parameter (Aa), position of the
# other element, and its scattering length (10 fm):
CRYSTALS = ( ( 'GdN', 64, 5.0, 0.5, 0.936 ),
             ( 'SmN', 62, 5.05, 0.5, 0.936 ),
             ( 'EuO', 63, 5.14, 0.5, 0.5805 ),
             ( 'CdO', 48, 4.70, 0.5, 0.5805 ),
             ( 'CdTe', 48, 6.48, 0.25, 0.580 ),
             ( 'InP', 49, 5.87, 0.25, 0.513 ) )

def natural_b( z, e ):
    return sum( w * endfres.evaluate( ( z, a ), e )[0]
                for a, w in endfres.abundances( z ).items() )

def crystal( out, name, z, cell, pos, b_other ):
    n = np.arange( -14, 15 )
    hkl = np.array( np.meshgrid( n, n, n ) ).reshape( 3, -1 ).T
    n2 = ( hkl**2 ).sum( axis = 1 )
    fcc = ( hkl % 2 ).sum( axis = 1 ) % 3 == 0
    hkl = hkl[ fcc & ( n2 > 0 ) & ( n2 <= 196 ) ]
    d = cell / np.sqrt( ( hkl**2 ).sum( axis = 1 ) )
    order = np.argsort( -d, kind = 'stable' )
    hkl, d = hkl[order], d[order]
    dw = np.exp( -0.5 * MSD * ( 2*np.pi/d )**2 )
    g = 4 * dw # resonant element
    rest = 4*b_other*dw*np.exp( 2j*np.pi*pos*hkl.sum( axis = 1 ) )
    sums = [ np.cumsum( d * x ) for x in
             ( np.abs( g )**2, ( g*rest.conj() ).real,
               ( g*rest.conj() ).imag, np.abs( rest )**2 ) ]
    e = np.array( [ 0.01, 0.0253, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0 ] )
    b = natural_b( z, e )
    b0 = b[1].real
    out( f'\n{name}:' )
    for ekin, x in zip( e, b, strict = True ):
        m = d >= np.sqrt( 0.0818042 / ekin ) / 2
        if not m.any():
            continue
        exact = d * np.abs( x*g + rest )**2 * m
        const = d * np.abs( b0*g + rest )**2 * m
        s = [ c[m.sum()-1] for c in sums ]
        quad = abs( x )**2*s[0] + 2*x.real*s[1] - 2*x.imag*s[2] + s[3]
        f = ( abs( x )**2 + b_other**2 ) / ( b0**2 + b_other**2 )
        wrong = 0.5*np.abs( exact/exact.sum() - const/const.sum() ).sum()
        r = [ y / exact.sum() - 1 for y in ( quad, const.sum(),
                                             f*const.sum() ) ]
        out( f'{ekin:.4f} eV, b = {10*x.real:.1f}{10*x.imag:+.1f}i fm: sums '
             + ( 'below 1e-12' if abs( r[0] ) < 1e-12 else f'{r[0]:.1e}' )
             + f', constant {100*r[1]:+.0f}%, factor {100*r[2]:+.0f}%'
             f' (wrong planes {100*wrong:.0f}%)' )

def main():
    lines = [
        'Made by bragg_sums.py from ENDF/B-VIII.1. Errors of the Bragg cross',
        'section of toy crystals, against direct summation: with cumulative',
        'sums, with constant b, and with one overall factor on the curve for',
        'constant b, with the intensity this puts in the wrong planes.' ]
    for c in CRYSTALS:
        crystal( lines.append, *c )
    endfres.output.mkdir( exist_ok = True )
    ( endfres.output / 'bragg_sums.txt' ).write_text(
        '\n'.join( lines ) + '\n' )

if __name__ == '__main__':
    main()
