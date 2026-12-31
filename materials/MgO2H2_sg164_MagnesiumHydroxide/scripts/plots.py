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
# Mg-O and O-H distances, VDOS curves, heat capacity and entropy against
# NIST-JANAF, msd against the measured displacements (at 70 to 298K), and
# total cross sections of the old and delivered file. Also a check of the
# uij orientation with independent structure factors, the static and
# dynamic parts of the measured displacements, the decomposition
# temperature, the rise of the displacements from 313 to 553K against Xu
# et al. 2013, and the files for ncrystal-datalib: validation plots, the
# data of NIST-JANAF, Desgranges et al. 1996 and Catti et al. 1995, and the
# data files with the phonondb curves.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn
from scipy import constants
from scipy.optimize import brentq

from ncdataprep import compare, matutils, plots, review

name = 'Mg(OH)2'
elements = ( 'H', 'O', 'Mg' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-30247, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626143, C2, PBEsol), unstable' )

# L. Desgranges et al., Acta Cryst. B 52 (1996) 82, single crystal neutron
# diffraction at 298 and 70K. Table 2: u11 and u33 (1e-4 Aa^2) with one H
# site. Table 4: the same with H split over three sites (x,-x,z), at
# x=0.3616 (298K) and 0.3569 (70K), with U11 U33 U12 U13 (1e-4 Aa^2) of H
# (U22=U11, U23=-U13 there). Cells (a, c in Aa) from Table 1.
one_site = { 298 : { 'Mg' : ( 61, 165 ), 'O' : ( 74, 133 ),
                     'H' : ( 484, 181 ) },
             70 : { 'Mg' : ( 47, 100 ), 'O' : ( 48, 98 ), 'H' : ( 347, 145 ) } }
split = { 298 : { 'Mg' : ( 59, 164 ), 'O' : ( 75, 130 ),
                  'H' : ( 349, 183, 163, -41 ) },
          70 : { 'Mg' : ( 46, 99 ), 'O' : ( 50, 93 ),
                 'H' : ( 254, 149, 112, -64 ) } }
cells = { 298 : ( 3.148, 4.779 ), 70 : ( 3.145, 4.740 ) }
# M. Catti et al., Phys. Chem. Minerals 22 (1995) 200 (COD 9006330,
# temperature not given): uij of H, Uiso (Aa^2) of Mg and O.
catti_h = ( 0.04192, 0.04192, 0.01039, 0.02096, 0, 0 )
catti_iso = { 'O' : 0.00532, 'Mg' : 0.00545 }

def ueq( t, u ):
    a, c = cells[t]
    return review.ueq( ( a, a, c, 90, 90, 120 ),
                       [ x * 1e-4 for x in u ] )

def ueq_one( t ):
    return { e : ueq( t, ( u11, u11, u33, u11 / 2, 0, 0 ) )
             for e, ( u11, u33 ) in one_site[t].items() }

def ueq_split( t ):
    # Ueq with H split (of one H site: their spread left out).
    s = split[t]
    u11, u33, u12, u13 = s['H']
    return { 'H' : ueq( t, ( u11, u11, u33, u12, u13, -u13 ) ),
             **{ e : ueq( t, ( u[0], u[0], u[1], u[0] / 2, 0, 0 ) )
                 for e, u in s.items() if e != 'H' } }

def measured():
    c = produce.cell
    out = [ ( f'Desgranges 1996, one H site, {t}K', t, ueq_one( t ) )
            for t in ( 298, 70 ) ]
    out += [ ( f'Desgranges 1996, H split (one of 3 sites), {t}K', t,
               ueq_split( t ) ) for t in ( 298, 70 ) ]
    out.append( ( 'Catti 1995, powder, 293K (not given), Mg and O isotropic',
                  293, { 'H' : review.ueq( ( c['a'], c['b'], c['c'], 90, 90,
                                             120 ), catti_h ),
                         **catti_iso } ) )
    for lbl, _, u in out:
        print( f'Ueq, {lbl}: ' + ', '.join( f'{e} {v:.4f}'
                                            for e, v in u.items() ) + ' Aa^2' )
    return [ ( compare.measured( f'{lbl} (Ueq)' ), t, u )
             for lbl, t, u in out ]

