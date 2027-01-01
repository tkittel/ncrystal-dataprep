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
# with and without uij, VDOS curves (of the file, of the Materials Project,
# proposed, and of phonondb), msd against the X-ray Ueq of Papiernik et al.
# 1982, heat capacity and entropy against the calorimetry of Westrum 1965
# (on monoclinic beta-ZrF4, with the Materials Project phonons of both
# forms), and total cross sections. Also checks (uij orientation with
# independent structure factors, the low energy part of the curves, the
# free-atom cross section of F) and the files for ncrystal-datalib:
# validation plots for the proposed data file, the measured data and the
# phonondb candidate.

import csv
import json

import NCrystal as NC
import numpy as np
from phonons import cell, sites
from produce import HALL, fn, fn_phonondb, site_list, westrum
from scipy.interpolate import PchipInterpolator

from ncdataprep import compare, matutils, plots, review

elements = ( 'Zr', 'F' )
fractions = { 'Zr' : 0.2, 'F' : 0.8 }
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
MP = compare.proposed( 'Materials Project mp-561384 (DFT)' )
PDB = compare.candidate( 'phonondb mp-561384 (PBEsol, unstable)' )
B2U = 1 / ( 8 * np.pi**2 )

def files():
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( MP, matutils.subdir( 'output' ) / fn ),
             ( PDB, matutils.subdir( 'output' ) / fn_phonondb ) )

def phonopy( key ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def value( text ):
    # A number as printed, with its esd in the last digits in brackets.
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def papiernik():
    # Ueq (Aa^2) with esd per site of Tableau 1 of Papiernik et al. 1982, and
    # per element (averaged over the sites by multiplicity).
    f = matutils.subdir( 'input' ) / 'papiernik1982_table1.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    site = { r['site'] : ( int( r['wyckoff'][:-1] ),
                           *( x * B2U for x in value( r['Beq'] ) ) )
             for r in rows }
    el = {}
    for e in elements:
        s = [ v for k, v in site.items() if k.startswith( e ) ]
        w = sum( n for n, *_ in s )
        el[e] = ( sum( n * u for n, u, _ in s ) / w,
                  sum( ( n * du )**2 for n, _, du in s )**0.5 / w )
    return site, el

def absorption():
    # Change of U (Aa^2) from leaving out the absorption correction in the
    # refinement of Papiernik et al. 1982 (p. 2348: sphere-like crystal of
    # mean radius 0.14 mm, mu(Mo Ka) = 44 1/cm, theta 1 to 40 deg): the
    # transmission of a sphere (mean over a grid of points inside it of the
    # attenuation along the paths in and out) rises with theta, so the
    # refined B is low by half the slope of ln(transmission) against
    # (sin(theta)/lambda)^2, fitted with weights for reflections uniform in
    # reciprocal space.
    mur, lam = 44.0 * 0.014, 0.71073
    x = np.linspace( -1, 1, 81 )[:-1] + 1 / 80
    p = np.stack( np.meshgrid( x, x, x ), -1 ).reshape( -1, 3 )
    p = p[( p * p ).sum( 1 ) < 1]
    def path( d ):
        b = p @ d
        return -b + np.sqrt( b * b - ( p * p ).sum( 1 ) + 1 )
    th = np.radians( np.linspace( 1, 40, 40 ) )
    a = [ np.mean( np.exp( -mur * ( path( np.array( [ -1.0, 0, 0 ] ) )
          + path( np.array( [ np.cos( 2 * t ), np.sin( 2 * t ), 0 ] ) ) ) ) )
          for t in th ]
    w = np.sin( th )**2 * np.cos( th )
    slope = np.polyfit( ( np.sin( th ) / lam )**2, np.log( a ), 1,
                        w = np.sqrt( w ) )[0]
    return slope / 2 * B2U

