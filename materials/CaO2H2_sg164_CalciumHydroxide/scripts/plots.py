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
# Ca-O and O-H distances, VDOS curves, heat capacity and entropy against
# NIST-JANAF, msd against the measured displacements (at 80 to 300K), and
# total cross sections of the old and delivered file. Also a check of the
# uij orientation with independent structure factors, the static and
# dynamic parts of the measured displacements, the decomposition
# temperature, and the files for ncrystal-datalib: validation plots, the
# data of NIST-JANAF, Desgranges et al. 1993 and Busing and Levy 1957, and
# the data files with the curves of the three phonon calculations.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn
from scipy import constants
from scipy.optimize import brentq
from scipy.signal import find_peaks

from ncdataprep import compare, matutils, plots, review

name = 'Ca(OH)2'
elements = ( 'H', 'O', 'Ca' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-23879, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626644, C2, PBEsol), unstable' )
ALT3 = compare.candidate( 'Materials Project (mp-23879), unstable' )
B2U = 1 / ( 8 * np.pi**2 )
CM2MEV = 0.1239842 # meV per cm-1
def busing():
    # Busing and Levy 1957, Tables I and III: {T: (cell, {element: uij})}
    # at 20 C and -140 C (293 and 133 K), from B(x) along a and B(z) along
    # c (U11 = U22 = 2 U12, U13 = U23 = 0 by the site symmetry). The cell is
    # that the paper uses (not measured there).
    def rows( n ):
        f = matutils.subdir( 'input' ) / f'busing1957_table{n}.csv'
        with f.open() as fh:
            return { r[next( iter( r ) )] : r for r in csv.DictReader(
                ln for ln in fh if not ln.startswith( '#' ) ) }
    t1, t3 = rows( 'I' ), rows( 'III' )
    out = {}
    for t, col in ( ( 293, '20 C' ), ( 133, '-140 C' ) ):
        a, c = float( t3['a'][col] ), float( t3['c'][col] )
        u = {}
        for e in elements:
            bx, bz = ( B2U * float( t1[f'B({e},{k})'][col] )
                       for k in ( 'x', 'z' ) )
            u[e] = [ bx, bx, bz, bx / 2, 0, 0 ]
        out[t] = ( ( a, a, c, 90, 90, 120 ), u )
    return out
# L. Desgranges et al., Acta Cryst. B 49 (1993) 812, single crystal neutron
# diffraction at 300K (room temperature) and 80K. Table 1: u11 and u33
# (1e-4 Aa^2) with one H site (this work, Busing and Levy quoted there not
# used):
one_site = { 300 : { 'Ca' : ( 42, 145 ), 'O' : ( 82, 106 ),
                     'H' : ( 510, 157 ) },
             80 : { 'Ca' : ( 16, 62 ), 'O' : ( 32, 49 ), 'H' : ( 346, 107 ) } }
# Table 3, with H split over three sites (x,2x,z), at x=0.3606 (300K) and
# 0.3599 (80K): u11 u33 (Aa^2) of Ca and O, U11 U33 U12 U13 (Aa^2) of H
# (U22=2U12, U23=2U13 there):
split = { 300 : { 'Ca' : ( 0.0041, 0.0145 ), 'O' : ( 0.0083, 0.0105 ),
                  'H' : ( 0.0353, 0.0162, 0.0187, 0.0025 ) },
          80 : { 'Ca' : ( 0.0015, 0.0061 ), 'O' : ( 0.0031, 0.0044 ),
                 'H' : ( 0.0204, 0.0113, 0.0136, 0.0014 ) } }
# Cells (a, c in Aa): 300K from the abstract of that paper, 80K from
# Desgranges et al., Acta Cryst. B 52 (1996) 82, Table 5.
cells = { 300 : ( 3.589, 4.911 ), 80 : ( 3.583, 4.894 ) }

def ueq( t, u ):
    a, c = cells[t]
    return review.ueq( ( a, a, c, 90, 90, 120 ), u )

def ueq_one( t ):
    return { e : ueq( t, ( u11 * 1e-4, u11 * 1e-4, u33 * 1e-4,
                           u11 * 5e-5, 0, 0 ) )
             for e, ( u11, u33 ) in one_site[t].items() }

