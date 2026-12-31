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

# Plots for the README: Bragg cross sections of the structures compared (also
# without uij), Pb-O distances, VDOS curves (of the file and of phonondb),
# heat capacity and entropy against NIST-JANAF, heat capacity from 53 to
# 296 K against King (1958), msd against the measured
# displacements, and total cross sections of the files of NCrystal 4.4.6,
# results/ and output/. Also a check of the uij orientation with
# independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF, King and Boher et al. 1985,
# and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

name = 'alpha-PbO'
janaf_table = 'O-005'
ttrans = 762
elements = ( 'Pb', 'O' )
hall = 409 # P4/nmm, origin choice 2 (129:2), as the file
cifs = ( ( 'COD 9012701 (Boher 1985, X-ray powder)', 'cod_9012701.cif' ),
         ( 'COD 9012700 (Boher 1985, X-ray, cryostat)', 'cod_9012700.cif' ),
         ( 'COD 9012697 (Boher 1985, neutron, Cmma)', 'cod_9012697.cif' ),
         ( 'COD 2310434 (Leciejewicz 1961, neutron)', 'cod_2310434.cif' ),
         ( 'mp-19921 (relaxed)', 'mp-19921.cif' ) )
ref_index = 3
bonds = ( ( 'Pb', 'O', 4 ), )
def table_rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    import csv
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

B2U = 1 / ( 8 * np.pi**2 )
neutron_temps = ( 300, 2, 30, 77 )

def boher_table2():
    # Neutron refinements of Boher et al. 1985 (Tableau II): {T: {element:
    # (U11, U33, error of U11, error of U33)}} in Aa^2 (U = B/(8 pi^2), U22 =
    # U11), and {T: (a, c)} of the tetragonal cell (a from the mean of a
    # and b of Cmma over sqrt(2)).
    r = { x['quantity'] : x for x in table_rows(
        'boher1985_table2_neutron.csv' ) }
    col = { 2 : ( '2 K', 'sd_2K' ), 30 : ( '30 K (a)', 'sd_30K' ),
            77 : ( '77 K (a)', 'sd_77K' ), 300 : ( '300 K (b)', 'sd_300K' ) }
    u, cell = {}, {}
    for t, ( c, e ) in col.items():
        u[t] = { el : tuple( B2U * float( r[f'{el} {k}'][x] )
                             for x in ( c, e ) for k in ( 'B11', 'B33' ) )
                 for el in elements }
        cell[t] = ( ( float( r['a (A)'][c] ) + float( r['b (A)'][c] ) )
                    / ( 2 * np.sqrt( 2 ) ), float( r['c (A)'][c] ) )
    return u, cell

def ueq( v ):
    # Ueq and its error of (U11, U33, errors) (U22 = U11, errors taken as
    # independent).
    return ( ( 2 * v[0] + v[1] ) / 3,
             np.sqrt( 4 * v[2]**2 + v[3]**2 ) / 3 )

# Ueq (Aa^2) of the neutron refinements, the first at 300 K. The isotropic B
# of the X-ray refinements (Tableau I, COD 9012700 and 9012701) are not
# measured: Boher et al. fixed them (p. 345).
measured = tuple( ( f'Boher 1985, neutron, {t} K (Ueq)', t,
                    { el : ueq( v )[0] for el, v in boher_table2()[0][t]
                      .items() } ) for t in neutron_temps )
# Calorie of King (1958) in J, molar mass of PbO used there (g/mol), and the
# temperature ranges (K) of the comparisons with his measured Cp.
CAL = 4.1840
king_ranges = ( ( 50, 75 ), ( 75, 100 ), ( 100, 150 ), ( 150, 200 ),
                ( 200, 300 ) )

def king_rows( f ):
    # Rows (dicts) of a CSV file of King (1958) in input/.
    import csv
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def king():
    # T (K) and Cp (J/(K mol atoms)) measured by King (1958, Table I), per
    # mol of PbO divided by 2.
    r = king_rows( 'king1958_table1_red.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ CAL * float( x['Cp_cal_per_K_mol'] ) for x in r ] )
             / 2 )

