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
# Ti-O distances, VDOS curves, heat capacity against the measurements of
# Shomate 1947 (52 to 296 K), heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements (15 to 1073 K), and total cross
# sections of the old, delivered and proposed file. Also a check of the uij
# orientation with independent structure factors, and the files for
# ncrystal-datalib, for the proposed data file as final: validation plots,
# the data of Shomate 1947, NIST-JANAF, Howard et al. 1991, Burdett et al.
# 1987 and Horn et al. 1972.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'Anatase'
janaf_table = 'O-042'
elements = ( 'Ti', 'O' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-390 (PBEsol)' )
ALT1 = compare.candidate( 'Materials Project (mp-390)' )
SHOMATE = 'Shomate 1947'
# Stated maximum precision uncertainty of Shomate 1947 (p. 219).
shomate_unc = 0.003
# Ranges (K) of the measured points of Shomate 1947 averaged.
shomate_ranges = ( ( 52, 70 ), ( 70, 100 ), ( 100, 150 ), ( 150, 200 ),
                   ( 200, 250 ), ( 250, 300 ) )
# Room temperature of Howard et al. 1991 (295 K in its Table 5).
T_HOWARD = 295.0

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ),
             ( 'proposed (phonondb)', matutils.subdir( 'output' ) / fn,
               ':' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9008213 (Horn 1972, X-ray, 25C)', inp / 'cod_9008213.cif',
               None ),
             ( 'COD 9015929 (Howard 1991, neutron, uij fixed)',
               review.cif_uij_relabelled( inp / 'cod_9015929.cif' ), None ),
             ( 'COD 7206075 (Rezaee 2011, X-ray powder)',
               inp / 'cod_7206075.cif', None ),
             ( 'COD 5000223 (Horn 1972, 300C)', inp / 'cod_5000223.cif',
               None ),
             ( 'mp-390 (relaxed)', inp / 'mp-390.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Horn 1972)', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    E, ph = review.read_curves( out / 'vdos_phonondb.txt' )
    Em, mp = review.read_curves( out / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( NEW, { e : ( E, ph[e] ) for e in elements } ),
        ( ALT1, { e : ( Em, mp[e] ) for e in elements } ) ],
                      produce.fractions, 0.11 )

def mp_total():
    # Total VDOS of the Materials Project (mp-390), normalised.
    E, mp = review.read_curves( matutils.subdir( 'output' ) / 'vdos_mp.txt' )
    g = sum( produce.fractions[e] * mp[e] for e in elements )
    return E, g / np.trapezoid( g, E )

def cv_only( T ):
    # {label: Cv} per mol of atoms at temperatures T of the curves of dyn()
    # and of the Materials Project.
    out = { lbl : compare.cv_file( f, T ) for lbl, f in dyn() }
    E, g = mp_total()
    out[ALT1] = np.array( [ compare.cv( E, g, t ) for t in T ] )
    return out

def cv_s( T ):
    # {label: (Cv, S)} per mol of atoms at temperatures T of the curves of
    # dyn() and of the Materials Project.
    E, g = mp_total()
    s = { lbl : compare.entropy_file( f, T ) for lbl, f in dyn() }
    s[ALT1] = np.array( [ compare.entropy( E, g, t ) for t in T ] )
    return { lbl : ( c, s[lbl] ) for lbl, c in cv_only( T ).items() }