def separate():
    # Static and dynamic parts of the Ueq measured at 70 and 298K: energy
    # scale s of the VDOS and temperature-independent part u0 for which
    # u0 + msd(T/s)/s (the msd with all phonon energies times s) gives both.
    meas = ( ( 'one site', ueq_one( 70 ), ueq_one( 298 ) ),
             ( 'H split', { 'H' : ueq_split( 70 )['H'] },
               { 'H' : ueq_split( 298 )['H'] } ) )
    for lbl, f in dyn():
        print( f'{lbl}:' )
        for model, u1, u2 in meas:
            for e in u1:
                def m( s, t, e = e, f = f ):
                    return review.msd_at( f, t / s )[e] / s
                du = u2[e] - u1[e]
                s = brentq( lambda s, du = du, m = m: m( s, 298 )
                            - m( s, 70 ) - du, 0.3, 6, xtol = 1e-4 )
                m1, m2 = m( 1, 70 ), m( 1, 298 )
                print( f'  {e} ({model}): msd 70K {m1:.4f}, 298K {m2:.4f}, '
                       f'difference {m2 - m1:.4f} (measured {du:.4f}): '
                       f'energies x{s:.2f}, static {u2[e] - m( s, 298 ):.4f},'
                       f' dynamic at 298K {m( s, 298 ):.4f} Aa^2' )

# H. Xu et al., Phys. Chem. Minerals 40 (2013) 799, neutron powder
# diffraction on Mg(OD)2 from 313 to 583 K: Uiso of Mg, O and D with D over
# three sites (Table 2, three-site model, the safer set: the anisotropic U of
# the single-site model look correlated with it) and the distance of the D
# sites (Table 3). Used to 553 K (MgO appears at 583 K).
XU_TMAX = 553
def xu():
    # Temperatures and {element: Uiso (Aa^2)}, with D the Uiso of one of the
    # three sites and 'D one site' that plus (D-D)^2/9, the spread of the
    # three sites about the 3-fold axis (the Ueq of D as one site).
    def rows( n ):
        f = matutils.subdir( 'input' ) / f'xu2013_table{n}.csv'
        with f.open() as fh:
            return [ r for r in csv.DictReader(
                ln for ln in fh if not ln.startswith( '#' ) )
                     if float( r['T_K'] ) <= XU_TMAX
                     and r['model'] == 'three-site' ]
    t3, t4 = rows( 2 ), rows( 3 )
    T = np.array( [ float( r['T_K'] ) for r in t3 ] )
    u = { e : np.array( [ float( r[f'Uiso({e})'] ) / 100
                          for r in t3 ] ) for e in ( 'Mg', 'O', 'D' ) }
    dd = np.array( [ float( r['D-D'] ) for r in t4 ] )
    u['D one site'] = u['D'] + dd**2 / 9
    return T, u

def classical_slope( f, e ):
    # d(msd)/dT (Aa^2/K) of element e of data file f in the classical limit,
    # k hbar^2/m times the mean of 1/E^2 over the VDOS: it depends on the
    # force constants only, not on the mass.
    E, g = compare.full_vdos( f, e )
    k = E > 0
    m = NC.atomDB( e ).averageMassAMU() * constants.u
    return ( constants.k * constants.hbar**2 / m / constants.e**2
             * np.trapezoid( g[k] / E[k]**2, E[k] ) * 1e20 )

def xu_slopes( tmin = 0 ):
    # Slopes d(msd)/dT (Aa^2/K) of straight lines through the Uiso of Xu et
    # al. 2013 and through the msd of the curves at the same temperatures
    # (from tmin K), and for H the classical slope of the curves.
    T, u = xu()
    k = tmin <= T
    def slope( y ):
        return np.polyfit( T[k], np.asarray( y )[k], 1 )[0]
    meas = { e : slope( v ) for e, v in u.items() }
    calc = {}
    for lbl, f in dyn():
        m = [ review.msd_at( f, t ) for t in T ]
        calc[lbl] = { e : slope( [ v[e] for v in m ] ) for e in elements }
        calc[lbl]['H classical'] = classical_slope( f, 'H' )
    return meas, calc

