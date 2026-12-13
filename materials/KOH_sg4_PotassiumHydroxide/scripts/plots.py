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


# Plots for the README: Bragg cross sections of the structures compared
# (also with H disordered as at room temperature) and with and without uij,
# K-O, O-O and O-H distances, VDOS curves (of the file, of phonondb for the
# ordered and the antiferroelectric structure, and of the Materials
# Project), msd, heat capacity and entropy against measurements, and total
# cross sections of the old and new file. Also a check of the uij
# orientation with independent structure factors, and the validation data
# for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from phonons import cell, sites
from produce import fn

from ncdataprep import compare, matutils, plots

elements = ( 'K', 'O', 'H' )
uuid = '15bda656-6f71-49e4-9965-8a5b80497483'

# Cp of KOH (J/(K mol)) measured by White et al. (J. Chem. Phys. 89 (1988)
# 4346), as tabulated by Gurvich et al. (J. Phys. Chem. Ref. Data 26 (1997)
# 1031, Table 2), and the entropy adopted there (Table 10, from those data).
white = (
    ( 16.65, 1.781 ), ( 20.39, 2.128 ), ( 22.9, 2.702 ), ( 25.02, 3.342 ),
    ( 26.74, 3.575 ), ( 28.56, 3.71 ), ( 30.43, 4.67 ), ( 32.9, 5.853 ),
    ( 35.56, 7.117 ), ( 39.14, 9.004 ), ( 43.55, 11.27 ), ( 48.31, 14.03 ),
    ( 53.23, 16.71 ), ( 58.38, 19.36 ), ( 63.58, 21.25 ), ( 68.14, 23.6 ),
    ( 73.27, 25.33 ), ( 76.56, 27.3 ), ( 81.09, 29.17 ), ( 85.84, 30.78 ),
    ( 90.72, 32.33 ), ( 95.67, 33.87 ), ( 100.68, 35.34 ), ( 105.72, 36.55 ),
    ( 110.78, 37.85 ), ( 115.57, 39.01 ), ( 120.07, 39.78 ), ( 124.58, 40.76 ),
    ( 127.64, 41.74 ), ( 129.1, 41.95 ), ( 133.64, 42.75 ), ( 139.07, 43.54 ),
    ( 139.11, 43.83 ), ( 141.87, 44.53 ), ( 145.53, 45.01 ), ( 149.03, 45.77 ),
    ( 151.97, 45.97 ), ( 152.58, 45.9 ), ( 158.42, 47.13 ), ( 164.9, 48.26 ),
    ( 166.18, 48.51 ), ( 171.38, 49.48 ), ( 177.89, 51.14 ), ( 179.87, 51.17 ),
    ( 184.43, 52.21 ), ( 185.11, 52.83 ), ( 190.98, 53.67 ), ( 192.37, 54.23 ),
    ( 193.61, 54.28 ), ( 197.53, 55.37 ), ( 201.64, 56.32 ), ( 203.98, 57.31 ),
    ( 204.09, 57.42 ), ( 206.36, 58.26 ), ( 208.77, 59.27 ), ( 210.64, 60.36 ),
    ( 211.21, 60.45 ), ( 212.36, 61.24 ), ( 213.63, 61.86 ), ( 213.67, 62.05 ),
    ( 216.16, 63.5 ), ( 217.09, 63.67 ), ( 217.8, 64.84 ), ( 218.5, 65.41 ),
    ( 218.57, 65.47 ), ( 218.67, 64.93 ), ( 219.22, 65.92 ), ( 220.02, 66.27 ),
    ( 221.15, 67.76 ), ( 221.61, 68.93 ), ( 222.83, 68.89 ), ( 223.43, 70.93 ),
    ( 223.66, 71.5 ), ( 225.24, 73.01 ), ( 225.3, 73.71 ), ( 226.05, 76.28 ),
    ( 226.07, 77.0 ), ( 226.7, 78.15 ), ( 226.83, 77.81 ), ( 227.21, 76.52 ),
    ( 227.61, 75.18 ), ( 228.02, 74.14 ), ( 228.06, 74.02 ), ( 228.68, 71.29 ),
    ( 229.25, 69.09 ), ( 229.42, 68.51 ), ( 229.47, 67.86 ), ( 229.67, 66.69 ),
    ( 230.09, 66.43 ), ( 230.51, 65.89 ), ( 230.93, 65.86 ), ( 231.11, 66.03 ),
    ( 231.68, 65.76 ), ( 233.97, 65.56 ), ( 236.27, 65.57 ), ( 238.57, 65.68 ),
    ( 244.41, 65.84 ), ( 246.68, 66.38 ), ( 249.2, 66.25 ), ( 254.24, 66.47 ),
    ( 254.42, 66.53 ), ( 258.41, 66.49 ), ( 259.02, 66.71 ), ( 261.83, 66.7 ),
    ( 268.7, 67.46 ), ( 269.49, 67.27 ), ( 271.91, 67.39 ), ( 272.5, 67.25 ),
    ( 277.22, 68.14 ), ( 283.14, 68.2 ), ( 285.0, 68.09 ), ( 285.04, 67.97 ),
    ( 286.7, 68.06 ), ( 292.91, 68.49 ), ( 297.65, 68.93 ), ( 298.27, 69.01 ),
    ( 300.84, 69.09 ), ( 300.99, 69.02 ), ( 308.78, 69.89 ), ( 311.68, 69.9 ),
    ( 312.29, 70.27 ), ( 315.41, 69.92 ), ( 316.75, 70.11 ), ( 324.4, 71.55 ),
    ( 325.25, 71.47 ), ( 327.04, 71.68 ), ( 332.17, 71.94 ), ( 338.96, 72.66 ),
    ( 339.97, 72.58 ), ( 341.71, 72.96 ),
)
gurvich_s = ( ( 100, 24.071 ), ( 200, 54.935 ), ( 298.15, 81.250 ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( name = 'vdos_phonondb.txt' ):
    f = matutils.subdir( 'output' ) / name
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( atomsites, sg = '4:b' ):
    # The new file with other sites (and space group), for Bragg scattering.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = sg )
    c.set_atomsites( atomsites )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def disordered():
    # The structure of the file averaged as in the room temperature phase
    # (P2_1/m): K and O on the mirror planes (y=1/4), H half on each side.
    dy = 0.25 - ( sites['K'][1] + sites['O'][1] ) / 2
    return variant( [ ( 'K', sites['K'][0], 0.25, sites['K'][2] ),
                      ( 'O', sites['O'][0], 0.25, sites['O'][2] ),
                      ( 'H', sites['H'][0], sites['H'][1] + dy,
                        sites['H'][2], 0.5 ) ], sg = '11:b' )

def structures():
    # (label, loaded material, line style), all with the dynamics of the new
    # file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    return [ ( 'new file', new, '-' ),
             ( 'new file without uij', variant(
                 [ ( el, *p ) for el, p in sites.items() ] ), '-.' ),
             ( 'new file, H disordered (P2_1/m, no uij)', disordered(), '--' ),
             ( 'old file, mp-626716 (DFT cell)',
               load( inp / fn, ';comp=bragg' ), '-' ),
             ( 'mp-642817 (DFT, low temperature phase)',
               plots.bragg_from_cif( inp / 'mp-642817.cif', new.info ),
               ':' ) ]

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        ko = compare.neighbours( i, 'K', 'O', 6 )[0]
        oo = compare.neighbours( i, 'O', 'O', 2 )[0]
        oh = compare.neighbours( i, 'O', 'H', 2 )[0]
        si = i.structure_info
        vz = si['volume'] / si['n_atoms_average'] * 3
        print( f'{lbl}: V/Z={vz:.2f}Aa^3, density {i.density:.4f}, '
               'K-O ' + ' '.join( f'{x:.3f}' for x in ko ) + ', O-O '
               f'{oo[0]:.3f}, O-H {oh[0]:.3f} and {oh[1]:.3f} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 10.0, 3801 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the'
                   f' new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-10Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'KOH at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 10.0 )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of P2_1 of spglib, hall number 6),
    # also with the off-diagonal uij of all sites negated (to show that the
    # check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    ph = phonondb()['sites']
    s = [ ( el, p, [ float( f'{u:.4g}' ) for u in ph[el]['uij'] ] )
          for el, p in sites.items() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] ) for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 6, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    Ea, afe = read_curves( 'vdos_phonondb_mp-642817.txt' )
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ),
                             layout = 'constrained' )
    tot = [ 0.0, 0.0, 0.0 ]
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
        ax.plot( 1e3 * Ea, afe[e] / 1e3, ':', lw = 1, label = 'phonondb, '
                 'mp-642817 (low temperature phase)' )
        tot[0] = tot[0] + np.interp( Ea, Ef, gf, right = 0.0 ) / 3
        tot[1] = tot[1] + np.interp( Ea, E, ph[e], right = 0.0 ) / 3
        tot[2] = tot[2] + afe[e] / 3
        ax.set_title( e, loc = 'left' )
        ax.set_xlim( 0, 500 if e == 'H' else 150 )
    Em, gm, _ = compare.mp_phonon_dos( 642817 )
    for g, lbl, ls in zip( tot, ( 'file', 'phonondb', 'phonondb, '
                                  'mp-642817' ), ( '-', '-', ':' ),
                           strict = True ):
        axs[-1].plot( 1e3 * Ea, g / 1e3, ls, lw = 1, label = lbl )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        'Materials Project (mp-642817, pheasy, own relaxed cell)' ) )
    axs[-1].set_title( 'Total, (K + O + H)/3', loc = 'left' )
    axs[-1].set_xlim( 0, 150 )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 6 )
        ax.set_ylim( 0, None )
        ax.set_xlabel( 'Energy [meV]' )
    plots.save( fig, 'vdos.svg' )

