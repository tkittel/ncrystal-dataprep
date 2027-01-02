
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

"""What to use above the end of the individual resonances: averages of the last
part of the curves, or their values at 2200 m/s? Both are compared with the
averages of ENDF at higher energy, for all natural elements."""

import collect
import endfres
import numpy as np
from endfres import abundances

LIMITS = ( 25.0, 100.0, 1000.0 ) # eV

def average( e, y, lo, hi ):
    # over log(E)
    x = np.unique( np.concatenate( [ e[ ( e > lo ) & ( e < hi ) ],
                                     [ lo, hi ] ] ) )
    f = np.interp( x, e, y )
    return np.trapezoid( f / x, x ) / np.log( hi / lo )

def main():
    curves = {}
    for z in sorted( { k[0] for k in endfres.nuclides() } ):
        parts = [ ( w, collect.reference_0k( ( z, a ) ) )
                  for a, w in abundances( z ).items()
                  if ( z, a ) in endfres.endf_files() ]
        if parts:
            e = np.unique( np.concatenate( [ p[1][0] for p in parts ] ) )
            curves[endfres.symbol( z )] = ( e, *(
                sum( w * np.interp( e, c[0], c[i] ) for w, c in parts )
                for i in ( 1, 2 ) ) )
    print( f'{len( curves )} natural elements. Factors between an average of'
           ' ENDF above the limit\nand what could be used there (median / 90%'
           ' of elements / largest,\nwhichever way it is wrong):\n' )
    for what, i in ( ( 'absorption*sqrt(E)', 1 ), ( 'scattering', 2 ) ):
        print( f'{what}:' )
        for limit in LIMITS:
            for hi in sorted( { 2*limit, 2000.0 } ):
                res = []
                for c in curves.values():
                    true = average( c[0], c[i], limit, hi )
                    last = average( c[0], c[i], limit / 2, limit )
                    thermal = np.interp( endfres.E_THERMAL, c[0], c[i] )
                    res.append( [ np.exp( abs( np.log( x / true ) ) )
                                  for x in ( last, thermal ) ] )
                q = np.quantile( res, ( 0.5, 0.9, 1.0 ), axis = 0 ).T
                print( f'  {limit:g} - {hi:g} eV: average of the last part '
                       + ' / '.join( f'{x:.3g}' for x in q[0] )
                       + ', value at 2200 m/s '
                       + ' / '.join( f'{x:.3g}' for x in q[1] ) )
    print()

if __name__ == '__main__':
    main()
