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
# curves (of the file, phonondb and Materials Project), heat capacity and
# entropy against Robie and Hemingway (1995), and total cross sections of the
# file of NCrystal 4.4.6, the proposed file and the phonondb variant. Also the
# files for ncrystal-datalib: validation plots, the data of Robie and
# Hemingway and the phonondb variant.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'ZnS_sg216_Sphalerite.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
elements = ( 'Zn', 'S' )
# R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
# (1995), p. 170, sphalerite: T (K), Cp and S (J/(K mol ZnS)).
rh_T = ( 298.15, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300 )
rh_cp = ( 45.76, 45.82, 48.30, 49.93, 51.12, 52.04, 52.79, 53.42, 53.96,
          54.43, 54.85, 55.23 )
rh_S = ( 58.70, 58.98, 72.53, 83.50, 92.71, 100.66, 107.66, 113.92, 119.57,
         124.74, 129.49, 133.90 )

def files():
    return ( ( compare.old( 'Jumpertz 1955, a=5.4145' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Skinner 1961, a=5.4093' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb mp-10695 (PBEsol)' ),
               matutils.subdir( 'output' ) / fn_phonondb ) )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'COD 9000107 (Skinner 1961, a=5.4093), proposed', new,
                 '-' ),
               ( 'COD 1100043 (Jumpertz 1955, a=5.4145), NCrystal 4.4.6',
                 cif( 'cod_1100043.cif' ), '-' ),
               ( 'COD 1538617 (Juza 1956, a=5.404)', cif( 'cod_1538617.cif' ),
                 ':' ),
               ( 'mp-10695 (DFT, a=5.387)', cif( 'mp-10695.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'ZnS (sphalerite) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 10695 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb mp-10695 '
                 '(PBEsol, version of NIMS MDR)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = f'Materials Project mp-10695 (total, a={am:.3f})' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 50 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( files()[1:], T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 500, 800, 1300 ) ) )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, the proposed file
    # and the phonondb variant, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
                                   strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t = 293.0 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of Robie and Hemingway (per mol of atoms).
    T = np.asarray( rh_T )
    return list( rh_T ), [
        ( compare.cv_file( f, T ) / ( np.asarray( rh_cp ) / 2 ) - 1,
          ( compare.entropy_file( f, T ) - np.asarray( rh_S ) / 2 )
          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 298.15, 400, 800, 1300 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f ), msd_at( fpd )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-10695, with Born charges) from which the curves of'
        f' {fn} were made. The entropy of Robie and Hemingway 1995 at 298.15'
        f' K implies phonon energies {pct( spd[at[298.15]] )} below its own,'
        f' and {pct( s[at[298.15]] )} above those of {fn}. Its mean squared'
        f' displacements at 293 K are {mpd["Zn"]:.4f} (Zn) and'
        f' {mpd["S"]:.4f} Aa^2 (S), {rel( mpd["Zn"], m["Zn"] )} and'
        f' {rel( mpd["S"], m["S"] )} from those of {fn}.' )
    cp_comment = (
        'Robie and Hemingway 1995 (an evaluation of calorimetric data). The'
        f' harmonic Cv of {fn} is {pct( c[at[298.15]] )} below Cp at 298.15'
        f' K and {pct( c[at[400]] )} at 400 K, that of phonondb'
        f' {pct( cpd[at[298.15]] )} and {pct( cpd[at[400]] )}. Cp exceeds'
        ' the harmonic Cv by thermal expansion and anharmonicity, more than'
        f' the two differ (by at most {pct( max( abs( c - cpd ) ) )} up to'
        f' {T[-1]:g} K), so the heat capacity does not tell them apart and'
        ' the plot ends at 400 K. The measurements of Gurevich et al. 2016'
        ' (adiabatic calorimetry from 13 to 313 K) are not among the data'
        ' used.' )
    s_comment = (
        'Robie and Hemingway 1995. The entropy implies phonon energies'
        f' {pct( s[at[298.15]] )} above those of {fn} at 298.15 K and'
        f' {pct( spd[at[298.15]] )} below those of phonondb, and'
        f' {pct( s[at[800]] )} and {pct( spd[at[800]] )} below them at'
        f' 800 K ({pct( s[at[1300]] )} and {pct( spd[at[1300]] )} at 1300'
        ' K), as the phonons soften with thermal expansion.' )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of Robie and Hemingway 1995.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "robie1995_zns"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1300

[[plot.data]]
literature = "robie1995_zns_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of ZnS is shown: that of'
                     ' Vagelatos, Wehe and King 1974 (inelastic neutron'
                     ' scattering) is not among the data used.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of Robie and
    # Hemingway 1995 and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
            'Thermodynamic properties of minerals and related substances at'
            ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
            ' temperatures', 'publication' : 'U.S. Geological Survey'
            ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
    origin = ( ' of sphalerite (cubic ZnS) per mol of ZnS, from 298.15 to'
               ' 1300 K, from the table of sphalerite on p. 170 of the'
               ' publication (cubic crystals to 1300 K). An evaluation of'
               ' calorimetric data, so shown as calculated.' )
    compare.export_literature(
        'robie1995_zns', ref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : list( rh_T ),
            'cp_J_per_K_mol' : list( rh_cp ) } ], calculated = True )
    compare.export_literature(
        'robie1995_zns_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : list( rh_T ),
            's_J_per_K_mol' : list( rh_S ) } ], calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 10695 )
    print( f'mp-10695 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (Robie and '
               'Hemingway 29.35)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
