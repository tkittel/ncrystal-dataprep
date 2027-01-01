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
# dispersion measured by Bosak et al. 2008 with a Born-von Karman model
# fitted to it. Printed: the numbers of the README (also the total cross
# sections against EXFOR). Also the files for ncrystal-datalib: validation
# plots and data from publications.

import csv

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, compare, matutils, plots

fn = 'V_sg229.ncmat'
el = 'V'
a = 3.024
vdos_label = 'Munoz et al. 2011 (digitised)'
cifs = [
    ( 'COD 9008557 (Wyckoff 1963, a=3.0240)',
      'cod_9008557.cif' ),
    ( 'COD 9012770 (James and Straumanis 1960, a=3.0241)',
      'cod_9012770.cif' ),
    ( 'mp-146 (DFT, a=2.9824)',
      'mp-146.cif' ) ]
janaf_table = 'V-002'
thermo_table = 'arblaster2017_table17.csv'
thermo_src = 'Arblaster 2017'
gamma = 0.00967
print_temps = ( 10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250,
                298.15 )
exfor = [
           '40294002', '11663002', '11653002', '20369004', '12840002',
           '11652002', '11634003', '21278002', '20965003', '22241012' ]
name = 'vanadium'
sears_dos = ( 'Page, '
              'Proceedings of the Physical Society 91 (1967) 76' )
thermo_id = 'arblaster2017_v'
thermo_title = 'Thermodynamic Properties of Vanadium'
thermo_pub = 'Journal of Phase Equilibria and Diffusion 38 (2017) 51-64'
thermo_year = 2017
thermo_doi = '10.1007/s11669-016-0514-7'
thermo_where = 'Table 17'
disp_file = 'bosak2008_fig2a.csv'
disp_label = 'Bosak et al. 2008 (digitised)'
fit_label = 'Born-von Karman model fitted to Bosak et al. 2008'
# Force constants fitted (neighbour in units a/2, component), five shells.
fit_params = ( ( ( 1, 1, 1 ), 'xx' ), ( ( 1, 1, 1 ), 'xy' ),
               ( ( 2, 0, 0 ), 'xx' ), ( ( 2, 0, 0 ), 'yy' ),
               ( ( 2, 2, 0 ), 'xx' ), ( ( 2, 2, 0 ), 'zz' ),
               ( ( 2, 2, 0 ), 'xy' ), ( ( 3, 1, 1 ), 'xx' ),
               ( ( 3, 1, 1 ), 'yy' ), ( ( 3, 1, 1 ), 'yz' ),
               ( ( 3, 1, 1 ), 'xy' ), ( ( 2, 2, 2 ), 'xx' ),
               ( ( 2, 2, 2 ), 'xy' ) )
# Polarisation of each branch (along [xi 0 0], [xi xi xi], [xi xi 0]).
polarisations = {
    ( 'longitudinal', '[xi 0 0]' ) : ( 1, 0, 0 ),
    ( 'longitudinal', '[xi xi xi]' ) : ( 1, 1, 1 ),
    ( 'longitudinal', '[xi xi 0]' ) : ( 1, 1, 0 ),
    ( 'transverse_degenerate', '[xi 0 0]' ) : ( 0, 1, 0 ),
    ( 'transverse_degenerate', '[xi xi xi]' ) : ( 1, -1, 0 ),
    ( '[001]', '[xi xi 0]' ) : ( 0, 0, 1 ),
    ( '[1-10]', '[xi xi 0]' ) : ( 1, -1, 0 ) }
# Directions of the plots: name, segment of the data, q at xi = 1, xi range.
directions = ( ( 'Gamma-H', 'G-H', ( 1, 0, 0 ), 1.0 ),
               ( 'Gamma-P-H', 'H-P-G', ( 1, 1, 1 ), 1.0 ),
               ( 'Gamma-N', 'G-N', ( 1, 1, 0 ), 0.5 ) )
