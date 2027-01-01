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


# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curve, heat capacity and entropy against Arblaster 2017, and msd
# against measured and modelled Debye-Waller factors, and the phonon
# dispersion measured by Powell et al. 1977 against their force constant
# model. Printed: the numbers of the README (also the total cross sections
# against EXFOR). Also the files for ncrystal-datalib: validation plots and
# data from publications.

import csv

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import bvk, compare, matutils, plots

fn = 'Nb_sg229.ncmat'
el = 'Nb'
a = 3.3004
vdos_label = 'Landolt-Boernstein (296K)'
cifs = [
    ( 'COD 9008546 (Wyckoff 1963, a=3.3004)',
      'cod_9008546.cif' ),
    ( 'COD 1539041 (Roberge 1975, a=3.3063)',
      'cod_1539041.cif' ),
    ( 'mp-75 (DFT, a=3.3176)',
      'mp-75.cif' ) ]
janaf_table = 'Nb-002'
thermo_table = 'arblaster2017_table15.csv'
thermo_src = 'Arblaster 2017'
gamma = 0.00781
cv_ranges = ( ( 10, 20 ), ( 20, 30 ), ( 30, 50 ), ( 50, 100 ), ( 100, 200 ),
              ( 200, 300 ) )
print_temps = ( 10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250,
                298.15 )
exfor = [
           '30591002', '30591003', '30591004', '11751005', '11751021',
           '10404006', '31668002', '23605002', '23605003' ]
name = 'niobium'
sears_dos = ( 'Sharp, '
              'Journal of Physics C 2 (1969) 421' )
thermo_id = 'arblaster2017_nb'
thermo_title = 'The Thermodynamic Properties of Niobium'
thermo_pub = 'Journal of Phase Equilibria and Diffusion 38 (2017) 707-722'
thermo_year = 2017
thermo_doi = '10.1007/s11669-017-0557-4'
thermo_where = 'Table 15'

def table( name ):
    # Rows of a CSV table in input/ (comment lines starting with #).
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def paren( v ):
    # Value and error of a number printed as 0.26(1).
    x, d = v.rstrip( ')' ).split( '(' )
    dec = len( x.split( '.' )[1] ) if '.' in x else 0
    return float( x ), float( d ) * 10.0**-dec

def butt():
    # B (Aa^2) at 293K and its error, from Table 1 of Butt et al. 1988.
    return paren( table( 'butt1988_table1.csv' )[0]['B_AA2'] )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15 with
    # their Table 1, with f_-1 + (pi^2/3) alpha y^2 below y = 0.2.
    r = table( 'sears1991_tables.csv' )[0]
    y = np.asarray( T, dtype = float ) / float( r['T_m_K'] )
    J = np.where( y < 0.2, float( r['f_m1'] ) + np.pi**2 / 3
                  * float( r['alpha'] ) * y**2,
                  2 * float( r['f_m2'] ) * y + 1 / ( 6 * y )
                  - float( r['f_2'] ) / ( 360 * y**3 ) )
    return 39.904 * J / ( float( r['M'] ) * float( r['nu_m_THz'] ) ) / (
        8 * np.pi**2 )

def thermo_ref():
    # Measured (evaluated) T, Cp and S (J/(K mol)) up to 300K.
    if thermo_table:
        rows = table( thermo_table )
        return tuple( np.array( [ float( r[k] ) for r in rows ] )
                      for k in ( 'T_K', 'Cp', 'S' ) )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    return T, cp, S

def files():
    return ( ( compare.old( vdos_label ), matutils.subdir( 'input' ) / fn ), )

def candidate():
    return ( compare.candidate( 'force constants of Powell et al. 1977' ),
             matutils.subdir( 'output' ) / produce.fn_bvk )

