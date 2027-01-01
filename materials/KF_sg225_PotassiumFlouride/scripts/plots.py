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

# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the data file, of shell model IV of Buhrer 1970 and of
# phonondb), msd against the temperature factor of Butt et al. 1993, heat
# capacity against the calorimetry of Westrum and Pitzer 1949 and
# NIST-JANAF, phonon branches against the frequencies measured by Buhrer
# 1970 and the optical frequencies at Gamma of Lowndes and Martin 1969, and
# total cross sections of the data file and the proposed one. Also the
# files for ncrystal-datalib, for the proposed file (VDOS of shell model
# IV) as the data file: validation plots, the measured data, and the
# branches of the shell model and of phonondb.

import functools
import json

import NCrystal as NC
import numpy as np
import shellmodel as sm
from produce import cell_phonondb, fn, fn_phonondb, phonondb_url
from scipy.optimize import linear_sum_assignment

from ncdataprep import compare, matutils, phonons, plots

janaf_table = 'F-017'
elements = ( 'K', 'F' )
INVCM = 0.12398419843320026 # meV per cm-1
THZ = 4.135667696 # meV per THz
# Defined calorie of Westrum and Pitzer: 4.1833 international joules, the
# unit later stated as 4.1840 J.
CAL = 4.1840
# Temperature ranges (K) of the mean Cv/Cp - 1 against Westrum and Pitzer.
ranges = ( ( 16, 25 ), ( 25, 50 ), ( 50, 100 ), ( 100, 200 ), ( 200, 323 ) )
DENSITY = 2.5242e3 # kg/m3, of the cell of the data file (a = 5.347 Aa)

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file, VDOS of shell model IV',
               matutils.subdir( 'output' ) / fn ),
             ( 'alternative, VDOS of phonondb',
               matutils.subdir( 'output' ) / fn_phonondb ) )

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[0][1] ),
             ( compare.proposed( 'shell model IV of Buhrer 1970' ),
               files()[1][1] ),
             ( compare.candidate( 'phonondb mp-463 (PBEsol, with LO-TO)' ),
               files()[2][1] ) )

def short( k ):
    return ( 'file', 'shell model IV', 'phonondb' )[k]

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def lowndes():
    # Lowndes and Martin 1969 at 2 and 290 K: {T: (TO, LO) in meV}, LO from
    # the Lyddane-Sachs-Teller relation w_LO = w_TO sqrt(e0/einf).
    out = {}
    for r in read_csv( 'lowndes1969_tables.csv' ):
        to = float( r['w0_invcm'] )
        lo = to * np.sqrt( float( r['e0'] ) / float( r['einf'] ) )
        out[float( r['T_K'] )] = ( to * INVCM, lo * INVCM, to, lo )
    return out

def butt():
    # T (K), Bbar (Aa^2) and Theta (K) of Butt et al. 1993. Their Bbar is
    # the Debye-model value of Theta (their eq. 3), not a measurement of its
    # own, so its printed uncertainty is not used.
    r = read_csv( 'butt1993_table1.csv' )[0]
    return float( r['T_K'] ), float( r['Bbar_AA2'] ), float( r['Theta_K'] )

def debye_bbar( th, t ):
    # Mass-weighted mean temperature factor (Aa^2) of KF of the Debye model
    # with Debye temperature th at t (eq. 3 of Butt et al. 1993, with the
    # mean mass of K and F).
    m = 1.66053906660e-27 * np.mean( [ NC.atomDB( el ).averageMassAMU()
                                       for el in elements ] )
    x = th / t
    y = np.linspace( 1e-9, x, 20001 )
    phi = np.trapezoid( y / np.expm1( y ), y ) / x
    return float( 6 * 6.62607015e-34**2 * t / ( m * 1.380649e-23 * th**2 )
                  * ( phi + x / 4 ) * 1e20 )

def westrum():
    # T (K) and Cp (J/(K mol atoms)) of Table I of Westrum and Pitzer 1949
    # (per mol of KF divided by 2), sorted by temperature (58.99 K is
    # printed before 58.50 K).
    r = sorted( read_csv( 'westrum1949_table1.csv' ),
                key = lambda x: float( x['T(K)'] ) )
    return ( np.array( [ float( x['T(K)'] ) for x in r ] ),
             CAL * np.array( [ float( x['Cp(cal/deg/mol)'] ) for x in r ] )
             / 2 )

def westrum_entropy():
    # S(298.16 K) of Table IX and its uncertainty, J/(K mol KF).
    r = next( x for x in read_csv( 'westrum1949_table9.csv' )
              if x['range(K)'].startswith( '16' ) )
    return CAL * float( r['total'] ), CAL * float( r['uncertainty'] )

def elastic():
    # c11, c12, c44 (Pa) of Table 1 of Buhrer 1970 (Marshall and Miller).
    r = { x['quantity'].split()[0] : float( x['value'] )
          for x in read_csv( 'buhrer1970_table1.csv' ) }
    return tuple( 1e10 * r[k] for k in ( 'c11', 'c12', 'c44' ) )

