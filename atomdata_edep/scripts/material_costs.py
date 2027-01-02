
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

"""Cost and precision of energy dependent scattering lengths in the materials
of the standard data library, with the C++ program ../prototype/materials.cc.
Costs are always relative to NCrystal without resonances. Each time is the
shortest in several passes over all materials.

Usage: material_costs.py <materials program> <data folder> [<upper limit>...]
       material_costs.py <materials program> <data folder> check
       material_costs.py <materials program> strong

The second form compares with full calculations by NCrystal, at a few energies
per material (takes minutes). The third uses crystals with strongly resonant
elements, which are not in the library, and also shows the dependence on the
tolerance of the products."""

import concurrent.futures
import json
import os
import pathlib
import re
import subprocess
import sys

import endfres
import numpy as np

EBRAGG = 7.5 # eV, see materials.cc
RELTOL = 2e-5 # of the products, much less than the limits of the curves
NCHECK = 5
NPASSES = 5
NUM = r' *([-+.0-9a-z]+)'
LINE = re.compile(
    rf'(\S+) +(\S+) +(\d+) \| table{NUM}/{NUM} *->{NUM}/{NUM} *abs{NUM} \|'
    rf' extra ms{NUM} = curves{NUM} \({NUM} energies,{NUM} selecting\)'
    rf' bragg{NUM} sum{NUM}-{NUM} abs{NUM} \| ns'
    rf' low{NUM}->{NUM} high{NUM}->{NUM} scat{NUM}->{NUM} bragg{NUM}->{NUM}'
    rf' \| effect{NUM}{NUM}'
    rf' error{NUM}{NUM} \| load{NUM}' )
COLUMNS = ( 'terms', 'n0', 'n0low', 'n1', 'n1low', 'nabs', 'extra', 'tcurves',
            'nenergies', 'tselect', 'tbragg', 'tsum1', 'tsum0', 'tabs',
            'low0', 'low1', 'high0', 'high1', 'scat0', 'scat1', 'bragg0',
            'bragg1', 'effectlow', 'effecthigh', 'errorlow', 'errorhigh',
            'load' )
LOADTIMES = { 'tcurves' : 1, 'tbragg' : 1, 'tsum1' : 1, 'tsum0' : -1,
              'tabs' : 1 }
TIMES = ( *LOADTIMES, 'tselect', 'low0', 'low1', 'high0', 'high1', 'scat0',
          'scat1', 'bragg0', 'bragg1', 'load' )

# Simple structures with rough lattice parameters (Aa) and Debye temperatures
# (K), only for these tests.
STRONG = { 'Cd' : ( 'hcp', 2.98, 5.62, 209 ), 'Gd' : ( 'hcp', 3.64, 5.78, 200 ),
           'Re' : ( 'hcp', 2.76, 4.46, 430 ), 'Eu' : ( 'bcc', 4.58, None, 120 ),
           'Rh' : ( 'fcc', 3.80, None, 480 ), 'Ir' : ( 'fcc', 3.84, None, 420 ),
           'EuO' : ( 'rocksalt', 5.14, None, 350 ),
           'GdN' : ( 'rocksalt', 5.00, None, 350 ),
           'SmN' : ( 'rocksalt', 5.05, None, 350 ),
           'CdO' : ( 'rocksalt', 4.70, None, 350 ) }
POSITIONS = {
    'hcp' : ( 194, ( ( '1/3 2/3 1/4', '2/3 1/3 3/4' ), ) ),
    'bcc' : ( 229, ( ( '0 0 0', '1/2 1/2 1/2' ), ) ),
    'fcc' : ( 225, ( ( '0 0 0', '0 1/2 1/2', '1/2 0 1/2', '1/2 1/2 0' ), ) ),
    'rocksalt' : ( 225, ( ( '0 0 0', '0 1/2 1/2', '1/2 0 1/2', '1/2 1/2 0' ),
                          ( '1/2 1/2 1/2', '1/2 0 0', '0 1/2 0', '0 0 1/2' ) ) )
}

def write_strong( folder ):
    folder.mkdir( parents = True, exist_ok = True )
    for name, ( kind, a, c, debye ) in STRONG.items():
        spacegroup, sites = POSITIONS[kind]
        elements = re.findall( '[A-Z][a-z]?', name )
        out = [ 'NCMAT v5', '@CELL', f'  lengths {a} {a} {c or a}',
                f'  angles 90 90 {120 if c else 90}', '@SPACEGROUP',
                f'  {spacegroup}', '@ATOMPOSITIONS' ]
        for e, pos in zip( elements, sites, strict = True ):
            out += [ f'  {e} {p}' for p in pos ]
        for e in elements:
            out += [ '@DYNINFO', f'  element {e}',
                     f'  fraction 1/{len( elements )}', '  type vdosdebye',
                     f'  debye_temp {debye}' ]
        ( folder / f'{name}.ncmat' ).write_text( '\n'.join( out ) + '\n' )