def king_entropy():
    # Entropies of King (1958, Table II) in J/(K mol atoms): {quantity:
    # (value, uncertainty or None)}.
    return { x['quantity'] : ( CAL * float( x['value'] ) / 2,
                               CAL * float( x['err'] ) / 2 if x['err']
                               else None )
             for x in king_rows( 'king1958_table2_red.csv' ) }

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
NEW = compare.proposed( 'phonondb mp-19921 (PBEsol, NIMS version)' )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'NCrystal 4.4.6 (Leciejewicz 1961)',
               matutils.subdir( 'input' ) / fn ),
             ( 'results/ (Boher 1985, VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (Boher 1985, VDOS of phonondb)',
               out / fn_phonondb ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn_phonondb ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['phonondb']

def without_uij():
    # The data file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the data file, the file of
    # NCrystal 4.4.6 and the CIF files, all with the dynamics of the data
    # file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'data file (Boher 1985)', new, '-' ),
            ( 'data file without uij', without_uij(), '-.' ),
            ( 'NCrystal 4.4.6 (Leciejewicz 1961)',
              load( inp / fn, ';comp=bragg' ), '-' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} c={si["c"]:.5g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 6.0, 551 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[ref_index][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != ref_index:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to '
                   f'{structs[ref_index][0]} '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-6Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the data '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-6Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the data file against an independent sum over the
    # listed sites and uij (operations of spglib), also with U11 and U33 of
    # O swapped (to show that the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, [ u[2], u[2], u[0], *u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ), ( 'U11, U33 of O swapped', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    old = matutils.subdir( 'input' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( NEW,
                  ( E, ph[e] ) ) )
        for ( lbl, ( x, g ) ), st in zip( curves, compare.styles(
                [ lb for lb, _ in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g / 1e3, label = lbl, **st )
            tot[lbl] = tot.get( lbl, 0.0 ) + 0.5 * np.interp(
                E, x, g, right = 0.0 )
        ax.set_title( e, loc = 'left' )
    for ( lbl, g ), st in zip( tot.items(), compare.styles( tot ),
                               strict = True ):
        axs[-1].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 70 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 800, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from phonondb force constants' )
        ax.plot( [ t for _, t, _ in measured ],
                 [ u[e] for _, _, u in measured ], 'o', ms = 5, mfc = 'none',
                 color = 'k', label = compare.measured(
                     'Boher 1985, neutron, 2 to 300 K (Ueq)' ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the files of NCrystal 4.4.6, results/ and
    # output/, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:3], ( '--', '-', ':' ),
                                   strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'{d["cell"]}' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
               'anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join(
                   f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 700 )
    dev = compare.plot_thermo( dyn(), T, cp / 2, S / 2,
                               'NIST-JANAF (red PbO)', 762 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 700 ) ) )

def king_numbers():
    # Against King (1958), per data file of dyn(): Cv/Cp-1 at his measured
    # points, its mean over each of king_ranges (lo <= T < hi), S(298.15) -
    # S(51) and S(298.15) (J/(K mol atoms)), and the Debye temperature at 0
    # K (as NCrystal extends the curves, E^2 below their grid, from Cv/T^3
    # at 1 K).
    T, cp = king()
    masks = compare.in_ranges( T, king_ranges )
    out = {}
    for lbl, f in dyn():
        d = compare.cv_file( f, T ) / cp - 1
        s51, s298 = compare.entropy_file( f, [ 51.0, 298.15 ] )
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     'ds' : float( s298 - s51 ), 's298' : float( s298 ),
                     'theta0' : float( compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_king( plt ):
    # Cv of the curves against the Cp measured by King (1958), and Cv/Cp-1
    # at his points.
    T, cp = king()
    Tc = np.linspace( 5, 310, 120 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
    axs[0].plot( T, cp, 'ko', ms = 3, label = 'Cp, ' + compare.measured(
        'King 1958' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 310 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'king.svg' )
    se = king_entropy()
    print( f'King: S(298.15)-S(51) {se["S298.15 - S51 (meas.)"][0]:.3f},'
           f' S(298.15) {se["S298.15"][0]:.3f}({se["S298.15"][1]:.3f})'
           ' J/(K mol atoms)' )
    for lbl, d in king_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                king_ranges, d['ranges'], strict = True ) )
               + f', S(298.15)-S(51) {d["ds"]:.3f}'
               f' ({d["ds"] / se["S298.15 - S51 (meas.)"][0] - 1:+.1%}),'
               f' S(298.15) {d["s298"]:.3f}'
               f' ({d["s298"] / se["S298.15"][0] - 1:+.1%})' )
        print( '  points: ' + ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, d['rows'],
                                                       strict = True ) ) )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def boher_neutron( t = 300 ):
    # {element: (uij, Ueq)} of the neutron refinement of Boher et al. 1985 at
    # t (Tableau II, in Cmma with a and b along the diagonals of the
    # tetragonal cell). With U11 = U22 and U12 = U13 = U23 = 0 the tensors
    # are the same in P4/nmm. At 300 K they agree with COD 9012697.
    return { el : ( [ v[0], v[0], v[1], 0, 0, 0 ], ueq( v )[0] )
             for el, v in boher_table2()[0][t].items() }

