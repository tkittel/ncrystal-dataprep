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
# VDOS curves, heat capacity against Westrum and Beale (1961) and the T^3
# law of Morrison et al. (2019), entropy, msd against diffraction, phonon
# branches against the measured zone centre energies and the sound
# velocities of a shell model fitted to the measured dispersion, and total
# cross sections. Also the files for ncrystal-datalib.

import NCrystal as NC
import numpy as np
from produce import (
    debye_t3,
    elements,
    fn,
    fn_pdb,
    fractions,
    konings,
    konings_entropy,
    morrison_theta,
    phonondb,
    rows,
    values,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'Materials Project mp-20194 (pheasy), phonopy' )
PDB = compare.candidate( 'phonondb mp-20194 (PBEsol), phonopy' )
THz_meV = 4.135667696
cal = 4.184
cm_meV = 0.1239841984
cifs = ( ( 'COD 1562989 (Artini et al. 2012, 298K)', 'cod_1562989.cif' ),
         ( 'COD 9009008 (Wyckoff 1963)', 'cod_9009008.cif' ),
         ( 'mp-20194 (DFT)', 'mp-20194.cif' ) )
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
direction_vectors = { 'Gamma-X' : [ 1, 0, 0 ], 'Gamma-K-X' : [ 1, 1, 0 ],
                      'Gamma-L' : [ 1, 1, 1 ] }
# Sound waves: direction of the branches, label, key of SOUND of
# phonons.py, combination of c11, c44 and c12 and its divisor.
sound_waves = (
    ( 'Gamma-X', 'LA', ( '[100]', '[100]' ), ( 1, 0, 0 ), 1 ),
    ( 'Gamma-X', 'TA', ( '[100]', '[010]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'LA', ( '[110]', '[110]' ), ( 1, 2, 1 ), 2 ),
    ( 'Gamma-K-X', 'TA [001]', ( '[110]', '[001]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'TA [1-10]', ( '[110]', '[1-10]' ), ( 1, 0, -1 ), 2 ),
    ( 'Gamma-L', 'LA', ( '[111]', '[111]' ), ( 1, 4, 2 ), 3 ),
    ( 'Gamma-L', 'TA', ( '[111]', '[1-10]' ), ( 1, 1, -1 ), 3 ) )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( PDB, out( fn_pdb ) ) )

def value( text ):
    # A number as printed with its esd in brackets: (value, esd or None).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def cif_uiso( f ):
    # {element: (Uiso, esd)} (Aa^2) of the sites of a CIF file of input/.
    lines = inp( f ).read_text().splitlines()
    i = max( k for k, ln in enumerate( lines )
             if ln.strip() == '_atom_site_U_iso_or_equiv' )
    while lines[i].startswith( '_' ):
        i -= 1
    head = []
    for ln in lines[i + 1:]:
        if not ln.startswith( '_' ):
            break
        head.append( ln.strip() )
    res = {}
    k = i + 1 + len( head )
    while k < len( lines ) and lines[k].split() and not lines[k].startswith(
            ( '_', 'loop_' ) ):
        p = dict( zip( head, lines[k].split(), strict = True ) )
        el = p.get( '_atom_site_type_symbol', p['_atom_site_label'] )
        res[el.rstrip( '0123456789+-' )] = value(
            p['_atom_site_U_iso_or_equiv'] )
        k += 1
    return res

def artini():
    return cif_uiso( 'cod_4343161.cif' )

def butt():
    # Mass weighted mean B (Aa^2) at 293 K recommended by Butt et al. 1993,
    # with its esd.
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in rows( 'butt1993_table1_ceo2.csv' ) }
    return r['B mean']

def bbar( f, t = 293 ):
    # Mass weighted mean B (Aa^2) of a data file at t over the atoms of the
    # formula unit CeO2, as Butt et al. compute it for the fluorites.
    m = review.msd_at( f, t )
    mc = NC.atomDB( 'Ce' ).averageMassAMU()
    mo = NC.atomDB( 'O' ).averageMassAMU()
    return 8 * np.pi**2 * ( mc * m['Ce'] + 2 * mo * m['O'] ) / ( mc + 2 * mo )

def raman():
    # The T2g energy (meV) at room temperature of Khanolkar et al. (2026).
    return cm_meV * values( 'khanolkar2026_text.csv' )[
        'raman_T2g_room_temperature']

def westrum():
    # T (K) and Cp (J/(K mol CeO2)) of Table I of Westrum and Beale (1961),
    # adiabatic calorimetry of CeO2 powder, 4.8 to 302 K, sorted by T.
    r = sorted( ( float( x['T_K'] ), float( x['Cp_cal_per_deg_mol'] ) )
                for x in rows( 'westrum1961_table1.csv' ) )
    return np.array( [ t for t, _ in r ] ), cal * np.array(
        [ c for _, c in r ] )

def westrum_smooth():
    # T (K), Cp and S (J/(K mol CeO2)) of Table II of Westrum and Beale
    # (1961), smoothed, 10 to 300 K and 298.15 K, sorted by T.
    r = sorted( ( float( x['T_K'] ), float( x['Cp'] ), float( x['S'] ) )
                for x in rows( 'westrum1961_table2.csv' ) )
    return ( np.array( [ t for t, _, _ in r ] ),
             cal * np.array( [ c for _, c, _ in r ] ),
             cal * np.array( [ v for _, _, v in r ] ) )

def yashima():
    # (T (K), {element: (B, esd)} (Aa^2), a (Aa)) of Table 1 of Yashima et
    # al. (2006), neutron powder diffraction from 40 to 1497 C.
    return [ ( float( x['T_C'] ) + 273.15,
               { 'Ce' : value( x['B_Ce'] ), 'O' : value( x['B_O'] ) },
               value( x['a'] )[0] )
             for x in rows( 'yashima2006_table1.csv' ) ]

def clausen():
    # {parameter: value} of the CeO2 column of Table 1 of Clausen et al.
    # (1987), parameters of their shell model fitted to the measured
    # dispersion at 293 K: elastic constants (GPa), LO and TO energies (meV)
    # and dielectric constants.
    # Elastic constants printed in 10^10 N/m^2 (10 GPa).
    return { x['parameter'] : value( x['value'].replace( ' ', '' ) )[0]
             * ( 10 if x['unit'] == '10^10 N m^-2' else 1 )
             for x in rows( 'clausen1987_table1.csv' ) }

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 4343161)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Ce', 'O', 8 ), ( 'O', 'O', 6 ) ) )
    review.plot_structures( s, 0, 'CeO2', wl = np.linspace( 0.5, 6.5, 601 ) )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.08 )