# Slopes (meV per unit xi along Gamma-N) of the lines of the ultrasonic
# moduli drawn in Fig. 2(a) of Bosak et al., as digitised: C' and C44.
ultrasonic_slopes = { "C'" : 57.3, 'C44' : 50.8 }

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

def bosak( centroid = False ):
    # Measured points: (segment, branch, polarisation vector, q in 2pi/a,
    # energy in meV, xi). Triangles at the centre of their box, or at their
    # centroid.
    out = []
    for r in table( disp_file ):
        q = np.array( [ float( r[k] ) for k in ( 'qx', 'qy', 'qz' ) ] )
        e = np.array( polarisations[ r['polarisation'], r['direction'] ],
                      dtype = float )
        E = float( r['E_meV_centroid'] if centroid and r['E_meV_centroid']
                   else r['E_meV'] )
        out.append( ( r['segment'], r['branch'], e / np.linalg.norm( e ), q,
                      E, float( r['xi'] ) ) )
    return out

def mass():
    return NC.atomDB( el ).averageMassAMU()

def e2_of( shells, q, e ):
    # E^2 (meV^2) of the mode polarised along e at q (e is an eigenvector by
    # symmetry, checked).
    rs, phis = bvk.neighbours( shells )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'n,nij->ij', w, phis )
    lam = e @ D @ e
    assert np.allclose( D @ e, lam * e, atol = 1e-9 ), 'not an eigenvector'
    return ( bvk.HBAR / bvk.MEV )**2 * lam / ( mass() * bvk.AMU )

def fit( centroid = False, nparams = None ):
    # Force constants (N/m) fitted to the measured points by linear least
    # squares on E^2, relative (weights 1/E^2): shells and relative
    # residuals of the energies.
    pts = bosak( centroid )
    ps = fit_params[:nparams or len( fit_params )]
    A = np.array( [ [ e2_of( [ bvk.shell( r, **{ c : 1.0 } ) ], q, e )
                      for r, c in ps ] for _, _, e, q, _, _ in pts ] )
    E = np.array( [ p[4] for p in pts ] )
    x = np.linalg.lstsq( A / E[:, None]**2, np.ones( len( E ) ),
                         rcond = None )[0]
    comp = {}
    for ( r, c ), v in zip( ps, x, strict = True ):
        comp.setdefault( r, {} )[c] = float( v )
    shells = [ bvk.shell( r, **c ) for r, c in comp.items() ]
    return shells, x, np.sqrt( A @ x ) / E - 1

def fit_curve( shells ):
    # VDOS curve of force constants (bins of Emax/200, E^2 below), its
    # full form (eV, 1/eV) and the msd at 293.15K.
    Ew = bvk.mesh_energies( shells, mass(), 'bcc' )
    x, g = bvk.curve( Ew )
    E, gg = compare.full_curve( ( x[0], x[-1] ), g )
    return E, gg, bvk.msd( Ew, mass(), 293.15 ), x, g

def sound_theta0( shells ):
    # Debye temperature at 0K of the sound velocities of force constants
    # (random directions, |q| = 1e-4 of 2pi/a).
    n = compare.random_directions( 20000 )
    dq = 1e-4
    Es = bvk.energies( shells, mass(), dq * n )
    v = Es * bvk.MEV / bvk.HBAR / ( 2 * np.pi * dq / ( a * 1e-10 ) )
    return compare.debye_from_sound( v.ravel(), 2 / ( a * 1e-10 )**3 )

def e2_theta0( x, g ):
    # Debye temperature at 0K of the E^2 law below the first point of a
    # curve (eV, density).
    return ( 3 * x[0]**2 / g[0] )**( 1 / 3 ) / compare.KB

def branches( shells, q1, xi ):
    # Energies (meV) of the three branches along q1 at xi.
    return bvk.energies( shells, mass(), np.outer( xi, q1 ) )

