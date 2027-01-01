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
# with uij of phonondb, measured or none, Ln-O distances, VDOS curves (of the
# file, of phonondb), msd against the measured displacements, total cross
# sections of the old and new file, and the neutron-weighted DOS of the
# candidates against that measured by Bose et al. 2011. Also a check of the
# uij orientation with independent structure factors, and the files for
# ncrystal-datalib: validation plots, the entropy of the NBS tables, the heat
# capacity and entropy of Goldstein et al. 1959, the displacements of Maslen
# et al. 1996 and the phonondb variant.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn_phonondb
from scipy.signal import find_peaks

from ncdataprep import compare, matutils, plots, review

fn = 'Y2O3_sg206_Yttrium_Oxide.ncmat'
el = 'Y'
mpid = 2652
old_src = 'COD 7205917 (Park et al. 2011, a=10.6431)'
cifs = ( ( 'COD 1009013 (Baldinozzi et al. 1998, a=10.6056)',
           'cod_1009013.cif', ':' ),
         ( 'mp-2652 (DFT)',
           'mp-2652.cif', '--' ) )
x = -0.03235
o = ( 0.3905, 0.1515, 0.3806 )

# uij (Aa^2, U11 U22 U33 U12 U13 U23) at 293K of E. N. Maslen, V. A.
# Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996) 414, Table 2
# (synchrotron data, Refinement 2), sites as in the file.
maslen_uij = { '8b' : ( 0.0032, 0.0032, 0.0032, 0.00056, 0.00056, 0.00056 ),
               '24d' : ( 0.0027, 0.0027, 0.0027, 0.0, 0.0, -0.00026 ),
               'O' : ( 0.0051, 0.0053, 0.0041, -0.0003, -0.0006, -0.0005 ) }

# Entropy (J/(K mol) of Y2O3) at 298.15K of the NBS tables (D. D. Wagman et
# al., J. Phys. Chem. Ref. Data 11 (1982), Supplement 2, Table 61), which do
# not give their sources.
nbs_s298 = 99.08

# H. W. Goldstein, E. F. Neilson, P. N. Walsh and D. White, J. Phys. Chem. 63
# (1959) 1445: Cp measured from 16 to 298 K (Table I), smoothed Cp and S
# (Table II), per mol of Y2O3 in thermochemical calories, S(298.16 K) to
# 0.07 cal/(K mol) (text, p. 1446).
cal = 4.184
goldstein_doi = '10.1021/j150579a028'
goldstein_s_err = 0.07 * cal

def read_csv( name ):
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

def goldstein( table = 1 ):
    # Table I: (T, Cp); Table II: (T, Cp, S), J/(K mol of Y2O3).
    rows = read_csv( f'goldstein1959_table{table}.csv' )
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    cp = cal * np.array( [ float( r['Cp_cal_per_K_mol'] ) for r in rows ] )
    if table == 1:
        return T, cp
    return T, cp, cal * np.array( [ float( r['S_cal_per_K_mol'] )
                                    for r in rows ] )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def dyn():
    # VDOS candidates (label, data file): the curves of the old file, kept in
    # the new one, and those of phonondb.
    return ( ( compare.old( 'VDOS of Bose et al. 2011 (digitised), '
                            'kept' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb (PBEsol, retrieved'
                                  ' 2026-12-13)' ),
               matutils.subdir( 'output' ) / fn_phonondb ) )

def maslen_ueq():
    # Ueq per element (Aa^2) of the uij of Maslen et al. (cubic cell: mean of
    # U11 U22 U33), Dy on 8b and 24d weighted 1:3.
    u = { k : sum( v[:3] ) / 3 for k, v in maslen_uij.items() }
    return { el : ( u['8b'] + 3 * u['24d'] ) / 4, 'O' : u['O'] }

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

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( f'old file, {old_src}', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    for lbl, f, ls in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ), ls ) )
    return out

