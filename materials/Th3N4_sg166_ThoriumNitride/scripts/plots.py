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
# VDOS curves (of the data file of NCrystal 4.4.6, of phonondb with Born
# charges and of the Materials Project), phonon branches of the three force
# constant sets, msd and the overall displacement of Bowman and Arnold 1971,
# heat capacity and entropy against Konings et al. 2010, Rand 1975 and the
# calorimetry of Ono et al. 1973, and total cross sections of the data file
# and the proposed one. Also the files for ncrystal-datalib (validation
# plots, the data of Konings et al., Rand and Ono et al., the candidate
# data file).

import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, measured

from ncdataprep import compare, matutils, plots

elements = ( 'Th', 'N' )
NAT = 7 # atoms per formula unit
CAL = 4.184
T_REF = 298.15

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file (phonondb with Born charges)',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    out = matutils.subdir( 'output' )
    return ( ( compare.old( 'phonondb 2018 without Born charges, OCLIMAX'
                            ' (Ramic)' ), files()[0][1] ),
             ( compare.proposed( 'phonondb mp-467 (PBEsol, with Born'
                                 ' charges)' ), out / fn ),
             ( compare.candidate( 'Materials Project mp-467 (pheasy)' ),
               out / fn_mp ) )

def phonons_json():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def ono_table( measured_range = True ):
    # Table 1 of Ono et al. 1973: T, Cp and S (J/(K mol Th3N4)), by default
    # only the rows within the measured range of Cp.
    o = measured()['ono1973']
    T = np.asarray( o['table1_T_K'], dtype = float )
    sel = ( np.isin( T, T[ ( T - o['tmin_K'] ) * ( T - o['tmax_K'] ) <= 0 ] )
            if measured_range else np.ones( len( T ), dtype = bool ) )
    return ( T[sel], CAL * np.asarray( o['table1_cp_cal'] )[sel],
             CAL * np.asarray( o['table1_S_cal'] )[sel] )

def ono_temperatures():
    return ono_table()[0]

def ono_cp( T ):
    # Cp (J/(K mol Th3N4)) of Table 1 of Ono et al. 1973 at its temperatures.
    Tt, cp, _ = ono_table( False )
    return np.array( [ cp[list( Tt ).index( x )] for x in T ] )

def rand_cp( T ):
    # Cp (J/(K mol Th3N4)) estimated by Rand 1975.
    r = measured()['rand1975']
    T = np.asarray( T, dtype = float )
    return r['cp_a'] / T**2 + r['cp_b'] + r['cp_c'] * T

def rand_temperatures():
    return np.array( [ T_REF, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0,
                       1000.0 ] )

def expansion():
    # Volume expansion near room temperature (1/K) from the lattice
    # parameters of Benz and Balog 1971 (Table 6 of Peterson and Curtis
    # 1973), bulk modulus (Reuss, Pa) of the elastic tensor of mp-467 and
    # molar volume (m^3 per mol Th3N4, 3 formula units per hexagonal cell) of
    # the data file.
    b = measured()['benz_balog1971']
    dt = b['t_C'][1] - b['t_C'][0]
    beta = ( 2 * ( b['a_AA'][1] / b['a_AA'][0] - 1 )
             + ( b['c_AA'][1] / b['c_AA'][0] - 1 ) ) / dt
    k = json.loads( ( matutils.subdir( 'input' ) / 'mp-467_elasticity.json' )
                    .read_text() )['bulk_modulus_GPa']['reuss'] * 1e9
    info = NC.createInfo( str( files()[0][1] ) )
    vm = info.structure_info['volume'] * 1e-30 * 6.02214076e23 / 3
    return beta, k, vm

def cp_minus_cv( T ):
    # Estimate of Cp - Cv = T V beta^2 K (J/(K mol Th3N4)), see the README.
    beta, k, vm = expansion()
    return np.asarray( T, dtype = float ) * vm * beta**2 * k

