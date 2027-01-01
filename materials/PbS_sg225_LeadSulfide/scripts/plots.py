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



# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the file, of the shell model fitted to the measured phonon
# frequencies, of phonondb and of the Materials Project), msd against the
# measured Debye-Waller factors, heat capacity and entropy against NIST-JANAF
# and against the calorimetry of Eastman and Rodebush 1918, the Debye
# temperatures down to 2 K, phonon dispersion against the frequencies
# measured by Elcombe 1967, total cross sections, and the cross sections of
# the free elements against EXFOR. Also the files for ncrystal-datalib:
# validation plots, the data they show, and the alternative data files.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
import shellmodel as sm
from phonons import cubic_axes, reduced
from produce import cell_phonondb, fn, fn_mp, fn_phonondb, phonondb_url
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons, plots, review

janaf_table = 'Pb-008'
elements = ( 'Pb', 'S' )
B2MSD = 1 / ( 8 * np.pi**2 )
CAL = 1 / 0.2391 # J per calorie of Eastman and Rodebush (p. 495)
TROOM = 293.0 # room temperature of the Debye-Waller factors

def table( name ):
    # Rows (dicts of text) of a csv file in input/, comments left out.
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def noda( source = '1987' ):
    # Noda et al. 1987, Table 1: T (K), {element: (B, err)} (Aa^2) per row,
    # of this work (1987) or the row of Noda et al. 1983.
    return [ ( float( r['T_K'] ), { e : ( float( r[f'B_{e}'] ),
                                          float( r[f'err_{e}'] ) )
                                    for e in elements } )
             for r in table( 'noda1987_table1_pbs.csv' )
             if r['source'] == source ]

# B (Aa^2) of the neutron powder diffraction at room temperature in the text
# of Noda et al. 1987 (p. 1444).
NEUTRON = { 'Pb' : ( 1.1, 0.1 ), 'S' : ( 1.0, 0.3 ) }

def butt1993():
    r = table( 'butt1993_table1_pbs.csv' )[0]
    return { 'Pb' : ( float( r['B_plus'] ), float( r['err_plus'] ) ),
             'S' : ( float( r['B_minus'] ), float( r['err_minus'] ) ) }

def eastman():
    # Eastman and Rodebush 1918, Table VI: T (K), Cp (J/(K mol PbS)).
    rows = table( 'eastman1918_table6.csv' )
    return ( np.array( [ float( r['T_K'] ) for r in rows ] ),
             CAL * np.array( [ float( r['Cp_cal_per_K_mol'] )
                               for r in rows ] ) )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def output( name ):
    return matutils.subdir( 'output' ) / name

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ), stdlib() ),
             ( compare.proposed( 'shell model fitted to the frequencies'
                                 ' at 296 K' ), output( fn ) ),
             ( compare.candidate( 'phonondb mp-21276 (PBEsol, with NAC)' ),
               output( fn_phonondb ) ),
             ( compare.candidate( 'Materials Project mp-21276 (pheasy)' ),
               output( fn_mp ) ) )

SHORT = ( 'file', 'shell', 'phonondb', 'mp' )

def short( lbl ):
    return SHORT[ [ x for x, _ in vdos_files() ].index( lbl ) ]

def files():
    # {short label: path}
    return { short( lbl ) : f for lbl, f in vdos_files() }

def plot_structures():
    inp = matutils.subdir( 'input' )
    cod = [ ( '9008694', 'Wyckoff 1963, a=5.9362' ),
            ( '9000001', 'Ramsdell 1925, a=5.93' ),
            ( '9013400', 'Noda 1987, 120 K' ),
            ( '9013401', 'Noda 1987, 150 K' ),
            ( '5000087', 'Noda 1987, 200 K' ),
            ( '9013402', 'Noda 1987, 250 K' ),
            ( '9013403', 'Noda 1987, 298 K' ) ]
    s = review.structures( output( fn ), stdlib(),
                           f'{fn}, NCrystal 4.4.6',
                           [ ( f'COD {k} ({t})', inp / f'cod_{k}.cif', None )
                             for k, t in cod ] )
    s[0] = ( 'proposed file (a=5.9362)', *s[0][1:] )
    review.print_distances( s, [ ( 'Pb', 'S', 6 ) ] )
    review.plot_structures( s, 0, 'PbS' )

def plot_vdos():
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
               for lbl, f in vdos_files() ]
    review.plot_vdos( curves, { 'Pb' : 0.5, 'S' : 0.5 }, 0.034 )
    Em, gm, am = compare.mp_phonon_dos( 21276 )
    for lbl, f in vdos_files():
        for e in elements:
            E, g = compare.full_vdos( f, e )
            sel = E <= 0.005
            print( f'{lbl}, {e}: weight below 5 meV'
                   f' {np.trapezoid( g[sel], E[sel] ):.3f}, mean energy'
                   f' {1e3 * np.trapezoid( E * g, E ):.2f} meV' )
    print( f'Materials Project mp-21276 phonon DOS (a={am:.4f}): mean energy'
           f' {1e3 * np.trapezoid( Em * gm, Em ):.2f} meV' )

def msd_room():
    # msd at room temperature of the candidates: {short label: {element:
    # msd}}.
    return { k : review.msd_at( f, TROOM ) for k, f in files().items() }

def msd_noda():
    # msd/msd(Noda 1987)-1 of the candidates: T, {short: {element: array}}.
    rows = noda()
    T = [ t for t, _ in rows ]
    return T, { k : { e : np.array( [ review.msd_at( f, t )[e]
                                      / ( v[e][0] * B2MSD ) - 1
                                      for t, v in rows ] )
                      for e in elements } for k, f in files().items() }