def msd_at( f, t ):
    return review.msd_at( f, t )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def with_uij( comp_sites ):
    # The proposed file with other sites (element, x, y, z[, uij]).
    new = NC.createInfo( str( matutils.subdir( 'output' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 84 )
    c.set_atomsites( comp_sites )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'output' ) / fn, ';comp=bragg' )
    old = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer( str( matutils.subdir( 'results' ) / fn ) )
    c.transfer_dyninfo_objects( new.info, strict = True )
    structs = [
        ( 'proposed file (uij of mp-561384)', new, '-' ),
        ( 'released file (no uij), dynamics of the proposed file',
          NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' ),
          '--' ),
        ( 'COD 2108041 (Papiernik et al. 1982), isotropic',
          plots.bragg_from_cif( inp / 'cod_2108041.cif', new.info ), ':' ),
        ( 'mp-561384 (DFT), isotropic',
          plots.bragg_from_cif( inp / 'mp-561384.cif', new.info ), '-.' ),
        ( 'proposed file, uij of phonondb',
          with_uij( site_list( 'phonondb' ) ), ':' ) ]
    del old
    review.plot_structures( structs, 0, 'alpha-ZrF4',
                            wl = np.linspace( 0.5, 8.0, 3001 ) )

def check_uij():
    f = str( matutils.subdir( 'output' ) / fn )
    review.check_uij( f, site_list(), HALL,
                      lambda _el, u: u[:3] + [ -x for x in u[3:] ],
                      'off-diagonal uij negated' )

def plot_vdos():
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
               for lbl, f in files() ]
    review.plot_vdos( curves, fractions, 0.085 )

def low_energy():
    # Share of the msd at 293.15 and 20K from below the grid start of each
    # file (where NCrystal extends the curves as E^2), and the slope of the
    # first points of the curves (2 for E^2), and their weight below 10meV.
    for lbl, f in files():
        info = NC.createInfo( str( f ) )
        for di in info.dyninfos:
            el = di.atomData.displayLabel()
            E, g = compare.full_vdos( f, el )
            e0 = di.vdosOrigEgrid()[0]
            d = np.asarray( di.vdosOrigDensity() )
            de = ( di.vdosOrigEgrid()[1] - e0 ) / ( len( d ) - 1 )
            slope = np.log( d[3] / d[0] ) / np.log( ( e0 + 3 * de ) / e0 )
            out = []
            for t in ( 293.15, 20.0 ):
                x = E[1:] / ( 2 * compare.KB * t )
                w = np.concatenate( ( [ 0.0 ], g[1:] / E[1:] / np.tanh( x ) ) )
                tot = np.trapezoid( w, E )
                low = e0 >= E
                lo = np.trapezoid( w[low], E[low] )
                out.append( f'{100 * lo / tot:.1f}% at {t:g}K' )
            w10 = np.trapezoid( g[E <= 0.01], E[E <= 0.01] )
            print( f'{lbl}, {el}: grid from {1e3 * e0:.2f} meV, slope of the'
                   f' first points {slope:.2f}, msd from below it: '
                   + ', '.join( out ) + f', weight below 10 meV {w10:.1%}' )

def plot_msd():
    _, el = papiernik()
    mp = phonopy( 'mp' )['elements']
    review.plot_msd( files(), elements, [
        ( compare.measured( 'Papiernik et al. 1982 (X-ray), Ueq' ), 293,
          { e : v[0] for e, v in el.items() } ) ],
        calculated = [ ( 'Materials Project, phonopy (9x9x9 mesh)', 293.15,
                         { e : v['msd'] for e, v in mp.items() } ) ],
        tmax = 800 )

def beta_mp():
    th = phonopy( 'mp_beta' )['thermal']
    return np.array( th['temperatures'] ), np.array( th['cv'] ), \
        np.array( th['s'] )

def thermo_table():
    # T, Cp, S (J/(K mol ZrF4)) of Westrum 1965 (beta-ZrF4), up to 300K
    # (without the row at 273.15K, between those of the grid).
    w = westrum()
    T = np.array( sorted( t for t in w if t != 273.15 ) )
    return T, np.array( [ w[t][0] for t in T ] ), \
        np.array( [ w[t][1] for t in T ] )

def scale_beta( T, S ):
    # Relative change of the phonon energies of beta-ZrF4 of the Materials
    # Project (only its thermal properties are kept) for its harmonic entropy
    # to equal S (J/(K mol ZrF4)) at temperatures T, as compare.softening:
    # scaling the energies by 1 + f is T divided by 1 + f (its entropy
    # interpolated in log-log).
    Tb, _, sb = beta_mp()
    t = np.exp( PchipInterpolator( np.log( sb ), np.log( Tb ) )(
        np.log( S ) ) )
    return np.asarray( T ) / t - 1