def plot_dispersion( plt ):
    shells = fit()[0]
    pts = bosak()
    fig, axs = plt.subplots( 1, 3, figsize = ( 8.0, 3.4 ), sharey = True,
                             layout = 'constrained' )
    mk = { 'LA' : 's', 'TA' : 'o', 'TA_<001>' : 's', 'TA_<1-10>' : 'o' }
    for ax, ( name, seg, q1, xm ) in zip( axs, directions, strict = True ):
        xi = np.linspace( 0, xm, 101 )
        ax.plot( xi, branches( shells, q1, xi ), color = 'C1', lw = 1,
                 label = [ fit_label, None, None ] )
        for br in dict.fromkeys( p[1] for p in pts if p[0] == seg ):
            k = [ p for p in pts if p[0] == seg and p[1] == br ]
            ax.plot( [ p[5] for p in k ], [ p[4] for p in k ], mk[br],
                     ms = 3.5, mfc = 'none', color = 'k',
                     label = compare.measured( f'{disp_label}, {br}' ) )
        ax.set_xlim( 0, xm )
        ax.set_title( name, fontsize = 9 )
        ax.set_xlabel( 'xi [2pi/a]' )
        ax.legend( frameon = False, fontsize = 6 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Energy [meV]' )
    plots.save( fig, 'dispersion.svg' )

def dispersion_numbers():
    # Fit quality per branch, its spectrum against the curve, and the effect
    # of the centre of the triangles (LA along Gamma-N).
    pts = bosak()
    for n in ( 4, 7, 11, 13 ):
        _, x, r = fit( nparams = n )
        print( f'fit with {n} force constants: rms '
               f'{np.sqrt( np.mean( r**2 ) ):.2%}' )
    runs = {}
    for cen in ( False, True ):
        shells, x, r = fit( cen )
        E, g, m, xc, gc = fit_curve( shells )
        runs[cen] = ( shells, x, r, E, g, m, xc, gc )
        what = 'centroids' if cen else 'box centres'
        print( f'fit (triangles at their {what}): rms '
               f'{np.sqrt( np.mean( r**2 ) ):.2%}, force constants (N/m) '
               + ', '.join( f'{c} {rr} {v:.2f}' for ( rr, c ), v in
                            zip( fit_params, x, strict = True ) ) )
        for key in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
            k = np.array( [ ( p[0], p[1] ) == key for p in pts ] )
            print( f'  {key[0]} {key[1]} ({k.sum()} points): rms '
                   f'{np.sqrt( np.mean( r[k]**2 ) ):.1%}, mean '
                   f'{np.mean( r[k] ):+.1%}' )
        sl = branches( shells, ( 1, 1, 0 ), [ 1e-4 ] )[0] / 1e-4
        print( f'  slopes along Gamma-N (meV per unit xi): {sl[0]:.1f}, '
               f'{sl[1]:.1f}, {sl[2]:.1f}; ultrasonic lines of the figure '
               + ', '.join( f'{k} {v:g}' for k, v in
                            ultrasonic_slopes.items() ) )
        print( f'  spectrum: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
               f' meV, highest {1e3 * xc[-1]:.2f} meV, msd at 293.15K '
               f'{m:.5f} Aa^2, Debye temperature at 0K from the E^2 law at'
               f' the first point ({1e3 * xc[0]:.3f} meV) '
               f'{e2_theta0( xc, gc ):.1f}K, elastic limit '
               f'{sound_theta0( shells ):.1f}K' )
    E0, g0 = compare.full_vdos( files()[0][1] )
    b, db = butt()
    k8 = 8 * np.pi**2
    T, cp, S = thermo_ref()
    for lbl, ( E, g, m ) in ( ( 'curve', ( E0, g0, NC.createInfo(
            f'{files()[0][1]};temp=293.15K' ).atominfos[0].msd ) ),
            ( 'fit', runs[False][3:6] ) ):
        k = np.isin( T, ( 50, 100, 150, 200, 298.15 ) )
        cv = np.array( [ compare.cv( E, g, t ) for t in T[k] ] )
        hi = E > 0.0335
        d0 = compare.softening( E, g, T[k], S[k] )
        dg = compare.softening( E, g, T[k], S[k], gamma )
        print( f'{lbl}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f} '
               f'meV, msd at 293.15K {m:.5f} ({m / ( b / k8 ) - 1:+.1%} '
               f'against Butt et al., {( k8 * m - b ) / db:+.1f} sigma), '
               f'modes above 33.5 meV {np.trapezoid( g[hi], E[hi] ):.2%}'
               '; T, Cv/(Cp - gamma T) - 1, energies from S, from S -'
               ' gamma T: ' + ', '.join(
                   f'{t:g}K {c / ( p - gamma * t ) - 1:+.1%} {100 * x:+.1f}%'
                   f' {100 * y:+.1f}%' for t, c, p, x, y in zip(
                       T[k], cv, cp[k], d0, dg, strict = True ) ) )
    ( s0, x0 ), ( s1, x1 ) = ( runs[c][:2] for c in ( False, True ) )
    mean = { c : np.trapezoid( runs[c][3] * runs[c][4], runs[c][3] )
             for c in runs }
    la = np.array( [ p[0] == 'G-N' and p[1] == 'LA' for p in pts ] )
    Ec = np.array( [ p[4] for p in bosak( True ) ] )
    Eb = np.array( [ p[4] for p in pts ] )
    print( 'triangles at the centroids instead of the box centres: energies'
           f' {np.mean( Ec[la] / Eb[la] - 1 ):+.2%}'
           f' ({Ec[la].min():.2f} to {Ec[la].max():.2f} meV), force constants'
           f' change by up to {np.max( np.abs( x1 - x0 ) ):.2f} N/m, mean'
           f' energy {mean[True] / mean[False] - 1:+.2%},'
           f' msd {runs[True][5] / runs[False][5] - 1:+.2%}, elastic limit'
           f' {sound_theta0( s1 ) - sound_theta0( s0 ):+.1f}K' )

def stiffer( s ):
    # msd at 293K and total cross sections (0.5 to 12 Aa) of the curve with
    # all phonon energies scaled by s, against those of the curve.
    f = files()[0][1]
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    c = NC.NCMATComposer( str( f ) )
    e0, e1 = di.vdosOrigEgrid()
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    wl = np.array( [ 0.5, 1, 2, 4, 8, 12 ] )
    m0 = NC.load( f'{f};temp=293.15K' )
    m1 = NC.directMultiCreate( c.create_ncmat(), 'temp=293.15K' )
    x0 = m0.scatter.xsect( wl = wl ) + m0.absorption.xsect( wl = wl )
    xs = m1.scatter.xsect( wl = wl ) + m1.absorption.xsect( wl = wl )
    print( f'phonon energies {s - 1:+.1%}: msd at 293.15K '
           f'{m1.info.atominfos[0].msd / m0.info.atominfos[0].msd - 1:+.1%},'
           ' total cross section ' + ', '.join(
               f'{w:g} Aa {y / x - 1:+.2%}' for w, x, y in zip(
                   wl, x0, xs, strict = True ) ) )

def files():
    return ( ( compare.old( vdos_label ), matutils.subdir( 'input' ) / fn ), )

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
    Ef, gf = fit_curve( fit()[0] )[:2]
    ax.plot( 1e3 * Ef, gf / 1e3, label = compare.candidate( fit_label ),
             **compare.style( compare.candidate( fit_label ) ) )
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
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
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
# Validation of V_sg229.ncmat against measured total cross sections,
# Debye-Waller factor and phonon dispersion, and evaluated heat capacities
# and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and ultracold neutrons"
cfg = [""]
comment = "Vanadium scatters almost only incoherently: absorption and \
incoherent elastic scattering make up most of its cross section below 0.1 \
eV (5.1 and 4.3 barn at 1.8 Aa wavelength), Bragg scattering only 0.01 barn. \
At 1 Aa inelastic scattering is 1.8 barn of the total 7.7 barn. Vertebnyi et \
al. 1973 (metal, 99.8%) agree within 0.4% from 7 to 100 meV and are 2% lower \
from 0.1 to 10 eV, as are Koester et al. 1993 (metal, 99.97%) from 1.3 to 19 \
eV, where the cross section no longer depends on the phonons. Schmunk et al. \
1960 are 1.1 to 1.6% higher from 2 meV to 0.3 eV. Dilg and Mannhart 1974 (8 \
to 470 micro-eV) agree within 0.2%, Polo and Robson 1983 (0.1 to 1.3 \
micro-eV) within 1.1%: they test absorption and incoherent scattering, not \
the phonons. On request: Egelstaff 1953 (powder of 92% vanadium with 1.9% \
iron, 3 to 6% higher from 1 to 72 meV), Palevsky 1953 (1% lower from 0.9 to \
36 meV), Brockhouse 1953 and Bendt 1953 (3% higher) and Ceulemans and \
Poortmans 1970 (1% lower)."
xmin = 5e-8

[[plot.data]]
exfor = "40294002"

[[plot.data]]
exfor = "22241012"

[[plot.data]]
exfor = "11634003"

[[plot.data]]
exfor = "20965003"

[[plot.data]]
exfor = "12840002"

[[plot.data]]
exfor = "21278002"
note = "powder, 92% V"
extra = true

[[plot.data]]
exfor = "11663002"
extra = true

[[plot.data]]
exfor = "11653002"
extra = true

[[plot.data]]
exfor = "11652002"
extra = true

[[plot.data]]
exfor = "20369004"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The selected values of Arblaster 2017 are an evaluation of \
calorimetry, with the electronic part (gamma = 9.67 mJ/(K^2 mol) of the \
normal state, subtracted in the plot, 9.64 to 9.82 in the measurements \
listed there). Vanadium is superconducting below 5.4 K. V_sg229.ncmat is not \
consistent with these values: its harmonic heat capacity exceeds even the \
total Cp from 35 to 145 K (by 14.5% at 50 K), and Cp - gamma T by 30% at 50 \
K, 14% at 100 K and 8% at 298 K. The curve, a phonon spectrum measured by \
inelastic neutron scattering (Munoz et al. 2011), has too many modes at low \
energies. The table ends at 298.15 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2017_v"
gamma = [9.64e-3, 9.82e-3]
gamma_reference = "10.1007/s11669-016-0514-7"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
V_sg229.ncmat exceeds the selected entropies of Arblaster 2017 from 60 to \
298 K, even with the electronic part left in them. They imply phonon \
energies 2.9% (electronic part left in) to 10.6% (gamma T subtracted) higher \
than those of V_sg229.ncmat at 100 K, and 0.4 to 14% higher at 298 K. A \
Born-von Karman model fitted to the phonon dispersion measured by Bosak et \
al. 2008 (see the dispersion plot) is within 2% of the phonon energies \
implied with the electronic part left in from 100 to 298 K, and 7 to 11% \
below those implied with gamma T subtracted."
xmin = 20
xmax = 300

[[plot.data]]
literature = "arblaster2017_v_entropy"
gamma = [9.64e-3, 9.82e-3]
gamma_reference = "10.1007/s11669-016-0514-7"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.55(3) Aa^2 of Butt et al. 1988 at 293 K equals that of \
V_sg229.ncmat (0.550 Aa^2). The model of Sears and Shelley 1991, fitted to \
the phonon spectrum of Page 1967, is 5.7% higher at 293 K (0.581 Aa^2). \
Phonon energies 14% higher than those of V_sg229.ncmat, as the entropy at \
298 K implies with gamma T subtracted, would give 22% less. A Born-von \
Karman model fitted to the phonon dispersion measured by Bosak et al. 2008 \
gives 10% less (0.494 Aa^2)."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_v"
element = "V"

[[plot.data]]
literature = "sears1991_v"
element = "V"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectrum measured by Munoz et al. 2011 is the \
source of the curve of V_sg229.ncmat (digitised from their figure), and no \
table of it is among the data used. Its tail from 33.5 to 49.3 meV (2.5% of \
the modes) lies above the highest phonon energy measured by Bosak et al. \
2008 (32.7 meV, see the dispersion plot)."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-P-H", "Gamma-N"]
comment = "Measured by Bosak et al. 2008 (inelastic X-ray scattering on a \
single crystal, resolution 3.0 meV, temperature not stated, presumably room \
temperature), digitised from a figure. V_sg229.ncmat has a measured phonon \
spectrum, not a model with branches. A Born-von Karman model with five \
neighbour shells fitted to these 86 energies (in the README of the \
material) reproduces them within 3.2% (rms), and its spectrum ends at 32.5 \
meV, where the curve of V_sg229.ncmat has 2.5% of its modes above 33.5 \
meV. xi is along [xi,0,0], [xi,xi,xi] and [xi,xi,0] in reciprocal units of \
the cubic cell (H at xi=1, P at 0.5 along [xi,xi,xi], N at 0.5 along \
[xi,xi,0]). Branches as labelled in the figure: along [xi,xi,0] T1 is \
polarised along [1,-1,0] and T2 along [0,0,1], as the slopes of the \
ultrasonic lines drawn there show. The points along [xi,xi,0] are the \
centres of the boxes of triangles, whose centroids are 0.12 meV lower, \
which changes the fitted model by less than 0.1%."