def boher_numbers():
    # msd of the candidates against the neutron Ueq at all temperatures,
    # the rise from 77 to 300 K, and the cells of the neutron and X-ray
    # refinements against that of the data file. Returns {label: {T:
    # {element: msd}}}.
    u, cell = boher_table2()
    out = {}
    for lbl, f in dyn():
        out[lbl] = { t : msd_at( f, t ) for t in sorted( u ) }
        print( f'{lbl}: msd / neutron Ueq at ' + ', '.join(
            f'{t}K ' + ' '.join( f'{e} {out[lbl][t][e]:.4f}/'
                                 f'{ueq( u[t][e] )[0]:.4f}'
                                 f'({1e4 * ueq( u[t][e] )[1]:.0f})'
                                 for e in elements ) for t in sorted( u ) ) )
        print( '  rise 77 to 300K: ' + ', '.join(
            f'{e} {out[lbl][300][e] - out[lbl][77][e]:.4f} (measured'
            f' {ueq( u[300][e] )[0] - ueq( u[77][e] )[0]:.4f}), 2 to 77K'
            f' {out[lbl][77][e] - out[lbl][2][e]:.4f} (measured'
            f' {ueq( u[77][e] )[0] - ueq( u[2][e] )[0]:.4f})'
            for e in elements ) )
    print( 'Neutron U33/U11: ' + ', '.join(
        f'{t}K ' + ' '.join( f'{e} {u[t][e][1] / u[t][e][0]:.2f}'
                             for e in elements ) for t in sorted( u ) ) )
    a0, c0 = produce.cell["a"], produce.cell["c"]
    print( f'Cells against the data file (a={a0}, c={c0}): neutron '
           + ', '.join(
        f'{t}K a {x:.4f} ({x / a0 - 1:+.2%}) c {y:.4f} ({y / c0 - 1:+.2%})'
        for t, ( x, y ) in cell.items() ) )
    print( 'X-ray: ' + ', '.join(
        f'{r["T_K"]}K a {r["a"]} ({float( r["a"] ) / a0 - 1:+.2%}) c {r["c"]}'
        f' ({float( r["c"] ) / c0 - 1:+.2%})'
        for r in table_rows( 'boher1985_table1_xray.csv' ) ) )
    return out

