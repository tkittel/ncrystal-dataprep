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
# Debye temperatures from the measured entropies (Alcock et al. 1993,
# NIST-JANAF) and from the Debye-Waller factors of Peng et al. 1996, msd,
# heat capacity, and total cross sections of the old and new file. Also the
# validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils, plots

fn = 'Ca_sg229_Calcium-gamma.ncmat'
el = 'Ca'
janaf_table = 'Ca-003'
ttrans, tmelt = 716.0, 1115.0

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Table 4-10
# (adopted Cp and S of beta-Ca, J/(K mol), from the transition to the
# melting point) and section 4.7 (adopted electronic heat capacity
# coefficient, of alpha-Ca: none is known for beta-Ca).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Table 4-10', 'gamma' : 1.99e-3 }
alcock_T = [ 716, 800, 900, 1000, 1100, 1115 ]
alcock_cp = [ 29.95, 30.16, 31.01, 32.53, 34.72, 35.11 ]
alcock_S = [ 68.78, 72.11, 75.71, 79.05, 82.25, 82.72 ]

# L.-M. Peng et al., Acta Cryst. A52 (1996) 456, Table 1: Debye-Waller
# factors B (Aa^2) of bcc Ca, calculated from a phonon density of states
# (outside the temperatures where the phase exists).
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.7556, 0.8000, 0.9777, 1.0665, 1.1553, 1.2441, 1.4216, 1.5104,
           1.5991, 1.6878, 1.8651, 1.9537, 2.0423, 2.1308, 2.3078, 2.3963,
           2.4847 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def janaf_beta():
    # T, Cp and S of beta-Ca where it is stable, from NIST-JANAF (the table
    # also has the metastable phase below the transition).
    rows = []
    for line in ( matutils.subdir( 'input' ) / f'janaf_{janaf_table}.txt'
                 ).read_text().splitlines()[2:]:
        p = line.split( '\t' )
        if len( p ) < 3 or not p[1].strip():
            continue
        t = float( p[0] )
        if ttrans <= t <= tmelt:
            rows.append( ( t, float( p[1] ), float( p[2] ) ) )
    return np.array( rows ).T

def debye_vdos( th ):
    E = np.linspace( 0.0, compare.KB * th, 2001 )
    return E, 3 * E**2 / E[-1]**3

def debye_entropy( th, T ):
    # Harmonic entropy per mol of atoms (J/(K mol)) of a Debye model.
    E, g = debye_vdos( th )
    x = E[1:] / ( compare.KB * T )
    s = x / np.expm1( x ) - np.log( -np.expm1( -x ) )
    return 3 * compare.R * np.trapezoid( np.concatenate( ( [ 0.0 ], s ) )
                                         * g, E )

def theta_from_entropy( T, S ):
    # Debye temperatures with the measured entropies (electronic part
    # removed).
    return np.array( [ brentq( lambda th, t = t, s = s:
                               debye_entropy( th, t ) - s, 50, 500 )
                       for t, s in zip( T, np.asarray( S ) - alcock['gamma']
                                        * np.asarray( T ), strict = True ) ] )

def debye_msd( th, T ):
    c = NC.NCMATComposer( str( matutils.subdir( 'results' ) / fn ) )
    c.set_dyninfo_debyetemp( el, th )
    return NC.directMultiCreate( c.create_ncmat(),
                                 f'temp={T}K' ).info.atominfos[0].msd

