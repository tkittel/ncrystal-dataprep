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
# with and without uij, VDOS of the candidates (proposed: phonopy with the
# force constants of the Materials Project mp-84; the curve of NCrystal
# 4.4.6, Brovman and Kagan 1966, digitised; the DOS tabulated by the
# Materials Project), also per principal axis of the displacements, heat
# capacity against Corruccini and Gniewek 1960, Debye temperatures from
# their entropy and that of CODATA, msd against the nuclear inelastic
# scattering of Houben et al. 2019 and the X-ray Debye temperature of Hong
# et al. 1995, and total cross sections (against EXFOR). Also a check of
# the uij with independent structure factors, and the validation plots and
# data for ncrystal-datalib. Prints the numbers quoted in the README and the
# headers.

import csv
import functools
import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons, plots

fn = 'Sn_sg141.ncmat'
fn_brovman = 'Sn_sg141_brovman.ncmat'
inp = matutils.subdir( 'input' )
out = matutils.subdir( 'output' )
res = matutils.subdir( 'results' )
mass = 118.71
tmelt = 505.08
THZ = 4.135667696e-3 # eV per THz
exfor_sets = { '30592002' : ( 'Mayer et al. 1981, 20C', '' ),
               '11355003' : ( 'Palevsky 1954, 298K', '' ),
               '11355004' : ( 'Palevsky 1954, 478K', 'temp=478K' ),
               '11795003' : ( 'Havens et al. 1948', '' ),
               '41323007' : ( 'Zhitarev et al. 1981, 22C', '' ),
               '22451016' : ( 'Knopf et al. 1997', '' ) }

# CODATA Key Values for Thermodynamics (J. D. Cox, D. D. Wagman and V. A.
# Medvedev, Hemisphere, 1989): S(298.15K) of white tin and its error,
# J/(K mol). Electronic heat capacity coefficient of tin, J/(K^2 mol), of
# C. A. Bryant and P. H. Keesom, Phys. Rev. 123 (1961) 491 (abstract), and
# the range used for the validation plots (Corruccini and Gniewek give 1.75
# mJ/(K^2 mol) in their Table 3).
S298, dS298 = 51.18, 0.08
gamma = 1.80e-3
gamma_range = [ 1.75e-3, 1.85e-3 ]
bryant_doi = '10.1103/PhysRev.123.491'

# Cp - Cv = T V beta^2 K (printed), beta = 3 alpha: mean linear expansion
# coefficient of white tin (1e-6/K) from R. J. Corruccini and J. J.
# Gniewek, NBS Monograph 29 (1961), Table 2.1 (p. 8, data of Erfling 1939),
# and the Reuss bulk modulus [(C11+C12) C33 - 2 C13^2] / (C11 + C12 + 2 C33
# - 4 C13) of the elastic constants of Rayne and Chandrasekhar 1960 as
# quoted by Tatsumi et al., Modelling Simul. Mater. Sci. Eng. 34 (2026)
# 065007, Table 2 (p. 6, temperature not stated there): C11 72.3, C12
# 59.4, C13 35.8, C33 88.4 GPa.
alpha_mono29 = ( ( 100, 120, 140, 160, 180, 200, 300 ),
                 ( 15.6, 16.4, 17.1, 17.7, 18.2, 18.7, 20.6 ) )
c11, c12, c13, c33 = 72.3e9, 59.4e9, 35.8e9, 88.4e9
bulk_reuss = ( ( ( c11 + c12 ) * c33 - 2 * c13**2 )
               / ( c11 + c12 + 2 * c33 - 4 * c13 ) )

# Debye temperature at 0K of the heat capacity of white tin (T^3 term), and
# its error: Corruccini and Gniewek 1960, Table 3 (printed p. 6).
th0_cal = ( 195.0, 2.0 )

# Debye temperature of large-grained beta-Sn from X-ray diffraction at 77
# and 293K: L. B. Hong, C. C. Ahn and B. Fultz, J. Mater. Res. 10 (1995)
# 2408 (abstract).
debye_hong = 161.0

lbl_old = compare.old( 'Brovman and Kagan 1966 (calculation, digitised)' )
lbl_mp = compare.proposed( 'Materials Project mp-84 (DFT, phonopy)' )
lbl_tab = compare.candidate( 'Materials Project mp-84 (DOS as tabulated)' )

def files():
    # Label and path of the data file of each candidate curve.
    return [ ( lbl_old, inp / fn ), ( lbl_mp, out / fn ) ]

def styled( items ):
    return zip( items, compare.styles( [ x[0] for x in items ] ),
                strict = True )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( inp / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def corruccini():
    # Table 4 of Corruccini and Gniewek: T (K), Cp (J/(K mol)) and H - H0
    # (J/mol) of white tin.
    return compare.mono21( 'corruccini1960_tin.csv', mass )

def houben():
    # Table IV of Houben et al. (beta-Sn foil, 110K), as a dict of floats.
    return { k : float( v ) for k, v in
             table( 'houben2019_table4.csv' )[0].items() }

def check_corruccini():
    # The enthalpies of the table against its heat capacities (trapezoids
    # between the rows, too high where Cp is convex): a check of the
    # transcription.
    T, cp, h = corruccini()
    dh = np.diff( h )
    tr = np.diff( T ) * ( cp[1:] + cp[:-1] ) / 2
    r = tr / dh - 1
    print( 'Corruccini and Gniewek: trapezoids of Cp against the enthalpy'
           ' steps, up to', ' '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
               T[1:], r, strict = True ) ) )