def thermo( f, T ):
    # Harmonic Cv and S of a data file per mol of KOH.
    curves = [ compare.full_vdos( f, e ) for e in elements ]
    return ( np.array( [ sum( compare.cv( E, g, t ) for E, g in curves )
                         for t in T ] ),
             np.array( [ sum( compare.entropy( E, g, t ) for E, g in curves )
                         for t in T ] ) )

def plot_thermo( plt ):
    T = np.linspace( 10, 350, 300 )
    tw, cpw = np.array( white ).T
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 6.6 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files()[1:]:
        cv, s = thermo( f, T )
        axs[0].plot( T, cv, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( tw, thermo( f, tw )[0] / cpw - 1, 'o-', ms = 2,
                     lw = 1, label = lbl )
        axs[2].plot( T, s, lw = 1, label = f'S, {lbl}' )
        dev = ', '.join( f'{t:.0f}K {thermo( f, [ t ] )[0][0] / c - 1:+.3f}'
                         for t, c in white[3::12] )
        print( f'{lbl}: Cv/Cp(White et al.)-1 at {dev}' )
        print( f'{lbl}: S at ' + ', '.join(
            f'{t}K {thermo( f, [ t ] )[1][0]:.2f} (measured {s0})'
            for t, s0 in gurvich_s ) + ' J/(K mol)' )
    axs[0].plot( tw, cpw, 'ko', ms = 2, label = 'Cp, White et al. 1988' )
    axs[2].plot( *np.array( gurvich_s ).T, 'ko', ms = 4,
                 label = 'S, Gurvich et al. 1997' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[1].set_ylabel( 'Cv / Cp(White et al.) - 1' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Entropy [J/(K mol)]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 350 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'KOH, per mol of formula units' )
    plots.save( fig, 'thermo.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 520, 52 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 520 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 450 K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '450K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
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
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    tw, cpw = np.array( white ).T
    compare.export_cp(
        'white1988_KOH', tw.tolist(), [ round( c / 3, 4 ) for c in cpw ],
        origin = ( 'M. A. White, A. Perrott, D. Britten and M. J. M. van '
                   'Oort, J. Chem. Phys. 89 (1988) 4346, as tabulated by L. '
                   'V. Gurvich et al., J. Phys. Chem. Ref. Data 26 (1997) '
                   '1031, Table 2' ),
        url = 'https://srd.nist.gov/jpcrdreprint/1.555996.pdf',
        doi = '10.1063/1.454819', terms = 'publication-values',
        note = ( 'Cp of KOH per mol of atoms (the values of the table, per '
                 'mol of KOH, divided by 3), adiabatic calorimetry, with '
                 'the antiferroelectric transition at 226.7K' ) )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : e,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-626716, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    d = phonondb()
    for lbl, v in ( ( 'mp-626716', d ), ( 'mp-642817', d['mp-642817'] ) ):
        for e, x in v['elements'].items():
            print( f'phonondb {lbl} (phonopy), {e}: msd at 293K '
                   f'{x["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * x["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