def theta_from_msd( msd, T ):
    return brentq( lambda th: debye_msd( th, T ) - msd, 50, 500 )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    cfg = 'temp=800K'
    new = NC.load( f'{matutils.subdir( "results" ) / fn};{cfg};comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info, # noqa: E731
                                          cfg = cfg )
    curves = [ ( 'new file, COD 9011034 (Bernstein and Smith 1959, 740K, '
                 'a=4.480)', new, '-' ),
               ( 'old file, COD 9008530 (Wyckoff 1963, 773K, a=4.38)',
                 cif( 'cod_9008530.cif' ), '-' ),
               ( 'COD 9012732 (Schottmiller et al. 1958, 888K, a=4.488)',
                 cif( 'cod_9012732.cif' ), ':' ),
               ( 'mp-21 (DFT, a=4.404)', cif( 'mp-21.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ca (bcc) at 800 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_debye( plt, th_file ):
    # Debye temperatures from the measured entropies of beta-Ca, and from
    # the B factors of Peng et al. (msd = B/8pi^2).
    Tj, _, Sj = janaf_beta()
    tha = theta_from_entropy( alcock_T, alcock_S )
    thj = theta_from_entropy( Tj, Sj )
    thp = [ theta_from_msd( b / ( 8 * np.pi**2 ), t )
            for t, b in zip( peng_T, peng_B, strict = True ) ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.axhline( th_file, color = 'k', lw = 1, label = 'file '
                f'({th_file:.1f}K)' )
    ax.plot( alcock_T, tha, 'o-', ms = 3, lw = 1, label = 'from the entropy'
             ', Alcock et al. 1993' )
    ax.plot( Tj, thj, 's--', ms = 3, lw = 1, label = 'from the entropy, '
             'NIST-JANAF' )
    ax.plot( peng_T, thp, 'k^', ms = 3, label = 'from B of Peng et al. 1996 '
             '(harmonic, below the phase range)' )
    ax.axvspan( ttrans, tmelt, color = '0.9', lw = 0 )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature [K]' )
    ax.set_xlim( 0, 1200 )
    ax.legend( frameon = False, fontsize = 8, loc = 'lower left' )
    plots.save( fig, 'debye.svg' )
    for t, x in zip( alcock_T, tha, strict = True ):
        print( f'T={t}K: Debye temperature from the entropy (Alcock et al.)'
               f' {x:.1f}K ({x / th_file - 1:+.1%})' )
    for t, x in zip( Tj, thj, strict = True ):
        print( f'T={t:g}K: Debye temperature from the entropy (JANAF) '
               f'{x:.1f}K' )
    for t, x in zip( peng_T, thp, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            print( f'T={t}K: Debye temperature from B of Peng et al. '
                   f'{x:.1f}K' )
    return tha

def plot_msd( plt, th_file, tha ):
    T = np.linspace( ttrans, tmelt, 41 )
    f = matutils.subdir( 'results' ) / fn
    msd = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
    est = [ debye_msd( th, t ) for t, th in zip( alcock_T, tha,
                                                  strict = True ) ]
    pk = np.mean( np.asarray( peng_B ) / np.asarray( peng_T ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    ax.plot( T, msd, lw = 1, label = f'file (Debye, {th_file:.1f}K)' )
    ax.plot( alcock_T, est, 'o--', ms = 3, lw = 1, label = 'Debye model '
             'with the entropy of Alcock et al. at each temperature' )
    ax.plot( T, pk * T / ( 8 * np.pi**2 ), ':', lw = 1, label = 'Peng et '
             'al. 1996, B/T of 85-280K extrapolated' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( ttrans, tmelt )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'msd.svg' )
    for t, e in zip( alcock_T, est, strict = True ):
        m = NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
        print( f'msd at {t}K: file {m:.4f}, from the entropy {e:.4f} Aa^2 '
               f'({e / m - 1:+.1%}), Peng et al. extrapolated '
               f'{pk * t / ( 8 * np.pi**2 ):.4f}' )

def plot_cv( plt, th_file ):
    # Cv of the Debye model of the file against the measured Cp.
    Tj, cpj, _ = janaf_beta()
    T = np.linspace( ttrans, tmelt, 100 )
    E, g = debye_vdos( th_file )
    cvf = lambda TT: np.array( [ compare.cv( E, g, t ) # noqa: E731
                                 for t in TT ] )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, cvf( T ), lw = 1, label = 'Cv, new file '
             '(Debye model)' )
    ax.plot( Tj, cpj, 'ks', ms = 3, label = 'Cp, NIST-JANAF' )
    ax.plot( alcock_T, alcock_cp, 'ko', ms = 3, mfc = 'none',
             label = 'Cp, Alcock et al. 1993' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    ax.set_ylim( 0, 50 )
    ax.legend( frameon = False, fontsize = 8, loc = 'lower right' )
    plots.save( fig, 'heatcapacity.svg' )
    cv = cvf( alcock_T )
    print( 'Cv of the file, Cp of Alcock et al.:', ' '.join(
        f'{t}K {a:.2f} {b:.2f}' for t, a, b in zip( alcock_T, cv, alcock_cp,
                                                    strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 740 and 1000K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '740K', '1000K' ) ):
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
        ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 2,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    prov = json.loads( ( matutils.subdir( 'input' ) / 'provenance.json'
                         ).read_text() )[ f'janaf_{janaf_table}.txt' ]
    T, cp, _ = janaf_beta()
    compare.export_cp( janaf_table, T, cp, **{
        **prov, 'note' : ( 'Cp of crystalline beta-Ca (bcc), from the '
                           f'transition at {ttrans:g}K to the melting point'
                           ' (the table also has the metastable phase '
                           'below)' ) } )
    compare.export_cp( f'alcock1993_{el}_beta', alcock_T, alcock_cp,
        origin = ( 'C. B. Alcock, M. W. Chase and V. P. Itkin, '
                   '"Thermodynamic properties of the group IIA elements", '
                   f'J. Phys. Chem. Ref. Data 22 (1993) 1, {alcock["table"]}'
                   ' (adopted values)' ),
        url = alcock['url'], doi = alcock['doi'],
        terms = 'publication-values',
        note = ( 'Cp of crystalline beta-Ca (bcc), including the electronic'
                 ' part (gamma of alpha-Ca: '
                 f'{1e3 * alcock["gamma"]:g} mJ/(K^2 mol))' ) )

def summary():
    for lbl, f in files():
        for t in ( 740, 1000 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, volume per '
                   f'atom {info.getStructureInfo()["volume"] / 2:.2f} Aa^3, '
                   f'msd at {t}K {a.msd:.4f} Aa^2' )
        hkl = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({hkl.h[0]}{hkl.k[0]}{hkl.l[0]}) at '
               f'{2 * hkl.d:.4f} Aa' )

def main():
    plt = plots.plt()
    th_file = NC.createInfo( str( files()[1][1] ) ).dyninfos[0] \
        .debyeTemperature()
    plot_structures( plt )
    tha = plot_debye( plt, th_file )
    plot_msd( plt, th_file, tha )
    plot_cv( plt, th_file )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
