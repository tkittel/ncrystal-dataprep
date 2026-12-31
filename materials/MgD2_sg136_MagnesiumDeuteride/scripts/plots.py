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
# Mg-D distances, msd against the Biso of Bortz et al. 1999, and VDOS curves
# (of the file, and from phonondb, also per principal axis of the
# displacements). Also the files for ncrystal-datalib: the validation page
# with the phonondb variant and the msd of Bortz et al. 1999.

import csv
import json
import math

import NCrystal as NC
import numpy as np
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots, review

def table( f ):
    # Rows of a table of input/ (comment lines skipped).
    with ( matutils.subdir( 'input' ) / f ).open() as fh:
        return list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )

def bortz():
    # alpha-MgD2 of Bortz et al., J. Alloys Compd. 287 (1999) L4, neutron
    # powder diffraction at 260 K on a sample of about equal parts of alpha-
    # and gamma-MgD2: a, c (Aa) and x of D, {element: (Biso, error)} (Aa^2)
    # of Table 1, and Mg-D (Aa, error) apical (x2) and equatorial (x4) of
    # Table 2.
    t1 = { r['atom'] : r for r in table( 'bortz1999_table1.csv' )
           if r['phase'] == 'alpha-MgD2' }
    d = t1['D']
    cell = ( float( d['a'] ), float( d['c'] ), float( d['x/a'] ) )
    biso = { e : ( float( t1[e]['Biso'] ), float( t1[e]['sd_Biso'] ) )
             for e in ( 'D', 'Mg' ) }
    t2 = { r['neighbour or angle'] : r for r in table( 'bortz1999_table2.csv' )
           if r['phase'] == 'alpha-MgD2' and r['central atom'] == 'Mg' }
    mgd = tuple( ( float( t2[k]['value'] ), float( t2[k]['sd'] ) )
                 for k in ( '2 D', '4 D' ) )
    return cell, biso, mgd

def kohlmann():
    # alpha-MgD2 of Kohlmann et al., Z. Kristallogr. 223 (2008) 706, Table
    # 1, at ambient pressure (room temperature): a, c (Aa) and x of D, and
    # Mg-D (Aa, error) apical (x2) and equatorial (x4).
    t = { r['parameter'] : r for r in table( 'kohlmann2008_table1.csv' ) }
    assert t['p/GPa']['col1'] == '10^-4'
    v = lambda k: ( float( t[k]['col1'] ), float( t[k]['sd_col1'] ) ) # noqa: E731
    cell = ( v( 'a(MgD2)/pm' )[0] / 100, v( 'c(MgD2)/pm' )[0] / 100,
             v( 'x(D)' )[0] )
    mgd = tuple( ( round( d / 100, 6 ), round( e / 100, 6 ) ) for d, e in (
        v( 'd(Mg-D_apical)/pm (x2)' ), v( 'd(Mg-D_equatorial)/pm (x4)' ) ) )
    return cell, mgd

B2U = 1 / ( 8 * math.pi**2 )

def bortz_msd():
    # {element: (msd, error)} (Aa^2) at 260 K from the Biso of Bortz et al.
    return { e : ( B2U * b, B2U * db ) for e, ( b, db ) in bortz()[1].items() }

def dyn():
    # (label, file) of the VDOS curves compared.
    return ( ( compare.old( 'Campi and Bernasconi (PBE, DFPT)' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'phonondb (PBEsol, MgH2 with the mass of'
                                  ' D)' ),
               matutils.subdir( 'output' ) / fn_phonondb ) )

def plot_msd():
    b = bortz_msd()
    review.plot_msd( dyn(), ( 'D', 'Mg' ), [ ( compare.measured(
        'Bortz 1999, neutron powder, Biso' ), 260,
        { e : v for e, ( v, _ ) in b.items() } ) ], tmax = 600 )
    for lbl, f in dyn():
        m = msd_at( f, 260 )
        print( f'msd at 260K, {lbl}: ' + ', '.join(
            f'{e} {m[e]:.4f} Aa^2 ({100 * ( m[e] / v - 1 ):+.0f}%,'
            f' {( m[e] - v ) / dv:+.1f} sd)' for e, ( v, dv ) in b.items() ) )