def distances( info ):
    # Distances (Aa) from Ln on the 8b and 24d sites to their 6 nearest O
    # (8b: the sites with 6 equal distances, any origin).
    a = info.structure_info['a']
    pos = { ai.atomData.displayLabel() : np.array( ai.positions )
            for ai in info.atominfos }
    out = {}
    for p in pos[el]:
        d = pos['O'] - p
        d -= np.round( d )
        d = np.sort( a * np.linalg.norm( d, axis = 1 ) )[:6]
        out.setdefault( '8b' if np.ptp( d ) < 1e-3 else '24d', d )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        d = distances( m.info )
        print( f'{lbl}: a={m.info.structure_info["a"]:.4f}, {el}(8b)-O '
               f'{d["8b"].mean():.4f}, {el}(24d)-O '
               + '/'.join( f'{x:.4f}' for x in sorted( set(
                   np.round( d['24d'], 4 ) ) ) )
               + f' (mean {d["24d"].mean():.4f}) Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the'
                   f' new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{el}2O3 at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def with_sites( pos = None, uij = None ):
    # Bragg scattering of the new file with other positions ((x, o), default
    # those of the file) and uij ({'8b','24d','O': uij}, default none).
    px, po = pos or ( x, o )
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( lbl, *p, *( [ uij[k] ] if uij else [] ) )
                       for lbl, p, k in (
                           ( el, ( 0.25, 0.25, 0.25 ), '8b' ),
                           ( el, ( px, 0, 0.25 ), '24d' ),
                           ( 'O', po, 'O' ) ) ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    for i, ( lbl, m ) in enumerate( (
            ( 'uij of Maslen et al. 1996 (measured)',
              with_sites( uij = maslen_uij ) ),
            ( 'no uij (isotropic)', with_sites() ) ) ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i + 1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i + 1}' )
        print( f'Bragg cross section with {lbl}: mean |difference| to the new'
               f' file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)'
               )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( f'{el}2O3 at 293.15 K, uij compared (shapes only)' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    st = phonondb()['sites']
    for k, s in ( ( '8b', f'{el}8b' ), ( '24d', f'{el}24d' ),
                  ( 'O', 'O48e' ) ):
        print( f'uij of {k}, Maslen et al.: {list( maslen_uij[k] )}; '
               f'phonondb: {[ round( v, 6 ) for v in st[s]["uij"] ]}' )

def check_uij():
    # Structure factors of the new file against an independent calculation
    # from the listed sites and uij (scaled to the msd as NCrystal does) and
    # the operations of Ia-3 of spglib, also with the off-diagonal uij of O
    # negated (to show that the check is sensitive to them).
    import spglib
    info = NC.createInfo( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                          ';dcutoff=0.8' )
    a = info.structure_info['a']
    ad = { ai.atomData.displayLabel() : ai for ai in info.atominfos }
    sym = spglib.get_symmetry_from_database( 502 ) # Ia-3, standard setting
    st = phonondb()['sites']
    hkl = np.array( [ v for h in info.hklObjects()
                      for v in zip( h.h, h.k, h.l, strict = True ) ] )
    f2 = np.array( [ h.f2 for h in info.hklObjects()
                     for _ in h.h ] )

    def calc( flip ):
        F = np.zeros( len( hkl ), dtype = complex )
        for lbl, pos, e in ( ( f'{el}8b', ( 0.25, 0.25, 0.25 ), el ),
                             ( f'{el}24d', ( x, 0, 0.25 ), el ),
                             ( 'O48e', o, 'O' ) ):
            u = [ float( f'{v:.4g}' ) for v in st[lbl]['uij'] ]
            if flip and e == 'O':
                u[3:] = [ -v for v in u[3:] ]
            U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                            [ u[4], u[5], u[2] ] ] )
            U *= ad[e].msd / ( np.trace( U ) / 3 )
            b = ad[e].atomData.coherentScatLenFM() / 10
            seen = []
            for R, t in zip( sym['rotations'], sym['translations'],
                             strict = True ):
                p = ( R @ np.asarray( pos ) + t ) % 1.0
                if any( np.allclose( p, s ) for s in seen ):
                    continue
                seen.append( p )
                q = hkl / a
                F += b * np.exp( 2j * np.pi * hkl @ p - 2 * np.pi**2
                                 * np.einsum( 'ni,ij,nj->n', q,
                                              R @ U @ R.T, q ) )
        return np.abs( F )**2

    for lbl, flip in ( ( 'as listed', False ),
                       ( 'off-diagonal uij of O negated', True ) ):
        dev = np.abs( calc( flip ) / f2 - 1 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev.max():.1e} '
               f'({len( hkl )} hkl, d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = 2
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.5 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    ( lo, so ), ( lc, sc ) = zip( [ d[0] for d in dyn() ],
                                  compare.styles( [ d[0] for d in dyn() ] ),
                                  strict = True )
    for ax, e, w in zip( axs, ( el, 'O' ), ( 0.4, 0.6 ), strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = lo, **so )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = lc, **sc )
        tot_file = tot_file + w * np.interp( E, Ef, gf, right = 0.0 )
        tot_ph = tot_ph + w * ph[e]
        ax.set_title( e, loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 85 )
    plots.save( fig, 'vdos.svg' )

