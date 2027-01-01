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
# VDOS curves of the candidates, msd against the displacements measured by
# X-ray diffraction (Maslen et al. 1995, Markgraf and Reeder 1985 at five
# temperatures, Oh et al. 1973), heat capacity and entropy against the
# calorimetry of Hemingway et al. 1977 and Robie and Hemingway 1994 and
# 1995, phonon branches against the sound velocities of the elastic
# constants of Sanchez-Valle et al. 2011, and total cross sections. Also
# the files for ncrystal-datalib, for the proposed file as the data file:
# validation plots, the literature data and the phonon branches of the
# calculations, and the data files of the other candidates.

import json

import numpy as np
import phonons
from phonons import direction_hex, directions
from produce import (
    cell,
    cif_uij,
    decomposition,
    fn,
    fn_other,
    fn_phonondb,
    other,
    phonondb_url,
    proposed,
    read_csv,
    ueq,
    uij,
)

from ncdataprep import compare, matutils, plots, review

elements = ( 'Mg', 'C', 'O' )
fractions = { 'Mg' : 0.2, 'C' : 0.2, 'O' : 0.6 }
THZ = 4.135667696 # meV per THz
mp_url = 'https://next-gen.materialsproject.org/materials/mp-5348'
phonondb_uuid = '461961af-f73e-4665-9e6e-2c17a2b0bb4b'

# Labels of the calculations.
NAME = { 'mp' : 'Materials Project mp-5348 (with Born charges)',
         'mp_nonac' : 'Materials Project mp-5348 (no LO-TO term)',
         'phonondb' : 'phonondb mp-5348 (PBEsol, with Born charges)' }

def out( f ):
    return matutils.subdir( 'output' ) / f

def files():
    # (label, path) of the data file of NCrystal 4.4.6, the proposed file
    # and the other candidates.
    return ( ( compare.old( 'NCrystal 4.4.6 (phonondb 2018, OCLIMAX)' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.proposed( NAME[proposed] ), out( fn ) ),
             ( compare.candidate( NAME['phonondb'] ), out( fn_phonondb ) ),
             ( compare.candidate( NAME[other] ), out( fn_other ) ) )

def phonopy( key ):
    return json.loads( out( 'phonons.json' ).read_text() )[key]

# Measured displacements: (label, CIF file of input/, temperature in K).
xray = ( ( 'Maslen 1995 (synchrotron)', 'cod_9007692.cif', 295.0 ),
         ( 'Markgraf 1985', 'cod_9000971.cif', 297.15 ),
         ( 'Markgraf 1985', 'cod_9000972.cif', 473.15 ),
         ( 'Markgraf 1985', 'cod_9000973.cif', 573.15 ),
         ( 'Markgraf 1985', 'cod_9000974.cif', 673.15 ),
         ( 'Markgraf 1985', 'cod_9000975.cif', 773.15 ) )

def plot_structures():
    structs = review.structures(
        out( fn ), matutils.subdir( 'results' ) / fn,
        'NCrystal 4.4.6 (COD 9007692, c=15.002)',
        ( ( 'COD 9000971 (Markgraf 1985, 297 K)',
            matutils.subdir( 'input' ) / 'cod_9000971.cif', None ),
          ( 'COD 9000380 (Oh 1973)',
            matutils.subdir( 'input' ) / 'cod_9000380.cif', None ),
          ( 'mp-5348 (DFT)', matutils.subdir( 'input' ) / 'mp-5348.cif',
            None ) ) )
    structs[0] = ( 'proposed (Maslen 1995, c=15.007)', *structs[0][1:] )
    review.plot_structures( structs, 0, 'MgCO3' )
    review.print_distances( structs, ( ( 'C', 'O', 3 ), ( 'Mg', 'O', 6 ) ) )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { el : compare.full_vdos( f, el )
                                 for el in elements } )
                        for lbl, f in files() ], fractions, 0.2 )