def run( program, emax, cfg, ncheck, reltol = RELTOL, **env ):
    r = subprocess.run( [ program, str( emax ), str( EBRAGG ), str( reltol ),
                          cfg ], capture_output = True, text = True,
                        check = False, env = {
                            **os.environ, 'NCHECK' : str( ncheck ),
                            'ATOMDATA_EDEP_WORKDIR' : str( endfres.workdir ),
                            **env
                        } )
    m = LINE.match( r.stdout )
    if not m:
        raise SystemExit( f'{cfg}: {r.stdout} {r.stderr}' )
    d = dict( zip( COLUMNS, map( float, m.groups()[2:] ), strict = True ) )
    d['name'], d['atoms'] = m[1].removeprefix( 'stdlib::' ), m[2]
    return d

def fastest( passes ):
    d = { **passes[0], **{ t : min( p[t] for p in passes ) for t in TIMES } }
    d['extra'] = sum( sign * d[t] for t, sign in LOADTIMES.items() )
    d['percent'] = 100 * d['extra'] / d['load']
    return d

def typical( rows, name, fmt = '.3g' ):
    q = np.quantile( [ r[name] for r in rows ], ( 0.5, 0.75, 0.9, 1.0 ) )
    return ' / '.join( format( x, fmt ) for x in q )

def costs( rows, title ):
    print( f'{len( rows )} {title}, median / 75% / 90% / largest:' )
    for what, name, fmt in (
            ( 'loading time without resonances (ms)', 'load', '.3g' ),
            ( 'extra with resonances (ms)', 'extra', '.2f' ),
            ( 'extra (%)', 'percent', '.2f' ) ):
        print( f'  {what:36}  {typical( rows, name, fmt )}' )
    p = np.array( [ r['percent'] for r in rows ] )
    n = np.histogram( p, ( -np.inf, 1, 2, 5, np.inf ) )[0]
    print( f'  number with extra below 1%: {n[0]}, 1-2%: {n[1]}, 2-5%: {n[2]},'
           f' above 5%: {n[3]}\n' )

def report( emax, temp, rows ):
    # For the figures of ../note/
    ( endfres.workdir / f'material_costs_{emax}eV_{temp}K.json' ).write_text(
        json.dumps( rows ) )
    title = f'Resonances up to {emax} eV, {temp} K'
    print( f'\n{title}\n{"="*len( title )}\n' )
    dense = [ r for r in rows if 'Gas' not in r['name'] ]
    costs( dense, 'solids and liquids' )
    gases = [ r for r in rows if 'Gas' in r['name'] ]
    if gases:
        costs( gases, 'gases' )
    print( 'Longest extra loading time: ' + ',\n  '.join(
        f'{r["name"].split( "_" )[0]} {r["extra"]:.1f} ms on {r["load"]:.0f}'
        f' ({r["percent"]:.1f}%)' for r in
        sorted( dense, key = lambda r : -r['extra'] )[:10] ) )
    several = [ r for r in rows if r['terms'] > 1 ]
    print( f'\nTotal scattering:\n- {sum( r["atoms"] == "-" for r in rows )}'
           ' materials have no change\n- '
           f'{sum( r["atoms"] == "(factor)" for r in rows )} only have a common'
           ' factor for all planes in Bragg diffraction, above 5 eV\n- '
           f'{len( several )} have Bragg diffraction with several terms' )
    small = [ r for r in rows if r['effectlow'] < 1e-5 ]
    print( f'- {len( small )} change by less than 0.001% below 5 eV, and'
           f' {sum( r["n0low"] == r["n1low"] for r in small )} of these have'
           ' the same table there' )
    for lo, what in ( ( 0.1, '10%' ), ( 0.01, '1%' ), ( 0.001, '0.1%' ) ):
        n = sum( r['effectlow'] > lo for r in rows )
        print( f'- {n} change by more than {what} below 5 eV' )
    print( '\nMedian / 75% / 90% / largest, without and with resonances:' )
    for what, name in ( ( 'points in table', 'n' ),
                        ( '    below 5 eV', 'n%slow' ),
                        ( 'cross section below 5 eV (ns)', 'low' ),
                        ( '    at all energies', 'high' ),
                        ( 'scattering below 5 eV (ns)', 'scat' ) ):
        key = name if '%' in name else name + '%s'
        print( f'  {what:<31} {typical( rows, key%0 ):38} '
               f'{typical( rows, key%1 )}' )
    print( f'  {"Bragg scattering, several terms":<31} '
           f'{typical( several, "bragg0" ):38} {typical( several, "bragg1" )}' )