# ------------------------------------------ neutron-weighted DOS at 300 K

# Bose et al. 2011 (Fig. 2): weights sigma/m (barn/amu, p. 2 of the
# publication), and the resolution they give their calculated curves
# (Gaussian FWHM 10% of the energy, caption of Fig. 2).
bose_weights = { el : 0.086, 'O' : 0.265 }
bose_fwhm = 0.10
# Energy ranges (meV) of the comparison: the whole curve up to 80 meV (no
# modes above it, the measured points there are a tail), below the gap at
# 30 meV (mostly Y), the band of the Y peak of the file (33 to 41 meV)
# inside the lower O band (30 to 50 meV), and the upper O bands.
gdos_ranges = ( ( 0, 80 ), ( 0, 30 ), ( 30, 50 ), ( 33, 41 ), ( 50, 80 ) )

def bose_fig2():
    # Energies (meV) and g(n)(E) (1/meV) of Y2O3 at 300 K, Fig. 2 of Bose et
    # al. 2011 (input/bose2011_fig2.csv).
    rows = read_csv( 'bose2011_fig2.csv' )
    return ( np.array( [ float( r['energy_meV'] ) for r in rows ] ),
             np.array( [ float( r['gdos_per_meV'] ) for r in rows ] ) )

def weighted( f ):
    # The neutron-weighted DOS of data file f as Bose et al. define it (sum
    # of fraction * sigma/m * partial VDOS, normalised), broadened as their
    # calculated curves, on a grid of 0.05 meV, scaled to the area of the
    # measured points over their energies.
    x = np.arange( 0.0, 120.0, 0.05 )
    tot = np.zeros_like( x )
    for e, w in zip( ( el, 'O' ), ( 0.4, 0.6 ), strict = True ):
        E, g = compare.full_vdos( f, e )
        tot += w * bose_weights[e] * np.interp( x, 1e3 * E, g / 1e3,
                                                left = 0.0, right = 0.0 )
    s = np.maximum( bose_fwhm * x, 0.02 ) / 2.3548
    k = np.exp( -0.5 * ( ( x[:,None] - x[None,:] ) / s[None,:] )**2 ) / (
        s[None,:] * np.sqrt( 2 * np.pi ) )
    gb = k @ tot
    Em, Gm = bose_fig2()
    m = x <= Em[-1]
    return x, gb * np.trapezoid( Gm, Em ) / np.trapezoid( gb[m], x[m] )

def gdos_numbers():
    # Per energy range: area, mean energy and rms difference of the
    # broadened neutron-weighted DOS of each candidate at the measured
    # energies, and the measured area and mean energy. Also the peaks (meV).
    Em, Gm = bose_fig2()
    curves = { 'measured' : Gm }
    for lbl, f in dyn():
        curves[lbl] = np.interp( Em, *weighted( f ) )
    out = {}
    for lbl, g in curves.items():
        out[lbl] = {}
        for lo, hi in gdos_ranges:
            m = ( Em >= lo ) & ( Em <= hi )
            a = np.trapezoid( g[m], Em[m] )
            out[lbl][( lo, hi )] = (
                a, np.trapezoid( g[m] * Em[m], Em[m] ) / a,
                np.sqrt( np.mean( ( g[m] - Gm[m] )**2 ) ) )
        pk, _ = find_peaks( g, prominence = 0.0015 )
        out[lbl]['peaks'] = [ float( Em[i] ) for i in pk ]
        print( f'g(n) of Y2O3 at 300 K, {lbl}: ' + ', '.join(
            f'{lo}-{hi} meV area {a:.3f} mean {me:.1f} meV rms {r:.4f}'
            for ( lo, hi ), ( a, me, r ) in ( ( k, out[lbl][k] )
                                              for k in gdos_ranges ) )
            + ', peaks '
            + ' '.join( f'{v:.1f}' for v in out[lbl]['peaks'] ) + ' meV' )
    return out