def xu_check():
    # The rise of the Uiso of Xu et al. 2013 with temperature against that
    # of the msd of the curves. At these temperatures the rise is nearly
    # classical, and the classical msd do not depend on the mass, so the rise
    # of D tests the H curves: it lies between the slope of the curves for H
    # and their classical slope (heavier D is nearer to the classical limit).
    T, u = xu()
    print( f'Xu et al. 2013, Uiso {T[0]:g} to {T[-1]:g}K (Aa^2):', ', '.join(
        f'{e} {v[0]:.4f} to {v[-1]:.4f}' for e, v in u.items() ) )
    for tmin in ( 0, 343 ):
        meas, calc = xu_slopes( tmin )
        print( f'Slopes from {max( tmin, T[0] ):g}K (1e-5 Aa^2/K), measured:',
               ', '.join( f'{e} {1e5 * v:.2f}' for e, v in meas.items() ) )
        for lbl, c in calc.items():
            print( f'  {lbl}: Mg {1e5 * c["Mg"]:.2f}, O {1e5 * c["O"]:.2f}, H'
                   f' {1e5 * c["H"]:.2f} (classical'
                   f' {1e5 * c["H classical"]:.2f}),'
                   f' measured/curves Mg {meas["Mg"] / c["Mg"]:.2f}, O'
                   f' {meas["O"] / c["O"]:.2f}, D {meas["D"] / c["H"]:.2f} to'
                   f' {meas["D one site"] / c["H classical"]:.2f}' )
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained' )
    Tc = np.linspace( T[0], T[-1], 12 )
    lbls = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        m = [ review.msd_at( f, t ) for t in Tc ]
        for ax, e in zip( axs, ( 'Mg', 'O', 'H' ), strict = True ):
            ax.plot( Tc, [ v[e] - m[0][e] for v in m ],
                     label = lbl if e == 'H' else None, **st )
    for ax, e in zip( axs[:2], ( 'Mg', 'O' ), strict = True ):
        ax.plot( T, u[e] - u[e][0], 'o', ms = 4, mfc = 'none', color = 'k',
                 label = 'Xu 2013 (Mg(OD)2, Uiso)' if e == 'Mg' else None )
        ax.set_title( e, loc = 'left' )
    axs[2].plot( T, u['D'] - u['D'][0], 'd', ms = 4, mfc = 'none', color = 'k',
                 label = 'Xu 2013, D (one of three sites)' )
    axs[2].plot( T, u['D one site'] - u['D one site'][0], 's', ms = 4,
                 mfc = 'none', color = 'k', label = 'Xu 2013, D (as one site)' )
    axs[2].set_title( 'H (measured: D)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( f'msd - msd({T[0]:g}K) [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd_rise.svg' )

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             *( ( lbl, out / fn.replace( '.ncmat', f'_{key}.ncmat' ) )
                for lbl, key in ( ( ALT1, 'phonondb' ), ( ALT2, 'c2' ) ) ) )

def with_occupancies( f ):
    # Text of COD 2101438 or 2101439 with the occupancy (1/3) of the
    # disordered H, missing in the entries (see UPSTREAM_ERRORS.md).
    t = f.read_text()
    old = '_atom_site_fract_z\nMg .0 .0 .0\nO .3333 .6667'
    assert t.count( old ) == 1 and t.count( '\nH .3' ) == 1
    t = t.replace( old, '_atom_site_fract_z\n_atom_site_occupancy\n'
                   'Mg .0 .0 .0 1\nO .333333 .666667' )
    lines = t.split( '\n' )
    for i, ln in enumerate( lines ):
        if ln.startswith( ( 'O .333333', 'H .3' ) ):
            lines[i] = ln + ( ' 1' if ln.startswith( 'O' ) else ' 0.333333' )
    return '\n'.join( lines )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9006330 (Catti 1995, neutron powder)',
               inp / 'cod_9006330.cif', None ),
             # H split over 3 sites, hence permissive:
             ( 'COD 2101438 (Desgranges 1996, neutron, 298K, H occupancy '
               'added)', with_occupancies( inp / 'cod_2101438.cif' ), None,
               True ),
             ( 'COD 2101439 (Desgranges 1996, neutron, 70K, H occupancy '
               'added)', with_occupancies( inp / 'cod_2101439.cif' ), None,
               True ),
             ( 'COD 1000054 (Zigan 1967)', inp / 'cod_1000054.cif', None ),
             ( 'mp-30247 (relaxed)', inp / 'mp-30247.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'phonondb', 'c2' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( ALT1, c['phonondb'] ), ( ALT2, c['c2'] ) ],
                      produce.fractions, 0.5 )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.0f}%' if abs( x ) >= 0.1 else \
        f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def sgn( x ):
    v = round( 100 * x )
    return f'{v:+d}%' if v else '0%'

