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
# without uij, and with the positions of Hann et al. 1985 and of phonondb, or
# the cell of Pathak et al. 2020), distances between the sets of positions,
# Hf-O distances, VDOS curves (of NCrystal 4.4.6, of phonondb and of the
# Materials Project), heat capacity and entropy against Zhou et al. (2011, 2
# to 303 K) and the entropy of Robie and Hemingway (1995) at 298.15 K, msd
# against measured displacements, total cross sections of the file of
# NCrystal 4.4.6, the same with the quick fix and the proposed file, and
# measured total cross sections of Hf against the 1/v absorption. Also a
# check of the uij orientation with independent structure factors, and the
# files for ncrystal-datalib, for the proposed data file as final:
# validation plots, the data of Zhou et al. and of Todd (1953), and the
# displacements of Pathak et al. 2020. Also the heat capacity of Todd
# against Zhou et al. and the curves.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'HfO2'
mpid = 352
el = 'Hf'
elements = ( 'Hf', 'O' )
fractions = { 'Hf' : 1 / 3, 'O' : 2 / 3 }
hall = 81
old_label = 'Whittle et al. 2006'
cifs = ( ( 'COD 9013470 (Ruh and Corfield 1970)', 'cod_9013470.cif' ),
         ( 'COD 1528988 (Whittle et al. 2006)', 'cod_1528988.cif' ),
         ( 'COD 4001331 (Henderson et al. 2007)', 'cod_4001331.cif' ),
         ( 'mp-352 (relaxed)', 'mp-352.cif' ) )
ref_index = 1
bonds = ( ( 'Hf', 'O', 7 ), )
# Uiso (Aa^2) at 295K of Pathak et al. 2020 (Table 2, O: mean of O1 and
# O2), and the one overall Uiso of Ruh and Corfield 1970 (COD 9013470).
# Uiso and uncertainties of Pathak et al. per site (combined and neutron
# refinements), for ncrystal-datalib.
pathak_uiso = { 'combined' : { 'Hf' : ( 0.0066, 0.0002 ),
                               'O1' : ( 0.0099, 0.0004 ),
                               'O2' : ( 0.0074, 0.0003 ) },
                'neutron' : { 'Hf' : ( 0.0063, 0.0021 ),
                              'O1' : ( 0.0090, 0.0005 ),
                              'O2' : ( 0.0073, 0.0004 ) } }
measured = (
    ( compare.measured( 'Pathak 2020, neutron and X-ray (Uiso)' ), 295,
      { 'Hf' : 0.0066, 'O' : ( 0.0099 + 0.0074 ) / 2 } ),
    ( compare.measured( 'Pathak 2020, neutron (Uiso)' ), 295,
      { 'Hf' : 0.0063, 'O' : ( 0.0090 + 0.0073 ) / 2 } ),
    ( compare.measured( 'Ruh 1970, X-ray single crystal (overall Uiso)' ),
      293, { 'Hf' : 0.0057, 'O' : 0.0057 } ) )
OLD = compare.old( 'Ramic (phonondb 2018, OCLIMAX)' )
NEW = compare.proposed( 'phonondb mp-352 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-352 (total DOS)' )
ZHOU = 'Zhou et al. 2011'
# Standard entropy at 298.15K of Robie and Hemingway 1995 (from Pankratz
# 1982, the value of Todd 1953), per mol of atoms.
S298 = 59.3 / 3
# Temperatures (K) of the smoothed values of Zhou et al. compared, and the
# ranges of the measured points averaged.
zhou_at = ( 5, 10, 20, 30, 50, 100, 150, 200, 250, 298.15 )
zhou_ranges = ( ( 1.9, 5 ), ( 5, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 60 ),
                ( 60, 100 ), ( 100, 150 ), ( 150, 200 ), ( 200, 250 ),
                ( 250, 303 ) )
# Todd 1953 (input/todd1953_table1_hfo2.csv and ..._table2.csv): Cp from
# 52 to 298 K and the entropy at 298.16 K, in cal (1 cal = 4.184 J), per
# mol of HfO2. Ranges (K) of his points averaged.
TODD = 'Todd 1953'
CAL = 4.184
todd_ranges = ( ( 50, 70 ), ( 70, 95 ), ( 95, 150 ), ( 150, 200 ),
                ( 200, 250 ), ( 250, 300 ) )
exfor_sets = ( ( '11635007', 'Joki et al. 1961' ),
               ( '12083004', 'Moore 1961' ) )

def files():
    # The file of NCrystal 4.4.6, the same with the quick fix (results/) and
    # the proposed file (output/).
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'quick fix (VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (VDOS of phonondb mp-352)',
               matutils.subdir( 'output' ) / fn ) )

def thermo_files():
    # The data files with different VDOS curves (the quick fix keeps those
    # of NCrystal 4.4.6).
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def cv_s( T ):
    # Harmonic Cv and S per mol of atoms at temperatures T of the data files
    # of thermo_files() and of the total DOS of the Materials Project.
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    out = { lbl : ( compare.cv_file( f, T ), compare.entropy_file( f, T ) )
            for lbl, f in thermo_files() }
    out[MP] = ( np.array( [ compare.cv( Em, gm, t ) for t in T ] ),
                np.array( [ compare.entropy( Em, gm, t ) for t in T ] ) )
    return out