def plot_gdos( plt ):
    # The measured g(n)(E) of Bose et al. 2011 against the neutron-weighted
    # DOS of the candidates.
    Em, Gm = bose_fig2()
    lbls = [ lbl for lbl, _ in dyn() ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        ax.plot( *weighted( f ), label = lbl, **st )
    ax.plot( Em, Gm, 'o', ms = 2.5, color = 'k', mfc = 'none',
             label = compare.measured( 'Bose et al. 2011, IN4, 300 K'
                                       ' (Fig. 2, digitised)' ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'Neutron-weighted DOS [1/meV]' )
    ax.set_title( f'{formula}, neutron-weighted DOS (Y 0.086, O 0.265'
                  ' barn/amu, curves broadened by 10% of E)', fontsize = 8 )
    ax.set_xlim( 0, 95 )
    ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'gdos.svg' )

def plot_msd():
    # msd of the VDOS candidates against the Ueq of Maslen et al. at 293K.
    ph = phonondb()['elements']
    review.plot_msd( dyn(), ( el, 'O' ), [
        ( compare.measured( 'Maslen et al. 1996, X-ray, 293K (Ueq)' ), 293,
          maslen_ueq() ) ], [ ( 'phonondb (phonopy)', 293, {
              e : v['msd'] for e, v in ph.items() } ) ], tmax = 800 )
    for lbl, f in dyn():
        m = review.msd_at( f, 293 )
        print( f'{lbl}: msd at 293K / Ueq of Maslen et al. - 1: ' + ', '.join(
            f'{e} {m[e] / u - 1:+.1%}' for e, u in maslen_ueq().items() ) )
    print( 'Ueq of Maslen et al.: ' + ', '.join(
        f'{e} {u:.5f}' for e, u in maslen_ueq().items() ) )

def thermo( f, T ):
    # Harmonic Cv and S of a data file per mol of formula units.
    curves = [ ( n, compare.full_vdos( f, e ) )
               for n, e in ( ( 2, el ), ( 3, 'O' ) ) ]
    return ( np.array( [ sum( n * compare.cv( E, g, t ) for n, ( E, g )
                              in curves ) for t in T ] ),
             np.array( [ sum( n * compare.entropy( E, g, t ) for n, ( E, g )
                              in curves ) for t in T ] ) )

ranges = ( ( 15, 27 ), ( 27, 60 ), ( 60, 120 ), ( 120, 200 ), ( 200, 300 ) )

def thermo_numbers():
    # Harmonic Cv of the candidates against the measured Cp of Goldstein et
    # al. by range, and their entropy against the smoothed one (Table II).
    T, cp = goldstein( 1 )
    T2, _, S2 = goldstein( 2 )
    out = {}
    for lbl, f in dyn():
        d = thermo( f, T )[0] / cp - 1
        dr = { r : ( d[m].mean(), d[m].min(), d[m].max() ) for r in ranges
               if ( m := ( r[0] <= T ) & ( r[1] > T ) ).any() }
        ds = thermo( f, T2 )[1] / S2 - 1
        out[lbl] = ( dr, dict( zip( T2, ds, strict = True ) ) )
        print( f'{lbl}: Cv/Cp-1 (Goldstein et al. Table I) ' + ', '.join(
            f'{a:g}-{b:g} K mean {v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f})'
            for ( a, b ), v in dr.items() ) + '; S/S-1 (Table II) ' + ', '.join(
                f'{t:g} K {v:+.3f}' for t, v in zip( T2, ds, strict = True )
                if t in ( 30, 50, 100, 200, 298.16 ) ) )
    return out

def plot_thermo():
    # Cv and entropy of the candidates against Goldstein et al. (Table II),
    # per mol of atoms.
    T2, cp2, S2 = goldstein( 2 )
    compare.plot_thermo( dyn(), T2, cp2 / 5, S2 / 5,
                         'Goldstein et al. 1959 (smoothed)', 300 )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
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

# Files for ncrystal-datalib (the validation page of the data file).

formula = f'{el}2O3'
# The sites of the data file: label in output/phonons.json, position in the
# data file, components of the measured uij shown and what symmetry sets.
sites = {
    '8b' : ( f'{el}8b', [ 0.25, 0.25, 0.25 ], ( 'U11', 'U12' ),
             'U22 = U33 = U11 and U13 = U23 = U12' ),
    '24d' : ( f'{el}24d', [ round( x % 1, 5 ), 0.0, 0.25 ],
              ( 'U11', 'U22', 'U33', 'U23' ), 'U12 = U13 = 0' ),
    'O' : ( 'O48e', list( o ), ( 'U11', 'U22', 'U33' ), None ),
    'O_offdiag' : ( 'O48e', list( o ), ( 'U12', 'U13', 'U23' ), None ) }
components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )
maslen_ref = { 'authors' : [ 'E.N.Maslen', 'V.A.Streltsov', 'N.Ishizawa' ],
               'title' : 'A synchrotron X-ray study of the electron density'
               ' in C-type rare earth oxides', 'publication' : 'Acta'
               ' Crystallographica B52 (1996) 414', 'year' : 1996,
               'doi' : '10.1107/S0108768195013371' }