def plot_thermo():
    # Cv of the files (per mol ZrF4) and of the Materials Project phonons of
    # beta-ZrF4 against the Cp of Westrum 1965 (beta-ZrF4), their ratios, and
    # the relative change of the phonon energies implied by its entropy.
    plt = plots.plt()
    T, cp, S = thermo_table()
    Tb, cvb, _ = beta_mp()
    sel = np.isin( Tb, T )
    Tc = np.linspace( 2, 300, 300 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ lb for lb, _ in files() ] ), strict = True ):
        axs[0].plot( Tc, 5 * compare.cv_file( f, Tc ), label = lbl, **st )
        axs[1].plot( T, 5 * compare.cv_file( f, T ) / cp - 1, **st )
        axs[2].plot( T, 100 * compare.softening_file( f, T, S / 5 ), **st )
    lb = 'Materials Project mp-1194272 (beta-ZrF4, phonopy)'
    kw = { 'color' : 'C1', 'lw' : 1, 'ls' : '-.' }
    axs[0].plot( Tb[sel], cvb[sel], label = lb, **kw )
    axs[1].plot( Tb[sel], cvb[sel] / cp - 1, **kw )
    axs[2].plot( T, 100 * scale_beta( T, S ), **kw )
    axs[0].plot( T, cp, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Cp, Westrum 1965 (beta-ZrF4)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol ZrF4)]' )
    axs[1].set_ylabel( 'Cv / Cp(beta) - 1' )
    axs[1].set_ylim( -0.3, 1.0 )
    axs[2].set_ylabel( 'Phonon energies from\nentropy of beta [%]' )
    axs[2].set_ylim( -10, 100 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'thermo.svg' )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file, positive where the measured entropy is lower)
    # of each file and of beta-ZrF4 of the Materials Project, against
    # Westrum 1965, at temperatures ts.
    T, cp, S = thermo_table()
    Tb, cvb, _ = beta_mp()
    out = {}
    for lbl, f in files():
        out[lbl] = ( 5 * compare.cv_file( f, T ) / cp - 1,
                     compare.softening_file( f, T, S / 5 ) )
    sel = np.isin( Tb, T )
    out['beta'] = ( cvb[sel] / cp - 1, scale_beta( T, S ) )
    return list( T ), out

def polymorphs( ts ):
    # Cv and S of beta over alpha (Materials Project phonons, phonopy), minus
    # one, at temperatures ts.
    a, b = phonopy( 'mp' )['thermal'], phonopy( 'mp_beta' )['thermal']
    i = [ a['temperatures'].index( t ) for t in ts ]
    return ( [ b['cv'][k] / a['cv'][k] - 1 for k in i ],
             [ b['s'][k] - a['s'][k] for k in i ] )

def print_thermo():
    T, out = thermo_numbers()
    ts = ( 20, 30, 50, 100, 200, 298.15 )
    for lbl, ( c, s ) in out.items():
        print( f'{lbl}: Cv/Cp(Westrum)-1 and energies from S at ' + ', '.join(
            f'{t:g}K {c[T.index( t )]:+.3f} {100 * s[T.index( t )]:+.1f}%'
            for t in ts ) )
    dc, ds = polymorphs( ts )
    print( 'Materials Project, beta over alpha: Cv ' + ', '.join(
        f'{t:g}K {100 * x:+.1f}%' for t, x in zip( ts, dc, strict = True ) )
           + '; S difference ' + ', '.join(
               f'{t:g}K {x:+.2f}' for t, x in zip( ts, ds, strict = True ) )
           + ' J/(K mol ZrF4)' )
    for lbl, f in files():
        print( f'{lbl}: S at 298.15K'
               f' {5 * compare.entropy_file( f, [ 298.15 ] )[0]:.2f}'
               ' J/(K mol ZrF4), Cv at 20, 50, 100, 298.15K ' + ', '.join(
                   f'{5 * x:.3f}' for x in compare.cv_file(
                       f, [ 20, 50, 100, 298.15 ] ) ) )

def plot_xs():
    f = files()
    review.plot_xs( [ ( 'NCrystal 4.4.6 (curves of the released file)',
                        f[0][1], '--' ),
                      ( 'proposed file', f[1][1], '-' ) ], ( 293.15, 77 ) )