def sgn1( x ):
    return f'{100 * x:+.1f}%'

def catti_ueq():
    c = produce.cell
    return { 'H' : review.ueq( ( c['a'], c['b'], c['c'], 90, 90, 120 ),
                               catti_h ), **catti_iso }

# The candidates: key of output/ and short label.
candidates = ( ( 'phonondb', 'phonondb P-3m1' ), ( 'c2', 'phonondb C2' ) )

def cand_file( key ):
    return matutils.subdir( 'output' ) / fn.replace( '.ncmat',
                                                     f'_{key}.ncmat' )

def thermo_numbers( f ):
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE) of a data file, at the temperatures of NIST-JANAF from 100 to
    # 500 K.
    T, cp, S = compare.janaf( 'H-057', tmin = 100, tmax = 500 )
    return list( T ), compare.cv_file( f, T ) / ( cp / 5 ) - 1, \
        ( compare.entropy_file( f, T ) - S / 5 ) / ( 3 * compare.R )

def validation():
    f = matutils.subdir( 'results' ) / fn
    T, c, s = thermo_numbers( f )
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500 ) }
    th = { k : thermo_numbers( cand_file( k ) )[1:] for k, _ in candidates }
    u70, u298 = ueq_one( 70 ), ueq_one( 298 )
    s70, s298 = ueq_split( 70 )['H'], ueq_split( 298 )['H']
    ct = catti_ueq()
    m = { 'file' : ( review.msd_at( f, 70 ), review.msd_at( f, 298 ) ) }
    for k, _ in candidates:
        m[k] = ( review.msd_at( cand_file( k ), 70 ),
                 review.msd_at( cand_file( k ), 298 ) )
    short = dict( candidates )
    def reason( k ):
        p = review.phonopy_results( k )
        s1 = th[k][1]
        what = {
            'phonondb' : 'the PBEsol phonon calculation of mp-30247 (P-3m1)'
            ' in the later version of phonondb, from an earlier version of'
            f' which the curves of {fn} were made',
            'c2' : 'the PBEsol phonon calculation of mp-626143 in phonondb,'
            ' a C2 structure with H off the 3-fold axis' }[k]
        return (
            f'VDOS from {what}, with {p["n_imaginary"]} imaginary modes (left'
            f' out, the lowest at {p["min_frequency_THz"]:.2f} THz). Its mean'
            ' squared displacements at 298 K are ' + ', '.join(
                f'{m[k][1][e]:.4f} ({e})' for e in elements ) + ' Aa^2,'
            ' against the Ueq ' + ', '.join(
                f'{u298[e]:.4f}' for e in elements ) + ' of Desgranges et al.'
            ' 1996, and from 70 to 298 K they rise by ' + ', '.join(
                f'{m[k][1][e] - m[k][0][e]:.4f}' for e in elements )
            + ' Aa^2, against ' + ', '.join(
                f'{u298[e] - u70[e]:.4f}' for e in elements ) + ' measured.'
            ' The entropy of NIST-JANAF implies phonon energies'
            f' {sgn1( s1[at[298.15]] )} from its own at 298.15 K.' )
    cp_comment = (
        'NIST-JANAF table H-057 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {sgn( c[at[100]] )}, {sgn( c[at[200]] )} and'
        f' {sgn( c[at[298.15]] )} from Cp at 100, 200 and 298.15 K, those of'
        ' the phonondb calculations ' + ', '.join(
            f'{sgn( th[k][0][at[100]] )}, {sgn( th[k][0][at[200]] )} and'
            f' {sgn( th[k][0][at[298.15]] )} ({short[k]})'
            for k, _ in candidates ) + '. Above room temperature Cp exceeds'
        ' the harmonic Cv by thermal expansion and anharmonicity by an amount'
        ' not known here, so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table H-057 (Mg(OH)2 decomposes into MgO and water vapour'
        ' at about 540 K under 1 bar of water vapour). The entropy implies'
        f' phonon energies {pct( s[at[100]] )} above those of {fn} at 100 K,'
        f' {pct( s[at[298.15]] )} at 298.15 K and {pct( s[at[500]] )} at'
        ' 500 K, and ' + ', '.join(
            f'{sgn1( th[k][1][at[100]] )}, {sgn1( th[k][1][at[298.15]] )}'
            f' and {sgn1( th[k][1][at[500]] )} from those of {short[k]}'
            for k, _ in candidates ) + '.' )
    def msd_text( e ):
        mf = m['file']
        return ( f'{fn} gives {mf[0][e]:.4f} and {mf[1][e]:.4f} Aa^2, a rise'
                 f' of {mf[1][e] - mf[0][e]:.4f} Aa^2, ' + ', '.join(
                     f'{short[k]} {m[k][0][e]:.4f} and {m[k][1][e]:.4f}'
                     for k, _ in candidates ) + ' Aa^2' )
    split_text = ( ' With H split over three sites (their Table 4), the Ueq'
                   f' of one site is {s70:.4f} and {s298:.4f} Aa^2.' )
    catti = { 'H' : 'Ueq', 'O' : 'Uiso', 'Mg' : 'Uiso' }
    xm, xc = xu_slopes()
    xf = xc[OLD]
    xu_text = {
        e : ( f' Xu et al. 2013 (neutron powder diffraction on Mg(OD)2, Uiso,'
              f' not shown): the Uiso of {e} rises by {1e5 * xm[e]:.2f}e-5'
              f' Aa^2/K from 313 to {XU_TMAX} K, the msd of {fn} by'
              f' {1e5 * xf[e]:.2f}e-5 Aa^2/K.' ) for e in ( 'Mg', 'O' ) }
    xu_text['H'] = (
        ' Xu et al. 2013 (neutron powder diffraction on Mg(OD)2, Uiso, not'
        f' shown): the Uiso of D rises by {1e5 * xm["D"]:.2f}e-5 Aa^2/K (one'
        f' of three sites) to {1e5 * xm["D one site"]:.2f}e-5 Aa^2/K (as one'
        f' site) from 313 to {XU_TMAX} K, the msd of H of {fn} by'
        f' {1e5 * xf["H"]:.1f}e-5 Aa^2/K ({1e5 * xf["H classical"]:.1f}e-5 in'
        ' the classical limit, where the msd does not depend on the mass).' )
    msd_comment = { e : (
        f'Ueq of {e} from single crystal neutron diffraction at 70 and 298 K'
        ' (Desgranges et al. 1996, one H site, the model of the uij of the'
        f' data file): {u70[e]:.4f} and {u298[e]:.4f} Aa^2, a rise of'
        f' {u298[e] - u70[e]:.4f} Aa^2.' + ( split_text if e == 'H' else '' )
        + f' {msd_text( e )} at 70 and 298 K. Catti et al. 1995 (powder'
        ' neutron diffraction, temperature not stated, taken as 293 K):'
        f' {catti[e]} {ct[e]:.4g} Aa^2.' + xu_text[e] ) for e in elements }
    datafiles = ''.join( f'''\
[[datafile]]
file = "{cand_file( k ).name}"
label = "{lbl} (PBEsol)"
reason = {q( reason( k ) )}
extra = true

''' for k, lbl in candidates )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 500