maslen_how = ( ' from Table 2 of the publication (anisotropic displacements'
               ' refined from synchrotron X-ray diffraction on a single'
               ' crystal at 293 K), without their uncertainties.' )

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

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def anisotropy( u ):
    return matutils.anisotropy( np.linalg.eigvalsh( tensor( u ) ) )

def file_uij( label, t ):
    # The uij of a site as NCrystal makes them from the data file at
    # temperature t: the shape of the file scaled to the msd of the element
    # (cubic cell: Ueq is the mean of U11, U22 and U33).
    u = np.asarray( produce.uij( phonondb()['sites'][label] ) )
    e = 'O' if label.startswith( 'O' ) else el
    return u * review.msd_at( dyn()[0][1], t )[e] / ( sum( u[:3] ) / 3 )

def maslen_ueq_texts():
    # Comments of the msd plots and numbers for the reason of the phonondb
    # variant.
    u = maslen_ueq()
    ( _, f ), ( _, fpd ) = dyn()
    m, mpd = review.msd_at( f, 293 ), review.msd_at( fpd, 293 )
    where = { el : ', the mean over the 8b and 24d sites weighted 1:3 by'
              ' multiplicity', 'O' : '' }
    comments = { e : (
        f'Ueq of {e} from the anisotropic displacements refined by Maslen et'
        ' al. 1996 (synchrotron X-ray diffraction on a single crystal at 293'
        f' K, uncertainties not included){where[e]}: {u[e]:.5f} Aa^2.'
        f' {fn} gives {m[e]:.5f} Aa^2 at 293 K ({rel( m[e], u[e] )}),'
        f' phonondb {mpd[e]:.5f} ({rel( mpd[e], u[e] )}).' )
        for e in ( el, 'O' ) }
    reason = ( f'Its mean squared displacements at 293 K, {mpd[el]:.5f}'
               f' ({el}) and {mpd["O"]:.5f} Aa^2 (O), are'
               f' {rel( mpd[el], u[el] )} and {rel( mpd["O"], u["O"] )} from'
               ' the Ueq measured by Maslen et al. 1996'
               f' ({fn}: {rel( m[el], u[el] )} and {rel( m["O"], u["O"] )}).' )
    return comments, reason

def uij_comment( key ):
    label, _, comps, sym = sites[key]
    k = '8b' if key == '8b' else '24d' if key == '24d' else 'O'
    u, uf = maslen_uij[k], file_uij( label, 293 )
    idx = [ components.index( c ) for c in comps ]
    where = ( f'{el} on {key}' if k != 'O' else 'O' )
    text = ( 'Maslen et al. 1996 (synchrotron X-ray diffraction on a single'
             ' crystal at 293 K, uncertainties not included). The curves have'
             f' the shape of the uij of {where} in {fn}, scaled to the mean'
             ' squared displacement of its phonon spectrum.' )
    if sym:
        text += f' By symmetry {sym}.'
    text += ( f' At 293 K they give {", ".join( comps )} of '
              + ', '.join( f'{uf[i]:.4f}' for i in idx ) + ' Aa^2, measured '
              + ', '.join( f'{u[i]:.4f}' for i in idx ) + ' Aa^2.' )
    if key != 'O_offdiag':
        text += ( ' The anisotropy (largest minus smallest principal value,'
                  f' over their mean) is {anisotropy( uf ):.2f} in the curves'
                  f' and {anisotropy( u ):.2f} measured.' )
    return text

