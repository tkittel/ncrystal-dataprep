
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

"""Where the tables of cross sections in ENDF vary at low energy without a
resonance, and what changes when they are not used there (see flat_tables in
collect.py). ENDF adds these tables to the cross sections from its resonance
parameters."""

import warnings

import collect
import endfres
import numpy as np
from endfres import abundances, symbol

EMIN, ELOW, EHIGH = 1e-4, 0.1, 5.0 # eV
SHOW = 1e-3

def element( z ):
    """For absorption*sqrt(E) and scattering: the curve of ENDF, and what
    the nuclides add to it with the rule, with no change at 2200 m/s."""
    e = np.unique( np.append( np.geomspace( EMIN, EHIGH, 400 ),
                              endfres.E_THERMAL ) )
    curves, change = np.zeros( ( 2, len( e ) ) ), {}
    for a, w in abundances( z ).items():
        x, *old = collect.endf_0k( ( z, a ) )
        new = collect.flat_tables( ( z, a ), x, *old )
        old, new = ( np.array( [ np.interp( e, x, y ) for y in v ] )
                     for v in ( old, new ) )
        d = new - old
        curves += w * old
        change[a] = w * ( d - d[:,[np.searchsorted( e, endfres.E_THERMAL )]] )
    return e, curves, change

def largest( e, curve, change, emax ):
    # Largest change below emax, relative and in barn, and its energy
    i = np.abs( np.where( e <= emax, change / curve, 0.0 ) ).argmax()
    return change[i] / curve[i], i

def main():
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    rows = ( [], [] )
    for z in range( 1, 93 ):
        if not abundances( z ):
            continue
        e, curves, change = element( z )
        for q in range( 2 ):
            total = sum( c[q] for c in change.values() )
            low, _ = largest( e, curves[q], total, ELOW )
            high, i = largest( e, curves[q], total, EHIGH )
            if abs( high ) > SHOW:
                unit = 1 / np.sqrt( e[i] ) if q == 0 else 1.0
                worst = sorted( change, key = lambda a, c = change, q = q, i = i
                                : -abs( c[a][q][i] ) )
                worst = [ a for a in worst if abs( change[a][q][i] )
                          > 0.1 * abs( total[i] ) ]
                rows[q].append( ( abs( high ), f'{symbol( z ):4}{low:9.2%}'
                                  f'{high:9.2%}{e[i]:9.3g}'
                                  f'{total[i]*unit:11.2g}{curves[q][i]*unit:9.2g}'
                                  f'   {", ".join( map( str, worst ) )}' ) )
    print( 'Change of natural elements when the tables of cross sections in'
           ' ENDF are replaced\nby constant scattering and 1/v absorption below'
           f' {collect.EFLAT:g} eV, with the values at\n2200 m/s kept. Only'
           f' where above {SHOW:.1%} at {EMIN*1000:g} meV-{EHIGH:g} eV.'
           ' The tables are still used for\n' + ', '.join(
               f'{symbol( z )}{a}' for z, a in collect.KEEP_TABLES ) + '.' )
    for name, r in zip( ( 'Scattering', 'Absorption' ), rows[::-1],
                        strict = True ):
        print( f'\n{name}\n{"":4}{f"<{ELOW} eV":>9}{f"<{EHIGH:g} eV":>9}'
               f'{"at (eV)":>9}{"in barn":>11}{"of":>9}   isotopes' )
        for _, line in sorted( r, reverse = True ):
            print( line )

if __name__ == '__main__':
    main()
