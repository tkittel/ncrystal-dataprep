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


# Plots for the README: Bragg cross sections of the structures compared,
# VDOS curves, heat capacity against Huffman and Norwood (1960) and Todd
# (1949), heat capacity and entropy against NIST-JANAF, msd against
# diffraction and the temperature factors of Cooper and Rouse (1971),
# phonon branches of phonondb against the measured zone centre
# energies and sound velocities, and total cross sections. Also the files
# for ncrystal-datalib.

import NCrystal as NC
import numpy as np
from produce import (
    butt,
    cheetham,
    cooper,
    debye0_elastic,
    elements,
    fn,
    fn_mp,
    fractions,
    huffman,
    huffman_elastic,
    phonondb,
    rows,
    todd,
    todd_s298,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-2741 (PBEsol), phonopy' )
MP = compare.candidate( 'Materials Project mp-2741 (pheasy), phonopy' )
THz_meV = 4.135667696
cifs = ( ( 'COD 9009005 (Wyckoff 1963)', 'cod_9009005.cif' ),
         ( 'COD 5000222 (Batchelder and Simmons 1964)', 'cod_5000222.cif' ),
         ( 'COD 2300449 (Schreyer et al. 2014, 298K)', 'cod_2300449.cif' ),
         ( 'COD 1000043 (Cheetham et al. 1971)', 'cod_1000043.cif' ),
         ( 'COD 1559793 (Kleemiss et al. 2021, 100K)', 'cod_1559793.cif' ) )
# Directions of the branches, with the wave vector at xi=1 (reciprocal
# lattice units of the cubic cell) and the sound velocities along them
# from the elastic constants (key of SOUND of phonons.py, then the
# combination of c11, c44 and c12 and its divisor).
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
direction_vectors = { 'Gamma-X' : [ 1, 0, 0 ], 'Gamma-K-X' : [ 1, 1, 0 ],
                      'Gamma-L' : [ 1, 1, 1 ] }
sound_waves = (
    ( 'Gamma-X', 'LA', ( '[100]', '[100]' ), ( 1, 0, 0 ), 1 ),
    ( 'Gamma-X', 'TA', ( '[100]', '[010]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'LA', ( '[110]', '[110]' ), ( 1, 2, 1 ), 2 ),
    ( 'Gamma-K-X', 'TA [001]', ( '[110]', '[001]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'TA [1-10]', ( '[110]', '[1-10]' ), ( 1, 0, -1 ), 2 ),
    ( 'Gamma-L', 'LA', ( '[111]', '[111]' ), ( 1, 4, 2 ), 3 ),
    ( 'Gamma-L', 'TA', ( '[111]', '[1-10]' ), ( 1, 1, -1 ), 3 ) )
XL = "X'2"
# Zone centre energies (meV) at 300K of Table III of Schmalzl et al. (2003).
gamma_modes = ( ( 'Gamma15 (TO)', 'TO', 'T1u TO' ),
                ( "Gamma25' (Raman)", 'Raman', 'T2g' ),
                ( 'Gamma15 (LO)', 'LO', 'T1u LO' ) )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ) )

def value( text ):
    # A number as printed with its esd in brackets: (value, esd or None).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def cif_uiso( f ):
    # {element: (Uiso, esd)} (Aa^2) of the sites of a CIF file of input/.
    lines = inp( f ).read_text().splitlines()
    i = max( k for k, ln in enumerate( lines )
             if ln.strip() == '_atom_site_U_iso_or_equiv' )
    while lines[i].startswith( '_' ):
        i -= 1
    head = []
    for ln in lines[i + 1:]:
        if not ln.startswith( '_' ):
            break
        head.append( ln.strip() )
    res = {}
    k = i + 1 + len( head )
    while k < len( lines ) and lines[k].split() and not lines[k].startswith(
            ( '_', 'loop_' ) ):
        p = dict( zip( head, lines[k].split(), strict = True ) )
        el = p.get( '_atom_site_type_symbol', p['_atom_site_label'] )
        res[el.rstrip( '0123456789+-' )] = value(
            p['_atom_site_U_iso_or_equiv'] )
        k += 1
    return res

def kleemiss():
    return cif_uiso( 'cod_1559793.cif' )

def schreyer():
    return cif_uiso( 'cod_2300449.cif' )

def schmalzl():
    # {label of gamma_modes: energy (meV)} at 300K, measured (rows of Table
    # III told apart by TO, Raman and LO in their labels).
    res = {}
    for r in rows( 'schmalzl2003_table3.csv' ):
        lbl = [ m for m, k, _ in gamma_modes if f'({k})' in r['mode'] ]
        if lbl:
            res[lbl[0]] = float( r['expt_300K'] )
    assert len( res ) == len( gamma_modes )
    return res

def velocity( T, combo, div ):
    # Sound velocity (m/s) of Huffman and Norwood at T (K) for the elastic
    # constant (a*c11 + b*c44 + c*c12)/div.
    rho, c11, c44, c12 = huffman_elastic()[T]
    c = ( combo[0] * c11 + combo[1] * c44 + combo[2] * c12 ) / div
    return float( np.sqrt( 1e9 * c / ( 1e3 * rho ) ) )

def cp_minus_cv():
    # (T, (Cp-Cv)/Cp) at the temperatures of Table II of Huffman and Norwood
    # from 80K: T V beta^2 K, with beta = -dln(rho)/dT from their densities
    # and K = (c11+2 c12)/3 (adiabatic, slightly above the isothermal one),
    # Cp from Todd (1949) and NIST-JANAF at 298.15K.
    el = huffman_elastic()
    T = np.array( sorted( el ) )
    rho = np.array( [ el[t][0] for t in T ] )
    K = np.array( [ ( el[t][1] + 2 * el[t][3] ) / 3 for t in T ] )
    beta = -np.gradient( np.log( rho ), T )
    V = 78.075e-6 / rho
    d = T * V * beta**2 * 1e9 * K
    tt, ct = todd()
    keep = T >= 80
    return T[keep], d[keep] / np.interp( T[keep], tt, ct )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 9007060)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Ca', 'F', 8 ), ( 'F', 'F', 6 ) ) )
    review.plot_structures( s, 0, 'CaF2', wl = np.linspace( 0.5, 7.0, 651 ) )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.065 )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Huffman and Norwood (single
    # crystal, 3.6 to 30K) and Todd (natural crystals, 53 to 297K), per mol
    # of CaF2, with Cv/Cp-1 against log(T). Printed: Cv/Cp-1 at some
    # measured temperatures, Debye temperatures at 0K, and (Cp-Cv)/Cp.
    plt = plots.plt()
    th, ch = huffman()
    tt, ct = todd()
    T = np.concatenate( ( th, tt ) )
    cp = np.concatenate( ( ch, ct ) )
    Tc = np.geomspace( 3, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.cv_file( f, Tc ), label = lbl, **st )
        r = 3 * compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2,
                     **{ **st, 'ls' : 'none' } )
        sel = [ 3.617, 5.005, 8.171, 14.59, 20.19, 25.47, 30.08, 53.51,
                76.25, 95.04, 124.37, 155.6, 206.2, 256.3, 296.5 ]
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if np.isclose( t, sel, atol = 0.01 ).any() ) )
        low = r[:len( th )][th < 6].mean()
        print( f'{lbl}: mean Cv/Cp-1 below 6K {100 * low:+.1f}%, Debye'
               f' temperature at 0K from the VDOS at 2K {debye_low( f ):.0f}K' )
    axs[0].plot( th, ch, 'ko', ms = 2.5, mfc = 'none', label =
                 compare.measured( 'Huffman and Norwood 1960 (single '
                                   'crystal)' ) )
    axs[0].plot( tt, ct, 'ks', ms = 2.5, label = compare.measured(
        'Todd 1949 (natural crystals)' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 3e-3, 100 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol CaF2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    tm, d = cp_minus_cv()
    axs[1].plot( tm, -100 * d, 'k:', lw = 1,
                 label = '-(Cp-Cv)/Cp (thermal expansion)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 3, 320 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )
    print( 'Debye temperature at 0K from the elastic constants of Huffman and'
           f' Norwood at 4.2K: {debye0_elastic():.1f}K (they give 513.6(25)'
           f'K), at 300K {debye0_elastic( 300 ):.1f}K, phonondb (sound'
           f' velocities) {phonondb()["debye0"]:.1f}K' )
    print( '(Cp-Cv)/Cp: ' + ', '.join(
        f'{t:g}K {100 * x:.2f}%' for t, x in zip( tm, d, strict = True ) ) )
    for t in ( 100, 150, 200 ):
        c = [ 3 * compare.cv_file( f, [ t ] )[0] for _, f in dyn() ]
        print( f'Cv at {t}K / that of {NEW} - 1: {OLD} {c[0] / c[1] - 1:+.2%}'
               f', {MP} {c[2] / c[1] - 1:+.2%}' )

def debye_low( f, t = 2.0 ):
    # Debye temperature (K) of the Debye model with the Cv of a data file at
    # t (K), per mol of atoms.
    c = compare.cv_file( f, [ t ] )[0]
    return float( np.cbrt( 12 * np.pi**4 / 5 * 8.314462618 * t**3 / c ) )

def plot_thermo():
    review.plot_thermo( dyn(), 'Ca-014', 3, 1400,
                        ( 100, 200, 298.15, 500, 1000, 1400 ) )
    S, dS = todd_s298
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 298.16 ] )[0]
        print( f'{lbl}: S(298.16K) {s:.2f} J/(K mol CaF2), Todd 1949 '
               f'{S:.2f}({100 * dS:.0f}), {s / S - 1:+.1%}' )

def measured_msd():
    # (label, T, {element: msd}) of the diffraction studies.
    c, k, s = cheetham(), kleemiss(), schreyer()
    return [
        ( compare.measured( 'Cheetham 1971, neutron powder, RT' ), 293.0,
          { e : v[0] for e, v in c.items() } ),
        ( compare.measured( 'Kleemiss 2021, X-ray single crystal' ), 100.0,
          { e : v[0] for e, v in k.items() } ),
        ( compare.measured( 'Schreyer 2014, X-ray powder' ), 298.0,
          { e : v[0] for e, v in s.items() } ),
        ( compare.measured( 'Butt 1993, recommended' ), 293.0,
          { e : v[0] for e, v in butt().items() } ) ]

def cooper_msd():
    # (label, T, {element: msd}) of the temperature factors of Cooper and
    # Rouse, calculated from the phonons measured by Elcombe and Pryor.
    return [ ( 'Cooper 1971 (from the phonons of Elcombe and Pryor 1970)',
               293.0, cooper()[0] ) ]

def plot_msd():
    meas = measured_msd()
    review.plot_msd( dyn(), elements, meas, cooper_msd(), tmax = 1000 )
    for lbl, t, u in meas + cooper_msd():
        print( f'{lbl} ({t:g}K): ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.1%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (NCrystal 4.4.6, proposed, Materials'
               ' Project: calculated / measured - 1)' )
    print( 'Cooper and Rouse: temperature of B = 8 pi^2 kT / alpha: '
           + ', '.join( f'{t:.1f}K' for t in cooper()[1] ) )

def branches( key = 'phonondb' ):
    return phonondb( key )['bands']

def gamma_energies( key ):
    # {mode of gamma_modes: energy (meV)} of phonondb or the Materials
    # Project (key), the LO along [100] (without Born charges equal to TO).
    ph = phonondb( key )
    m = { k : v for k, v in ph['gamma']['modes'] if v > 0 }
    calc = { 'TO' : m['T1u'], 'Raman' : m['T2g'],
             'LO' : ( ph['gamma']['lo_100'] or [ m['T1u'] ] )[0] }
    return { lbl : THz_meV * calc[k] for lbl, k, _ in gamma_modes }

def sound_ratios( key, T ):
    # Sound velocities of phonondb or the Materials Project / those of the
    # elastic constants of Huffman and Norwood at T - 1, in the order of
    # sound_waves.
    s = { ( p, w ) : v for p, w, v in phonondb( key )['sound'] }
    return [ 1e3 * s[k] / velocity( T, combo, div ) - 1
             for _, _, k, combo, div in sound_waves ]

def x_point( key ):
    # Lowest and highest energies (meV) at X of phonondb or the Materials
    # Project (end of Gamma-X), for the X'2 and X1 modes of Schmalzl et al.
    f = [ y[-1] for y in branches( key )['Gamma-X']['branches'] ]
    return { "X'2" : THz_meV * min( f ), 'X1' : THz_meV * max( f ) }

def schmalzl_x():
    # {mode: energy (meV)} at X at 300K of Schmalzl et al. (fits printed
    # beside Figs. 3 and 4).
    return { r['mode'] : float( r['center_meV'] )
             for r in rows( 'schmalzl2003_fig3-4.csv' ) if r['T_K'] == '300' }

def plot_dispersion():
    # Branches of phonondb and of the Materials Project against the zone
    # centre energies of Schmalzl et al. (2003, 300K), their X point modes,
    # and the sound velocities of Huffman and Norwood (1960) at 4.2 and
    # 300K. Printed: ratios.
    plt = plots.plt()
    a = 5.4631
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in ( ( 'phonondb', NEW, { 'color' : 'C3', 'lw' : 1 } ),
                          ( 'mp', MP, { 'color' : 'C0', 'lw' : 0.8,
                                        'ls' : '--' } ) ):
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, y in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( y ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    b = branches()
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.array( b[d]['xi'] )
        h = np.array( direction_vectors[d], dtype = float )
        q = xi * 2 * np.pi / a * np.linalg.norm( h ) * 1e10
        for T, ls in ( ( 4.2, '-' ), ( 300.0, ':' ) ):
            for k, ( dd, _, _, combo, div ) in enumerate( sound_waves ):
                if dd != d:
                    continue
                v = velocity( T, combo, div )
                sel = xi <= 0.2
                ax.plot( xi[sel], 1e3 * 6.582119569e-16 * v * q[sel], 'k',
                         ls = ls, lw = 0.8, label = (
                             compare.measured( f'sound velocities, Huffman '
                                               f'and Norwood 1960, {T:g}K' )
                             if d == directions[0] and k == 0 else None ) )
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, xi[-1] )
        ax.set_xlabel( 'xi [rlu]' )
    g = schmalzl()
    gx = schmalzl_x()
    axs[0].plot( [ 0 ] * len( g ), list( g.values() ), 'ko', ms = 4,
                 mfc = 'none', label = compare.measured(
                     'Schmalzl 2003, 300K (Gamma and X)' ) )
    axs[0].plot( [ 1 ] * len( gx ), list( gx.values() ), 'ko', ms = 4,
                 mfc = 'none', clip_on = False )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 65 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key in ( 'phonondb', 'mp' ):
        e = gamma_energies( key )
        x = x_point( key )
        print( f'{key}: ' + ', '.join(
            f'{lbl} {e[lbl]:.2f} meV (measured {g[lbl]}, '
            f'{e[lbl] / g[lbl] - 1:+.1%})' for lbl, _, _ in gamma_modes )
               + ', ' + ', '.join(
                   f'{m} {x[m]:.2f} meV (measured {v}, {x[m] / v - 1:+.1%})'
                   for m, v in gx.items() ) )
        r4, r3 = sound_ratios( key, 4.2 ), sound_ratios( key, 300.0 )
        for ( d, br, *_ ), u, w in zip( sound_waves, r4, r3, strict = True ):
            print( f'  {d} {br}: {key} / Huffman and Norwood - 1: 4.2K '
                   f'{u:+.1%}, 300K {w:+.1%}' )
        for d in directions:
            print( f'  {d}: largest second difference of the branches '
                   f'{branches( key )[d]["max_second_difference"]} THz' )
    for d, br, _, combo, div in sound_waves:
        v4, v3 = velocity( 4.2, combo, div ), velocity( 300.0, combo, div )
        print( f'{d} {br}: Huffman and Norwood {v4:.0f} (4.2K), {v3:.0f} m/s'
               ' (300K)' )

def plot_xs():
    review.plot_xs( [ ( 'file of NCrystal 4.4.6', inp( fn ), '-' ),
                      ( 'proposed', out( fn ), '--' ) ], ( 20, 293.15 ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp' ):
        ph = phonondb( key )
        print( f'{key}: cell {ph["cell"]:.5f} Aa, Debye temperature at 0K '
               f'{ph["debye0"]} K, Gamma {ph["gamma"]}' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 8.0, 751 )
        a, b = ( compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        lo = wl > 6.4
        print( f'{T:g}K, without Bragg scattering: proposed / NCrystal 4.4.6'
               f' - 1 from 0.5 to 6.4Aa {np.mean( b[~lo] / a[~lo] - 1 ):+.2%}'
               f', beyond 6.4Aa {np.mean( b[lo] / a[lo] - 1 ):+.2%}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

huffman_ref = ref( [ 'D.R.Huffman', 'M.H.Norwood' ], 'Specific heat and'
                   ' elastic constants of calcium fluoride at low'
                   ' temperatures', 'Physical Review 117 (1960) 709-711',
                   1960, '10.1103/PhysRev.117.709' )
todd_ref = ref( [ 'S.S.Todd' ], 'Heat capacities at low temperatures and'
                ' entropies of magnesium and calcium fluorides', 'Journal of'
                ' the American Chemical Society 71 (1949) 4115-4116', 1949,
                '10.1021/ja01180a068' )
janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table Ca-014 (calcium'
              ' fluoride)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
cheetham_ref = ref( [ 'A.K.Cheetham', 'B.E.F.Fender', 'M.J.Cooper' ],
                    'Defect structure of calcium fluoride containing excess'
                    ' anions: I. Bragg scattering', 'Journal of Physics C 4'
                    ' (1971) 3107-3121', 1971, '10.1088/0022-3719/4/18/016' )
kleemiss_ref = ref( [ 'F.Kleemiss', 'O.V.Dolomanov', 'M.Bodensteiner',
                      'N.Peyerimhoff', 'L.Midgley', 'L.J.Bourhis',
                      'A.Genoni', 'L.A.Malaspina', 'D.Jayatilaka',
                      'J.L.Spencer', 'F.White', 'B.Grundkoetter-Stock',
                      'S.Steinhauer', 'D.Lentz', 'H.Puschmann',
                      'S.Grabowsky' ], 'Accurate crystal structures and'
                    ' chemical properties from NoSpherA2', 'Chemical Science'
                    ' 12 (2021) 1675-1692', 2021, '10.1039/D0SC05526C' )
schreyer_ref = ref( [ 'M.Schreyer', 'L.Guo', 'S.Thirunahari', 'F.Gao',
                      'M.Garland' ], 'Simultaneous determination of several'
                    ' crystal structures from powder mixtures: the'
                    ' combination of powder X-ray diffraction, band-target'
                    ' entropy minimization and Rietveld methods', 'Journal of'
                    ' Applied Crystallography 47 (2014) 659-667', 2014,
                    '10.1107/S1600576714003379' )
butt_ref = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation'
                ' of temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' )
cooper_ref = ref( [ 'M.J.Cooper', 'K.D.Rouse' ], 'A neutron diffraction'
                  ' study of SrF2 and CaF2', 'Acta Crystallographica A27'
                  ' (1971) 622-628', 1971, '10.1107/S0567739471001360' )
schmalzl_ref = ref( [ 'K.Schmalzl', 'D.Strauch', 'H.Schober' ],
                    'Lattice-dynamical and ground-state properties of CaF2'
                    ' studied by inelastic neutron scattering and'
                    ' density-functional methods', 'Physical Review B 68'
                    ' (2003) 144301', 2003, '10.1103/PhysRevB.68.144301' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-2741'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 'e656e00b-aeae-46a8-b882-7e828ae0bbb7' )

def export_thermo():
    th, ch = huffman()
    compare.export_literature(
        'huffman1960_caf2', huffman_ref,
        'Heat capacity of a single crystal of CaF2 (123 g, from Harshaw'
        ' Chemical Company) from 3.6 to 30 K, per mol of CaF2, all'
        ' measured points of Table I of the publication, converted from'
        ' cal/(K mol) with the thermochemical calorie of 4.184 J. The'
        ' publication calls them Cv, as Cp and Cv do not differ at these'
        ' temperatures.', 'heat_capacity',
        [ { 'temperatures_K' : th.tolist(),
            'cp_J_per_K_mol' : [ float( f'{x:.4g}' ) for x in ch ] } ] )
    tt, ct = todd()
    compare.export_literature(
        'todd1949_caf2', todd_ref,
        'Heat capacity Cp of CaF2 (ground natural fluorite crystals, 252 g)'
        ' from 53 to 297 K, per mol of CaF2, from adiabatic calorimetry,'
        ' all measured points of Table I of the publication, converted from'
        ' cal/(K mol) with the thermochemical calorie of 4.184 J. Stated'
        ' accuracy 0.3%. The extrapolated value at 298.16 K is left out.',
        'heat_capacity',
        [ { 'temperatures_K' : tt.tolist(),
            'cp_J_per_K_mol' : [ float( f'{x:.4g}' ) for x in ct ] } ] )
    S, dS = todd_s298
    compare.export_literature(
        'todd1949_caf2_entropy', todd_ref,
        'Entropy of CaF2 at 298.16 K, per mol of CaF2, from Table II of the'
        ' publication (16.46(8) cal/(K mol), of which 0.64 extrapolated'
        ' below 51 K), converted with the thermochemical calorie of'
        ' 4.184 J.', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ], 's_J_per_K_mol' : [ round( S, 2 ) ],
            's_err_J_per_K_mol' : [ round( dS, 2 ) ] } ] )
    T, _, S = compare.janaf( 'Ca-014', tmin = 100, tmax = 1400 )
    compare.export_literature(
        'janaf_ca014_caf2_entropy', janaf_ref,
        'Entropy of crystalline CaF2 (alpha phase) per mol of CaF2, from 100'
        ' to 1400 K, from table Ca-014 of NIST-JANAF (an evaluation of'
        ' calorimetry, so shown as calculated). Its transition to the'
        ' superionic beta phase at 1424 K is left out.', 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def export_msd():
    c, k, s = cheetham(), kleemiss(), schreyer()
    for el, name in ( ( 'Ca', 'Ca' ), ( 'F', 'F' ) ):
        b = { 'Ca' : 'M', 'F' : 'F' }[el]
        compare.export_literature(
            f'cheetham1971_caf2_{el.lower()}', cheetham_ref,
            f'Isotropic temperature factor B({b}) of {name} in CaF2 (Table 4'
            ' of the publication, column CaF2 (RT)), from neutron powder'
            ' diffraction (1.12 Aa, 15 reflections) on Optran grade CaF2 at'
            ' room temperature (taken as 293 K), refined with b(Ca).'
            ' No correction for thermal diffuse scattering is mentioned.',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( 8 * np.pi**2 * c[el][0], 2 ) ],
                'b_err_AA2' : [ round( 8 * np.pi**2 * c[el][1], 2 ) ] } ] )
        compare.export_literature(
            f'kleemiss2021_caf2_{el.lower()}', kleemiss_ref,
            f'Mean squared displacement Ueq of {name} in CaF2 from single'
            ' crystal X-ray diffraction (Ag Ka, 100 K, refined with'
            ' aspherical atomic form factors), as given in COD 1559793.',
            'msd', [ { 'temperatures_K' : [ 100.0 ],
                       'msd_AA2' : [ k[el][0] ],
                       'msd_err_AA2' : [ k[el][1] ] } ] )
        compare.export_literature(
            f'schreyer2014_caf2_{el.lower()}', schreyer_ref,
            f'Mean squared displacement Uiso of {name} in CaF2 from a'
            ' Rietveld refinement of X-ray powder diffraction (Cu Ka) at'
            ' 298 K, of a mixture of powders, as given in COD 2300449. No'
            ' correction for absorption or thermal diffuse scattering is'
            ' mentioned in the CIF.', 'msd',
            [ { 'temperatures_K' : [ 298.0 ], 'msd_AA2' : [ s[el][0] ],
                'msd_err_AA2' : [ s[el][1] ] } ] )
        bu = butt()
        compare.export_literature(
            f'butt1993_caf2_{el.lower()}', butt_ref,
            f'Recommended isotropic temperature factor B of {name} in CaF2 at'
            ' room temperature (293 K), Table 1 of the publication: the'
            ' weighted mean of seven diffraction studies (Cheetham et al.'
            ' 1971 among them), with its esd.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( 8 * np.pi**2 * bu[el][0], 2 ) ],
                'b_err_AA2' : [ round( 8 * np.pi**2 * bu[el][1], 2 ) ] } ] )
        b = { 'Ca' : 'M', 'F' : 'F' }[el]
        compare.export_literature(
            f'cooper1971_caf2_{el.lower()}', cooper_ref,
            f'Isotropic temperature factor B({b}) of {name} in CaF2 at room'
            ' temperature (Table 12 of the publication, 0.507 Aa^2 for Ca,'
            ' 0.697 Aa^2 for F, without standard deviations), used with'
            ' single crystal neutron diffraction data but not refined (they'
            ' correlated with the extinction correction): calculated from'
            ' the temperature factors of Elcombe and Pryor (1970), from'
            ' their phonon frequency measurements, so shown as calculated.'
            ' The temperature is taken as 293 K, the one at which B = 8 pi^2'
            ' kT/alpha with the alpha of the same table.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( 8 * np.pi**2 * cooper()[0][el], 3 ) ] } ],
            calculated = True )