def implied( f, s0 ):
    # How the phonon energies implied by the entropy s0 at 298.15K (per mol
    # of Y2O3, 5 atoms) compare with those of the data file f
    # (compare.softening_file).
    d = compare.softening_file( f, [ 298.15 ], [ s0 / 5 ] )[0]
    if abs( d ) < 0.0005:
        return 'within 0.05% of'
    return f'{pct( d )} {"above" if d > 0 else "below"}'

def spct2( x ):
    # A relative difference as a percentage with sign and two decimals.
    return f'{100 * x:+.2f}%'

def mean_energy( f, e ):
    E, g = compare.full_vdos( f, e )
    return 1e3 * np.trapezoid( E * g, E )

def validation():
    no_vdos = (
        f'The measured phonon spectrum of {formula} (Bose et al. 2011,'
        ' inelastic neutron scattering at 300 K, Fig. 2 of the publication,'
        ' digitised) is neutron weighted, 82% from O, which this kind of plot'
        ' can not show: see the comment.' )
    gd = gdos_numbers()
    gm, gf, gp = ( gd[k] for k in [ 'measured' ] + [ lb for lb, _ in dyn() ] )
    def ga( d, r ):
        return f'{d[r][0]:.3f}'
    vdos_comment = (
        f'Neutron-weighted DOS of {formula} measured at 300 K by Bose et al.'
        ' 2011 (IN4, ILL, multiphonon part subtracted, digitised from Fig. 2'
        ' of the publication) against the partial curves weighted as there'
        ' (Y 0.086, O 0.265 barn/amu) and broadened by a Gaussian of 10% of'
        ' the energy, as the authors broaden theirs. Measured, its peaks are'
        ' at ' + ', '.join( f'{v:.1f}' for v in gm['peaks'] ) + f' meV. {fn}'
        ' gives ' + ', '.join( f'{v:.1f}' for v in gf['peaks'] ) + ' meV,'
        ' phonondb ' + ', '.join( f'{v:.1f}' for v in gp['peaks'] ) + ' meV:'
        ' both put the bands of O 2 to 5 meV low. Areas (1.00 over all points)'
        ' from 0 to 30, 33 to 41 and 50 to 80 meV: measured'
        f' {ga( gm, ( 0, 30 ) )}, {ga( gm, ( 33, 41 ) )} and'
        f' {ga( gm, ( 50, 80 ) )}, {fn} {ga( gf, ( 0, 30 ) )},'
        f' {ga( gf, ( 33, 41 ) )} and {ga( gf, ( 50, 80 ) )}, phonondb'
        f' {ga( gp, ( 0, 30 ) )}, {ga( gp, ( 33, 41 ) )} and'
        f' {ga( gp, ( 50, 80 ) )}: the peak of Y near 38 meV of {fn} is not'
        ' seen. Both elements scatter mostly coherently, so the spectrum, an'
        ' average over angles up to 120 degrees, is weak evidence.' )
    msd_comments, msd_reason = maslen_ueq_texts()
    ( _, f ), ( _, fpd ) = dyn()
    s, spd = ( thermo( g, [ 298.15 ] )[1][0] for g in ( f, fpd ) )
    s_comment = (
        'NBS tables (Wagman et al. 1982), an evaluation which does not give'
        f' its sources: {nbs_s298:g} J/(K mol) at 298.15 K. The harmonic'
        f' entropy of {fn} is {s:.2f} J/(K mol)'
        f' ({spct2( s / nbs_s298 - 1 )}), that of phonondb {spd:.2f}'
        f' ({spct2( spd / nbs_s298 - 1 )}): the evaluated entropy implies'
        f' phonon energies {implied( f, nbs_s298 )} those of {fn}, and'
        f' {implied( fpd, nbs_s298 )} those of phonondb. The calorimetric'
        ' entropy of Goldstein et al. 1959 (Table II, measured from 16 K) is'
        f' {23.693 * cal:.2f} J/(K mol) at 298.16 K (uncertainty'
        f' {goldstein_s_err:.2f}),'
        ' within 0.05% of the NBS value. Below 100 K both curves are below'
        ' the measured entropy, which includes the excess heat capacity'
        ' below 30 K (see the heat capacity plot).' )
    th = thermo_numbers()
    ( df, _ ), ( dp, _ ) = ( th[lb] for lb, _ in dyn() )
    r0 = ( 15, 27 )
    rg = lambda d, r: f'{spct( d[r][1] )} to {spct( d[r][2] )}' # noqa: E731
    cp_comment = (
        'Cp measured by adiabatic calorimetry from 16 to 298 K by Goldstein'
        ' et al. 1959 (Table I), with no electronic or magnetic part. Below'
        ' 30 K the measured Cp flattens (0.345 cal/(K mol) at 16 K, 0.401 at'
        ' 20.5 K, 0.801 at 30.9 K), far above a T^3 law from 30 K, which no'
        ' phonon spectrum can give: both curves are'
        f' {pct( max( df[r0][2], dp[r0][2] ) )} to'
        f' {pct( min( df[r0][1], dp[r0][1] ) )} below it there. Cv/Cp'
        f' - 1 of {fn} is {rg( df, ( 27, 60 ) )} from 30 to 56 K,'
        f' {rg( df, ( 60, 120 ) )} from 60 to 119 K and'
        f' {rg( df, ( 200, 300 ) )} from 200 to 298 K, that of phonondb'
        f' {rg( dp, ( 27, 60 ) )}, {rg( dp, ( 60, 120 ) )} and'
        f' {rg( dp, ( 200, 300 ) )}: phonondb is closer, but its harmonic Cv'
        ' exceeds the measured Cp by 1 to 3.3% from 76 to 160 K, which it'
        ' should not. The paper states no uncertainty of Cp.' )
    me, mepd = ( { e : mean_energy( g, e ) for e in ( el, 'O' ) }
                 for g in ( f, fpd ) )
    reason = (
        'VDOS from the PBEsol phonon calculation of phonondb'
        f' (mp-{mpid}, no Born charges). Its mean phonon energies are'
        f' {mepd[el]:.2f} ({el}) and {mepd["O"]:.2f} meV (O), against'
        f' {me[el]:.2f} and {me["O"]:.2f} meV of {fn}. Its entropy at 298.15'
        f' K is {spd:.2f} J/(K mol), against {nbs_s298:g} of the NBS tables'
        f' and {s:.2f} of {fn}. ' + msd_reason )
    lo = formula.lower()
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comments[e] )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "maslen1996_{lo}_{e.lower()}"
element = "{e}"

