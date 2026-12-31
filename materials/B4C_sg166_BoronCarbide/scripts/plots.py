#!/usr/bin/env python3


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

# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (phonondb and the Materials Project for
# both models of the structure), entropy and heat capacity against
# NIST-JANAF, heat capacity against the calorimetry of Kelley 1941, msd
# against the neutron refinement of Kwei and Morosin 1996, and scattering
# cross sections of the old and new file. Also measured cells compared, a
# check of the uij orientation with independent structure factors, and the
# files for ncrystal-datalib: validation plots, the data of NIST-JANAF, of
# Kelley 1941 and of Kwei and Morosin 1996.

import json

import NCrystal as NC
import numpy as np
from produce import a, c, fn, sites

from ncdataprep import compare, matutils, plots

CAL = 4.184 # J per defined calorie (4.1833 international joules)
elements = ( 'B', 'C' )
fractions = { 'B' : 4 / 5, 'C' : 1 / 5 }
janaf_table = 'C-008'
models = ( ( 'phonondb', 'phonondb mp-696746 (PBEsol, B12 C-C-C)' ),
           ( 'mp-696746',
             'Materials Project mp-696746 (pheasy, B12 C-C-C)' ),
           ( 'mp-1238815',
             'Materials Project mp-1238815 (pheasy, B11C C-B-C)' ) )

KELLEY = 'Kelley 1941'
KWEI = 'Kwei and Morosin 1996'
kelley_ranges = ( ( 54, 62 ), ( 62, 100 ), ( 100, 150 ), ( 150, 200 ),
                  ( 200, 295 ) )
kelley_at = ( 54.5, 66.2, 80.1, 102.0, 153.5, 204.1, 294.3 )
OLD = compare.old( 'Debye models of 940K (B) and 770K (C)' )
NEW = compare.proposed( 'phonondb mp-696746 (PBEsol), new file' )
MPS = tuple( compare.candidate( lbl ) for _, lbl in models[1:] )