def export_dispersion():
    g = schmalzl()
    compare.export_literature(
        'schmalzl2003_caf2_gamma', schmalzl_ref,
        'Energies of the modes at the zone centre of CaF2 at 300 K, from'
        ' the column "Expt. (300 K)" of Table III of the publication, from'
        ' coherent inelastic neutron scattering on a single crystal (IN1'
        ' and IN3, ILL). The branches measured are shown in a figure only.',
        'dispersion',
        [ { 'temperature_K' : 300.0, 'direction' : 'Gamma', 'branch' : br,
            'xi' : [ 0.0 ], 'energy_meV' : [ g[lbl] ], 'method' : 'neutron' }
          for lbl, _, br in gamma_modes ] )
    series = []
    for T in ( 4.2, 300.0 ):
        for d, br, _, combo, div in sound_waves:
            series.append( { 'temperature_K' : T, 'direction' : d,
                             'branch' : br, 'velocity_m_per_s' : round(
                                 velocity( T, combo, div ) ),
                             'method' : 'elastic constants' } )
    rho4, *c4 = huffman_elastic()[4.2]
    rho3, *c3 = huffman_elastic()[300.0]
    compare.export_literature(
        'huffman1960_caf2_sound', huffman_ref,
        'Sound velocities of CaF2 at 4.2 and 300 K from the elastic constants'
        ' measured by ultrasound on a single crystal, Table II of the'
        f' publication (c11, c44, c12 = {c4[0]:g}, {c4[1]:g}, {c4[2]:g} GPa at'
        f' 4.2 K, {c3[0]:g}, {c3[1]:g}, {c3[2]:g} GPa at 300 K), as'
        ' v = sqrt(C/rho) with the densities of the same table'
        f' ({rho4:g} and {rho3:g} g/cm^3), along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves'
        ' along [110] in its label.', 'sound_velocity', series )
    gx = schmalzl_x()
    compare.export_literature(
        'schmalzl2003_caf2_x', schmalzl_ref,
        'Energies of the lowest (X\'2, longitudinal) and highest (X1) modes at'
        ' the X point of CaF2 at 300 K, the centres of the fits to the'
        ' neutron spectra (IN1, ILL, single crystal) printed as numbers'
        ' beside Figs. 3 and 4 of the publication (wave vectors (6,1,1) and'
        ' (7,0,0) in units of 2 pi/a), shown at xi = 1 of (xi,0,0).',
        'dispersion',
        [ { 'temperature_K' : 300.0, 'direction' : 'Gamma-X', 'branch' : m,
            'xi' : [ 1.0 ], 'energy_meV' : [ v ] } for m, v in gx.items() ] )
    bm = branches( 'mp' )
    compare.export_literature(
        'materialsproject_mp2741_caf2', mp_ref,
        'Phonon branches of CaF2 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges),'
        f' entry mp-2741, {mp_url}, the same calculation as the phonon'
        ' spectra of CaF2_sg225_CalciumFlouride_mp.ncmat, along (xi,0,0)'
        ' (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi) (Gamma-L) in units'
        ' of 2 pi/a of the cubic cell, xi in steps of 0.01, one series per'
        ' branch, followed through crossings by the overlap of the'
        ' eigenvectors at neighbouring wave vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : bm[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bm[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    b = branches()
    compare.export_literature(
        'togo_phonondb_mp2741_caf2', togo_ref,
        'Phonon branches of CaF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-2741, {phonondb_url}, the same'
        ' calculation as the phonon spectra of'
        ' CaF2_sg225_CalciumFlouride.ncmat,'
        ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi)'
        ' (Gamma-L) in units of 2 pi/a of the cubic cell, xi in steps of'
        ' 0.01, one series per branch, followed through crossings by the'
        ' overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion',
        [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in b[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )

validation = """\
# Validation of CaF2_sg225_CalciumFlouride.ncmat against the measured heat
# capacity and entropy, the displacements of Ca and F from diffraction,
# and the measured phonons at the zone centre and at X and sound
# velocities.

[[datafile]]
file = "CaF2_sg225_CalciumFlouride_mp.ncmat"
label = "Materials Project (pheasy)"
reason = "{reason_mp}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 3
xmax = 150

[[plot.data]]
literature = "huffman1960_caf2"
divide_by = 3
gamma = [0, 0]
note = "single crystal"

[[plot.data]]
literature = "todd1949_caf2"
divide_by = 3
gamma = [0, 0]
note = "natural crystals"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 100
xmax = 1400

[[plot.data]]
literature = "todd1949_caf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_ca014_caf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ca"
cfg = [""]
comment = "{c_ca}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "cheetham1971_caf2_ca"
element = "Ca"

[[plot.data]]
literature = "kleemiss2021_caf2_ca"
element = "Ca"

[[plot.data]]
literature = "schreyer2014_caf2_ca"
element = "Ca"

[[plot.data]]
literature = "cooper1971_caf2_ca"
element = "Ca"

[[plot.data]]
literature = "butt1993_caf2_ca"
element = "Ca"

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = "{c_f}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "cheetham1971_caf2_f"
element = "F"

[[plot.data]]
literature = "kleemiss2021_caf2_f"
element = "F"

[[plot.data]]
literature = "schreyer2014_caf2_f"
element = "F"

[[plot.data]]
literature = "cooper1971_caf2_f"
element = "F"

[[plot.data]]
literature = "butt1993_caf2_f"
element = "F"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of CaF2 was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "schmalzl2003_caf2_gamma"

[[plot.data]]
literature = "schmalzl2003_caf2_x"

[[plot.data]]
literature = "huffman1960_caf2_sound"
extra_temperatures = [300]

[[plot.data]]
literature = "togo_phonondb_mp2741_caf2"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp2741_caf2"
line = true
line_reason = "{line_reason_mp}"
vdos_of_datafile = "CaF2_sg225_CalciumFlouride_mp.ncmat"
"""

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # The numbers of the comments of the validation plots.
    th, ch = huffman()
    tt, ct = todd()
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'mp' ), dyn(), strict = True ):
        def r( T, cp, t, f = f ):
            i = int( np.argmin( abs( T - t ) ) )
            return 3 * compare.cv_file( f, [ T[i] ] )[0] / cp[i] - 1
        n[key] = {
            'cv4' : np.mean( 3 * compare.cv_file( f, th[th < 6] )
                             / ch[th < 6] - 1 ),
            'cv20' : r( th, ch, 20.19 ), 'cv30' : r( th, ch, 30.08 ),
            'cv53' : r( tt, ct, 53.51 ), 'cv95' : r( tt, ct, 95.04 ),
            'cv296' : r( tt, ct, 296.5 ),
            's298' : 3 * compare.entropy_file( f, [ 298.16 ] )[0]
            / todd_s298[0] - 1,
            'msd' : { t : review.msd_at( f, t ) for t in ( 100, 293, 298 ) } }
    return n