@functools.cache
def entropy_table():
    # Entropy (J/(K mol)) of white tin from the Cp of Corruccini and Gniewek:
    # that of the lattice part Cp - gamma T (T^3 below 4K), plus gamma T.
    # Returns a function of T.
    T, cp, _ = corruccini()
    sl = compare.entropy_of_cp( T, cp - gamma * T )
    return lambda t: sl( t ) + gamma * np.asarray( t )

def curves():
    # Label, VDOS (E in eV, g), msd(T), Cv(T) and S(T) of each candidate.
    out_ = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        out_.append( ( lbl, ( E, g ), lambda t, f = f: NC.createInfo(
            f'{f};temp={t}K' ).atominfos[0].msd,
            lambda t, c = ( E, g ): compare.cv( *c, t ),
            lambda t, c = ( E, g ): compare.entropy( *c, t ) ) )
    return out_

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def plot_structures( plt ):
    new = load( res / fn, ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    cs = [ ( 'Sn_sg141.ncmat, COD 9012005 (Straumanis 1949, 25C, a=5.83146, '
             'c=3.18129)', new, '-' ),
           ( f'NCrystal {matutils.release_version()}, COD 9008570 (Wyckoff '
             '1963, a=5.8197, c=3.17488)', cif( 'cod_9008570.cif' ), '-' ),
           ( 'COD 1534488 (Lee and Raynor 1954, a=5.8317, c=3.1813)',
             cif( 'cod_1534488.cif' ), ':' ),
           ( 'COD 7040217 (Allison et al. 2016, neutron, 298K, a=5.8323, '
             'c=3.1823)', cif( 'cod_7040217.cif' ), ':' ),
           ( 'COD 7222460 (Oehl et al. 2015, a=5.8393, c=3.1876)',
             cif( 'cod_7222460.cif' ), '--' ),
           ( 'mp-84 (DFT, a=5.880, c=3.199)', cif( 'mp-84.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, m, ls in cs:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        print( f'{lbl}: density {m.info.density:.4f} g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'beta-Sn at 293.15 K, structures compared (VDOS of NCrystal'
                  f' {matutils.release_version()})', fontsize = 9 )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, 1.5 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 6.5, loc = 'upper left' )
    plots.save( fig, 'structures.svg' )
    for lbl, f in ( ( f'NCrystal {matutils.release_version()}', inp / fn ),
                    ( 'Sn_sg141.ncmat', res / fn ) ):
        h = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({h.h[0]}{h.k[0]}{h.l[0]}) at '
               f'{2 * h.d:.4f} Aa' )

def plot_uij( plt ):
    # Bragg cross sections of the proposed file with its uij, and isotropic.
    new = load( out / fn, ';comp=bragg' )
    # (the composer loses the setting of the space group: set it again)
    c = NC.NCMATComposer( out / fn )
    si = new.info.structure_info
    c.set_cellsg( a = si['a'], b = si['b'], c = si['c'], alpha = 90,
                  beta = 90, gamma = 90, spacegroup = '141:1' )
    c.set_atomsites( [ ( 'Sn', 0, 0, 0 ) ] )
    iso = NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 3001 )
    ref = new.scatter.xsect( wl = wl )
    xs = iso.scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'proposed file (uij of the '
                 'Materials Project phonons)' )
    axs[0].plot( wl, xs, lw = 1, label = 'the same without uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7, loc = 'upper left' )
    axs[0].set_title( 'beta-Sn at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Without uij - with [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'uij.svg' )

def check_uij():
    # Structure factors of the proposed file against an independent
    # calculation from the four atoms of the conventional cell (I4_1/amd,
    # origin choice 1) and the uij of the file (scaled to the msd as NCrystal
    # does).
    info = NC.createInfo( f'{out / fn};temp=293.15K;dcutoff=0.5' )
    si = info.structure_info
    abc = np.array( [ si['a'], si['b'], si['c'] ] )
    at = info.atominfos[0]
    line, = [ ln for ln in ( out / fn ).read_text().splitlines()
              if ln.startswith( '  Sn ' ) ]
    U = np.diag( [ float( x ) for x in line.split( 'uij' )[1].split()[:3] ] )
    U *= at.msd / ( np.trace( U ) / 3 )
    b = at.atomData.coherentScatLenFM() / 10
    pos = ( ( 0, 0, 0 ), ( 0, 0.5, 0.25 ), ( 0.5, 0.5, 0.5 ),
            ( 0.5, 0, 0.75 ) )
    dev = 0.0
    for h in info.hklObjects():
        for hkl in zip( h.h, h.k, h.l, strict = True ):
            q = np.asarray( hkl ) / abc
            F = sum( b * np.exp( 2j * np.pi * np.dot( hkl, p )
                                 - 2 * np.pi**2 * q @ U @ q ) for p in pos )
            dev = max( dev, abs( abs( F )**2 / h.f2 - 1 ) )
    print( f'uij check: max deviation of F^2 from an independent calculation'
           f' {dev:.1e} (U33/U11 of the file {U[2,2] / U[0,0]:.3f})' )

def read_axes():
    f = out / 'vdos_mp.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def site():
    return json.loads( ( out / 'phonons.json' ).read_text() )['sites']['Sn']

def msd_of( E, g, T ):
    # msd (Aa^2) of a VDOS of Sn at temperature T (as E^2 below 1 meV).
    c = NC.NCMATComposer( str( out / fn ) )
    c.set_dyninfo_vdos( 'Sn', E[E >= 1e-3], g[E >= 1e-3] )
    return NC.directMultiCreate( c.create_ncmat(),
                                 f'temp={T}K' ).info.atominfos[0].msd

def plot_vdos( plt, cs ):
    Em, gm, _ = compare.mp_phonon_dos( 84 )
    items = [ ( lbl, E, g ) for lbl, ( E, g ), *_ in cs ]
    items.append( ( lbl_tab, Em, gm ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, E, g ), st in styled( items ):
        m = msd_of( E, g, 293.15 ) if lbl == lbl_tab else NC.createInfo(
            f'{dict( files() )[lbl]};temp=293.15K' ).atominfos[0].msd
        ax.plot( 1e3 * E, g / 1e3, label = f'{lbl}, msd(293K)={m:.4f}Aa^2',
                 **st )
        k = E > 0
        mom = [ np.trapezoid( E[k]**p * g[k], E[k] )**( 1 / p )
                for p in ( -2, -1, 1 ) ]
        print( f'{lbl}: <E^-2>^-1/2, <E^-1>^-1, <E>: '
               + ' '.join( f'{1e3 * x:.2f}' for x in mom ) + ' meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 22 )
    ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def plot_vdos_axes( plt ):
    E, ph = read_axes()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    for a in sorted( site()['axes'], key = lambda a: -a['U'] )[:2]:
        g = ph[a['name']]
        em = 1e3 * np.trapezoid( E * g, E )
        # (U11=U22: any axis in the a-b plane is a principal axis)
        lbl = 'Sn, a-b plane' if abs( a['direction'][2] ) < 0.1 \
            else 'Sn, c axis'
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
            f"{lbl}: U={a['U']:.4f} Aa^2 at 293K, mean E {em:.1f} meV" ) )
    ax.plot( 1e3 * E, ph['Sn'] / 1e3, 'k:', lw = 1, label = 'average' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS per axis [1/meV]' )
    ax.set_title( 'Sn at (0,0,0), Materials Project force constants (mp-84)',
                  loc = 'left', fontsize = 9 )
    ax.set_xlim( 0, 22 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos_axes.svg' )

def acoustic( cs ):
    # Debye temperature at 0K of the force constants of mp-84, from the
    # sound velocities in random directions (q of 0.002 1/Aa) and from the
    # VDOS of the proposed file at 1 to 2 meV (as 3 E^2 / E_D^3), against
    # the heat capacity. Also the part of the msd at 293.15K from modes below
    # 2 and 3 meV, per candidate.
    ph = phonons.load_mp( inp / 'mp-84_force_constants.json.xz' )
    cell = ph.primitive.cell
    u = np.random.default_rng( 2 ).normal( size = ( 4000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    q = 0.002
    ph.run_qpoints( q * u @ cell.T )
    hv = ph.qpoints.frequencies[:, :3] * THZ / ( 2 * np.pi * q )
    V = abs( np.linalg.det( cell ) ) / len( ph.primitive.symbols )
    ed = ( 18 * np.pi**2 / V / ( hv**-3.0 ).sum( axis = 1 ).mean() )**( 1 / 3 )
    E, g = cs[1][1]
    k = ( E >= 1e-3 ) & ( E <= 2e-3 )
    ed2 = ( 3 / np.mean( g[k] / E[k]**2 ) )**( 1 / 3 )
    print( f'mp-84: Debye temperature at 0K from the sound velocities'
           f' {ed / compare.KB:.0f}K, from the VDOS at 1 to 2 meV'
           f' {ed2 / compare.KB:.0f}K; heat capacity (Corruccini and Gniewek)'
           f' {th0_cal[0]:g}({th0_cal[1]:g})K' )
    for lbl, ( E0, g0 ), *_ in cs:
        en, g = E0[E0 > 0], g0[E0 > 0]
        w = g / np.tanh( en / ( 2 * compare.KB * 293.15 ) ) / en
        part = [ np.trapezoid( w[en <= x], en[en <= x] ) / np.trapezoid( w, en )
                 for x in ( 2e-3, 3e-3 ) ]
        print( f'{lbl}: part of the msd at 293.15K from modes below 2 and 3'
               ' meV', ' '.join( f'{100 * x:.0f}%' for x in part ) )

def plot_heatcapacity( plt, cs ):
    # Cv of the candidates against Cp - gamma T of Corruccini and Gniewek,
    # and their ratio. Printed: Cv/(Cp - gamma T) - 1 at all temperatures of
    # the table.
    Tc, cp, _ = corruccini()
    ref = cp - gamma * Tc
    T = np.geomspace( 3, 300, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cvf, _ ), st in styled( cs ):
        axs[0].plot( T, [ cvf( t ) for t in T ], label = lbl, **st )
        r = np.array( [ cvf( t ) for t in Tc ] ) / ref - 1
        axs[1].plot( Tc, 100 * r, marker = 'o', ms = 2.5, **st )
        print( f'{lbl}: Cv/(Cp-gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%'
            for t, x in zip( Tc, r, strict = True ) ) )
        k = ( Tc >= 15 ) & ( Tc <= 80 )
        print( f'{lbl}: largest |Cv/(Cp-gamma T)-1| from 15 to 80K'
               f' {100 * np.abs( r[k] ).max():.1f}%' )
    axs[0].plot( Tc, ref, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Corruccini and Gniewek 1960, Cp - gamma T' ) )
    axs[0].plot( T[T < 12], [ compare.cv( *compare.debye_vdos( th0_cal[0] ),
                                          t ) for t in T[T < 12] ], 'k:',
                 lw = 1, label = f'Debye model, {th0_cal[0]:g} K (T^3 term of'
                 ' the heat capacity)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 3e-3, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - gamma T [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -20, 80 )
    axs[1].set_xlim( 3, 300 )
    axs[1].set_ylabel( 'Against Cp - gamma T of\nCorruccini and Gniewek'
                       ' [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_mono29 )
    at = np.array( [ 100.0, 150.0, 200.0 ] )
    d = compare.cp_minus_cv( files()[0][1], at,
                             3e-6 * np.interp( at, ta, al ), bulk_reuss )
    c = np.interp( at, Tc, ref )
    print( f'Cp - Cv (K={bulk_reuss / 1e9:.1f}GPa) over Cp - gamma T at',
           ', '.join( f'{t:g}K {x:.2f} J/(K mol) {100 * x / y:.1f}%' for
                      t, x, y in zip( at, d, c, strict = True ) ) )
    cv = [ cvf( 150.0 ) for _, _, _, cvf, _ in cs ]
    print( 'Cv of the candidates at 150K over Cp - gamma T: from'
           f' {100 * ( min( cv ) / c[1] - 1 ):+.1f}% to'
           f' {100 * ( max( cv ) / c[1] - 1 ):+.1f}%' )
    for t in ( 100, 200, 300 ):
        c = ref[Tc == t][0]
        print( f'Corruccini and Gniewek: Cp - gamma T at {t}K {c:.2f} J/(K'
               f' mol), {c - 3 * compare.R:+.2f} against 3R' )

def plot_debye( plt, cs ):
    # Debye temperatures from the entropy of the candidates, and from the
    # entropy of the Cp of Corruccini and Gniewek and of CODATA (electronic
    # part removed), with the Debye temperature of the T^3 term at 0K.
    # Printed: the entropy of the table against CODATA, and the entropies
    # of the candidates against the table.
    s = entropy_table()
    print( f'Corruccini and Gniewek: S(298.15K) from Cp {s( 298.15 ):.2f} J/(K'
           f' mol), CODATA {S298}({dS298 * 100:.0f}): '
           f'{100 * ( s( 298.15 ) / S298 - 1 ):+.2f}%' )
    T = np.array( [ 10, 15, 20, 30, 40, 50, 60, 80, 100, 110, 120, 150, 200,
                    250, 298.15 ] )
    sl = s( T ) - gamma * T
    th = compare.debye_from_entropy( T, sl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, _, _, S ), st in styled( cs ):
        sc = np.array( [ S( t ) for t in T ] )
        ax.plot( T, compare.debye_from_entropy( T, sc ), label = lbl, **st )
        print( f'{lbl}: S/(S_table-gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * ( a / b - 1 ):+.1f}%' for t, a, b in zip(
                T, sc, sl, strict = True ) ), '; Debye temperatures from the'
               ' entropy', ' '.join( f'{t:g}K {x:.0f}K' for t, x in zip(
                   T, compare.debye_from_entropy( T, sc ), strict = True ) ) )
    print( 'Corruccini and Gniewek: Debye temperatures from the entropy',
           ' '.join( f'{t:g}K {x:.0f}K' for t, x in zip( T, th,
                                                         strict = True ) ) )
    ax.plot( T, th, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'from the Cp of Corruccini and Gniewek 1960' ) )
    thc = compare.debye_from_entropy( [ 298.15 ], [ S298 ], gamma )[0]
    print( f'CODATA: Debye temperature from the entropy at 298.15K'
           f' {thc:.1f}K' )
    ax.plot( [ 298.15 ], [ thc ], 'ks', ms = 4, label = compare.measured(
        'CODATA, S(298.15 K)' ) )
    ax.errorbar( [ 0 ], [ th0_cal[0] ], [ th0_cal[1] ], fmt = 'kD', ms = 4,
                 clip_on = False, label = compare.measured(
                     'Corruccini and Gniewek 1960, T^3 term at 0 K' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature from the entropy [K]' )
    ax.set_xlim( 0, 310 )
    ax.set_ylim( 90, 205 )
    ax.legend( frameon = False, fontsize = 7, loc = 'lower right' )
    plots.save( fig, 'debye.svg' )

def entropy_check( cs ):
    # Phonon energies implied by the entropy of CODATA at 298.15K, against
    # those of each curve. Returns the scale factors of the energies.
    out_ = {}
    for lbl, ( E, g ), *_ in cs:
        d = compare.softening( E, g, [ 298.15 ], [ S298 ], gamma )[0]
        out_[lbl] = np.exp( d )
        sh = compare.entropy( E, g, 298.15 )
        r = sh / ( S298 - gamma * 298.15 ) - 1
        print( f'{lbl}: harmonic S(298.15K) {sh:.2f}'
               f' J/(K mol), CODATA minus gamma T {S298 - gamma * 298.15:.2f},'
               f' phonon energies from the entropy {100 * d:+.1f}%, entropy'
               f' {100 * r:+.1f}%' )
    return out_

def debye_msd( th, T ):
    c = NC.NCMATComposer( str( res / fn ) )
    c.set_dyninfo_debyetemp( 'Sn', th )
    return [ NC.directMultiCreate( c.create_ncmat(), f'temp={t}K'
                                  ).info.atominfos[0].msd for t in T ]

def houben_msd():
    # msd (Aa^2) and error at 110K from u2 of Houben et al. (pm^2).
    h = houben()
    return h['T_K'], h['u2_pm2'] * 1e-4, h['u2_err'] * 1e-4

def plot_msd( plt, cs, scale ):
    # msd of the candidates, with the msd of their curves scaled to the
    # entropy of CODATA at 298.15K, against the msd at 110K of Houben et al.
    # and the Debye model of Hong et al. Printed: the candidates against the
    # other properties of the phonon spectrum of Houben et al.
    T = np.linspace( 2, tmelt, 120 )
    th, uh, duh = houben_msd()
    h = houben()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, ( E, g ), msd, cvf, S ), st in styled( cs ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        f = dict( files() )[lbl]
        s = compare.scaled_msd( f, [ 298.15 ], [ scale[lbl] ] )[0]
        ax.plot( [ 298.15 ], [ s ], 'o', ms = 4, color = st['color'],
                 label = f'{lbl.split( ":" )[0]}, scaled to the entropy at'
                 ' 298.15 K' )
        m0 = msd( 298.15 )
        print( f'{lbl}: msd at 20, 110, 293.15, 298.15K', ' '.join(
            f'{msd( t ):.5f}' for t in ( 20, 110, 293.15, 298.15 ) ),
               f'Aa^2; scaled to the entropy at 298.15K {s:.5f} Aa^2'
               f' ({s / m0 - 1:+.1%})' )
        k2 = np.trapezoid( E**2 * g, E )
        fc = mass * 1.66053907e-27 * k2 / 6.582119569e-16**2
        c110 = cvf( 110 ) / compare.R
        print( f'{lbl}: at 110K against Houben et al.: msd'
               f' {msd( 110 ) / uh - 1:+.1%}, S {S( 110 ) / compare.R:.2f} kB'
               f' ({h["S_kB"]:g}({h["S_err"]:g})), C {c110:.2f}'
               f' kB ({h["C_kB"]:g}({h["C_err"]:g})), mean force constant'
               f' {fc:.0f} N/m ({h["B_N_per_m"]:g}({h["B_err"]:g}))' )
    s = ( entropy_table()( 110 ) - gamma * 110 ) / compare.R
    print( f'Corruccini and Gniewek: lattice entropy at 110K {s:.2f} kB;'
           f' Houben et al.: S {100 * ( h["S_kB"] / s - 1 ):+.1f}% against it,'
           f' msd {uh:.4f}({duh:.4f}) Aa^2' )
    m = [ msd( 293.15 ) for _, _, msd, _, _ in cs ]
    print( f'msd at 293.15K: {cs[0][0]} {100 * ( m[0] / m[1] - 1 ):+.1f}%'
           ' against the proposal' )
    ax.errorbar( [ th ], [ uh ], [ duh ], fmt = 'kD', ms = 4,
                 label = compare.measured( 'Houben et al. 2019, 119Sn nuclear'
                                           ' inelastic scattering' ) )
    ax.plot( T, debye_msd( debye_hong, T ), 'k--', lw = 1, label = (
        f'Debye model, {debye_hong:g} K (Hong et al. 1995, X-ray),'
        ' calculated' ) )
    print( f'Debye model {debye_hong:g}K: msd at 110, 293.15K', ' '.join(
        f'{x:.5f}' for x in debye_msd( debye_hong, [ 110, 293.15 ] ) ),
           'Aa^2' )
    ax.axvspan( 0, 286, color = '0.93', lw = 0 )
    ax.text( 143, 0.0015, 'alpha-Sn stable, beta-Sn metastable',
             fontsize = 7, ha = 'center' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmelt )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 6.5, loc = 'upper left' )
    plots.save( fig, 'msd.svg' )

def bragg():
    # Printed: Bragg cross sections of the file of NCrystal 4.4.6 and of
    # Sn_sg141.ncmat of results/ against the proposal at 293.15K, at 0.8,
    # 1.5, 2.5 and 4Aa.
    wl = np.array( [ 0.8, 1.5, 2.5, 4.0 ] )
    r0 = load( out / fn, ';comp=bragg' ).scatter.xsect( wl = wl )
    for lbl, f in ( ( lbl_old, inp / fn ), ( 'results/Sn_sg141.ncmat',
                                             res / fn ) ):
        x = load( f, ';comp=bragg' ).scatter.xsect( wl = wl )
        print( f'{lbl}: Bragg at 293.15K and 0.8, 1.5, 2.5, 4Aa against the'
               ' proposal', ' '.join( f'{100 * ( a / b - 1 ):+.1f}%' for a, b
                                      in zip( x, r0, strict = True ) ) )
    for lbl, f in files():
        i = load( f, ';comp=inelas' ).scatter.xsect( wl = wl )
        print( f'{lbl}: inelastic at 293.15K and 0.8, 1.5, 2.5, 4Aa', ' '.join(
            f'{x:.3f}' for x in i ), 'barn' )
    print( 'Sn_sg141.ncmat of results/ and of NCrystal 4.4.6: density',
           ' '.join( f'{NC.createInfo( str( f ) ).density:.4f}' for f in (
               res / fn, inp / fn ) ), 'g/cm3' )

def plot_xs( plt ):
    # Total cross sections of the candidates, at 77, 293.15 and 450K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.6 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in styled( files() ):
        for t, ls in ( ( '293.15K', '-' ), ( '77K', ':' ), ( '450K', '--' ) ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), **{ **st, 'ls' : ls },
                         label = f'{lbl}, {t}' if not cfg else None )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6.5, ncols = 1, loc = 'outside upper center' )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Against the measured total cross sections: the candidates at 293.15
    # and 478K, and the proposal without Bragg scattering (large crystals).
    # The ratios use the temperature of the data.
    Em = np.geomspace( 2e-4, 20, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in styled( files() ):
        for t, a in ( ( '293.15K', 1.0 ), ( '478K', 0.45 ) ):
            m = NC.load( f'{f};temp={t}' )
            axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ),
                         **{ **st, 'alpha' : a }, label = f'{lbl}, {t}' )
    m = NC.load( f'{out / fn};temp=293.15K;bragg=0' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), ':', color = 'C3',
                 lw = 1, label = 'PROPOSED, 293.15K, no Bragg scattering' )
    for i, ( s, ( lbl, cfg ) ) in enumerate( exfor_sets.items() ):
        en, x, _ = compare.exfor( s )
        axs[0].plot( en, x, 'o', ms = 2, color = f'C{i % 3 + 4 * ( i > 2 )}',
                     label = compare.measured( f'{lbl} (EXFOR {s})' ) )
        for j, ( flbl, f ) in enumerate( files() ):
            m = NC.load( f'{f};{cfg or "temp=293.15K"}' )
            r = x / compare.total_xs( m, NC.ekin2wl( en ) )
            if j == 1:
                axs[1].plot( en, r, 'o', ms = 2,
                             color = f'C{i % 3 + 4 * ( i > 2 )}' )
            for lo, hi in ( ( 0, 0.0024 ), ( 0.0024, 0.1 ), ( 0.1, 1 ),
                            ( 1, 20 ) ):
                sel = ( en >= lo ) & ( en < hi )
                if sel.sum() > 2:
                    print( f'{lbl}, {flbl}: data/model {lo:g}-{hi:g} eV: mean'
                           f' {r[sel].mean():.3f}, std {r[sel].std():.3f}'
                           f' ({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, 9 )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6, ncols = 2, loc = 'outside upper center' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].axvline( NC.wl2ekin( 5.8315 ), color = 'k', lw = 0.5, ls = ':' )
    axs[1].set_ylabel( 'Data / proposed file' )
    axs[1].set_ylim( 0.3, 1.4 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    m = NC.load( f'{out / fn};temp=293.15K' )
    sa = m.info.atominfos[0].atomData.captureXS()
    for e in ( 0.5e-3, 1e-3, 2e-3 ):
        t, ab = ( compare.total_xs( m, NC.ekin2wl( e ) ),
                  m.absorption.xsect( ekin = e ) )
        print( f'proposed file at {1e3 * e:g} meV: total {t:.3f} b, absorption'
               f' {ab:.3f} b; with the absorption of Mughabghab 2006 (0.603 b'
               f' at 2200 m/s, NCrystal {sa:.3f} b,'
               f' {100 * ( 0.603 / sa - 1 ):+.1f}%) total'
               f' {100 * ab * ( 0.603 / sa - 1 ) / t:+.1f}%' )
    inel = NC.load( f'{out / fn};temp=293.15K;comp=inelas' )
    ad = m.info.atominfos[0].atomData
    for w in ( 1.5, 4.0 ):
        print( f'proposed file at {w}Aa and 293.15K: inelastic'
               f' {inel.scatter.xsect( wl = w ):.3f} of the total'
               f' {compare.total_xs( m, w ):.3f} barn' )
    print( 'coherent part of the bound scattering cross section of Sn'
           f' {ad.coherentXS() / ad.scatteringXS():.3f}' )

def r4( y ):
    return [ float( f'{v:.4g}' ) for v in y ]

comment_xs = ( 'Below the Bragg cut-off (2.4 meV, 5.83 Aa) Palevsky 1954, '
               'Zhitarev et al. 1981 and Knopf et al. 1997 are 12 to 18% '
               'below the curve, those of Mayer et al. 1981 scatter about 10% '
               'above it. Absorption is most of the cross section there (4.45 '
               'barn of 4.97 at 0.5 meV): the 0.603(9) barn at 2200 m/s of '
               'Mughabghab 2006, 3.7% below that of NCrystal, would lower the '
               'curve by 3%, so the difference is not explained. Above the '
               'cut-off Mayer et al. agree with the curve within 2% up to 20 '
               'eV, and the data of Palevsky and of Havens et al. 1948 lie '
               'between the curves with and without Bragg scattering, as for '
               'large crystals. The phonon spectra change the total by at '
               'most a few percent: inelastic scattering is 2.2 barn of the '
               'total at 1.5 Aa.' )

validation = f"""\
# Validation of {fn} against measured total cross sections, heat capacities,
# entropies and a mean squared displacement.

[[datafile]]
file = "{fn_brovman}"
label = "Brovman and Kagan (digitised)"
reason = "The phonon spectrum calculated by Brovman and Kagan 1966, digitised \
from a figure of Barla et al. 2000, without uij: heat capacity 38% above the \
measured one at 15 K and 14% at 30 K, entropy 3.9% above that of CODATA at \
298 K, and a mean squared displacement at 293 K 31% above that of \
Sn_sg141.ncmat (Bragg cross section 15% lower at 1.5 Aa wavelength, 24% at \
0.8 Aa)."
extra = true

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = ["", "bragg=0"]
extra_cfg = ["temp=478K"]
comment = "{{comment_xs}}"

[[plot.data]]
exfor = "30592002"

[[plot.data]]
exfor = "11355003"

[[plot.data]]
exfor = "11355004"
extra = true

[[plot.data]]
exfor = "41323007"

[[plot.data]]
exfor = "22451016"

[[plot.data]]
exfor = "11795003"
note = "read from a curve"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values of Corruccini and Gniewek 1960 are smoothed from the \
measurements of five studies (accuracy at best 1% up to 20 K and 0.2% above \
40 K), in the normal state (tin is superconducting below 3.72 K). \
Sn_sg141.ncmat is within 2% of them from 15 to 80 K. Below 10 K it is too \
high (49% at 6 K, 9% at 8 K): its sound velocities give a Debye temperature \
of 135 K at 0 K, against 195 K from the measured heat capacity. Above 80 K it \
falls below the measurements, by 2.6% at 100 K and 4.9% at 300 K, as the \
phonons soften on heating and Cp rises above Cv: at 200 K Cp - gamma T \
reaches 3R, the limit of any harmonic Cv. The plot ends at 150 K, where Cp - \
Cv (from the expansion of NBS Monograph 29 and the elastic constants of \
Rayne and Chandrasekhar 1960) is 1.5% of Cp - gamma T, more than the \
candidates differ there (1.1%)."
xmin = 3
xmax = 150

[[plot.data]]
literature = "corruccini1960_sn"
gamma = [{{g0:.2e}}, {{g1:.2e}}]
gamma_reference = "{{bryant}}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean logarithm of the \
phonon energies there. Sn_sg141.ncmat is within 0.5% of the entropy \
integrated from the heat capacity of Corruccini and Gniewek 1960 from 40 to \
110 K, and 2.1% below at 298 K (the phonon energies 3.5% too high against \
CODATA), as the phonons soften on heating. The entropy integrated from the \
heat capacity is 0.4% above that of CODATA at 298 K."
xmin = 10
xmax = 300

[[plot.data]]
literature = "corruccini1960_sn_entropy"
gamma = [{{g0:.2e}}, {{g1:.2e}}]
gamma_reference = "{{bryant}}"

[[plot.data]]
literature = "cox1989_sn_entropy"
gamma = [{{g0:.2e}}, {{g1:.2e}}]
gamma_reference = "{{bryant}}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Houben et al. 2019 derived the mean squared displacement along the \
beam from the phonon spectrum of 119Sn in a tin foil measured by nuclear \
inelastic scattering at 110 K. Sn_sg141.ncmat is 27% above it. That spectrum \
lacks low energy modes, which carry much of the displacement: its entropy, \
2.9(1) kB, is 8% below the one of the measured heat capacity (3.16 kB), \
which Sn_sg141.ncmat matches within 0.5%. From the measured entropy at 298 K \
the displacement at room temperature is about 7% above that of \
Sn_sg141.ncmat, but its low energy modes are too many (see the heat \
capacity), which acts the other way. Not shown: the Debye temperature of 161 \
K from X-ray diffraction of Hong et al. 1995 (msd 0.0140 Aa^2 at 293 K), \
known only from its abstract."
xmin = 2
xmax = 505

[[plot.data]]
literature = "houben2019_sn"
element = "Sn"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectra of tin measured by nuclear inelastic \
scattering (Barla et al. 2000, Houben et al. 2019) are only shown in figures \
of the publications."
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data file of the other candidate.
    compare.export_validation( fn, validation.format(
        comment_xs = comment_xs, g0 = gamma_range[0], g1 = gamma_range[1],
        bryant = bryant_doi ) )
    compare.export_datafile( fn_brovman )
    cref = ref( [ 'R.J.Corruccini', 'J.J.Gniewek' ], 'Specific heats and'
                ' enthalpies of technical solids at low temperatures: a'
                ' compilation from the literature', 'NBS Monograph 21 (1960)',
                1960, '10.6028/NBS.MONO.21' )
    T, cp, _ = corruccini()
    compare.export_literature(
        'corruccini1960_sn', cref,
        'Heat capacity of white tin (beta-Sn) in the normal state from 4 to'
        ' 300 K, smoothed values of Table 4 of the publication (J/(g K),'
        ' multiplied by 118.71 g/mol) from the measurements of Corak and'
        ' Satterthwaite 1956, Goodman 1957, Keesom and van den Ende 1932,'
        ' Lange 1924 and Rodebush 1923. Stated accuracy at best about 1% up'
        ' to 20 K and 0.2% above 40 K.',
        'heat_capacity', [ { 'temperatures_K' : T,
                             'cp_J_per_K_mol' : r4( cp ) } ] )
    s = entropy_table()
    k = T >= 10
    compare.export_literature(
        'corruccini1960_sn_entropy', cref,
        'Entropy of white tin (beta-Sn) from 10 to 300 K, integrated from the'
        ' heat capacities of Table 4 of the publication (Cp/T, with Cp -'
        ' gamma T interpolated in ln T by monotone cubic splines, gamma = 1.80'
        ' mJ/(K^2 mol), and as T^3 below 4 K). S(298.15 K) = 51.40 J/(K mol),'
        ' 0.4% above the CODATA value of 51.18(8).',
        'entropy', [ { 'temperatures_K' : T[k],
                       's_J_per_K_mol' : r4( s( T[k] ) ) } ],
        calculated = True )
    compare.export_literature(
        'cox1989_sn_entropy', ref( [ 'J.D.Cox', 'D.D.Wagman',
                                     'V.A.Medvedev' ], 'CODATA Key Values for'
                                   ' Thermodynamics', 'Hemisphere, New York'
                                   ' (1989)', 1989,
                                   url = 'https://webbook.nist.gov/cgi/cbook'
                                   '.cgi?ID=C7440315&Mask=2' ),
        'Entropy of white tin (beta-Sn) at 298.15 K, the CODATA key value'
        ' (an evaluation of calorimetry, so shown as calculated), as given by'
        ' the NIST Chemistry WebBook.',
        'entropy', [ { 'temperatures_K' : [ 298.15 ],
                       's_J_per_K_mol' : [ S298 ],
                       's_err_J_per_K_mol' : [ dS298 ] } ],
        calculated = True )
    th, uh, duh = houben_msd()
    compare.export_literature(
        'houben2019_sn', ref(
            [ 'K.Houben', 'J.K.Jochum', 'D.P.Lozano', 'M.Bisht', 'E.Menendez',
              'D.G.Merkel', 'R.Ruffer', 'A.I.Chumakov', 'S.Roelants',
              'B.Partoens', 'M.V.Milosevic', 'F.M.Peeters', 'S.Couet',
              'A.Vantomme', 'K.Temst', 'M.J.Van Bael' ], 'In situ study of the'
            ' alpha-Sn to beta-Sn phase transition in low-dimensional systems:'
            ' Phonon behavior and thermodynamic properties', 'Physical Review'
            ' B 100 (2019) 075408', 2019, '10.1103/PhysRevB.100.075408' ),
        'Mean squared displacement along the beam of the 119Sn atoms of a'
        ' beta-Sn reference foil at 110 K, derived from its phonon density of'
        ' states measured by nuclear inelastic scattering (resolution 1 meV),'
        ' Table IV of the publication (61(3) pm^2, with a Lamb-Mossbauer'
        ' factor of 0.41(2)). Its entropy in the same table, 2.9(1) kB, is 8%'
        ' below that of the measured heat capacity at 110 K.',
        'msd', [ { 'temperatures_K' : [ th ], 'msd_AA2' : [ uh ],
                   'msd_err_AA2' : [ duh ] } ] )

def main():
    plt = plots.plt()
    cs = curves()
    check_corruccini()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt, cs )
    plot_vdos_axes( plt )
    acoustic( cs )
    plot_heatcapacity( plt, cs )
    plot_debye( plt, cs )
    plot_msd( plt, cs, entropy_check( cs ) )
    bragg()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()

if __name__ == '__main__':
    main()