def file_uij( f, el, t ):
    # The uij of the site of element el as NCrystal makes them at
    # temperature t: the shape of the file scaled to the msd of the element
    # (Ueq = msd, tetragonal cell).
    u = next( s[4] for s in produce.site_list() if s[0] == el )
    return np.asarray( u ) * msd_at( f, t )[el] / ( sum( u[:3] ) / 3 )

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = ttrans )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 2 )
                          / ( 3 * compare.R ) )
                        for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    kn = king_numbers()
    ke = king_entropy()
    S298j = float( compare.janaf( janaf_table, tmin = 298.15,
                                  tmax = 298.15 )[2][0] ) / 2
    def kr( lbl ):
        return ', '.join( spct( x ) for x in kn[lbl]['ranges'][:3] )
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 700 ) }
    # Cp exceeds the harmonic Cv of both data files by more than they
    # differ from t0 on: the heat capacity plot ends there, but not below
    # 300 K (to show room temperature).
    t0 = next( t for t, x, y in zip( T, c, cpd, strict = True )
               if min( -x, -y ) > abs( x - y ) )
    xmax = max( t0, 300 )
    f, fpd = ( f for _, f in files()[1:] )
    h = boher_neutron()
    tm = measured[0][1]
    m, mpd = msd_at( f, tm ), msd_at( fpd, tm )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-19921) from which the curves of'
        f' {fn} were made. Above 2 meV the curves are nearly the same, but'
        f' those of {fn} start at 1.5 meV, and NCrystal extends them as E^2'
        ' below, with more modes. Its mean squared displacements at'
        f' {tm} K, {mpd["Pb"]:.4f} (Pb) and {mpd["O"]:.4f} Aa^2 (O), are'
        f' {rel( mpd["Pb"], h["Pb"][1] )} and {rel( mpd["O"], h["O"][1] )}'
        ' from the Ueq measured with neutrons by Boher et al. 1985'
        f' ({fn}: {rel( m["Pb"], h["Pb"][1] )} and'
        f' {rel( m["O"], h["O"][1] )}). The entropy of NIST-JANAF implies'
        f' phonon energies {pct( spd[at[298.15]] )} above its own at 298.15'
        f' K ({fn}: {pct( s[at[298.15]] )}).' )
    cp_comment = (
        'NIST-JANAF table O-005 (red PbO, an evaluation of calorimetry). The'
        f' harmonic Cv of {fn} is {spct( c[at[100]] )},'
        f' {spct( c[at[200]] )} and {spct( c[at[298.15]] )} from Cp at 100,'
        ' 200 and 298.15 K, that of phonondb'
        f' {spct( cpd[at[100]] )}, {spct( cpd[at[200]] )} and'
        f' {spct( cpd[at[298.15]] )}. From {t0:g} K Cp exceeds the'
        ' harmonic Cv of both by more than they differ (by thermal'
        f' expansion and anharmonicity, {pct( c[at[500]] )} at 500 K), so'
        f' the plot ends at {xmax:g} K, just above room temperature. King'
        ' 1958 measured Cp by adiabatic calorimetry from 53 to 296 K (29'
        ' points). On average from 53 to 75, 75 to 100 and 100 to 150 K the'
        f' harmonic Cv of {fn} is {kr( OLD )} from his Cp, that of phonondb'
        f' {kr( NEW )}. Cp - Cv is small below 100 K, so the curves of {fn}'
        ' have slightly too many low energy modes there, while those of'
        ' phonondb agree. From 150 K both Cv fall below Cp, as expected from'
        ' thermal expansion.' )
    s_comment = (
        'NIST-JANAF table O-005 (red PbO, stable up to 762 K). The entropy'
        f' implies phonon energies {spct( s[at[100]] )},'
        f' {spct( s[at[298.15]] )} and {spct( s[at[700]] )} from those of'
        f' {fn} at 100, 298.15 and 700 K, and {spct( spd[at[100]] )},'
        f' {spct( spd[at[298.15]] )} and {spct( spd[at[700]] )} from those'
        ' of phonondb. King 1958 gives'
        f' {2 * ke["S298.15"][0]:.1f}({20 * ke["S298.15"][1]:.0f}) J/(K mol'
        ' PbO) at 298.15 K, of which'
        f' {2 * ke["S298.15 - S51 (meas.)"][0]:.2f} from his measurements'
        ' from 51 K and the rest from a Debye plus Einstein function fitted'
        f' to them. From 51 to 298.15 K the harmonic entropy of {fn} is'
        f' {spct( kn[OLD]["ds"] / ke["S298.15 - S51 (meas.)"][0] - 1 )} from'
        ' his, that of phonondb'
        f' {spct( kn[NEW]["ds"] / ke["S298.15 - S51 (meas.)"][0] - 1 )}, but'
        ' at 298.15 K they are'
        f' {spct( kn[OLD]["s298"] / ke["S298.15"][0] - 1 )} and'
        f' {spct( kn[NEW]["s298"] / ke["S298.15"][0] - 1 )} from his'
        ' total: the difference lies below 51 K, where his extrapolation is'
        ' not measured. NIST-JANAF is'
        f' {spct( S298j / ke["S298.15"][0] - 1 )} from him at 298.15 K.' )
    u2 = boher_table2()[0]
    m2, mpd2 = msd_at( f, 2 ), msd_at( fpd, 2 )
    def rise( g, el ):
        return msd_at( g, tm )[el] - msd_at( g, 77 )[el]
    msd_comment = { el : (
        f'Ueq of {el} from the anisotropic displacements of Boher et al.'
        ' 1985 (neutron powder diffraction at 2, 30, 77 and 300 K):'
        f' {h[el][1]:.4f}({1e4 * ueq( u2[tm][el] )[1]:.0f}) Aa^2 at'
        f' {tm} K. {fn} gives {m[el]:.4f} Aa^2 there'
        f' ({rel( m[el], h[el][1] )}), phonondb {mpd[el]:.4f} Aa^2'
        f' ({rel( mpd[el], h[el][1] )}). At 2 K the measured'
        f' {ueq( u2[2][el] )[0]:.4f} Aa^2 is far above the zero-point'
        f' motion of both ({m2[el]:.4f} and {mpd2[el]:.4f} Aa^2), and from'
        ' 77 to 300 K it rises by'
        f' {ueq( u2[tm][el] )[0] - ueq( u2[77][el] )[0]:.4f} Aa^2, against'
        f' {rise( f, el ):.4f} in {fn} and {rise( fpd, el ):.4f} in'
        ' phonondb: below about 200 K alpha-PbO is slightly orthorhombic'
        ' and modulated, and its refined displacements are not thermal'
        ' alone. The Uiso of the X-ray powder refinements of the same work'
        ' are not measurements (they were fixed, p. 345), so they are not'
        ' shown.' )
        for el in elements }
    def uij_comment( el ):
        u, uf = h[el][0], file_uij( f, el, tm )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( tensor( x ) ) )
        return ( f'Boher et al. 1985 (neutron powder diffraction at 2, 30,'
                 f' 77 and {tm} K, compared at {tm} K, in the tetragonal'
                 ' phase). The curves have the shape'
                 f' of the uij of {el} in {fn}, scaled to the mean squared'
                 ' displacement of its phonon spectrum. At'
                 f' {tm} K they give U11 and U33 of {uf[0]:.4f} and'
                 f' {uf[2]:.4f} Aa^2, measured {u[0]:.4f} and {u[2]:.4f}'
                 ' Aa^2 (U22 = U11, the others 0 by symmetry). The anisotropy'
                 ' (largest minus smallest principal value, over their mean)'
                 f' is {an( uf ):.2f} in the curves and {an( u ):.2f}'
                 ' measured.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = {ttrans:g}

[[plot.data]]
literature = "boher1985_pbo_neutron_{el.lower()}"
element = "{el}"

''' for el in elements )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = {ttrans:g}

[[plot.data]]
literature = "boher1985_pbo_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF and the displacements of Pb and O from neutron
# diffraction.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {xmax:g}

[[plot.data]]
literature = "janaf_o005_pbo"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "king1958_pbo_red"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = {ttrans:g}

[[plot.data]]
literature = "janaf_o005_pbo_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "king1958_pbo_red_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of alpha-PbO is among the'
                     ' data used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and Boher et al. 1985, and the data file with the phonon spectra of
    # phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table O-005 (lead oxide, red)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = ttrans )
    origin = ( ' of red PbO (litharge, alpha-PbO) per mol of PbO, from 100'
               f' to {T[-1]:g} K (the transition to beta-PbO), from table'
               ' O-005 of NIST-JANAF. An evaluation of calorimetry, so shown'
               ' as calculated.' )
    compare.export_literature(
        'janaf_o005_pbo', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o005_pbo_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    bref = ref( [ 'P.Boher', 'P.Garnier', 'J.R.Gavarri', 'A.W.Hewat' ],
                'Monoxyde quadratique PbO alpha(I): Description de la'
                ' transition structurale ferroelastique', 'Journal of Solid'
                ' State Chemistry 57 (1985) 343-350', 1985,
                '10.1016/0022-4596(85)90197-5' )
    how = ( ' from the Rietveld refinements of neutron powder diffraction at'
            ' 2, 30, 77 and 300 K (Tableau II of the publication, B11 = B22'
            ' and B33 with their errors, as U = B/(8 pi^2), errors taken as'
            ' independent), in Cmma with a and b along the diagonals of the'
            ' tetragonal cell, where U11 = U22 and U12 = U13 = U23 = 0, so'
            ' that the tensors are the same in P4/nmm. Below about 200 K'
            ' alpha-PbO is slightly orthorhombic (and incommensurately'
            ' modulated), and the displacements at 2 to 77 K are 2 to 5'
            ' times the zero-point motion of the phonon spectra, rising far'
            ' less with temperature: not thermal displacements alone.' )
    pos = { s[0] : [ round( x % 1, 4 ) for x in s[1:4] ]
            for s in produce.site_list() }
    u = boher_table2()[0]
    T = sorted( u )
    for el in elements:
        e = el.lower()
        q = [ ueq( u[t][el] ) for t in T ]
        compare.export_literature(
            f'boher1985_pbo_neutron_{e}', bref, 'Mean squared displacement'
            f' (Ueq, the mean of U11, U22 and U33) of {el} in alpha-PbO'
            + how, 'msd', [ { 'temperatures_K' : [ float( t ) for t in T ],
                              'msd_AA2' : [ round( x, 5 ) for x, _ in q ],
                              'msd_err_AA2' : [ round( x, 5 )
                                                for _, x in q ] } ] )
        compare.export_literature(
            f'boher1985_pbo_uij_{e}', bref, 'Anisotropic displacements U11'
            f' and U33 of {el} in alpha-PbO (U22 = U11, the others 0 by'
            ' symmetry),' + how, 'uij',
            [ { 'site' : el, 'position' : pos[el], 'component' : k,
                'temperatures_K' : [ float( t ) for t in T ],
                'uij_AA2' : [ round( u[t][el][i], 5 ) for t in T ],
                'uij_err_AA2' : [ round( u[t][el][i + 2], 5 ) for t in T ] }
              for i, k in enumerate( ( 'U11', 'U33' ) ) ] )
    T, cp = king()
    kref = ref( [ 'E.G.King' ], 'Low temperature heat capacities and'
                ' entropies at 298.15 K of lead sesquioxide and red and yellow'
                ' lead monoxide', 'Journal of the American Chemical Society 80'
                ' (1958) 2400-2401', 1958, '10.1021/ja01543a014' )
    compare.export_literature(
        'king1958_pbo_red', kref,
        'Heat capacity Cp of red PbO (litharge, alpha-PbO) per mol of PbO,'
        ' all 29 points measured by adiabatic calorimetry from 53.40 to'
        ' 296.27 K (Table I of the publication, in defined calories of 4.1840'
        ' J, converted). Sample of 407.98 g made by heating PbO2 in vacuo,'
        ' with a small amount of yellow PbO. No uncertainty of Cp is printed.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : ( 2 * cp ).round( 4 )
                             .tolist() } ] )
    ke = king_entropy()['S298.15']
    compare.export_literature(
        'king1958_pbo_red_entropy', kref,
        'Entropy of red PbO (litharge, alpha-PbO) per mol of PbO at 298.15'
        ' K, 15.6(2) cal/(K mol) (Table II of the publication, defined'
        ' calories of 4.1840 J, converted): 13.11 cal/(K mol) from the'
        ' measurements from 51 K, 2.48 from a Debye plus Einstein function'
        ' fitted to them, extrapolated below 51 K.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ],
            's_J_per_K_mol' : [ round( 2 * ke[0], 2 ) ],
            's_err_J_per_K_mol' : [ round( 2 * ke[1], 2 ) ] } ] )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_king( plt )
    plot_msd( plt )
    boher_numbers()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