def read_table( name ):
    # The columns of a CSV file of input/ (after the comments and the line
    # of column names).
    lines = [ x for x in ( matutils.subdir( 'input' ) / name )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    return lines[0].split( ',' ), [ x.split( ',' ) for x in lines[1:] ]

def kelley():
    # T (K) and Cp (J/(K mol B4C)) of Table I of Kelley 1941, and S(298.16
    # K) with its uncertainty, from Table II.
    _, rows = read_table( 'kelley1941_b4c.csv' )
    T, cp = np.array( rows, dtype = float ).T
    _, rows = read_table( 'kelley1941_table2.csv' )
    s, ds = rows[-1][1:]
    return T, CAL * cp, CAL * float( s ), CAL * float( ds )

def kwei():
    # Table 5 of Kwei and Morosin 1996 (B4C ground from single crystals):
    # { ( quantity, T ) : ( value, sd ) }, cells in Aa and Aa^3,
    # displacements in Aa^2.
    _, rows = read_table( 'kwei1996_table5.csv' )
    return { ( r[0], int( r[1] ) ) : ( float( r[2] ), float( r[3] ) )
             for r in rows }

def kwei_ueq( t ):
    # Ueq and error at t (12 or 298 K) of the icosahedral B (mean of the
    # two 18h sites B1 and B2) and of the chain-end C (C4, 6c).
    k = kwei()
    b = [ k[( f'U_B{i}', t )] for i in ( 1, 2 ) ]
    return ( { 'B' : sum( v for v, _ in b ) / 2,
               'C' : k[( 'U_C4', t )][0] },
             { 'B' : np.hypot( *[ e for _, e in b ] ) / 2,
               'C' : k[( 'U_C4', t )][1] } )

def site_msd( t ):
    # Ueq of each site of the new file at t: the mean msd per axis of
    # phonondb (293 K), scaled by the msd of the element in the file at t
    # over that of phonondb.
    d = phonondb()
    m = msd_at( matutils.subdir( 'results' ) / fn, t )
    return { lbl : np.mean( [ v['U'] for v in s['axes'] ] ) * m[lbl[0]]
             / d['elements'][lbl[0]]['msd'] for lbl, s in d['sites'].items() }

def kwei_numbers():
    # Sites of Kwei and Morosin against those of the file (B1 equatorial,
    # B2 polar, B3 chain centre, C4 chain end), at 12 and 298 K.
    k = kwei()
    pairs = ( ( 'B1', 'B_eq' ), ( 'B2', 'B_pol' ), ( 'B3', 'C_mid' ),
              ( 'C4', 'C_end' ) )
    out = {}
    for t in ( 12, 298 ):
        m = site_msd( t )
        out[t] = { s : ( *k[( f'U_{s}', t )], m[f] ) for s, f in pairs }
    return out

def cells():
    # Measured cells (a, c in Aa, V in Aa^3) compared with the one used,
    # those of Aselage and Tissot from 19.2 at.% C by analysis (batch and
    # analysis in the label).
    _, rows = read_table( 'aselage1992_table3.csv' )
    k = kwei()
    hexv = lambda a_, c_: np.sqrt( 3 ) / 2 * a_ * a_ * c_ # noqa: E731
    ar, al = 5.19, np.radians( 65 + 18 / 60 )
    out = [ ( 'Clark and Hoard 1943, hexagonal', 5.60, 12.12 ),
            ( 'Clark and Hoard 1943, from a_r and alpha',
              2 * ar * np.sin( al / 2 ),
              ar * np.sqrt( 3 * ( 1 + 2 * np.cos( al ) ) ) ),
            *( ( f'Aselage and Tissot 1992, {r[0]} ({r[1]}) at.% C',
                 float( r[2] ), float( r[4] ) )
               for r in rows if float( r[1] ) >= 19.2 ),
            *( ( f'Kwei and Morosin 1996, {t} K', k[( 'a', t )][0],
                 k[( 'c', t )][0] ) for t in ( 12, 298 ) ) ]
    return [ ( lbl, a_, c_, hexv( a_, c_ ), hexv( a_, c_ ) / hexv( a, c )
               - 1 ) for lbl, a_, c_ in out ]

def cv_s( T ):
    # {label: (Cv, S)} per mol of atoms at temperatures T, of the old file,
    # the new file and the two calculations of the Materials Project.
    old, new = files()[0][1], files()[1][1]
    out = { OLD : ( compare.cv_file( old, T ), compare.entropy_file( old, T ) ),
            NEW : ( compare.cv_file( new, T ),
                    compare.entropy_file( new, T ) ) }
    for ( key, _ ), lbl in zip( models[1:], MPS, strict = True ):
        E, g = read_curves( key )
        out[lbl] = ( np.array( [ sum( fractions[e] * compare.cv( E, g[e], t )
                                      for e in elements ) for t in T ] ),
                     entropy_of( E, g, T ) )
    return out

def kelley_numbers():
    # Per label: Cv/Cp-1 at the rows of kelley_at, the mean Cv/Cp-1 per
    # range of kelley_ranges, S(298.15 K)/S(Kelley)-1, the Debye temperature
    # at 0 K (None where the curves are smoothed) and from Cv at the first
    # row. Also the measured Debye temperature from Cp at the first row.
    T, cp, s0, _ = kelley()
    d = cv_s( T )
    s = cv_s( [ 298.15 ] )
    i = [ list( T ).index( t ) for t in kelley_at ]
    m = compare.in_ranges( T, kelley_ranges, closed = True )
    out = {}
    for lbl, ( cvs, _ ) in d.items():
        r = cvs / ( cp / 5 ) - 1
        th0 = None
        if lbl in ( OLD, NEW ):
            f = files()[0 if lbl == OLD else 1][1]
            th0 = compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] )
        out[lbl] = { 'at' : r[i], 'ranges' : [ np.mean( r[k] ) for k in m ],
                     's' : 5 * s[lbl][1][0] / s0 - 1, 'theta0' : th0,
                     'theta' : compare.debye_from_cv( T[:1], cvs[:1] )[0] }
    return out, compare.debye_from_cv( T[:1], cp[:1] / 5 )[0], [
        int( k.sum() ) for k in m ]