def measured_room():
    # Measured room temperature B of Pb and S: (label, T, {element: (B,
    # err)}, marker).
    ( t83, v83 ), = noda( '1983' )
    return ( ( 'Noda et al. 1983, X-ray single crystal (Ag Kalpha)', t83, v83,
               's' ),
             ( 'Noda et al. 1987, neutron powder', TROOM, NEUTRON, 'D' ),
             ( 'Butt et al. 1993, recommended (X-ray powder)', TROOM,
               butt1993(), 'v' ) )

def plot_msd():
    plt = plots.plt()
    T = np.linspace( 5, 600, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.9 ),
                             layout = 'constrained' )
    rows = noda()
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vdos_files(), compare.styles(
                [ x for x, _ in vdos_files() ] ), strict = True ):
            ax.plot( T, [ review.msd_at( f, t )[e] for t in T ],
                     label = lbl, **st )
        ax.errorbar( [ t for t, _ in rows ],
                     [ v[e][0] * B2MSD for _, v in rows ],
                     yerr = [ v[e][1] * B2MSD for _, v in rows ], fmt = 'o',
                     ms = 4, color = 'k', mfc = 'k', capsize = 2,
                     label = compare.measured( 'Noda et al. 1987, X-ray'
                                               ' single crystal' ) )
        for lbl, t, v, mk in measured_room():
            ax.errorbar( [ t ], [ v[e][0] * B2MSD ],
                         yerr = [ v[e][1] * B2MSD ], fmt = mk, ms = 4,
                         color = 'k', mfc = 'none', capsize = 2,
                         label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( *axs[1].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    T, dev = msd_noda()
    for k, d in dev.items():
        print( f'{k}: msd/msd(Noda 1987)-1 at ' + ', '.join(
            f'{t:g}' for t in T ) + ' K: ' + '; '.join(
                f'{e} ' + ' '.join( f'{100 * x:+.1f}%' for x in d[e] )
                for e in elements ) )
    room = msd_room()
    for lbl, _, v, _ in measured_room():
        print( f'{lbl}: ' + ', '.join(
            f'{e} B={v[e][0]}({v[e][1]}) ' + ' '.join(
                f'{k} {100 * ( c[e] / ( v[e][0] * B2MSD ) - 1 ):+.1f}%'
                for k, c in room.items() ) for e in elements ) )

def thermo():
    return review.plot_thermo( vdos_files(), janaf_table, 2, 1300,
                               ( 100, 200, 298.15, 400, 600, 1000 ) )

def debye_cv( cvm, t ):
    # Debye temperature of the Debye model with the heat capacity cvm (J/(K
    # mol atoms)) at temperature t.
    return brentq( lambda th: compare.cv( *compare.debye_vdos( th ), t )
                   - cvm, 10, 3000 )

# COD entries of Noda et al. 1987 (cells at 120 to 298K), and the upper end
# (K) of the heat capacity plot of the validation page: from there on Cp - Cv
# (cp_minus_cv) is larger than the differences between the candidates.
NODA_COD = ( 9013400, 9013401, 5000087, 9013402, 9013403 )
CP_XMAX = 150

def expansion():
    # Linear expansion coefficients (1/K) of the cells of Noda et al. 1987
    # (straight lines in T): over all five and over 120 to 250K, as the cell
    # at 298K lies below the trend of the others.
    rows = []
    for n in NODA_COD:
        cif = ( matutils.subdir( 'input' ) / f'cod_{n}.cif' ).read_text()
        v = { t.split()[0] : t.split()[1] for t in cif.splitlines()
              if t.startswith( ( '_cell_length_a', '_diffrn_ambient_temp' ) ) }
        rows.append( ( float( v['_diffrn_ambient_temperature'] ),
                       float( v['_cell_length_a'].split( '(' )[0] ) ) )
    T, a = np.array( sorted( rows ) ).T
    out = []
    for sel in ( T > 0, T <= 250 ):
        k, c = np.polyfit( T[sel], a[sel], 1 )
        out.append( k / ( c + k * 293.0 ) )
    return out

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K (J/(K mol atoms)) at temperatures T, for both
    # expansion coefficients of expansion() (beta = 3 alpha), with the bulk
    # modulus (C11 + 2 C12)/3 of the elastic constants used by Elcombe 1967.
    K = 1e10 * ( sm.ELASTIC['C11'][0] + 2 * sm.ELASTIC['C12'][0] ) / 3
    return [ compare.cp_minus_cv( stdlib(), T, 3 * al, K )
             for al in expansion() ]

def eastman_numbers():
    # Cv of the candidates against Cp of Eastman and Rodebush (per mol of
    # atoms): T, Cp, {short label: Cv}.
    T, cp = eastman()
    return T, cp / 2, { k : compare.cv_file( f, T )
                        for k, f in files().items() }

def plot_heatcapacity():
    # Debye temperatures from Cv of the curves from 2 to 300 K (with those
    # from the measured Cp), and Cv of the curves against the Cp of Eastman
    # and Rodebush and of NIST-JANAF from 60 to 300 K.
    plt = plots.plt()
    T, cp, calc = eastman_numbers()
    Tj, cpj, _ = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    Tc = np.geomspace( 2, 300, 80 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles(
            [ x for x, _ in vdos_files() ] ), strict = True ):
        c = compare.cv_file( f, Tc )
        axs[0].plot( Tc, [ debye_cv( x, t ) for x, t in zip(
            c, Tc, strict = True ) ], label = lbl, **st )
        axs[1].plot( T, 100 * ( calc[short( lbl )] / cp - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[1].plot( Tj, 100 * ( compare.cv_file( f, Tj ) / ( cpj / 2 )
                                 - 1 ), marker = 's', ms = 3, ls = 'none',
                     color = st['color'] )
    # From the measured Cp only up to 150 K, where Cp - Cv is small (above,
    # Cp approaches and passes 3R per atom).
    k, kj = T <= 150, Tj <= 150
    axs[0].plot( T[k], [ debye_cv( x, t ) for x, t in zip(
        cp[k], T[k], strict = True ) ], 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( 'Eastman and Rodebush 1918, from'
                                           ' Cp' ) )
    axs[0].plot( Tj[kj], [ debye_cv( x / 2, t ) for x, t in zip(
        cpj[kj], Tj[kj], strict = True ) ], 'ks', ms = 3,
                 label = 'NIST-JANAF, from Cp' )
    axs[0].set_xscale( 'log' )
    axs[0].set_xlim( 2, 300 )
    axs[0].set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlim( 60, 300 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]\n(o Eastman, s JANAF)' )
    plots.save( fig, 'heatcapacity_low.svg' )
    al = expansion()
    Tx = np.array( [ 100.0, CP_XMAX, 200.0, 298.15 ] )
    cvx = np.array( [ compare.cv_file( f, Tx ) for f in files().values() ] )
    dc = cp_minus_cv( Tx )
    print( 'Linear expansion of the cells of Noda et al. 1987: '
           f'{al[0]:.3g}/K (120 to 298 K), {al[1]:.3g}/K (120 to 250 K)' )
    for i, t in enumerate( Tx ):
        print( f'At {t:g} K: Cp - Cv {dc[0][i]:.3f} to {dc[1][i]:.3f}'
               f' J/(K mol atoms) ({100 * dc[0][i] / cvx[0,i]:.1f} to'
               f' {100 * dc[1][i] / cvx[0,i]:.1f}% of Cv of the file), the'
               ' candidates differ by'
               f' {100 * ( cvx[:,i].max() / cvx[:,i].min() - 1 ):.1f}%' )
    lo = T < 100
    for k, c in calc.items():
        d = c / cp - 1
        print( f'{k}: Cv/Cp(Eastman)-1 mean {100 * d.mean():+.1f}%, below'
               f' 100 K {100 * d[lo].mean():+.1f}%, above 100 K'
               f' {100 * d[~lo].mean():+.1f}%' )
    for k, f in files().items():
        t = np.array( [ 2.0, 5.0, 10.0, 20.0, 30.0, 50.0, 100.0, 230.0 ] )
        print( f'{k}: Debye temperatures from Cv at ' + ', '.join(
            f'{x:g}' for x in t ) + ' K: ' + ' '.join(
                f'{debye_cv( x, y ):.0f}' for x, y in zip(
                    compare.cv_file( f, t ), t, strict = True ) ) )

# The directions of the dispersion: name in the plots, direction of
# shellmodel.py, wave vector at xi=1 and the largest xi.
paths = { 'Gamma-X' : ( '00z', ( 0, 0, 1 ), 1.0 ),
          'Gamma-K-X' : ( 'zz0', ( 1, 1, 0 ), 1.0 ),
          'Gamma-L' : ( 'zzz', ( 1, 1, 1 ), 0.5 ) }
branch_names = { '00z' : ( 'LA', 'TA', 'LO', 'TO' ),
                 'zz0' : ( 'LA', 'TA', 'TA2', 'LO', 'TO', 'TO2' ),
                 'zzz' : ( 'LA', 'TA', 'LO', 'TO' ) }

@functools.cache
def phonopy_object( key ):
    inp = matutils.subdir( 'input' )
    if key == 'mp':
        return phonons.load_mp( inp / 'mp-21276_force_constants.json.xz' )
    return phonons.load( inp / 'phonondb_mp-21276_phonopy_params.yaml.xz' )

def phonopy_modes( key ):
    # Frequencies (THz) and eigenvectors (along the cube axes, rows of Pb
    # first, as in shellmodel.label) of a phonopy calculation at wave
    # vectors hs (units of 2pi/a of its cubic cell).
    ph = phonopy_object( key )
    _, E = cubic_axes( ph )
    i = list( ph.primitive.symbols ).index( 'Pb' )
    order = [ *range( 3 * i, 3 * i + 3 ), *range( 3 - 3 * i, 6 - 3 * i ) ]
    def f( hs ):
        ph.run_qpoints( reduced( ph, hs ), with_eigenvectors = True )
        v = ph.qpoints.eigenvectors[:,order,:]
        for i in range( v.shape[1] // 3 ):
            v[:,3*i:3*i+3,:] = np.einsum( 'kx,qxj->qkj', E,
                                          v[:,3*i:3*i+3,:] )
        return ph.qpoints.frequencies, v
    return f

@functools.cache
def shell_model():
    return json.loads( output( 'shellmodel_fit.json' ).read_text() )

def calcs():
    # The calculations compared with the measured frequencies: key, label,
    # modes, whether the modes are told apart by the weight of Pb (as the DFT
    # calculations have imaginary modes, see shellmodel.label).
    return ( ( 'shell', 'shell model fitted to the frequencies at 296 K',
               sm.model_modes( shell_model()['model'] ), False ),
             ( 'phonondb', 'phonondb mp-21276 (PBEsol, with NAC)',
               phonopy_modes( 'phonondb' ), True ),
             ( 'mp', 'Materials Project mp-21276 (pheasy)',
               phonopy_modes( 'mp' ), True ) )

def bands( fmodes, by_mass = False ):
    # Branches (THz) along the paths at xi in steps of 0.01 (1e-3 for xi=0,
    # with the LO-TO splitting): {path: (xi, {branch: frequencies})}.
    out = {}
    for name, ( dn, h, xmax ) in paths.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-3 ), h )
        f, v = fmodes( hs )
        lab = [ sm.label( dn, f[i], v[i], by_mass )
                for i in range( len( xi ) ) ]
        out[name] = ( xi, { b : np.array( [ f[i][lab[i][b]] for i in range(
            len( xi ) ) ] ) for b in branch_names[dn] } )
    return out

def deviations():
    # Relative differences of each calculation to the measured frequencies
    # (those fitted: without the LO values screened by free carriers):
    # {key: array}, and the points.
    pts = sm.elcombe( fitted = True )
    meas = np.array( [ p['frequency'] for p in pts ] )
    return pts, { k : sm.at_points( m, pts, bm ) / meas - 1
                  for k, _, m, bm in calcs() }

def stats( d ):
    return ( f'mean {100 * d.mean():+.1f}%, rms '
             f'{100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most '
             f'{100 * d[np.argmax( np.abs( d ) )]:+.1f}%' )

def pc( x ):
    return f'{round( 100 * x, 1 ) + 0.0:+.1f}%'

def offby( d ):
    return ( f'{pc( d.mean() )} on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%)' )

def plot_dispersion( b ):
    plt = plots.plt()
    pts = sm.elcombe()
    widths = [ np.linalg.norm( h ) * xm for _, h, xm in paths.values() ]
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 4.0 ), sharey = True,
                             width_ratios = widths, layout = 'constrained' )
    st = { 'shell' : { 'color' : 'C3', 'lw' : 1.4 },
           'phonondb' : { 'color' : 'C0', 'lw' : 1.0, 'ls' : '--' },
           'mp' : { 'color' : 'C2', 'lw' : 1.0, 'ls' : ':' } }
    for ax, ( name, ( dn, h, _ ) ) in zip( axs, paths.items(), strict = True ):
        s = np.linalg.norm( h )
        for k, lbl, *_ in calcs():
            xi, br = b[k][name]
            for j, f in enumerate( br.values() ):
                ax.plot( xi * s, f, label = lbl if j == 0 else None,
                         **st[k] )
        for sel, mk, lbl in ( ( lambda x: x['mark'] != '+', 'o',
                                'Elcombe 1967, 296 K' ),
                              ( lambda x: x['mark'] == '+', 's',
                                'Elcombe 1967, LO without free carriers'
                                ' (estimated)' ) ):
            p = [ x for x in pts if x['direction'] == dn and sel( x ) ]
            ax.errorbar( [ x['s'] for x in p ],
                         [ x['frequency'] for x in p ],
                         yerr = [ x['err'] for x in p ], fmt = mk, ms = 3,
                         color = 'k', mfc = 'none', capsize = 1.5, lw = 0.8,
                         label = compare.measured( lbl ) )
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_title( name.replace( 'Gamma', 'G' ), loc = 'left',
                      fontsize = 8 )
        ax.set_xlim( 0, s * paths[name][2] )
        ax.set_xlabel( 'aq/2pi', fontsize = 7 )
    axs[0].set_ylabel( 'Frequency [THz] (imaginary as negative)' )
    axs[0].set_ylim( -4, 8 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def dispersion_numbers():
    pts, dev = deviations()
    ac = np.array( [ p['branch'] in ( 'LA', 'TA' ) for p in pts ] )
    for k, lbl, *_ in calcs():
        d = dev[k]
        print( f'{lbl}: against Elcombe ({len( d )} modes) {stats( d )};'
               f' acoustic {stats( d[ac] )}; optic {stats( d[~ac] )}' )
    sel = { ( '00z', 'TO', 0.0 ) : 'TO(Gamma)', ( '00z', 'LO', 0.0 ) :
            'LO(Gamma)', ( '00z', 'TA', 1.0 ) : 'TA(X)', ( '00z', 'LA', 1.0 ) :
            'LA(X)', ( '00z', 'TO', 1.0 ) : 'TO(X)', ( '00z', 'LO', 1.0 ) :
            'LO(X)', ( 'zzz', 'TA', 0.5 ) : 'TA(L)', ( 'zzz', 'LA', 0.5 ) :
            'LA(L)', ( 'zzz', 'TO', 0.5 ) : 'TO(L)', ( 'zzz', 'LO', 0.5 ) :
            'LO(L)' }
    out = {}
    for i, p in enumerate( pts ):
        k = ( p['direction'], p['branch'], p['z'] )
        if k in sel:
            out[sel[k]] = ( p['frequency'], { c : float( dev[c][i] )
                                              for c in dev } )
    for k, ( f, v ) in out.items():
        print( f'{k}: measured {f} THz, ' + ', '.join(
            f'{c} {100 * x:+.1f}%' for c, x in v.items() ) )
    fit = shell_model()['fit']
    print( 'shell model: eps_inf', round( fit['eps_inf'], 2 ), 'elastic',
           { k : round( v, 2 ) for k, v in fit['elastic'].items() } )
    return dev, out

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', stdlib(), '-' ),
                      ( 'proposed (shell model)', output( fn ), '--' ) ],
                    ( 293.15, 77 ) )
    wl = np.array( [ 0.6, 0.8, 1.0, 1.5, 2.0, 4.0 ] )
    for f, k in ( ( output( fn ), 'proposed' ),
                  ( output( fn_phonondb ), 'phonondb' ),
                  ( output( fn_mp ), 'mp' ) ):
        for t in ( 293.15, 77 ):
            a, b = ( review.load( x, ';comp=bragg', t ).scatter.xsect(
                wl = wl ) for x in ( f, stdlib() ) )
            print( f'Bragg at {t:g}K, {k}/NCrystal 4.4.6 - 1 at '
                   + ', '.join( f'{w:g}' for w in wl ) + ' Aa: '
                   + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                               zip( a, b, strict = True ) ) )
            wlt = np.geomspace( 0.3, 10, 60 )
            a, b = ( compare.total_xs( review.load( x, '', t ), wlt )
                     for x in ( f, stdlib() ) )
            print( f'total at {t:g}K: {k}/NCrystal 4.4.6 - 1 at most '
                   f'{100 * np.abs( a / b - 1 ).max():.2f}% (0.3 to 10 Aa)' )