''' for e in ( el, 'O' ) )
    titles = { '8b' : f'{el} on 8b', '24d' : f'{el} on 24d',
               'O' : 'O, diagonal', 'O_offdiag' : 'O, off-diagonal' }
    plots_uij = ''
    for key, ( _, _, comps, _ ) in sites.items():
        n = 2 * len( comps )
        more = ( f'max_shown = {n}\nmax_shown_reason = '
                 + q( 'A curve and a measured value for each of the four'
                      ' components that are not zero by symmetry.' ) + '\n'
                 if n > 6 else '' )
        plots_uij += f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {titles[key]}"
cfg = [""]
comment = {q( uij_comment( key ) )}
xmin = 5
xmax = 1000
{more}
[[plot.data]]
literature = "maslen1996_{lo}_uij_{key.lower()}"

'''
    return f'''\
# Validation of {fn} against the entropy of the NBS
# tables, the heat capacity and entropy measured by calorimetry, and the
# displacements of {el} and O from X-ray diffraction on a single crystal.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "wagman1982_{lo}_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "goldstein1959_{lo}_entropy"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "goldstein1959_{lo}"
divide_by = 5
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
comment = {q( vdos_comment )}
no_data_reason = {q( no_vdos )}
'''

def export_maslen():
    # The displacements of Maslen et al. 1996: Ueq per element and the uij
    # of each site.
    lo = formula.lower()
    for e, u in maslen_ueq().items():
        what = ( ', averaged over the 8b and 24d sites weighted 1:3 by'
                 ' multiplicity,' if e == el else '' )
        compare.export_literature(
            f'maslen1996_{lo}_{e.lower()}', maslen_ref, 'Mean squared'
            f' displacement (Ueq, the mean of U11, U22 and U33) of {e} in'
            f' {formula}{what}' + maslen_how, 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( u, 5 ) ] } ] )
    for key, ( _, pos, comps, sym ) in sites.items():
        k = '8b' if key == '8b' else '24d' if key == '24d' else 'O'
        where = f'{el} on {key}' if k != 'O' else 'O'
        compare.export_literature(
            f'maslen1996_{lo}_uij_{key.lower()}', maslen_ref, 'Anisotropic'
            f' displacements {", ".join( comps )} of {where} in {formula}'
            + ( f' ({sym} by symmetry)' if sym else '' ) + ','
            + maslen_how.removesuffix( '.' ) + ', at the position of the'
            f' site in {fn}.', 'uij',
            [ { 'site' : 'O' if k == 'O' else el, 'position' : pos,
                'component' : c, 'temperatures_K' : [ 293.0 ],
                'uij_AA2' : [ maslen_uij[k][components.index( c )] ] }
              for c in comps ] )

