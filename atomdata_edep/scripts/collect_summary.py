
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

"""Tables from the results of collect.py: size against precision, which
nuclides matter, and where ENDF itself is of limited use."""

import collections
import json
import pathlib

import collect
import endfres

outfile = ( pathlib.Path( __file__ ).resolve().parent.parent
            / 'output' / 'collect.txt' )

def name( o ):
    return f"{endfres.symbol( o['key'][0] )}{o['key'][1]}"

def load():
    return [ json.loads( collect.path_of( k ).read_text() )
             for k in endfres.nuclides() if collect.path_of( k ).exists() ]

def size_table( out, data, natural, kind ):
    what = 'natural element' if natural else 'nuclide'
    print( f'\nErrors relative to the {what}, '
           f'{kind} error within target:\n', file = out )
    print( 'targets per range              T from  nuclides  resonances'
           ' per range          background  numbers   kB', file = out )
    rows = collections.OrderedDict()
    for o in data:
        for n in o['needed']:
            if n['natural'] == natural and n['kind'] == kind:
                rows.setdefault( ( tuple( n['targets'] ), n['tmin'] ),
                                 [] ).append( ( o, n ) )
    for ( targets, tmin ), v in rows.items():
        used = [ n for _, n in v if n['numbers'] ]
        poles = [ sum( n['poles'][i] for n in used ) for i in range( 4 ) ]
        # Per resonance 6 or 10 numbers, so what is left is the background.
        curves = sum( n['smooth'] * ( 4 if o['has_b'] else 2 )
                      for o, n in v if n['numbers'] )
        total = sum( n['numbers'] for n in used )
        t = ' '.join( '-' if x >= collect.SMOOTH else f'{x*100:g}%'
                      for x in targets )
        p = ' '.join( f'{x:5}' for x in poles )
        print( f'{t:30} {tmin:5g}K {len( used ):8}  {p} {curves:15}'
               f' {total:9} {total*4/1000:5.0f}', file = out )

def main():
    data = load()
    with outfile.open( 'w' ) as out:
        print( f'{len( data )} nuclides, energy ranges '
               + ', '.join( f'{a:g}-{b:g}' for a, b in collect.RANGES )
               + ' eV. Errors at '
               + ', '.join( f'{t:g}' for t in collect.TFIT )
               + ' K unless stated.\n"-" as target: resonances left out, only a'
               ' smooth background. kB: 4 byte numbers.', file = out )
        for natural in ( 0, 1 ):
            for kind in ( 'largest', 'typical' ):
                size_table( out, data, natural, kind )

        print( '\nNuclides which constants (1/v absorption) describe within a'
               ' target, up to a given\nenergy, and those where they fail'
               ' (largest error):\n', file = out )
        for natural in ( 0, 1 ):
            d = [ o for o in data if o['abundance'] or not natural ]
            print( 'Relative to the', 'natural element:' if natural
                   else 'nuclide:', len( d ), 'nuclides', file = out )
            for t in ( 0.01, 0.05, 0.20 ):
                c = [ sum( all( r[0] <= t for r in
                                o['constants'][natural][:i+1] )
                           for o in d ) for i in range( 4 ) ]
                print( f'  {t*100:g}%: ' + ', '.join(
                    f'{x} up to {r[1]:g} eV' for x, r in
                    zip( c, collect.RANGES, strict = True ) ), file = out )
        bad = sorted( ( o['constants'][1][0][0], name( o ) ) for o in data
                      if o['abundance'] and o['constants'][1][0][0] > 0.05 )
        print( '\nNatural nuclides changing their element by more than 5% below'
               f' 5 eV ({len( bad )}):\n'
               + ' '.join( n for _, n in reversed( bad ) ), file = out )

        print( '\nLargest and typical error with all resonances, by'
               ' temperature: median nuclide, and\nnumber of nuclides with a'
               ' largest error above 1%, 5%:\n', file = out )
        for t in map( str, collect.TCHECK ):
            row = []
            for i in range( 4 ):
                v = [ o['full'][t][i] for o in data ]
                m = [ sorted( x[k] for x in v )[len( v )//2]
                      for k in ( 0, 1 ) ]
                row.append( f'{m[0]:.0e} {m[1]:.0e}'
                            f' {sum( x[0] > 0.01 for x in v ):3}'
                            f' {sum( x[0] > 0.05 for x in v ):3}' )
            print( f'{t:>6} K  ' + '   '.join( row ), file = out )
        w = max( ( abs( a[0] - b[0] ), name( o ) ) for o in data
                 for t in o['full'] for a, b in
                 zip( o['full'][t], o['rounded'][t], strict = True ) )
        print( f'\nRounding all numbers to 4 bytes changes the largest error by'
               f' at most {w[0]*100:.2g}% ({w[1]}).\n', file = out )
        for i, r in enumerate( collect.RANGES ):
            v = sorted( ( ( max( o['full'][str( t )][i][0]
                                 for t in collect.TFIT ), name( o ) )
                          for o in data ), reverse = True )
            print( f'Worst {r[0]:g}-{r[1]:g} eV: ' + ' '.join(
                f'{n} {x*100:.1f}%' for x, n in v if x > 0.01 ),
                   file = out )

        print( '\nResolved data ending below 1 keV: energy in eV, and'
               ' average scattering and absorption\nabove it relative to'
               ' below:\n', file = out )
        v = sorted( ( o for o in data if 0 < o['resolved_limit'] < 1000 ),
                    key = lambda o : o['resolved_limit'] )
        for o in v:
            s = o['step']
            print( f"{name( o ):6} {o['resolved_limit']:5.0f}"
                   + ( '' if s is None else f'  {s[0]:.2f}  {s[1]:.2f}' ),
                   file = out )
        print( '\nNo resonance data in ENDF: ' + ' '.join(
            name( o ) for o in data if not o['resolved_limit'] ), file = out )
        print( 'No b from ENDF: ' + ' '.join(
            name( o ) for o in data if not o['has_b'] ), file = out )
    print( outfile.read_text() )

if __name__ == '__main__':
    main()