def bragg_reflections( dmin = 0.5, dmax = 1.1 ):
    # F^2 (with the Debye-Waller factors) per reflection of the candidates
    # against the file, at 293.15 and 77K, for d from dmin to dmax (Aa): the
    # smallest and largest change, for the reflections with all indices even
    # (Pb and S in phase) and all odd (in opposite phase).
    for t in ( 293.15, 77 ):
        ref = { tuple( h[:3] ) : ( h[4], h[5] ) for h in
                NC.createInfo( f'{stdlib()};temp={t}K' ).hklList() }
        for f, k in ( ( output( fn ), 'proposed' ),
                      ( output( fn_phonondb ), 'phonondb' ),
                      ( output( fn_mp ), 'mp' ) ):
            r = [ ( tuple( h[:3] ), h[4], h[5] / ref[tuple( h[:3] )][1] - 1 )
                  for h in NC.createInfo( f'{f};temp={t}K' ).hklList()
                  if dmin <= h[4] < dmax ]
            for name, odd in ( ( 'even', 0 ), ( 'odd', 1 ) ):
                g = sorted( ( x for x in r if x[0][0] % 2 == odd ),
                            key = lambda x: x[2] )
                print( f'Bragg F^2 at {t:g}K, {k}/NCrystal 4.4.6 - 1, all'
                       f' {name}, d {min( x[1] for x in g ):.2f} to'
                       f' {max( x[1] for x in g ):.2f} Aa: ' + ', '.join(
                           f'{100 * x[2]:+.1f}% ({" ".join( map( str, x[0] ) )}'
                           f' d={x[1]:.3f})' for x in ( g[0], g[-1] ) ) )

