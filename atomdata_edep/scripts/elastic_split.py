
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

"""How much of the scattering by resonant elements is wrongly elastic, if
elastic scattering is all of the Doppler broadened scattering times the usual
elastic fraction?

In elastic scattering, the atoms are in the same phonon states before and after.
Its amplitude is the average of the scattering length f over the motion of the
atom, <f> (the Doppler broadened one, times the Debye-Waller factor). The cross
section of all scattering has the average of |f|^2 instead. So elastic
scattering is proportional to |<f>|^2 for each spin state and isotope, and the
rest,

    4*pi*(<|f|^2>-|<f>|^2),

belongs to inelastic scattering.

Shown for natural elements below 5 eV with a Debye model: the largest value of
this rest times the elastic fraction (the part put in the wrong place), relative
to all scattering, and where. Isotopes below 0.1% are left out."""

import multiprocessing
import warnings

import collect
import endfres
import numpy as np
from amplitude_format import Amplitude
from coherent_broadening import ELEMENTS, HB2, KB

LIMIT, EMAX = 100.0, 5.0

def debye( awr, theta, temp ):
    """Mean squared displacement (Aa^2) and effective temperature (K)."""
    x, w = np.polynomial.legendre.leggauss( 60 )
    om = KB * theta * ( x + 1 ) / 2
    rho = om**2 * w / np.sum( om**2 * w )
    coth = 1 / np.tanh( np.minimum( om / ( 2*KB*temp ), 300 ) )
    return ( HB2 / awr * np.sum( rho / om * coth ),
             np.sum( rho * om * coth ) / ( 2*KB ) )

def check( name ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    z, theta = ELEMENTS[name]
    parts = []
    for a, w in endfres.abundances( z ).items():
        if w < 1e-3:
            continue
        channels, awr = endfres.channels( ( z, a ) )
        limit = min( LIMIT, endfres.resolved_limit( ( z, a ) ) )
        parts += [ ( w, awr, Amplitude( c, awr, limit ) ) for c in channels ]
    res = []
    for temp in ( 293.15, 20.0, 1.0 ):
        msd, teff = zip( *( debye( awr, theta, temp )
                            for _, awr, _ in parts ), strict = True )
        e = np.unique( np.concatenate( [
            collect.make_grid( p.p, t, awr ) for ( _, awr, p ), t in
            zip( parts, teff, strict = True ) ] ) )
        e = e[ e < EMAX ]
        total, single, mean = 0.0, 0.0, 0.0
        for ( w, _, p ), t in zip( parts, teff, strict = True ):
            b, square = p( e, t )
            total = total + w * p.g * square
            single = single + w * p.g * np.abs( b )**2
            mean = mean + w * p.g * b
        x = 4 * e / HB2 * msd[0]
        elastic = -np.expm1( -x ) / x
        wrong = elastic * ( total - single ) / total
        i = np.argmax( wrong )
        res += [ wrong[i], e[i], elastic[i],
                 ( 1 - np.abs( mean[i] )**2 / single[i] ) ]
    return name, res

def main():
    print( 'Columns for each temperature: part in the wrong place, energy (eV),'
           ' elastic fraction there,\nand incoherent part of what is really'
           ' elastic\n' )
    print( '    ' + ''.join( f'{t:>35}' for t in
                             ( '293.15 K', '20 K', '1 K' ) ) )
    with multiprocessing.Pool() as pool:
        for name, r in pool.imap( check, ELEMENTS ):
            print( f'{name:4}' + ''.join(
                f'{r[i]:11.2%} {r[i+1]:7.3g} {r[i+2]:7.1%} {r[i+3]:7.1%}'
                for i in range( 0, len( r ), 4 ) ) )

if __name__ == '__main__':
    main()