def comments():
    n = numbers()
    p, q = n['new'], n['mp']
    tm, d = cp_minus_cv()
    c, k, s = cheetham(), kleemiss(), schreyer()
    bu = butt()
    ko, _ = cooper()
    ph, mp = phonondb(), phonondb( 'mp' )
    g, gx = schmalzl(), schmalzl_x()
    dg = { key : [ gamma_energies( key )[lbl] / g[lbl] - 1
                   for lbl, _, _ in gamma_modes ] for key in ( 'phonondb',
                                                              'mp' ) }
    dx = { key : { m : x_point( key )[m] / v - 1 for m, v in gx.items() }
           for key in ( 'phonondb', 'mp' ) }
    ds4 = { key : sound_ratios( key, 4.2 ) for key in ( 'phonondb', 'mp' ) }
    ds3 = { key : sound_ratios( key, 300.0 ) for key in ( 'phonondb', 'mp' ) }

    def rng( x ):
        return f'{pc( min( x ), 1 )} to {pc( max( x ), 1 )}'

    def msd( key, el, t, u ):
        return pc( n[key]['msd'][t][el] / u - 1 )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (mp-2741,'
        f' pheasy, with its Born charges, a = {mp["cell"]:.3f} Aa). Heat'
        f' capacity {pc( q["cv4"] )} from the measured one below 6 K,'
        f' {pc( q["cv20"] )} at 20 K, {pc( q["cv30"] )} at 30 K and'
        f' {pc( q["cv95"] )} at 95 K (CaF2_sg225_CalciumFlouride.ncmat'
        f' {pc( p["cv4"] )}, {pc( p["cv20"] )}, {pc( p["cv30"] )} and'
        f' {pc( p["cv95"] )}), entropy at 298 K {pc( q["s298"], 1 )} from'
        f' Todd (1949) ({pc( p["s298"], 1 )}), displacements within 1% of'
        ' those of CaF2_sg225_CalciumFlouride.ncmat. Its energies at the'
        f' zone centre are {rng( dg["mp"] )} from the measured ones'
        f' ({rng( dg["phonondb"] )}), but it is further from the heat'
        ' capacity below 6 K, which tests the lowest phonon energies.' )
    d150 = np.interp( 150.0, tm, d )
    c_cp = (
        'Heat capacity of a single crystal from 3.6 to 30 K (Huffman and'
        ' Norwood 1960) and of natural crystals from 53 to 297 K (Todd'
        ' 1949). CaF2_sg225_CalciumFlouride.ncmat is'
        f' {pc( p["cv4"] )} from the measurements below 6 K,'
        f' {pc( p["cv20"] )} at 20 K, {pc( p["cv30"] )} at 30 K,'
        f' {pc( p["cv53"] )} at 54 K and {pc( p["cv95"] )} at 95 K: its'
        ' phonons are a few per cent too soft, in line with its sound'
        f' velocities ({rng( ds4["phonondb"] )} from those of the elastic'
        ' constants at 4.2 K) and its Debye temperature at 0 K of'
        f' {ph["debye0"]:.0f} K, against {debye0_elastic():.0f} K from the'
        ' elastic constants and 508(5) K from the heat capacity below 8 K'
        ' (both Huffman and Norwood). The curves of the Materials Project'
        f' give {pc( q["cv4"] )}, {pc( q["cv20"] )},'
        f' {pc( q["cv30"] )}, {pc( q["cv53"] )} and {pc( q["cv95"] )}. Above'
        ' 150 K the difference between Cp and the harmonic Cv, from the'
        ' thermal expansion and elastic constants of Huffman and Norwood'
        f' ({100 * d150:.1f}% at 150 K, {100 * d[-1]:.1f}% at'
        f' {tm[-1]:g} K), is larger than that between the curves, so the'
        ' plot ends there. At 297 K CaF2_sg225_CalciumFlouride.ncmat is'
        f' {pc( p["cv296"], 1 )} from Todd.' )
    c_s = (
        'Entropy at 298.16 K of Todd (1949), from the measured heat capacity,'
        ' and NIST-JANAF (an evaluation). CaF2_sg225_CalciumFlouride.ncmat'
        f' is {pc( p["s298"], 1 )} from Todd, the curves of the Materials'
        f' Project {pc( q["s298"], 1 )}. A harmonic entropy above the'
        ' measured one'
        ' means phonon energies too low. At high temperatures the measured'
        ' entropy also holds thermal expansion and anharmonicity, which the'
        ' harmonic curves lack, and NIST-JANAF rises towards the superionic'
        ' transition at 1424 K.' )

    def c_msd( el ):
        cu, ku, su = c[el][0], k[el][0], s[el][0]
        return (
            f'Neutron powder diffraction at room temperature (Cheetham et al.'
            f' 1971, {cu:.4f}({1e4 * c[el][1]:.0f}) Aa^2), single crystal'
            f' X-ray diffraction at 100 K (Kleemiss et al. 2021, {ku:.5f}) and'
            f' X-ray powder diffraction at 298 K (Schreyer et al. 2014,'
            f' {su:.5f}). CaF2_sg225_CalciumFlouride.ncmat is'
            f' {msd( "new", el, 293, cu )}, {msd( "new", el, 100, ku )} and'
            f' {msd( "new", el, 298, su )} from them, the curves of the'
            f' Materials Project {msd( "mp", el, 293, cu )},'
            f' {msd( "mp", el, 100, ku )} and'
            f' {msd( "mp", el, 298, su )}. The temperature factor used by'
            ' Cooper and Rouse 1971 with single crystal neutron data,'
            ' calculated from the phonons measured by Elcombe and Pryor 1970'
            ' (not refined, as it correlated with the extinction),'
            f' {ko[el]:.5f} Aa^2, shown as calculated:'
            ' CaF2_sg225_CalciumFlouride.ncmat is'
            f' {msd( "new", el, 293, ko[el] )} from it, the Materials Project'
            f' {msd( "mp", el, 293, ko[el] )}. The value recommended by Butt'
            ' et al. 1993 from seven diffraction studies is'
            f' {bu[el][0]:.5f}({1e5 * bu[el][1]:.0f}) Aa^2:'
            f' CaF2_sg225_CalciumFlouride.ncmat is'
            f' {msd( "new", el, 293, bu[el][0] )} from it, the Materials'
            f' Project {msd( "mp", el, 293, bu[el][0] )}, within its'
            f' uncertainty of {bu[el][1] / bu[el][0]:.0%}.' )
    c_ca = c_msd( 'Ca' ) + (
        ' The heat capacity, which like the displacements depends most on'
        ' the lowest phonon energies, shows the phonons of'
        ' CaF2_sg225_CalciumFlouride.ncmat to be a few per cent too soft,'
        ' which makes its displacements a few per cent too large, as found'
        ' against the values of Cooper and Rouse.'
        ' At room temperature the X-ray powder values are'
        f' {1 - s["Ca"][0] / c["Ca"][0]:.0%} (Ca) and'
        f' {1 - s["F"][0] / c["F"][0]:.0%} (F) below the neutron ones, far'
        ' beyond the uncertainties.' )
    c_f = c_msd( 'F' )
    c_disp = (
        'Energies at the zone centre and at X at 300 K from inelastic'
        ' neutron scattering (Schmalzl et al. 2003, the X point modes from'
        ' the fits printed beside their Figs. 3 and 4) and sound velocities'
        ' from the elastic constants of Huffman and Norwood (1960) at 4.2 K'
        ' (300 K on request), against the branches of phonondb (PBEsol,'
        f' a = {ph["cell"]:.3f} Aa, 0.9% below the measured one), from which'
        ' the phonon spectra of CaF2_sg225_CalciumFlouride.ncmat come, and'
        f' of the Materials Project (a = {mp["cell"]:.3f} Aa). phonondb'
        f' gives the TO, Raman and LO energies {pc( dg["phonondb"][0], 1 )},'
        f' {pc( dg["phonondb"][1], 1 )} and {pc( dg["phonondb"][2], 1 )}'
        " from the measured ones, the lowest mode at X (X'2)"
        f' {pc( dx["phonondb"][XL], 1 )} and the highest (X1)'
        f' {pc( dx["phonondb"]["X1"], 1 )}, its sound velocities'
        f' {rng( ds4["phonondb"] )} from those at 4.2 K and'
        f' {rng( ds3["phonondb"] )} from those at 300 K. The Materials'
        f' Project gives {pc( dg["mp"][0], 1 )}, {pc( dg["mp"][1], 1 )} and'
        f' {pc( dg["mp"][2], 1 )} (with its Born charges),'
        f' {pc( dx["mp"][XL], 1 )} and {pc( dx["mp"]["X1"], 1 )} at X,'
        f' and sound velocities {rng( ds4["mp"] )} from those at 4.2 K.'
        ' The branches measured by Schmalzl et al. are shown in a figure of'
        ' the publication only, so they are not shown here.' )

    def line_reason( key ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap (phonopy): the largest second'
                 f' difference along a branch is {dmax:.2f} THz, and the'
                 ' curves were checked by eye.' )
    return { 'reason_mp' : reason_mp, 'c_cp' : c_cp,
             'c_s' : c_s, 'c_ca' : c_ca, 'c_f' : c_f, 'c_disp' : c_disp,
             'line_reason' : line_reason( 'phonondb' ),
             'line_reason_mp' : line_reason( 'mp' ) }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the Materials Project curves.
    compare.export_validation( fn, validation.format( **comments() ) )
    compare.export_datafile( fn_mp )
    export_thermo()
    export_msd()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
