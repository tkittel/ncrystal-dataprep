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
# without uij), Zr-O distances, VDOS curves (of NCrystal 4.4.6, of phonondb
# and of the Materials Project), heat capacity and entropy against NIST-JANAF
# from 100 to 1000 K, and below 300 K against the calorimetry of Tojo et al.
# (1999), with the fit of Kelley (1944) quoted by NIST-JANAF, msd against
# the measured displacements, and total cross sections of the file of
# NCrystal 4.4.6, the same with the quick fix and the proposed file. Also a
# check of the uij orientation with independent structure factors, and the
# files for ncrystal-datalib, for the proposed data file as final:
# validation plots, the heat capacity and entropy of Tojo et al. 1999 and of
# NIST-JANAF, and the displacements of Howard et al. 1988.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'ZrO2'
mpid = 2858
janaf_table = 'O-052'
elements = ( 'Zr', 'O' )
fractions = { 'Zr' : 1 / 3, 'O' : 2 / 3 }
hall = 81
old_label = 'Whittle et al. 2006'
cifs = ( ( 'COD 9016714 (Howard et al. 1988, neutron)', 'cod_9016714.cif' ),
         ( 'COD 1528984 (Whittle et al. 2006)', 'cod_1528984.cif' ),
         ( 'COD 2300296 (Suzuki-Muresan et al. 2010)', 'cod_2300296.cif' ),
         ( 'mp-2858 (relaxed)', 'mp-2858.cif' ) )
# COD 9007485 (Smith and Newkirk 1965) is left out: NCrystal refuses its uij
# of Zr, which are not positive definite.
ref_index = 3
bonds = ( ( 'Zr', 'O', 7 ), )
# Uiso of Howard et al. (O: mean of O1 and O2).
measured = ( ( compare.measured( 'Howard 1988, neutron powder (Uiso)' ), 295,
               { 'Zr' : 0.00418, 'O' : 0.00640 } ), )
OLD = compare.old( 'Ramic (phonondb 2018, OCLIMAX)' )
NEW = compare.proposed( 'phonondb mp-2858 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-2858 (total DOS)' )
TOJO = 'Tojo et al. 1999'
# Tojo et al. (1999) measured Cp of pure monoclinic ZrO2 by adiabatic
# calorimetry from 14.3 to 300.9 K (Table 1, ITS-90, standard deviation
# within 0.3% at 50 K and 0.1% above 100 K, none stated below), and give
# smoothed functions from 15 K (Table 3, below 13 K extrapolated).
tojo_at = ( 15, 20, 30, 50, 100, 150, 200, 250, 298.15 )
tojo_ranges = ( ( 14, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ),
                ( 100, 200 ), ( 200, 301 ) )
KELLEY = 'Kelley 1944'
# Kelley (1944) measured Cp by adiabatic calorimetry from 54.3 to 295 K.
# NIST-JANAF (text of table O-052) takes its values below 298.15 K from
# there, and quotes the Debye and Einstein functions fitted by Kelley,
# D(345/T) + E(513/T) + E(861/T) (each for 3 degrees of freedom, per mol of
# ZrO2).
kelley_theta = ( 345.0, 513.0, 861.0 )
kelley_range = ( 54.3, 295.0 )

def files():
    # The file of NCrystal 4.4.6, the same with the quick fix (results/) and
    # the proposed file (output/).
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'quick fix (VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (VDOS of phonondb mp-2858)',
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

def kelley_cp( T ):
    # Cp of the fit of Kelley (per mol of ZrO2) at temperatures T.
    def debye( x ):
        t = np.linspace( 1e-9, x, 4001 )
        return 3 / x**3 * np.trapezoid( t**4 * np.exp( t )
                                        / np.expm1( t )**2, t )
    def einstein( x ):
        return x * x * np.exp( x ) / np.expm1( x )**2
    d, e1, e2 = kelley_theta
    return np.array( [ 3 * compare.R * ( debye( d / t ) + einstein( e1 / t )
                                         + einstein( e2 / t ) )
                       for t in T ] )

def janaf_low():
    # Temperatures, Cp and S of NIST-JANAF from 100 to 298.15 K (from the
    # measurements of Kelley), per mol of ZrO2.
    return compare.janaf( janaf_table, tmin = 100, tmax = 298.15 )