[[plot.data]]
literature = "bosak2008_v"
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
    # Phonon energies of Fig. 2(a) of Bosak et al., a series per direction
    # and branch, with the labels of the figure.
    names = { seg : name for name, seg, _, _ in directions }
    series = {}
    for r in table( disp_file ):
        k = ( names[r['segment']], r['figure_label'] )
        series.setdefault( k, [] ).append( ( float( r['xi'] ),
                                             float( r['E_meV'] ) ) )
    compare.export_literature(
        'bosak2008_v', ref(
            [ 'A.Bosak', 'M.Hoesch', 'D.Antonangeli', 'D.L.Farber',
              'I.Fischer', 'M.Krisch' ], 'Lattice dynamics of vanadium:'
            ' inelastic x-ray scattering measurements', 'Physical Review B'
            ' 78 (2008) 020301(R)', 2008, '10.1103/PhysRevB.78.020301' ),
        'Phonon energies of a single crystal of bcc vanadium measured by'
        ' inelastic X-ray scattering (resolution 3.0 meV, temperature not'
        ' stated, presumably room temperature), along [xi,0,0] (Gamma-H),'
        ' [xi,xi,xi] (Gamma-P-H, H at xi=1) and [xi,xi,0] (Gamma-N, N at'
        ' xi=0.5) in reciprocal units of the cubic cell, with the labels of'
        ' the branches of the figure (T1 polarised along [1,-1,0], T2 along'
        ' [0,0,1]). Extracted from the vector graphics of Fig. 2(a) of the'
        ' publication (centres of the markers, of the boxes for the'
        ' triangles along [xi,xi,0], whose centroids are 0.12 meV lower).'
        ' The three points at H are drawn once and listed along Gamma-H.',
        'dispersion', [ { 'direction' : d, 'branch' : b,
                          'xi' : [ x for x, _ in sorted( v ) ],
                          'energy_meV' : [ y for _, y in sorted( v ) ] }
                        for ( d, b ), v in series.items() ],
        internal_note = 'Marker centres from the PDF, see'
        ' input/bosak2008_fig2a.csv.' )

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation )
    export_thermo()
    export_dw()
    export_dispersion()

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_dispersion( plt )
    dispersion_numbers()
    T, _, S = thermo_ref()
    k = T == 298.15
    stiffer( 1 + compare.softening( *compare.full_vdos( files()[0][1] ),
                                    T[k], S[k], gamma )[0] )
    exfor_ratios()
    summary()
    datalib()

if __name__ == '__main__':
    main()