def xs_numbers():
    # Ratios of the cross sections of the proposed file to the released one
    # at 293.15K.
    old, new = ( f for _, f in files()[:2] )
    for cfg, what in ( ( ';comp=bragg', 'Bragg' ), ( '', 'total' ) ):
        a, b = load( old, cfg ), load( new, cfg )
        wl = np.array( [ 0.5, 1.0, 1.5, 2.5, 4.0, 6.0, 8.0, 12.0 ] )
        xa = compare.total_xs( a, wl ) if not cfg else a.scatter.xsect(
            wl = wl )
        xb = compare.total_xs( b, wl ) if not cfg else b.scatter.xsect(
            wl = wl )
        print( f'{what} cross section, proposed over released file at'
               ' 293.15K: ' + ', '.join(
                   f'{w:g}Aa {y / x:.3f}' for w, x, y
                   in zip( wl, xa, xb, strict = True ) ) )

def free_f():
    # Free-atom scattering cross section of F of NCrystal against Koester et
    # al. (EXFOR 21660016, measured on MgF2 powder at 1.26 and 5.19 eV).
    E, xs, cols = compare.exfor( '21660016' )
    nc = NC.atomDB( 'F' ).freeScatteringXS()
    print( 'F free scattering cross section, EXFOR 21660016: ' + ', '.join(
        f'{e:g} eV {x:.3f}({1000 * d:.0f}) b' for e, x, d in zip(
            E, xs, cols['DATA-ERR'], strict = True ) )
           + f', NCrystal {nc:.3f} b' )

def summary():
    review.summary( files(), elements )
    review.phonopy_summary( ( 'mp', 'phonondb' ) )
    site, el = papiernik()
    print( 'Papiernik et al. 1982, Ueq per site: ' + ', '.join(
        f'{k} {u:.5f}({1e5 * d:.0f})' for k, ( _, u, d ) in site.items() ) )
    print( 'Papiernik et al. 1982, Ueq per element: ' + ', '.join(
        f'{k} {u:.5f}({1e5 * d:.0f})' for k, ( u, d ) in el.items() ) )
    du = absorption()
    print( f'Absorption left out by Papiernik et al. 1982: U low by {du:.5f}'
           ' Aa^2, Ueq with it: ' + ', '.join(
               f'{e} {el[e][0] + du:.5f}' for e in elements ) )
    for lbl, f in files():
        m = msd_at( f, 293 )
        print( f'{lbl}: msd at 293K over Ueq: ' + ', '.join(
            f'{e} {m[e] / el[e][0]:.3f}' for e in elements )
               + ', over Ueq with absorption: ' + ', '.join(
            f'{e} {m[e] / ( el[e][0] + du ):.3f}' for e in elements ) )
    print( 'Sites of the file and of COD 2108041:', list( sites ) )

def pct( x ):
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def rel( x, y ):
    return f'{100 * ( x / y - 1 ):+.0f}%'