def plot_elements():
    # Cross sections of free Pb and S atoms (NCrystal element data, as a free
    # gas at 293K) against EXFOR.
    plt = plots.plt()
    sets = { 'Pb' : ( ( '22104002', '' ), ( '20603006', '' ),
                      ( '11947005', '' ) ),
             'S' : ( ( '30747002', '' ), ( '40615005', '' ),
                     ( '20603004', '' ) ) }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.03, 12, 300 )
    for ax, ( el, ss ) in zip( axs, sets.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, _ ), mk in zip( ss, 'osd', strict = False ):
            x, y, _ = compare.exfor( s )
            y = np.asarray( y, float )
            sel = ( x >= 0.03 ) & ( x <= 12 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = xs / y
            for lo, hi in ( ( 0.03, 0.3 ), ( 0.3, 3 ), ( 1, 12 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: NCrystal/measured {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ax.set_xscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def listed( xs ):
    t = list( xs )
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file), of each candidate, at the
    # temperatures of NIST-JANAF from 100 to 1300K (per mol of atoms): T,
    # {short label: (dc, ds)}.
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1300 )
    return list( T ), { k : (
        compare.cv_file( f, T ) / ( cp / 2 ) - 1,
        compare.softening_file( f, T, S / 2 ) )
                        for k, f in files().items() }

def ref( authors, title, publication, year, doi = None, url = None ):
    out = { 'authors' : authors, 'title' : title,
            'publication' : publication, 'year' : year }
    if doi:
        out['doi'] = doi
    if url:
        out['url'] = url
    return out

noda_ref = ref( [ 'Y.Noda', 'K.Masumoto', 'S.Ohba', 'Y.Saito', 'K.Toriumi',
                  'Y.Iwata', 'I.Shibuya' ], 'Temperature dependence of'
                ' atomic thermal parameters of lead chalcogenides, PbS, PbSe'
                ' and PbTe', 'Acta Crystallographica C43 (1987) 1443-1445',
                1987, '10.1107/S0108270187091509' )
elcombe_ref = ref( [ 'M.M.Elcombe' ], 'The crystal dynamics of lead'
                   ' sulphide', 'Proceedings of the Royal Society of London'
                   ' A 300 (1967) 210-217', 1967, '10.1098/rspa.1967.0166' )
butt1993_ref = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation'
                    ' of temperature factors of cubic compounds', 'Acta'
                    ' Crystallographica A49 (1993) 171-174', 1993,
                    '10.1107/S0108767392006974' )
eastman_ref = ref( [ 'E.D.Eastman', 'W.H.Rodebush' ], 'The specific heats at'
                   ' low temperatures of sodium, potassium, magnesium and'
                   ' calcium metals, and of lead sulfide', 'Journal of the'
                   ' American Chemical Society 40 (1918) 489', 1918,
                   '10.1021/ja02236a005' )

def validation( dev ):
    T, th = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 400, 1000 ) }
    _, dn = msd_noda()
    Te, cpe, ce = eastman_numbers()
    lo = Te < 100
    def east( k ):
        d = ce[k] / cpe - 1
        return ( f'{pc( d[lo].mean() )} (below 100 K) and'
                 f' {pc( d[~lo].mean() )} (above 100 K)' )
    def cvj( k ):
        return listed( pc( th[k][0][at[t]] ) for t in ( 100, 200, 298.15 ) )
    def ent( k ):
        return listed( pc( th[k][1][at[t]] ) for t in ( 100, 200, 298.15 ) )
    def nd( k, e ):
        d = dn[k][e]
        return f'{pc( d.min() )} to {pc( d.max() )}'
    ( _, v83 ), = noda( '1983' )
    def reason( key, what ):
        return (
            f'{what} Mean squared displacements {nd( key, "Pb" )} (Pb) and'
            f' {nd( key, "S" )} (S) from Noda et al. 1987 at 120 to 298 K.'
            f' Phonon frequencies off by {offby( dev[key] )} from those'
            ' measured by Elcombe 1967. Harmonic Cv'
            f' {east( key )} from the Cp of Eastman and Rodebush'
            f' 1918, and {cvj( key )} from the Cp of NIST-JANAF at 100, 200'
            ' and 298.15 K.' )
    reason_pdb = reason( 'phonondb', (
        'VDOS from phonopy on phonondb mp-21276 (PBEsol, with the LO-TO'
        ' splitting from its Born charges, at its relaxed cell a ='
        f' {cell_phonondb():.4f} Aa), whose transverse optic branch near the'
        ' zone centre and lowest branch at X are imaginary (left out).' ) )
    reason_mp = reason( 'mp', (
        'VDOS from phonopy on the force constants of the Materials Project'
        ' for mp-21276 (pheasy, without LO-TO splitting), whose relaxed cell'
        ' is slightly distorted from rock salt.' ) )
    Tx = [ CP_XMAX, 298.15 ]
    cvx = np.array( [ compare.cv_file( f, Tx ) for f in files().values() ] )
    dcx = [ x / cvx[0] for x in cp_minus_cv( Tx ) ]
    def cpcv( i ):
        return ( f'{100 * dcx[0][i]:.1f} to {100 * dcx[1][i]:.1f}% of Cv,'
                 ' the candidates differ by'
                 f' {100 * ( cvx[:,i].max() / cvx[:,i].min() - 1 ):.1f}%' )
    cp_comment = (
        'Calorimetry of Eastman and Rodebush 1918 (natural galena, 64 to'
        ' 283 K, error thought not to exceed 1%) and NIST-JANAF table'
        ' Pb-008 (from 100 K), whose Cp below 300 K rests on Parkinson and'
        ' Quarrington 1954 and Anderson 1932 and which rejected the values'
        ' of Eastman and Rodebush above 200 K as high. The'
        f' harmonic Cv of the shell model is {east( "shell" )} from the Cp'
        f' of Eastman and Rodebush, and {cvj( "shell" )} from NIST-JANAF at'
        f' 100, 200 and 298.15 K. The plot ends at {CP_XMAX} K, where Cp -'
        ' Cv (T V beta^2 K, with the expansion of the cells of Noda et al.'
        ' 1987 and the elastic constants used by Elcombe 1967) becomes'
        f' larger than the differences between the candidates: {cpcv( 0 )}'
        f' (at 298.15 K {cpcv( 1 )}).' )
    s_comment = (
        'NIST-JANAF table Pb-008 (melting point 1386.5 K). The entropy'
        ' implies phonon energies which differ from those of the shell model'
        f' by {ent( "shell" )} at 100, 200 and 298.15 K, positive where the'
        ' curves have the lower phonon energies. The entropy at 100 K'
        ' depends on the heat capacity below 100 K, where NIST-JANAF rests on'
        ' calorimetry from 20 K.' )
    def msd_comment( el ):
        return (
            f'Debye-Waller factors of {el} in PbS from single crystal X-ray'
            ' diffraction at 120 to 298 K (Noda et al. 1987, Mo Kalpha,'
            ' corrected for absorption and thermal diffuse scattering), at'
            f' 293 K with Ag Kalpha (Noda et al. 1983, B = {v83[el][0]}'
            f'({v83[el][1] * 1000:.0f}) Aa^2) and from neutron powder'
            ' diffraction at room temperature (Noda et al. 1987, B ='
            f' {NEUTRON[el][0]}({NEUTRON[el][1] * 10:.0f}) Aa^2), and on'
            ' request the recommended value of Butt et al. 1993 (X-ray'
            ' powder). The mean squared displacements of the shell model are'
            f' {nd( "shell", el )} from Noda et al. 1987.' )
    def msd_plot( el ):
        return f'''[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "noda1987_pbs_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "noda1983_pbs_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "noda1987_neutron_pbs_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "butt1993_pbs_{el.lower()}"
element = "{el}"
extra = true

'''
    disp_comment = (
        'Phonon frequencies of PbS measured at 296 K by inelastic neutron'
        ' scattering on a natural single crystal (Elcombe 1967, Table 1, the'
        ' transverse modes along [zz0] polarised along [001]), with the'
        ' longitudinal optic frequency near the zone centre both as observed'
        ' (lowered by the screening of the free carriers of the crystal) and'
        ' as estimated without free carriers, against the branches of the'
        ' shell model fitted to these frequencies, from which the VDOS was'
        ' calculated, and on request those of phonondb mp-21276 and of the'
        ' Materials Project (imaginary frequencies drawn as negative). Over'
        ' all measured modes the shell model is off by'
        f' {offby( dev["shell"] )},'
        f' phonondb by {offby( dev["phonondb"] )} and the Materials Project'
        f' by {offby( dev["mp"] )}.' )
    branch_reason = (
        'Each mode is named by its polarisation, which is pure along these'
        ' directions: along the wave vector (L) or across it (T, where along'
        ' [zz0] T is polarised along [001], as measured, and T2 along'
        ' [1-10]), the lower of each pair acoustic (A), the higher optic'
        ' (O), for the DFT calculations (which have imaginary modes) the one'
        ' in which Pb moves more acoustic.' )
    line_reason = ( 'Branches computed at steps of 0.01 in xi, smooth' )
    plots_msd = ''.join( msd_plot( el ) for el in elements )
    return f'''\
# Validation of {fn} against the calorimetry of Eastman
# and Rodebush and NIST-JANAF, the measured Debye-Waller factors and the
# phonon frequencies of Elcombe.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb mp-21276 (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project mp-21276 (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {CP_XMAX}

[[plot.data]]
literature = "eastman1918_pbs"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_pb008_pbs"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1300

[[plot.data]]
literature = "janaf_pb008_pbs_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "elcombe1967_pbs"

[[plot.data]]
literature = "ncrystal_dataprep_shellmodel_pbs"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "togo_phonondb_mp21276_pbs"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"
branch_reason = {q( branch_reason )}
extra = true

[[plot.data]]
literature = "materialsproject_mp21276_pbs"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_mp}"
branch_reason = {q( branch_reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of PbS was found. The'
                     ' measured phonon frequencies are in the plot of the'
                     ' phonon dispersion.' )}
'''