def ueq_split( t ):
    # Ueq with H split (of one H site: their spread left out).
    s = split[t]
    u11, u33, u12, u13 = s['H']
    return { 'H' : ueq( t, ( u11, 2 * u12, u33, u12, u13, 2 * u13 ) ),
             **{ e : ueq( t, ( u[0], u[0], u[1], u[0] / 2, 0, 0 ) )
                 for e, u in s.items() if e != 'H' } }

def measured():
    out = [ ( f'Desgranges 1993, one H site, {t}K', t, ueq_one( t ) )
            for t in ( 300, 80 ) ]
    out += [ ( f'Desgranges 1993, H split (one of 3 sites), {t}K', t,
               ueq_split( t ) ) for t in ( 300, 80 ) ]
    for t, u in busing_ueq().items():
        out.append( ( f'Busing 1957, {t}K', t, u ) )
    for lbl, _, u in out:
        print( f'Ueq, {lbl}: ' + ', '.join( f'{e} {v:.4f}'
                                            for e, v in u.items() ) + ' Aa^2' )
    return [ ( compare.measured( f'{lbl} (Ueq)' ), t, u )
             for lbl, t, u in out ]

def separate():
    # Static and dynamic parts of the Ueq measured at 80 and 300K: energy
    # scale s of the VDOS and temperature-independent part u0 for which
    # u0 + msd(T/s)/s (the msd with all phonon energies times s) gives both.
    meas = ( ( 'one site', ueq_one( 80 ), ueq_one( 300 ) ),
             ( 'H split', { 'H' : ueq_split( 80 )['H'] },
               { 'H' : ueq_split( 300 )['H'] } ) )
    for lbl, f in dyn():
        print( f'{lbl}:' )
        for model, u1, u2 in meas:
            for e in u1:
                def m( s, t, e = e, f = f ):
                    return review.msd_at( f, t / s )[e] / s
                du = u2[e] - u1[e]
                s = brentq( lambda s, du = du, m = m: m( s, 300 )
                            - m( s, 80 ) - du, 0.3, 6, xtol = 1e-4 )
                m1, m2 = m( 1, 80 ), m( 1, 300 )
                print( f'  {e} ({model}): msd 80K {m1:.4f}, 300K {m2:.4f}, '
                       f'difference {m2 - m1:.4f} (measured {du:.4f}): '
                       f'energies x{s:.2f}, static {u2[e] - m( s, 300 ):.4f},'
                       f' dynamic at 300K {m( s, 300 ):.4f} Aa^2' )