def check( rows ):
    print( f'Largest errors of total scattering against full calculations by'
           f' NCrystal, at {NCHECK} random\nenergies and {NCHECK} peaks and'
           ' minima per material. Resonances up to 1 keV.\n' )
    for k, what, tol in ( ( 'errorlow', 'below', 0.0001 ),
                          ( 'errorhigh', 'above', 0.01 ) ):
        top = sorted( rows, key = lambda r, k = k : -r[k] )[:8]
        n = sum( r[k] > tol for r in rows )
        names = ', '.join( f'{r["name"].split( "_" )[0]} {r[k]:.3%}'
                           for r in top )
        print( f'{what} 5 eV: {n} of {len( rows )} above {100*tol:g}%.'
               f' Largest: {names}\n' )

def strong( program ):
    folder = endfres.workdir / 'strong'
    write_strong( folder )
    print( 'Resonances up to 1 keV, crystals with strongly resonant elements.'
           ' Tables: number of\npoints (below 5 eV) without resonances and with'
           ' them. Times per cross section and\nscattering below 5 eV.\n' )
    print( 'crystal     T   table before     after       load + extra ms'
           '  cross section ns    scattering ns   error <5 eV    >5 eV\n'
           '(with all weak planes, see the script)' )
    for name in STRONG:
        for temp in ( 20, 293.15 ):
            # NCrystal leaves out weak planes, which are not the same when the
            # scattering lengths differ. Not wanted when checking precision.
            r = run( program, 1000, f'{folder}/{name}.ncmat;temp={temp}K',
                     100, NCRYSTAL_FILLHKL_IGNOREFSQCUT = '1' )
            print( f'{name:6} {temp:6.0f}  {r["n0"]:5.0f} ({r["n0low"]:4.0f})'
                   f'   {r["n1"]:5.0f} ({r["n1low"]:4.0f})    {r["load"]:4.0f}'
                   f' + {r["extra"]:4.1f}'
                   f'         {r["low0"]:4.1f} -> {r["low1"]:4.1f}'
                   f'       {r["scat0"]:3.0f} -> {r["scat1"]:3.0f}'
                   f'       {r["errorlow"]:.2%}     {r["errorhigh"]:.2%}' )
    print( '\nPoints in the table (below 5 eV) against the tolerance of the'
           ' products, at 293 K:\n' )
    tols = ( 1e-3, 1e-4, 1e-5, 1e-6, 1e-8 )
    print( 'crystal    without resonances' + ''.join( f'{t:>14g}'
                                                      for t in tols ) )
    for name in STRONG:
        for t in tols:
            r = run( program, 1000, f'{folder}/{name}.ncmat', 0, t )
            if t == tols[0]:
                print( f'{name:14} {r["n0"]:5.0f} ({r["n0low"]:4.0f}) ',
                       end = '' )
            print( f'  {r["n1"]:5.0f} ({r["n1low"]:4.0f})', end = '' )
        print()

def main():
    program, folder, *limits = sys.argv[1:]
    if folder == 'strong':
        strong( program )
        return
    # All but the one without processes
    names = sorted( 'stdlib::' + p.name for p in
                    pathlib.Path( folder ).glob( '*.ncmat' )
                    if p.name != 'void.ncmat' )
    # Not all processors, for the sake of the timings
    with concurrent.futures.ThreadPoolExecutor(
            max( 1, os.cpu_count() - 1 ) ) as pool:
        def all_of( cfgs, emax, ncheck = 0, **env ):
            return list( pool.map( lambda c : run( program, emax, c, ncheck,
                                                   **env ), cfgs ) )
        if limits == [ 'check' ]:
            check( all_of( names, 1000, NCHECK, NOTIMING = '1' ) )
            return
        cold = [ n + ';temp=20K' for n in names
                 if not re.search( 'Gas|Liquid', n ) ]
        limits = limits or [ '1000' ]
        cases = [ ( emax, 293, names ) for emax in limits ]
        cases.append( ( limits[-1], 20, cold ) )
        # Passes far apart in time, since the speed of the computer can vary
        passes = [ [ all_of( cfgs, emax ) for emax, _, cfgs in cases ]
                   for _ in range( NPASSES ) ]
        for i, ( emax, temp, _ ) in enumerate( cases ):
            report( emax, temp, [ fastest( r ) for r in zip(
                *( p[i] for p in passes ), strict = True ) ] )

if __name__ == '__main__':
    main()