def cp_minus_cv( T, cp ):
    # (Cp-Cv)/Cp at T (K) for Cp (J/(K mol CeO2)) in the Nernst-Lindemann
    # form Cp-Cv = A Cp^2 T, with A from T V beta^2 K at 298.15 K: the
    # linear expansion 10.0e-6/K at 298 K of Sameshima et al. (2002, as
    # quoted by Morrison et al. 2019), K = (c11+2 c12)/3 of the shell model
    # of Clausen et al. (1987) and V of the data file.
    c = clausen()
    K = 1e9 * ( c['c11'] + 2 * c['c12'] ) / 3
    V = 172.115e-3 / ( 1e3 * density() )
    t0 = 298.15
    A = t0 * V * ( 3 * 10.0e-6 )**2 * K / ( cp_at( t0 )**2 * t0 )
    return A * np.asarray( cp )**2 * np.asarray( T )

def cp_at( t ):
    # Cp (J/(K mol CeO2)) of Table II of Westrum and Beale at t (K).
    T, cp, _ = westrum_smooth()
    return float( np.interp( t, T, cp ) )

def density():
    return NC.createInfo( str( inp( fn ) ) ).density

def plot_heatcapacity():
    # Cv of the candidates against Cp of Westrum and Beale (5 to 302 K) and
    # the T^3 law of Morrison et al. (below 10 K), per mol of CeO2, with
    # Cv/Cp-1 against log(T). Printed: Cv/Cp-1 at some measured
    # temperatures, the Debye temperatures of the T^3 law, and (Cp-Cv)/Cp.
    plt = plots.plt()
    T, cp = westrum()
    th = morrison_theta()
    tm = np.geomspace( 2, 10, 20 )
    Tc = np.geomspace( 2, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.cv_file( f, Tc ), label = lbl, **st )
        r = 3 * compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2,
                     **{ **st, 'ls' : 'none' } )
        rm = 3 * compare.cv_file( f, tm ) / debye_t3( tm, th ) - 1
        axs[1].plot( tm, 100 * rm, **st )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True ) )
        )
        print( f'{lbl}: Cv / T^3 law of Morrison et al. - 1 at 2, 5, 10K: '
               + ', '.join( f'{100 * x:+.1f}%' for x in (
                   3 * compare.cv_file( f, [ 2, 5, 10 ] )
                   / debye_t3( [ 2, 5, 10 ], th ) - 1 ) ) )
    axs[0].plot( T, cp, 'ks', ms = 2.5, mfc = 'none', label =
                 compare.measured( 'Westrum and Beale 1961' ) )
    axs[0].plot( tm, debye_t3( tm, th ), 'k-', lw = 1.5, label =
                 compare.measured( f'Morrison 2019, T^3 law below 10K '
                                   f'({th:g}K)' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 1e-3, 100 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol CeO2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    tt, ct, _ = westrum_smooth()
    sel = tt >= 50
    d = cp_minus_cv( tt[sel], ct[sel] ) / ct[sel]
    axs[1].plot( tt[sel], -100 * d, 'k:', lw = 1,
                 label = '-(Cp-Cv)/Cp (thermal expansion)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 2, 320 )
    axs[1].set_ylim( -40, 80 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )
    print( '(Cp-Cv)/Cp: ' + ', '.join(
        f'{t:g}K {100 * x:.2f}%' for t, x in zip( tt[sel], d, strict = True )
        if t in ( 50, 100, 150, 200, 250, 300 ) ) )
    for t in ( 50, 100, 150, 200 ):
        c = [ 3 * compare.cv_file( f, [ t ] )[0] for _, f in dyn() ]
        print( f'Cv at {t}K / that of {NEW} - 1: {OLD} {c[0] / c[1] - 1:+.2%}'
               f', {PDB} {c[2] / c[1] - 1:+.2%}' )
    for lbl, f in dyn():
        print( f'{lbl}: Debye temperature of Cv at 5K {debye_low( f ):.0f}K'
               f' (Morrison et al. {th:g}K)' )

def debye_low( f, t = 5.0 ):
    # Debye temperature (K) of the T^3 law with the Cv of a data file at t
    # (K), per mol of atoms.
    c = compare.cv_file( f, [ t ] )[0]
    return float( np.cbrt( 12 * np.pi**4 / 5 * 8.314462618 * t**3 / c ) )

def plot_entropy():
    # Harmonic entropy of the candidates against that of Westrum and Beale
    # (Table II, 10 to 300 K) and of the evaluation of Konings et al. (2014)
    # from 298.15 K, per mol of CeO2, with S/S(measured)-1.
    plt = plots.plt()
    T, _, S = westrum_smooth()
    Tk = np.linspace( 298.15, 1500, 60 )
    Sk = konings_entropy( Tk )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.linspace( 5, 1500, 300 )
    tp = np.array( [ 298.15, 500.0, 1000.0, 1500.0 ] )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.entropy_file( f, Tc ), label = lbl,
                     **st )
        sw = 3 * compare.entropy_file( f, T ) / S - 1
        sk = 3 * compare.entropy_file( f, Tk ) / Sk - 1
        axs[1].plot( T, 100 * sw, marker = 'o', ms = 2,
                     **{ **st, 'ls' : 'none' } )
        axs[1].plot( Tk, 100 * sk, **st )
        print( f'{lbl}: S/S(Westrum and Beale)-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.2f}%' for t, x in zip( T, sw, strict = True )
            if t in ( 20, 50, 100, 200, 298.15 ) ) + '; S/S(Konings)-1 '
               + ', '.join( f'{t:g}K {100 * x:+.2f}%' for t, x in zip(
                   tp, 3 * compare.entropy_file( f, tp ) / konings_entropy(
                       tp ) - 1, strict = True ) ) )
    axs[0].plot( T, S, 'ks', ms = 2.5, mfc = 'none', label =
                 compare.measured( 'Westrum and Beale 1961' ) )
    axs[0].plot( Tk, Sk, 'k:', lw = 1, label = 'evaluation, Konings 2014' )
    axs[0].set_ylabel( 'Entropy [J/(K mol CeO2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(measured) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1500 )
    axs[1].set_ylim( -10, 15 )
    plots.save( fig, 'entropy.svg' )

def plot_msd():
    # msd of the candidates from 5 to 1800 K against Uiso of Artini et al.
    # (X-ray powder, 295 K) and B/(8 pi^2) of Yashima et al. (neutron
    # powder, 313 to 1770 K, O from a split-site model). Printed: ratios,
    # and for Ce the offset and slope of the Yashima values against each
    # candidate (fit of a + b msd(T)).
    plt = plots.plt()
    T = np.linspace( 5, 1800, 80 )
    a = artini()
    y = yashima()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in dyn() ]
    ty = np.array( [ t for t, _, _ in y ] )
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == len( elements ) - 1
        for ( lbl, _ ), m, st in zip( dyn(), msd, compare.styles(
                [ lb for lb, _ in dyn() ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if last else None,
                     **st )
        u = np.array( [ b[e][0] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
        du = np.array( [ b[e][1] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
        ax.errorbar( ty, u, du, fmt = 'o', ms = 3,
                     mfc = 'none', color = 'k', lw = 0.8,
                     label = compare.measured(
                         'Yashima 2006, neutron powder (O: split sites)' )
                     if last else None )
        ax.errorbar( [ 295 ], [ a[e][0] ], [ a[e][1] ], fmt = 's', ms = 4,
                     color = 'k', label = compare.measured(
                         'Artini 2015, X-ray powder' ) if last else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1800 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    bt = butt()
    for lbl, f in dyn():
        print( f'{lbl}: mass weighted mean B at 293K {bbar( f ):.3f} Aa^2,'
               f' Butt et al. {bt[0]}({100 * bt[1]:.0f}) Aa^2 is'
               f' {bt[0] / bbar( f ):.2f} times that' )
        m = review.msd_at( f, 295 )
        print( f'{lbl}: msd at 295K ' + ', '.join(
            f'{e} {m[e]:.5f} ({m[e] / a[e][0] - 1:+.1%} from Artini '
            f'{a[e][0]})' for e in elements ) )
        for e in elements:
            u = np.array( [ b[e][0] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
            du = np.array( [ b[e][1] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
            c = np.array( [ review.msd_at( f, t )[e] for t in ty ] )
            print( f'  {e}: Yashima / calculated - 1 at {ty[0]:g}K'
                   f' {u[0] / c[0] - 1:+.1%}, fit u = a + b msd: '
                   + yashima_fit( c, u, du ) )

def yashima_fit( c, u, du ):
    # Weighted fit of u = a + b c (fit_line), as text.
    a, ea, b, eb = fit_line( c, u, du )
    return ( f'a = {a:.5f}({1e5 * ea:.0f}e-5) Aa^2,'
             f' b = {b:.3f}({1e3 * eb:.0f}e-3)' )

def branches( key = 'phonondb' ):
    return phonondb( key )['bands']

def gamma_energies( key ):
    # {mode: energy (meV)} at Gamma of phonondb or the Materials Project
    # (key), the LO along [100] (without Born charges equal to TO).
    ph = phonondb( key )
    m = { k : v for k, v in ph['gamma']['modes'] if v > 0 }
    return { 'TO' : THz_meV * m['T1u'], 'Raman' : THz_meV * m['T2g'],
             'LO' : THz_meV * ( ph['gamma']['lo_100'] or [ m['T1u'] ] )[0] }

def velocity( combo, div ):
    # Sound velocity (m/s) of the elastic constants of the shell model of
    # Clausen et al. for the combination (a*c11 + b*c44 + c*c12)/div, with
    # the density of the data file.
    c = clausen()
    v = ( combo[0] * c['c11'] + combo[1] * c['c44'] + combo[2] * c['c12'] ) \
        / div
    return float( np.sqrt( 1e9 * v / ( 1e3 * density() ) ) )

def sound_ratios( key ):
    # Sound velocities of phonondb or the Materials Project / those of the
    # shell model of Clausen et al. - 1, in the order of sound_waves.
    s = { ( p, w ) : v for p, w, v in phonondb( key )['sound'] }
    return [ 1e3 * s[k] / velocity( combo, div ) - 1
             for _, _, k, combo, div in sound_waves ]

def debye0_elastic():
    # Debye temperature (K) at 0 K of the elastic constants of the shell model
    # of Clausen et al., from the sound velocities in 2000 directions, 3 atoms
    # per CeO2 of 172.115 g/mol, density of the data file.
    c, rho = clausen(), density()
    v = compare.christoffel( compare.elastic_cubic(
        1e9 * c['c11'], 1e9 * c['c12'], 1e9 * c['c44'] ), 1e3 * rho,
        compare.sphere_directions( 2000 ) )
    return compare.debye_from_sound( v, 3 * 6.02214076e23 * 1e6 * rho
                                     / 172.115 )

def plot_dispersion():
    # Branches of the Materials Project and of phonondb against the Raman
    # energy of Khanolkar et al. (room temperature) and the TO and LO energies
    # and sound velocities of the shell model of Clausen et al. (fitted to the
    # measured dispersion at 293 K). Printed: ratios.
    plt = plots.plt()
    c = clausen()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in ( ( 'mp', NEW, { 'color' : 'C3', 'lw' : 1 } ),
                          ( 'phonondb', PDB, { 'color' : 'C0', 'lw' : 0.8,
                                              'ls' : '--' } ) ):
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, yv in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( yv ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    b = branches()
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.array( b[d]['xi'] )
        h = np.array( direction_vectors[d], dtype = float )
        q = xi * 2 * np.pi / 5.40972 * np.linalg.norm( h ) * 1e10
        for k, ( dd, _, _, combo, div ) in enumerate( sound_waves ):
            if dd != d:
                continue
            v = velocity( combo, div )
            sel = xi <= 0.2
            ax.plot( xi[sel], 1e3 * 6.582119569e-16 * v * q[sel], 'k:',
                     lw = 0.8, label = ( 'sound velocities, shell model of '
                                         'Clausen 1987 (fit)' )
                     if d == directions[0] and k == 0 else None )
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, xi[-1] )
        ax.set_xlabel( 'xi [rlu]' )
    axs[0].plot( [ 0 ], [ raman() ], 'ko', ms = 4, mfc = 'none',
                 label = compare.measured( 'Raman T2g, Khanolkar 2026' ) )
    axs[0].plot( [ 0, 0 ], [ c['omega_TO'], c['omega_LO'] ], 'kx', ms = 4,
                 label = 'TO and LO, shell model of Clausen 1987 (fit)' )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 85 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key in ( 'phonondb', 'mp' ):
        e = gamma_energies( key )
        print( f'{key}: Raman {e["Raman"]:.2f} meV (measured {raman():.2f},'
               f' {e["Raman"] / raman() - 1:+.1%}), TO {e["TO"]:.2f} meV'
               f' (Clausen model {c["omega_TO"]},'
               f' {e["TO"] / c["omega_TO"] - 1:+.1%}), LO {e["LO"]:.2f} meV'
               ' (Clausen model'
               f' {c["omega_LO"]}, {e["LO"] / c["omega_LO"] - 1:+.1%})' )
        for ( d, br, *_ ), u in zip( sound_waves, sound_ratios( key ),
                                     strict = True ):
            print( f'  {d} {br}: {key} / Clausen model - 1: {u:+.1%}' )
        for d in directions:
            print( f'  {d}: largest second difference of the branches '
                   f'{branches( key )[d]["max_second_difference"]} THz' )
        print( f'  Debye temperature at 0K of the sound velocities'
               f' {phonondb( key )["debye0"]} K' )
    for d, br, _, combo, div in sound_waves:
        print( f'{d} {br}: Clausen model {velocity( combo, div ):.0f} m/s' )
    print( f'Debye temperature at 0K of the elastic constants of the Clausen'
           f' model {debye0_elastic():.1f} K' )

def plot_xs():
    review.plot_xs( [ ( 'file of NCrystal 4.4.6', inp( fn ), '-' ),
                      ( 'proposed', out( fn ), '--' ) ], ( 20, 293.15 ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp' ):
        ph = phonondb( key )
        print( f'{key}: cell {ph["cell"]:.5f} Aa, Debye temperature at 0K '
               f'{ph["debye0"]} K, Gamma {ph["gamma"]}' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 8.0, 751 )
        a, b = ( compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        p, q = ( compare.total_xs( NC.load( f'{f};temp={T}K' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        lo = wl > 6.25
        print( f'{T:g}K, without Bragg scattering: proposed / NCrystal 4.4.6'
               f' - 1 from 0.5 to 6.25Aa {np.mean( b[~lo] / a[~lo] - 1 ):+.2%}'
               f', beyond {np.mean( b[lo] / a[lo] - 1 ):+.2%}; with Bragg'
               f' scattering, largest |difference| below 6.25Aa'
               f' {np.abs( q[~lo] / p[~lo] - 1 ).max():.2%}' )
    # Ce total cross section at 1.26 eV of Knopf and Waschkowski (1982),
    # against the free Ce atom of NCrystal with the neutron-electron term
    # 2 Z |b_ne| / b (form factor neglected at this energy, b in fm).
    d = compare.exfor( '21922009' )
    E, xs = d[0], d[1]
    err = np.asarray( d[2]['DATA-ERR'], dtype = float )
    ce = NC.atomDB( 'Ce' )
    A = ce.averageMassAMU() / 1.00866491595
    for e, x, dx in zip( E, xs, err, strict = True ):
        if e < 1.0:
            continue
        free = ce.scatteringXS() * ( A / ( A + 1 ) )**2
        absn = ce.captureXS() * np.sqrt( 0.0253 / e )
        ne = free * 2 * 58 * 1.32e-3 / ( 10 * ce.coherentScatLen() )
        print( f'Ce at {e:g} eV: measured {x}({dx}) b, NCrystal free atom'
               f' {free:.3f} + absorption {absn:.3f} = {free + absn:.3f} b'
               f' ({x / ( free + absn ) - 1:+.1%}), with the'
               f' neutron-electron term +{ne:.3f} b: {free + absn + ne:.3f} b'
               f' ({x / ( free + absn + ne ) - 1:+.1%})' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

westrum_ref = ref( [ 'E.F.Westrum', 'A.F.Beale' ], 'Heat capacities and'
                   ' chemical thermodynamics of cerium(III) fluoride and of'
                   ' cerium(IV) oxide from 5 to 300 K', 'Journal of Physical'
                   ' Chemistry 65 (1961) 353-355', 1961,
                   '10.1021/j100820a041' )
morrison_ref = ref( [ 'T.D.Morrison', 'E.S.Wood', 'P.F.Weck', 'E.Kim',
                      'S.O.Woo', 'A.T.Nelson', 'D.G.Naugle' ], 'A'
                    ' comprehensive assessment of the low-temperature thermal'
                    ' properties and thermodynamic functions of CeO2',
                    'Journal of Chemical Physics 151 (2019) 044202', 2019,
                    '10.1063/1.5110178' )
konings_ref = ref( [ 'R.J.M.Konings', 'O.Benes', 'A.Kovacs', 'D.Manara',
                     'D.Sedmidubsky', 'L.Gorokhov', 'V.S.Iorish',
                     'V.Yungman', 'E.Shenyavskaya', 'E.Osina' ], 'The'
                   ' thermodynamic properties of the f-elements and their'
                   ' compounds. Part 2. The lanthanide and actinide oxides',
                   'Journal of Physical and Chemical Reference Data 43 (2014)'
                   ' 013101', 2014, '10.1063/1.4825256' )
artini_ref = ref( [ 'C.Artini', 'M.Pani', 'M.M.Carnasciali', 'M.T.Buscaglia',
                    'J.R.Plaisier', 'G.A.Costa' ], 'Structural features of'
                  ' Sm- and Gd-doped ceria studied by synchrotron X-ray'
                  ' diffraction and mu-Raman spectroscopy', 'Inorganic'
                  ' Chemistry 54 (2015) 4126-4137', 2015,
                  '10.1021/acs.inorgchem.5b00395' )
yashima_ref = ref( [ 'M.Yashima', 'S.Kobayashi', 'T.Yasui' ], 'Crystal'
                   ' structure and the structural disorder of ceria from 40'
                   ' to 1497 C', 'Solid State Ionics 177 (2006) 211-215',
                   2006, '10.1016/j.ssi.2005.10.033' )
khanolkar_ref = ref( [ 'A.Khanolkar', 'S.Adnan', 'M.Minaruzzaman',
                       'L.Malakkal', 'D.B.Thomson', 'D.B.Turner', 'J.M.Mann',
                       'D.H.Hurley', 'M.Khafizov' ], 'Lattice anharmonicity'
                     ' effects in fluorite oxide single crystals and'
                     ' anomalous increase in phonon lifetime in ceria at'
                     ' elevated temperature', 'Applied Physics Letters 128'
                     ' (2026) 051902', 2026, '10.1063/5.0297396' )
clausen_ref = ref( [ 'K.Clausen', 'W.Hayes', 'J.E.Macdonald', 'R.Osborn',
                     'P.G.Schnabel', 'M.T.Hutchings', 'A.Magerl' ],
                   'Inelastic neutron scattering investigation of the'
                   ' lattice dynamics of ThO2 and CeO2', 'Journal of the'
                   ' Chemical Society, Faraday Transactions 2 83 (1987)'
                   ' 1109-1112', 1987, '10.1039/f29878301109' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-20194'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 'bc026437-ba6c-4125-87ff-b9c8f16c8260' )

def g4( x ):
    return [ float( f'{v:.4g}' ) for v in x ]

def export_thermo():
    T, cp = westrum()
    compare.export_literature(
        'westrum1961_ceo2', westrum_ref,
        'Heat capacity Cp of CeO2 (244.27 g of granular powder ignited at'
        ' 1000 C) from 4.8 to 302 K, per mol of CeO2, from adiabatic'
        ' calorimetry, all measured points of Table I of the publication'
        ' (two series), converted from cal/(K mol) with the thermochemical'
        ' calorie of 4.184 J. Stated probable error below 0.1% above 25 K,'
        ' 1% at 10 K and 5% below.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : g4( cp ) } ] )
    th = morrison_theta()
    tm = np.round( np.geomspace( 2, 10, 9 ), 3 )
    compare.export_literature(
        'morrison2019_ceo2_t3', morrison_ref,
        'Heat capacity of CeO2 per mol of CeO2 from 2 to 10 K from the T^3'
        f' law with the Debye temperature of {th:g} K (3 atoms per CeO2)'
        ' which the authors fitted to their heat capacity of sintered'
        ' polycrystalline CeO2 below 10 K (relaxation calorimetry, stated'
        ' uncertainty 5%). Their measured points are shown in figures only,'
        ' so the fitted law is shown, as calculated.', 'heat_capacity',
        [ { 'temperatures_K' : tm.tolist(),
            'cp_J_per_K_mol' : g4( debye_t3( tm, th ) ) } ],
        calculated = True )
    t2, _, s2 = westrum_smooth()
    sel = t2 >= 10
    compare.export_literature(
        'westrum1961_ceo2_entropy', westrum_ref,
        'Entropy of CeO2 from 10 to 300 K, per mol of CeO2, from Table II of'
        ' the publication, the integral of their smoothed heat capacity'
        ' (Debye T^3 law below 5 K), converted from cal/(K mol) with the'
        ' thermochemical calorie of 4.184 J. Stated probable error below'
        ' 0.1% above 100 K.', 'entropy',
        [ { 'temperatures_K' : t2[sel].tolist(),
            's_J_per_K_mol' : g4( s2[sel] ) } ] )
    Tk = np.linspace( 300.0, 1500.0, 25 )
    k = konings()
    compare.export_literature(
        'konings2014_ceo2_entropy', konings_ref,
        'Entropy of crystalline CeO2 per mol of CeO2 from 300 to 1500 K, from'
        ' the selected entropy at 298.15 K'
        f' ({k["S298"][0]:g}({100 * k["S298"][1]:.0f}) J/(K mol), from'
        ' Westrum and Beale 1961) and the integral of the selected heat'
        ' capacity equation of section 3.2 of the publication (an evaluation'
        ' of measured enthalpy increments, so shown as calculated).',
        'entropy',
        [ { 'temperatures_K' : Tk.tolist(),
            's_J_per_K_mol' : g4( konings_entropy( Tk ) ) } ],
        calculated = True )

def export_msd():
    a = artini()
    y = yashima()
    for el in elements:
        compare.export_literature(
            f'artini2015_ceo2_{el.lower()}', artini_ref,
            f'Mean squared displacement Uiso of {el} in undoped CeO2 from a'
            ' Rietveld refinement of synchrotron X-ray powder diffraction'
            ' (0.74923 Aa, capillary in transmission, 295 K), as given in'
            ' COD 4343161. No absorption correction is given in the CIF.',
            'msd', [ { 'temperatures_K' : [ 295.0 ],
                       'msd_AA2' : [ a[el][0] ],
                       'msd_err_AA2' : [ a[el][1] ] } ] )
    extra = { 'Ce' : '', 'O' : (
        ' O was refined on two sites, 8c and 32f (about 5% of the O atoms at'
        ' 40 C), with one B for both.' ) }
    for el in elements:
        compare.export_literature(
            f'yashima2006_ceo2_{el.lower()}', yashima_ref,
            f'Isotropic temperature factor B of {el} in CeO2 from 313 to'
            ' 1770 K, from Rietveld refinements of neutron powder diffraction'
            ' (HERMES, 1.8207 Aa) in air, Table 1 of the publication.'
            + extra[el], 'debye_waller_b',
            [ { 'temperatures_K' : [ round( t, 2 ) for t, _, _ in y ],
                'b_AA2' : [ b[el][0] for _, b, _ in y ],
                'b_err_AA2' : [ b[el][1] for _, b, _ in y ] } ] )

def export_dispersion():
    compare.export_literature(
        'khanolkar2026_ceo2_gamma', khanolkar_ref,
        'Energy of the Raman active T2g mode at the zone centre of a CeO2'
        ' single crystal (flux grown) at room temperature, "approximately'
        ' 465 cm-1" in the text of the publication, converted to meV'
        ' (taken as 293 K).', 'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : 'Gamma', 'branch' : 'T2g',
            'xi' : [ 0.0 ], 'energy_meV' : [ round( raman(), 2 ) ],
            'method' : 'Raman' } ] )
    c = clausen()
    compare.export_literature(
        'clausen1987_ceo2_gamma', clausen_ref,
        'Energies of the transverse and longitudinal optical modes at the'
        ' zone centre of CeO2 of the shell model which the authors fitted to'
        ' their phonon dispersion measured by inelastic neutron scattering on'
        ' a single crystal at 293 K (Table 1 of the publication). The'
        ' measured branches are shown in a figure only.', 'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : 'Gamma', 'branch' : br,
            'xi' : [ 0.0 ], 'energy_meV' : [ c[k] ] }
          for br, k in ( ( 'TO', 'omega_TO' ), ( 'LO', 'omega_LO' ) ) ],
        calculated = True )
    compare.export_literature(
        'clausen1987_ceo2_sound', clausen_ref,
        'Sound velocities of CeO2 from the elastic constants of the shell'
        ' model which the authors fitted to their phonon dispersion measured'
        ' by inelastic neutron scattering at 293 K (Table 1 of the'
        f' publication, c11, c12, c44 = {c["c11"]:g}, {c["c12"]:g},'
        f' {c["c44"]:g} GPa), as v = sqrt(C/rho) with a density of'
        f' {density():.3f} g/cm^3, along [100], [110] and [111], one series'
        ' per wave, with the polarisation of the transverse waves along'
        ' [110] in its label.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : br,
            'velocity_m_per_s' : round( velocity( combo, div ) ) }
          for d, br, _, combo, div in sound_waves ], calculated = True )
    bm = branches( 'mp' )
    compare.export_literature(
        'materialsproject_mp20194_ceo2', mp_ref,
        'Phonon branches of CeO2 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        f' term from Born charges), entry mp-20194, {mp_url}, the same'
        ' calculation as the phonon'
        ' spectra of CeO2_sg225_CeriumOxide.ncmat, along (xi,0,0)'
        ' (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi) (Gamma-L) in units'
        ' of 2 pi/a of the cubic cell, xi in steps of 0.01, one series per'
        ' branch, followed through crossings by the overlap of the'
        ' eigenvectors at neighbouring wave vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : bm[d]['xi'], 'frequency_THz' : yv }
          for d in directions for yv in bm[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    b = branches()
    compare.export_literature(
        'togo_phonondb_mp20194_ceo2', togo_ref,
        'Phonon branches of CeO2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-20194, {phonondb_url}, the same'
        ' calculation as the phonon spectra of'
        ' CeO2_sg225_CeriumOxide_phonondb.ncmat, along (xi,0,0) (Gamma-X),'
        ' (xi,xi,0) (Gamma-K-X) and (xi,xi,xi)'
        ' (Gamma-L) in units of 2 pi/a of the cubic cell, xi in steps of'
        ' 0.01, one series per branch, followed through crossings by the'
        ' overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion',
        [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : yv }
          for d in directions for yv in b[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )

validation = """\
# Validation of CeO2_sg225_CeriumOxide.ncmat against the measured heat
# capacity and entropy, the displacements of Ce and O from diffraction,
# and the measured Raman energy, with a shell model fitted to the
# measured phonon dispersion.

[[datafile]]
file = "CeO2_sg225_CeriumOxide_phonondb.ncmat"
label = "phonondb (PBEsol)"
reason = "{reason_pdb}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 2
xmax = 150

[[plot.data]]
literature = "westrum1961_ceo2"
divide_by = 3
gamma = [0, 0]
note = "powder"

[[plot.data]]
literature = "morrison2019_ceo2_t3"
divide_by = 3
gamma = [0, 0]
note = "T^3 law fitted below 10 K"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 10
xmax = 1500

[[plot.data]]
literature = "westrum1961_ceo2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "konings2014_ceo2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ce"
cfg = [""]
comment = "{c_ce}"
xmin = 5
xmax = 1800

[[plot.data]]
literature = "artini2015_ceo2_ce"
element = "Ce"

[[plot.data]]
literature = "yashima2006_ceo2_ce"
element = "Ce"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "{c_o}"
xmin = 5
xmax = 1800

[[plot.data]]
literature = "artini2015_ceo2_o"
element = "O"

[[plot.data]]
literature = "yashima2006_ceo2_o"
element = "O"
note = "two O sites"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "{no_vdos}"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "khanolkar2026_ceo2_gamma"

[[plot.data]]
literature = "clausen1987_ceo2_gamma"
branch_reason = "The TO and LO energies at the zone centre as named in Table 1 \
of the publication."

[[plot.data]]
literature = "clausen1987_ceo2_sound"
branch_reason = "Longitudinal (LA) and transverse (TA) sound waves along each \
direction, with the polarisation of the transverse waves along [110] in the \
label, from the elastic constants of Table 1 of the publication."

[[plot.data]]
literature = "materialsproject_mp20194_ceo2"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp20194_ceo2"
line = true
line_reason = "{line_reason_pdb}"
vdos_of_datafile = "CeO2_sg225_CeriumOxide_phonondb.ncmat"
"""

def pc( x, digits = 0 ):
    t = f'{100 * x:+.{digits}f}%'
    return t[1:] if float( t[:-1] ) == 0 else t

def numbers():
    # The numbers of the comments of the validation plots, for the proposed
    # file (new, Materials Project) and phonondb (pdb).
    T, cp = westrum()
    t2, _, s2 = westrum_smooth()
    th = morrison_theta()
    a = artini()
    y = yashima()
    ty = np.array( [ t for t, _, _ in y ] )
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'pdb' ), dyn(), strict = True ):
        def r( t, f = f ):
            i = int( np.argmin( abs( T - t ) ) )
            return 3 * compare.cv_file( f, [ T[i] ] )[0] / cp[i] - 1
        m = { e : [] for e in elements }
        for t in ty:
            v = review.msd_at( f, t )
            for e in elements:
                m[e].append( v[e] )
        fit = {}
        for e in elements:
            u = np.array( [ b[e][0] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
            du = np.array( [ b[e][1] for _, b, _ in y ] ) / ( 8 * np.pi**2 )
            fit[e] = ( u[0] / m[e][0], fit_line( np.array( m[e] ), u, du ) )
        n[key] = {
            'm5' : 3 * compare.cv_file( f, [ 5.0 ] )[0]
            / debye_t3( 5.0, th ) - 1,
            'th5' : debye_low( f ),
            'cv14' : r( 14.38 ), 'cv21' : r( 21.10 ), 'cv30' : r( 30.37 ),
            'cv52' : r( 51.65 ), 'cv102' : r( 101.64 ), 'cv148' : r( 147.95 ),
            's' : { t : 3 * compare.entropy_file( f, [ t ] )[0]
                    / float( np.interp( t, t2, s2 ) ) - 1
                    for t in ( 20.0, 50.0, 100.0, 298.15 ) },
            'sk' : { t : 3 * compare.entropy_file( f, [ t ] )[0]
                     / float( konings_entropy( t ) ) - 1
                     for t in ( 500.0, 1000.0, 1500.0 ) },
            'artini' : { e : review.msd_at( f, 295 )[e] / a[e][0] - 1
                         for e in elements },
            'yashima' : fit }
    return n

def fit_line( c, u, du ):
    # Weighted fit of u = a + b c: (a, esd, b, esd), esd scaled by the
    # reduced chi2 if above 1.
    w = 1 / du**2
    A = np.c_[ np.ones_like( c ), c ]
    cov = np.linalg.inv( A.T @ ( w[:, None] * A ) )
    p = cov @ A.T @ ( w * u )
    chi2 = float( ( w * ( u - A @ p )**2 ).sum() / ( len( u ) - 2 ) )
    e = np.sqrt( np.diag( cov ) * max( chi2, 1.0 ) )
    return float( p[0] ), float( e[0] ), float( p[1] ), float( e[1] )

def esd( v, e, digits ):
    return f'{v:.{digits}f}({round( e * 10**digits ):.0f})'

def comments():
    n = numbers()
    p, q = n['new'], n['pdb']
    th = morrison_theta()
    tt, ct, _ = westrum_smooth()
    d = cp_minus_cv( tt, ct ) / ct
    d150 = float( np.interp( 150.0, tt, d ) )
    d298 = float( np.interp( 298.15, tt, d ) )
    a = artini()
    ph, mp = phonondb(), phonondb( 'mp' )
    c = clausen()
    ds = { key : sound_ratios( key ) for key in ( 'phonondb', 'mp' ) }
    ge = { key : gamma_energies( key ) for key in ( 'phonondb', 'mp' ) }
    k = konings()

    def rng( x ):
        return f'{pc( min( x ), 0 )} to {pc( max( x ), 0 )}'
    m_new, m_pdb = ( review.msd_at( f, 293.15 ) for _, f in dyn()[1:] )
    dm = max( abs( m_pdb[e] / m_new[e] - 1 ) for e in elements )
    reason_pdb = (
        'VDOS from the phonondb calculation mp-20194 (PBEsol, with Born'
        f' charges, a = {ph["cell"]:.3f} Aa). Heat capacity'
        f' {pc( q["m5"], 1 )} from the T^3 law of Morrison et al. (2019) at'
        ' 5 K, '
        + ( 'beyond' if abs( q['m5'] ) > 0.05 else 'within' ) +
        ' its uncertainty of 5%, where CeO2_sg225_CeriumOxide.ncmat is'
        f' {pc( p["m5"], 1 )}. Elsewhere the two agree within the'
        ' uncertainties of the measurements:'
        f' {pc( q["cv30"], 1 )} at 30 K and {pc( q["cv102"], 1 )} at 102 K'
        ' from Westrum and Beale (1961)'
        f' (CeO2_sg225_CeriumOxide.ncmat {pc( p["cv30"], 1 )} and'
        f' {pc( p["cv102"], 1 )}), entropy at 298 K'
        f' {pc( q["s"][298.15], 1 )} ({pc( p["s"][298.15], 1 )}),'
        f' displacements within {100 * dm:.1f}% of those of'
        ' CeO2_sg225_CeriumOxide.ncmat, Raman energy'
        f' {pc( ge["phonondb"]["Raman"] / raman() - 1, 1 )}'
        f' ({pc( ge["mp"]["Raman"] / raman() - 1, 1 )}), sound'
        f' velocities {rng( ds["phonondb"] )} from those of the shell model'
        f' of Clausen et al. 1987 ({rng( ds["mp"] )}).' )
    c_cp = (
        'Heat capacity of a powder from 4.8 to 302 K (Westrum and Beale'
        ' 1961) and the T^3 law with a Debye temperature of'
        f' {th:g} K which Morrison et al. (2019) fitted to their measurements'
        ' on sintered CeO2 below 10 K. CeO2_sg225_CeriumOxide.ncmat is'
        f' {pc( p["m5"] )} from that law at 5 K (Debye temperature'
        f' {p["th5"]:.0f} K), and {pc( p["cv21"], 1 )} at 21 K,'
        f' {pc( p["cv30"], 1 )} at 30 K, {pc( p["cv52"], 1 )} at 52 K,'
        f' {pc( p["cv102"], 1 )} at 102 K and {pc( p["cv148"], 1 )} at'
        ' 148 K from Westrum and Beale: its phonons above the acoustic'
        ' range are a few per cent too soft, in line with its Raman energy.'
        ' The curves of phonondb give'
        f' {pc( q["m5"] )}, {pc( q["cv21"], 1 )}, {pc( q["cv30"], 1 )},'
        f' {pc( q["cv52"], 1 )}, {pc( q["cv102"], 1 )} and'
        f' {pc( q["cv148"], 1 )}. Below 15 K the values of Westrum and Beale'
        ' lie above the T^3 law of Morrison et al.'
        f' (CeO2_sg225_CeriumOxide.ncmat is {pc( p["cv14"] )} from them at'
        ' 14 K). The difference between Cp and the harmonic Cv, from the'
        ' thermal expansion and the bulk modulus, is'
        f' {100 * d150:.1f}% at 150 K and {100 * d298:.1f}% at 298 K,'
        ' so the plot ends at 150 K.' )
    c_s = (
        'Entropy from the heat capacity of Westrum and Beale (1961) up to'
        f' 300 K, and from {k["S298"][0]:g} J/(K mol) at 298.15 K and the'
        ' heat capacity equation of the evaluation of Konings et al. (2014)'
        ' above. CeO2_sg225_CeriumOxide.ncmat is'
        f' {pc( p["s"][50.0], 1 )} at 50 K, {pc( p["s"][100.0], 1 )} at'
        f' 100 K and {pc( p["s"][298.15], 1 )} at 298 K from Westrum and'
        f' Beale, {pc( p["sk"][500.0], 1 )} at 500 K,'
        f' {pc( p["sk"][1000.0], 1 )} at 1000 K and'
        f' {pc( p["sk"][1500.0], 1 )} at 1500 K from Konings et al., the'
        f' curves of phonondb {pc( q["s"][298.15], 1 )} at'
        f' 298 K. A harmonic entropy above the measured one means phonon'
        ' energies too low. At high temperatures the measured entropy also'
        ' holds thermal expansion and anharmonicity, which the harmonic'
        ' curves lack.' )

    dg = { 'Ce' : 5, 'O' : 4 }

    def c_msd( el ):
        r, ( a0, ae, b0, be ) = p['yashima'][el]
        return (
            'Synchrotron X-ray powder diffraction at 295 K (Artini et al.'
            f' 2015, {esd( a[el][0], a[el][1], dg[el] )} Aa^2) and neutron'
            ' powder'
            ' diffraction from 313 to 1770 K (Yashima et al. 2006).'
            f' CeO2_sg225_CeriumOxide.ncmat is {pc( p["artini"][el] )} from'
            ' the first, the curves of phonondb'
            f' {pc( q["artini"][el] )}. At 313 K the neutron value is'
            f' {r:.2f} times that of CeO2_sg225_CeriumOxide.ncmat, and a'
            ' straight line through the neutron values against those of'
            f' the file has a slope of {esd( b0, be, 2 )} and an offset of'
            f' {esd( a0, ae, 4 )} Aa^2.' )
    dlow = max( abs( p[k] ) for k in ( 'cv21', 'cv30', 'cv52' ) )
    c_ce = c_msd( 'Ce' ) + (
        f' The heat capacity of the file is within {100 * dlow:.0f}% of the'
        ' measured one from 21 to 52 K, where the low energy phonons that'
        ' dominate the displacements count most, which leaves no room for'
        ' phonons soft enough to double them. A slope above 1 is expected'
        ' from thermal expansion and anharmonicity, which the harmonic'
        ' curves lack.' )
    g2 = float( rows( 'yashima2006_table1.csv' )[0]['g_O2'].split( '(' )[0] )
    bt = butt()
    bb = { k : bbar( f ) for k, f in zip( ( 'old', 'new', 'pdb' ),
                                          ( lf for _, lf in dyn() ),
                                          strict = True ) }
    c_butt = (
        ' Butt et al. 1993 recommend a mass weighted mean B of'
        f' {bt[0]:.2f}({100 * bt[1]:.0f}) Aa^2 at 293 K for CeO2 (from one'
        ' study, Suryanarayana and Sadanandam 1976, with no values per'
        f' element), {bt[0] / bb["new"]:.2f} times that of'
        f' CeO2_sg225_CeriumOxide.ncmat ({bb["new"]:.3f} Aa^2).' )
    c_ce += c_butt
    c_o = c_msd( 'O' ) + (
        ' Yashima et al. refined O on two sites, with'
        f' {32 * g2 / 8:.0%} of the O atoms displaced along <111> from the'
        ' fluorite site at 40 C.' ) + c_butt
    no_vdos = ( 'No measured phonon spectrum of CeO2 was found.' )
    c_disp = (
        'Raman energy of the T2g mode of a single crystal at room temperature'
        f' (Khanolkar et al. 2026, 465 cm-1 or {raman():.2f} meV, as found'
        ' by Morrison et al. 2019 for their samples), and the TO and LO'
        ' energies and sound velocities of the shell model which Clausen et'
        ' al. (1987) fitted to the phonon dispersion they measured by'
        ' inelastic neutron scattering at 293 K (shown in a figure only),'
        ' against the branches of the Materials Project (a ='
        f' {mp["cell"]:.3f} Aa), from which the phonon spectra of'
        ' CeO2_sg225_CeriumOxide.ncmat come, and of phonondb (PBEsol, a ='
        f' {ph["cell"]:.3f} Aa). The Materials Project gives the Raman'
        f' energy {pc( ge["mp"]["Raman"] / raman() - 1, 1 )} from the'
        ' measured one, and the TO energy'
        f' {pc( ge["mp"]["TO"] / c["omega_TO"] - 1, 1 )} and the sound'
        f' velocities {rng( ds["mp"] )} from those of the model, phonondb'
        f' {pc( ge["phonondb"]["Raman"] / raman() - 1, 1 )},'
        f' {pc( ge["phonondb"]["TO"] / c["omega_TO"] - 1, 1 )} and'
        f' {rng( ds["phonondb"] )}. The LO energy of the model'
        f' ({c["omega_LO"]:g} meV) is not a measurement: Clausen et al. had'
        ' no reliable LO energy at the zone centre, fitted only the TO and'
        ' Raman energies among the optical data, and show no measured'
        ' points on the upper LO branch, so it tests nothing (both'
        f' calculations give {ge["mp"]["LO"]:.1f} meV). The Debye'
        ' temperature at 0 K of'
        f' the elastic constants of the model is {debye0_elastic():.0f} K,'
        ' that of the sound velocities of the Materials Project'
        f' {mp["debye0"]:.0f} K (phonondb {ph["debye0"]:.0f} K), and that of'
        f' the measured heat capacity below 10 K {th:g} K.' )

    def line_reason( key ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap (phonopy): the largest second'
                 f' difference along a branch is {dmax:.2f} THz, and the'
                 ' curves were checked by eye.' )
    return { 'reason_pdb' : reason_pdb, 'c_cp' : c_cp, 'c_s' : c_s,
             'c_ce' : c_ce, 'c_o' : c_o, 'no_vdos' : no_vdos,
             'c_disp' : c_disp, 'line_reason' : line_reason( 'mp' ),
             'line_reason_pdb' : line_reason( 'phonondb' ) }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the phonondb curves.
    cm = comments()
    for v in cm.values():
        print( v, '\n' )
    compare.export_validation( fn, validation.format( **cm ) )
    compare.export_datafile( fn_pdb )
    export_thermo()
    export_msd()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_entropy()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