def mgd_distances( a, c, x ):
    # Rutile type, D at 4f (x,x,0): two apical and four equatorial Mg-D.
    return ( math.sqrt( 2.0 ) * x * a,
             math.sqrt( 2.0 * ( ( 0.5 - x ) * a )**2 + ( 0.5 * c )**2 ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( str( matutils.subdir( 'results' ) / fn )
                   + ';temp=293.15K;comp=bragg' )
    old = NC.load( str( inp / fn ) + ';temp=293.15K;comp=bragg' )
    hd = [ ( 'H', 'D' ) ]
    curves = [
        ( 'new file', new, '-' ),
        ( 'COD 2310994 (H->D)', plots.bragg_from_cif(
            inp / 'cod_2310994.cif', new.info, remap = hd ), ':' ),
        ( 'old file (COD 2310000)', old, '-' ),
        ( 'COD 4124639, MgH2 (H->D)', plots.bragg_from_cif(
            inp / 'cod_4124639.cif', new.info, remap = hd ), '--' ),
        ( 'mp-23710, MgH2 DFT (H->D)', plots.bragg_from_cif(
            inp / 'mp-23710.cif', new.info, remap = hd ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'MgD2 at 293.15 K, structures compared' )
    ax.set_xlim( 0.5, 7.0 )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'structures.svg' )

def plot_distances( plt ):
    # Against Kohlmann et al. 2008 (neutron powder diffraction, ambient).
    entries = [ ( 'old', 4.5618, 3.0205, 0.3051 ),
                ( 'new', 4.5025, 3.0123, 0.306 ),
                ( 'DFT', 4.469612860, 3.006221720, 0.304444780 ) ]
    bortz_cell, _, bortz_mgd = bortz()
    kcell, kmgd = kohlmann()
    kohlmann_mgd = [ ( name, *d ) for name, d in zip(
        ( 'apical (x2)', 'equatorial (x4)' ), kmgd, strict = True ) ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    print( 'Mg-D of the Bortz 1999 structure:', ' '.join(
        f'{d:.4f}' for d in mgd_distances( *bortz_cell ) ), 'Aa (Table 2:',
        ' '.join( f'{d:.4f}' for d, _ in bortz_mgd ) + ')' )
    for name, ( a, c, x ), mgd in ( ( 'Bortz 1999 (260K)', bortz_cell,
                                       bortz_mgd ),
                                     ( 'Kohlmann 2008 (ambient)', kcell,
                                       kmgd ) ):
        print( f'{name}: a {a:.4f} c {c:.4f} Aa, V {a * a * c:.3f} Aa^3'
               f' ({100 * ( a * a * c / 4.5025**2 / 3.0123 - 1 ):+.2f}% from'
               f' the file), x {x}, mean Mg-D'
               f' {( 2 * mgd[0][0] + 4 * mgd[1][0] ) / 6:.4f} Aa' )
    for i, ( ax, ( name, dk, ek ) ) in enumerate( zip( axs, kohlmann_mgd,
                                                       strict = True ) ):
        ax.axhspan( dk - ek, dk + ek, color = 'C2', alpha = 0.3,
                    label = 'Kohlmann 2008' )
        ax.axhline( dk, color = 'C2', lw = 1 )
        for j, ( _, a, c, x ) in enumerate( entries ):
            ax.plot( [ j ], [ mgd_distances( a, c, x )[i] ], 'o',
                     color = f'C{j if j < 2 else 3}' )
        db, eb = bortz_mgd[i]
        ax.errorbar( [ len( entries ) ], [ db ], [ eb ], fmt = 'o',
                     mfc = 'none', color = 'k', label = 'Bortz 1999 (260K)' )
        ax.set_xticks( range( len( entries ) + 1 ),
                       [ e[0] for e in entries ] + [ 'Bortz' ] )
        ax.set_xlim( -0.5, len( entries ) + 0.5 )
        ax.set_title( f'Mg-D, {name}' )
    axs[0].set_ylabel( 'Distance [Aa]' )
    axs[0].legend( frameon = False, loc = 'upper right' )
    plots.save( fig, 'mgd_distances.svg' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    lines = f.read_text().splitlines()
    keys = lines[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_vdos( plt ):
    E, ph = read_curves()
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, ( 'D', 'Mg' ), strict = True ):
        di = next( d for d in info.dyninfos
                   if d.atomData.displayLabel() == el )
        eg, dens = di.vdosOrigEgrid(), np.asarray( di.vdosOrigDensity() )
        x = np.linspace( eg[0], eg[-1], len( dens ) )
        y = dens / np.trapezoid( dens, x )
        ax.plot( 1e3 * x, y / 1e3, lw = 1, label = 'file (PBE, Campi and '
                 'Bernasconi)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'H mass set to D)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.legend( frameon = False, fontsize = 8 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def plot_vdos_axes( plt ):
    E, ph = read_curves()
    sites = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                        .read_text() )['sites']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'D', 'D at (.194,.806,1/2)' ),
                                          ( 'Mg', 'Mg at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( sites[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1,
                 label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( title, loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos_axes.svg' )

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def mean_energy( f, el ):
    E, g = compare.full_vdos( f, el )
    return 1e3 * np.trapezoid( E * g, E ) / np.trapezoid( g, E )

def validation():
    f = matutils.subdir( 'results' ) / fn
    fpd = matutils.subdir( 'output' ) / fn_phonondb
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    parts = [ f'{m[el]:.4f} and {mpd[el]:.4f} Aa^2 for {el}'
              f' ({rel( mpd[el], m[el] )})' for el in ( 'D', 'Mg' ) ]
    me = [ f'{mean_energy( f, el ):.1f} and {mean_energy( fpd, el ):.1f}'
           f' meV for {el}' for el in ( 'D', 'Mg' ) ]
    reason = (
        'VDOS calculated with phonopy from the PBEsol phonon calculation of'
        ' MgH2 in phonondb (mp-23710, with Born charges), with the mass of D'
        ' instead of H, at its relaxed cell, against the PBE calculation by'
        f' density functional perturbation theory of {fn}. The mean squared'
        f' displacements at 293 K of the two files are {parts[0]} and'
        f' {parts[1]}, the mean phonon energies {me[0]} and {me[1]}.' )
    no_data = (
        'No measured phonon spectrum of MgD2 was found.' )
    b = bortz_msd()
    m260, mpd260 = msd_at( f, 260 ), msd_at( fpd, 260 )
    def msd_comment( el ):
        v, dv = b[el]
        return (
            f'Biso of {el} from neutron powder diffraction at 260 K (Bortz et'
            ' al. 1999, a sample of about equal parts of alpha- and'
            f' gamma-MgD2): msd {v:.4f}({round( 1e4 * dv )}) Aa^2. {fn}'
            f' gives {m260[el]:.4f} Aa^2 ({rel( m260[el], v )}), the phonondb'
            f' variant {mpd260[el]:.4f} Aa^2 ({rel( mpd260[el], v )}).'
            + ( ' Powder Biso are often low, and Mg lies below both'
                ' curves.' if el == 'Mg' else '' )
            + ( ' Zachariasen et al. 1963 refined only an overall B ='
                ' 2.0(5) Aa^2, at a temperature not stated (not shown).'
                if el == 'D' else '' ) )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "bortz1999_mgd2_{el.lower()}"
element = "{el}"

''' for el in ( 'D', 'Mg' ) )
    return f'''\
# Validation of {fn}: the displacements of D and Mg
# from neutron powder diffraction at 260 K, and the phonon spectra against
# those of a second calculation.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol, MgH2 with the mass of D)"
reason = {q( reason )}
extra = true

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_data )}
'''

def datalib():
    # Files for ncrystal-datalib: the validation page, the data file with
    # the phonon spectra of phonondb and the msd of Bortz et al. 1999.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'M.Bortz', 'B.Bertheville', 'G.Boettger',
                          'K.Yvon' ], 'title' : 'Structure of the high'
            ' pressure phase gamma-MgH2 by neutron powder diffraction',
            'publication' : 'Journal of Alloys and Compounds 287 (1999)'
            ' L4-L6', 'year' : 1999, 'doi' : '10.1016/S0925-8388(99)00028-6' }
    for el, ( v, dv ) in bortz_msd().items():
        compare.export_literature(
            f'bortz1999_mgd2_{el.lower()}', ref, 'Mean squared displacement'
            f' of {el} in alpha-MgD2 at 260 K, Biso/(8 pi^2) with the Biso of'
            ' Table 1 of the publication, from neutron powder diffraction'
            ' (D1A, 1.911 Aa) on a sample of about equal parts of alpha- and'
            ' gamma-MgD2 with traces of MgO, Rietveld refinement of both'
            ' phases.', 'msd', [ { 'temperatures_K' : [ 260.0 ],
                                   'msd_AA2' : [ round( v, 5 ) ],
                                   'msd_err_AA2' : [ round( dv, 5 ) ] } ] )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_distances( plt )
    plot_msd()
    plot_vdos( plt )
    plot_vdos_axes( plt )
    datalib()

if __name__ == '__main__':
    main()