def datalib():
    # Files for ncrystal-datalib: validation plots, the displacements of
    # Maslen et al. 1996, the entropy of the NBS tables, and the data file
    # with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    export_maslen()
    gref = { 'authors' : [ 'H.W.Goldstein', 'E.F.Neilson', 'P.N.Walsh',
                           'D.White' ], 'title' : 'The heat capacities of'
             ' yttrium oxide (Y2O3), lanthanum oxide (La2O3) and neodymium'
             ' oxide (Nd2O3) from 16 to 300 K', 'publication' : 'The Journal'
             ' of Physical Chemistry 63 (1959) 1445-1449', 'year' : 1959,
             'doi' : goldstein_doi }
    how = ( f' of cubic {formula} per mol of {formula}, by adiabatic'
            ' calorimetry on 60.868 g of powder (purity above 99.9%), in'
            ' thermochemical calories (4.184 J) in the publication.' )
    T, cp = goldstein( 1 )
    compare.export_literature(
        f'goldstein1959_{formula.lower()}', gref, 'Heat capacity Cp' + how
        + ' Measured points of Table I.', 'heat_capacity',
        [ { 'temperatures_K' : [ float( t ) for t in T ],
            'cp_J_per_K_mol' : [ round( float( c ), 3 ) for c in cp ] } ] )
    T2, _, S2 = goldstein( 2 )
    compare.export_literature(
        f'goldstein1959_{formula.lower()}_entropy', gref, 'Entropy' + how
        + ' Table II, from the smoothed Cp, with 0.112 cal/(K mol) from a'
        ' Debye extrapolation below 16 K, S(298.16 K) to 0.07 cal/(K mol).',
        'entropy', [ { 'temperatures_K' : [ float( t ) for t in T2 ],
                       's_J_per_K_mol' : [ round( float( v ), 3 )
                                           for v in S2 ] } ] )
    compare.export_literature(
        f'wagman1982_{formula.lower()}_entropy', { 'authors' : [
            'D.D.Wagman', 'W.H.Evans', 'V.B.Parker', 'R.H.Schumm', 'I.Halow',
            'S.M.Bailey', 'K.L.Churney', 'R.L.Nuttall' ], 'title' : 'The NBS'
            ' tables of chemical thermodynamic properties. Selected values for'
            ' inorganic and C1 and C2 organic substances in SI units',
            'publication' : 'Journal of Physical and Chemical Reference Data'
            ' 11 (1982), Supplement 2', 'year' : 1982,
            'url' : 'https://srd.nist.gov/JPCRD/jpcrdS2Vol11.pdf' },
        f'Standard entropy of crystalline {formula} at 298.15 K per mol of'
        f' {formula}, from Table 61 of the publication. An evaluation, which'
        ' does not give its sources, so shown as calculated.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ], 's_J_per_K_mol' : [ nbs_s298 ] } ],
        calculated = True )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        cv, s = thermo( f, [ 298.15 ] )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}; harmonic Cv {cv[0]:.2f} and S {s[0]:.2f} '
               'J/(K mol) at 298.15K' )
        for e in ( el, 'O' ):
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for e, v in phonondb()['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in phonondb()['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}' )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_gdos( plt )
    plot_msd()
    plot_thermo()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