def volume_shift():
    # Estimated change of the harmonic entropy at 298.15 K of the proposed
    # curves (J/(K mol Th3N4)) from the cell of phonondb to the measured one:
    # dS = Cv gamma dlnV (S depends on the phonon energies E as a function of
    # T/E, so dS/dlnE = -Cv), with the thermodynamic Grueneisen parameter
    # gamma = beta K V / Cv. Returns gamma, the relative volume of the cell of
    # phonondb and dS.
    beta, k, vm = expansion()
    cv = NAT * compare.cv_file( files()[1][1], [ T_REF ] )[0]
    gamma = beta * k * vm / cv
    vdft = abs( np.linalg.det( phonons_json()['phonondb']['cell'] ) )
    vexp = NC.createInfo( str( files()[0][1] ) ).structure_info['volume']
    return gamma, vdft / vexp - 1, cv * gamma * np.log( vexp / vdft )

def low_weight( f, el, emax = 0.005 ):
    # Fraction of the VDOS of element el of data file f below emax (eV), with
    # the E^2 law below the first point.
    E, g = compare.full_vdos( f, el )
    Ef = np.union1d( E, [ emax ] )
    sel = Ef <= emax
    return float( np.trapezoid( np.interp( Ef, E, g )[sel], Ef[sel] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def overall_b( m ):
    # Overall B (Aa^2) of a structure refinement with one B for all atoms,
    # approximated by the mean of 8 pi^2 msd weighted by b^2 and the number
    # of atoms per formula unit.
    w = { 'Th' : 3 * 10.31**2, 'N' : 4 * 9.36**2 }
    return 8 * np.pi**2 * sum( w[e] * m[e] for e in elements ) / sum(
        w.values() )

def pct( x ):
    return f'{100 * x:.1f}%'

def signed( xs ):
    s = [ f'{100 * x:+.1f}%' for x in xs ]
    return ', '.join( s[:-1] ) + ' and ' + s[-1]

def structures():
    inp = matutils.subdir( 'input' )
    f0 = files()[0][1]
    m = NC.load( f'{f0};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    return [ ( 'data file (Bowman and Arnold 1971, COD 2107066)', m, '-' ),
             ( 'COD 2310341', cif( 'cod_2310341.cif' ), ':' ),
             ( 'mp-467 (DFT)', cif( 'mp-467.cif' ), '--' ) ]

def bragg_diff( m1, m2, wl ):
    x1, x2 = m1.scatter.xsect( wl = wl ), m2.scatter.xsect( wl = wl )
    sel = x1 > 0.01 * x1.mean()
    r = np.abs( x2[sel] / x1[sel] - 1 )
    return float( r.mean() ), float( r.max() )

def at_cell( comp ):
    # A composer with its cell replaced by that of the data file (fractional
    # positions kept), loaded for Bragg diffraction at 293.15 K: for the
    # effect of the positions alone.
    from produce import a, c
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    return comp.load( 'temp=293.15K;comp=bragg' )

def position_effects():
    import NCrystal.cifutils as ncc
    f0 = files()[0][1]
    info = NC.createInfo( str( f0 ) )
    ref = NC.load( f'{f0};temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 8.0, 3001 )
    out = {}
    for k, n in ( ( 'COD 2310341', 'cod_2310341.cif' ),
                  ( 'mp-467', 'mp-467.cif' ) ):
        c = ncc.CIFLoader( ncc.CIFSource( matutils.subdir( 'input' ) / n ),
                           quiet = True ).create_ncmat_composer()
        c.transfer_dyninfo_objects( info, strict = True )
        out[k] = bragg_diff( ref, at_cell( c ), wl )
    return out

def plot_structures( plt ):
    curves = structures()
    wl = np.linspace( 0.5, 8.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    for lbl, x, _ in curves:
        si = x.info.structure_info
        print( f'{lbl}: a {si["a"]:.4f}, c {si["c"]:.4f} Aa, volume'
               f' {si["volume"]:.2f} Aa^3, density {x.info.density:.4f}' )
    for k, ( md, mx ) in position_effects().items():
        print( f'Bragg cross section with the positions of {k} against'
               f' those of the data file (same cell): mean'
               f' {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_title( 'Th3N4 at 293.15 K (dynamics of the data file),'
                  ' structures compared', fontsize = 9 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def uij_effect():
    # Mean and largest relative difference of the Bragg cross sections at
    # 293.15 K of the proposed file with and without its uij.
    f = files()[1][1]
    comp = NC.NCMATComposer( str( f ) )
    from produce import sites
    comp.set_atomsites( [ ( lbl[:-1], *p ) for lbl, p in sites.items() ] )
    wl = np.linspace( 0.5, 8.0, 3001 )
    return bragg_diff( comp.load( 'temp=293.15K;comp=bragg' ),
                       NC.load( f'{f};temp=293.15K;comp=bragg' ), wl )

def check_uij():
    from produce import sites
    ph = phonons_json()['phonondb']
    f = files()[1][1]
    s = [ ( lbl[:-1], p, ph['sites'][lbl]['uij'] )
          for lbl, p in sites.items() ]
    # Hall number 458: R-3m, hexagonal axes.
    return compare.check_uij( f, s, 458 )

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
    axs[1].set_xlim( 0, 85 )
    # Low energies, as E^-2 g(E), which sets the low temperature heat
    # capacity and entropy:
    fig2, axs2 = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                               layout = 'constrained' )
    for ax, el in zip( axs2, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            sel = ( E > 0 ) & ( E < 0.02 )
            ax.plot( 1e3 * E[sel], 1e-9 * g[sel] / E[sel]**2, label = lbl,
                     **st )
        ax.set_ylabel( 'VDOS / E^2 [1/meV^3]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs2[0].legend( frameon = False, fontsize = 7 )
    axs2[1].set_xlabel( 'Energy [meV]' )
    axs2[1].set_xlim( 0, 20 )
    plots.save( fig, 'vdos.svg' )
    plots.save( fig2, 'vdos_low.svg' )

def plot_branches( plt ):
    d = phonons_json()
    keys = ( ( 'phonondb', 'phonondb, with Born charges (proposed)' ),
             ( 'phonondb_without_nac', 'phonondb, without Born charges'
               ' (source of NCrystal 4.4.6)' ),
             ( 'mp', 'Materials Project (pheasy)' ) )
    dirs = list( d['phonondb']['bands'] )
    fig, axs = plt.subplots( 1, len( dirs ), figsize = ( 6.4, 4.2 ),
                             sharey = True, layout = 'constrained' )
    for i, ( k, lbl ) in enumerate( keys ):
        for ax, dr in zip( axs, dirs, strict = True ):
            b = d[k]['bands'][dr]
            e = np.asarray( b['energy_meV'] ).T
            for j in range( e.shape[1] ):
                ax.plot( b['xi'], e[:, j], color = f'C{i}', lw = 0.7,
                         ls = ( '-', '--', ':' )[i],
                         label = lbl if ( j == 0 and dr == dirs[0] )
                         else None )
            ax.set_title( dr, fontsize = 8 )
            ax.axhline( 0, color = 'k', lw = 0.5 )
            ax.set_xlim( 0, max( b['xi'] ) )
    axs[0].set_ylabel( 'Energy [meV] (imaginary as negative)' )
    for ax in axs:
        ax.set_xlabel( 'reduced wave vector' )
    fig.legend( loc = 'outside lower center', ncols = 1, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'branches.svg' )

def plot_msd( plt ):
    b = measured()['bowman1971']
    T = np.linspace( 5, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    sty = compare.styles( [ lb for lb, _ in vf ] )
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained' )
    for k, el in enumerate( elements ):
        ax = axs[k]
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if k == 0
                     else None, **st )
        ax.set_title( f'msd {el}', loc = 'left', fontsize = 8 )
        ax.set_ylim( 0, None )
    ax = axs[2]
    for m, st in zip( msd, sty, strict = True ):
        ax.plot( T, [ overall_b( x ) for x in m ], **st )
    ax.errorbar( [ 293 ], [ b['B_AA2'] ], b['B_err_AA2'], fmt = 'o', ms = 3,
                 color = 'k', label = compare.measured(
                     'overall B, Bowman and Arnold 1971 (neutrons, 293 K'
                     ' assumed)' ) )
    ax.set_title( 'overall B [Aa^2]', loc = 'left', fontsize = 8 )
    ax.set_ylim( 0, None )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def thermo_numbers():
    # Harmonic Cv against Cp (Ono, Rand) and harmonic entropies at 298.15 K
    # of the three VDOS sets.
    out = {}
    To = ono_temperatures()
    Tr = rand_temperatures()
    for lbl, f in vdos_files():
        out[lbl] = {
            's298' : NAT * compare.entropy_file( f, [ T_REF ] )[0],
            'cv_ono' : NAT * compare.cv_file( f, To ) / ono_cp( To ) - 1,
            'cv_rand' : NAT * compare.cv_file( f, Tr ) / rand_cp( Tr ) - 1,
            'cv_low' : NAT * compare.cv_file( f, [ 10, 20, 50, 100 ] ) }
    return out

def plot_thermo( plt ):
    r = measured()['konings2010']
    vf = vdos_files()
    sty = compare.styles( [ lb for lb, _ in vf ] )
    Tc = np.linspace( 5, 1000, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vf, sty, strict = True ):
        axs[0].plot( Tc, NAT * compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( Tc, NAT * compare.entropy_file( f, Tc ), label = lbl,
                     **st )
    Tr = np.linspace( T_REF, 1000, 50 )
    axs[0].plot( Tr, rand_cp( Tr ), 'k:', lw = 1,
                 label = 'Cp, Rand 1975 (estimate)' )
    axs[0].plot( Tr, rand_cp( Tr ) - cp_minus_cv( Tr ), color = '0.5',
                 lw = 0.8, ls = '-.',
                 label = 'Rand 1975 minus estimated Cp-Cv' )
    To = ono_temperatures()
    axs[0].plot( To, ono_cp( To ), 'ko', ms = 3,
                 label = compare.measured( 'Cp, Ono et al. 1973 (Table 1)' ) )
    axs[1].errorbar( [ T_REF ], [ r['S298_J_per_K_mol'] ],
                     [ r['S298_err_J_per_K_mol'] ], fmt = 's', ms = 3,
                     color = 'k', label = 'S(298.15 K), Konings et al. 2010' )
    Ts, _, So = ono_table( False )
    axs[1].plot( Ts, So, 'k^', ms = 3, mfc = 'none',
                 label = 'S, Ono et al. 1973 (from formation data)' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol Th3N4)]' )
    axs[1].set_ylabel( 'Entropy\n[J/(K mol Th3N4)]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1000 )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].legend( frameon = False, fontsize = 6 )
    # inset of the entropy near 298.15 K
    ins = axs[1].inset_axes( [ 0.58, 0.08, 0.38, 0.4 ] )
    Ti = np.linspace( 250, 350, 21 )
    for ( _, f ), st in zip( vf, sty, strict = True ):
        ins.plot( Ti, NAT * compare.entropy_file( f, Ti ), **st )
    ins.errorbar( [ T_REF ], [ r['S298_J_per_K_mol'] ],
                  [ r['S298_err_J_per_K_mol'] ], fmt = 's', ms = 3,
                  color = 'k' )
    ins.plot( [ Ts[0] ], [ So[0] ], 'k^', ms = 3, mfc = 'none' )
    ins.tick_params( labelsize = 6 )
    plots.save( fig, 'thermo.svg' )
    to = ', '.join( f'{t:g}' for t in ono_temperatures() )
    for lbl, n in thermo_numbers().items():
        print( f'{lbl}: S(298.15K) {n["s298"]:.2f} J/(K mol Th3N4),'
               f' Cv/Cp(Ono)-1 at {to} K:'
               f' {", ".join( f"{100 * x:+.1f}%" for x in n["cv_ono"] )},'
               f' Cv/Cp(Rand)-1 at 298.15, 400, 500, 600 K:'
               f' {", ".join( f"{100 * x:+.1f}%" for x in n["cv_rand"][:4] )},'
               f' Cv at 10, 20, 50, 100 K:'
               f' {", ".join( f"{x:.2f}" for x in n["cv_low"] )}' )
    g, dv, ds = volume_shift()
    print( f'Cell of phonondb against the measured one: volume'
           f' {100 * dv:+.2f}%, Grueneisen parameter beta K V / Cv {g:.2f},'
           f' estimated harmonic entropy at 298.15 K at the measured volume'
           f' {ds:+.2f} J/(K mol Th3N4)' )
    print( 'Estimated Cp-Cv at 298.15, 500, 800 K:',
           ', '.join( f'{x:.2f}' for x in cp_minus_cv( [ T_REF, 500, 800 ] ) ),
           'J/(K mol Th3N4)' )

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 20 K, and the ratio of their parts other than Bragg diffraction.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '20K' ) ):
        rest = []
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            m = NC.load( f'{f};temp={t}' )
            tot = compare.total_xs( m, wl )
            rest.append( tot - NC.load( f'{f};temp={t};comp=coh_elas' )
                         .scatter.xsect( wl = wl ) )
            axs[0].plot( wl, tot, ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        r = rest[1] / rest[0] - 1
        axs[1].plot( wl, r, color = f'C{i}', lw = 1, label = t )
        inel = [ NC.load( f'{f};temp={t};comp=inelas' ).scatter.xsect(
            wl = [ 4.0, 10.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the inelastic cross section'
               f' at 4 and 10 Aa: {inel[1][0] / inel[0][0] - 1:+.3f},'
               f' {inel[1][1] / inel[0][1] - 1:+.3f}' )
        print( f'{t}: proposed/data file - 1 of the cross section without'
               f' Bragg diffraction: {r[0]:+.3f} at {wl[0]:g} Aa,'
               f' {r[np.searchsorted( wl, 4.0 )]:+.3f} at 4 Aa,'
               f' {r[-1]:+.3f} at {wl[-1]:g} Aa' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1,\nwithout Bragg diffraction' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def q( text ):
    return '"' + text.replace( '"', "'" ) + '"'

def validation():
    # Texts of the validation page, written for the proposed data file
    # (output/) as the data file of the material, with the curves of the
    # Materials Project as an alternative.
    r = measured()['konings2010']
    s298, se = r['S298_J_per_K_mol'], r['S298_err_J_per_K_mol']
    so298 = ono_table( False )[2][0]
    ds = compare.softening_file( vdos_files()[1][1], [ T_REF ],
                                 [ so298 / NAT ] )[0]
    n = thermo_numbers()
    vf = vdos_files()
    lo, lp, lm = vf[0][0], vf[1][0], vf[2][0]
    msd = [ msd_at( f, 293 ) for _, f in vf ]
    To = ono_temperatures()
    dcp = cp_minus_cv( [ T_REF, To[0], To[-1] ] )
    g, dv, dsv = volume_shift()
    spread = max( abs( n[lm]['cv_ono'] - n[lp]['cv_ono'] ).max(),
                  abs( n[lo]['cv_ono'] - n[lp]['cv_ono'] ).max() )
    dev = lambda s, ref: f'{100 * ( s / ref - 1 ):+.1f}%' # noqa: E731
    reason_mp = (
        'Same structure and kind of calculation, but with the VDOS and'
        ' shapes of the displacements from the force constants of the'
        ' phonons of mp-467 in the Materials Project (pheasy, with the'
        ' non-analytic term from its Born charges, no imaginary'
        ' frequencies). Its harmonic entropy at 298.15 K is'
        f' {n[lm]["s298"]:.2f} J/(K mol Th3N4) ({fn}: {n[lp]["s298"]:.2f},'
        f' Konings et al. 2010: {s298:.1f} +- {se:.1f}), its harmonic Cv at'
        f' 10, 20 and 50 K {n[lm]["cv_low"][0]:.2f},'
        f' {n[lm]["cv_low"][1]:.2f} and'
        f' {n[lm]["cv_low"][2]:.2f} J/(K mol Th3N4) ({fn}:'
        f' {n[lp]["cv_low"][0]:.2f}, {n[lp]["cv_low"][1]:.2f} and'
        f' {n[lp]["cv_low"][2]:.2f}), its mean squared displacements at 293 K'
        f' {msd[2]["Th"]:.5f} (Th) and {msd[2]["N"]:.5f} Aa^2 (N) ({fn}:'
        f' {msd[1]["Th"]:.5f} and {msd[1]["N"]:.5f} Aa^2).' )
    s_comment = (
        'Entropy of Th3N4 at 298.15 K recommended in the review of Konings'
        f' et al. (2010), {s298:.1f} +- {se:.1f} J/(K mol Th3N4), which'
        ' notes that low temperature heat capacities of Th3N4 were measured'
        ' but does not name the measurement behind the value, and the'
        ' entropies of Ono et al. (1973), from 298.15 to 900 K, whose value'
        f' at 298.15 K, {so298:.1f} J/(K mol Th3N4), is derived from the'
        ' measured Gibbs energy and enthalpy of formation (the higher'
        ' temperatures add their heat capacities). The harmonic entropy of'
        f' {fn} at 298.15 K is {n[lp]["s298"]:.2f} J/(K mol Th3N4),'
        f' {dev( n[lp]["s298"], s298 )} from the first and'
        f' {dev( n[lp]["s298"], so298 )} from the second. Thermal expansion'
        f' adds at most {dcp[0]:.1f} J/(K mol Th3N4) to the measured'
        ' entropy at 298.15 K. The phonon calculation is made at a cell'
        f' {-100 * dv:.1f}% smaller in volume than the measured one: at the'
        ' measured volume its harmonic entropy would be about'
        f' {dsv:.0f} J/(K mol Th3N4) higher (estimated with the'
        f' thermodynamic Grueneisen parameter, {g:.2f}), alike for the'
        ' phonons of the Materials Project. A harmonic entropy as low as'
        ' that of Ono et'
        ' al. would need phonon energies about'
        f' {100 * ds:.0f}% higher on'
        f' average than those of {fn}.' )
    cp_comment = (
        'Heat capacity of Ono et al. (1973) from adiabatic calorimetry'
        ' relative to ThO2 between 450 and 850 K on Th3N3.93 with less than'
        ' 2% ThO2 (the values of their table of thermal functions within'
        f' that range, {To[0]:g} to {To[-1]:g} K), and the heat capacity'
        ' estimated by Rand (1975), as given by Konings et al. (2010) (shown'
        f' on request). The harmonic Cv of {fn} is'
        f' {signed( n[lp]["cv_ono"][[0, -1]] )} from the Cp of Ono et al.'
        f' at {To[0]:g} and {To[-1]:g} K, and'
        f' {signed( n[lp]["cv_rand"][:3] )} from that of Rand at 298.15, 400'
        ' and 500 K. Thermal expansion (estimated with the expansion of the'
        ' lattice measured by Benz and Balog (1971), as given by Peterson'
        ' and Curtis (1973), and the bulk modulus of the Materials Project)'
        ' makes Cp'
        f' larger than Cv by about {dcp[0]:.1f}, {dcp[1]:.1f} and'
        f' {dcp[2]:.1f} J/(K mol Th3N4) at 298.15, {To[0]:g} and'
        f' {To[-1]:g} K, much less than the difference from the measurements'
        ' of Ono et al., which exceed the classical limit of the harmonic'
        f' heat capacity (174.6 J/(K mol Th3N4)). At these temperatures the'
        ' heat capacities of the phonon calculations differ by less than'
        f' {pct( spread )}, so this plot does not tell them apart.' )
    vdos_reason = ( 'No measured phonon spectra, phonon dispersions, Raman or'
                    ' infrared spectra of Th3N4 were found.' )
    return f"""# Validation of {fn} against the entropies of
# Konings et al. 2010 and Ono et al. 1973 and the heat capacity of Ono et
# al. 1973.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project phonons (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 900

[[plot.data]]
literature = "konings2010_th3n4_entropy"
divide_by = 7
gamma = [0, 0]

[[plot.data]]
literature = "ono1973_th3n4_entropy"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 900

[[plot.data]]
literature = "ono1973_th3n4"
divide_by = 7
gamma = [0, 0]

[[plot.data]]
literature = "rand1975_th3n4"
divide_by = 7
gamma = [0, 0]
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    k = measured()['konings2010']
    r = measured()['rand1975']
    kref = ref( [ 'R.J.M.Konings', 'L.R.Morss', 'J.Fuger' ],
                'Thermodynamic Properties of Actinides and Actinide'
                ' Compounds', 'The Chemistry of the Actinide and Transactinide'
                ' Elements (Springer, 2010), chapter 19', 2010,
                '10.1007/978-94-007-0211-0_19' )
    compare.export_literature(
        'konings2010_th3n4_entropy', kref, 'Entropy of Th3N4 at 298.15 K per'
        ' mol of Th3N4, recommended value of Table 19.34 of the review (not'
        ' marked as estimated). The caption names the IAEA reviews of'
        ' Chiotti et al. (1981) and Holley et al. (1984) as the source of the'
        ' values of the thorium compounds, and the text notes that low'
        ' temperature heat capacities of Th3N4 were measured, without naming'
        ' the measurement. An evaluation, so shown as calculated.',
        'entropy',
        [ { 'temperatures_K' : [ T_REF ],
            's_J_per_K_mol' : [ k['S298_J_per_K_mol'] ],
            's_err_J_per_K_mol' : [ k['S298_err_J_per_K_mol'] ] } ],
        calculated = True )
    T = np.array( [ T_REF, *np.arange( 300.0, r['cp_tmax_K'] + 1, 100.0 ) ] )
    compare.export_literature(
        'rand1975_th3n4', kref, 'Heat capacity Cp of Th3N4 per mol of Th3N4,'
        ' from the equation Cp = a/T^2 + b + c T of Table 19.35 of the review'
        ' (marked there as estimated, valid up to 2000 K), at 298.15 K and'
        f' from 300 to {r["cp_tmax_K"]:g} K in steps of 100 K. Values of'
        ' M.H.Rand, Atomic Energy Review, Special Issue 5 (IAEA, Vienna,'
        ' 1975), as given in the review. An estimate, so shown as'
        ' calculated.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ round( float( x ), 3 )
                                 for x in rand_cp( T ) ] } ],
        calculated = True )
    oref = ref( [ 'F.Ono', 'M.Kanno', 'T.Mukaibo' ], 'Heat capacity of'
                ' thorium nitrides from 450 to 850 K', 'Journal of Nuclear'
                ' Science and Technology 10 (1973) 391-395', 1973,
                '10.1080/18811248.1973.9733036' )
    sample = ( ' The sample was Th3N3.93 with less than 2% ThO2. Values'
               ' converted from cal with 1 cal = 4.184 J.' )
    To, cp, _ = ono_table()
    compare.export_literature(
        'ono1973_th3n4', oref, 'Heat capacity Cp of Th3N4 per mol of Th3N4,'
        ' from Table 1 of the publication (thermal functions, from the least'
        ' squares fit to the heat capacities measured between 450 and 850 K'
        ' by adiabatic calorimetry relative to ThO2), the rows within the'
        ' measured range only.' + sample, 'heat_capacity',
        [ { 'temperatures_K' : To.tolist(),
            'cp_J_per_K_mol' : [ round( float( x ), 2 ) for x in cp ] } ] )
    Ts, _, S = ono_table( False )
    compare.export_literature(
        'ono1973_th3n4_entropy', oref, 'Entropy of Th3N4 per mol of Th3N4,'
        ' from Table 1 of the publication, 298.15 to 900 K. The value at'
        ' 298.15 K is derived in the text from the Gibbs energy and enthalpy'
        ' of formation of Th3N4 and the entropies of Th and N2, not from'
        ' calorimetry, and the higher temperatures add the integral of their'
        ' heat capacity fit (measured from 450 to 850 K). Derived values, so'
        ' shown as calculated.' + sample, 'entropy',
        [ { 'temperatures_K' : Ts.tolist(),
            's_J_per_K_mol' : [ round( float( x ), 2 ) for x in S ] } ],
        calculated = True )

def main():
    plt = plots.plt()
    plot_structures( plt )
    md, mx = uij_effect()
    print( f'Bragg cross section of the proposed file with uij against'
           f' without: mean {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    print( 'check_uij (largest relative deviation of |F|^2):', check_uij() )
    plot_vdos( plt )
    for lbl, f in vdos_files():
        print( f'{lbl}: weight below 5 meV Th'
               f' {100 * low_weight( f, "Th" ):.2f}%, N'
               f' {100 * low_weight( f, "N" ):.2f}%' )
    plot_branches( plt )
    plot_msd( plt )
    for lbl, f in vdos_files():
        m = msd_at( f, 293 )
        print( f'{lbl}: msd at 293 K Th {m["Th"]:.5f}, N {m["N"]:.5f} Aa^2,'
               f' overall B {overall_b( m ):.3f} Aa^2' )
    plot_thermo( plt )
    plot_xs( plt )
    datalib()

if __name__ == '__main__':
    main()