def read_table( name ):
    # The columns of a CSV file of input/ (after the comments and the line
    # of column names).
    lines = [ x for x in ( matutils.subdir( 'input' ) / name )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    return np.array( [ [ float( v ) for v in x.split( ',' ) ]
                       for x in lines[1:] ] ).T

def tojo():
    # T (K) and Cp (J/(K mol ZrO2)) measured by Tojo et al. (Table 1).
    return read_table( 'tojo1999_table1.csv' )

def tojo_smoothed():
    # T (K), Cp and S (per mol of ZrO2) of Table 3 of Tojo et al.
    T, cp, _, S, _ = read_table( 'tojo1999_table3.csv' )
    return T, cp, S

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

def cell_matrix( a, b, c, beta ):
    # Lattice vectors (columns, Aa) of a monoclinic cell (unique axis b).
    be = np.radians( beta )
    return np.array( [ [ a, 0, c * np.cos( be ) ], [ 0, b, 0 ],
                       [ 0, 0, c * np.sin( be ) ] ] )

def cartesian( u, A, beta = False ):
    # Cartesian U (Aa^2) of uij (U11, U22, U33, U12, U13, U23) in the CIF
    # convention, or of beta_ij (exp(-sum beta_ij h_i h_j), each off-diagonal
    # term counted twice), in the cell of lattice vectors A.
    u11, u22, u33, u12, u13, u23 = u
    m = np.array( [ [ u11, u12, u13 ], [ u12, u22, u23 ], [ u13, u23, u33 ] ] )
    n = np.linalg.norm( np.linalg.inv( A ), axis = 1 ) # a*, b*, c*
    if beta:
        m = m / ( 2 * np.pi**2 ) / np.outer( n, n )
    N = np.diag( n )
    return A @ N @ m @ N @ A.T

def phonondb_axes():
    # Principal msd (ascending) and axes (columns) of the uij of phonondb at
    # 293 K, by site.
    ph = phonondb()
    A = np.array( ph['cell'] ).T
    return { s : np.linalg.eigh( cartesian( v['uij'], A ) )
             for s, v in ph['sites'].items() }

def boysen_mono():
    # Monoclinic ZrO2 of Boysen et al. 1991 (neutron powder diffraction on
    # cooling from the tetragonal phase, 1270 to 1100 K, and at 300 K after
    # the transformation, deposited supplement): {site: [(T, principal msd
    # ascending, axes, B, B_err)]}. The Ueq of the beta_ij reproduce the
    # printed B.
    lat = { r['T'] : cell_matrix( *( float( r[k] ) for k in
                                     ( 'a', 'b', 'c', 'beta' ) ) )
            for r in read_csv( 'boysen1991_lattice_monoclinic.csv' ) }
    b = { ( r['site'], r['T'] ) : ( float( r['B'] ), float( r['B_sd'] ) )
          for r in read_csv( 'boysen1991_positions_monoclinic.csv' ) }
    res = {}
    for r in read_csv( 'boysen1991_tempfactors_monoclinic.csv' ):
        u = [ float( r[k] ) for k in ( 'B11', 'B22', 'B33', 'B12', 'B13',
                                       'B23' ) ]
        w, v = np.linalg.eigh( cartesian( u, lat[r['T']], beta = True ) )
        res.setdefault( r['site'], [] ).append(
            ( float( r['T'] ), w, v, *b[( r['site'], r['T'] )] ) )
    return { k : sorted( v, key = lambda x : x[0] ) for k, v in res.items() }

def ueq_by_element( rows_by_site ):
    # {T: {element: Ueq}} from {site: [(T, ..., B, B_err)]}, O the mean of O1
    # and O2 (both of multiplicity 4).
    res = {}
    for site, rows in rows_by_site.items():
        for t, *_, bb, _ in rows:
            res.setdefault( t, {} ).setdefault( site.rstrip( '12' ),
                                                [] ).append( bb )
    return { t : { e : float( np.mean( v ) ) / ( 8 * np.pi**2 )
                   for e, v in d.items() } for t, d in res.items() }

def frey_rt():
    # Ueq by element of Frey et al. 1990 at room temperature (293 K in the
    # listings, after the heating run), from the printed B.
    rows = { r['site'] : [ ( 293.0, float( r['B'] ), float( r['B_sd'] ) ) ]
             for r in read_csv( 'frey1990_positions_monoclinic.csv' )
             if r['T_listing_K'] == '293' }
    return ueq_by_element( rows )[293.0]

def axis_angle( v1, v2 ):
    return float( np.degrees( np.arccos( min( 1.0, abs( v1 @ v2 ) ) ) ) )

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
    # The proposed file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the proposed file, that of
    # NCrystal 4.4.6 and the CIF files, all with the dynamics of the
    # proposed file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'proposed file', new, '-' ),
            ( 'proposed file without uij', without_uij(), '-.' ),
            ( f'NCrystal 4.4.6, {old_label}',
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
    # Structure factors of the proposed file against an independent sum over
    # the listed sites and uij (operations of spglib), also with the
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

T_BOYSEN_MAX = 1200 # above, the monoclinic phase is the minority (on cooling)

def measured_more():
    # Ueq by element of Boysen et al. 1991 (300 K and the lowest high
    # temperature, 1100 K) and of Frey et al. 1990 (room temperature), for
    # the msd plot.
    ue = ueq_by_element( boysen_mono() )
    return ( ( compare.measured( 'Boysen 1991, neutron powder, after the'
                                 ' transformation' ), 300, ue[300.0] ),
             ( compare.measured( 'Frey 1990, neutron powder, after heating' ),
               293, frey_rt() ),
             ( compare.measured( 'Boysen 1991, on cooling' ), 1100,
               ue[1100.0] ) )

def plot_msd():
    # msd of the VDOS curves of the file and of phonondb against the
    # measured Uiso.
    ph = phonondb()['elements']
    review.plot_msd( thermo_files(),
                     elements, measured + measured_more(), tmax = 1200,
                     calculated = ( (
                         compare.candidate( 'phonondb (phonopy)' ), 293,
                         { e : v['msd'] for e, v in ph.items() } ), ) )
    for lbl, t, u in measured + measured_more():
        for lf, f in thermo_files():
            print( f'{lbl} at {t}K: ' + ', '.join(
                f'{e} {v:.5f} Aa^2 ({v / review.msd_at( f, t )[e]:.2f}x '
                f'the msd of {lf})' for e, v in u.items() ) )

def print_shapes():
    # Principal msd, anisotropy, and the angle of the largest (O2: smallest)
    # axis to that of phonondb, of Boysen et al. 1991 against phonondb.
    ref = phonondb_axes()
    for site, ( w, _ ) in ref.items():
        print( f'phonondb {site} at 293 K: principal msd'
               f' {" ".join( f"{x:.5f}" for x in w )}, anisotropy'
               f' {matutils.anisotropy( w ):.2f}' )
    for site, rows in boysen_mono().items():
        k = 0 if site == 'O2' else -1
        for t, w, v, bb, _ in rows:
            print( f'Boysen et al. 1991, {site} at {t:g} K: principal msd'
                   f' {" ".join( f"{x:.5f}" for x in w )}, Ueq {w.mean():.5f}'
                   f' (B/(8 pi^2) {bb / ( 8 * np.pi**2 ):.5f}), anisotropy'
                   f' {matutils.anisotropy( w ):.2f}, angle of the'
                   f' {"smallest" if k == 0 else "largest"} axis to phonondb'
                   f' {axis_angle( v[:, k], ref[site][1][:, k] ):.0f} deg' )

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
    print_xs()

def print_xs():
    # Relative change of the total cross section at 293.15 K from the quick
    # fix (VDOS of NCrystal 4.4.6) to the proposed file, in bands of
    # wavelength.
    a, b = ( f for _, f in files()[1:] )
    for cfg, what in ( ( '', 'polycrystal' ),
                       ( ';bragg=0', 'without Bragg scattering' ) ):
        for lo, hi in ( ( 1, 2 ), ( 4, 6 ), ( 8, 12 ) ):
            wl = np.linspace( lo, hi, 201 )
            xa, xb = ( compare.total_xs( NC.load(
                f'{f};temp=293.15K{cfg}' ), wl ) for f in ( a, b ) )
            print( f'Total cross section at 293.15K, {what}, {lo}-{hi}Aa:'
                   f' proposed/quick fix-1 {xb.mean() / xa.mean() - 1:+.2%}' )
    # Effect of the NCRYSTALMATCFG[dcutoff=0.2] of the file of NCrystal
    # 4.4.6, left out of the quick fix: number of hkl families and changes
    # of the coherent elastic and total scattering cross sections.
    for c in ( '', ';dcutoff=0.2' ):
        i = NC.createInfo( f'{a};temp=293.15K{c}' )
        print( f'quick fix with dcutoff {i.hklDLower():g} Aa: {i.nHKL()} hkl'
               ' families' )
    for t in ( '293.15K', '20K' ):
        for comp in ( ';comp=coh_elas', '' ):
            for lo, hi in ( ( 0.2, 0.3 ), ( 0.3, 0.4 ), ( 0.4, 8.0 ) ):
                wl = np.linspace( lo, hi, 201 )
                x0, x1 = ( NC.load( f'{a};temp={t}{comp}{c}' ).scatter
                           .xsect( wl = wl ) for c in ( ';dcutoff=0.2', '' ) )
                r = x1 / x0 - 1
                print( f'default dcutoff/dcutoff=0.2-1 at {t}, {lo}-{hi}Aa,'
                       f' {"coherent elastic" if comp else "scattering"}:'
                       f' {r.min():+.2%} to {r.max():+.2%}' )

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


def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    sel = T <= 1000
    dev = compare.plot_thermo( thermo_files(), T[sel], cp[sel] / 3,
                               S[sel] / 3, 'NIST-JANAF', 1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

def theta0( f ):
    # Debye temperature at 0 K of the curves of a data file (from Cv/T^3 at
    # 1 K, E^2 below the grids), None for the total DOS of the Materials
    # Project, whose grid does not resolve the E^2 limit.
    return None if f is None else compare.debye_from_t3(
        compare.cv_file( f, [ 1.0 ] )[0] )

def numbers():
    # Per curve set of cv_s(): Cv/Cp-1 and S/S-1 against the smoothed values
    # of Tojo et al. at tojo_at, the mean Cv/Cp-1 over the measured points
    # in tojo_ranges, the Debye temperature from Cv at the lowest measured
    # point and that at 0 K.
    Ts, cps, Ss = tojo_smoothed()
    at = [ list( Ts ).index( t ) for t in tojo_at ]
    T, cp = tojo()
    rng = compare.in_ranges( T, tojo_ranges )
    cs_at, cs_pts = cv_s( Ts[at] ), cv_s( T )
    fs = dict( thermo_files() )
    out = {}
    for lbl, ( c, s ) in cs_at.items():
        r = cs_pts[lbl][0] / ( cp / 3 ) - 1
        out[lbl] = { 'cv' : c / ( cps[at] / 3 ) - 1,
                     's' : s / ( Ss[at] / 3 ) - 1,
                     'raw' : [ r[m].mean() for m in rng ],
                     'theta' : compare.debye_from_cv(
                         T[:1], cs_pts[lbl][0][:1] )[0],
                     'theta0' : theta0( fs.get( lbl ) ) }
    return out

def plot_tojo( plt ):
    # Cv of the curves against the Cp of Tojo et al. (below 120 K, with the
    # fit of Kelley), Cv/Cp-1 at the measured points (dashed: the fit of
    # Kelley against them), and the harmonic entropy against the smoothed
    # entropy of Tojo et al., per mol of atoms.
    T, cp = tojo()
    Ts, _, S = tojo_smoothed()
    Tc = np.linspace( 5, 120, 300 )
    curves, pts, ent = cv_s( Tc ), cv_s( T ), cv_s( Ts )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    labels = [ OLD, NEW, MP ]
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[0].plot( Tc, curves[lbl][0], label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( pts[lbl][0] / ( cp / 3 ) - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[2].plot( Ts, 100 * ( ent[lbl][1] / ( S / 3 ) - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
    meas = compare.measured( f'{TOJO} (adiabatic calorimetry)' )
    lo = T <= 120
    axs[0].plot( T[lo], cp[lo] / 3, 'o', ms = 2.5, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    k = kelley_range[0] <= T
    fit = f'fit of {KELLEY} (quoted in NIST-JANAF)'
    axs[0].plot( T[k & lo], kelley_cp( T[k & lo] ) / 3, 'k--', lw = 1,
                 label = f'Cp, {fit}' )
    axs[1].plot( T[k], 100 * ( kelley_cp( T[k] ) / cp[k] - 1 ), 'k--',
                 lw = 1, label = f'{fit}, against {TOJO}' )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    for ax in axs[1:]:
        ax.set_xscale( 'log' )
        ticks = [ 15, 20, 30, 50, 100, 200, 300 ]
        ax.set_xticks( ticks, [ str( t ) for t in ticks ] )
        ax.set_xlim( 12, 330 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'tojo.svg' )

def print_numbers():
    # Tables (markdown) of the comparison with Tojo et al., and Kelley and
    # NIST-JANAF against them.
    n = numbers()
    T, cp = tojo()
    Ts, _, Ss = tojo_smoothed()
    labels = list( n )
    print( '| T [K] | ' + ' | '.join( f'Cv/Cp-1, {lb}' for lb in labels )
           + ' | ' + ' | '.join( f'S/S-1, {lb}' for lb in labels ) + ' |' )
    for k, t in enumerate( tojo_at ):
        print( f'| {t:g} | ' + ' | '.join( spct( n[lb]['cv'][k] )
                                          for lb in labels ) + ' | '
               + ' | '.join( spct( n[lb]['s'][k] ) for lb in labels ) + ' |' )
    rng = compare.in_ranges( T, tojo_ranges )
    print( '| Range [K] | points | ' + ' | '.join( labels ) + ' |' )
    for j, ( lo, hi ) in enumerate( tojo_ranges ):
        print( f'| {lo:g}-{hi:g} | {rng[j].sum()} | ' + ' | '.join(
            spct( n[lb]['raw'][j] ) for lb in labels ) + ' |' )
    print( f'{TOJO}: Debye temperature from Cp at {T[0]:g} K'
           f' {compare.debye_from_cv( T[:1], cp[:1] / 3 )[0]:.0f} K, S at'
           f' 298.15 K {Ss[list( Ts ).index( 298.15 )]:g} J/(K mol ZrO2)' )
    for lb in labels:
        t0 = n[lb]['theta0']
        print( f'{lb}: Debye temperature from Cv at {T[0]:g} K'
               f' {n[lb]["theta"]:.0f} K, at 0 K '
               + ( f'{t0:.0f} K' if t0 else 'not resolved' ) )
    k = kelley_range[0] <= T
    print( f'Fit of {KELLEY} against {TOJO} at', ', '.join(
        f'{t:g} K {spct( kelley_cp( [ t ] )[0] / np.interp( t, T, cp ) - 1 )}'
        for t in ( 54.3, 60, 80, 100, 150, 200, 295 ) ),
           f'(mean over {k.sum()} points from 54.3 K'
           f' {spct( np.mean( kelley_cp( T[k] ) / cp[k] - 1 ) )})' )
    Tj, cpj, Sj = janaf_low()
    print( f'NIST-JANAF against {TOJO}: ' + ', '.join(
        f'{t:g} K Cp {spct( c / np.interp( t, T, cp ) - 1 )}, S'
        f' {spct( x / np.interp( t, Ts, Ss ) - 1 )}'
        for t, c, x in zip( Tj, cpj, Sj, strict = True ) ) )

# Files for ncrystal-datalib (the validation page of the data file).

janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table O-052 (zirconium'
              ' oxide)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
howard_ref = { 'authors' : [ 'C.J.Howard', 'R.J.Hill', 'B.E.Reichert' ],
               'title' : 'Structures of the ZrO2 polymorphs at room'
               ' temperature by high-resolution neutron powder diffraction',
               'publication' : 'Acta Crystallographica B44 (1988) 116-120',
               'year' : 1988, 'doi' : '10.1107/S0108768187010279' }
janaf_id = f'janaf_{janaf_table.lower().replace( "-", "" )}_{name.lower()}'
tojo_ref = { 'authors' : [ 'T.Tojo', 'T.Atake', 'T.Mori', 'H.Yamamura' ],
             'title' : 'Heat capacity and thermodynamic functions of zirconia'
             ' and yttria-stabilized zirconia', 'publication' : 'The Journal'
             ' of Chemical Thermodynamics 31 (1999) 831-845', 'year' : 1999,
             'doi' : '10.1006/jcht.1998.0481' }
tojo_src = ( f' of pure monoclinic {name} per mol of {name}, a powder (from'
             ' ZrOCl2.8H2O, calcined at 1770 K, mass fractions of SiO2, Fe2O3,'
             ' Na2O and Al2O3 below 1e-4), measured by adiabatic calorimetry'
             ' (temperatures on ITS-90, standard deviation within 0.3% at 50 K'
             ' and 0.1% above 100 K)' )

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

def listed( v ):
    return ' and '.join( [ ', '.join( v[:-1] ), v[-1] ] if v[:-1] else v )

def at( T, r, temps, fmt = spct ):
    # Values of r at the temperatures temps (of T), as percentages.
    return listed( [ fmt( r[list( T ).index( t )] ) for t in temps ] )

def cp_end( T, r ):
    # Where heat capacity plots end: the first temperature of the data from
    # 298.15 K on, from which on Cp exceeds the harmonic Cv of both data files
    # by more than they differ, and at least 300 K.
    ok = np.minimum( -r[0], -r[1] ) > np.abs( r[0] - r[1] )
    for i in np.flatnonzero( np.asarray( T ) >= 298.15 ):
        if ok[i:].all():
            return max( 300.0, T[i] )
    raise SystemExit( 'Cp does not exceed Cv by more than the candidates'
                      ' differ' )

def implied( f, t, s0 ):
    # How the phonon energies implied by the entropy s0 (per mol of atoms) at
    # temperature t compare with those of the data file f
    # (compare.softening_file).
    d = compare.softening_file( f, [ t ], [ s0 ] )[0]
    return f'{pct( d )} {"above" if d > 0 else "below"}'


def validation():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    T = list( T )
    new, old = ( f for _, f in thermo_files()[::-1] )
    r = [ compare.cv_file( f, T ) / ( cp / 3 ) - 1 for f in ( new, old ) ]
    s = [ compare.entropy_file( f, T ) for f in ( new, old ) ]
    tend = cp_end( T, r )
    n = numbers()
    dn, do = n[NEW], n[OLD]
    i = { t : k for k, t in enumerate( tojo_at ) }
    j = { rg : k for k, rg in enumerate( tojo_ranges ) }
    raw = lambda d: listed( [ pct( d['raw'][j[rg]] ) # noqa: E731
                              for rg in ( ( 20, 30 ), ( 30, 60 ),
                                          ( 60, 100 ) ) ] )
    Tt, cpt = tojo()
    cp_comment = (
        f'{TOJO}: all measured points of pure monoclinic {name} (adiabatic'
        f' calorimetry, {Tt[0]:g} to {Tt[-1]:g} K, standard deviation 0.3% at'
        ' 50 K and 0.1% above 100 K), and NIST-JANAF from 100 K (table'
        f' {janaf_table}, whose values below 298.15 K come from the'
        f' calorimetry of {KELLEY}, 54.3 to 295 K: the fit of Kelley quoted'
        ' there is ' + listed( [ pct( kelley_cp( [ t ] )[0]
                                     / np.interp( t, Tt, cpt ) - 1 )
                                for t in ( 54.3, 100, 200 ) ] )
        + f' above {TOJO} at 54.3, 100 and 200 K). The harmonic Cv of'
        f' {fn} (phonondb mp-{mpid}) is {raw( dn )} above the measured Cp on'
        ' average from 20 to 30, 30 to 60 and 60 to 100 K, and'
        f' {spct( dn["cv"][i[298.15]] )} at 298.15 K: its phonons are too'
        ' soft (Cv can not exceed Cp, so the excess is a lower bound of the'
        ' error). From 14 to 20 K it is'
        f' {pct( dn["raw"][j[( 14, 20 )]] )} below. The curves made with'
        f' OCLIMAX from the 2018 version of phonondb mp-{mpid} are much'
        f' softer: {raw( do )} above, and'
        f' {pct( do["raw"][j[( 14, 20 )]] )} from 14 to 20 K. From'
        f' {tend:g} K on, Cp exceeds the harmonic Cv of both by more than they'
        ' differ (by thermal expansion and anharmonicity), so the plot ends'
        ' there.' )
    ts = ( 298.15, 1000, 1400 )
    s0 = { t : S[T.index( t )] / 3 for t in ts }
    sat = { t : [ si[T.index( t )] for si in s ] for t in ts }
    rs = [ [ sat[t][jj] / s0[t] - 1 for t in ts ] for jj in range( 2 ) ]
    Ts, _, St = tojo_smoothed()
    s298 = St[list( Ts ).index( 298.15 )]
    s_comment = (
        f'{TOJO} (smoothed from their measurements, from 15 K) and'
        f' NIST-JANAF (table {janaf_table}), for the monoclinic phase up to'
        f' its transition at 1478 K. At 298.15 K {TOJO} give {s298:g} J/(K'
        f' mol), NIST-JANAF {S[T.index( 298.15 )]:g} (from the calorimetry of'
        f' {KELLEY} from 54.3 K, uncertainty 0.33 J/(K mol)). The harmonic'
        f' entropy of {fn} is {spct( dn["s"][i[50]] )},'
        f' {spct( dn["s"][i[100]] )} and {spct( dn["s"][i[298.15]] )} from'
        f' that of {TOJO} at 50, 100 and 298.15 K, that of the curves made'
        f' with OCLIMAX from the 2018 version of phonondb mp-{mpid}'
        f' {spct( do["s"][i[50]] )}, {spct( do["s"][i[100]] )} and'
        f' {spct( do["s"][i[298.15]] )}. Against NIST-JANAF at 298.15, 1000'
        f' and 1400 K: {listed( [ spct( x ) for x in rs[0] ] )} for {fn},'
        f' {listed( [ spct( x ) for x in rs[1] ] )} for the curves made with'
        ' OCLIMAX. At 1000 K the entropy of NIST-JANAF implies phonon energies'
        f' {implied( new, 1000, s0[1000] )} those of {fn} and'
        f' {implied( old, 1000, s0[1000] )} those of the curves made with'
        ' OCLIMAX.' )
    msd = [ review.msd_at( f, measured[0][1] ) for f in ( new, old ) ]
    msd_comments = {}
    bf, fr = ueq_by_element( boysen_mono() ), frey_rt()
    for e in elements:
        u = measured[0][2][e]
        what = ( f'Uiso of {e}' if e == 'Zr' else
                 'Mean Uiso of the two O sites (both of multiplicity 4)' )
        msd_comments[e] = (
            f'{what} refined by Howard et al. 1988 (neutron powder'
            f' diffraction at room temperature, taken as 295 K): {u:.5f}'
            f' Aa^2. {fn} gives {msd[0][e]:.5f} Aa^2 at 295 K'
            f' ({rel( msd[0][e], u )}), the curves made with OCLIMAX from the'
            f' 2018 version of phonondb mp-{mpid} {msd[1][e]:.5f}'
            f' ({rel( msd[1][e], u )}). Uiso from powder data can include'
            ' static disorder, and other refinements of ZrO2 scatter'
            ' widely, so they do not decide between the curves. On request:'
            ' Boysen et al. 1991 (neutron powder, after the transformation'
            f' from the tetragonal phase) give {bf[300.0][e]:.5f} Aa^2 at'
            f' 300 K ({rel( bf[300.0][e], msd[0][e] )} against {fn}) and'
            f' {bf[1100.0][e]:.5f} Aa^2 at 1100 K'
            f' ({rel( bf[1100.0][e], review.msd_at( new, 1100 )[e] )}), Frey'
            f' et al. 1990 {fr[e]:.5f} Aa^2 at room temperature after heating'
            f' ({rel( fr[e], msd[0][e] )}): both publications find static'
            ' disorder in the monoclinic phase.' )
    no_vdos = ( f'The phonon density of states of monoclinic {name} measured'
                ' by inelastic neutron scattering from 300 K up (Li et al.,'
                ' Phys. Rev. B 91, 144302, 2015) is only given in figures,'
                ' so it is not among the data used.' )
    lo = name.lower()
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comments[e] )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1988_{lo}_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "boysen1991_{lo}_{e.lower()}"
element = "{e}"
extra = true

[[plot.data]]
literature = "frey1990_{lo}_{e.lower()}"
element = "{e}"
extra = true

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of Tojo et al. 1999 and of NIST-JANAF, and the displacements from neutron
# powder diffraction.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = {tend:g}

[[plot.data]]
literature = "tojo1999_{lo}"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "{janaf_id}"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 1400

[[plot.data]]
literature = "tojo1999_{lo}_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "{janaf_id}_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}
'''

def export_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    behind = ( f' of table {janaf_table} of NIST-JANAF, for the monoclinic'
               ' phase (transition at 1478 K). An evaluation of calorimetry,'
               ' so shown as calculated.' )
    compare.export_literature(
        janaf_id, janaf_ref, f'Heat capacity of {name} per mol of {name},'
        ' from 100 to 1400 K,' + behind, 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        f'{janaf_id}_entropy', janaf_ref, f'Entropy of {name} per mol of'
        f' {name}, from 100 to 1400 K,' + behind, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def export_howard():
    _, t, u = measured[0]
    for e in elements:
        what = ( f'Uiso of {e}' if e == 'Zr' else 'Mean of the Uiso of the'
                 ' two O sites (O1 0.00697, O2 0.00583 Aa^2, both of'
                 ' multiplicity 4)' )
        compare.export_literature(
            f'howard1988_{name.lower()}_{e.lower()}', howard_ref,
            f'{what} in monoclinic {name}, from Rietveld refinement of'
            ' high-resolution neutron powder diffraction at room temperature'
            f' (taken as {t} K), as given in Crystallography Open Database'
            ' entry 9016714, which has no uncertainties.', 'msd',
            [ { 'temperatures_K' : [ float( t ) ],
                'msd_AA2' : [ u[e] ] } ] )


def export_boysen_frey():
    ue = ueq_by_element( boysen_mono() )
    temps = [ t for t in sorted( ue ) if t < T_BOYSEN_MAX ]
    ref = { 'authors' : [ 'H.Boysen', 'F.Frey', 'T.Vogt' ], 'title' :
            'Neutron powder investigation of the tetragonal to monoclinic'
            ' phase transformation in undoped zirconia', 'publication' :
            'Acta Crystallographica B47 (1991) 881-886', 'year' : 1991,
            'doi' : '10.1107/S010876819100856X' }
    for e in elements:
        what = ( f'Ueq of {e}' if e == 'Zr' else 'Mean Ueq of the two O sites'
                 ' (both of multiplicity 4)' )
        compare.export_literature(
            f'boysen1991_{name.lower()}_{e.lower()}', ref,
            f'{what} in monoclinic {name}, from the isotropic B of a Rietveld'
            ' refinement of high-resolution neutron powder diffraction (D2B,'
            ' ILL) with anisotropic temperature factors (deposited supplement'
            ' SUP 54414, p. 2), on cooling from the tetragonal phase at'
            f' {listed( [ f"{t:g}" for t in temps[1:] ] )} K (where the'
            ' monoclinic phase is the majority), and at 300 K after the'
            ' transformation. The publication finds static disorder and'
            ' microstrain at 300 K (B extrapolates to a non-zero value at'
            ' 0 K), so these are upper bounds of the thermal msd.', 'msd',
            [ { 'temperatures_K' : temps,
                'msd_AA2' : [ round( ue[t][e], 5 ) for t in temps ] } ] )
        compare.export_literature(
            f'frey1990_{name.lower()}_{e.lower()}', dict(
                ref, authors = [ 'F.Frey', 'H.Boysen', 'T.Vogt' ], title =
                'Neutron powder investigation of the monoclinic to'
                ' tetragonal phase transformation in undoped zirconia',
                publication = 'Acta Crystallographica B46 (1990) 724-730',
                year = 1990, doi = '10.1107/S0108768190007509' ),
            f'{what} in monoclinic {name}, from the isotropic B of a Rietveld'
            ' refinement of neutron powder diffraction (D2B, ILL) at room'
            ' temperature (293 K in the computer listing of the deposited'
            ' supplement SUP 53479, p. 2), after the heating run. The'
            ' publication finds static disorder in the monoclinic phase.',
            'msd', [ { 'temperatures_K' : [ 293.0 ],
                       'msd_AA2' : [ round( frey_rt()[e], 5 ) ] } ] )

def export_tojo():
    lo = name.lower()
    T, cp = tojo()
    compare.export_literature(
        f'tojo1999_{lo}', tojo_ref, 'Heat capacity Cp' + tojo_src + ', all'
        f' measured points ({T[0]:g} to {T[-1]:g} K, Table 1 of the'
        ' publication).', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    Ts, _, S = tojo_smoothed()
    compare.export_literature(
        f'tojo1999_{lo}_entropy', tojo_ref, 'Entropy' + tojo_src + ','
        ' smoothed from the measured Cp, with a graphical extrapolation'
        f' below 13 K ({Ts[0]:g} to {Ts[-1]:g} K, Table 3 of the'
        ' publication).', 'entropy',
        [ { 'temperatures_K' : Ts, 's_J_per_K_mol' : S } ] )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the heat capacity and entropy of Tojo et al. 1999
    # and of NIST-JANAF, and the displacements of Howard et al. 1988.
    compare.export_validation( fn, validation() )
    export_thermo()
    export_tojo()
    export_howard()
    export_boysen_frey()

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_tojo( plt )
    print_numbers()
    plot_msd()
    plot_xs( plt )
    datalib()
    print_shapes()
    summary()

if __name__ == '__main__':
    main()
