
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

"""Do the isotopes in NCrystal give the values of the natural elements? Mixes
the isotopes of each element with their natural abundances, and lists the
elements with the largest differences."""

import endfres
import NCrystal as nc
from endfres import abundances

# Quantity, and the difference which is shown:
LIMITS = ( ( 'Scattering length (fm)', 0.1, 0.0 ),
           ( 'Absorption at 2200 m/s (barn)', 0.0, 0.02 ),
           ( 'All scattering (barn)', 0.0, 0.1 ) )

def values( atom ):
    return ( atom.coherentScatLenFM(), atom.captureXS(), atom.scatteringXS() )

def main():
    res = []
    for z in range( 1, 93 ):
        if len( abundances( z ) ) < 2:
            continue
        element = values( nc.atomDB( z ) )
        mix = [ 0.0 ] * 3
        for a, w in abundances( z ).items():
            for i, v in enumerate( values( nc.atomDB( z, a ) ) ):
                mix[i] += w * v
        res.append( ( endfres.symbol( z ), element, mix ) )
    print( f'Natural isotopes of {len( res )} elements in NCrystal, mixed with'
           ' their natural abundances.' )
    for i, ( name, atol, rtol ) in enumerate( LIMITS ):
        limit = f'{rtol:.0%}' if rtol else f'{atol:g} fm'
        rows = [ f'{symb:3}{element[i]:8.4g}{mix[i]:10.4g}'
                 f'{mix[i]/element[i]-1:9.1%}' for symb, element, mix in res
                 if ( abs( mix[i] - element[i] )
                      > max( atol, rtol * abs( element[i] ) ) ) ]
        print( f'\n{name}, differences above {limit}:',
               *( [ '    element  isotopes', *rows ] if rows else [ 'none' ] ),
               sep = '\n' )

if __name__ == '__main__':
    main()