def plot_kelley( plt ):
    # Cv of the curves against the Cp of Kelley 1941 (per mol of atoms,
    # below 120 K), and Cv/Cp-1 at all measured points.
    T, cp, _, _ = kelley()
    Tc = np.linspace( 5, 120, 200 )
    curves, pts = cv_s( Tc ), cv_s( T )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    labels = [ OLD, NEW, *MPS ]
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[0].plot( Tc, curves[lbl][0], label = f'Cv, {lbl}', **st )
        if lbl != OLD:
            axs[1].plot( T, 100 * ( pts[lbl][0] / ( cp / 5 ) - 1 ),
                         marker = 'o', ms = 2.5, label = lbl, **st )
    meas = compare.measured( f'{KELLEY} (adiabatic calorimetry, corrected'
                             ' for 4% graphite)' )
    lo = T <= 120
    axs[0].plot( T[lo], cp[lo] / 5, 'o', ms = 3, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, 1.5 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlim( 50, 300 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]\n(old file: off scale)' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'kelley.svg' )

def print_kelley():
    # Tables for the README.
    d, th, n = kelley_numbers()
    labels = list( d )
    print( '| T [K] | ' + ' | '.join( labels ) + ' |' )
    for j, t in enumerate( kelley_at ):
        print( f'| {t:g} | ' + ' | '.join( spct( d[k]['at'][j] )
                                         for k in labels ) + ' |' )
    print( '| Range [K] | points | ' + ' | '.join( labels ) + ' |' )
    for j, ( t1, t2 ) in enumerate( kelley_ranges ):
        print( f'| {t1}-{t2} | {n[j]} | ' + ' | '.join(
            spct( d[k]['ranges'][j] ) for k in labels ) + ' |' )
    _, _, s0, ds = kelley()
    print( f'{KELLEY}: S(298.16 K) {s0:.2f}({100 * ds:.0f}) J/(K mol B4C),'
           f' Debye temperature from Cp at 54.5 K {th:.0f} K' )
    for k in labels:
        t0 = d[k]['theta0']
        print( f'{k}: S(298.15 K) {spct( d[k]["s"] )}, Debye temperature'
               f' from Cv at 54.5 K {d[k]["theta"]:.0f} K, at 0 K '
               + ( f'{t0:.0f} K' if t0 else 'not resolved (smoothed DOS)' ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, Debye models of the old file',
               matutils.subdir( 'output' ) / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( uij = True, cell = ( a, c ) ):
    # The new file without uij, or with another cell.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    comp = NC.NCMATComposer()
    comp.set_cellsg( a = cell[0], b = cell[0], c = cell[1], alpha = 90,
                     beta = 90, gamma = 120, spacegroup = '166:h' )
    comp.set_atomsites( [ ( el, *p, *( [ u ] if uij else [] ) )
                          for el, p, u in sites() ] )
    comp.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( comp.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    return [ ( 'new file', new, '-' ),
             ( 'new file without uij', variant( uij = False ), '-.' ),
             ( 'new file, cell of Clark and Hoard 1943',
               variant( cell = ( 5.60, 12.12 ) ), '-.' ),
             ( 'old file, mp-696746 (PBE cell)', cif( 'mp-696746.cif' ),
               '--' ),
             ( 'COD 4124697 (Clark and Hoard 1943, B12 C-C-C)',
               cif( 'cod_4124697.cif' ), ':' ),
             ( 'mp-1238815 (B11C C-B-C, ordered)', cif( 'mp-1238815.cif' ),
               '--' ),
             ( 'COD 2235962 (Sologub et al. 2012, B12.88C1.99)',
               cif( 'cod_2235962.cif' ), ':' ) ]

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 10.0, 3801 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the '
                   f'new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-10Aa)' )
        inf = m.info
        print( f'  {lbl}: V={inf.structure_info["volume"]:.2f}Aa^3, density '
               f'{inf.density:.4f} g/cm3' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'B4C at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of R-3m, hexagonal axes, spglib hall
    # number 458), also with the off-diagonal uij of B negated.
    f = matutils.subdir( 'results' ) / fn
    s = sites()
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'B' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of B negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 458, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

def plot_vdos( plt ):
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ( key, lbl ), ls in zip( models, ( '-', '--', ':' ), strict = True ):
        E, g = read_curves( key )
        for ax, e in zip( axs, elements, strict = False ):
            ax.plot( 1e3 * E, g[e] / 1e3, ls, lw = 1, label = lbl )
        axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements )
                      / 1e3, ls, lw = 1, label = lbl )
    old = files()[0][1]
    info = NC.createInfo( str( old ) )
    th = { d.atomData.displayLabel() : d.debyeTemperature()
           for d in info.dyninfos }
    for ax, e in zip( axs, elements, strict = False ):
        E, g = compare.full_vdos( old, e )
        ax.plot( 1e3 * E, g / 1e3, 'k', lw = 0.8,
                 label = f'old file (Debye {th[e]:g}K)' )
        ax.set_title( e, loc = 'left' )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 160 )
    plots.save( fig, 'vdos.svg' )

def entropy_of( E, curves, T ):
    return np.array( [ sum( fractions[e] * compare.entropy( E, curves[e], t )
                            for e in elements ) for t in T ] )

def plot_thermo( plt ):
    # Entropy per mol of atoms of the old file and of the models against
    # NIST-JANAF.
    T, _, S = compare.janaf( janaf_table, tmin = 50, tmax = 1500 )
    S = S / 5
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    old = files()[0][1]
    cur = { 'old file (NCrystal 4.4.6)' : (
        None, { e : compare.full_vdos( old, e ) for e in elements } ) }
    for key, lbl in models:
        E, g = read_curves( key )
        cur[lbl] = ( E, g )
    for lbl, ( E, g ) in cur.items():
        s = ( np.array( [ sum( fractions[e] * compare.entropy(
            *g[e], t ) for e in elements ) for t in T ] ) if E is None
              else entropy_of( E, g, T ) )
        axs[0].plot( T, s, lw = 1, label = lbl )
        axs[1].plot( T, s / S - 1, 'o-', ms = 3, lw = 1 )
        print( f'{lbl}: S/S(JANAF)-1 at ' + ', '.join(
            f'{t:g}K {x / y - 1:+.3f}' for t, x, y in zip( T, s, S,
                                                          strict = True )
            if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, label = 'NIST-JANAF (C-008)' )
    axs[0].set_ylabel( 'Entropy [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylim( -0.2, 1.5 )
    axs[1].set_xlim( 0, 1500 )
    plots.save( fig, 'entropy.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[:2], janaf_table, 1500, natoms = 5 )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 300, 400, 500K:',
               ' '.join( f'{v:+.3f}' for v in x[:6] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    # msd of the old and new file, Ueq of Sologub et al. 2012 (293K,
    # B12.88C1.99: icosahedral B, chain-end C) and of Kwei and Morosin 1996
    # (B4C at 12 and 298 K: mean of the icosahedral B, chain-end C).
    T = np.linspace( 10, 1500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
    ph = phonondb()['elements']
    for ax, e, ueq in zip( axs, elements, ( ( 0.0053, 0.0054 ), ( 0.0071, ) ),
                           strict = True ):
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        ax.plot( [ 293 ] * len( ueq ), ueq, 'r^', ms = 4,
                 label = 'Ueq, Sologub et al. 2012 (B-rich)' )
        for t, mk in ( ( 12, 'bv' ), ( 298, 'bo' ) ):
            u, du = kwei_ueq( t )
            ax.errorbar( [ t ], [ u[e] ], [ du[e] ], fmt = mk, ms = 4,
                         label = f'Kwei and Morosin 1996, {t} K' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Scattering cross sections (absorption is far larger and unchanged) of
    # the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )
    for lbl, f in files()[:2]:
        m = NC.load( f'{f};temp=293.15K' )
        print( f'{lbl} at 1.8Aa: scattering {m.scatter.xsect( wl = 1.8 ):.3f}'
               f', absorption {m.absorption.xsect( wl = 1.8 ):.1f} barn/atom' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def thermo_numbers():
    # At the temperatures of NIST-JANAF (per mol of atoms): Cv/Cp-1 and the
    # change of the phonon energies implied by the entropy (dlnE, positive
    # where the measured entropy is lower) of the data file, and the largest
    # difference in Cv/Cp of the three calculations (phonondb and the two
    # of the Materials Project).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    f = matutils.subdir( 'results' ) / fn
    c = compare.cv_file( f, T ) / ( cp / 5 ) - 1
    s = ( compare.entropy_file( f, T ) - S / 5 ) / ( 3 * compare.R )
    cm = []
    for key, _ in models:
        E, g = read_curves( key )
        cm.append( np.array( [ sum( fractions[e] * compare.cv( E, g[e], t )
                                    for e in elements ) for t in T ] )
                   / ( cp / 5 ) - 1 )
    return list( T ), c, s, np.ptp( cm, axis = 0 )

def validation():
    T, c, s, spread = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 400, 500, 1000,
                                       1500 ) }
    # The heat capacity plot ends where Cp exceeds the harmonic Cv by more
    # than the three calculations differ.
    xmax = next( t for t, x, d in zip( T, c, spread, strict = True )
                 if -x > d and t > 200 )
    m = msd_at( matutils.subdir( 'results' ) / fn, 293 )
    d, _, _ = kelley_numbers()
    r = d[NEW]['ranges']
    rise = sorted( 100 * ( d[k]['at'][0] - d[k]['at'][1] )
                   for k in ( NEW, *MPS ) )[::2]
    cp_comment = (
        f'{KELLEY}: all measured points (adiabatic calorimetry, 54.5 to 294.3'
        ' K, on crystalline B4C with 4% graphite, corrected for it by 10.0%'
        ' at 54.5 K and 0.97% at 294 K, average error stated as 0.5% apart'
        ' from that correction), and from 100 K NIST-JANAF table C-008'
        ' (B4C, shown as calculated, whose values below 298.15 K come from'
        ' Kelley 1941). For all three calculations Cv/Cp-1 is'
        f' {rise[0]:.0f} to {rise[1]:.0f} points higher at 54.5 K than at'
        ' 66.2 K, which points to the lowest points rather than to the'
        ' curves. The'
        f' harmonic Cv of {fn} is {spct( r[0] )} from Cp on average from 54'
        f' to 62 K (where the graphite correction is largest),'
        f' {spct( r[1] )} from 62 to 100 K, {spct( r[2] )} from 100 to 150'
        f' K and {spct( r[4] )} from 200 to 295 K. The Debye models of the'
        f' file in NCrystal 4.4.6 were {spct( d[OLD]["ranges"][1] )} and'
        f' {spct( d[OLD]["ranges"][4] )} in the same ranges. The phonons'
        ' of the Materials Project for the same structure (mp-696746) and'
        ' for an ordered model with B11C icosahedra and C-B-C chains'
        ' (mp-1238815) give Cv within'
        f' {pct( max( spread[at[200]:at[xmax] + 1] ) )} of each other and'
        f' of phonondb from 200 to {xmax:g} K. From {xmax:g} K Cp exceeds'
        ' the harmonic Cv by more than that (by thermal expansion and'
        f' anharmonicity, {pct( c[at[xmax]] )} at {xmax:g} K), so the plot'
        ' ends there. No heat capacities of B4C below 54 K are among the'
        ' data used.' )
    s_comment = (
        'NIST-JANAF table C-008 (B4C). The entropy implies phonon energies'
        f' {spct( s[at[100]] )}, {spct( s[at[298.15]] )},'
        f' {spct( s[at[1000]] )} and {spct( s[at[1500]] )} from those of'
        f' {fn} at 100, 298.15, 1000 and 1500 K. The mean squared'
        f' displacements of {fn} at 293 K are {m["B"]:.4f} (B) and'
        f' {m["C"]:.4f} Aa^2 (C). The displacements measured by X-ray'
        ' diffraction on boron-rich boron carbide (Sologub et al. 2012,'
        ' B12.88C1.99, with partly occupied chain sites) include static'
        ' disorder and are not shown.' )
    kn = kwei_numbers()
    u0, e0 = kwei_ueq( 12 )
    u1, e1 = kwei_ueq( 298 )
    m0, m1 = ( msd_at( matutils.subdir( 'results' ) / fn, t )['B']
               for t in ( 12, 298 ) )
    rise = ( u1['B'] - u0['B'], np.hypot( e0['B'], e1['B'] ), m1 - m0 )
    b = { t : [ kn[t][s] for s in ( 'B1', 'B2' ) ] for t in kn }
    msd_comment = {
        'B' : f'{KWEI}: mean Uiso of the two icosahedral sites B1 and B2'
        ' (18h each, equatorial and polar), in B4C ground from single'
        ' crystals, by neutron powder diffraction at 12 and 298 K. The'
        ' Uiso of the sites are'
        f' {b[298][0][0]:.4f}({b[298][0][1] * 1e4:.0f}) and'
        f' {b[298][1][0]:.4f}({b[298][1][1] * 1e4:.0f}) Aa^2 at 298 K,'
        f' those of {fn} {b[298][0][2]:.4f} and {b[298][1][2]:.4f}. At 12 K'
        f' B1 has {b[12][0][0]:.4f}({b[12][0][1] * 1e4:.0f}) Aa^2, below'
        f' the zero point motion of {fn} ({b[12][0][2]:.4f}), and B2'
        f' {b[12][1][0]:.4f}({b[12][1][1] * 1e4:.0f}), which the authors'
        ' take for static disorder (C on B2). From 12 to 298 K the mean'
        f' rises by {rise[0]:.4f}({rise[1] * 1e4:.0f}) Aa^2, in {fn} by'
        f' {rise[2]:.4f}: so large a rise would need far more low energy'
        ' modes than the heat capacity of Kelley 1941 allows (Cv'
        f' {spct( r[1] )} from Cp from 62 to 100 K). Real boron carbide has'
        ' B11C'
        ' icosahedra and C-B-C chains, not the B12 C-C-C model of the'
        ' file. The heat capacity constrains the curves far better than'
        ' these displacements.',
        'C' : f'{KWEI}: Ueq of the chain-end site C4 (6c) in B4C ground'
        ' from single crystals, by neutron powder diffraction at 12 and 298'
        f' K. The file has {kn[298]["C4"][2]:.4f} Aa^2 on this site at 298'
        ' K. The chain centre of real boron carbide is B (B3, 3b, Ueq'
        f' {kn[298]["B3"][0]:.4f}({kn[298]["B3"][1] * 1e4:.0f}) Aa^2 at 298'
        f' K), C in the model of the file ({kn[298]["B3"][2]:.4f}).' }
    return f'''\
# Validation of {fn} against the heat capacity of
# Kelley 1941, the heat capacity and entropy of NIST-JANAF and the
# displacements of Kwei and Morosin 1996.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {xmax:g}

[[plot.data]]
literature = "kelley1941_b4c"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "janaf_c008_b4c"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "janaf_c008_b4c_entropy"
divide_by = 5
gamma = [0, 0]

''' + ''.join( f'''[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "kwei1996_b4c_{e.lower()}"
element = "{e}"

''' for e in elements ) + f'''[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of boron carbide is among'
                     ' the data used.' )}
'''

def export_kelley():
    T, cp, _, _ = kelley()
    ref = { 'authors' : [ 'K.K.Kelley' ], 'title' : 'The specific heats at'
            ' low temperatures of crystalline boric oxide, boron carbide and'
            ' silicon carbide', 'publication' : 'Journal of the American'
            ' Chemical Society 63 (1941) 1137-1139', 'year' : 1941,
            'doi' : '10.1021/ja01849a072' }
    compare.export_literature(
        'kelley1941_b4c', ref, 'Heat capacity Cp of crystalline B4C per mol'
        ' of B4C, adiabatic calorimetry on granular crystalline B4C of the'
        ' Norton Company (96% B4C, 4% free and included graphite), corrected'
        ' for the graphite (by 10.0% at 54.5 K and 0.97% at 294 K), average'
        ' error stated as not above 0.5% apart from that correction. All'
        f' measured points ({T[0]:g} to {T[-1]:g} K, Table I of the'
        ' publication), converted from defined calories (4.1833'
        ' international joules) with 1 cal = 4.184 J.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : np.round( cp, 4 ) } ] )

def export_kwei():
    ref = { 'authors' : [ 'G.H.Kwei', 'B.Morosin' ], 'title' : 'Structures'
            ' of the boron-rich boron carbides from neutron powder'
            ' diffraction: implications for the nature of the'
            ' inter-icosahedral chains', 'publication' : 'Journal of'
            ' Physical Chemistry 100 (1996) 8031-8039', 'year' : 1996,
            'doi' : '10.1021/jp953235j' }
    what = { 'B' : 'Mean of the isotropic displacements Uiso of the two'
             ' icosahedral boron sites B1 and B2 (18h each)', 'C' : 'Ueq'
             ' (Tr U/3) of the chain-end carbon site C4 (6c)' }
    u = [ kwei_ueq( t ) for t in ( 12, 298 ) ]
    for e in elements:
        compare.export_literature(
            f'kwei1996_b4c_{e.lower()}', ref, f'{what[e]} in B4C ground'
            ' from single crystals grown from a Cu melt (11B enriched), by'
            ' time of flight neutron powder diffraction and Rietveld'
            ' refinement with B11C icosahedra and C-B-C chains, at 12 and 298'
            ' K (Table 5 of the publication). The values at 12 K include'
            ' static disorder.', 'msd',
            [ { 'temperatures_K' : [ 12.0, 298.0 ],
                'msd_AA2' : [ round( x[0][e], 6 ) for x in u ],
                'msd_err_AA2' : [ round( float( x[1][e] ), 6 )
                                  for x in u ] } ] )

def datalib():
    # Files for ncrystal-datalib: validation plots and the data of
    # NIST-JANAF, of Kelley 1941 and of Kwei and Morosin 1996.
    compare.export_validation( fn, validation() )
    export_kelley()
    export_kwei()
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table C-008 (boron'
             ' carbide)', 'publication' : 'Journal of Physical and Chemical'
             ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    origin = ( ' of crystalline B4C per mol of B4C, from 100 to 1500 K, from'
               ' table C-008 of NIST-JANAF. An evaluation of calorimetry, so'
               ' shown as calculated.' )
    compare.export_literature(
        'janaf_c008_b4c', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_c008_b4c_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.4f} THz)' )
    for k in ( None, 'mp-696746', 'mp-1238815' ):
        for e, v in ( d if k is None else d[k] )['elements'].items():
            print( f'{k or "phonondb"}, {e}: msd at 293K {v["msd"]:.5f} '
                   f'Aa^2, mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, a_, c_, v, dv in cells():
        print( f'cell of {lbl}: a={a_:.5f} c={c_:.5f} Aa, V={v:.3f} Aa^3,'
               f' {dv:+.2%} from the file' )
    for t, row in kwei_numbers().items():
        for st, ( u, du, m ) in row.items():
            print( f'{KWEI}, {st} at {t} K: U {u:.4f}({du:.4f}) Aa^2, file'
                   f' {m:.5f} ({m / u - 1:+.0%})' )
    for t in ( 12, 298 ):
        u, du = kwei_ueq( t )
        m = msd_at( matutils.subdir( 'results' ) / fn, t )
        print( f'{KWEI} at {t} K: B {u["B"]:.4f}({du["B"]:.4f}), C'
               f' {u["C"]:.4f}({du["C"]:.4f}) Aa^2, file B {m["B"]:.5f}, C'
               f' {m["C"]:.5f}' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["name"]} {v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt, structures() )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_cv()
    plot_kelley( plt )
    print_kelley()
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