[[plot.data]]
literature = "desgranges1996_mgoh2_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "catti1995_mgoh2_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy of NIST-JANAF and the displacements of H, O and Mg from neutron
# diffraction.

{datafiles}[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "janaf_h057_mgoh2"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 500

[[plot.data]]
literature = "janaf_h057_mgoh2_entropy"
divide_by = 5
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Mg(OH)2 was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # Desgranges et al. 1996 and Catti et al. 1995, and the data files with
    # the phonondb curves.
    compare.export_validation( fn, validation() )
    for k, _ in candidates:
        compare.export_datafile( cand_file( k ).name )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table H-057 (magnesium'
             ' hydroxide)', 'publication' : 'Journal of Physical and'
             ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( 'H-057', tmin = 100, tmax = 500 )
    origin = ( ' of crystalline Mg(OH)2 per mol of Mg(OH)2, from 100 to'
               f' {T[-1]:g} K (it decomposes into MgO and water vapour at'
               ' about 540 K under 1 bar of water vapour), from table H-057'
               ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_h057_mgoh2', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_h057_mgoh2_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    dref = { 'authors' : [ 'L.Desgranges', 'G.Calvarin', 'G.Chevrier' ],
             'title' : 'Interlayer interactions in M(OH)2: a neutron'
             ' diffraction study of Mg(OH)2', 'publication' : 'Acta'
             ' Crystallographica B52 (1996) 82-86', 'year' : 1996,
             'doi' : '10.1107/S0108768195008275' }
    cref = { 'authors' : [ 'M.Catti', 'G.Ferraris', 'S.Hull', 'A.Pavese' ],
             'title' : 'Static compression and H disorder in brucite,'
             ' Mg(OH)2, to 11 GPa: a powder neutron diffraction study',
             'publication' : 'Physics and Chemistry of Minerals 22 (1995)'
             ' 200-206', 'year' : 1995, 'doi' : '10.1007/BF00202300' }
    u70, u298 = ueq_one( 70 ), ueq_one( 298 )
    ct = catti_ueq()
    for e in elements:
        compare.export_literature(
            f'desgranges1996_mgoh2_{e.lower()}', dref, 'Mean squared'
            f' displacement (Ueq) of {e} in Mg(OH)2 at 70 and 298 K, from'
            ' single crystal neutron diffraction, with one H site: from u11'
            ' and u33 of Table 2 of the publication (U22 = U11, U12 = U11/2'
            ' and U13 = U23 = 0 by symmetry) and the cells of Table 1.',
            'msd', [ { 'temperatures_K' : [ 70.0, 298.0 ],
                       'msd_AA2' : [ round( u70[e], 5 ),
                                     round( u298[e], 5 ) ] } ] )
        what = ( 'Ueq, from the anisotropic displacements' if e == 'H' else
                 'the isotropic displacement Uiso' )
        compare.export_literature(
            f'catti1995_mgoh2_{e.lower()}', cref, 'Mean squared displacement'
            f' of {e} in Mg(OH)2 ({what}), from powder neutron diffraction'
            ' at ambient pressure, as given in COD entry 9006330 (the'
            ' temperature is not stated there, taken as 293 K).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( ct[e], 5 ) ] } ] )

def main():
    print( 'Decomposition into MgO and H2O (1 bar):',
           f'{produce.tdec():.1f}K' )
    s = structures()
    review.print_distances( s, ( ( 'Mg', 'O', 6 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[2], u[2], u[0],
                                                    u[2] / 2, 0, 0 ]
                      if el == 'H' else u, 'U11 and U33 of H swapped' )
    vdos()
    review.plot_thermo( dyn(), 'H-057', 5, 500,
                        ( 100, 200, 298.15, 400, 500 ) )
    review.plot_msd( dyn(), elements, measured(), tmax = 600 )
    separate()
    xu_check()
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    datalib()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2' ) )

if __name__ == '__main__':
    main()