def shomate_numbers():
    # Per curve: Cv/Cp-1 at the measured points of Shomate 1947, their mean
    # over shomate_ranges, S(298.15K)/S-1 against Shomate's S(298.16K), and
    # the Debye temperatures at 0K and at the first measured point.
    T, cp, s298, _ = produce.shomate()
    d = cv_s( np.concatenate( ( T, [ 298.15 ] ) ) )
    c1 = cv_only( [ 1.0 ] )
    th = compare.debye_from_cv( T[:1], cp[:1] / 3 )[0]
    de = { lbl : compare.softening_file( f, [ 298.15 ], [ s298 / 3 ] )[0]
           for lbl, f in dyn() }
    de[ALT1] = compare.softening( *mp_total(), [ 298.15 ], [ s298 / 3 ] )[0]
    out = {}
    for lbl, ( c, sv ) in d.items():
        dev = c[:-1] / ( cp / 3 ) - 1
        out[lbl] = { 'dev' : dev, 'raw' : [ dev[m].mean() for m in
                                             compare.in_ranges(
                                                 T, shomate_ranges,
                                                 closed = True ) ],
                     's298' : sv[-1] / ( s298 / 3 ) - 1,
                     'de' : de[lbl],
                     'theta0' : compare.debye_from_t3( c1[lbl][0] ),
                     'theta1' : compare.debye_from_cv( T[:1], c[:1] )[0] }
    return T, cp, out, th