def bands_series( x ):
    return [ { 'direction' : name, 'branch' : br, 'xi' : xi.tolist(),
               'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in f ] }
             for name, ( xi, d ) in x.items() for br, f in d.items() ]

def datalib( b, dev ):
    compare.export_validation( fn, validation( dev ) )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( fn_mp )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Pb-008 (lead sulfide)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1300 )
    origin = ( ' of crystalline PbS per mol of PbS, from 100 to'
               f' {T[-1]:g} K, from table Pb-008 of NIST-JANAF (melting point'
               ' 1386.5 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_pb008_pbs', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_pb008_pbs_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    te, cpe = eastman()
    compare.export_literature(
        'eastman1918_pbs', eastman_ref,
        'Heat capacity Cp of lead sulfide (natural galena, small cubes, 1.316'
        ' mol) per mol of PbS from 64 to 283 K, measured with a vacuum'
        ' calorimeter, Table VI of the publication in the printed order'
        ' (converted from calories with 1 J = 0.2391 cal, as used there),'
        ' with an error of 1%, which the authors think it does not exceed.',
        'heat_capacity', [ {
            'temperatures_K' : te.tolist(),
            'cp_J_per_K_mol' : [ round( float( x ), 4 ) for x in cpe ],
            'cp_err_J_per_K_mol' : [ round( 0.01 * float( x ), 4 )
                                     for x in cpe ] } ] )
    rows = noda()
    ( t83, v83 ), = noda( '1983' )
    for el in elements:
        compare.export_literature(
            f'noda1987_pbs_{el.lower()}', noda_ref,
            f'Isotropic temperature factor B of {el} in PbS at 120, 150,'
            ' 200, 250 and 298 K from single crystal X-ray diffraction (Mo'
            ' Kalpha, corrected for absorption and thermal diffuse'
            ' scattering, isotropic extinction refined), Table 1 of the'
            ' publication.', 'debye_waller_b', [ {
                'temperatures_K' : [ t for t, _ in rows ],
                'b_AA2' : [ v[el][0] for _, v in rows ],
                'b_err_AA2' : [ v[el][1] for _, v in rows ] } ] )
        compare.export_literature(
            f'noda1983_pbs_{el.lower()}', noda_ref,
            f'Isotropic temperature factor B of {el} in PbS at 293 K from'
            ' single crystal X-ray diffraction with Ag Kalpha by Noda, Ohba,'
            ' Sato and Saito (1983), as listed in Table 1 of the'
            ' publication.', 'debye_waller_b', [ {
                'temperatures_K' : [ t83 ], 'b_AA2' : [ v83[el][0] ],
                'b_err_AA2' : [ v83[el][1] ] } ] )
        compare.export_literature(
            f'noda1987_neutron_pbs_{el.lower()}', noda_ref,
            f'Isotropic temperature factor B of {el} in PbS at room'
            ' temperature (taken as 293 K) from neutron powder diffraction'
            ' (Rietveld refinement of 18 reflections, R = 0.094), in the text'
            ' of the publication.', 'debye_waller_b', [ {
                'temperatures_K' : [ TROOM ], 'b_AA2' : [ NEUTRON[el][0] ],
                'b_err_AA2' : [ NEUTRON[el][1] ] } ] )
        bt = butt1993()[el]
        compare.export_literature(
            f'butt1993_pbs_{el.lower()}', butt1993_ref,
            f'Recommended temperature factor B of {el} in PbS at room'
            ' temperature (293 K), from X-ray powder diffraction (Table 1 of'
            ' the publication, from Nagaiah and Sirdeshmukh 1984 and'
            ' Sirdeshmukh and Subhadra 1972).', 'debye_waller_b', [ {
                'temperatures_K' : [ TROOM ], 'b_AA2' : [ bt[0] ],
                'b_err_AA2' : [ bt[1] ] } ] )
    series = []
    for p in sm.elcombe():
        if p['gamma']:
            continue
        name = next( k for k, v in paths.items() if v[0] == p['direction'] )
        br = p['branch'] + ( ' (no free carriers, estimated)'
                             if p['mark'] == '+' else '' )
        s = next( ( s for s in series if s['direction'] == name
                    and s['branch'] == br ), None )
        if s is None:
            s = { 'temperature_K' : 296.0, 'direction' : name,
                  'branch' : br, 'xi' : [], 'frequency_THz' : [],
                  'frequency_err_THz' : [] }
            series.append( s )
        s['xi'].append( p['z'] )
        s['frequency_THz'].append( p['frequency'] )
        s['frequency_err_THz'].append( p['err'] )
    series += [ { 'temperature_K' : 296.0, 'direction' : 'Gamma',
                  'branch' : p['branch'] + ( ' (no free carriers,'
                                             ' estimated)' if p['mark'] == '+'
                                             else '' ),
                  'xi' : [ 0.0 ], 'frequency_THz' : [ p['frequency'] ],
                  'frequency_err_THz' : [ p['err'] ], 'method' : 'neutron' }
                for p in sm.elcombe() if p['gamma'] ]
    compare.export_literature(
        'elcombe1967_pbs', elcombe_ref,
        'Phonon frequencies of a natural single crystal of PbS (galena,'
        ' (1 to 2) x 1e19 free carriers per cm^3) at 296 K measured by coherent'
        ' inelastic neutron scattering (triple-axis, Chalk River), with'
        ' their uncertainties, Table 1 of the publication, along [00z]'
        ' (Gamma-X), [zz0] (Gamma-K-X) and [zzz] (Gamma-L), xi the'
        ' coordinate zeta of the table (units of 2 pi/a), with the branch'
        ' labels as published (along [zz0] the transverse modes polarised'
        ' along [001], in the scattering plane). The transverse optic'
        ' frequency at the zone centre is corrected for the resolution. Two'
        ' longitudinal optic values are given at the zone centre and at'
        ' zeta = 0.1 along [zzz]: the observed one, lowered by the screening'
        ' of the free carriers, and the frequency estimated without free'
        ' carriers (branch "LO (no free carriers, estimated)").',
        'dispersion', series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01 (1e-3 for xi = 0, with the LO-TO splitting'
              ' where there is one), the modes named by their polarisation'
              ' (L along the wave vector, T across it, along (xi,xi,0) T along'
              ' [001] and T2 along [1,-1,0], A the lower and O the higher of'
              ' each pair, for the DFT calculations, which have imaginary'
              ' modes, A the one in which Pb moves more), one series per'
              ' branch (one of the two degenerate transverse branches along'
              ' Gamma-X and Gamma-L).' )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    togo = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    compare.export_literature(
        'togo_phonondb_mp21276_pbs', togo,
        'Phonon branches of PbS calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-21276, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn_phonondb}, at its relaxed'
        f' cell (a = {cell_phonondb():.4f} Aa), imaginary frequencies given as'
        ' negative' + along, 'dispersion', bands_series( b['phonondb'] ),
        terms = 'CC-BY-4.0', stated_at = f'https://mdr.nims.go.jp/datasets/'
        f'{uuid}', calculated = True )
    mpref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen',
                   'W.D.Richards', 'S.Dacek', 'S.Cholia', 'D.Gunter',
                   'D.Skinner', 'G.Ceder', 'K.A.Persson' ], 'Commentary: The'
                 ' Materials Project: A materials genome approach to'
                 ' accelerating materials innovation', 'APL Materials 1'
                 ' (2013) 011002', 2013, '10.1063/1.4812323' )
    compare.export_literature(
        'materialsproject_mp21276_pbs', mpref,
        'Phonon branches of PbS calculated with phonopy from the force'
        ' constants of the Materials Project for mp-21276 (pheasy, without'
        ' the non-analytic term),'
        ' https://www.materialsproject.org/materials/mp-21276, the same'
        f' calculation as the phonon spectra of {fn_mp}, whose cell is'
        ' slightly distorted from rock salt (a = 5.9035 Aa from its'
        ' volume), along the axes of the nearly cubic cell, imaginary'
        ' frequencies given as negative'
        + along, 'dispersion', bands_series( b['mp'] ), terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms',
        calculated = True )
    fit = shell_model()
    own = ref( [ 'NCrystal developers' ], 'Shell model of PbS fitted to'
               f' measured phonon frequencies, for {fn}',
               'ncrystal-dataprep (materials/PbS_sg225_LeadSulfide)', 2026,
               url = 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
               'materials/PbS_sg225_LeadSulfide/README.md#own-calculation' )
    compare.export_literature(
        'ncrystal_dataprep_shellmodel_pbs', own,
        'Phonon branches of PbS from a shell model of the form of Cowley et'
        ' al., Physical Review 131 (1963) 1030 (both ions polarisable,'
        ' nearest neighbour, Pb-Pb and S-S short range forces, eleven'
        ' parameters), fitted to the phonon frequencies measured at 296 K by'
        ' Elcombe 1967 (Table 1, with the longitudinal optic values'
        ' estimated without free carriers, rms deviation'
        f' {100 * fit["fit"]["rms_deviation"]:.1f}%) and to the elastic'
        ' constants and the high frequency dielectric constant used there,'
        f' at a = {fit["model"]["a"]} Aa, the model'
        f' behind the VDOS of {fn}' + along + ' How it was done: the section'
        ' Own calculation of the reference.', 'dispersion',
        bands_series( b['shell'] ), calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plot_structures()
    plot_vdos()
    plot_msd()
    thermo()
    plot_heatcapacity()
    b = { k : bands( m, bm ) for k, _, m, bm in calcs() }
    plot_dispersion( b )
    dev, _ = dispersion_numbers()
    plot_xs()
    bragg_reflections()
    plot_elements()
    datalib( b, dev )
    review.summary( [ ( 'NCrystal 4.4.6', stdlib() ),
                      ( 'proposed', output( fn ) ),
                      ( 'phonondb', output( fn_phonondb ) ),
                      ( 'mp', output( fn_mp ) ) ], elements )

if __name__ == '__main__':
    main()