def validation():
    T, out = thermo_numbers()
    at = { t : T.index( t ) for t in ( 20, 30, 50, 100, 200, 298.15 ) }
    f, fpd = ( p for _, p in files()[1:] )
    cmp_, spd_ = out[MP], out[PDB]
    cb = out['beta'][0]
    Tb, _, sb = beta_mp()
    dsb = sb[list( Tb ).index( 298.15 )] - thermo_table()[2][at[298.15]]
    dc, ds = polymorphs( ( 20, 50, 100, 298.15 ) )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    _, el = papiernik()
    th = phonopy( 'phonondb' )['thermal']
    reason = (
        'VDOS and uij from the PBEsol phonon calculation of phonondb'
        ' (mp-561384, 1x1x2 supercell, without Born charges). It is'
        f' unstable: {100 * th["imaginary_fraction"]:.1f}% of the modes are'
        f' imaginary (down to {th["min_frequency_THz"]:.1f} THz) and left'
        ' out. Its mean squared displacements at 293 K,'
        f' {mpd["Zr"]:.4f} (Zr) and {mpd["F"]:.4f} Aa^2 (F), are'
        f' {rel( mpd["Zr"], el["Zr"][0] )} and {rel( mpd["F"], el["F"][0] )}'
        ' from the Ueq measured by X-ray diffraction (Papiernik et al. 1982,'
        f' Materials Project: {rel( m["Zr"], el["Zr"][0] )} and'
        f' {rel( m["F"], el["F"][0] )}).' )
    def p0( x ):
        return f'{100 * x:+.0f}%'
    def u0( x ):
        return f'{100 * abs( x ):.0f}%'
    cp_comment = (
        'Smoothed heat capacity of Westrum 1965 (adiabatic calorimetry from'
        ' 6 to 302 K, Table II of the publication) on monoclinic beta-ZrF4,'
        ' the stable form, as no measurement on tetragonal alpha-ZrF4 was'
        ' found. The two forms differ: the Materials Project phonons give'
        f' beta a harmonic Cv {u0( dc[0] )}, {u0( dc[1] )} and'
        f' {u0( dc[2] )} above alpha at 20, 50 and 100 K. The same'
        ' calculation for beta (mp-1194272) is'
        f' {u0( cb[at[20]] )}, {u0( cb[at[50]] )} and {u0( cb[at[100]] )}'
        ' above the measured Cp at these temperatures, so its low energy'
        ' modes are too soft, and those of alpha probably too. The harmonic'
        f' Cv of {fn} is {p0( cmp_[0][at[20]] )}, {p0( cmp_[0][at[50]] )}'
        f' and {p0( cmp_[0][at[100]] )} from the Cp of beta, that of phonondb'
        f' (unstable) {p0( spd_[0][at[20]] )}, {p0( spd_[0][at[50]] )} and'
        f' {p0( spd_[0][at[100]] )}.' )
    s_comment = (
        'Entropy of Westrum 1965 (Table II of the publication, up to 300 K)'
        ' and of NIST-JANAF table F-144 (an evaluation, which follows Westrum'
        ' 1965 below 300 K and drop calorimetry above), both of monoclinic'
        ' beta-ZrF4. The Materials Project phonons give beta an entropy'
        f' {ds[3]:.1f} J/(K mol ZrF4) above alpha at 298.15 K, and the same'
        ' calculation for beta exceeds the measured entropy by'
        f' {dsb:.1f} J/(K mol ZrF4)'
        f' there. The entropy of beta implies phonon energies'
        f' {pct( cmp_[1][at[298.15]] )}'
        f' {"above" if cmp_[1][at[298.15]] > 0 else "below"} those of {fn}'
        ' at 298.15 K.' )
    du = absorption()
    def msd_comment( e ):
        rng = { 'Zr' : '', 'F' : ( ' (the average over the six sites of F,'
                                   ' weighted by their multiplicities, of'
                                   ' Ueq from 0.0074 to 0.0106 Aa^2)' ) }[e]
        return (
            f'Ueq of {e} from the single crystal X-ray diffraction of'
            ' Papiernik et al. 1982 at room temperature (taken as 293 K, as in'
            ' COD 2108041), from Beq of Tableau 1 of the publication:'
            f' {el[e][0]:.5f}({1e5 * el[e][1]:.0f}) Aa^2{rng}. At 293 K'
            f' {fn} gives {m[e]:.4f} Aa^2 ({rel( m[e], el[e][0] )}), phonondb'
            f' {mpd[e]:.4f} Aa^2 ({rel( mpd[e], el[e][0] )}). The refinement'
            ' made no absorption correction (muR = 0.6), which lowers refined'
            ' displacements: the transmission of a sphere with this muR, over'
            ' the measured range of theta (1 to 40 deg), gives U low by'
            f' {du:.4f} Aa^2. With it, Ueq is {el[e][0] + du:.4f} Aa^2, and'
            f' {fn} is {rel( m[e], el[e][0] + du )} from it, phonondb'
            f' {rel( mpd[e], el[e][0] + du )}. Thermal diffuse scattering,'
            ' not corrected either, lowers refined displacements further.'
            ' The anisotropic displacements were deposited, not published.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment( e ) )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "papiernik1982_zrf4_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} (alpha-ZrF4) against the displacements
# measured by X-ray diffraction and the heat capacity and entropy measured on
# monoclinic beta-ZrF4.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol, unstable)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity (of beta-ZrF4)"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "westrum1965_zrf4"
divide_by = 5
gamma = [0, 0]
note = "monoclinic beta-ZrF4"

[[plot]]
kind = "entropy"
title = "entropy (of beta-ZrF4)"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "westrum1965_zrf4_entropy"
divide_by = 5
gamma = [0, 0]
note = "monoclinic beta-ZrF4"

[[plot.data]]
literature = "janaf_f144_zrf4_entropy"
divide_by = 5
gamma = [0, 0]
note = "monoclinic beta-ZrF4"

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of alpha-ZrF4 was found."
'''

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    wref = { 'authors' : [ 'E.F.Westrum,Jr.' ], 'title' : 'Zirconium'
             ' Tetrafluoride - Heat Capacity and Thermodynamic Properties from'
             ' 5 to 307 K', 'publication' : 'Journal of Chemical and'
             ' Engineering Data 10 (1965) 140-142', 'year' : 1965,
             'doi' : '10.1021/je60025a021' }
    T, cp, S = thermo_table()
    how = ( ' of ZrF4 per mol of ZrF4, from 10 to 300 K, from the adiabatic'
            ' calorimetry from 6 to 302 K of Westrum 1965 (smoothed values of'
            ' Table II of the publication, converted from cal with 1 cal ='
            ' 4.184 J). The sample was made at 973 K and sublimed, and the'
            ' publication takes it as monoclinic: it is beta-ZrF4, the stable'
            ' form, not tetragonal alpha-ZrF4. Probable error of Cp about 0.1%'
            ' above 35 K, 2% near 10 K, and of the entropy below 0.1% above'
            ' 100 K.' )
    compare.export_literature(
        'westrum1965_zrf4', wref, 'Heat capacity Cp' + how, 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ round( x, 4 ) for x in cp ] } ] )
    compare.export_literature(
        'westrum1965_zrf4_entropy', wref, 'Entropy' + how, 'entropy',
        [ { 'temperatures_K' : T.tolist(),
            's_J_per_K_mol' : [ round( x, 4 ) for x in S ] } ] )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table F-144'
             ' (zirconium fluoride)', 'publication' : 'Journal of Physical'
             ' and Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    Tj, _, Sj = compare.janaf( 'F-144', tmin = 400, tmax = 700 )
    compare.export_literature(
        'janaf_f144_zrf4_entropy', jref, 'Entropy of crystalline ZrF4 per'
        f' mol of ZrF4, from {Tj[0]:g} to {Tj[-1]:g} K, from table F-144 of'
        ' NIST-JANAF. Above 300 K the table follows drop calorimetry on'
        ' ZrF4, of the stable monoclinic beta form (tetragonal alpha-ZrF4'
        ' turns into it above about 780 K). An evaluation, so shown as'
        ' calculated.', 'entropy',
        [ { 'temperatures_K' : Tj.tolist(), 's_J_per_K_mol' : Sj.tolist() } ],
        calculated = True )
    pref = { 'authors' : [ 'R.Papiernik', 'D.Mercurio', 'B.Frit' ],
             'title' : 'Structure du tetrafluorure de zirconium, ZrF4 alpha',
             'publication' : 'Acta Crystallographica B38 (1982) 2347-2353',
             'year' : 1982, 'doi' : '10.1107/S0567740882008760' }
    _, el = papiernik()
    for e in elements:
        what = ( 'of Zr' if e == 'Zr' else 'of F, averaged over its six'
                 ' sites weighted by their multiplicities,' )
        compare.export_literature(
            f'papiernik1982_zrf4_{e.lower()}', pref, 'Mean squared'
            f' displacement (Ueq, Beq/(8 pi^2)) {what} in tetragonal'
            ' alpha-ZrF4, from the single crystal X-ray diffraction (Mo Ka,'
            ' anisotropic refinement, R = 0.030) of Papiernik et al. 1982 at'
            ' room temperature, taken as 293 K (as in COD 2108041), from Beq of'
            ' Tableau 1 of the publication, with its esd.', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( el[e][0], 6 ) ],
                'msd_err_AA2' : [ round( el[e][1], 6 ) ] } ] )

def main():
    plot_structures()
    check_uij()
    plot_vdos()
    low_energy()
    plot_msd()
    plot_thermo()
    print_thermo()
    plot_xs()
    xs_numbers()
    free_f()
    datalib()
    summary()

if __name__ == '__main__':
    main()