def sound_of( c11, c12, c44, rho = DENSITY ):
    # Sound velocities (km/s): L and T along [100], L, T [1-10] and T [001]
    # along [110].
    return np.sqrt( np.array( [ c11, c44, ( c11 + c12 + 2 * c44 ) / 2,
                                ( c11 - c12 ) / 2, c44 ] ) / rho ) / 1e3

def debye_limit( c11, c12, c44, rho = DENSITY ):
    # Debye temperature (K) of elastic constants (Pa), from the sound
    # velocities in 20000 directions, with the number density of atoms of
    # the data file.
    return compare.debye_from_sound( compare.christoffel(
        compare.elastic_cubic( c11, c12, c44 ), rho,
        compare.random_directions( 20000 ) ), 8 / ( 5.347e-10 )**3 )

def mass_weighted( msd ):
    # Mass-weighted mean of the msd of K and F (as Bbar of Butt et al.).
    m = { el : NC.atomDB( el ).averageMassAMU() for el in elements }
    return sum( m[el] * msd[el] for el in elements ) / sum( m.values() )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def entropy_scaled( f ):
    # The relative change x of all phonon energies of data file f for which
    # its harmonic entropy at 298.15 K equals S(298.16 K) of Westrum and
    # Pitzer (softening_file), and the mass-weighted mean temperature factor
    # (Aa^2) at 293 K of the curves scaled by 1 + x.
    s0, _ = westrum_entropy()
    x = float( compare.softening_file( f, [ 298.15 ], [ s0 / 2 ] )[0] )
    c = NC.NCMATComposer( str( f ) )
    info = NC.createInfo( str( f ) )
    for di in info.dyninfos:
        e0, e1 = di.vdosOrigEgrid()
        c.set_dyninfo_vdos( di.atomData.displayLabel(),
                            ( ( 1 + x ) * e0, ( 1 + x ) * e1 ),
                            di.vdosOrigDensity() )
    info = NC.directMultiCreate( c.create_ncmat(), 'temp=293K' ).info
    msd = { a.atomData.displayLabel() : a.msd for a in info.atominfos }
    return x, 8 * np.pi**2 * mass_weighted( msd )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                 ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    curves = [ ( 'data file, COD 9008652 (Wyckoff 1963, a=5.347)', m, '-' ),
               ( 'COD 1010978 (Broch et al. 1929, a=5.3437)',
                 cif( 'cod_1010978.cif' ), ':' ),
               ( 'mp-463 (DFT, a=5.309)', cif( 'mp-463.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'KF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 45 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    # msd of K, F and their mass-weighted mean, against Bbar/(8 pi^2) of
    # Butt et al. 1993 at 293 K (the Debye-model value of their Theta).
    tb, bb, _ = butt()
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained', sharey = True )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    for k, ( ax, el ) in enumerate( zip( axs, ( *elements, 'mean' ),
                                         strict = True ) ):
        last = k == 2
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            y = [ mass_weighted( x ) if last else x[el] for x in m ]
            ax.plot( T, y, label = lbl if last else None, **st )
        ax.set_title( 'mass-weighted mean' if last else el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    s = 8 * np.pi**2
    axs[2].plot( [ tb ], [ bb / s ], 'o', ms = 3, color = 'k',
                 mfc = 'none', label = compare.measured(
                     'Bbar/(8 pi^2), Butt et al. 1993 (Debye value of their'
                     ' Theta 316 K)' ) )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    dev = compare.plot_thermo( vdos_files(), T, cp / 2, S / 2, 'NIST-JANAF',
                               1131, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {100 * c:+.1f}% {100 * s:+.1f}%' for t, c,
                          s in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

# Directions of the dispersion plots: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def track( f, v ):
    # Branches through crossings: at each step the order of the modes with
    # the largest overlap of the eigenvectors with those of the step before.
    f, v = np.array( f ), np.array( v )
    for i in range( 1, len( f ) ):
        ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
        _, col = linear_sum_assignment( -ov )
        v[i], f[i] = v[i][:,col], f[i][col]
    return f

@functools.cache
def phonondb( nac = True ):
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-463_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def modes( nac, hs ):
    # Frequencies (n,6, THz) and eigenvectors of phonondb (at its relaxed
    # cell) at wave vectors hs (n,3, units of 2 pi/a).
    ph = phonondb( nac )
    ph.run_qpoints( hs @ ph.primitive.cell.T / ( 2 * ph.primitive.cell[0][1] ),
                    with_eigenvectors = True )
    return ph.qpoints.frequencies, ph.qpoints.eigenvectors

def gamma_modes():
    # TO and LO energies (meV) at Gamma of phonondb with and without the
    # non-analytic term.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    g, g0 = ph['gamma_THz'][1], ph['without_nac']['gamma_THz'][1]
    return { 'nac' : ( THZ * g[3], THZ * g[5] ),
             'nonac' : ( THZ * g0[3], THZ * g0[5] ) }

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 77 K, and their ratio.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        xs = []
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ),
                                   strict = True ):
            m = NC.load( f'{f};temp={t}' )
            xs.append( compare.total_xs( m, wl ) )
            axs[0].plot( wl, xs[-1], ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0 ] ) for _, f in files()[:2] ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               f' section at 1 and 2 Aa: {el[1][0] / el[0][0] - 1:+.4f},'
               f' {el[1][1] / el[0][1] - 1:+.4f}' )
        axs[1].plot( wl, xs[1] / xs[0] - 1, color = f'C{i}', lw = 1,
                     label = t )
        sel = wl < 6.0
        sc = [ NC.load( f'{f};temp={t}' ).scatter.xsect( wl = wl )
               for _, f in files()[:2] ]
        r = sc[1] / sc[0] - 1
        print( f'{t}: proposed/data file - 1 of the scattering cross section'
               f' (no absorption): {np.min( r[sel] ):+.4f} to'
               f' {np.max( r[sel] ):+.4f} below 6 Aa, {r[-1]:+.4f} at'
               f' {wl[-1]:g} Aa' )
        print( f'{t}: proposed/data file - 1 of the total cross section:'
               f' {np.min( xs[1][sel] / xs[0][sel] - 1 ):+.4f} to'
               f' {np.max( xs[1][sel] / xs[0][sel] - 1 ):+.4f} below 6 Aa,'
               f' {xs[1][-1] / xs[0][-1] - 1:+.4f} at {wl[-1]:g} Aa' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def westrum_numbers():
    # Against Westrum and Pitzer, per data file of files(): Cv/Cp-1 at their
    # points and its mean over each of ranges, S(298.15 K) / S(298.16 K) of
    # their Table IX - 1, S/S-1 against the entropy of their rows at 25, 50
    # and 100 K (T^3 law below 16 K), and the Debye temperature at 0 K (as
    # NCrystal extends the curves, E^2 below their grid, from Cv/T^3 at 1 K).
    T, cp = westrum()
    s0, _ = westrum_entropy()
    sm_ = compare.entropy_of_cp( T, cp )
    masks = compare.in_ranges( T, ranges, closed = True )
    out = []
    for _, f in files():
        d = compare.cv_file( f, T ) / cp - 1
        out.append( {
            'rows' : d, 'ranges' : [ float( d[k].mean() ) for k in masks ],
            's298' : float( 2 * compare.entropy_file( f, [ 298.15 ] )[0]
                            / s0 - 1 ),
            's' : { t : float( compare.entropy_file( f, [ t ] )[0]
                               / sm_( t ) - 1 ) for t in ( 25, 50, 100 ) },
            'theta0' : float( compare.debye_from_t3(
                compare.cv_file( f, [ 1.0 ] )[0] ) ) } )
    return out

def plot_westrum( plt ):
    # Cv of the candidates against the Cp of Westrum and Pitzer, Cv/Cp-1 at
    # their points, and the Debye temperatures of both (with that of the
    # elastic constants of Buhrer's Table 1 at the lowest temperature).
    T, cp = westrum()
    Tc = np.linspace( 2, 330, 165 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    vf = vdos_files()
    for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Westrum and Pitzer 1949' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    axs[2].plot( [ 2 ], [ debye_limit( *elastic() ) ], 'ks', ms = 4,
                 mfc = 'none', clip_on = False, label = compare.measured(
                     'elastic constants at room temperature (Buhrer 1970,'
                     ' Table 1)' ) )
    axs[0].set_ylabel( 'Cv or Cp [J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_ylim( -6, 20 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_ylim( 260, 345 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 330 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity_lowtemp.svg' )

def sound( fmodes, a, k = 0.002 ):
    # Sound velocities (km/s) as in sound_of, from the acoustic modes of a
    # calculation fmodes(hs) (hs in units of 2 pi/a, a in Aa) at a reduced
    # wave vector k, each picked by its polarisation.
    out = []
    for dn, pn in ( ( ( 1, 0, 0 ), ( 1, 0, 0 ) ), ( ( 1, 0, 0 ), ( 0, 1, 0 ) ),
                    ( ( 1, 1, 0 ), ( 1, 1, 0 ) ), ( ( 1, 1, 0 ), ( 1, -1, 0 ) ),
                    ( ( 1, 1, 0 ), ( 0, 0, 1 ) ) ):
        d = np.array( dn, float ) / np.linalg.norm( dn )
        pol = np.array( pn, float ) / np.linalg.norm( pn )
        f, v = fmodes( k * d[None,:] )
        w = [ abs( pol @ ( v[0][0:3,j] + v[0][3:6,j] ) )**2
              for j in range( 3 ) ]
        j = int( np.argmax( w ) )
        out.append( f[0][j] * 1e12 * a * 1e-10 / k / 1e3 )
    return np.array( out )

def calcs():
    # The calculations with force constants: key, label, modes, lattice
    # parameter (Aa) for the sound velocities.
    p = sm.model()
    return ( ( 'shell', 'shell model IV of Buhrer 1970', sm.model_modes( p ),
               p['a'] ),
             ( 'phonondb', 'phonondb mp-463 with LO-TO',
               lambda hs: modes( True, hs ), cell_phonondb() ),
             ( 'nonac', 'phonondb without LO-TO (as NCrystal 4.4.6)',
               lambda hs: modes( False, hs ), cell_phonondb() ) )

def bands():
    # Branches (THz) of each calculation along the directions, at xi in steps
    # of 0.01, followed through crossings. At xi=0 the limit along the
    # direction (LO split from TO where there is the non-analytic term).
    out = {}
    for key, _, fm, _ in calcs():
        out[key] = {}
        for name, ( h, xmax ) in directions.items():
            xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
            hs = np.outer( np.maximum( xi, 1e-4 ), h )
            x = track( *fm( hs ) )
            order = np.argsort( x[1] )
            out[key][name] = {
                'xi' : xi.tolist(), 'branches' : x.T[order],
                'max_second_difference' : float( np.abs( np.diff(
                    x, 2, axis = 0 ) ).max() ) }
    return out

def deviations():
    # Relative differences of each calculation to the frequencies of Table
    # 2 of Buhrer: {key: array}, and the points.
    pts = sm.buhrer()
    meas = np.array( [ p['frequency'] for p in pts ] )
    return pts, { k : sm.at_points( fm, pts ) / meas - 1
                  for k, _, fm, _ in calcs() }

def stats( d ):
    return ( f'{100 * d.mean():+.1f}% on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%)' )

def dispersion_numbers():
    pts, dev = deviations()
    out = {}
    for k, lbl, _, _ in calcs():
        d = dev[k]
        out[k] = { 'all' : d }
        txt = f'{lbl}: against Buhrer ({len( d )} modes) {stats( d )}'
        for b in sm.BRANCHES:
            sel = np.array( [ p['branch'] == b for p in pts ] )
            out[k][b] = d[sel]
            txt += f'; {b} ({sel.sum()}) {stats( d[sel] )}'
        print( txt )
    return out

def plot_dispersion( plt, b ):
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1, 0.87 ] )
    lw = lowndes()
    pts = sm.buhrer()
    dn = { 'Gamma-X' : '[00z]', 'Gamma-K-X' : '[zz0]', 'Gamma-L' : '[zzz]' }
    st = { 'nonac' : { 'color' : '0.55', 'lw' : 2.0 },
           'shell' : { 'color' : 'C3', 'lw' : 1.2 },
           'phonondb' : { 'color' : 'C0', 'lw' : 0.8, 'ls' : '--' } }
    lbl = { 'nonac' : compare.old( 'phonondb without LO-TO (as NCrystal'
                                   ' 4.4.6)' ),
            'shell' : compare.proposed( 'shell model IV of Buhrer 1970' ),
            'phonondb' : compare.candidate( 'phonondb mp-463 with LO-TO' ) }
    for ax, name in zip( axs, directions, strict = True ):
        for k in ( 'nonac', 'phonondb', 'shell' ):
            d = b[k][name]
            for i, br in enumerate( d['branches'] ):
                ax.plot( d['xi'], THZ * np.asarray( br ),
                         label = lbl[k] if i == 0 and name == 'Gamma-X'
                         else None, **st[k] )
        p = [ x for x in pts if x['direction'] == dn[name] ]
        ax.errorbar( [ x['zeta'] for x in p ],
                     [ THZ * x['frequency'] for x in p ],
                     yerr = [ THZ * x['err'] for x in p ], fmt = 'o', ms = 3,
                     color = 'k', mfc = 'none', capsize = 1.5, lw = 0.8,
                     clip_on = False, label = compare.measured(
                         'Buhrer 1970, room temperature' )
                     if name == 'Gamma-X' else None )
        ax.set_title( name, loc = 'left' )
        ax.set_xlim( 0, directions[name][1] )
        ax.set_xlabel( 'xi' )
    for t, mk in ( ( 290.0, 's' ), ( 2.0, 'D' ) ):
        to, lo = lw[t][:2]
        axs[0].plot( [ 0, 0 ], [ to, lo ], mk, color = 'k', ms = 4,
                     clip_on = False, mfc = 'k' if t > 100 else 'none',
                     label = compare.measured(
                         f'Lowndes and Martin 1969, {t:g} K (LO from LST)' ) )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 45 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def summary():
    tb, bb, th = butt()
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = msd_at( f, 293 )
        bm = 8 * np.pi**2 * mass_weighted( msd )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293K'
               f' [Aa^2]: ' + ', '.join( f'{k} {v:.5f}'
                                         for k, v in msd.items() )
               + f', Bbar {bm:.3f} Aa^2 ({100 * ( bm / bb - 1 ):+.1f}%'
               ' against Butt et al.)' )
        x, bs = entropy_scaled( f )
        print( f'  energies scaled by {100 * x:+.2f}% to match S(298.16 K)'
               f' of Westrum and Pitzer: Bbar {bs:.3f} Aa^2'
               f' ({100 * ( bs / bm - 1 ):+.1f}%)' )
        for el in elements:
            E, g = compare.full_vdos( f, el )
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV' )
    c = ph['msd_meshes']
    msd = { el : c[f'{el}_extrapolated'] for el in elements }
    bm = 8 * np.pi**2 * mass_weighted( msd )
    print( 'phonopy (extrapolated): ' + ', '.join(
        f'{el} {msd[el]:.5f}' for el in elements ) + f', Bbar {bm:.3f}' )
    for k, ( to, lo ) in gamma_modes().items():
        print( f'phonondb {k}: TO {to:.2f} meV, LO {lo:.2f} meV' )
    s = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['frequencies_THz']['model']
    print( f'shell model IV: TO {THZ * s["Gamma"][3]:.2f} meV, LO'
           f' {THZ * s["Gamma (LO)"][5]:.2f} meV' )
    for t, ( to, lo, tc, lc ) in lowndes().items():
        print( f'Lowndes and Martin {t:g} K: TO {tc:g} cm-1 = {to:.2f} meV,'
               f' LO (LST) {lc:.1f} cm-1 = {lo:.2f} meV' )
    print( f'Butt et al.: Bbar {bb:.2f} Aa^2, Theta {th:g} K, Debye value'
           f' of Theta at {tb:g} K: {debye_bbar( th, tb ):.3f} Aa^2' )
    s0, e0 = westrum_entropy()
    print( f'Westrum and Pitzer: S(298.16 K) {s0:.2f}({100 * e0:.0f}) J/(K'
           ' mol KF)' )
    T, cp = westrum()
    sel = T > 25
    for k, ( _, f ) in enumerate( files() ):
        d = compare.cv_file( f, T[sel] ) / cp[sel] - 1
        i = int( np.argmax( d ) )
        print( f'{short( k )}: largest Cv/Cp-1 above 25 K'
               f' {100 * d[i]:+.1f}% at {T[sel][i]:g} K' )
    for k, w in enumerate( westrum_numbers() ):
        print( f'{short( k )}: Cv/Cp-1 by range ' + ', '.join(
            f'{lo}-{hi} K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                ranges, w['ranges'], strict = True ) )
               + f'; S(298.15)/S-1 {100 * w["s298"]:+.2f}%'
               + f' ({w["s298"] * s0 / e0:+.1f} sigma); S/S-1 at '
               + ', '.join( f'{t} K {100 * x:+.1f}%'
                            for t, x in w['s'].items() )
               + f'; theta0 {w["theta0"]:.1f} K' )
    c = elastic()
    print( f'elastic constants of Buhrer Table 1 [GPa]: {[x / 1e9 for x in c]},'
           f' Debye temperature {debye_limit( *c ):.1f} K, sound velocities'
           f' [km/s] {np.round( sound_of( *c ), 3 ).tolist()}' )
    for _, lbl, fm, a in calcs():
        v = sound( fm, a )
        print( f'{lbl}: sound velocities [km/s]'
               f' {np.round( v, 3 ).tolist()},'
               f' {signed( v / sound_of( *c ) - 1 )}' )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file, positive where the measured entropy is lower),
    # per data file, at the temperatures of NIST-JANAF from 100 to 1100K
    # (per mol of atoms), and the entropies per mol of KF.
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    return list( T ), S, [
        ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
          compare.softening_file( f, T, S / 2 ),
          2 * compare.entropy_file( f, T ) ) for _, f in files() ]