# Directions of Table 1 of Powell et al. 1977 (named as in ncrystal-datalib):
# start and vector of q (units 2pi/a), end of zeta, and the blocks of
# polarisations the dynamical matrix splits into along them (by symmetry).
# Each measured branch is matched to the model branch (block, index in
# energy within the block) nearest to it.
directions = {
    '[z00]' : ( 'Gamma-H', ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0,
                ( ( ( 1, 0, 0 ), ), ( ( 0, 1, 0 ), ) ) ),
    '[zzz]' : ( 'Gamma-P-H', ( 0, 0, 0 ), ( 1, 1, 1 ), 1.0,
                ( ( ( 1, 1, 1 ), ), ( ( 1, -1, 0 ), ) ) ),
    '[zz0]' : ( 'Gamma-N', ( 0, 0, 0 ), ( 1, 1, 0 ), 0.5,
                ( ( ( 1, 1, 0 ), ), ( ( 0, 0, 1 ), ), ( ( 1, -1, 0 ), ) ) ),
    '[1/2 1/2 z]' : ( 'N-P-N', ( 0.5, 0.5, 0 ), ( 0, 0, 1 ), 1.0,
                      ( ( ( 1, -1, 0 ), ), ( ( 1, 1, 0 ), ( 0, 0, 1 ) ) ) ),
    '[zz1]' : ( 'H-N', ( 0, 0, 1 ), ( 1, 1, 0 ), 0.5,
                ( ( ( 1, -1, 0 ), ), ( ( 1, 1, 0 ), ( 0, 0, 1 ) ) ) ) }
THZ = 4.135667696 # meV

def powell_table1():
    # {(direction, branch): (zeta, nu, error)} of Table 1 of Powell et al.
    # (THz), the error of nu or, where zeta has the error, none (0).
    out = {}
    for r in table( 'powell1977_table1.csv' ):
        out.setdefault( ( r['direction'], r['branch'] ), [] ).append(
            ( float( r['zeta'] ), float( r['nu (THz)'] ),
              float( r['nu_error (THz)'] or 0 ) ) )
    return { k : tuple( np.array( x ) for x in zip( *v, strict = True ) )
             for k, v in out.items() }

def model_branches( d, zeta ):
    # Frequencies (THz) of the branches of the model of Powell et al. along
    # direction d at zeta: {(block, index): array}.
    _, q0, v, _, blocks = directions[d]
    q = np.asarray( q0, dtype = float ) + np.outer( zeta, v )
    rs, phis = bvk.neighbours( produce.powell_shells() )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( produce.mass * bvk.AMU )
    out = {}
    for i, b in enumerate( blocks ):
        B = np.array( b, dtype = float )
        B /= np.linalg.norm( B, axis = 1 )[:, None]
        ev = np.linalg.eigvalsh( np.einsum( 'ai,qij,bj->qab', B, D, B ) )
        for k in range( ev.shape[1] ):
            out[i, k] = np.sqrt( np.clip( ev[:, k], 0, None ) ) / (
                2 * np.pi * 1e12 )
    if d == '[1/2 1/2 z]':
        # The two branches polarised in the (1,-1,0) plane are degenerate at
        # P (zeta 0.5) and pass through each other there: beyond P the upper
        # one continues as the lower.
        hi = np.asarray( zeta ) > 0.5
        out[1, 0], out[1, 1] = ( np.where( hi, out[1, 1], out[1, 0] ),
                                 np.where( hi, out[1, 0], out[1, 1] ) )
    return out

def matched( d, zeta, nu ):
    # The model branch matched to a measured branch (zeta, nu) along d.
    br = model_branches( d, zeta )
    return min( br, key = lambda k: np.mean( ( nu / br[k] - 1 )**2 ) )