def zhou( n ):
    # Data set n (1: measured Cp, 2: smoothed Cp, 4: smoothed entropy) of
    # the ThermoML file of Zhou et al. 2011: T (K), value and expanded
    # uncertainty (95%), per mol of HfO2.
    return compare.thermoml( 'zhou2011', n )

def csv_rows( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

def todd( smooth = False ):
    # T (K) and Cp (J/(K mol HfO2)) of the measured points of Todd 1953
    # (Table I, with the value at 298.16 K from the smooth curve only if
    # smooth), and the entropies of Table II (J/(K mol HfO2)): extrapolated
    # 0 to 51 K, measured 51 to 298.16 K, total, and the uncertainty of the
    # total.
    r = [ x for x in csv_rows( 'todd1953_table1_hfo2.csv' )
          if smooth or x['parenthesised'] == '0' ]
    T = np.array( [ float( x['T_K'] ) for x in r ] )
    cp = CAL * np.array( [ float( x['Cp_cal_per_deg_mole'] ) for x in r ] )
    s = [ ( CAL * float( x['HfO2_cal_per_deg_mole'] ),
            CAL * float( x['HfO2_uncertainty'] or 0 ) )
          for x in csv_rows( 'todd1953_table2.csv' ) ]
    return T, cp, ( s[0][0], s[1][0], *s[2] )

def zhou_smoothed( t, n = 2 ):
    # Smoothed Cp (n = 2) or entropy (n = 4) of Zhou et al. at temperatures
    # t (monotone cubic interpolation of their table), and its expanded
    # uncertainty, per mol of HfO2.
    from scipy.interpolate import PchipInterpolator
    T, v, u = zhou( n )
    return PchipInterpolator( T, v )( t ), PchipInterpolator( T, u )( t )

def todd_numbers():
    # Todd 1953 against Zhou et al. (smoothed) and the harmonic Cv of the
    # curves: per range of todd_ranges, the mean, smallest and largest
    # relative difference. Also the entropy of both measurements from 0 to
    # 51 K and from 51 to 298.15 K, with that of the curves and our own
    # integration of the Cp of Todd.
    T, cp, ( s_ex, s_meas, s_tot, ds ) = todd()
    zc, zu = zhou_smoothed( T )
    ranges = compare.in_ranges( T, todd_ranges )
    def stats( r ):
        return [ ( r[x].mean(), r[x].min(), r[x].max() ) for x in ranges ]
    pts = cv_s( T )
    out = { 'zhou' : stats( cp / zc - 1 ),
            'unc' : [ ( zu / zc )[x].mean() for x in ranges ],
            'n' : [ int( x.sum() ) for x in ranges ],
            'curves' : { lbl : stats( c / ( cp / 3 ) - 1 )
                         for lbl, ( c, _ ) in pts.items() } }
    Ta, cpa, _ = todd( smooth = True )
    s_int = compare.entropy_of_cp( Ta, cpa )
    zs = zhou_smoothed( np.array( [ 51.0, 298.15 ] ), 4 )[0]
    cs = cv_s( [ 51.0, 298.15 ] )
    out['s'] = {
        TODD : ( s_ex, s_meas, s_tot, ds ),
        # From 52.47 K, with Cp(52.47 K) below (an upper bound of the
        # part from 51 K).
        'own integration of Todd' : ( None, s_int( 298.16 ) - s_int( Ta[0] )
                                      + cpa[0] * np.log( Ta[0] / 51.0 ),
                                      None, None ),
        ZHOU : ( zs[0], zs[1] - zs[0], zs[1], None ) }
    for lbl, ( _, s ) in cs.items():
        out['s'][lbl] = ( 3 * s[0], 3 * ( s[1] - s[0] ), 3 * s[1], None )
    return out

def print_todd():
    n = todd_numbers()
    def fmt( d ):
        return ', '.join( f'{lo:g}-{hi:g} K {spct( m )} ({spct( a )} to'
                          f' {spct( b )})' for ( lo, hi ), ( m, a, b ) in
                          zip( todd_ranges, d, strict = True ) )
    print( f'{TODD} against {ZHOU} (smoothed), Cp/Cp-1 by range (points'
           f' {n["n"]}, uncertainty of {ZHOU} ' + ', '.join(
               pct( u ) for u in n['unc'] ) + '): ' + fmt( n['zhou'] ) )
    for lbl, d in n['curves'].items():
        print( f'{lbl}, Cv/Cp-1 against {TODD}: ' + fmt( d ) )
    for lbl, v in n['s'].items():
        print( f'{lbl}: S [J/(K mol HfO2)] 0-51 K, 51-298.15 K, total, '
               'uncertainty: ' + ', '.join(
                   '-' if x is None else f'{x:.2f}' for x in v ) )

def plot_todd( plt ):
    # Cp of Todd 1953 against the smoothed Cp of Zhou et al. (with its
    # uncertainty), and the harmonic Cv of the curves against Todd.
    T, cp, _ = todd()
    zc = zhou_smoothed( T )[0]
    Tz, cz, _ = zhou( 1 )
    sel = Tz >= 40
    zs = zhou_smoothed( Tz[sel] )[0]
    pts = cv_s( T )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ),
                             layout = 'constrained', sharex = True )
    Tg = np.linspace( 40, 300, 200 )
    zg, ug = zhou_smoothed( Tg )
    axs[0].fill_between( Tg, -100 * ug / zg, 100 * ug / zg, color = '0.85',
                         label = f'uncertainty of {ZHOU} (95%)' )
    meas = compare.measured( f'{TODD} (adiabatic calorimetry)' )
    axs[0].plot( T, 100 * ( cp / zc - 1 ), 'o', ms = 3.5, label = meas,
                 **compare.style( meas ) )
    mz = compare.measured( f'{ZHOU}, measured points' )
    axs[0].plot( Tz[sel], 100 * ( cz[sel] / zs - 1 ), 's', ms = 3,
                 mfc = 'none', color = 'k', label = mz )
    axs[0].set_ylabel( f'Cp / Cp({ZHOU}, smoothed) - 1 [%]' )
    labels = [ OLD, NEW, MP ]
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[1].plot( T, 100 * ( pts[lbl][0] / ( cp / 3 ) - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
    axs[1].set_ylabel( f'Cv / Cp({TODD}) - 1 [%]' )
    for ax in axs:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 40, 305 )
    plots.save( fig, 'todd.svg' )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def without_uij():
    # The new file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'new file without uij', without_uij(), '-.' ),
            ( f'old file, {old_label}', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    out.append( ( 'cell of COD 9013470, positions of Hann 1985 (X-ray)',
                  variant( produce.hann ), '--' ) )
    out.append( ( 'cell of COD 9013470, positions of phonondb (PBEsol)',
                  variant( dft_positions() ), '--' ) )
    out.append( ( 'cell and positions of Pathak 2020',
                  variant( produce.sites, produce.cell_pathak ), '--' ) )
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def dft_positions():
    return { lbl : [ round( x, 4 ) for x in s['position_phonopy'] ]
             for lbl, s in phonondb()['sites'].items() }

def variant( positions, cell = produce.cell ):
    # The new file with other positions (label: x,y,z), optionally another
    # cell, and without uij.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '14:b1' )
    c.set_atomsites( [ ( lbl.rstrip( '12' ), *p )
                       for lbl, p in positions.items() ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def print_shifts():
    # Distances (Aa, in the cell of the file) of other sets of positions to
    # those of the file (Pathak et al. 2020, combined refinement), and the
    # shifts along a, b and c.
    ruh = { 'Hf' : ( 0.2759, 0.0412, 0.2078 ), 'O1' : ( 0.073, 0.346, 0.332 ),
            'O2' : ( 0.446, 0.748, 0.488 ) }
    neutron = { 'Hf' : ( 0.27470, 0.04020, 0.20780 ),
                'O1' : ( 0.0668, 0.3267, 0.3420 ),
                'O2' : ( 0.4519, 0.7551, 0.4844 ) }
    A = compare.lattice( NC.createInfo( str( matutils.subdir( 'results' )
                                             / fn ) ) )
    abc = np.linalg.norm( A, axis = 0 )
    for lbl, pos in ( ( 'Pathak 2020, neutron only', neutron ),
                      ( 'Hann 1985', produce.hann ),
                      ( 'phonondb (PBEsol)', dft_positions() ),
                      ( 'Ruh 1970', ruh ) ):
        txt = []
        for k, p in produce.sites.items():
            d = np.subtract( pos[k], p )
            txt.append( f'{k} {np.linalg.norm( A @ d ):.3f} (along a,b,c '
                        + ' '.join( f'{v:+.3f}' for v in d * abc ) + ')' )
        print( f'Positions of {lbl}, distance to those of the file [Aa]: '
               + ', '.join( txt ) )

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} b={si["b"]:.5g} c={si["c"]:.5g} '
               f'beta={si["beta"]:.5g} V={si["volume"]:.2f}Aa^3, density '
               f'{i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 651 )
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
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of spglib), also with the
    # off-diagonal uij of all O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'input' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **compare.style( OLD ) )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = NEW, **compare.style( NEW ) )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, label = OLD,
                  **compare.style( OLD ) )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, label = NEW, **compare.style( NEW ) )
    axs[-1].plot( 1e3 * Em, gm / 1e3, label = MP, **compare.style( MP ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 1.05e3 * E[ tot_ph > 1e-3 * tot_ph.max() ].max() )
    plots.save( fig, 'vdos.svg' )

def plot_msd():
    # msd of the VDOS curves of the file and of phonondb against the
    # measured Uiso.
    ph = phonondb()['elements']
    review.plot_msd( thermo_files(),
                     elements, measured, ( (
                         compare.candidate( 'phonondb (phonopy)' ), 293,
                         { e : v['msd'] for e, v in ph.items() } ), ) )
    for lbl, t, u in measured:
        for lf, f in thermo_files():
            print( f'{lbl} at {t}K: ' + ', '.join(
                f'{e} {v:.5f} Aa^2 ({v / review.msd_at( f, t )[e]:.2f}x '
                f'the msd of {lf})' for e, v in u.items() ) )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, the same with the
    # quick fix and the proposed file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 771 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', ':', '-' ),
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
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    print( f'mp-{mpid} (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] )
               + ', from per-axis VDOS ' + ' '.join(
                   f'{v["U_from_vdos"]:.5f}' for v in s['axes'] ) )

def plot_absorption( plt ):
    # Measured total cross sections of Hf metal (EXFOR) against the 1/v
    # absorption of NCrystal plus the free scattering cross section of Hf.
    ad = NC.atomDB( el )
    E = np.geomspace( 1e-3, 3.0, 300 )
    sa = ad.captureXS() * np.sqrt( 0.0253 / E )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    ax.plot( E, sa + ad.freeScatteringXS(), 'k-', lw = 1, label = (
        'NCrystal: 1/v absorption + free scattering' ) )
    ax.plot( E, sa, 'k:', lw = 1, label = 'NCrystal: 1/v absorption' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        e, xs, _ = compare.exfor( s )
        sel = e <= E[-1]
        ax.plot( e[sel], xs[sel], 'o', ms = 2, color = f'C{i}',
                 label = f'{lbl}, Hf metal (EXFOR {s})' )
        o = np.argsort( e )
        for e0 in ( 0.0253, 0.1, 0.5 ):
            if e[o][0] <= e0 <= e[o][-1]:
                m = np.interp( np.log( e0 ), np.log( e[o] ), xs[o] )
                nc = ad.captureXS() * np.sqrt( 0.0253 / e0 ) \
                    + ad.freeScatteringXS()
                print( f'EXFOR {s} at {e0}eV: {m:.1f} barn, NCrystal 1/v '
                       f'absorption + free scattering {nc:.1f} barn' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( f'Total cross section [barn/{el}]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'absorption.svg' )

def numbers():
    # Per curve set of cv_s(): Cv/Cp-1 and S/S-1 against the smoothed values
    # of Zhou et al. at the temperatures of zhou_at, with their relative
    # uncertainties, the mean Cv/Cp-1 over the measured points in the
    # ranges of zhou_ranges (with the mean relative uncertainty), and S/S-1
    # against Robie and Hemingway at 298.15 K, with the relative change of
    # the phonon energies it implies.
    Tg, cpg, ug = zhou( 2 )
    Ts, Sg, usg = zhou( 4 )
    assert np.array_equal( Tg, Ts )
    at = [ int( np.argmin( abs( Tg - t ) ) ) for t in zhou_at ]
    t, cp, u = zhou( 1 )
    ranges = compare.in_ranges( t, zhou_ranges )
    cs_at, cs_pts = cv_s( Tg[at] ), cv_s( t )
    cs_rh = cv_s( [ 298.15 ] )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    ds = { lbl : compare.softening_file( f, [ 298.15 ], [ S298 ] )[0]
           for lbl, f in thermo_files() }
    ds[MP] = compare.softening( Em, gm, [ 298.15 ], [ S298 ] )[0]
    out = {}
    for lbl, ( c, s ) in cs_at.items():
        r = cs_pts[lbl][0] / ( cp / 3 ) - 1
        out[lbl] = { 'cv' : c / ( cpg[at] / 3 ) - 1,
                     's' : s / ( Sg[at] / 3 ) - 1,
                     'raw' : [ r[x].mean() for x in ranges ],
                     'rh' : cs_rh[lbl][1][0] / S298 - 1,
                     's298' : 3 * cs_rh[lbl][1][0], 'ds298' : ds[lbl] }
    unc = { 'cv' : ug[at] / cpg[at], 's' : usg[at] / Sg[at],
            'raw' : [ ( u / cp )[x].mean() for x in ranges ] }
    return out, unc

def plot_zhou( plt ):
    # Cv of the curves against the Cp measured by Zhou et al. (below 120 K),
    # Cv/Cp-1 at the measured points with the uncertainty of Cp (band), and
    # the harmonic entropy against the smoothed entropy of Zhou et al. (and
    # the entropy of Robie and Hemingway at 298.15 K), per mol of atoms.
    T, cp, u = zhou( 1 )
    Ts, S, us = zhou( 4 )
    sel = Ts >= 5
    Ts, S, us = Ts[sel], S[sel], us[sel]
    Tc = np.linspace( 2, 120, 300 )
    curves = cv_s( Tc )
    pts = cv_s( T )
    ent = cv_s( Ts )
    rh = cv_s( [ 298.15 ] )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    labels = [ OLD, NEW, MP ]
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[0].plot( Tc, curves[lbl][0], label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( pts[lbl][0] / ( cp / 3 ) - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[2].plot( Ts, 100 * ( ent[lbl][1] / ( S / 3 ) - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[2].plot( [ 298.15 ], [ 100 * ( rh[lbl][1][0] / S298 - 1 ) ], 's',
                     ms = 5, mfc = 'none', color = st['color'] )
    meas = compare.measured( f'{ZHOU} (relaxation calorimetry)' )
    lo = T <= 120
    axs[0].errorbar( T[lo], cp[lo] / 3, u[lo] / 3, fmt = 'o', ms = 2.5,
                     label = f'Cp, {meas}', **compare.style( meas ) )
    axs[1].fill_between( T, -100 * u / cp, 100 * u / cp, color = '0.85',
                         label = f'uncertainty of {ZHOU} (95%)' )
    axs[2].fill_between( Ts, -100 * us / S, 100 * us / S, color = '0.85',
                         label = f'uncertainty of {ZHOU} (95%)' )
    axs[2].plot( [], [], 's', ms = 5, mfc = 'none', color = 'k', label = (
        'against Robie and Hemingway 1995 (298.15 K)' ) )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    for ax, lim in zip( axs[1:], ( ( -40, 35 ), ( -10, 30 ) ), strict = True ):
        ax.set_xscale( 'log' )
        ax.set_xlim( 1.8, 330 )
        ax.set_ylim( *lim )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'zhou.svg' )

# Zhou et al. 2011: coefficients of their fit gamma T + B3 T^3 + B5 T^5 of
# the measured Cp from 1.9 to 7.5 K (Table 2, p. 971, J/(K^n+1 mol HfO2),
# printed in rows labelled 1, 2, 3), the thermal expansion coefficient and
# bulk modulus at room temperature they quote (p. 972), and their stated
# accuracy of Cp (p. 972: 5% below 20 K, 1% above).
zhou_fit = { 'gamma' : 7.92544176562681e-05, 'B3' : 6.15005467469311e-05,
             'B5' : -2.12410765654332e-08 }
zhou_alpha, zhou_bulk = 4.4e-6, 233.1e9
zhou_accuracy = ( 0.05, 0.01 )

def low_t_numbers():
    # The mean Cv/(Cp - gamma T) - 1 of phonondb from 1.9 to 5 and 5 to 10 K
    # (Cp less the linear term of the fit of Zhou et al.), the Debye
    # temperatures at 0 K of their T^3 term and of the curves, and Cp - Cv
    # at 298.15 K over Cp, from the expansion and bulk modulus they quote.
    T, cp, _ = zhou( 1 )
    g = zhou_fit['gamma']
    ranges = compare.in_ranges( T, zhou_ranges[:2] )
    out = { 'gamma_all' : {}, 'theta' : {} }
    for lbl, ( c, _ ) in cv_s( T ).items():
        r = c / ( ( cp - g * T ) / 3 ) - 1
        out['gamma_all'][lbl] = [ float( r[x].mean() ) for x in ranges ]
    out['gamma'] = out['gamma_all'][NEW]
    out['theta'][ZHOU] = compare.debye_from_t3( zhou_fit['B3'], 3 )
    for lbl, f in thermo_files():
        out['theta'][lbl] = compare.debye_from_t3(
            compare.cv_file( f, [ 1.0 ] )[0] )
    f = thermo_files()[1][1]
    out['cpcv298'] = float( 3 * compare.cp_minus_cv(
        f, 298.15, 3 * zhou_alpha, zhou_bulk ) / zhou_smoothed( 298.15 )[0] )
    return out

def print_low_t():
    # The linear term of the fit of Zhou et al. against their Cp, the
    # harmonic Cv against Cp less that term, the Debye temperatures at 0 K
    # of their T^3 term and of the curves, Cp - Cv from the expansion and
    # bulk modulus they quote, and the weight of the Hf curves at low
    # energies.
    T, cp, _ = zhou( 1 )
    g = zhou_fit['gamma']
    print( f'{ZHOU}: gamma T / Cp at ' + ', '.join(
        f'{t:g} K {100 * g * t / c:.1f}%' for t, c in zip( T, cp,
                                                         strict = True )
        if t < 11 ) )
    fit = g * T + zhou_fit['B3'] * T**3 + zhou_fit['B5'] * T**5
    lo = T < 7.5
    print( f'{ZHOU}: fit of Table 2 (powers 1, 3, 5) against the measured Cp'
           f' below 7.5 K: {100 * ( fit[lo] / cp[lo] - 1 ).min():+.1f} to'
           f' {100 * ( fit[lo] / cp[lo] - 1 ).max():+.1f}%' )
    n = low_t_numbers()
    for lbl, r in n['gamma_all'].items():
        print( f'{lbl}: mean Cv/(Cp - gamma T) - 1 ' + ', '.join(
            f'{a:g}-{b:g} K {spct( x )}' for ( a, b ), x in zip(
                zhou_ranges[:2], r, strict = True ) ) )
    print( 'Debye temperature at 0 K: ' + ', '.join(
        f'{lbl} {v:.0f} K' for lbl, v in n['theta'].items() ) )
    f = thermo_files()[1][1]
    Tc = np.array( [ 100.0, 190.0, 298.15 ] )
    zc = zhou_smoothed( Tc )[0]
    d = 3 * compare.cp_minus_cv( f, Tc, 3 * zhou_alpha, zhou_bulk )
    print( 'Cp - Cv (T V (3 alpha)^2 B, alpha and B quoted by Zhou et al.) at'
           ' ' + ', '.join( f'{t:g} K {x:.3f} J/(K mol HfO2) ({pct( x / c )}'
                            ' of Cp)' for t, x, c in zip( Tc, d, zc,
                                                          strict = True ) )
           + f'; T V alpha^2 B at 190 K {d[1] / 9:.4f}' )
    def weight( en, g, lo, hi ):
        sel = ( en >= lo ) & ( en <= hi )
        return np.trapezoid( g[sel], en[sel] )
    for lbl, f in thermo_files():
        E, gh = compare.full_vdos( f, 'Hf' )
        print( f'{lbl}, Hf curve: weight from 6.75 to 15 meV'
               f' {pct( weight( E, gh, 0.00675, 0.015 ) )}, below 10 meV'
               f' {pct( weight( E, gh, 0.0, 0.010 ) )}' )

def print_numbers():
    n, unc = numbers()
    for lbl, d in n.items():
        print( f'{lbl}, against {ZHOU} (smoothed):' )
        for k, t in enumerate( zhou_at ):
            print( f'  {t:g} K: Cv/Cp-1 {spct( d["cv"][k] )} (uncertainty'
                   f' {pct( unc["cv"][k] )}), S/S-1 {spct( d["s"][k] )}'
                   f' ({pct( unc["s"][k] )})' )
        print( '  mean Cv/Cp-1 over the measured points: ' + ', '.join(
            f'{lo:g}-{hi:g} K {spct( x )} ({pct( e )})' for ( lo, hi ), x, e
            in zip( zhou_ranges, d['raw'], unc['raw'], strict = True ) ) )
        print( f'  S at 298.15K {d["s298"]:.2f} J/(K mol), against Robie and'
               f' Hemingway {spct( d["rh"] )}, phonon energies from their'
               f' entropy {implied( d["ds298"] )} those of the'
               ' curves' )

# Files for ncrystal-datalib (the validation page of the data file).

todd_ref = { 'authors' : [ 'S.S.Todd' ], 'title' : 'Heat capacities at low'
             ' temperatures and entropies at 298.16 K. of hafnium dioxide and'
             ' hafnium tetrachloride', 'publication' : 'Journal of the'
             ' American Chemical Society 75 (1953) 3035-3036', 'year' : 1953,
             'doi' : '10.1021/ja01108a520' }
pathak_ref = { 'authors' : [ 'S.Pathak', 'P.Das', 'T.Das', 'G.Mandal',
                             'B.Joseph', 'M.Sahu', 'S.D.Kaushik',
                             'V.Siruguri' ],
               'title' : 'Crystal structure of monoclinic hafnia (HfO2)'
               ' revisited with synchrotron X-ray, neutron diffraction and'
               ' first-principles calculations', 'publication' :
               'Acta Crystallographica C76 (2020) 1034', 'year' : 2020,
               'doi' : '10.1107/S2053229620013960' }
pathak_how = {
    'combined' : 'the combined Rietveld refinement of synchrotron X-ray'
    ' (0.5007 Aa) and neutron (1.48 Aa) powder diffraction data at 295 K',
    'neutron' : 'the Rietveld refinement of the neutron (1.48 Aa) powder'
    ' diffraction data alone at 295 K' }

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def rel( x, y ):
    return f'{100 * ( x / y - 1 ):+.0f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def implied( d ):
    # How the phonon energies implied by an entropy compare with those of
    # the curves, from their relative change d (compare.softening).
    return f'{pct( d )} {"above" if d > 0 else "below"}'

def pathak_msd( key, e ):
    # Uiso of Pathak et al. of element e (O: mean of the two sites, both of
    # multiplicity 4) and its uncertainty.
    d = pathak_uiso[key]
    if e == el:
        return d[el]
    ( u1, e1 ), ( u2, e2 ) = d['O1'], d['O2']
    return ( u1 + u2 ) / 2, float( np.hypot( e1, e2 ) / 2 )

def validation():
    n, unc = numbers()
    new, old = n[NEW], n[OLD]
    i = { t : k for k, t in enumerate( zhou_at ) }
    j = { r : k for k, r in enumerate( zhou_ranges ) }
    cv3 = lambda d: ', '.join( pct( d['cv'][i[t]] ) # noqa: E731
                                for t in ( 20, 50, 100 ) )
    raw = lambda d, r: spct( d['raw'][j[r]] ) # noqa: E731
    lo, mid = ( 5, 10 ), ( 10, 20 )
    tn = todd_numbers()
    tz = tn['zhou']
    st = tn['s']
    def tr( d, k ):
        # Mean of range k of todd_ranges, as a signed percentage.
        return spct( d[k][0] )
    low = low_t_numbers()
    cp_comment = (
        f'{ZHOU} (relaxation calorimetry of a 99.95% powder, accuracy'
        f' {100 * zhou_accuracy[0]:.0f}% below 20 K and'
        f' {100 * zhou_accuracy[1]:.0f}%'
        ' above as stated by the authors, shown with the uncertainties of'
        ' 95% evaluated by NIST TRC: 10% below 20 K, 2% above). The'
        f' harmonic Cv of {fn} (phonondb mp-{mpid}) is'
        f' {", ".join( spct( new["cv"][i[t]] ) for t in ( 20, 50, 100 ) )}'
        ' from the measured Cp at 20, 50 and 100 K, and'
        f' {raw( new, ( 20, 30 ) )} and {raw( new, ( 30, 60 ) )} on average'
        ' over the measured points from 20 to 30 and 30 to 60 K, about'
        ' three times the stated accuracy: its phonons of roughly 5 to 25 meV'
        ' are too soft (Cv can not exceed Cp, so the excess is a lower bound'
        ' of the error). The curves made with'
        f' OCLIMAX from the 2018 version of phonondb mp-{mpid} are much'
        f' softer: {cv3( old )} above, and {raw( old, lo )} and'
        f' {raw( old, mid )} on average over the measured points from 5 to 10'
        ' and 10 to 20 K, where their grid starts (6.75 meV) with too much'
        ' weight. Below 10 K the Cv of phonondb is below the measured Cp'
        f' ({raw( new, ( 1.9, 5 ) )} from 1.9 to 5 K, {raw( new, lo )} from 5'
        f' to 10 K, {spct( low["gamma"][0] )} and {spct( low["gamma"][1] )}'
        ' against Cp less the linear term of the fit of Zhou et al.),'
        ' beyond the stated accuracy: its acoustic slopes are too stiff'
        f' (Debye temperature at 0 K {low["theta"][NEW]:.0f} K, against'
        f' {low["theta"][ZHOU]:.0f} K from the T^3 term of Zhou et al.). Cp'
        ' is tiny there (below 0.06 J/(K mol HfO2)).'
        ' From about 200 K both Cv lie below Cp'
        f' ({spct( new["cv"][i[298.15]] )} and'
        f' {spct( old["cv"][i[298.15]] )} at 298.15 K), more than Cp - Cv'
        f' from the expansion and bulk modulus quoted by {ZHOU}'
        f' ({pct( low["cpcv298"] )}). Also shown: the'
        f' adiabatic calorimetry of {TODD} (52 to 296 K, sample with 1.66%'
        ' ZrO2, corrected for it), on average'
        f' {pct( tz[0][0] )} above the smoothed Cp of {ZHOU} from 50 to 70 K,'
        f' {pct( tz[2][0] )} from 95 to 150 K and {pct( tz[5][0] )} from 250'
        ' to 300'
        ' K, beyond the uncertainties. The two measurements disagree: the'
        f' harmonic Cv of {fn} is {tr( tn["curves"][NEW], 0 )},'
        f' {tr( tn["curves"][NEW], 2 )} and {tr( tn["curves"][NEW], 5 )}'
        f' from the Cp of {TODD} in the same ranges. At 298.15 K the high'
        ' temperature enthalpies of Orr 1953 (same material as Todd),'
        f' extrapolated by {ZHOU}, lie between the two (Todd 1.80% above,'
        f' {ZHOU} 2.11% below). {ZHOU} are preferred'
        ' (see the entropy plot). The plot ends with the measurements, at'
        ' 310 K. No measured Cp of HfO2 above 300 K is among the data used.' )
    s_comment = (
        f'{ZHOU} (smoothed, from 5 K) and {TODD} ({st[TODD][2]:.2f} J/(K mol)'
        f' at 298.16 K, uncertainty {st[TODD][3]:.2f}, the value taken by'
        ' Robie and Hemingway 1995: the part from 0 to 51 K,'
        f' {st[TODD][0]:.2f} J/(K mol), is extrapolated with Debye and'
        ' Einstein functions, that from 51 to 298.16 K measured by adiabatic'
        ' calorimetry). The harmonic entropy of'
        f' {fn} is {spct( new["s"][i[50]] )}, {spct( new["s"][i[100]] )} and'
        f' {spct( new["s"][i[298.15]] )} from that of {ZHOU} at 50, 100 and'
        ' 298.15 K (uncertainties'
        f' {", ".join( pct( unc["s"][i[t]] ) for t in ( 50, 100, 298.15 ) )}),'
        ' that of the curves made with OCLIMAX from the 2018 version of'
        f' phonondb mp-{mpid} {spct( old["s"][i[50]] )},'
        f' {spct( old["s"][i[100]] )} and {spct( old["s"][i[298.15]] )}. At'
        f' 298.15 K {ZHOU} give {st[ZHOU][2]:.2f} J/(K mol), against which'
        f' {TODD} is {spct( st[TODD][2] / st[ZHOU][2] - 1 )}: his'
        f' extrapolation from 0 to 51 K is'
        f' {pct( st[TODD][0] / st[ZHOU][0] - 1 )} above what {ZHOU}'
        f' measured there, and his measured part from 51 to 298.15 K'
        f' {spct( st[TODD][1] / st[ZHOU][1] - 1 )}. {fn} is'
        f' {spct( st[NEW][2] / st[TODD][2] - 1 )} from {TODD}. The value of'
        f' {ZHOU} is preferred: it is measured down to 2 K, and phonondb'
        ' gives an entropy 2.0% above the measured one for the isostructural'
        ' ZrO2 (NIST-JANAF), consistent with it but not with a value'
        f' {pct( st[TODD][2] / st[ZHOU][2] - 1 )} higher.' )
    msd = [ review.msd_at( f, 295 ) for _, f in thermo_files() ]
    msd_comments = {}
    for e in elements:
        ( u, du ), ( un, dun ) = ( pathak_msd( k, e )
                                   for k in ( 'combined', 'neutron' ) )
        what = ( f'Uiso of {e}' if e == el else 'Mean Uiso of the two O'
                 ' sites (both of multiplicity 4)' )
        msd_comments[e] = (
            f'{what} of Pathak et al. 2020, from the combined Rietveld'
            ' refinement of synchrotron X-ray and neutron powder data at 295'
            f' K: {u:.4g} Aa^2 (uncertainty {du:.2g}), and from the neutron'
            f' data alone (shown on request) {un:.4g} ({dun:.2g}). {fn} gives'
            f' {msd[1][e]:.5f} Aa^2 at 295 K ({rel( msd[1][e], u )} from the'
            ' combined value), the curves made with OCLIMAX from the 2018'
            f' version of phonondb mp-{mpid} {msd[0][e]:.5f}'
            f' ({rel( msd[0][e], u )}). Refinements of this strongly'
            ' absorbing powder scatter widely (synchrotron data alone: Hf'
            ' 0.0049(7) Aa^2), so these values do not decide between the'
            ' curves.' )
    no_vdos = ( f'No measured phonon spectrum of {name} is among the data'
                ' used.' )
    lo = name.lower()
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comments[e] )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "pathak2020_{lo}_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "pathak2020_{lo}_{e.lower()}_neutron"
element = "{e}"
note = "neutron data alone"
extra = true

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of Zhou et al. 2011 and of Todd 1953, and the displacements from powder
# diffraction.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 310

[[plot.data]]
literature = "zhou2011_{lo}"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "todd1953_{lo}"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 310

[[plot.data]]
literature = "zhou2011_{lo}_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "todd1953_{lo}_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}
'''

def export_pathak():
    for key, suffix in ( ( 'combined', '' ), ( 'neutron', '_neutron' ) ):
        for e in elements:
            u, du = pathak_msd( key, e )
            what = ( f'Uiso of {e}' if e == el else 'Mean of the Uiso of the'
                     ' two O sites (both of multiplicity 4, uncertainties'
                     ' combined in quadrature)' )
            compare.export_literature(
                f'pathak2020_{name.lower()}_{e.lower()}{suffix}', pathak_ref,
                f'{what} in monoclinic {name}, from {pathak_how[key]}, Table'
                ' 2 of the publication.', 'msd',
                [ { 'temperatures_K' : [ 295.0 ],
                    'msd_AA2' : [ round( u, 6 ) ],
                    'msd_err_AA2' : [ round( du, 6 ) ] } ] )

zhou_ref = { 'authors' : [ 'W.Zhou', 'Q.Shi', 'B.F.Woodfield', 'A.Navrotsky' ],
             'title' : 'Heat capacity of hafnia at low temperature',
             'publication' : 'The Journal of Chemical Thermodynamics 43'
             ' (2011) 970-973', 'year' : 2011,
             'doi' : '10.1016/j.jct.2011.02.002' }
zhou_src = ( f' of monoclinic {name} (99.95%, purity stated by the supplier)'
             f' per mol of {name}, measured by relaxation calorimetry (PPMS),'
             ' from the ThermoML file of the publication in the ThermoML'
             ' archive of NIST TRC (https://trc.nist.gov/ThermoML/'
             '10.1016/j.jct.2011.02.002.json), with the expanded'
             ' uncertainties (95%) evaluated there.' )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Zhou et al. 2011 and Todd 1953, and the
    # displacements of Pathak et al. 2020.
    compare.export_validation( fn, validation() )
    lo = name.lower()
    T, cp, u = zhou( 1 )
    compare.export_literature(
        f'zhou2011_{lo}', zhou_ref, 'Heat capacity Cp' + zhou_src + ' All'
        f' measured points (data set 1), {T[0]:g} to {T[-1]:g} K.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
                             'cp_err_J_per_K_mol' : u } ] )
    Ts, S, us = zhou( 4 )
    sel = Ts >= 5
    compare.export_literature(
        f'zhou2011_{lo}_entropy', zhou_ref, 'Entropy' + zhou_src + ' The'
        ' smoothed values (data set 4, from a fit of the measured Cp) from 5'
        ' to 298.15 K.', 'entropy',
        [ { 'temperatures_K' : Ts[sel], 's_J_per_K_mol' : S[sel],
            's_err_J_per_K_mol' : us[sel] } ] )
    T, cp, ( s_ex, s_meas, s_tot, ds ) = todd()
    todd_src = ( f' of monoclinic {name} per mol of {name}, from adiabatic'
                 ' calorimetry of 339.96 g from the Bureau of Mines (Albany,'
                 ' Oregon) with 1.66% ZrO2 and 0.37% other impurities, the'
                 ' results corrected for the ZrO2 content (0.09 to 0.99% of'
                 ' Cp).' )
    compare.export_literature(
        f'todd1953_{lo}', todd_ref, 'Heat capacity Cp' + todd_src + ' All'
        f' measured points, {T[0]:g} to {T[-1]:g} K, Table I of the'
        ' publication (cal/(deg mol) times 4.184).', 'heat_capacity',
        [ { 'temperatures_K' : T,
            'cp_J_per_K_mol' : [ float( f'{x:.5g}' ) for x in cp ] } ] )
    compare.export_literature(
        f'todd1953_{lo}_entropy', todd_ref, 'Entropy at 298.16 K'
        + todd_src + f' Table II of the publication: {s_meas:.2f} J/(K mol)'
        ' integrated from the measured Cp from 51 to 298.16 K, and'
        f' {s_ex:.2f} J/(K mol) from 0 to 51 K extrapolated with Debye and'
        ' Einstein functions fitted to the measured Cp. Robie and'
        ' Hemingway, U.S. Geol. Surv. Bull. 2131 (1995), give the same'
        ' value (59.3(4) J/(K mol)).', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ],
            's_J_per_K_mol' : [ round( s_tot, 2 ) ],
            's_err_J_per_K_mol' : [ round( ds, 2 ) ] } ] )
    export_pathak()

def main():
    plt = plots.plt()
    structs = structures()
    print_shifts()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_zhou( plt )
    print_numbers()
    print_low_t()
    plot_todd( plt )
    print_todd()
    plot_msd()
    plot_xs( plt )
    plot_absorption( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