# The curves of the file of NCrystal 4.4.6, named by their source in the
# texts of the validation page (which describe the proposed file as
# published).
OCLIMAX = ( 'the VDOS calculated with OCLIMAX from the phonondb input files'
            ' of 2018 (by K. Ramic, without the LO-TO splitting)' )
PDB = 'the VDOS of phonondb mp-463 (PBEsol, with the LO-TO splitting)'

def by_range( x ):
    return ', '.join( f'{round( 100 * v, 1 ) + 0.0:+.1f}%' for v in x )

def validation( b, disp ):
    # The validation page, for the proposed file (VDOS of shell model IV) as
    # the data file. In files(), [0] has the curves of NCrystal 4.4.6 (named
    # by their source), [1] is the proposed file, [2] the alternative.
    T, _, ( ( _, _, sf ), ( _, sps, sp ), ( _, _, sd ) ) = \
        thermo_numbers()
    w = westrum_numbers()
    s0, e0 = westrum_entropy()
    at = { t : T.index( t ) for t in ( 100, 298.15, 1000 ) }
    ks = ( at[100], at[298.15], at[1000] )
    _, bb, th = butt()
    bm = [ 8 * np.pi**2 * mass_weighted( msd_at( f, 293 ) )
           for _, f in files() ]
    es = [ entropy_scaled( f ) for _, f in files() ]
    Tw, cpw = westrum()
    sel = Tw > 25
    dw = compare.cv_file( files()[1][1], Tw[sel] ) / cpw[sel] - 1
    iw = int( np.argmax( dw ) )
    lw = lowndes()
    to290, lo290 = lw[290.0][:2]
    sh = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                     .read_text() )
    sto = THZ * sh['frequencies_THz']['model']['Gamma'][3]
    slo = THZ * sh['frequencies_THz']['model']['Gamma (LO)'][5]
    gm = gamma_modes()
    rng = ', '.join( f'{lo} to {hi}' for lo, hi in ranges )
    ds = disp['shell']['all']
    dp = disp['phonondb']['all']
    def rms( d ):
        return f'{100 * np.sqrt( np.mean( d**2 ) ):.1f}%'
    pdb_reason = (
        f'{PDB.capitalize()}. Over the {len( dp )} phonon frequencies'
        f' measured by Buhrer 1970 at room temperature it is'
        f' {100 * dp.mean():+.1f}% off on average (rms {rms( dp )}, shell'
        f' model IV {100 * ds.mean():+.1f}%, rms {rms( ds )}). Its harmonic'
        f' Cv is {by_range( w[2]["ranges"] )} from the Cp of Westrum and'
        f' Pitzer 1949 on average over {rng} K ({fn}:'
        f' {by_range( w[1]["ranges"] )}), so it is soft at low energies. Its'
        f' mass-weighted mean temperature factor at 293 K is {bm[2]:.3f}'
        f' Aa^2 ({fn}: {bm[1]:.3f}). Its harmonic entropy at 298.15 K is'
        f' {sd[at[298.15]]:.2f} J/(K mol KF) ({fn}: {sp[at[298.15]]:.2f}),'
        f' against {s0:.2f}({100 * e0:.0f}) measured (Westrum and Pitzer'
        f' 1949): its phonon energies must change by {100 * es[2][0]:+.1f}%'
        f' to match it ({fn}: {100 * es[1][0]:+.1f}%), giving a temperature'
        f' factor of {es[2][1]:.3f} Aa^2 ({fn}: {es[1][1]:.3f}). So near room'
        ' temperature it does better, at low temperatures worse.' )
    cp_comment = (
        'Adiabatic calorimetry of Westrum and Pitzer 1949 (Table I, 16 to'
        ' 323 K, accuracy 0.2%, several per cent at the lowest temperatures),'
        ' and NIST-JANAF table F-017 (based on them, at 100, 200, 298.15 and'
        f' 300 K). The harmonic Cv of {fn} is {by_range( w[1]["ranges"] )}'
        f' from Cp on average over {rng} K (at most'
        f' {100 * dw[iw]:+.1f}% above 25 K, at {Tw[sel][iw]:.0f} K), that of'
        f' {PDB}'
        f' {by_range( w[2]["ranges"] )}, that of {OCLIMAX}'
        f' {by_range( w[0]["ranges"] )}. A harmonic Cv can not exceed Cp:'
        ' all curves are somewhat soft at low energies, those of the shell'
        ' model least (it was fitted to frequencies measured at room'
        ' temperature, which are lower than at low temperatures). Their'
        ' Debye temperatures at 0 K are'
        f' {w[1]["theta0"]:.0f}, {w[2]["theta0"]:.0f} and'
        f' {w[0]["theta0"]:.0f} K, against'
        f' {debye_limit( *elastic() ):.0f} K from the elastic constants at'
        ' room temperature (Marshall and Miller 1967, as given by Buhrer'
        ' 1970). Above about 120 K Cp exceeds the harmonic Cv of all of them'
        ' by thermal expansion and anharmonicity, so the plot ends at 300'
        ' K.' )
    s_comment = (
        'NIST-JANAF table F-017 (melting point 1131 K), from the calorimetry'
        ' of Westrum and Pitzer 1949 up to 323 K, who give S(298.16 K) ='
        f' {s0:.2f}({100 * e0:.0f}) J/(K mol KF). The harmonic entropy of'
        f' {fn} at 298.15 K is {sp[at[298.15]]:.2f} J/(K mol KF)'
        f' ({100 * w[1]["s298"]:+.1f}%), that of {PDB}'
        f' {sd[at[298.15]]:.2f} ({100 * w[2]["s298"]:+.1f}%) and that of'
        f' {OCLIMAX} {sf[at[298.15]]:.2f} ({100 * w[0]["s298"]:+.1f}%).'
        f' To match it, the phonon energies of {fn} must change by'
        f' {100 * es[1][0]:+.1f}%, those of {PDB} by {100 * es[2][0]:+.1f}%.'
        ' The NIST-JANAF entropy implies phonon energies which differ from'
        f' those of {fn} by {signed( sps[k] for k in ks )} at 100, 298.15 and'
        ' 1000 K, positive where the measured entropy is lower. Thermal'
        ' expansion and anharmonic softening raise the measured entropy'
        ' above a harmonic one towards high temperatures. The'
        ' mass-weighted mean temperature factor of KF at 293 K (a mean over'
        ' K and F, which a plot of mean squared displacements per element'
        ' can not show) is'
        f' {bm[1]:.3f} Aa^2 from the curves of {fn}, {bm[2]:.3f} Aa^2 from'
        f' {PDB} and {bm[0]:.3f} Aa^2 from the OCLIMAX curves. With their'
        ' phonon energies scaled to match the entropy at 298.15 K of'
        f' Westrum and Pitzer, {fn} gives {es[1][1]:.3f} Aa^2 and {PDB}'
        f' {es[2][1]:.3f} Aa^2. The B = {bb:.2f} Aa^2 of Butt et al. 1993 is,'
        ' within 1%, the Debye-model value of their Debye temperature of'
        f' {th:g} K ({debye_bbar( th, 293 ):.2f} Aa^2),'
        ' taken from Beg et al. 1981 and from Buhrer 1970, whose only Debye'
        ' temperatures are those of shell model IV. So it is not an'
        ' independent check of these curves.' )
    msd2 = max( d['max_second_difference'] for k in ( 'shell', 'phonondb' )
                for d in b[k].values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    br = ', '.join( f'{x} {100 * disp["shell"][x].mean():+.1f}%'
                    for x in sm.BRANCHES )
    brp = ', '.join( f'{x} {100 * disp["phonondb"][x].mean():+.1f}%'
                     for x in sm.BRANCHES )
    disp_comment = (
        'Phonon frequencies of KF measured at room temperature by inelastic'
        ' neutron scattering (Buhrer 1970, Table 2, branches named by their'
        ' polarisation, the transverse ones along [zz0] polarised along'
        ' [001]), and the optical frequencies at Gamma of Lowndes and Martin'
        ' 1969 at 290 K (2 K on request): TO from far infrared transmission,'
        ' LO from the Lyddane-Sachs-Teller relation. Against the branches of'
        f' shell model IV of Buhrer 1970, from which the VDOS of {fn} was'
        f' calculated: over the {len( ds )} measured modes'
        f' {100 * ds.mean():+.1f}% on average (rms {rms( ds )}), by branch'
        f' {br}. Those of phonondb mp-463 (PBEsol, with the LO-TO splitting,'
        ' at its relaxed cell, on request):'
        f' {100 * dp.mean():+.1f}% (rms {rms( dp )}), by branch {brp}. At'
        f' Gamma the shell model gives TO {sto:.2f} and LO {slo:.2f} meV,'
        f' phonondb {gm["nac"][0]:.2f} and {gm["nac"][1]:.2f} meV, against'
        f' {to290:.2f} and {lo290:.2f} meV (Lowndes and Martin, 290 K).' )
    return f'''\
# Validation of {fn} against the heat capacity and entropy of
# Westrum and Pitzer and NIST-JANAF and the phonon frequencies of Buhrer.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb mp-463"
reason = {q( pdb_reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 300

[[plot.data]]
literature = "westrum1949_kf"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_f017_kf"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1100

[[plot.data]]
literature = "janaf_f017_kf_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "buhrer1970_kf"

[[plot.data]]
literature = "lowndes1969_kf"
extra_temperatures = [2]

[[plot.data]]
literature = "ncrystal_dataprep_shellmodel_kf"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp463_kf"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of KF was found. The'
                     ' measured phonon frequencies are in the plot of the'
                     ' phonon dispersion.' )}
'''

def own_ref():
    return { 'authors' : [ 'NCrystal developers' ],
             'title' : f'Phonons of shell model IV of Buhrer 1970, for {fn}',
             'publication' : 'ncrystal-dataprep'
             ' (materials/KF_sg225_PotassiumFlouride)', 'year' : 2026,
             'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
             'materials/KF_sg225_PotassiumFlouride/README.md#own-calculation' }

def datalib( b, disp ):
    compare.export_validation( fn, validation( b, disp ) )
    compare.export_datafile( fn_phonondb )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table F-017 (potassium fluoride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    origin = ( ' of crystalline KF per mol of KF, from 100 to'
               f' {T[-1]:g} K, from table F-017 of NIST-JANAF (melting point'
               ' 1131 K), based up to 323 K on the adiabatic calorimetry of'
               ' Westrum and Pitzer, J. Am. Chem. Soc. 71 (1949) 1940. An'
               ' evaluation of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_f017_kf', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f017_kf_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    tw, cw = westrum()
    compare.export_literature(
        'westrum1949_kf', ref(
            [ 'E.F.Westrum Jr.', 'K.S.Pitzer' ], 'Thermodynamics of the'
            ' system KHF2-KF-HF, including heat capacities and entropies of'
            ' KHF2 and KF. The nature of the hydrogen bond in KHF2', 'Journal'
            ' of the American Chemical Society 71 (1949) 1940-1949', 1949,
            '10.1021/ja01174a012' ),
        'Heat capacity Cp of KF per mol of KF from 16 to 323 K, measured by'
        ' adiabatic calorimetry on 62.553 g of KF made by decomposing KHF2'
        ' in vacuum (Table I of the publication, sorted by temperature,'
        ' converted from defined calories of 4.1833 international joules,'
        ' 4.1840 J). Accuracy 0.2%, several per cent at the lowest'
        ' temperatures and about 1% above room temperature (p. 1941).',
        'heat_capacity', [ { 'temperatures_K' : tw.tolist(),
                             'cp_J_per_K_mol' : [ round( float( x ), 5 )
                                                  for x in 2 * cw ] } ] )
    series = []
    for r in read_csv( 'lowndes1969_tables.csv' ):
        t, to = float( r['T_K'] ), float( r['w0_invcm'] )
        lo = to * np.sqrt( float( r['e0'] ) / float( r['einf'] ) )
        for br, w in ( ( 'TO', to ), ( 'LO', lo ) ):
            series.append( { 'temperature_K' : t, 'direction' : 'Gamma',
                             'branch' : br, 'method' : 'IR', 'xi' : [ 0 ],
                             'wavenumber_invcm' : [ round( w, 1 ) ],
                             'wavenumber_err_invcm' : [
                                 round( 0.005 * w, 1 ) ] } )
    compare.export_literature(
        'lowndes1969_kf', ref( [ 'R.P.Lowndes', 'D.H.Martin' ],
                               'Dielectric dispersion and the structures of'
                               ' ionic lattices', 'Proceedings of the Royal'
                               ' Society of London A 308 (1969) 473-496',
                               1969, '10.1098/rspa.1969.0021' ),
        'Optical frequencies of KF at Gamma at 2 and 290 K. TO: the'
        ' frequency of the minimum of the far infrared transmission of thin'
        ' evaporated films (Table 3, uncertainty about 0.5%). LO: from the'
        ' Lyddane-Sachs-Teller relation, w_LO = w_TO sqrt(e0/einf), with the'
        ' static dielectric constant e0 measured at audio and radio'
        ' frequencies (Table 2) and the high-frequency one einf from'
        ' refractive indices (Table 6, at 2 K derived from that at 290 K),'
        ' given with the 0.5% of the TO frequency as uncertainty.',
        'dispersion', series )
    names = { '[00z]' : 'Gamma-X', '[zz0]' : 'Gamma-K-X',
              '[zzz]' : 'Gamma-L' }
    series = []
    for p in sm.buhrer():
        dn = 'Gamma' if p['zeta'] == 0 else names[p['direction']]
        s = next( ( s for s in series if s['direction'] == dn
                    and s['branch'] == p['branch'] ), None )
        if s is None:
            s = { 'temperature_K' : 293.0, 'direction' : dn,
                  'branch' : p['branch'], 'xi' : [], 'frequency_THz' : [],
                  'frequency_err_THz' : [] }
            series.append( s )
        s['xi'].append( p['zeta'] )
        s['frequency_THz'].append( round( p['frequency'], 4 ) )
        s['frequency_err_THz'].append( round( p['err'], 4 ) )
    compare.export_literature(
        'buhrer1970_kf', ref( [ 'W.Buhrer' ], 'Lattice dynamics of potassium'
                              ' fluoride', 'physica status solidi 41 (1970)'
                              ' 789-795', 1970, '10.1002/pssb.19700410235' ),
        'Phonon frequencies of a single crystal of KF at room temperature'
        ' (taken as 293 K) measured by coherent inelastic neutron scattering'
        ' (triple axis spectrometer, constant Q, phonon creation, Diorit'
        ' reactor, Wurenlingen), with their errors (about 2%), Table 2 of the'
        ' publication, converted from 10^12 rad/s to THz. xi = a q/2pi along'
        ' [00z] (Gamma-X), [zz0] (Gamma-K-X) and [zzz] (Gamma-L), branches'
        ' named by their polarisation as published (along [zz0] the'
        ' transverse modes polarised along [001], in the (110) scattering'
        ' plane, so the TA branch there ends at the LA mode of X and the LA'
        ' branch at the TA mode of X).', 'dispersion', series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction (LO'
              ' split from TO).' )
    def bands_series( x ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in x.items() for br in d['branches'] ]
    tref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    compare.export_literature(
        'togo_phonondb_mp463_kf', tref,
        'Phonon branches of KF calculated with phonopy from the force'
        f' constants of phonondb (A. Togo, PBEsol), entry mp-463,'
        f' {phonondb_url}, at its relaxed cell (a = {cell_phonondb():.4f}'
        ' Aa), with the non-analytic term from its Born charges and'
        ' dielectric constant, the same calculation as the phonon spectra of'
        f' {fn_phonondb}' + along, 'dispersion', bands_series( b['phonondb'] ),
        terms = 'CC-BY-4.0', stated_at = phonondb_url, calculated = True )
    p = sm.model()
    compare.export_literature(
        'ncrystal_dataprep_shellmodel_kf', own_ref(),
        'Phonon branches of KF from shell model IV of W. Buhrer, physica'
        ' status solidi 41 (1970) 789 (Table 3: both ions polarisable, short'
        ' range forces between first and second neighbours, fitted to the'
        ' phonon frequencies measured at room temperature), in the form of'
        ' Cowley et al., Physical Review 131 (1963) 1030, at a ='
        f' {p["a"]} Aa, the model behind the VDOS of {fn}' + along
        + ' How it was done: the section Own calculation of the reference.',
        'dispersion', bands_series( b['shell'] ), calculated = True,
        terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_westrum( plt )
    plot_xs( plt )
    b = bands()
    plot_dispersion( plt, b )
    disp = dispersion_numbers()
    datalib( b, disp )
    summary()

if __name__ == '__main__':
    main()