# H. Xu et al., J. Solid State Chem. 180 (2007) 1519, neutron powder
# diffraction on Ca(OD)2 from 308 to 643 K: Uiso of Ca, O and D (Table 3, D
# over three sites) and the distance of the D sites (Table 4). Used to 583 K
# (CaO appears at 613 K).
XU_TMAX = 583
def xu():
    # Temperatures and {element: Uiso (Aa^2)}, with D the Uiso of one of the
    # three sites and 'D one site' that plus (D-D)^2/9, the spread of the
    # three sites about the 3-fold axis (the Ueq of D as one site).
    def rows( n ):
        f = matutils.subdir( 'input' ) / f'xu2007_table{n}.csv'
        with f.open() as fh:
            return [ r for r in csv.DictReader(
                ln for ln in fh if not ln.startswith( '#' ) )
                     if float( r['T_K'] ) <= XU_TMAX ]
    t3, t4 = rows( 3 ), rows( 4 )
    T = np.array( [ float( r['T_K'] ) for r in t3 ] )
    u = { e : np.array( [ float( r[f'Uiso({e})'] ) / 100
                          for r in t3 ] ) for e in ( 'Ca', 'O', 'D' ) }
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
    # al. 2007 and through the msd of the curves at the same temperatures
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
    # The rise of the Uiso of Xu et al. 2007 with temperature against that
    # of the msd of the curves. At these temperatures the rise is nearly
    # classical, and the classical msd do not depend on the mass, so the rise
    # of D tests the H curves: it lies between the slope of the curves for H
    # and their classical slope (heavier D is nearer to the classical limit).
    T, u = xu()
    print( f'Xu et al. 2007, Uiso {T[0]:g} to {T[-1]:g}K (Aa^2):', ', '.join(
        f'{e} {v[0]:.4f} to {v[-1]:.4f}' for e, v in u.items() ) )
    for tmin in ( 0, 343 ):
        meas, calc = xu_slopes( tmin )
        print( f'Slopes from {max( tmin, T[0] ):g}K (1e-5 Aa^2/K), measured:',
               ', '.join( f'{e} {1e5 * v:.2f}' for e, v in meas.items() ) )
        for lbl, c in calc.items():
            print( f'  {lbl}: Ca {1e5 * c["Ca"]:.2f}, O {1e5 * c["O"]:.2f}, H'
                   f' {1e5 * c["H"]:.2f} (classical'
                   f' {1e5 * c["H classical"]:.2f}),'
                   f' measured/curves Ca {meas["Ca"] / c["Ca"]:.2f}, O'
                   f' {meas["O"] / c["O"]:.2f}, D {meas["D"] / c["H"]:.2f} to'
                   f' {meas["D one site"] / c["H classical"]:.2f}' )
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained' )
    Tc = np.linspace( T[0], T[-1], 12 )
    lbls = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        m = [ review.msd_at( f, t ) for t in Tc ]
        for ax, e in zip( axs, ( 'Ca', 'O', 'H' ), strict = True ):
            ax.plot( Tc, [ v[e] - m[0][e] for v in m ],
                     label = lbl if e == 'H' else None, **st )
    for ax, e in zip( axs[:2], ( 'Ca', 'O' ), strict = True ):
        ax.plot( T, u[e] - u[e][0], 'o', ms = 4, mfc = 'none', color = 'k',
                 label = 'Xu 2007 (Ca(OD)2, Uiso)' if e == 'Ca' else None )
        ax.set_title( e, loc = 'left' )
    axs[2].plot( T, u['D'] - u['D'][0], 'd', ms = 4, mfc = 'none', color = 'k',
                 label = 'Xu 2007, D (one of three sites)' )
    axs[2].plot( T, u['D one site'] - u['D one site'][0], 's', ms = 4,
                 mfc = 'none', color = 'k', label = 'Xu 2007, D (as one site)' )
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
                for lbl, key in ( ( ALT1, 'phonondb' ), ( ALT2, 'c2' ),
                                  ( ALT3, 'mp' ) ) ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 1001768 (Desgranges 1993, neutron)',
               inp / 'cod_1001768.cif', None ),
             # Not COD 1001787 (H split): its uij of H do not obey the site
             # symmetry of the listed position (see UPSTREAM_ERRORS.md).
             ( 'COD 1008781 (Busing 1957, neutron)', inp / 'cod_1008781.cif',
               None ),
             ( 'COD 1000045 (Busing 1957)', inp / 'cod_1000045.cif', None ),
             ( 'COD 1529752 (Chaix-Pluchery 1987)', inp / 'cod_1529752.cif',
               None ),
             ( 'COD 9000113 (Henderson 1962, 298K)', inp / 'cod_9000113.cif',
               None ),
             ( 'COD 7020138 (Nielsen 2012, 298K)', inp / 'cod_7020138.cif',
               None ),
             ( 'mp-23879 (relaxed)', inp / 'mp-23879.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'phonondb', 'c2', 'mp' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( ALT1, c['phonondb'] ), ( ALT2, c['c2'] ), ( ALT3, c['mp'] ) ],
                      produce.fractions, 0.5 )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.0f}%' if abs( x ) >= 0.1 else \
        f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def busing_ueq():
    # Ueq (Aa^2) of Busing and Levy 1957 at 293 and 133 K.
    return { t : { e : review.ueq( cell, v ) for e, v in u.items() }
             for t, ( cell, u ) in busing().items() }

# The candidates: key of output/, label and toml key of the data files.
candidates = ( ( 'phonondb', 'phonondb P-3m1 (PBEsol)' ),
               ( 'c2', 'phonondb C2 (PBEsol)' ),
               ( 'mp', 'Materials Project' ) )

def cand_file( key ):
    return matutils.subdir( 'output' ) / fn.replace( '.ncmat',
                                                     f'_{key}.ncmat' )

