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
# VDOS curves (file, proposed from force constants, candidates), heat
# capacity against NIST-JANAF, heat capacity and entropy against the tables
# of Alcock et al. 1993 (with the phonon energies they imply), msd against
# Peng et al. 1996 and the model of Sears and Shelley 1991, and total cross
# sections (old and new file, and against EXFOR). Also the validation data
# for ncrystal-datalib.


import bvk
import NCrystal as NC
import numpy as np
import produce

from ncdataprep import compare, matutils, plots

fn = 'Ca_sg225.ncmat'
el = 'Ca'
janaf_table = 'Ca-002'
ttrans = 716.0
exfor_ak = '30467002'
exfor_rp = '23531002'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Tables 4-9
# and 4-10 (adopted Cp and S of alpha-Ca, J/(K mol), to the transition at
# 716K) and section 4.7 (adopted electronic heat capacity coefficient).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Tables 4-9 and 4-10', 'gamma' : 1.99e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             120, 140, 160, 180, 200, 220, 240, 260, 280, 298.15, 300, 400,
             500, 600, 700, 716 ]
alcock_cp = [ 0.0256, 0.1948, 0.6483, 1.5920, 2.9408, 4.5790, 6.3840,
              8.2314, 9.946, 11.227, 13.560, 15.982, 18.017, 19.327, 20.319,
              21.746, 22.730, 23.448, 23.994, 24.420, 24.761, 25.045, 25.291,
              25.518, 25.719, 25.80, 27.11, 28.73, 30.51, 32.40, 32.71 ]
alcock_S = [ 0.0151, 0.0989, 0.2467, 0.5515, 1.0451, 1.7226, 2.5627,
             3.5360, 4.6099, 5.7262, 7.9786, 10.251, 12.527, 14.729, 16.819,
             20.659, 24.089, 27.174, 29.968, 32.519, 34.863, 37.030, 39.045,
             40.928, 42.536, 42.70, 50.29, 56.51, 61.90, 66.75, 67.48 ]