def plot_msd():
    # msd of the candidates against the Ueq of the X-ray refinements (one
    # marker per publication), and the msd of phonopy at 293 K.
    plt = plots.plt()
    T = np.linspace( 5, 800, 60 )
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.9 ),
                             layout = 'constrained' )
    fl = files()
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in fl ]
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 2
        for ( lbl, _ ), m, st in zip( fl, msd, compare.styles(
                [ lb for lb, _ in fl ] ), strict = True ):
            ax.plot( T, [ v[el] for v in m ], label = lbl if last else None,
                     **st )
        for key, mk in ( ( proposed, 's' ), ( 'phonondb', 'P' ) ):
            ax.plot( [ 293 ], [ phonopy( key )['msd_meshes'][
                f'{el}_extrapolated'] ], mk, ms = 4, color = 'C0',
                     label = f'phonopy, {NAME[key]}' if last else None )
        for src, mk in ( ( 'Maslen 1995 (synchrotron)', 'o' ),
                         ( 'Markgraf 1985', 'd' ) ):
            pts = [ ( t, ueq( f )[el] ) for lbl, f, t in xray if lbl == src ]
            ax.plot( [ x for x, _ in pts ], [ y for _, y in pts ], mk,
                     ms = 5, mfc = 'none', color = 'k',
                     label = compare.measured( f'Ueq, {src}' ) if last
                     else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 800 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def hemingway():
    # Hemingway et al. 1977 from 15 K (below 13 K their values are
    # extrapolated): T, Cp, S per mol of MgCO3.
    r = [ x for x in read_csv( 'hemingway1977_table6.csv' )
          if x['T_K'] >= 15 ]
    return tuple( np.array( [ x[k] for x in r ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def robie1994():
    r = read_csv( 'robie1994_table5.csv' )
    return tuple( np.array( [ x[k] for x in r ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def robie1995():
    r = read_csv( 'robie1995_magnesite.csv' )
    return tuple( np.array( [ x[k] for x in r ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def plot_thermo():
    T, cp, S = hemingway()
    dev = compare.plot_thermo( files(), T, cp / 5, S / 5,
                               'Hemingway et al. 1977', 380,
                               name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {100 * c:+.1f}% {100 * s:+.1f}%'
                          for t, c, s in zip( T, dc, ds, strict = True )
                          if t in ( 20, 30, 50, 100, 200, room() ) ) )
    T4, cp4, _ = robie1994()
    for lbl, f in files():
        print( f'{lbl}: Cv/Cp-1 against Robie and Hemingway 1994 at',
               ', '.join( f'{t:g}K'
                          f' {5 * compare.cv_file( f, [ t ] )[0] / c - 1:+.1%}'
                          for t, c in zip( T4, cp4, strict = True )
                          if t in ( 25, 30, 40, 50, 70, 100, 200, room() ) ) )
    for lbl, f in files():
        print( f'{lbl}: Debye temperature at 0 K {theta0( f ):.0f} K (elastic'
               f' constants {debye_elastic( [ 1.0 ] )[1]:.0f} K)' )
    print( 'Robie and Hemingway 1994 / Hemingway et al. 1977 - 1 (Cp): '
           + ', '.join( f'{t:g}K {cp4_over( t ):+.2%}' for t in
                        ( 25, 30, 40, 50, 70, 100, 200, room() ) ) )
    T5, cp5, S5 = robie1995()
    print( 'Robie and Hemingway 1995: Cv/Cp-1 and phonon energies from'
           ' entropy:' )
    for lbl, f in files():
        print( f'  {lbl}: ' + ', '.join(
            f'{t:g}K {compare.cv_file( f, [ t ] )[0] * 5 / c - 1:+.2%} '
            + pct( d ) for t, c, d in zip(
                T5, cp5, compare.softening_file( f, T5, S5 / 5 ),
                strict = True ) ) )

def elastic():
    # Elastic constants (GPa) of Sanchez-Valle et al. 2011 and their
    # uncertainties, and the density (g/cm3).
    return { x['quantity'] : ( x['value'], x['uncertainty'] )
             for x in read_csv( 'sanchezvalle2011_table1.csv' ) }

def elastic_matrix( c ):
    # Elastic constants (6x6, Voigt notation, Pa) of a trigonal crystal (x
    # along a, z along c) of c = (C11, C33, C44, C12, C13, C14) in GPa.
    c11, c33, c44, c12, c13, c14 = c
    return np.array( [ [ c11, c12, c13, c14, 0, 0 ],
                       [ c12, c11, c13, -c14, 0, 0 ],
                       [ c13, c13, c33, 0, 0, 0 ],
                       [ c14, -c14, 0, c44, 0, 0 ],
                       [ 0, 0, 0, 0, c44, c14 ],
                       [ 0, 0, 0, 0, c14, ( c11 - c12 ) / 2 ] ] ) * 1e9

def christoffel( c, n, rho ):
    # Phase velocities (m/s, ascending) and polarisations of plane waves
    # along n (cartesian, x along a, z along c) for elastic constants c
    # (C11, C33, C44, C12, C13, C14 in GPa) and density rho (kg/m^3).
    C = elastic_matrix( c )
    vo = ( ( 0, 5, 4 ), ( 5, 1, 3 ), ( 4, 3, 2 ) )
    n = np.asarray( n ) / np.linalg.norm( n )
    G = np.array( [ [ sum( C[vo[i][j], vo[k][m]] * n[j] * n[m]
                           for j in range( 3 ) for m in range( 3 ) )
                      for k in range( 3 ) ] for i in range( 3 ) ] )
    w, e = np.linalg.eigh( G )
    return np.sqrt( w / rho ), e

def hex_cart( hh ):
    # Cartesian wave vector (1/Aa, no 2 pi) of hexagonal indices hh, in
    # the cell of the data file.
    return np.asarray( hh, dtype = float ) @ np.linalg.inv(
        review._lattice( cell ) ).T

# Sign of C14 of Sanchez-Valle et al. (printed as +19.8 GPa for the obverse
# setting, with axes described differently in section 2.1 and in the
# caption of Figure 2, so the mapping is not taken from the text) in the
# axes of the data file (x along a, z along c, O at x,0,1/4): negative, as
# all four calculations show (their slowest transverse wave is slower along
# Gamma-A than along Gamma-D, as with C14 < 0, while C14 > 0 gives the
# reverse; velocity_table() prints both).
c14_sign = -1

def sound_velocities( sign = c14_sign ):
    # Velocities (m/s) of the three acoustic waves along each direction from
    # the elastic constants of Sanchez-Valle et al. 2011 (C14 with the sign
    # given in the axes of the data file times sign), with their errors
    # (from the uncertainties of the constants, taken as independent) and
    # the label LA (quasi-longitudinal) or TA: {name: [(label, v, err)]}.
    e = elastic()
    keys = ( 'C11', 'C33', 'C44', 'C12', 'C13', 'C14' )
    c = np.array( [ e[k][0] for k in keys ] ) * [ 1, 1, 1, 1, 1, sign ]
    dc = np.array( [ e[k][1] for k in keys ] )
    rho = 1e3 * e['density'][0]
    res = {}
    for name in directions:
        n = hex_cart( direction_hex( name ) )
        v, pol = christoffel( c, n, rho )
        dv = np.zeros( 3 )
        for j in range( 6 ):
            cj = c.copy()
            cj[j] += dc[j]
            dv += ( christoffel( cj, n, rho )[0] - v )**2
        nn = n / np.linalg.norm( n )
        res[name] = [ ( 'LA' if abs( pol[:, i] @ nn ) > 0.7 else 'TA',
                        float( v[i] ), float( np.sqrt( dv[i] ) ) )
                      for i in range( 3 ) ]
    return res

def velocity_table():
    # Calculated acoustic velocities against the elastic constants, for both
    # signs of C14, printed. Returns {key: [relative deviations]} for the
    # sign of C14 used (c14_sign).
    out_ = {}
    for sign in ( c14_sign, -c14_sign ):
        sv = sound_velocities( sign )
        print( f'Sanchez-Valle et al. 2011 (C14 sign {sign:+d}): ' + ', '.join(
            f'{n} ' + '/'.join( f'{v:.0f}' for _, v, _ in x )
            for n, x in sv.items() ) )
        for k in ( 'mp', 'mp_nonac', 'phonondb', 'phonondb_nonac' ):
            b = phonopy( k )['bands']
            rel = [ vc / vm - 1 for n in directions for vc, ( _, vm, _ )
                    in zip( b[n]['acoustic_velocities'], sv[n],
                            strict = True ) ]
            print( f'  {k}: ' + ', '.join(
                f'{n} ' + '/'.join( f'{x:.0f}' for x in
                                    b[n]['acoustic_velocities'] )
                for n in directions ) + ': ' + ' '.join(
                    f'{100 * r:+.0f}%' for r in rel )
                + f' (rms {rms( rel )})' )
            if sign == c14_sign:
                out_[k] = rel
    return out_

def plot_dispersion():
    plt = plots.plt()
    cands = ( ( compare.proposed( NAME[proposed] ), proposed ),
              ( compare.candidate( NAME['phonondb'] ), 'phonondb' ),
              ( compare.candidate( NAME[other] ), other ) )
    sv = sound_velocities()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 4.4 ), sharey = True,
                             layout = 'constrained' )
    for ax, name in zip( axs, directions, strict = True ):
        for ( lbl, key ), st in zip( cands, compare.styles(
                [ c[0] for c in cands ] ), strict = True ):
            b = phonopy( key )['bands'][name]
            for i, f in enumerate( b['branches'] ):
                ax.plot( b['xi'], THZ * np.asarray( f ),
                         label = lbl if i == 0 else None,
                         **{ **st, 'lw' : 0.8 * st.get( 'lw', 1.0 ) } )
        k = np.linalg.norm( hex_cart( direction_hex( name ) ) )
        for i, ( _, v, _ ) in enumerate( sv[name] ):
            x = np.array( [ 0, 0.15 ] )
            ax.plot( x, THZ * v * k * x / 100, 'k:', lw = 1,
                     label = compare.measured(
                         'sound velocities, Sanchez-Valle 2011' )
                     if i == 0 else None )
        if name == 'Gamma-D':
            ax.plot( [ 0.5 ], [ stekiel_f ], 'ko', ms = 4, mfc = 'none',
                     clip_on = False, zorder = 5,
                     label = compare.measured( 'lowest energy at F,'
                                               ' Stekiel 2019 (text)' ) )
        ax.set_title( name, loc = 'left' )
        ax.set_xlabel( 'xi (rhombohedral)' )
        ax.set_xlim( 0, 0.5 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 60 )
    h, lb = axs[0].get_legend_handles_labels()
    h2, lb2 = axs[2].get_legend_handles_labels()
    fig.legend( h + h2[-1:], lb + lb2[-1:], loc = 'outside lower center',
                ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', files()[0][1], '-' ),
                      ( 'proposed', files()[1][1], '--' ) ],
                    ( 293.15, 77 ) )

def summary():
    review.summary( files(), elements )
    review.phonopy_summary( ( 'phonondb', 'mp', 'phonondb_nonac',
                              'mp_nonac' ) )
    for k in ( 'phonondb', 'mp', 'phonondb_nonac', 'mp_nonac' ):
        c = phonopy( k )['msd_meshes']
        print( f'{k} msd (extrapolated): ' + ', '.join(
            f'{el} {c[el + "_extrapolated"]:.5f}' for el in elements ) )
    for lbl, f, t in xray:
        cel, x, u = cif_uij( f )
        print( f'{lbl} {t:g}K {f}: a={cel[0]} c={cel[2]} x(O)={x}, Ueq '
               + ', '.join( f'{el} {v:.5f}' for el, v in ueq( f ).items() )
               + ', anisotropy ' + ', '.join(
                   f'{el} {aniso( cel, v ):.3f}' for el, v in u.items() ) )
    for el, v in uij.items():
        print( f'file uij {el}: anisotropy {aniso( cel_tuple(), v ):.3f}' )
    for lbl, f in files():
        m = review.msd_at( f, 295 )
        ref = ueq( 'cod_9007692.cif' )
        m2 = review.msd_at( f, 297.15 )
        ref2 = ueq( 'cod_9000971.cif' )
        print( f'{lbl}: msd/Ueq-1 Maslen (295K) ' + ', '.join(
            f'{el} {m[el] / ref[el] - 1:+.1%}' for el in elements )
            + '; Markgraf (297K) ' + ', '.join(
                f'{el} {m2[el] / ref2[el] - 1:+.1%}' for el in elements ) )
    mu, _, me = markgraf_uij()
    for _, f, t in xray[1:]:
        cel, _, u = cif_uij( f )
        print( f'Markgraf Table 4 against COD {t:g}K: max |dU| '
               + f'{max( np.abs( mu[t][el] - u[el] ).max() for el in u ):.6f},'
               ' Ueq ' + ', '.join( f'{el} {review.ueq( cel, mu[t][el] ):.5f}'
                                    f'({me[t][el]:.5f})' for el in elements ) )
    v = markgraf_cells()[0]
    t = sorted( v )
    for i, w in ( ( 0, 'a' ), ( 1, 'c' ), ( 2, 'V' ) ):
        mean = ( v[t[-1]][i] / v[t[0]][i] - 1 ) / ( t[-1] - t[0] )
        print( f'Markgraf {w}: ' + ', '.join( f'{x:g}K {v[x][i]:g}'
                                              for x in t )
               + f', mean expansion {mean:.2e}/K' )
    b1, s1, b2 = expansion()
    print( f'volume expansion {b1:.2e}({s1:.0e})/K (24-200C), {b2:.2e}/K'
           f' (200-400C), Reuss bulk modulus {bulk_reuss() / 1e9:.1f} GPa' )
    r0 = rises( None )
    for lbl, f in files():
        r = rises( f )
        print( f'{lbl}: msd rise 297-773K ' + ', '.join(
            f'{el} {r[el]:.5f} ({r0[el] / r[el]:.2f})' for el in elements ) )
    print( 'measured rise ' + ', '.join( f'{el} {r0[el]:.5f}'
                                         for el in elements ) )
    for lbl, f in files():
        x = rise_expected( f )
        print( f'{lbl}: msd rise over harmonic rise, with the softening from'
               ' the entropy, measured (error): ' + ', '.join(
                   f'{el} {x[el][0]:.2f}, {x[el][1]:.2f}({x[el][2]:.2f})'
                   for el in elements ) )
    print( f'Cp - Cv {cp_cv( out( fn ), [ 298.15 ] )[0]:.2f} J/(K mol) at'
           f' 298.15 K, heat capacity plot to {tplot():g} K' )
    nm = nac_methods()
    print( f'Materials Project near Gamma: Gonze and Wang et al. differ by'
           f' up to {nm["Gamma"][0]:.4f} THz, Gonze and no term by'
           f' {nm.pop( "Gamma" )[1]:.2f} THz' )
    for ( name, xi ), ( g, w ) in nm.items():
        print( f'Materials Project, {name} at xi {xi:g}, three lowest branches'
               ' with the non-analytic term over those without it - 1: Gonze '
               + ' '.join( pct( x ) for x in g ) + ', Wang et al. '
               + ' '.join( pct( x ) for x in w ) )
    for k in ( 'mp', 'phonondb', 'mp_nonac', 'phonondb_nonac' ):
        print( f'{k}: lowest energy at F {f_point( k ):.2f} meV'
               f' ({f_point( k ) / stekiel_f - 1:+.1%})' )

def markgraf_cells():
    # Cells of Markgraf and Reeder 1985, Table 1: {T (K): (a, c, V)} and
    # the errors {T: (a, c, V)}.
    rows = read_csv( 'markgraf1985_table1.csv' )
    return ( { r['T_C'] + 273.15 : ( r['a'], r['c'], r['V'] ) for r in rows },
             { r['T_C'] + 273.15 : ( r['a_sd'], r['c_sd'], r['V_sd'] )
               for r in rows } )

def markgraf_uij():
    # uij (CIF convention: U11, U22, U33, U12, U13, U23, Aa^2) and their
    # errors per element and temperature (K) from the beta_ij of Markgraf
    # and Reeder 1985, Table 4, with the cells of Table 1: U_ij = beta_ij /
    # (2 pi^2 a*_i a*_j), a* = b* = 2/(sqrt(3) a), c* = 1/c. beta22 = beta11
    # and beta12 = beta11/2 for Mg and C, beta12 = beta22/2 and beta13 =
    # beta23/2 for O (site symmetry, beta13 is not printed). Also the errors
    # of the Ueq (beta errors taken as independent).
    cells = markgraf_cells()[0]
    out, err, eerr = {}, {}, {}
    for r in read_csv( 'markgraf1985_table4.csv' ):
        t, el = r['T_C'] + 273.15, r['atom']
        a, c, _ = cells[t]
        cel = ( a, a, c, 90, 90, 120 )
        def conv( b11, b22, b33, b23, el = el, a = a, c = c ):
            if el == 'O':
                b = ( b11, b22, b33, b22 / 2, b23 / 2, b23 )
            else:
                b = ( b11, b11, b33, b11 / 2, 0.0, 0.0 )
            ra, rc = 2 / ( np.sqrt( 3 ) * a ), 1 / c
            n = ( ra * ra, ra * ra, rc * rc, ra * ra, ra * rc, ra * rc )
            return np.array( b ) / ( 2 * np.pi**2 * np.array( n ) )
        val = [ r['b11'], r['b22'] if el == 'O' else 0.0, r['b33'],
                r['b23'] if el == 'O' else 0.0 ]
        sd = [ r['b11_sd'], r['b22_sd'] if el == 'O' else 0.0, r['b33_sd'],
               r['b23_sd'] if el == 'O' else 0.0 ]
        u0 = conv( *val )
        du = [ conv( *[ v + ( s if i == k else 0 ) for i, ( v, s ) in
                        enumerate( zip( val, sd, strict = True ) ) ] ) - u0
               for k in range( 4 ) ]
        out.setdefault( t, {} )[el] = u0
        err.setdefault( t, {} )[el] = np.sqrt( np.sum( np.square( du ),
                                                       axis = 0 ) )
        eerr.setdefault( t, {} )[el] = float( np.sqrt( sum(
            review.ueq( cel, d )**2 for d in du ) ) )
    return out, err, eerr

def expansion():
    # Volume expansion coefficients (1/K) from the cells of Markgraf and
    # Reeder 1985: 24 to 200 C (with its error from those of V) for room
    # temperature, and 200 to 400 C for 600 K.
    v, e = markgraf_cells()
    t = sorted( v )
    b1 = ( v[t[1]][2] / v[t[0]][2] - 1 ) / ( t[1] - t[0] )
    s1 = np.hypot( e[t[1]][2], e[t[0]][2] ) / v[t[0]][2] / ( t[1] - t[0] )
    b2 = ( v[t[3]][2] / v[t[1]][2] - 1 ) / ( t[3] - t[1] )
    return b1, s1, b2

def bulk_reuss():
    # Reuss bound of the bulk modulus (Pa) of the elastic constants of
    # Sanchez-Valle et al. 2011.
    e = elastic()
    c11, c33, c44, c12, c13, c14 = ( e[k][0] for k in (
        'C11', 'C33', 'C44', 'C12', 'C13', 'C14' ) )
    C = np.array( [ [ c11, c12, c13, c14, 0, 0 ],
                    [ c12, c11, c13, -c14, 0, 0 ],
                    [ c13, c13, c33, 0, 0, 0 ],
                    [ c14, -c14, 0, c44, 0, 0 ],
                    [ 0, 0, 0, 0, c44, c14 ],
                    [ 0, 0, 0, 0, c14, ( c11 - c12 ) / 2 ] ] )
    return 1e9 / np.linalg.inv( C )[:3, :3].sum()

def cp_cv_fraction():
    # (Cp - Cv)/Cp at room temperature (Hemingway et al. 1977) and at 600 K
    # (Robie and Hemingway 1995) with the expansion() coefficients and the
    # Reuss bulk modulus, in the cell of the proposed file.
    b1, _, b2 = expansion()
    T, cp, _ = hemingway()
    T5, cp5, _ = robie1995()
    tr = room()
    f = out( fn )
    return ( 5 * compare.cp_minus_cv( f, [ tr ], b1, bulk_reuss() )[0]
             / cp[ list( T ).index( tr ) ],
             5 * compare.cp_minus_cv( f, [ 600.0 ], b2, bulk_reuss() )[0]
             / cp5[ list( T5 ).index( 600.0 ) ] )

def f_point( key ):
    # Lowest phonon energy (meV) at F, the end of Gamma-D (rhombohedral
    # (1/2,0,1/2), equivalent to the hexagonal (1/2,0,2) of Stekiel et al.
    # 2019).
    b = phonopy( key )['bands']['Gamma-D']
    return THZ * min( f[-1] for f in b['branches'] )

# Lowest phonon energy at F measured by inelastic X-ray scattering at
# ambient conditions (Stekiel et al. 2019, p. 5 of the article) and that of
# their own calculation (CASTEP, Wu-Cohen GGA, same page), meV.
stekiel_f = 22.4
stekiel_f_dft = 21.1

def rises( f ):
    # msd rise (Aa^2) from 297 to 773 K per element of a data file, and that
    # of the Ueq of Markgraf and Reeder 1985.
    if f is None:
        u = { t : ueq( g ) for _, g, t in xray }
        return { el : u[773.15][el] - u[297.15][el] for el in elements }
    m = [ review.msd_at( f, t ) for t in ( 297.15, 773.15 ) ]
    return { el : m[1][el] - m[0][el] for el in elements }

def rise_expected( f ):
    # Per element: the msd rise from 297 to 773 K of a data file scaled by
    # the mean softening implied by the measured entropy (softening_file s,
    # msd times (1 + s)^-2 at both temperatures, s from Hemingway et al. 1977
    # at 297 K and Robie and Hemingway 1995 at 773 K, interpolated), as a
    # ratio to the harmonic rise, and the measured rise over the harmonic
    # one with its error (from the Ueq errors of markgraf_uij).
    T, _, S = hemingway()
    T5, _, S5 = robie1995()
    s0 = compare.softening_file( f, [ 297.15 ], [ np.interp(
        297.15, T, S ) / 5 ] )[0]
    s1 = compare.softening_file( f, [ 773.15 ], [ np.interp(
        773.15, T5, S5 ) / 5 ] )[0]
    m0, m1 = ( review.msd_at( f, t ) for t in ( 297.15, 773.15 ) )
    r0 = rises( None )
    me = markgraf_uij()[2]
    out = {}
    for el in elements:
        h = m1[el] - m0[el]
        out[el] = ( ( m1[el] / ( 1 + s1 )**2 - m0[el] / ( 1 + s0 )**2 ) / h,
                    r0[el] / h, float( np.hypot( me[297.15][el],
                                                 me[773.15][el] ) ) / h )
    return out

def theta0( f ):
    # Debye temperature (K) at 0 K of the VDOS of a data file (E^2 below
    # its grid), from Cv/T^3 at 1 K.
    return float( compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] ) )

def cp_cv( f, T ):
    # Cp - Cv = T V beta^2 K (J/(K mol MgCO3)) at temperatures T, with the
    # Reuss bulk modulus, and beta that of Markgraf and Reeder 1985 from 24
    # to 200 C at 298.15 K, proportional to the Cv of f (a constant
    # Grueneisen parameter) at other temperatures.
    T = np.asarray( T, dtype = float )
    b = expansion()[0] * compare.cv_file( f, T ) / compare.cv_file(
        f, [ 298.15 ] )[0]
    return 5 * compare.cp_minus_cv( f, T, b, bulk_reuss() )

def tplot():
    # The temperature (to 10 K) where Cp - Cv reaches the largest difference
    # between the Cv of the candidates of the validation page (the data file
    # and the two extra data files), for the end of the heat capacity plot.
    T = np.arange( 100.0, 381.0, 5.0 )
    cv = [ 5 * compare.cv_file( f, T ) for _, f in files()[1:] ]
    d = np.max( [ abs( a - b ) for i, a in enumerate( cv )
                  for b in cv[i + 1:] ], axis = 0 )
    x = d - cp_cv( out( fn ), T )
    i = int( np.argmax( x < 0 ) )
    return round( T[i - 1] + ( T[i] - T[i - 1] ) * x[i - 1]
                  / ( x[i - 1] - x[i] ), -1 )

def nac_methods():
    # The three lowest branches along Gamma-A and Gamma-D at xi = 0.02 and
    # 0.05 of the force constants of the Materials Project with the
    # non-analytic term by the method of Gonze (the phonopy default, used
    # for the data files) and by that of Wang et al., relative to those
    # without the term: {(direction, xi): (Gonze, Wang)}, arrays of 3.
    # At xi = 1e-4 (key 'Gamma'): the largest difference (THz) of all
    # modes between the two methods, and between Gonze and no term, along
    # the three directions.
    phs = [ phonons.load( 'mp', nac ) for nac in ( True, True, False ) ]
    phs[1].nac_params = dict( phs[1].nac_params, method = 'wang' )
    out = {}
    d = []
    for name in directions:
        f = []
        for ph in phs:
            ph.run_qpoints( [ 1e-4 * np.asarray( directions[name], float ) ] )
            f.append( np.sort( ph.qpoints.frequencies[0] ) )
        d.append( ( np.abs( f[0] - f[1] ).max(), np.abs( f[0] - f[2] ).max() ) )
    out['Gamma'] = np.max( d, axis = 0 )
    for name in ( 'Gamma-A', 'Gamma-D' ):
        for xi in ( 0.02, 0.05 ):
            f = []
            for ph in phs:
                ph.run_qpoints( [ xi * np.asarray( directions[name], float ) ] )
                f.append( np.sort( ph.qpoints.frequencies[0] )[:3] )
            out[name, xi] = ( f[0] / f[2] - 1, f[1] / f[2] - 1 )
    return out

def cel_tuple():
    return tuple( cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                     'gamma' ) )

def aniso( cel, u ):
    A = review._lattice( dict( zip( ( 'a', 'b', 'c', 'alpha', 'beta',
                                      'gamma' ), cel, strict = True ) ) )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return matutils.anisotropy( np.linalg.eigvalsh( A @ N @ U @ N @ A.T ) )

def debye_elastic( T ):
    # Debye heat capacity (J/(K mol MgCO3)) at temperatures T with the mean
    # inverse cube of the sound velocities of the elastic constants over
    # all directions (Fibonacci sphere of 2000 directions), and the Debye
    # temperature.
    e = elastic()
    c = np.array( [ e[k][0] for k in ( 'C11', 'C33', 'C44', 'C12', 'C13',
                                       'C14' ) ] ) * [ 1, 1, 1, 1, 1, c14_sign ]
    rho = 1e3 * e['density'][0]
    n = 2000
    z = 1 - ( 2 * np.arange( n ) + 1 ) / n
    ph = np.pi * ( 3 - np.sqrt( 5 ) ) * np.arange( n )
    r = np.sqrt( 1 - z * z )
    v = compare.christoffel( elastic_matrix( c ), rho, np.c_[
        r * np.cos( ph ), r * np.sin( ph ), z ] )
    V = np.linalg.det( review._lattice( cell ) ) * 1e-30
    th = compare.debye_from_sound( v, 30 / V )
    T = np.asarray( T, dtype = float )
    return 12 * np.pi**4 / 5 * 5 * compare.R * ( T / th )**3, th

def pct( x, digits = 1 ):
    return f'{round( 100 * x, digits ) + 0.0:+.{digits}f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    r.update( { 'doi' : doi } if doi else { 'url' : url } )
    return r

REF = {
    'hemingway' : ref( [ 'B.S.Hemingway', 'R.A.Robie', 'J.R.Fisher',
                         'W.H.Wilson' ], 'Heat capacities of gibbsite,'
                       ' Al(OH)3, between 13 and 480 K and magnesite, MgCO3,'
                       ' between 13 and 380 K and their standard entropies at'
                       ' 298.15 K, and the heat capacities of Calorimetry'
                       ' Conference benzoic acid between 12 and 316 K',
                       'Journal of Research of the U.S. Geological Survey 5'
                       ' (1977) 797-806', 1977, url = 'https://pubs.usgs.gov/'
                       'journal/1977/vol5issue6/report.pdf' ),
    'robie1994' : ref( [ 'R.A.Robie', 'B.S.Hemingway' ], 'Heat capacities'
                       ' of synthetic grossular (Ca3Al2Si3O12), macro-crystals'
                       ' of magnesite ((Mg0.991Fe0.005Ca0.003Mn0.001)CO3),'
                       ' high-temperature superconductors YBa2Cu3O6+x and'
                       ' BiCaSrCu2O6+x, and type 321 stainless steel',
                       'U.S. Geological Survey Open-File Report 94-223'
                       ' (1994)', 1994, doi = '10.3133/ofr94223' ),
    'robie1995' : ref( [ 'R.A.Robie', 'B.S.Hemingway' ], 'Thermodynamic'
                       ' properties of minerals and related substances at'
                       ' 298.15 K and 1 bar (10^5 pascals) pressure and at'
                       ' higher temperatures', 'U.S. Geological Survey'
                       ' Bulletin 2131 (1995)', 1995, doi = '10.3133/b2131' ),
    'maslen' : ref( [ 'E.N.Maslen', 'V.A.Streltsov', 'N.R.Streltsova',
                      'N.Ishizawa' ], 'Electron density and optical'
                    ' anisotropy in rhombohedral carbonates. III.'
                    ' Synchrotron X-ray studies of CaCO3, MgCO3 and MnCO3',
                    'Acta Crystallographica B51 (1995) 929-939', 1995,
                    doi = '10.1107/S0108768195006434' ),
    'markgraf' : ref( [ 'S.A.Markgraf', 'R.J.Reeder' ], 'High-temperature'
                      ' structure refinements of calcite and magnesite',
                      'American Mineralogist 70 (1985) 590-600', 1985,
                      url = 'http://www.minsocam.org/ammin/AM70/'
                      'AM70_590.pdf' ),
    'sanchezvalle' : ref( [ 'C.Sanchez-Valle', 'S.Ghosh', 'A.D.Rosa' ],
                          'Sound velocities of ferromagnesian carbonates and'
                          ' the seismic detection of carbonates in eclogites'
                          ' and the mantle', 'Geophysical Research Letters'
                          ' 38 (2011) L24315', 2011,
                          doi = '10.1029/2011GL049981' ),
    'mp' : ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                doi = '10.1063/1.4812323' ),
    'togo' : ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                  ' phonopy and phono3py', 'Journal of the Physical Society'
                  ' of Japan 92 (2023) 012001', 2023,
                  doi = '10.7566/JPSJ.92.012001' ) }

def export_thermo():
    T, cp, S = hemingway()
    base = ( ' of synthetic magnesite per mol of MgCO3, from Table 6 of the'
             ' publication (smoothed values of their adiabatic calorimetry'
             ' from 13 to 380 K, shown from 15 K).' )
    compare.export_literature(
        'hemingway1977_mgco3', REF['hemingway'], 'Heat capacity Cp' + base,
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    compare.export_literature(
        'hemingway1977_mgco3_entropy', REF['hemingway'], 'Entropy' + base,
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    T4, cp4, _ = robie1994()
    compare.export_literature(
        'robie1994_mgco3', REF['robie1994'], 'Heat capacity Cp of natural'
        ' magnesite crystals from Brazil ((Mg0.991Fe0.005Ca0.003Mn0.001)CO3),'
        ' corrected to MgCO3, per mol of MgCO3, from Table 5 of the'
        ' publication (smoothed values of their adiabatic calorimetry).',
        'heat_capacity', [ { 'temperatures_K' : T4,
                             'cp_J_per_K_mol' : cp4 } ] )
    T5, _, S5 = robie1995()
    compare.export_literature(
        'robie1995_mgco3_entropy', REF['robie1995'], 'Entropy of magnesite'
        ' per mol of MgCO3, from 298.15 to 1000 K, from the table of'
        ' magnesite on p. 271 of the publication (above about 680 K'
        ' magnesite decomposes into MgO and CO2 under 1 bar of CO2). An'
        ' evaluation of calorimetric data, so shown as calculated.',
        'entropy', [ { 'temperatures_K' : T5, 's_J_per_K_mol' : S5 } ],
        calculated = True )

def export_displacements():
    _, ue, me = markgraf_uij()
    for key, src, sel in ( ( 'maslen1995', 'maslen', ( 0, ) ),
                           ( 'markgraf1985', 'markgraf', ( 1, 2, 3, 4, 5 ) ) ):
        rows = [ xray[i] for i in sel ]
        T = [ t for _, _, t in rows ]
        if src == 'maslen':
            how = ( 'from the refinement of synchrotron X-ray diffraction'
                    ' (0.7 Aa) on a single crystal at 295 K (no significant'
                    ' extinction), as given in COD entry 9007692' )
        else:
            how = ( 'from the refinements of X-ray diffraction (Mo Kalpha) on'
                    ' a natural single crystal at 24, 200, 300, 400 and 500'
                    ' C, without correction for extinction or absorption,'
                    ' as given in COD entries 9000971 to 9000975, which'
                    ' agree with the beta_ij of Table 4 of the publication'
                    ' converted with the cells of Table 1 within 0.00001'
                    ' Aa^2. Errors from those of the beta_ij of Table 4,'
                    ' taken as independent (the error printed for beta11'
                    ' of C at 500 C, 0.00006, is probably 0.0006)' )
        for el in elements:
            ser = { 'temperatures_K' : T, 'msd_AA2' : [
                round( ueq( f )[el], 5 ) for _, f, _ in rows ] }
            if src == 'markgraf':
                ser['msd_err_AA2'] = [ round( me[t][el], 5 ) for t in T ]
            compare.export_literature(
                f'{key}_mgco3_{el.lower()}', REF[src], 'Mean squared'
                f' displacement (Ueq, the trace of the uij in cartesian axes'
                f' over 3) of {el} in magnesite, ' + how + '.', 'msd',
                [ ser ] )
        for el, comps, rel in (
                ( 'Mg', ( 'U11', 'U33' ), 'U22 = U11, U12 = U11/2 and U13 ='
                  ' U23 = 0 for Mg at 0,0,0' ),
                ( 'O', ( 'U11', 'U22', 'U33', 'U13' ), 'U12 = U22/2 and U23'
                  ' = 2 U13 for O at x,0,1/4' ) ):
            series = []
            for comp in comps:
                i = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ).index( comp )
                series.append( {
                    'site' : el, 'component' : comp, 'temperatures_K' : T,
                    'uij_AA2' : [ cif_uij( f )[2][el][i]
                                  for _, f, _ in rows ] } )
                if src == 'markgraf':
                    series[-1]['uij_err_AA2'] = [
                        round( float( ue[t][el][i] ), 5 ) for t in T ]
            compare.export_literature(
                f'{key}_mgco3_uij_{el.lower()}', REF[src], 'Anisotropic'
                f' displacements of {el} in magnesite, ' + how + '. Only the'
                f' independent components: {rel}.', 'uij', series )

def direction_vectors():
    return { n : [ round( float( x ) ) for x in direction_hex( n ) ]
             for n in directions }

def export_dispersion():
    sv = sound_velocities()
    series = []
    for name, x in sv.items():
        lab = iter( ( 'TA1', 'TA2' ) )
        for i, ( lt, v, e ) in enumerate( x ):
            if name == 'Gamma-Z' and i == 1:
                continue
            br = 'LA' if lt == 'LA' else ( 'TA' if name == 'Gamma-Z'
                                           else next( lab ) )
            series.append( { 'temperature_K' : 298.0, 'direction' : name,
                             'branch' : br, 'velocity_m_per_s' : round( v ),
                             'velocity_err_m_per_s' : round( e ),
                             'method' : 'elastic constants' } )
    vecs = direction_vectors()
    e = elastic()
    compare.export_literature(
        'sanchezvalle2011_mgco3_sound', REF['sanchezvalle'], 'Sound'
        ' velocities (phase velocities) of magnesite at room temperature'
        ' from the elastic constants of Table 1 of the publication'
        ' (Brillouin spectroscopy on single crystals from Brumado, Brazil,'
        ' column Sid0) and their density'
        f' {e["density"][0]:g} g/cm^3, along the reciprocal vectors of the'
        ' rhombohedral cell: Gamma-Z [xi,xi,xi], Gamma-A [0,xi,0] and'
        ' Gamma-D [xi,0,xi], which are ' + ', '.join(
            f'{n} {v}' for n, v in vecs.items() ) + ' in reciprocal units'
        ' of the hexagonal cell. C14 is printed as +19.8 GPa for the'
        ' obverse setting, in axes described differently in the text and in'
        ' the caption of Figure 2. It is taken as -19.8 GPa in axes with x'
        ' along the a axis and z along the c axis of the hexagonal cell with'
        ' Mg at 0,0,0, C at 0,0,1/4 and O at x,0,1/4 (x = 0.277), the sign'
        ' all phonon calculations shown with these data give: their slowest'
        ' transverse wave is slower along Gamma-A than along Gamma-D, as'
        ' with C14 < 0 in these axes (with C14 > 0 it is the reverse). LA'
        ' is the (quasi-)longitudinal wave, TA1 and TA2 the slower and faster'
        ' transverse waves (along Gamma-Z the two transverse waves have the'
        ' same velocity). Errors from the uncertainties of the elastic'
        ' constants, taken as independent.',
        'sound_velocity', series )
    along = ( ', along the reciprocal vectors of the rhombohedral cell'
              ' (Gamma-Z [xi,xi,xi], Gamma-A [0,xi,0], Gamma-D [xi,0,xi]), xi'
              ' in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction.' )
    def bands_series( key ):
        return [ { 'direction' : n, 'xi' : d['xi'], 'frequency_THz' : [
            round( y, 3 ) + 0.0 for y in br ] }
                 for n, d in phonopy( key )['bands'].items()
                 for br in d['branches'] ]
    for ident, key, rf, terms_at, text in (
            ( 'materialsproject_mp5348_mgco3', 'mp', 'mp', fetch_mp_terms,
              'Phonon branches of magnesite calculated with phonopy from the'
              ' force constants of the Materials Project (pheasy, 3x3x3'
              ' supercell of the rhombohedral cell) with the non-analytic'
              ' term from the Born charges and dielectric constant of the'
              f' same calculation, entry mp-5348, {mp_url}, the same'
              f' calculation as the phonon spectra of {fn}' ),
            ( 'togo_phonondb_mp5348_mgco3', 'phonondb', 'togo', phonondb_url,
              'Phonon branches of magnesite calculated with phonopy from the'
              ' force constants of phonondb (A. Togo, PBEsol, 2x2x1 supercell'
              ' of the hexagonal cell) with the non-analytic term from its'
              f' Born charges, entry mp-5348, {phonondb_url}, the same'
              f' calculation as the phonon spectra of {fn_phonondb}' ),
            ( 'materialsproject_mp5348_mgco3_nolo', 'mp_nonac', 'mp',
              fetch_mp_terms, 'Phonon branches of magnesite calculated with'
              ' phonopy from the force constants of the Materials Project'
              ' (pheasy, 3x3x3 supercell of the rhombohedral cell) without'
              f' the non-analytic term, entry mp-5348, {mp_url}, the same'
              f' calculation as the phonon spectra of {fn_other}' ) ):
        compare.export_literature( ident, REF[rf], text + along,
                                   'dispersion', bands_series( key ),
                                   terms = 'CC-BY-4.0', stated_at = terms_at,
                                   calculated = True )

fetch_mp_terms = 'https://next-gen.materialsproject.org/about/terms'

def numbers():
    # Numbers of the texts of the validation page, per candidate key.
    keys = { proposed : out( fn ), 'phonondb' : out( fn_phonondb ),
             other : out( fn_other ) }
    T, cp, S = hemingway()
    T4, cp4, _ = robie1994()
    T5, _, S5 = robie1995()
    ts, ss = np.concatenate( ( T5, T ) ), np.concatenate( ( S5, S ) )
    vel = velocity_table()
    b1, _, b2 = expansion()
    K = bulk_reuss()
    tr = room()
    cpr = cp[ list( T ).index( tr ) ]
    cp6 = robie1995()[1][ list( T5 ).index( 600.0 ) ]
    n = {}
    for k, f in keys.items():
        # Cv/(Cp - (Cp - Cv)) - 1 at room temperature (Hemingway et al.) and
        # at 600 K (Robie and Hemingway 1995), per mol of MgCO3.
        dcv = {}
        for t, c, b in ( ( tr, cpr, b1 ), ( 600.0, cp6, b2 ) ):
            dcv[t] = ( 5 * compare.cv_file( f, [ t ] )[0]
                       / ( c - 5 * compare.cp_minus_cv( f, [ t ], b, K )[0] )
                       - 1 )
        d = { 'cv' : { t : compare.cv_file( f, [ t ] )[0] * 5 / c - 1
                       for t, c in zip( T, cp, strict = True ) },
              'cv4' : { t : compare.cv_file( f, [ t ] )[0] * 5 / c - 1
                        for t, c in zip( T4, cp4, strict = True ) },
              's' : dict( zip( ts, compare.softening_file( f, ts, ss / 5 ),
                               strict = True ) ),
              's298' : 5 * compare.entropy_file( f, [ room() ] )[0],
              'msd' : { t : review.msd_at( f, t ) for _, _, t in xray },
              'vel' : vel[k], 'dcv' : dcv,
              'cv600' : 5 * compare.cv_file( f, [ 600.0 ] )[0] / cp6 - 1,
              'rise' : rises( f ), 'theta0' : theta0( f ),
              'rise_exp' : rise_expected( f ) }
        n[k] = d
    return n

def validation():
    n = numbers()
    T, cp, S = hemingway()
    P, D, A = n[proposed], n['phonondb'], n[other]
    um = ueq( 'cod_9007692.cif' )
    uk = { t : ueq( f ) for _, f, t in xray }
    rel = lambda d, t, el: d['msd'][t][el] / uk[t][el] - 1 # noqa: E731
    def msd_text( d ):
        return ', '.join( f'{pct( rel( d, 295.0, el ), 0 )} ({el})'
                          for el in elements )
    cd, th = debye_elastic( [ 20.0 ] )
    b1, _, b2 = expansion()
    cpcv = cp_cv_fraction()
    i20 = list( T ).index( 20.0 )
    tr = room()
    s298 = float( S[ list( T ).index( tr ) ] )
    t4 = ( 25.0, 30.0, 40.0, 50.0, 100.0 )
    cvs = lambda d, k: ', '.join( pct( d[k][t] ) for t in t4 ) # noqa: E731
    def rise_text( d ):
        return ( 'Measured rise of the Ueq of Markgraf and Reeder 1985 from'
                 ' 297 to 773 K over the harmonic rise of the msd: '
                 + ', '.join( f'{d["rise_exp"][el][1]:.2f}'
                              f'({round( 100 * d["rise_exp"][el][2] ):.0f})'
                              for el in elements )
                 + ' (Mg, C, O), against about '
                 + '-'.join( sorted( { f'{d["rise_exp"][el][0]:.2f}'
                                       for el in elements } ) )
                 + ' expected from the softening implied by the measured'
                 ' entropy.' )
    dfile = lambda d, lbl: ( # noqa: E731
        f'{lbl} Cv/Cp-1 at 25, 30, 40, 50 and 100 K against Hemingway et al.'
        f' 1977: {cvs( d, "cv" )}, against Robie and Hemingway 1994:'
        f' {cvs( d, "cv4" )}. Debye temperature at 0 K {d["theta0"]:.0f} K'
        f' ({th:.0f} K from the elastic constants). The entropy at'
        f' {room():g} K implies phonon energies {pct( d["s"][room()] )} from'
        ' its'
        ' own (positive where the measured entropy is lower). Mean squared'
        ' displacements at 295 K against the Ueq of Maslen et al. 1995:'
        f' {msd_text( d )}. Sound velocities of the elastic constants of'
        f' Sanchez-Valle et al. 2011: rms deviation {rms( d["vel"] )}. '
        + rise_text( d ) )
    reason_db = (
        'VDOS from the phonon calculation of phonondb (PBEsol, mp-5348,'
        ' with the non-analytic term from Born charges), for comparison.'
        + dfile( D, '' ) )
    reason_o = (
        'VDOS from the same force constants of the Materials Project as'
        f' {fn}, without the non-analytic term (no LO-TO splitting), with'
        f' the same structure: the other candidate for {fn}, the choice'
        ' between them has not been made.' + dfile( A, '' ) + f' For {fn}:'
        + dfile( P, '' ) )
    cpfile = lambda d, lbl: ( # noqa: E731
        f'{lbl} {cvs( d, "cv" )} against Hemingway et al. and'
        f' {cvs( d, "cv4" )} against Robie and Hemingway, Debye temperature'
        f' at 0 K {d["theta0"]:.0f} K' )
    cp_comment = (
        'Adiabatic calorimetry of synthetic magnesite by Hemingway et al.'
        ' 1977 from 13 to 380 K, and on request of natural crystals by'
        ' Robie and Hemingway 1994, whose Cp is ' + ', '.join(
            pct( cp4_over( t ) ) for t in t4[:4] ) + ' from that of the'
        ' synthetic sample at 25, 30, 40 and 50 K and within 1% from 70 K'
        ' on. Harmonic Cv/Cp-1 at 25, 30, 40, 50 and 100 K: '
        + cpfile( P, f'{fn} (with the non-analytic term)' ) + ', '
        + cpfile( A, f'{fn_other} (without it)' ) + ', '
        + cpfile( D, f'{fn_phonondb}' ) + ', against'
        f' {th:.0f} K from the elastic constants of Sanchez-Valle et al.'
        ' 2011. A harmonic Cv can not exceed Cp. Below 20 K the measured Cp'
        ' falls below the Debye heat capacity of the elastic constants'
        f' ({cd[0]:.3f} against {cp[i20]:.3f} J/(K mol MgCO3) at 20 K).'
        ' Cp - Cv = T V beta^2 K, with the volume expansion of the cells of'
        f' Markgraf and Reeder 1985 ({b1 * 1e5:.2f}e-5/K from 24 to 200 C,'
        f' {b2 * 1e5:.2f}e-5/K from 200 to 400 C) and the Reuss bulk modulus'
        f' of the elastic constants ({bulk_reuss() / 1e9:.0f} GPa), is'
        f' {pct( cpcv[0] )} of Cp at {tr:g} K and {pct( cpcv[1] )} at 600'
        ' K. With beta proportional to Cv it exceeds the largest difference'
        ' between the Cv of the three data files above about'
        f' {tplot():g} K, where the plot ends. Without it the Cv of {fn} and'
        f' of {fn_other} are {pct( P["dcv"][tr] )} and'
        f' {pct( A["dcv"][tr] )} from the measured Cv at {tr:g} K, and'
        f' {pct( P["dcv"][600.0] )} and {pct( A["dcv"][600.0] )} at 600 K'
        ' (Robie and Hemingway 1995).' )
    s_comment = (
        f'Hemingway et al. 1977 up to 380 K, with S({tr:g} K) ='
        f' {s298:.2f} J/(K mol MgCO3), and the evaluation of Robie and'
        ' Hemingway 1995 from 298.15 to 1000 K (magnesite decomposes into'
        ' MgO and CO2 under 1 bar of CO2 above about'
        f' {round( decomposition(), -1 ):.0f} K). The harmonic entropy of'
        f' {fn} at {tr:g} K is {P["s298"]:.2f} J/(K mol MgCO3). The'
        ' measured entropy implies phonon energies'
        f' {pct( P["s"][298.15] )}, {pct( P["s"][600.0] )} and'
        f' {pct( P["s"][1000.0] )} from those of {fn} at 298.15, 600 and'
        ' 1000 K, positive where the measured entropy is lower, as the'
        ' phonons soften with thermal expansion.' )
    r0 = rises( None )
    def msd_comment( el ):
        return (
            f'Ueq of {el} from X-ray diffraction on single crystals:'
            f' {um[el]:.5f} Aa^2 at 295 K (Maslen et al. 1995, synchrotron),'
            f' {uk[297.15][el]:.5f} Aa^2 at 297 K and {uk[773.15][el]:.5f}'
            ' Aa^2 at 773 K (Markgraf and Reeder 1985, without correction'
            f' for extinction). {fn} gives {pct( rel( P, 295.0, el ), 0 )},'
            f' {pct( rel( P, 297.15, el ), 0 )} and'
            f' {pct( rel( P, 773.15, el ), 0 )} from these. From 297 to 773'
            f' K the measured Ueq rises by {r0[el]:.5f} Aa^2, the msd of'
            f' {fn} by {P["rise"][el]:.5f} Aa^2 (phonondb'
            f' {D["rise"][el]:.5f}, without the non-analytic term'
            f' {A["rise"][el]:.5f}). The rise does not depend on static'
            ' offsets such as extinction, while thermal expansion makes the'
            ' measured rise larger than a harmonic one: with the softening'
            ' implied by the measured entropy, by a factor of about'
            f' {P["rise_exp"][el][0]:.2f} for {fn} and'
            f' {A["rise_exp"][el][0]:.2f} without the non-analytic term. The'
            ' measured rise is'
            f' {P["rise_exp"][el][1]:.2f}({P["rise_exp"][el][2]:.2f}) and'
            f' {A["rise_exp"][el][1]:.2f}({A["rise_exp"][el][2]:.2f}) times'
            ' these harmonic rises.' )
    lo = [ rel( d, 295.0, 'C' ) for d in n.values() ]
    c_note = ( ' The two refinements agree for C, while the three phonon'
               f' calculations shown give {pct( max( lo ), 0 )} to'
               f' {pct( min( lo ), 0 )} from the value of Maslen et al.' )
    mg_note = ( ' The two refinements at room temperature differ by'
                f' {pct( um["Mg"] / uk[297.15]["Mg"] - 1, 0 )} for Mg.' )
    u = cif_uij( 'cod_9000971.cif' )[2]
    def uij_comment( el ):
        comps = ( 0, 2 ) if el == 'Mg' else ( 0, 1, 2 )
        return (
            f'Independent components of the uij of {el}: Maslen et al. 1995'
            ' (295 K), and Markgraf and Reeder 1985 from 297 to 773 K. The'
            ' curves have the shape of the refinement of Maslen et al.,'
            ' scaled to the mean squared displacement of the phonon spectrum'
            f' of {el}. At room temperature the diagonal components of'
            ' Markgraf and Reeder are ' + listing(
                [ pct( u[el][i] / uij[el][i] - 1, 0 ) for i in comps ] )
            + ' from those of Maslen et al. (' + listing(
                [ ( 'U11', 'U22', 'U33' )[i] for i in comps ] ) + ').'
            + ( ' The phonon calculations give the same shape, with U33/U11'
                f' {u33_u11( phonopy( proposed )["sites"]["O"]["uij"] ):.2f}'
                f' ({fn}) against {u33_u11( uij["O"] ):.2f} measured.'
                if el == 'O' else '' ) )
    disp_comment = (
        'Sound velocities from the elastic constants of Sanchez-Valle et'
        ' al. 2011 (Brillouin spectroscopy at room temperature), against the'
        f' branches of the calculations behind the phonon spectra of {fn}'
        f' (Materials Project, with the non-analytic term), of {fn_phonondb}'
        f' (phonondb) and of {fn_other} (Materials Project, without it).'
        ' xi is along the reciprocal vectors of the rhombohedral cell. The'
        ' velocities of the acoustic branches near the zone centre differ'
        ' from the measured ones by ' + vrange( P['vel'] ) + f' for {fn},'
        ' ' + vrange( D['vel'] ) + ' for phonondb and ' + vrange( A['vel'] )
        + ' without the non-analytic term. The transverse waves along'
        f' Gamma-A and Gamma-D are the slowest in {fn}. The only measured'
        ' phonon dispersion of magnesite, by inelastic X-ray scattering'
        ' (Stekiel et al. 2019), is given in a figure only, with the lowest'
        f' energy at F (the end of Gamma-D) stated as {stekiel_f} meV. The'
        f' lowest energy there is {f_point( proposed ):.1f} meV for {fn}'
        f' ({pct( f_point( proposed ) / stekiel_f - 1 )}),'
        f' {f_point( "phonondb" ):.1f} meV for phonondb'
        f' ({pct( f_point( "phonondb" ) / stekiel_f - 1 )}) and'
        f' {f_point( other ):.1f} meV without the non-analytic term'
        f' ({pct( f_point( other ) / stekiel_f - 1 )}).' )
    uij_reason = ( 'A curve and a series of each data set shown for each'
                   ' of the four independent components of the uij of O.' )
    vecs = direction_vectors()
    dv = ', '.join( f'"{k}" = [{", ".join( str( x ) for x in v )}]'
                    for k, v in vecs.items() )
    second = max( d['max_second_difference'] for k in ( proposed,
                  'phonondb', other ) for d in phonopy( k )['bands'].values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {second:.2f} THz, and the curves were checked by eye.' )
    return f"""\
# Validation of {fn}
# against the heat capacity and entropy of magnesite, the displacements
# from X-ray diffraction and the sound velocities of the elastic constants.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason_db )}
extra = true

[[datafile]]
file = "{fn_other}"
label = "Materials Project, no LO-TO term"
reason = {q( reason_o )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {tplot():g}

[[plot.data]]
literature = "hemingway1977_mgco3"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "robie1994_mgco3"
divide_by = 5
gamma = [0, 0]
note = "natural crystals"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "hemingway1977_mgco3_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_mgco3_entropy"
divide_by = 5
gamma = [0, 0]
""" + ''.join( f"""
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) + ( c_note if el == 'C' else mg_note
                                    if el == 'Mg' else '' ) )}
xmin = 5
xmax = 800

[[plot.data]]
literature = "maslen1995_mgco3_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "markgraf1985_mgco3_{el.lower()}"
element = "{el}"
note = "no extinction correction"
""" for el in elements ) + """
""" + ''.join( f"""[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = 800
""" + ( f"""max_shown = 12
max_shown_reason = {q( uij_reason )}
""" if el == 'O' else '' ) + f"""
[[plot.data]]
literature = "maslen1995_mgco3_uij_{el.lower()}"

[[plot.data]]
literature = "markgraf1985_mgco3_uij_{el.lower()}"
note = "no extinction correction"

""" for el in ( 'Mg', 'O' ) ) + f"""[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of magnesite was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-Z", "Gamma-A", "Gamma-D"]
direction_vectors = {{ {dv} }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "sanchezvalle2011_mgco3_sound"

[[plot.data]]
literature = "materialsproject_mp5348_mgco3"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp5348_mgco3"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"
extra = true

[[plot.data]]
literature = "materialsproject_mp5348_mgco3_nolo"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_other}"
extra = true
"""

def listing( xs ):
    return ', '.join( xs[:-1] ) + ' and ' + xs[-1]

def room():
    # 298.15 K if Hemingway et al. give it, else 300 K.
    return 298.15 if 298.15 in list( hemingway()[0] ) else 300.0

def rms( v ):
    return f'{100 * np.sqrt( np.mean( np.square( v ) ) ):.0f}%'

def u33_u11( u ):
    return u[2] / u[0]

def vrange( v ):
    return f'{pct( min( v ), 0 )} to {pct( max( v ), 0 )}'

def cp4_over( t ):
    T4, cp4, _ = robie1994()
    T3, cp3, _ = hemingway()
    return cp4[ list( T4 ).index( t ) ] / cp3[ list( T3 ).index( t ) ] - 1

def datalib():
    export_thermo()
    export_displacements()
    export_dispersion()
    for f in ( fn_phonondb, fn_other ):
        compare.export_datafile( f )
    compare.export_validation( fn, validation() )

def main():
    plot_structures()
    plot_vdos()
    plot_msd()
    plot_thermo()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