def plot_shomate():
    # Cv of the curves against the Cp measured by Shomate 1947, and Cv/Cp-1
    # at the measured points with the stated precision (band), per mol of
    # atoms.
    plt = plots.plt()
    T, cp, n, th = shomate_numbers()
    Tc = np.linspace( 5, 310, 200 )
    curves = cv_only( Tc )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    labels = list( n )
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[0].plot( Tc, curves[lbl], label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * n[lbl]['dev'], marker = 'o', ms = 2.5,
                     label = lbl, **st )
    meas = compare.measured( f'{SHOMATE} (adiabatic calorimetry)' )
    axs[0].plot( T, cp / 3, 'o', ms = 3, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    axs[1].axhspan( -100 * shomate_unc, 100 * shomate_unc, color = '0.85',
                    label = f'precision of {SHOMATE} (0.3%)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 310 )
    axs[0].set_ylim( 0, None )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'shomate.svg' )
    print( f'{SHOMATE}: Debye temperature of the measured Cp at {T[0]:g} K'
           f' {th:.0f} K' )
    for lbl, d in n.items():
        print( f'{lbl}: mean Cv/Cp-1 against {SHOMATE} ' + ', '.join(
            f'{lo}-{hi} K {spct( x )}' for ( lo, hi ), x in zip(
                shomate_ranges, d['raw'], strict = True ) )
               + f'. S(298.15K)/S-1 {spct( d["s298"] )}, Debye temperature'
               f' at 0 K {d["theta0"]:.0f} K, at {T[0]:g} K'
               f' {d["theta1"]:.0f} K' )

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

def table( name ):
    # Rows of a CSV table of input/ as dicts, numbers as floats.
    r = produce.rows( name )
    hd = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    hd = next( ln for ln in hd if ln and not ln.startswith( '#' ) ).split( ',' )
    return [ { k : ( v if k == 'site' else float( v ) )
               for k, v in zip( hd, x, strict = True ) } for x in r ]

def ueq( r, tied ):
    # Ueq and its esd (Aa^2) of a row of U11, U22, U33 (1e-3 Aa^2) with esds,
    # tied: U22 the same parameter as U11 (Ti), else independent esds.
    u = ( r['U11'] + r['U22'] + r['U33'] ) / 3e3
    e = ( ( 2 * r['U11_err'] )**2 + r['U33_err']**2 if tied else
          r['U11_err']**2 + r['U22_err']**2 + r['U33_err']**2 )**0.5 / 3e3
    return u, e

def measured_msd():
    # Measured Ueq (Aa^2): [(key, label, temperatures, {element: [(Ueq,
    # esd)]})]. Ti of Burdett et al. 1987 left out: constrained isotropic
    # (Howard et al. 1991, Table 4 footnote), and its 0.0009 Aa^2 at 15 K is
    # half the zero-point msd of either curve.
    h = { r['site'] : ueq( r, r['site'] == 'Ti' )
          for r in table( 'howard1991_table4.csv' ) }
    b = sorted( ( r for r in table( 'burdett1987_table2_anatase.csv' )
                  if r['site'] == 'O' ), key = lambda r: r['T_K'] )
    hn = table( 'horn1972_table2.csv' )
    b2u = 1 / ( 8 * np.pi**2 )
    return [ ( 'howard1991', 'Howard 1991 (neutron powder)', [ T_HOWARD ],
               { e : [ h[e] ] for e in elements } ),
             ( 'burdett1987', 'Burdett 1987 (neutron powder)',
               [ r['T_K'] for r in b ],
               { 'O' : [ ueq( r, False ) for r in b ] } ),
             ( 'horn1972', 'Horn 1972 (X-ray single crystal)',
               [ r['T_C'] + 273.15 for r in hn ],
               { e : [ ( b2u * r[f'B_{e}'], b2u * r[f'B_{e}_err'] )
                       for r in hn ] for e in elements } ) ]

def plot_msd():
    # msd of the curves against the measured Ueq (with esds), and the
    # deviations printed at each measured temperature.
    plt = plots.plt()
    T = np.linspace( 5, 1200, 80 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = review.phonopy_results()['elements']
    meas = measured_msd()
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.6 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'C0', ms = 5,
                 label = compare.candidate( 'phonondb (phonopy)' ) )
        for ( _, lbl, ts, u ), mk in zip( meas, 'osd', strict = True ):
            if e in u:
                ax.errorbar( ts, [ v for v, _ in u[e] ],
                             yerr = [ x for _, x in u[e] ], fmt = mk, ms = 4,
                             mfc = 'none', color = 'k', lw = 0.8,
                             label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[1].legend( frameon = False, fontsize = 5.5 )
    plots.save( fig, 'msd.svg' )
    for key, _, ts, u in meas:
        for e, vs in u.items():
            print( f'msd of {e}, {key}: ' + '; '.join(
                f'{t:g}K {v:.5f}({x:.5f}): ' + ', '.join(
                    f'{lbl.split( ": " )[-1][:12]} {msd_at( f, t )[e]:.5f}'
                    f' ({msd_at( f, t )[e] / v - 1:+.1%},'
                    f' {( msd_at( f, t )[e] - v ) / x:+.1f} esd)'
                    for lbl, f in dyn() )
                for t, ( v, x ) in zip( ts, vs, strict = True ) ) )

def e2_share():
    # Share of the msd at 293K (weight coth(E/2kT)/E) from the E^2 extension
    # of the curves below the start of their grid.
    for lbl, f in dyn():
        info = NC.createInfo( str( f ) )
        txt = []
        for di in info.dyninfos:
            e, e0 = di.atomData.displayLabel(), di.vdosOrigEgrid()[0]
            E, g = compare.full_vdos( f, e )
            w = E > 0
            m = np.zeros_like( E )
            x = E[w] / ( 2 * compare.KB * 293.15 )
            m[w] = g[w] / E[w] / np.tanh( x )
            lo = np.less_equal( E, e0 )
            r = np.trapezoid( m[lo], E[lo] ) / np.trapezoid( m, E )
            txt.append( f'{e} from {1e3 * e0:.2f} meV, {r:.1%}' )
        print( f'{lbl}: share of the msd at 293K below the grid: '
               + ', '.join( txt ) )

def howard():
    # {element: (uij, Ueq, esds of U11 U22 U33, esd of Ueq)} of Howard et al.
    # 1991 (Table 4), at the positions of the data file, the tensors checked
    # to be positive definite and equal to those of COD 9015929 with its uij
    # columns relabelled (see UPSTREAM_ERRORS.md).
    out = {}
    for r in table( 'howard1991_table4.csv' ):
        u = [ r[f'U{c}'] / 1e3 for c in ( '11', '22', '33' ) ] + [ 0.0 ] * 3
        assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        out[r['site']] = ( u, *ueq( r, r['site'] == 'Ti' )[:1],
                           [ r[f'U{c}_err'] / 1e3 for c in ( '11', '22',
                                                             '33' ) ],
                           ueq( r, r['site'] == 'Ti' )[1] )
    for el, u in howard_cod().items():
        assert np.allclose( u, out[el][0], atol = 1e-6 )
    return out

def howard_cod():
    # {element: uij} of COD 9015929 with its uij columns relabelled.
    lines = review.cif_uij_relabelled(
        matutils.subdir( 'input' ) / 'cod_9015929.cif' ).splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        v = dict( zip( cols, lines[i].split(), strict = True ) )
        out[v['label']] = [ float( v[f'U_{c}'] ) for c in ( '11', '22', '33',
                                                             '12', '13',
                                                             '23' ) ]
        i += 1
    return out

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def file_uij( f, el, t ):
    # The uij of the site of element el as NCrystal makes them at
    # temperature t: the shape of the file scaled to the msd of the element
    # (Ueq = msd, tetragonal cell).
    u = next( s[4] for s in produce.site_list() if s[0] == el )
    return np.asarray( u ) * msd_at( f, t )[el] / ( sum( u[:3] ) / 3 )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file, positive where the measured entropy is
    # lower), per data file, at the temperatures of NIST-JANAF (per mol of
    # atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          compare.softening_file( f, T, S / 3 ) )
                        for _, f, _ in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000, 1200 ) }
    # The heat capacity plot ends where Cp of NIST-JANAF exceeds the
    # harmonic Cv of both curves by more than they differ.
    xmax = next( t for t, x, y in zip( T, c, cpd, strict = True )
                 if min( -x, -y ) > abs( x - y ) )
    f, fpd = ( f for _, f, _ in files()[1:] )
    h = howard()
    tm = T_HOWARD
    meas = { k : ( ts, u ) for k, _, ts, u in measured_msd() }
    Ts, _, n, th = shomate_numbers()
    _, _, s298, u298 = produce.shomate()
    new, old = n[NEW], n[OLD]
    rng = lambda d: ', '.join( spct( x ) for x in d['raw'][:3] ) # noqa: E731
    oclimax = 'the curves made with OCLIMAX from the 2018 version of' \
        ' phonondb mp-390'
    cp_comment = (
        f'{SHOMATE} (adiabatic calorimetry of a 99.3% powder, {Ts[0]:g} to'
        f' {Ts[-1]:g} K, precision 0.3%) and NIST-JANAF table O-042 (an'
        f' evaluation, from 100 K). The harmonic Cv of {fn} (phonondb'
        f' mp-390) is {rng( new )} from the measured Cp on average from 52'
        f' to 70, 70 to 100 and 100 to 150 K, and {spct( new["raw"][-1] )}'
        ' from 250 to 300 K: its low energy phonons are too soft (Cv can not'
        ' exceed Cp, so the excess is a lower bound of the error).'
        f' {oclimax[0].upper()}{oclimax[1:]} are softer still:'
        f' {rng( old )} and {spct( old["raw"][-1] )}. Debye temperature of'
        f' the measured Cp at {Ts[0]:g} K: {th:.0f} K, of {fn}'
        f' {new["theta1"]:.0f} K. From {xmax:g} K Cp of NIST-JANAF exceeds'
        ' the harmonic Cv of both curves by more than they differ (by'
        f' thermal expansion and anharmonicity), so the plot ends at'
        f' {xmax:g} K. No heat capacities of anatase below {Ts[0]:g} K are'
        ' among the data used.' )
    s_comment = (
        f'{SHOMATE} (S(298.16 K) = {s298:.2f} J/(K mol), uncertainty'
        f' {u298:.2f}, of which 4% extrapolated below 52 K) and NIST-JANAF'
        ' table O-042 (anatase, metastable with respect to rutile at all'
        f' temperatures). The harmonic entropy of {fn} is'
        f' {spct( new["s298"] )} from that of {SHOMATE} at 298.15 K, which'
        f' implies phonon energies {pct( new["de"] )} above those of'
        f' {fn} ({oclimax}: {spct( old["s298"] )}, implied phonon energies'
        f' {pct( old["de"] )} higher). Against NIST-JANAF the'
        f' implied phonon energies are {pct( spd[at[100]] )} and'
        f' {pct( spd[at[1000]] )} above those of {fn} at 100 and 1000 K'
        f' ({oclimax}: {pct( s[at[100]] )} and {pct( s[at[1000]] )}).' )
    def dev( g, el, t, v, x ):
        # msd of data file g at t against Ueq v with esd x.
        d = msd_at( g, t )[el]
        return ( f'{d:.4f} ({100 * ( d / v - 1 ):+.0f}%,'
                 f' {( d - v ) / x:+.1f} esd)' )
    oc = 'the OCLIMAX curves'
    def at_t( key, el, i, first = False ):
        t, ( v, x ) = meas[key][0][i], meas[key][1][el][i]
        return ( f'at {t:.0f} K {v:.4f}({round( 1e4 * x ):d}) Aa^2, {fn}'
                 f' gives {dev( fpd, el, t, v, x )},'
                 f' {oclimax + " (OCLIMAX curves)" if first else oc}'
                 f' {dev( f, el, t, v, x )}' )
    def horn_range( el, g ):
        ts, u = meas['horn1972']
        d = [ msd_at( g, t )[el] / v - 1 for t, ( v, _ ) in zip(
            ts, u[el], strict = True ) ]
        return f'{100 * min( d ):+.0f} to {100 * max( d ):+.0f}%'
    def msd_text( el ):
        ts = meas['horn1972'][0]
        t = f'Ueq of {el} from the anisotropic displacements of Howard et' \
            ' al. 1991 (Rietveld refinement of neutron powder diffraction,' \
            f' room temperature taken as {tm:g} K, esds of Table 4): ' \
            + at_t( 'howard1991', el, 0, True ) + '.'
        if el == 'O':
            t += ' Burdett et al. 1987 (neutron time-of-flight powder' \
                ' diffraction): ' + at_t( 'burdett1987', el, 0 ) + ', and ' \
                + at_t( 'burdett1987', el, 1 ) + '.'
        t += ( ' Horn et al. 1972 (X-ray diffraction on a natural single'
               f' crystal, Beq of Table 2, {ts[0]:.0f} to {ts[-1]:.0f} K):'
               f' {fn} is {horn_range( el, fpd )} from the measured values,'
               f' {oc} {horn_range( el, f )}, '
               + at_t( 'horn1972', el, -1 ) + '.' )
        if el == 'Ti':
            t += ( ' Ti of Burdett et al. 1987 is left out: it was'
                   ' constrained isotropic (Howard et al. 1991, Table 4), and'
                   ' its 0.0009 Aa^2 at 15 K is half the zero-point msd of'
                   ' either curve.' )
        return t
    msd_comment = { el : msd_text( el ) for el in elements }
    def uij_comment( el ):
        u, uf = h[el][0], file_uij( fpd, el, tm )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( tensor( x ) ) )
        comps = ( 'U11 and U33', ( 0, 2 ) ) if el == 'Ti' else \
            ( 'U11, U22 and U33', ( 0, 1, 2 ) )
        return ( 'Howard et al. 1991 (neutron powder, room temperature,'
                 f' taken as {tm:g} K, esds of Table 4). The'
                 f' curves have the shape of the uij of {el} in {fn},'
                 ' scaled to the mean squared displacement of its phonon'
                 f' spectrum. At {tm:g} K they give {comps[0]} of '
                 + ', '.join( f'{uf[k]:.4f}' for k in comps[1] )
                 + ' Aa^2, measured ' + ', '.join(
                     f'{u[k]:.4f}({round( 1e4 * h[el][2][k] ):d})'
                     for k in comps[1] ) + ' Aa^2'
                 + ( ' (U22 = U11, ' if el == 'Ti' else ' (' )
                 + 'the others 0 by symmetry). The anisotropy (largest minus'
                 ' smallest principal value, over their mean) is'
                 f' {an( uf ):.2f} in the curves and {an( u ):.2f} measured.'
                 + ( ' The shape of Ti in the curves comes partly from 4'
                     ' slightly imaginary modes of phonondb mp-390 (to -0.23'
                     ' THz): the stable phonons of mp-390 of the Materials'
                     ' Project give U33 below U11.' if el == 'Ti' else '' ) )
    def burdett( el ):
        return '' if el == 'Ti' else '''
[[plot.data]]
literature = "burdett1987_anatase_o"
element = "O"
'''
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1991_anatase_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "horn1972_anatase_{el.lower()}"
element = "{el}"
{burdett( el )}
''' for el in elements )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1991_anatase_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# measured by Shomate 1947, those of NIST-JANAF and the displacements of Ti
# and O from neutron diffraction on powders (15 and 295 K) and X-ray
# diffraction on a single crystal (298 to 1073 K).

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {xmax:g}

[[plot.data]]
literature = "shomate1947_anatase"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o042_anatase"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "shomate1947_anatase_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o042_anatase_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of anatase is among the data'
                     ' used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Shomate 1947, NIST-JANAF, Howard et al.
    # 1991 and Horn et al. 1972.
    compare.export_validation( fn, validation() )
    sref = ref( [ 'C.H.Shomate' ], 'Heat capacities at low temperatures of'
                ' titanium dioxide (rutile and anatase)', 'Journal of the'
                ' American Chemical Society 69 (1947) 218-219', 1947,
                '10.1021/ja01194a008' )
    Ts, cps, s298, u298 = produce.shomate()
    how = ( ' of anatase (99.3% TiO2, a powder, corrected for 0.3% water)'
            ' per mol of TiO2, by adiabatic calorimetry, converted from'
            ' defined calories (4.1833 international joules, the unit of'
            ' 4.1840 J) to J.' )
    compare.export_literature(
        'shomate1947_anatase', sref, 'Heat capacity Cp' + how + ' All'
        f' measured points of Table I, {Ts[0]:g} to {Ts[-1]:g} K (the value'
        ' at 298.16 K, read from a smooth curve, left out). Stated maximum'
        ' precision uncertainty 0.3%.', 'heat_capacity',
        [ { 'temperatures_K' : Ts.tolist(),
            'cp_J_per_K_mol' : [ round( x, 4 ) for x in cps ] } ] )
    compare.export_literature(
        'shomate1947_anatase_entropy', sref, 'Entropy S(298.16 K)' + how
        + ' Table II: from the measured points above 52 K, and extrapolated'
        ' below with a sum of Debye and Einstein functions fitted to them'
        ' (0.50 of 11.93 cal/(K mol)).', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ],
            's_J_per_K_mol' : [ round( s298, 2 ) ],
            's_err_J_per_K_mol' : [ round( u298, 2 ) ] } ] )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table O-042 (titanium oxide, anatase)', 'Journal'
                ' of Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    origin = ( ' of anatase per mol of TiO2, from 100 to 1200 K, from table'
               ' O-042 of NIST-JANAF (anatase is metastable with respect to'
               ' rutile at all temperatures). An evaluation of calorimetry,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf_o042_anatase', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o042_anatase_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    href = ref( [ 'C.J.Howard', 'T.M.Sabine', 'F.Dickson' ], 'Structural and'
                ' thermal parameters for rutile and anatase', 'Acta'
                ' Crystallographica B47 (1991) 462-468', 1991,
                '10.1107/S010876819100335X' )
    tm = T_HOWARD
    how = ( ' from the Rietveld refinement of neutron powder diffraction at'
            f' room temperature (taken as {tm:g} K, 295 K in Table 5), Table'
            ' 4 of the publication, with its esds.' )
    pos = { s[0] : [ round( x % 1, 4 ) for x in s[1:4] ]
            for s in produce.site_list() }
    for el, ( u, ueq, uerr, ueq_err ) in howard().items():
        e = el.lower()
        compare.export_literature(
            f'howard1991_anatase_{e}', href, 'Mean squared displacement (Ueq,'
            f' the mean of U11, U22 and U33) of {el} in anatase' + how,
            'msd', [ { 'temperatures_K' : [ tm ],
                       'msd_AA2' : [ round( ueq, 5 ) ],
                       'msd_err_AA2' : [ round( ueq_err, 5 ) ] } ] )
        comps = ( 'U11', 'U33' ) if el == 'Ti' else ( 'U11', 'U22', 'U33' )
        compare.export_literature(
            f'howard1991_anatase_uij_{e}', href, 'Anisotropic displacements'
            f' {" and ".join( ( ", ".join( comps[:-1] ), comps[-1] ) )} of'
            f' {el} in anatase ('
            + ( 'U22 = U11, ' if el == 'Ti' else '' ) + 'the others 0 by'
            ' symmetry), in the setting I4_1/amd (origin choice 1) of the'
            ' publication,' + how, 'uij',
            [ { 'site' : el, 'position' : pos[el], 'component' : k,
                'temperatures_K' : [ tm ],
                'uij_AA2' : [ round( u[i], 5 ) ],
                'uij_err_AA2' : [ round( uerr[i], 5 ) ] }
              for k, i in ( ( k, ( 'U11', 'U22', 'U33' ).index( k ) )
                            for k in comps ) ] )
    meas = { k : ( ts, u ) for k, _, ts, u in measured_msd() }
    bref = ref( [ 'J.K.Burdett', 'T.Hughbanks', 'G.J.Miller',
                  'J.W.Richardson', 'J.V.Smith' ], 'Structural-electronic'
                ' relationships in inorganic solids: powder neutron'
                ' diffraction studies of the rutile and anatase polymorphs of'
                ' titanium dioxide at 15 and 295 K', 'Journal of the American'
                ' Chemical Society 109 (1987) 3639-3646', 1987,
                '10.1021/ja00246a021' )
    ts, u = meas['burdett1987']
    compare.export_literature(
        'burdett1987_anatase_o', bref, 'Mean squared displacement (Ueq, the'
        ' mean of U11, U22 and U33, esd from those of the three) of O in'
        ' anatase, from the Rietveld refinement of neutron time-of-flight'
        ' powder diffraction at 15 and 295 K, Table II(b) of the publication.'
        ' Ti is left out: its displacements were constrained isotropic (as'
        ' Howard et al. 1991 note), and its 0.0009 Aa^2 at 15 K is below any'
        ' plausible zero-point motion.', 'msd',
        [ { 'temperatures_K' : ts, 'msd_AA2' : [ round( v, 5 ) for v, _ in
                                                 u['O'] ],
            'msd_err_AA2' : [ round( x, 5 ) for _, x in u['O'] ] } ] )
    horef = ref( [ 'M.Horn', 'C.F.Schwerdtfeger', 'E.P.Meagher' ],
                 'Refinement of the structure of anatase at several'
                 ' temperatures', 'Zeitschrift fur Kristallographie 136'
                 ' (1972) 273-281', 1972, '10.1524/zkri.1972.136.3-4.273' )
    ts, u = meas['horn1972']
    for el in elements:
        compare.export_literature(
            f'horn1972_anatase_{el.lower()}', horef, 'Mean squared'
            f' displacement of {el} in anatase, U = B / (8 pi^2) from the'
            ' isotropic equivalents B of the anisotropic temperature factors'
            ' with their esds (Table 2 of the publication), refinements of'
            ' X-ray diffraction on a natural single crystal at 25, 300, 600'
            ' and 800 C (temperatures accurate to 5 C).', 'msd',
            [ { 'temperatures_K' : [ round( t, 2 ) for t in ts ],
                'msd_AA2' : [ round( v, 5 ) for v, _ in u[el] ],
                'msd_err_AA2' : [ round( x, 5 ) for _, x in u[el] ] } ] )

def main():
    s = structures()
    review.print_distances( s, ( ( 'Ti', 'O', 6 ), ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[1], u[0], *u[2:] ]
                      if el == 'O' else u, 'U11, U22 of O swapped' )
    vdos()
    plot_shomate()
    review.plot_thermo( dyn(), 'O-042', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000 ) )
    plot_msd()
    e2_share()
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    datalib()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )

if __name__ == '__main__':
    main()