# L.-M. Peng et al., Acta Cryst. A52 (1996) 456, Table 1: Debye-Waller
# factors B (Aa^2) of fcc Ca, calculated from measured phonons.
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.5805, 0.6146, 0.7511, 0.8194, 0.8876, 0.9558, 1.0922, 1.1603,
           1.2285, 1.2966, 1.4328, 1.5008, 1.5688, 1.6368, 1.7728, 1.8407,
           1.9086 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9011033 (Bernstein and Smith 1959, 26C, '
                 'a=5.5884)', new, '-' ),
               ( 'old file, COD 9008464 (Wyckoff 1963, a=5.576)',
                 cif( 'cod_9008464.cif' ), '-' ),
               ( 'COD 9012731 (Schottmiller et al. 1958, 25C, a=5.601)',
                 cif( 'cod_9012731.cif' ), ':' ),
               ( 'mp-45 (DFT, a=5.577)', cif( 'mp-45.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ca (fcc) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def vdos_curves():
    # VDOS curves compared (label, (E, g)): old, proposed, candidates.
    Em, gm, am = compare.mp_phonon_dos( 45 )
    heiroth = lambda t: bvk.vdos( produce.model( t ), 0.05 ) # noqa: E731
    return ( ( compare.old( 'Stassis et al. 1983, from 7.3meV' ),
               compare.full_vdos( matutils.subdir( 'input' ) / fn ) ),
             ( compare.proposed( 'force constants of Stassis et al. 1983 '
                                 '(295K)' ),
               compare.full_vdos( matutils.subdir( 'output' ) / fn ) ),
             ( compare.candidate( 'force constants of Heiroth et al. 1986 '
                                  '(293K)' ), heiroth( 293 ) ),
             ( compare.candidate( 'force constants of Heiroth et al. 1986 '
                                  '(705K)' ), heiroth( 705 ) ),
             ( compare.candidate( f'Materials Project mp-45 (DFT, a={am:.3f})'
                                  ), ( Em, gm ) ) )

def msd_of( c, T ):
    # msd (Aa^2) of a VDOS curve (E in eV from 0, g normalised) at
    # temperature T: hbar^2/(2M) <coth(E/2kT)/E> (2.0901e-3 Aa^2 eV amu).
    E, g = c[0][1:], c[1][1:]
    f = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
    return 2.0901e-3 / produce.mass * np.trapezoid( np.concatenate(
        ( [ 2 * compare.KB * T * g[0] / E[0]**2 ], f ) ),
        np.concatenate( ( [ 0.0 ], E ) ) )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (fcc Ca: nu_m 4.71 THz,
    # T_m 226K, f_-2 3.568, f_2 0.539), above T=0.2 T_m.
    y = np.asarray( T ) / 226
    J = 2 * 3.568 * y + 1 / ( 6 * y ) - 0.539 / ( 360 * y**3 )
    return 39.904 * J / ( produce.mass * 4.71 ) / ( 8 * np.pi**2 )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        f = np.where( E > 0, g / np.where( E > 0, E, 1 )**2, 0 )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV, cut-off '
               f'{1e3 * E[g > 0][-1]:.2f} meV, <(E_m/E)^2> with E_m=4.71 '
               f'THz {np.trapezoid( f, E ) * ( 4.71 * 4.135667696e-3 )**2:.3f}'
               f', msd at 293.15K {msd_of( ( E, g ), 293.15 ):.5f} Aa^2' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )
    print( 'zone boundary (X, L) in THz:' )
    for src in ( 'stassis', *produce.heiroth ):
        print( f'  {src}:', ' '.join(
            f'{v:.3f}' for v in produce.zone_boundary( src ).ravel() ) )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp-gamma*T of Alcock et al., and the mean
    # shift of the phonon energies implied by the measured entropy. Returns
    # the shifts for the proposed curve.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    out = []
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        d = compare.softening( E, g, T, alcock_S, alcock['gamma'] )
        out.append( d )
        axs[0].plot( T, cv, label = lbl, **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[2].plot( T, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, x, y, z in zip( T, cv, cpl, d, strict = True ):
            if t in ( 10, 20, 50, 100, 200, 298.15, 400, 500, 600, 716 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {x / y - 1:+.3f}, '
                       f'energies from entropy {100 * z:+.1f}%' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = compare.measured(
        'Cp - gamma T, Alcock et al. 1993' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[1].set_ylim( -0.3, 0.3 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, ttrans )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
    return T, out[1]

def plot_msd( plt, cs, Ts, d ):
    # msd of the curves, of the proposed curve with its energies scaled to
    # match the entropy at each temperature, against Peng et al. (from the
    # VDOS of Stassis et al., compiled by Sears and Shelley) and the model
    # of Sears and Shelley.
    T = np.linspace( 5, ttrans, 143 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ msd_of( c, t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 85, 280, 293.15, 500, 705K', ' '.join(
            f'{msd_of( c, t ):.5f}' for t in ( 85, 280, 293.15, 500, 705 ) ),
            'Aa^2' )
    est = compare.scaled_msd( matutils.subdir( 'output' ) / fn, Ts,
                              np.exp( d ) )
    ax.plot( Ts, est, ':', color = 'C3', lw = 1, label = 'PROPOSED, scaled '
             'to the measured entropy at each temperature' )
    ts = np.array( [ 50, 100, 200, 300, 400, 500, 600, 700 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    pm = np.asarray( peng_B ) / ( 8 * np.pi**2 )
    ax.plot( peng_T, pm, 'o', ms = 3, color = 'k', mfc = 'none',
             label = 'Peng et al. 1996 (B/8pi^2, calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, ttrans )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t, p in zip( peng_T, pm, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            print( f'msd at {t}K: Peng et al. {p:.5f}, Sears and Shelley '
                   f'{sears_msd( t ):.5f} Aa^2' )
    for t, e in zip( Ts, est, strict = True ):
        if t in ( 298.15, 500, 716 ):
            print( f'msd at {t:g}K: proposed scaled to the entropy '
                   f'{e:.5f} Aa^2' )
    print( 'msd at 705K of the 705K force constants: '
           f'{bvk.msd( produce.model( 705 ), produce.mass, 705 ):.5f} Aa^2' )

def plot_cv():
    # JANAF up to the transition (the table goes on with the metastable
    # alpha phase).
    Tj, dev = compare.plot_cv( ( files()[1], ( 'proposed', matutils.subdir(
        'output' ) / fn ) ), janaf_table, ttrans,
                               tmax = ttrans )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1:', ' '.join(
            f'{t:g}K {v:+.3f}' for t, v in zip( Tj, x, strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 77, 293.15 and 600K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K', '600K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, 1.45 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 3,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Abdel-Kawi et al. 1972 (Ca metal, temperature not given) and
    # Rodriguez Palomino et al. 2019 (Ca from CaCO3 with water).
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    xs = lambda e: m.scatter.xsect( ekin = e ) + m.absorption.xsect( # noqa: E731
        ekin = e )
    Em = np.geomspace( 1e-3, 100, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for i, ( s, lbl ) in enumerate( ( ( exfor_ak, 'Abdel-Kawi et al. 1972' ),
                                      ( exfor_rp, 'Rodriguez Palomino et al.'
                                        ' 2019, from CaCO3' ) ) ):
        en, x, _ = compare.exfor( s )
        axs[0].plot( en, x, 'o', ms = 2, color = f'C{i+1}',
                     label = f'{lbl} (EXFOR {s})' )
        r = x / xs( en )
        axs[1].plot( en, r, 'o', ms = 2, color = f'C{i+1}' )
        for lo, hi in ( ( 0, 0.0164 ), ( 0.0164, 0.1 ), ( 0.1, 1.0 ),
                        ( 1.0, 100 ) ):
            sel = ( en >= lo ) & ( en < hi )
            if sel.sum() > 2:
                print( f'{lbl}: data/model {lo:g}-{hi:g} eV: mean '
                       f'{r[sel].mean():.3f}, std {r[sel].std():.3f} '
                       f'({sel.sum()} points)' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = 'new file, '
                 '293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, tmax = ttrans, note = (
        'Cp of crystalline alpha-Ca (fcc), up to the transition at '
        f'{ttrans:g}K' ) )
    compare.export_cp( f'alcock1993_{el}', alcock_T, alcock_cp,
        origin = ( 'C. B. Alcock, M. W. Chase and V. P. Itkin, '
                   '"Thermodynamic properties of the group IIA elements", '
                   f'J. Phys. Chem. Ref. Data 22 (1993) 1, {alcock["table"]}'
                   ' (adopted values)' ),
        url = alcock['url'], doi = alcock['doi'],
        terms = 'publication-values',
        note = ( 'Cp of crystalline alpha-Ca (fcc), including the electronic'
                 f' part (gamma={1e3 * alcock["gamma"]:g} mJ/(K^2 mol) in '
                 'the same review)' ) )
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )

comment = ( 'Abdel-Kawi et al. measured Ca metal of unknown purity (the '
            'excess suggests hydrogen). The data of Rodriguez Palomino et al. '
            '(derived from CaCO3 with water) disagree with all direct '
            'measurements of the scattering length of Ca.' )

validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = [""]
comment = "{comment}"

[[plot.data]]
exfor = "{exfor_ak}"

[[plot.data]]
exfor = "{exfor_rp}"
note = "derived from CaCO3"
"""

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    for lbl, f in files():
        hkl = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({hkl.h[0]}{hkl.k[0]}{hkl.l[0]}) at '
               f'{2 * hkl.d:.4f} Aa' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    cs = vdos_curves()
    plot_vdos( plt, cs )
    Ts, d = plot_thermo( plt, cs )
    plot_msd( plt, cs, Ts, d )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