def thermo_numbers( f ):
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE) of a data file, at the temperatures of NIST-JANAF from 100 to
    # 700 K.
    T, cp, S = compare.janaf( 'Ca-020', tmin = 100, tmax = 700 )
    return list( T ), compare.cv_file( f, T ) / ( cp / 5 ) - 1, \
        ( compare.entropy_file( f, T ) - S / 5 ) / ( 3 * compare.R )

def validation():
    f = matutils.subdir( 'results' ) / fn
    T, c, s = thermo_numbers( f )
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 700 ) }
    th = { k : thermo_numbers( cand_file( k ) )[1:] for k, _ in candidates }
    u80, u300 = ueq_one( 80 ), ueq_one( 300 )
    s80, s300 = ueq_split( 80 )['H'], ueq_split( 300 )['H']
    bl = busing_ueq()
    m = { 'file' : ( review.msd_at( f, 80 ), review.msd_at( f, 300 ) ) }
    for k, _ in candidates:
        m[k] = ( review.msd_at( cand_file( k ), 80 ),
                 review.msd_at( cand_file( k ), 300 ) )
    short = { 'phonondb' : 'phonondb P-3m1', 'c2' : 'phonondb C2',
              'mp' : 'Materials Project' }
    def sgn( x ):
        v = round( 100 * x )
        return f'{v:+d}%' if v else '0%'
    def reason( k ):
        p = review.phonopy_results( k )
        c1, s1 = th[k]
        what = {
            'phonondb' : 'the PBEsol phonon calculation of mp-23879 (P-3m1)'
            ' in the later version of phonondb, from an earlier version of'
            f' which the curves of {fn} were made',
            'c2' : 'the PBEsol phonon calculation of mp-626644 in phonondb,'
            ' a C2 structure with H off the 3-fold axis and a volume 10%'
            ' smaller than measured',
            'mp' : 'the force constants of the Materials Project for'
            ' mp-23879 (with Born charges, P-3m1 at a cell 5% smaller in'
            ' volume than measured)' }[k]
        return (
            f'VDOS from {what}, with {p["n_imaginary"]} imaginary modes (left'
            f' out, the lowest at {p["min_frequency_THz"]:.2f} THz). Its mean'
            ' squared displacements at 300 K are ' + ', '.join(
                f'{m[k][1][e]:.4f} ({e})' for e in elements ) + ' Aa^2,'
            ' against the Ueq ' + ', '.join(
                f'{u300[e]:.4f}' for e in elements ) + ' of Desgranges et al.'
            ' 1993, and from 80 to 300 K they rise by ' + ', '.join(
                f'{m[k][1][e] - m[k][0][e]:.4f}' for e in elements )
            + ' Aa^2, against ' + ', '.join(
                f'{u300[e] - u80[e]:.4f}' for e in elements ) + ' measured.'
            ' The entropy of NIST-JANAF implies phonon energies'
            f' {sgn( s1[at[298.15]] )} from its own at 298.15 K, and its'
            f' harmonic heat capacity is {sgn( c1[at[100]] )} from Cp at'
            ' 100 K.' )
    cp_comment = (
        'NIST-JANAF table Ca-020 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {sgn( c[at[100]] )}, {sgn( c[at[200]] )} and'
        f' {sgn( c[at[298.15]] )} from Cp at 100, 200 and 298.15 K, those of'
        ' the phonon calculations ' + ', '.join(
            f'{sgn( th[k][0][at[100]] )}, {sgn( th[k][0][at[200]] )} and'
            f' {sgn( th[k][0][at[298.15]] )} ({short[k]})'
            for k, _ in candidates ) + '. Above room temperature Cp exceeds'
        ' the harmonic Cv by thermal expansion and anharmonicity by an amount'
        ' not known here, so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table Ca-020 (Ca(OH)2 decomposes into CaO and water vapour'
        ' at about 790 K under 1 bar of water vapour). The entropy implies'
        f' phonon energies {pct( s[at[100]] )} above those of {fn} at 100 K,'
        f' {pct( s[at[298.15]] )} at 298.15 K and {pct( s[at[700]] )} at'
        ' 700 K, and ' + ', '.join(
            f'{sgn( th[k][1][at[100]] )}, {sgn( th[k][1][at[298.15]] )} and'
            f' {sgn( th[k][1][at[700]] )} from those of {short[k]}'
            for k, _ in candidates ) + '.' )
    def msd_text( e ):
        mf = m['file']
        return ( f'{fn} gives {mf[0][e]:.4f} and {mf[1][e]:.4f} Aa^2, a rise'
                 f' of {mf[1][e] - mf[0][e]:.4f} Aa^2, ' + ', '.join(
                     f'{short[k]} {m[k][0][e]:.4f} and {m[k][1][e]:.4f}'
                     for k, _ in candidates ) + ' Aa^2' )
    split = ( f' With H split over three sites (their Table 3), the Ueq of'
              f' one site is {s80:.4f} and {s300:.4f} Aa^2.' )
    xm, xc = xu_slopes()
    xf = xc[OLD]
    xu_text = {
        e : ( f' Xu et al. 2007 (neutron powder diffraction on Ca(OD)2, Uiso,'
              f' not shown): the Uiso of {e} rises by {1e5 * xm[e]:.2f}e-5'
              f' Aa^2/K from 308 to {XU_TMAX} K, the msd of {fn} by'
              f' {1e5 * xf[e]:.2f}e-5 Aa^2/K.' ) for e in ( 'Ca', 'O' ) }
    xu_text['H'] = (
        ' Xu et al. 2007 (neutron powder diffraction on Ca(OD)2, Uiso, not'
        f' shown): the Uiso of D rises by {1e5 * xm["D"]:.2f}e-5 Aa^2/K (one'
        f' of three sites) to {1e5 * xm["D one site"]:.2f}e-5 Aa^2/K (as one'
        f' site) from 308 to {XU_TMAX} K, the msd of H of {fn} by'
        f' {1e5 * xf["H"]:.1f}e-5 Aa^2/K ({1e5 * xf["H classical"]:.1f}e-5 in'
        ' the classical limit, where the msd does not depend on the mass).' )
    msd_comment = { e : (
        f'Ueq of {e} from single crystal neutron diffraction at 80 and 300 K'
        ' (Desgranges et al. 1993, one H site, the model of the uij of the'
        f' data file): {u80[e]:.4f} and {u300[e]:.4f} Aa^2, a rise of'
        f' {u300[e] - u80[e]:.4f} Aa^2.' + ( split if e == 'H' else '' )
        + f' {msd_text( e )} at 80 and 300 K. Busing and Levy 1957 (single'
        f' crystal neutron diffraction, on request): {bl[133][e]:.4f} and'
        f' {bl[293][e]:.4f} Aa^2 at 133 and 293 K.' + xu_text[e] )
                    for e in elements }
    datafiles = ''.join( f'''\
[[datafile]]
file = "{cand_file( k ).name}"
label = "{lbl}"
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
xmax = 700

[[plot.data]]
literature = "desgranges1993_caoh2_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "busing1957_caoh2_{e.lower()}"
element = "{e}"
extra = true

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy of NIST-JANAF and the displacements of H, O and Ca from neutron
# diffraction on single crystals.

{datafiles}[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "janaf_ca020_caoh2"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "janaf_ca020_caoh2_entropy"
divide_by = 5
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Ca(OH)2 was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # Desgranges et al. 1993 and Busing and Levy 1957, and the data files
    # with the curves of the phonon calculations.
    compare.export_validation( fn, validation() )
    for k, _ in candidates:
        compare.export_datafile( cand_file( k ).name )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table Ca-020 (calcium'
             ' hydroxide)', 'publication' : 'Journal of Physical and'
             ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( 'Ca-020', tmin = 100, tmax = 700 )
    origin = ( ' of crystalline Ca(OH)2 per mol of Ca(OH)2, from 100 to'
               f' {T[-1]:g} K (it decomposes into CaO and water vapour at'
               ' about 790 K under 1 bar of water vapour), from table Ca-020'
               ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_ca020_caoh2', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ca020_caoh2_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    dref = { 'authors' : [ 'L.Desgranges', 'D.Grebille', 'G.Calvarin',
                           'G.Chevrier', 'N.Floquet', 'J.-C.Niepce' ],
             'title' : 'Hydrogen thermal motion in calcium hydroxide:'
             ' Ca(OH)2', 'publication' : 'Acta Crystallographica B49 (1993)'
             ' 812-817', 'year' : 1993, 'doi' : '10.1107/S0108768193003556' }
    bref = { 'authors' : [ 'W.R.Busing', 'H.A.Levy' ], 'title' : 'Neutron'
             ' diffraction study of calcium hydroxide', 'publication' :
             'Journal of Chemical Physics 26 (1957) 563-568', 'year' : 1957,
             'doi' : '10.1063/1.1743345' }
    u80, u300 = ueq_one( 80 ), ueq_one( 300 )
    bl = busing_ueq()
    for e in elements:
        compare.export_literature(
            f'desgranges1993_caoh2_{e.lower()}', dref, 'Mean squared'
            f' displacement (Ueq) of {e} in Ca(OH)2 at 80 and 300 K, from'
            ' single crystal neutron diffraction on a synthetic crystal'
            ' (corrected for extinction), with one H site: from u11 and u33'
            ' of Table 1 of the publication (U22 = U11, U12 = U11/2 and U13 ='
            ' U23 = 0 by symmetry), with the cells of Desgranges et al., Acta'
            ' Cryst. B52 (1996) 82, Table 5.', 'msd',
            [ { 'temperatures_K' : [ 80.0, 300.0 ],
                'msd_AA2' : [ round( u80[e], 5 ), round( u300[e], 5 ) ] } ] )
        compare.export_literature(
            f'busing1957_caoh2_{e.lower()}', bref, 'Mean squared'
            f' displacement (Ueq) of {e} in Ca(OH)2, from single crystal'
            ' neutron diffraction on a synthetic crystal (slow'
            ' precipitation, h0l zone only) at -140 and 20 C, from B(x) and'
            ' B(z) of Table I of the publication, with the cells of its Table'
            ' III.', 'msd', [ { 'temperatures_K' : [ 133.0, 293.0 ],
                                'msd_AA2' : [ round( bl[t][e], 5 )
                                              for t in ( 133, 293 ) ] } ] )

def ins_bands():
    # INS band positions at 20 K of Baddour-Hadjean et al. 1995 (Table 2,
    # oriented crystal and powder): [(cm-1, meV, assignment)], sorted.
    f = matutils.subdir( 'input' ) / 'baddourhadjean1995_table2.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    out = set()
    for r in rows:
        for k in ( 'INS_20K_crystal_a', 'INS_20K_powder_b' ):
            if r[k]:
                out.add( ( float( r[k] ), r['assignment'] ) )
    return [ ( w, w * CM2MEV, a ) for w, a in sorted( out ) ]

def ins_check():
    # Against the INS band positions of Baddour-Hadjean et al. 1995 (Table
    # 2, 20 K: no band between the acoustic maxima and the lattice modes):
    # peaks of the H curves below 120 meV (of the curve smoothed over 5
    # points) and their weight below 20 meV.
    print( 'INS bands at 20 K (Baddour-Hadjean et al. 1995), meV:', ', '.join(
        f'{e:.1f} ({w:.0f}, {a})' for w, e, a in ins_bands() ) )
    for lbl, f in dyn():
        E, g = compare.full_vdos( f, 'H' )
        E = 1e3 * E
        g = g / np.trapezoid( g, E )
        low = np.trapezoid( np.where( E < 20, g, 0 ), E )
        gs = np.convolve( g, np.ones( 5 ) / 5, mode = 'same' )
        pk, _ = find_peaks( gs, prominence = 0.05 * gs.max() )
        print( f'{lbl}: H peaks below 120 meV', ' '.join(
            f'{x:.1f}' for x in E[pk] if x < 120 ), f'meV, H weight below'
            f' 20 meV {100 * low:.1f}%' )

def main():
    print( 'Decomposition into CaO and H2O (1 bar):',
           f'{produce.tdec():.1f}K' )
    s = structures()
    review.print_distances( s, ( ( 'Ca', 'O', 6 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[2], u[2], u[0],
                                                    u[2] / 2, 0, 0 ]
                      if el == 'H' else u, 'U11 and U33 of H swapped' )
    vdos()
    review.plot_thermo( dyn(), 'Ca-020', 5, 700,
                        ( 100, 200, 298.15, 500, 700 ) )
    review.plot_msd( dyn(), elements, measured(), tmax = 700 )
    separate()
    xu_check()
    ins_check()
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    datalib()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2', 'mp' ) )

if __name__ == '__main__':
    main()
