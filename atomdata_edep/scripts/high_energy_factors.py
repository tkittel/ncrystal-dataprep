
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
"""How the curves above 1 keV are adjusted to NCrystal's values at 2200 m/s: the
factors for absorption and scattering needed at 1 keV, how they would continue
if the scattering lengths and the 1/v absorption were changed by the same amount
at all energies, and where they should reach 1.

Needs the files written by export_amplitudes.py and high_energy.py."""

import endfres
import NCrystal as nc
import numpy as np
from check_prototype import Element
from endfres import abundances
from reference_values import factors

ENERGIES = 1e3 * np.array( [ 1, 3, 10, 30, 100, 300, 1000 ] ) # eV
ENDS = ENERGIES[1:]
WHAT = 'absorption', 'scattering'

def largest( res, n ):
    """The largest factors at 1 keV, and what they would be above"""
    for k, what in enumerate( WHAT ):
        order = sorted( res, key = lambda x, k = k : -abs( np.log(
            max( res[x][k][0], 1e-3 ) ) ) )
        print( f'{what}, energies in keV:' )
        print( ' '*7 + ''.join( f'{e/1e3:7g}' for e in ENERGIES ) )
        for x in order[:n]:
            print( f'  {x:5}' + ''.join( f'{f:7.2f}' for f in res[x][k] ) )
        print()

def compare_ends( res ):
    """Factors which change evenly in log(E) from their value at 1 keV to 1"""
    print( 'Scattering: average ratio of these factors to those which change'
           ' gradually to 1\nat some energy, for elements with a factor more'
           ' than 5% from 1 at 1 keV\n' )
    f = np.array( [ x[1] for x in res.values() if abs( x[1][0]-1 ) > 0.05 ] )
    at = slice( 1, 5 )
    print( f'{len( f )} elements   at (keV)'
           + ''.join( f'{e/1e3:7g}' for e in ENERGIES[at] ) )
    for end in ENDS:
        x = np.minimum( 1, np.log( ENERGIES/1e3 )/np.log( end/1e3 ) )
        gradual = 1 + ( f[:,:1]-1 )*( 1 - x*x*( 3 - 2*x ) )
        r = np.exp( np.abs( np.log( f/gradual ) ).mean( axis = 0 ) )
        print( f'  reach 1 at {end/1e3:4g} keV  '
               + ''.join( f'{y:7.2f}' for y in r[at] ) )

def hard_sphere():
    """Up to where a scattering length describes the scattering"""
    print( '\ns-wave scattering of a hard sphere with the radius used in ENDF'
           ' (1.23*A^(1/3)+0.8 fm),\nrelative to 4*pi*R^2:\n' )
    print( '         keV:' + ''.join( f'{e/1e3:7g}' for e in ENERGIES ) )
    for a in 45, 100, 200:
        kr = ( 1.23*a**( 1/3 ) + 0.8 ) * np.sqrt( ENERGIES/20.7e6 )
        print( f'  A={a:<4}     ' + ''.join( f'{x:7.2f}' for x in
                                            ( np.sin( kr )/kr )**2 ) )

def main():
    zs = [ z for z in range( 1, 93 ) if abundances( z ) ]
    elements = { endfres.symbol( z ) : factors( Element( z ), z, 0, ENERGIES )
                 for z in zs }
    n = sum( all( abs( f[0]-1 ) <= 0.1 for f in x ) for x in elements.values() )
    print( f'Factors above 1 keV. For {n} of {len( elements )} natural'
           ' elements, both are\nwithin 10% of 1 at 1 keV.\n' )
    largest( elements, 12 )
    compare_ends( elements )
    hard_sphere()
    print( '\nIsotopes known to NCrystal, at 1 keV:' )
    folder = endfres.workdir / 'amplitudes'
    isotopes = { f'{endfres.symbol( z )}{a}' : factors( Element( z, a ), z, a )
                 for z, a in endfres.nuclides()
                 if ( folder / f'{z}_{a}.txt' ).exists()
                 and nc.atomDB( z, a, throwOnErrors = False ) }
    for k, what in enumerate( WHAT ):
        order = sorted( isotopes, key = lambda x, k = k : -abs( np.log(
            max( isotopes[x][k][0], 1e-3 ) ) ) )
        print( f'  {what}: ' + ', '.join( f'{x} {isotopes[x][k][0]:.2f}'
                                         for x in order[:10] ) )

if __name__ == '__main__':
    main()