def plot_dispersion( plt ):
    # Table 1 of Powell et al. against their model. Printed: mean and rms of
    # measured/model-1 per branch. Returns the rms per branch and of all.
    meas = powell_table1()
    fig, axs = plt.subplots( 1, 5, figsize = ( 7.6, 3.8 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 v[3] + 0.2 for v in directions.values() ] )
    ax_of = dict( zip( directions, axs, strict = True ) )
    lbl = compare.proposed( '' )
    st = { **compare.style( lbl ), 'color' : 'C0', 'lw' : 1.0 }
    allr, rms, first = [], {}, True
    for d, ( name, _, _, zmax, _ ) in directions.items():
        x = np.linspace( 0, zmax, 101 )
        for i, y in enumerate( model_branches( d, x ).values() ):
            ax_of[d].plot( x, THZ * y, **st, label = (
                candidate()[0].replace( 'force constants', 'model' )
                if first and i == 0 else None ) )
        for ( dd, b ), ( z, nu, _ ) in meas.items():
            if dd != d:
                continue
            k = matched( d, z, nu )
            r = nu / model_branches( d, z )[k] - 1
            allr += list( r )
            rms[d, b] = np.sqrt( ( r**2 ).mean() )
            print( f'{d} {b}: {len( z )} points, model branch {k},'
                   f' measured/model-1 mean {100 * r.mean():+.2f}%, rms'
                   f' {100 * rms[d, b]:.2f}%' )
            ax_of[d].plot( z, THZ * nu, 'o', ms = 2.5, mfc = 'none',
                           color = 'k', mew = 0.6, label = (
                               compare.measured( 'Powell et al. 1977,'
                                                 ' 296K' )
                               if first else None ) )
            first = False
        ax_of[d].set_title( name, loc = 'left', fontsize = 9 )
        ax_of[d].set_xlim( 0, zmax )
        ax_of[d].set_xlabel( 'zeta' )
    allr = np.array( allr )
    rms['all'] = np.sqrt( ( allr**2 ).mean() )
    print( f'all {len( allr )} points: mean {100 * allr.mean():+.2f}%, rms'
           f' {100 * rms["all"]:.2f}%' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 30 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    return rms

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{inp / fn};temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 2.2 * a, 1501 )
    ref = m.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( wl, ref, lw = 1.4, color = '0.55',
             label = f'{fn} (NCrystal 4.4.6), a={a:g}' )
    for i, ( lbl, cif ) in enumerate( cifs ):
        x = plots.bragg_from_cif( inp / cif, m.info )
        xs = x.scatter.xsect( wl = wl )
        ax.plot( wl, xs, '--' if cif.startswith( 'mp-' ) else ':', lw = 1,
                 color = f'C{i}', label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| '
               f'{np.abs( xs - ref ).mean() / ref.mean():.2%}, density '
               f'{x.info.density:.4f} (file {m.info.density:.4f}) g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( f'{el} at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, g = compare.full_vdos( files()[0][1] )
    info = NC.createInfo( str( files()[0][1] ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    st = compare.style( files()[0][0] )
    ax.plot( 1e3 * E, g / 1e3, label = files()[0][0], **st )
    ax.axvline( 1e3 * e0, color = 'k', lw = 0.5, ls = ':' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )
    lo = e0 >= E
    kt = 2 * compare.KB * 293.15
    w = np.where( E > 0, g / np.where( E > 0, E, 1 ) / np.tanh(
        np.where( E > 0, E, 1 ) / kt ), g[1] * kt / E[1]**2 )
    print( f'VDOS: mean energy {1e3 * np.trapezoid( E * g, E ):.2f} meV, '
           f'grid from {1e3 * e0:.2f} to {1e3 * E[-1]:.2f} meV, modes below '
           f'the grid {np.trapezoid( g[lo], E[lo] ):.2%}, their part of the '
           'msd at 293.15K '
           f'{np.trapezoid( w[lo], E[lo] ) / np.trapezoid( w, E ):.2%}' )

def plot_thermo( plt ):
    # Cv against Cp and Cp - gamma T, and the mean shift of the phonon
    # energies implied by the entropy (with and without gamma T).
    T, cp, S = thermo_ref()
    E, g = compare.full_vdos( files()[0][1] )
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    d0 = compare.softening( E, g, T, S )
    dg = compare.softening( E, g, T, S, gamma )
    lbl, st = files()[0][0], compare.style( files()[0][0] )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.linspace( 2, 300, 300 )
    axs[0].plot( Tc, [ compare.cv( E, g, t ) for t in Tc ], label = lbl,
                 **st )
    axs[0].plot( T, cp, 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( f'Cp, {thermo_src}' ) )
    axs[0].plot( T, cp - gamma * T, 'ko', ms = 3, label = compare.measured(
        f'Cp - gamma T, gamma={1e3 * gamma:g} mJ/(K^2 mol)' ) )
    axs[1].plot( T, cv / cp - 1, marker = 'o', ms = 3, mfc = 'none',
                 label = 'against Cp', **st )
    axs[1].plot( T, cv / ( cp - gamma * T ) - 1, marker = 'o', ms = 3,
                 label = 'against Cp - gamma T', **st )
    axs[2].plot( T, 100 * d0, marker = 'o', ms = 3, mfc = 'none',
                 label = 'from S', **st )
    axs[2].plot( T, 100 * dg, marker = 'o', ms = 3,
                 label = 'from S - gamma T', **st )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    cl, cf = candidate()
    Ec, gc = compare.full_vdos( cf )
    cvc = np.array( [ compare.cv( Ec, gc, t ) for t in T ] )
    dc = compare.softening( Ec, gc, T, S, gamma )
    stc = compare.style( cl )
    axs[0].plot( Tc, [ compare.cv( Ec, gc, t ) for t in Tc ], label = cl,
                 **stc )
    axs[1].plot( T, cvc / ( cp - gamma * T ) - 1, marker = 'o', ms = 3,
                 label = f'{cl}, against Cp - gamma T', **stc )
    axs[2].plot( T, 100 * dc, marker = 'o', ms = 3,
                 label = f'{cl}, from S - gamma T', **stc )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
    for ( l_, c_, d_, e_, g_ ) in ( ( files()[0][0], cv, dg, E, g ),
                                    ( cl, cvc, dc, Ec, gc ) ):
        r = c_ / ( cp - gamma * T ) - 1
        print( f'{l_}: theta0 {compare.theta0( e_, g_ ):.1f}K, mean energy'
               f' {1e3 * np.trapezoid( e_ * g_, e_ ):.2f} meV, mean'
               ' Cv/(Cp-gamma T)-1 ' + ', '.join(
                   f'{lo}-{hi}K {100 * r[k].mean():+.1f}%'
                   for ( lo, hi ), k in zip( cv_ranges, compare.in_ranges(
                       T, cv_ranges ), strict = True ) )
               + '; energies from S-gamma T ' + ', '.join(
                   f'{t:g}K {100 * x:+.1f}%' for t, x in
                   zip( T, d_, strict = True ) if t in ( 50, 100, 200,
                                                        298.15 ) ) )
    for t, c, p, x, y in zip( T, cv, cp, d0, dg, strict = True ):
        if t in print_temps:
            print( f'T={t:g}K: Cv {c:.3f}, Cp {p:.3f}, Cp-gamma T '
                   f'{p - gamma * t:.3f} J/(K mol), Cv/Cp-1 {c / p - 1:+.3f},'
                   f' Cv/(Cp-gamma T)-1 {c / ( p - gamma * t ) - 1:+.3f}; S '
                   f'{compare.entropy( E, g, t ):.3f} against '
                   f'{S[t == T][0]:.3f}'
                   f'; energies from S {100 * x:+.1f}%, from S-gamma T '
                   f'{100 * y:+.1f}%' )
    th = compare.debye_from_entropy( T[T >= 50], S[T >= 50], gamma )
    print( 'Debye temperatures from S - gamma T:', ' '.join(
        f'{t:g}K {x:.0f}' for t, x in zip( T[T >= 50], th, strict = True )
        if t in ( 50, 100, 200, 298.15 ) ) )

def plot_msd( plt ):
    T = np.linspace( 2, 600, 120 )
    f = files()[0][1]
    m = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
    lbl = files()[0][0]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, m, label = lbl, **compare.style( lbl ) )
    cl, cf = candidate()
    ax.plot( T, [ NC.createInfo( f'{cf};temp={t}K' ).atominfos[0].msd
                  for t in T ], label = cl, **compare.style( cl ) )
    ts = np.array( [ 20, 50, 100, 150, 200, 293, 400, 500, 600 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    b, db = butt()
    k = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ b / k ], [ db / k ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={b:g}({db:g}) Aa^2, Butt et '
                                           'al. 1988' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 600 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    m293 = NC.createInfo( f'{f};temp=293K' ).atominfos[0].msd
    m20 = NC.createInfo( f'{f};temp=20K' ).atominfos[0].msd
    print( f'msd at 293K {m293:.5f} Aa^2 (B {k * m293:.3f} Aa^2): '
           f'{m293 / ( b / k ) - 1:+.1%} against Butt et al. ({b / k:.5f}, '
           f'{( k * m293 - b ) / db:+.1f} sigma), '
           f'{m293 / sears_msd( 293 ) - 1:+.1%}'
           f' against Sears and Shelley ({sears_msd( 293 ):.5f}); at 20K '
           f'{m20:.5f}, Sears and Shelley {sears_msd( 20 ):.5f} '
           f'({m20 / sears_msd( 20 ) - 1:+.1%})' )
    c293 = NC.createInfo( f'{cf};temp=293K' ).atominfos[0].msd
    print( f'{cl}: msd at 293K {c293:.5f} Aa^2 (B {k * c293:.3f} Aa^2),'
           f' {c293 / m293 - 1:+.1%} against the file,'
           f' {c293 / ( b / k ) - 1:+.1%} against Butt et al.; mesh sum of'
           ' the model'
           f' {bvk.msd( produce.powell_model(), produce.mass, 293 ):.5f}' )
    wl = np.array( [ 0.6, 1.0, 1.8 ] )
    xb = [ NC.load( f'{f_};temp=293.15K;comp=bragg' ).scatter.xsect( wl = wl )
           for f_ in ( f, cf ) ]
    print( 'candidate: Bragg cross sections at 0.6, 1, 1.8Aa, 293.15K '
           + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
               xb[1], xb[0], strict = True ) ) )
    for wl in ( 1.0, 2.0 ):
        x = [ NC.load( f'{f};temp=293K;comp=bragg;vdoslux=3' )
              .scatter.xsect( wl = wl ) ]
        print( f'Bragg cross section at {wl:g} Aa, 293K: {x[0]:.4f} barn' )

def exfor_data( s ):
    # Energies (eV), cross sections (barn) and temperature (K) of an EXFOR
    # subentry in input/.
    E, xs, _ = compare.exfor( s )
    return E, xs, compare.exfor_temperature( s )

def exfor_ratios():
    # Median ratio of the EXFOR data to the file (at the temperature of the
    # data, if given), in ranges of energy.
    f = files()[0][1]
    for s in exfor:
        E, xs, t = exfor_data( s )
        m = NC.load( f'{f};temp={t}K' )
        ok = np.isfinite( xs ) & ( E > 0 )
        r = xs[ok] / ( m.scatter.xsect( ekin = E[ok] )
                       + m.absorption.xsect( ekin = E[ok] ) )
        Eo = E[ok]
        parts = []
        for lo, hi in ( ( 1e-9, 5e-3 ), ( 5e-3, 0.1 ), ( 0.1, 1.0 ),
                        ( 1.0, 10.0 ), ( 10.0, 30.0 ) ):
            k = ( Eo >= lo ) & ( Eo < hi )
            if k.any():
                parts.append( f'{lo:g}-{hi:g} eV {np.median( r[k] ):.3f} '
                              f'({k.sum()}, {r[k].min():.3f}-'
                              f'{r[k].max():.3f})' )
        print( f'EXFOR {s} ({t:g}K, {Eo.min():.3g}-{Eo.max():.3g} eV): '
               'data/file', ', '.join( parts ) )

def summary():
    f = files()[0][1]
    for t in ( 293.15, 20 ):
        info = NC.createInfo( f'{f};temp={t}K' )
        ai = info.atominfos[0]
        print( f'density {info.density:.4f} g/cm3, msd at {t}K '
               f'{ai.msd:.5f} Aa^2, Debye temperature '
               f'{ai.debyeTemperature:.1f}K' )

validation = """\
# Validation of Nb_sg229.ncmat against measured total cross sections,
# Debye-Waller factor and phonon dispersion, and evaluated heat capacities
# and entropies.

[[datafile]]
file = "Nb_sg229_bvk_powell1977.ncmat"
label = "force constants of Powell et al. 1977"
reason = "VDOS calculated from the seventh neighbour force constants that \
Powell et al. 1977 fitted to the phonons of niobium measured at 296 K (220 \
frequencies within RMS_ALL% rms). It is nearly the curve of Nb_sg229.ncmat: \
same mean energy (18.0 meV), mean squared displacement at 293 K 1.7% lower \
(B 0.516 against 0.524 Aa^2), heat capacity 1.3% lower at 20 K and within \
0.5% from 30 to 298 K, Bragg cross sections at 293 K 0.7% higher at 1 Aa."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
extra_cfg = ["temp=78K", "temp=425K"]
comment = "Bragg scattering makes up most of the cross section of niobium \
below 0.1 eV (4.5 of 6.5 barn at 1.8 Aa wavelength). At 1 Aa inelastic \
scattering is 2.3 barn of the total 6.7 barn. Wang et al. 2011 agree within \
0.4% from 0.1 to 30 eV and are 2.7% lower at 55 to 100 meV. At 10 to 20 meV \
the metal samples are well below the curve (Serpa 1970 by 27%, Wu et al. 1947 \
by 19%, the 10 mm plate of Endo et al. 2022 by 16%), the powder of Adib et al. \
1981 only by 3%. There the 3 mm plate of Endo et al. (on request) is 10% above \
their 10 mm plate, so the deficit depends on the sample: likely extinction in \
the metal plates, which the data file does not model. Serpa 1970 agrees \
within 0.3% below the Bragg cut-off (3.8 meV), is 50% lower just above it and \
11% lower at 50 to 100 meV, within 0.6% from 0.1 to 1 eV and 2.9% higher from \
1 to 2.2 eV. Wu et al. 1947 (broad resolution, read from a figure) are 3% \
lower from 20 meV to 1 eV. Endo et al. (10 mm plate) are 4 to 6% higher from \
20 to 100 meV and 6 to 8% higher from 0.1 to 30 eV. Adib et al. 1981 (powder) \
are 50% higher below the Bragg cut-off at 293 K, 49 and 54% at 78 and 425 K \
(on request), within 1% at 3.8 to 5 meV and 6 to 9% lower from 20 meV to 2 \
eV. Also on request: Wu et al. 1947 at good resolution above 0.5 eV (same \
sample, within 1% up to 30 eV, as Wang et al. 2011)."

[[plot.data]]
exfor = "31668002"

[[plot.data]]
exfor = "10404006"

[[plot.data]]
exfor = "11751005"

[[plot.data]]
exfor = "23605003"
note = "10 mm plate"

[[plot.data]]
exfor = "23605002"
note = "3 mm plate"
extra = true

[[plot.data]]
exfor = "11751021"
extra = true

[[plot.data]]
exfor = "30591002"
note = "powder"

[[plot.data]]
exfor = "30591004"
note = "powder"
extra = true

[[plot.data]]
exfor = "30591003"
note = "powder"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The selected values of Arblaster 2017 are an evaluation of \
calorimetry, with the electronic part (gamma = 7.81 mJ/(K^2 mol) of the \
normal state, subtracted in the plot, 7.79 to 7.85 in the measurements \
listed there). Niobium is superconducting below 9.29 K. Nb_sg229.ncmat \
equals the total Cp within 0.3% from 50 to 120 K, so it is 4.6 to 7.8% \
higher than Cp - gamma T from 40 to 298 K: the curve is a few % too soft, or \
the electronic part is smaller than gamma T over 40 K, as the electron-phonon \
enhancement of gamma fades on heating. The force constants fitted by Powell \
et al. 1977 to the phonons measured at 296 K (on request) give the same heat \
capacity within 0.5% from 30 to 298 K, so the measured phonons do not support \
a stiffer curve at room temperature. The table ends at 298.15 K."
xmin = 10
xmax = 300

[[plot.data]]
literature = "arblaster2017_nb"
gamma = [7.79e-3, 7.85e-3]
gamma_reference = "10.1007/s11669-017-0557-4"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. The \
selected entropies of Arblaster 2017 imply phonon energies 1.4 to 5.1% lower \
than those of Nb_sg229.ncmat from 40 to 298 K without subtracting the \
electronic part, and 3.0% (100 K) to 7.7% (298 K) higher with gamma T \
subtracted."
xmin = 20
xmax = 300

[[plot.data]]
literature = "arblaster2017_nb_entropy"
gamma = [7.79e-3, 7.85e-3]
gamma_reference = "10.1007/s11669-017-0557-4"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.49(2) Aa^2 of Butt et al. 1988 at 293 K is 6.5% below that \
of Nb_sg229.ncmat (0.524 Aa^2), 1.7 times its error. The model of Sears and \
Shelley 1991, fitted to the phonon spectrum of Sharp 1969, is 14% lower at \
293 K (0.451 Aa^2). Phonons 3.6% stiffer, which match Butt et al., would \
raise the Bragg cross section by 3.0% at 1 Aa wavelength (5.9% at 0.6 Aa). \
The force constants fitted by Powell et al. 1977 to the phonons measured at \
296 K (on request) give B = 0.516 Aa^2, 5% above Butt et al."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_nb"
element = "Nb"

[[plot.data]]
literature = "sears1991_nb"
element = "Nb"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-P-H", "Gamma-N", "N-P-N", "H-N"]
comment = "Phonon frequencies of niobium measured at 296 K by inelastic \
neutron scattering (Table 1 of Powell et al. 1977), against the branches of \
the seventh neighbour force constant model they fitted to them. The 220 \
frequencies are within RMS_ALL% (rms) of the model, at most 4.5% (rms) in a \
branch (G4 and G1 from H to N, where the model misses the anomalies). The \
phonon spectrum of the model is that of the extra data file of these force \
constants, nearly that of Nb_sg229.ncmat (from an eighth neighbour fit to the \
same measurements). xi is the reduced wave vector in units of 2pi/a along \
[xi,0,0], [xi,xi,xi] and [xi,xi,0] from Gamma, from N (1/2,1/2,0) along \
[0,0,xi] and from H (0,0,1) along [xi,xi,0]."

[[plot.data]]
literature = "powell1977_nb"

[[plot.data]]
literature = "powell1977_nb_model"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Each measured branch is matched to the calculated branch of \
the same symmetry (polarisation block of the dynamical matrix) that is \
nearest to it in rms. Calculated branches with no measured one are \
unlabelled. On N-P-N the two branches polarised in the (1,-1,0) plane pass \
through each other at P, so D3 is the upper one before P and the lower one \
after it."
vdos_of_datafile = "Nb_sg229_bvk_powell1977.ncmat"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of niobium is shown: the \
spectra in the sources of Nb_sg229.ncmat are calculated from force constants \
fitted to the measured dispersion."
"""
def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' : publication,
             'year' : year, 'doi' : doi }

def r4( v ):
    return [ float( f'{x:.4g}' ) for x in v ]

def export_thermo():
    # Heat capacity and entropy up to 298.15K: the selected values of
    # Arblaster where held, else NIST-JANAF.
    T, cp, S = thermo_ref()
    if thermo_table:
        r = ref( [ 'J.W.Arblaster' ], thermo_title, thermo_pub, thermo_year,
                 thermo_doi )
        what = ( f'of {name} from {T[0]:g} to 298.15 K, the selected values'
                 f' of {thermo_where} of the publication (with the electronic'
                 ' part), from an evaluation of calorimetry, so shown as'
                 ' calculated. Copied from the text layer of the PDF of the'
                 ' publisher.' )
    else:
        r = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                 f' Edition, table {janaf_table} ({name}, crystal)',
                 'Journal of Physical and Chemical Reference Data, Monograph'
                 ' 9 (1998)', 1998, '10.18434/T42S31' )
        what = ( f'of {name} from 100 to 298.15 K, from table {janaf_table}'
                 ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
                 ' calculated.' )
    for ident, q, k, v, w in (
            ( thermo_id, 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( f'{thermo_id}_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, r, f'{w} {what}', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_dw():
    # Debye-Waller factors: recommended by Butt et al. 1988, and the model
    # of Sears and Shelley 1991.
    b, db = butt()
    compare.export_literature(
        f'butt1988_{el.lower()}', ref(
            [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis', 'G.Heger' ],
            'Compilation of temperature factors of cubic elements',
            'Acta Crystallographica A44 (1988) 396-398', 1988,
            '10.1107/S0108767387011929' ),
        f'Debye-Waller factor of {name} at 293 K, the value recommended in'
        ' Table 1 of the publication, an average of the X-ray and neutron'
        ' diffraction measurements of its Table 2.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    s = table( 'sears1991_tables.csv' )[0]
    ts = np.array( [ 10, 20, 50, 77, 100, 150, 200, 293, 400, 600, 800,
                     1000 ], dtype = float )
    b293 = 8 * np.pi**2 * float( sears_msd( 293.0 ) )
    compare.export_literature(
        f'sears1991_{el.lower()}', ref(
            [ 'V.F.Sears', 'S.A.Shelley' ], 'Debye-Waller factor for'
            ' elemental crystals', 'Acta Crystallographica A47 (1991)'
            ' 441-446', 1991, '10.1107/S0108767391002970' ),
        f'Debye-Waller factor B of {name} from the model of the publication'
        ' (eqs. 14 and 15, with f_-1 + (pi^2/3) alpha y^2 below T = 0.2'
        f' T_m), with the coefficients of its Table 1 for {el} (nu_m'
        f' {s["nu_m_THz"]} THz, T_m {s["T_m_K"]} K, alpha {s["alpha"]},'
        f' f_-2 {s["f_m2"]}, f_-1 {s["f_m1"]}, f_2 {s["f_2"]}), fitted to'
        f' the phonon spectrum of {sears_dos}. Calculated from these'
        f' coefficients at the temperatures given (B = {b293:.3f} Aa^2 at'
        f' 293 K, {s["B293_model"]} in Table 2 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : ts, 'b_AA2' : r4(
            8 * np.pi**2 * sears_msd( ts ) ) } ], calculated = True )

def export_dispersion():
    # The phonon frequencies of Table 1 of Powell et al. 1977 and the
    # branches of their model, labelled by the matched branches of the table.
    reference = ref( [ 'B.M.Powell', 'P.Martel', 'A.D.B.Woods' ],
                     'Phonon properties of niobium, molybdenum, and their'
                     ' alloys', 'Canadian Journal of Physics 55 (1977)'
                     ' 1601-1612', 1977, '10.1139/p77-204' )
    meas = powell_table1()
    compare.export_literature(
        'powell1977_nb', reference, 'Phonon frequencies of niobium at 296 K,'
        ' measured by coherent inelastic neutron scattering on single'
        ' crystals (from Nakagawa and Woods 1963 and Powell et al. 1968),'
        ' Table 1 of the publication, with the errors of the frequencies'
        ' where printed (else the wave vector carries the error, not shown).'
        ' xi is the reduced wave vector in units of 2pi/a along [xi,0,0]'
        ' (Gamma-H), [xi,xi,xi] (Gamma-P-H), [xi,xi,0] (Gamma-N), from'
        ' (1/2,1/2,0) along [0,0,xi] (N-P-N) and from (0,0,1) along'
        ' [xi,xi,0] (H-N).', 'dispersion',
        [ { 'temperature_K' : 296.0, 'direction' : directions[d][0],
            'branch' : b, 'xi' : z.tolist(), 'frequency_THz' : nu.tolist(),
            'frequency_err_THz' : err.tolist() }
          for ( d, b ), ( z, nu, err ) in meas.items() ] )
    series = []
    for d, ( name, _, _, zmax, _ ) in directions.items():
        xi = np.round( np.arange( round( 100 * zmax ) + 1 ) / 100, 2 )
        lbl = { matched( d, z, nu ) : b
                for ( dd, b ), ( z, nu, _ ) in meas.items() if dd == d }
        for k, y in model_branches( d, xi ).items():
            series.append( { 'temperature_K' : 296.0, 'direction' : name,
                             **( { 'branch' : lbl[k] } if k in lbl else {} ),
                             'xi' : xi.tolist(),
                             'energy_meV' : r4( THZ * y ) } )
    compare.export_literature(
        'powell1977_nb_model', reference, 'Phonon branches of niobium'
        ' calculated from the seventh neighbour Born-von Karman model fitted'
        ' by Powell et al. to the dispersion measured at 296 K (force'
        ' constants of their Table 9), at steps of 0.01 in xi.',
        'dispersion', series, calculated = True )

def datalib( numbers ):
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    text = validation
    for k, v in sorted( numbers.items(), key = lambda x: -len( x[0] ) ):
        text = text.replace( k, v )
    compare.export_validation( fn, text )
    compare.export_datafile( produce.fn_bvk )
    export_thermo()
    export_dw()
    export_dispersion()

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    rms = plot_dispersion( plt )
    exfor_ratios()
    summary()
    datalib( { 'RMS_ALL' : f'{100 * rms["all"]:.1f}' } )

if __name__ == '__main__':
    main()
