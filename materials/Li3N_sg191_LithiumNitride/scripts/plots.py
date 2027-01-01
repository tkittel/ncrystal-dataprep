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
# Li-N distances, VDOS curves (of the file, of phonondb and of the Materials
# Project), heat capacity and entropy against NIST-JANAF and against the
# calorimetry of Osborne and Flotow (1978) from 10 K, msd against the
# measured displacements, U11 and U33 of each site against those of
# Schulz and Schwarz (1978) and Kawada et al. (1986), and total cross
# sections of the new file and of the file with the VDOS curves of
# phonondb. Also a check of the calculations against the elastic constants
# measured by Kress et al. (1980), and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF, Osborne and Flotow 1978,
# Kawada et al. 1986, Schulz and Schwarz 1978 and Kress et al. 1980, the
# branches of phonondb and the phonondb variant.

import csv
import json

import NCrystal as NC
import numpy as np
from phonons import element
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, phonons, plots

name = 'Li3N'
mpid = 2251
uuid = '68608b7d-8a12-4b8f-9d83-93de275e7c2e'
janaf_table = 'Li-034'
elements = ( 'Li', 'N' )
fractions = { 'Li' : 3 / 4, 'N' : 1 / 4 }
cifs = ( ( 'COD 1544904 (Kawada 1986, 20C, U33 fixed)', 'cod_1544904.cif' ),
         ( 'COD 4002499 (Gregory 2002)', 'cod_4002499.cif' ),
         ( 'COD 4311893 (Cabana 2004)', 'cod_4311893.cif' ),
         ( 'mp-2251 (relaxed)', 'mp-2251.cif' ) )
ref_index = 2
bonds = ( ( 'Li', 'N', 2 ), )
# u11 and u33 (Aa^2, with uncertainties at 20C, none given at 400C) of
# Table 1 of Kawada et al. (1986), and the multiplicities of the sites:
kawada = { 293 : { 'N' : ( 0.008, 0.001, 0.009, 0.001 ),
                   'Li1' : ( 0.005, 0.004, 0.007, 0.004 ),
                   'Li2' : ( 0.010, 0.004, 0.019, 0.006 ) },
           673 : { 'N' : ( 0.027, None, 0.037, None ),
                   'Li1' : ( 0.024, None, 0.036, None ),
                   'Li2' : ( 0.036, None, 0.047, None ) } }
multiplicity = { 'N' : 1, 'Li1' : 1, 'Li2' : 2 }

# Elastic constants (GPa) from the slopes of the measured acoustic branches,
# Kress et al. (1980), Table II (10^12 dyn/cm^2 = 100 GPa):
kress = { 'c11' : 114, 'c33' : 118, 'c44' : 17, 'c66' : 38 }

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
ALT1 = compare.candidate( 'phonondb (PBEsol, NIMS), unstable' )
ALT2 = compare.candidate( 'Materials Project (mp-2251, pheasy)' )

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '0.622(9)' -> (0.622, 0.009).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def read_csv( name ):
    # Rows of a CSV file of input/ (lines starting with # are comments).
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def schulz():
    # U11 and U33 (Aa^2) with their esd of Table 2 of Schulz and Schwarz
    # (1978), as {T (K): {site: (u11, e11, u33, e33)}}, as kawada.
    out = {}
    for r in read_csv( 'schulz1978_table2.csv' ):
        t = round( float( r['T_C'] ) + 273.15, 2 )
        ( u11, e11 ), ( u33, e33 ) = ( value( r[k] ) for k in ( 'U11',
                                                               'U33' ) )
        out.setdefault( t, {} )[r['site']] = ( u11 / 100, e11 / 100,
                                               u33 / 100, e33 / 100 )
    return dict( sorted( out.items() ) )

def osborne_cp():
    # Measured Cp (J/(K mol) per mol of Li3N) of Table 1 of Osborne and
    # Flotow (1978) from 10 K (the six values below, too high from helium
    # desorption, left out as by the authors), with the stated probable
    # errors: 1% (stated at 15 K) below 25 K, 0.2% above.
    rows = [ ( float( r['T'] ), float( r['cp'] ) )
             for r in read_csv( 'osborne1978_table1.csv' ) ]
    T, cp = ( np.array( x ) for x in zip( *[ r for r in rows if r[0] >= 10 ],
                                          strict = True ) )
    return T, cp, cp * np.where( T < 25, 0.01, 0.002 )

def osborne_smoothed():
    # Smoothed Cp and S (J/(K mol) per mol of Li3N) of Table 2 of Osborne
    # and Flotow (1978), from 15 to 350 K, in order of temperature.
    rows = sorted( ( float( r['T'] ), float( r['cp'] ), float( r['S'] ) )
                   for r in read_csv( 'osborne1978_table2.csv' ) )
    return tuple( np.array( x ) for x in zip( *rows, strict = True ) )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn ),
             ( 'VDOS of phonondb', out / fn_phonondb ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( ALT1, out / fn_phonondb ) )

def phonopy_results( key ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def cif( f ):
    # A CIF file, as text. U33 of N and Li1 in COD 1544904 are ten times
    # too small, and so their Biso (see UPSTREAM_ERRORS.md): set to those of
    # the paper.
    t = ( matutils.subdir( 'input' ) / f ).read_text()
    if f == 'cod_1544904.cif':
        for a, b in ( ( 'N 0.00800 0.00800 0.00090',
                        'N 0.00800 0.00800 0.00900' ),
                      ( 'Li1 0.00500 0.00500 0.00070',
                        'Li1 0.00500 0.00500 0.00700' ),
                      ( 'Biso 0.444790', 'Biso 0.657974' ),
                      ( 'Biso 0.281613', 'Biso 0.447422' ) ):
            assert a in t
            t = t.replace( a, b )
    return t

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'old file (Kawada 1986)', load( inp / fn, ';comp=bragg' ),
              '-.' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( cif( f ), new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} c={si["c"]:.5g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 6.0, 551 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[ref_index][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != ref_index:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to '
                   f'{structs[ref_index][0]} '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-6Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    old = matutils.subdir( 'input' ) / fn
    fr = fractions
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( ALT1, ( E, ph[e] ) ),
                ( ALT2,
                  ( Em, mp[e] ) ) )
        for ( lbl, ( x, g ) ), st in zip( curves, compare.styles(
                [ lb for lb, _ in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g / 1e3, label = lbl, **st )
            tot[lbl] = tot.get( lbl, 0.0 ) + fr[e] * np.interp(
                E, x, g, right = 0.0 )
        ax.set_title( e, loc = 'left' )
    for ( lbl, g ), st in zip( tot.items(), compare.styles( tot ),
                               strict = True ):
        axs[-1].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 100 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = phonopy_results( 'phonondb' )['elements']
    kw, sz = ueq( kawada ), ueq( schulz() )
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.4 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from phonondb force constants' )
        for d, mk, lbl in ( ( kw, 'o', 'Kawada et al. 1986, neutron (Ueq)' ),
                            ( sz, 's', 'Schulz and Schwarz 1978, X-ray'
                              ' (Ueq)' ) ):
            ax.errorbar( list( d ), [ v[e][0] for v in d.values() ],
                         [ v[e][1] or 0 for v in d.values() ], fmt = mk,
                         ms = 4, mfc = 'none', color = 'k',
                         label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def phonopy_uij( T ):
    # U11 and U33 (Aa^2) of the sites at temperatures T from phonopy, for
    # the force constants of phonondb and of the Materials Project (mesh of
    # phonons.py, unstable modes below 0.05 THz left out), as {label: {site:
    # (U11, U33)}}. The cells of both have c along z and the sites at the
    # positions of the data file (phonons.json), so U11 and U33 are the xx
    # and zz components of the cartesian matrices.
    sites = { 'Li1' : ( 0, 0, 0.5 ), 'Li2' : ( 1 / 3, 2 / 3, 0 ),
              'N' : ( 0, 0, 0 ) }
    out = {}
    for lbl, ph in calculations():
        ph.run_mesh( phonons.mesh_numbers( ph ), with_eigenvectors = True,
                     is_mesh_symmetry = False, is_gamma_center = True )
        ph.run_thermal_displacement_matrices( temperatures = list( T ),
                                              freq_min = 0.05 )
        U = np.array( ph.thermal_displacement_matrices
                      .thermal_displacement_matrices )
        pos = ph.primitive.scaled_positions
        out[lbl] = {}
        for site, p in sites.items():
            d = pos - np.array( p )
            k = int( np.argmin( np.linalg.norm( d - np.round( d ),
                                                axis = 1 ) ) )
            out[lbl][site] = ( U[:, k, 0, 0], U[:, k, 2, 2] )
    return out

def plot_uij( plt, pu, T ):
    # U11 and U33 of each site: phonopy (pu, at temperatures T) against
    # Schulz and Schwarz (1978) and Kawada et al. (1986).
    sz = schulz()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained' )
    for ax, site in zip( axs, ( 'Li1', 'Li2', 'N' ), strict = True ):
        for i, comp in enumerate( ( 'U11', 'U33' ) ):
            c = ( 'C0', 'C3' )[i]
            for ( lbl, d ), ls in zip( pu.items(), ( '-', '--' ),
                                       strict = True ):
                ax.plot( T, d[site][i], ls, color = c, lw = 1,
                         label = f'{comp}, {lbl}' )
            ax.errorbar( list( sz ), [ v[site][2 * i] for v in sz.values() ],
                         [ v[site][2 * i + 1] for v in sz.values() ],
                         fmt = 's', ms = 4, color = c, label = compare.measured(
                             f'{comp}, Schulz and Schwarz 1978' ) )
            ax.errorbar( list( kawada ),
                         [ v[site][2 * i] for v in kawada.values() ],
                         [ v[site][2 * i + 1] or 0 for v in kawada.values() ],
                         fmt = 'o', ms = 4, mfc = 'none', color = c,
                         label = compare.measured(
                             f'{comp}, Kawada et al. 1986' ) )
        ax.set_title( site, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.set_ylim( 0, 0.1 if site == 'Li2' else 0.05 )
    axs[0].set_ylabel( 'U11, U33 [Aa^2]' )
    h, lb = axs[0].get_legend_handles_labels()
    fig.legend( h, lb, loc = 'outside lower center', ncols = 2,
                frameon = False, fontsize = 6 )
    plots.save( fig, 'uij.svg' )

def plot_cp_low( plt ):
    # Cv of the curves against Cp of Osborne and Flotow (1978) below 120 K.
    T, cp, e = osborne_cp()
    Tc = np.linspace( 5, 120, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, compare.cv_file( f, T ) / ( cp / 4 ) - 1,
                     marker = 'o', ms = 3, label = lbl, **st )
    axs[0].errorbar( T, cp / 4, e / 4, fmt = 'ko', ms = 3,
                     label = compare.measured( 'Cp, Osborne and Flotow'
                                               ' 1978' ) )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, Tc[-1] )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity_low.svg' )

def plot_xs( plt ):
    # Total cross sections of the new file and of that with the VDOS curves
    # of phonondb, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[1:], ( '-', ':' ),
                                   strict = True ):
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

def print_uij( pu, T ):
    # U11 and U33 of Schulz and Schwarz against phonopy (interpolated), and
    # the cells of Schulz and Schwarz.
    for t, sites_t in schulz().items():
        for site, ( u11, e11, u33, e33 ) in sites_t.items():
            calc = ', '.join(
                f'{lbl} {np.interp( t, T, d[site][0] ):.4f}'
                f' {np.interp( t, T, d[site][1] ):.4f}'
                for lbl, d in pu.items() )
            an = matutils.anisotropy( ( u11, u11, u33 ) )
            print( f'{site} at {t:g}K: U11 {u11:.4f}({1e4 * e11:.0f}) U33'
                   f' {u33:.4f}({1e4 * e33:.0f}) Aa^2 (Schulz and Schwarz,'
                   f' Ueq {( 2 * u11 + u33 ) / 3:.5f}, anisotropy {an:.2f},'
                   f' U33/U11 {u33 / u11:.2f}), phonopy: {calc}' )
    for r in read_csv( 'schulz1978_cells.csv' ):
        print( f'Schulz and Schwarz cell at {r["T_C"]}C: a={r["a"]}'
               f' c={r["c"]} Aa' )
    on = osborne_numbers()
    print( 'Apparent Debye temperatures (T^3) from 11.82 to 13.75K:'
           f' measured {on["theta"]:.0f}K, file {on["f"]["theta"]:.0f}K,'
           f' phonondb {on["p"]["theta"]:.0f}K' )
    for k in ( 'f', 'p' ):
        print( f'{k}: entropy/S-1 (Osborne and Flotow) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( on['Ts'], on[k]['sr'],
                                                       strict = True ) ) )
        print( f'{k}: Cv/Cp-1 (Osborne and Flotow) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( on['T'], on[k]['c'],
                                                       strict = True ) ) )
        print( f'{k}: phonon energies from the entropy of Osborne and Flotow '
               + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( on['Ts'], on[k]['s'],
                                                       strict = True ) ) )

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
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )
    for key in ( 'phonondb', 'mp' ):
        d = phonopy_results( key )
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            print( f'{key}, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}'
                   ', msd per axis ' + ' '.join(
                       f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    dev = compare.plot_thermo( dyn(), T, cp / 4, S / 4, 'NIST-JANAF',
                               1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def calculations():
    inp = matutils.subdir( 'input' )
    return ( ( 'phonondb', phonons.load(
        inp / 'phonondb_mp-2251_phonopy_params.yaml.xz' ) ),
             ( 'Materials Project', phonons.load_mp(
                 inp / 'mp-2251_force_constants.json.xz' ) ) )

def elastic( ph ):
    # Elastic constants (GPa) from the acoustic slopes at q=0.002/Aa along c
    # and along a* (the three modes of smallest |frequency|, classified by
    # the polarisation of the mass-weighted mean displacement).
    cell = ph.primitive.cell
    m = ph.primitive.masses
    rho = m.sum() * 1.66053907e-27 / ( abs( np.linalg.det( cell ) ) * 1e-30 )
    out = {}
    # Keys by direction of propagation (cartesian) and of polarisation:
    # (c44 from both, which must agree):
    keys = { 2 : ( 'c44', 'c44', 'c33' ), 0 : ( 'c11', 'c66', 'c44 (a*)' ) }
    for d, key in keys.items():
        k = np.zeros( 3 )
        k[d] = 0.002
        ph.run_qpoints( [ cell @ k ], with_eigenvectors = True )
        f = ph.qpoints.frequencies[0]
        ev = ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            pol = np.abs( ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 )
                            ).sum( axis = 0 ) ).argmax()
            out[key[pol]] = rho * ( f[b] * 1e12 / ( 0.002 * 1e10 ) )**2 / 1e9
    return out

def kress_check():
    # The calculations against Kress et al. (1980): elastic constants, the
    # unstable mode at Gamma (the silent B2g mode, Li at 1/3,2/3,0 along c,
    # real in the measurements) and its share of the msd along c of that Li
    # at 293K (from modes below 4 THz, mesh of phonons.py).
    print( 'Kress et al. 1980, measured: ' + ', '.join(
        f'{k} {v} GPa' for k, v in kress.items() ) )
    for lbl, ph in calculations():
        c = elastic( ph )
        print( f'{lbl}: ' + ', '.join( f'{k} {v:.1f} GPa'
                                       for k, v in sorted( c.items() ) ) )
        ph.run_qpoints( [ [ 0, 0, 0 ] ], with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        w = np.abs( ev[:, 0].reshape( -1, 3 ) )**2
        print( f'  lowest mode at Gamma {f[0]:.2f} THz, weights (x,y,z) per '
               f'atom {np.round( w, 2 ).tolist()} '
               f'({" ".join( ph.primitive.symbols )})' )
        mesh = phonons.mesh_numbers( ph )
        q = np.stack( np.meshgrid( *[ np.arange( n ) / n for n in mesh ],
                                   indexing = 'ij' ), -1 ).reshape( -1, 3 )
        ph.run_qpoints( q, with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies, ph.qpoints.eigenvectors
        E = np.where( f > 0.05, f, 1.0 ) * phonons.THZ2EV
        kT = phonons._kB * 293.0
        u = np.where( f > 0.05, phonons._hbar2_2amu / ph.masses[1]
                      * np.abs( ev[:, 5, :] )**2 / E
                      / np.tanh( E / ( 2 * kT ) ), 0.0 ) / len( q )
        print( f'  Li at 1/3,2/3,0: U33 {u.sum():.4f} Aa^2, of which '
               f'{u[f < 4.0].sum():.4f} from modes below 4 THz; imaginary '
               f'modes {( f < -0.05 ).mean():.2%} (lowest branch '
               f'{( f[:, 0] < -0.05 ).mean():.1%})' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def ueq( data ):
    # {T: {element: (Ueq, uncertainty or None)}} of data as kawada: Ueq =
    # (2 u11 + u33)/3 of each site (U22 = U11, U12 = U11/2), averaged over
    # the sites of the element by multiplicity, with the uncertainties of
    # u11 (counted twice, as U22 is the same parameter) and u33 added in
    # quadrature.
    out = {}
    for t, sites_t in data.items():
        out[t] = {}
        for el in elements:
            lbls = [ k for k in sites_t if element( k ) == el ]
            n = sum( multiplicity[k] for k in lbls )
            u = sum( multiplicity[k] * ( 2 * sites_t[k][0]
                                         + sites_t[k][2] ) / 3
                     for k in lbls ) / n
            e = None
            if sites_t[lbls[0]][1] is not None:
                e = np.sqrt( sum( ( multiplicity[k] * np.hypot(
                    2 * sites_t[k][1], sites_t[k][3] ) / 3 )**2
                                  for k in lbls ) ) / n
            out[t][el] = ( u, e )
    return out

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file, positive where the measured entropy is lower),
    # per data file, at the temperatures of NIST-JANAF from 100 to 1000K (per
    # mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 4 ) - 1,
                          compare.softening_file( f, T, S / 4 ) )
                        for _, f in files()[1:] ]

# Directions of the dispersion plot: name, reduced wave vector at xi=1 (in
# reciprocal lattice units) and the largest xi (the zone boundary).
directions = { 'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ) }
# The sound velocities from the elastic constants of Kress et al.:
# direction, label of the branch and elastic constant.
sound = ( ( 'Gamma-M', 'LA', 'c11' ),
          ( 'Gamma-M', 'TA, polarised in the basal plane', 'c66' ),
          ( 'Gamma-M', 'TA, polarised along c', 'c44' ),
          ( 'Gamma-A', 'LA', 'c33' ),
          ( 'Gamma-A', 'TA', 'c44' ) )
# The keys of these waves in velocities():
sound_keys = ( 'c11', 'c66', 'c44 (a*)', 'c33', 'c44' )

def velocities( ph ):
    # Sound velocities (m/s) of the calculation, from the acoustic slopes at
    # q=0.002/Aa as in elastic(), with the same keys.
    cell = ph.primitive.cell
    m = ph.primitive.masses
    out = {}
    keys = { 2 : ( 'c44', 'c44', 'c33' ), 0 : ( 'c11', 'c66', 'c44 (a*)' ) }
    for d, key in keys.items():
        k = np.zeros( 3 )
        k[d] = 0.002
        ph.run_qpoints( [ cell @ k ], with_eigenvectors = True )
        f = ph.qpoints.frequencies[0]
        ev = ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            pol = np.abs( ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 )
                            ).sum( axis = 0 ) ).argmax()
            out[key[pol]] = f[b] * 1e12 / ( 0.002 * 1e10 )
    return out

def measured_velocities():
    # Sound velocities (m/s) from the elastic constants of Kress et al.,
    # with the density of 7Li3N (their sample) of the cell of the data file.
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    m7 = NC.atomDB( 'Li7' ).averageMassAMU()
    mass = 3 * m7 + NC.atomDB( 'N' ).averageMassAMU()
    rho = mass * 1.66053906660e-27 / ( info.structure_info['volume']
                                       * 1e-30 ) # kg/m^3
    return rho, { k : np.sqrt( kress[k] * 1e9 / rho )
                  for k in ( 'c11', 'c33', 'c44', 'c66' ) }

def bands( ph ):
    # Branches (THz) along directions in steps of 0.01 of xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), with the largest second
    # difference of a branch. Imaginary frequencies are negative.
    out = {}
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = { 'xi' : xi.tolist(), 'branches' : f.T,
                      'max_second_difference' : float( np.abs( np.diff(
                          f, 2, axis = 0 ) ).max() ) }
    return out

def debye_t3( T, c ):
    # Debye temperature (K) of the T^3 law with heat capacity c (J/(K mol
    # atoms)) at temperature T.
    return T * ( 12 * np.pi**4 / 5 * compare.R / c )**( 1 / 3 )

def osborne_numbers():
    # Against Osborne and Flotow 1978, for the file and phonondb: Cv/Cp-1 at
    # the measured temperatures (from 10 K), the relative change of the
    # phonon energies implied by their smoothed entropy (softening_file, at
    # the temperatures of their Table 2, meaningful well above the lowest
    # phonon energies only) and the relative difference of the entropies
    # (sr), and the apparent Debye temperatures (T^3 law) of the
    # curves and of the measurements from 11.82 to 13.75 K (where the
    # authors' T^3 law fits).
    T, cp, _ = osborne_cp()
    Ts, _, S = osborne_smoothed()
    low = ( T >= 11 ) & ( T < 14 )
    out = { 'T' : T, 'Ts' : Ts, 'theta' : debye_t3( T[low], cp[low] / 4 )
            .mean() }
    for k, f in zip( ( 'f', 'p' ), ( f for _, f in files()[1:] ),
                     strict = True ):
        cv = compare.cv_file( f, T )
        sf = compare.entropy_file( f, Ts )
        out[k] = { 'c' : cv / ( cp / 4 ) - 1,
                   's' : compare.softening_file( f, Ts, S / 4 ),
                   'sr' : sf / ( S / 4 ) - 1,
                   'theta' : debye_t3( T[low], cv[low] ).mean() }
    return out

def validation( ph_bands, v_pdb ):
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000 ) }
    f, fpd = ( f for _, f in files()[1:] )
    kw = ueq( kawada )
    sz = schulz()
    szq = ueq( sz )
    m = { t : msd_at( f, t ) for t in ( *kw, *szq ) }
    mpd = { t : msd_at( fpd, t ) for t in ( *kw, *szq ) }
    pu = phonopy_uij( list( sz ) )
    d = phonopy_results( 'phonondb' )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    dli = rel( mpd[293]['Li'], kw[293]['Li'][0] )
    on = osborne_numbers()
    To = list( on['T'] )
    near = { t : int( np.argmin( np.abs( on['T'] - t ) ) )
             for t in ( 12, 20, 30, 50, 100, 200, 300 ) }
    def oc( k, ts ):
        # Cv/Cp-1 of k ('f' or 'p') at the measured points nearest to ts.
        return ', '.join( f'{100 * on[k]["c"][near[t]]:+.0f}% at'
                          f' {To[near[t]]:g} K' for t in ts )
    def os_( k, ts, key = 's' ):
        # Energy change (or sr) from the smoothed entropy at temperatures ts.
        Ts = list( on['Ts'] )
        return signed( on[k][key][Ts.index( t )] for t in ts )
    t293 = max( szq )
    assert abs( t293 - 293.15 ) < 1e-6
    upto = at[298.15] + 1
    ks = ( at[100], at[298.15], at[500] )
    _, v = measured_velocities()
    dv = [ v_pdb[k] / v[c_] - 1 for ( _, _, c_ ), k
           in zip( sound, sound_keys, strict = True ) ]
    lowest = min( min( b.min() for b in x['branches'] )
                  for x in ph_bands.values() )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-2251, with Born charges) from which the curves of'
        f' {fn} were made. It has {d["n_imaginary"]} unstable (imaginary)'
        ' frequencies on the mesh, left out, down to'
        f' {d["min_frequency_THz"]:.2f} THz (the silent B2g mode, stable in'
        ' the measured phonons of Kress et al. 1980). Its mean squared'
        f' displacements at 293 K are {mpd[293]["Li"]:.4f} (Li) and'
        f' {mpd[293]["N"]:.4f} Aa^2 (N),'
        f' {rel( mpd[t293]["Li"], szq[t293]["Li"][0] )} and'
        f' {rel( mpd[t293]["N"], szq[t293]["N"][0] )} from the Ueq of Schulz'
        ' and Schwarz 1978 at 20 C'
        f' ({fn}: {rel( m[t293]["Li"], szq[t293]["Li"][0] )} and'
        f' {rel( m[t293]["N"], szq[t293]["N"][0] )}), and {dli}'
        f' and {rel( mpd[293]["N"], kw[293]["N"][0] )} from those of Kawada'
        f' et al. 1986 ({fn}: {rel( m[293]["Li"], kw[293]["Li"][0] )} and'
        f' {rel( m[293]["N"], kw[293]["N"][0] )}). Its harmonic Cv is'
        f' {oc( "p", ( 12, 30, 50 ) )} from the measured Cp of Osborne and'
        f' Flotow 1978 ({fn}: {oc( "f", ( 12, 30, 50 ) )}). The entropy of'
        ' NIST-JANAF implies phonon energies which differ from its own by'
        f' {signed( spd[k] for k in ks )} at 100, 298.15 and 500 K ({fn}:'
        f' {signed( s[k] for k in ks )}).' )
    osborne_txt = (
        'Cp measured by Osborne and Flotow 1978 (adiabatic calorimetry,'
        ' corrected for 1.55 mass per cent of Li2O, Table 1 of the'
        ' publication, stated errors 1% at 15 K and 0.2% above 25 K), from'
        ' 10 K: the authors believe their six values below 10 K are too high'
        ' (helium desorbed from the powder sample), so they are left out' )
    cp_comment = (
        f'{osborne_txt}, and NIST-JANAF table Li-034 (an evaluation of'
        ' calorimetry, from 100 K). Against Osborne and Flotow the harmonic Cv'
        f' of {fn} is {oc( "f", ( 100, 200, 300 ) )}, that of phonondb'
        f' {oc( "p", ( 100, 200, 300 ) )}. Against NIST-JANAF {fn} is'
        f' {100 * c[at[100]]:+.1f}%, {100 * c[at[200]]:+.1f}%'
        f' and {100 * c[at[298.15]]:+.1f}% from Cp at 100, 200 and 298.15 K,'
        f' phonondb {100 * cpd[at[100]]:+.1f}%,'
        f' {100 * cpd[at[200]]:+.1f}% and {100 * cpd[at[298.15]]:+.1f}%. The'
        f' two differ by at most {pct( abs( c[:upto] - cpd[:upto] ).max() )}'
        ' there. Below 100 K both are far above the measurements (see the'
        ' plot of the heat capacity below 50 K). Above room temperature Cp'
        ' rises far above the harmonic Cv'
        f' (by {-100 * c[at[1000]]:.0f}% of Cp at 1000 K), with thermal'
        ' expansion,'
        ' anharmonicity and the mobility of Li in this fast ion conductor, so'
        ' the plot ends at 300 K.' )
    cp_low_comment = (
        f'{osborne_txt}. The harmonic Cv of {fn} is'
        f' {oc( "f", ( 12, 20, 30, 50 ) )} from Cp, that of phonondb'
        f' {oc( "p", ( 12, 20, 30, 50 ) )}.'
        ' From 11.82 to 13.75 K, where the authors fit a T^3 law, the'
        f' measurements give an apparent Debye temperature of'
        f' {on["theta"]:.0f} K, {fn} {on["f"]["theta"]:.0f} K and phonondb'
        f' {on["p"]["theta"]:.0f} K: both curves have too much weight at low'
        ' phonon energies. In both calculations the silent B2g branch (Li at'
        ' 1/3,2/3,0 moving along c) is soft near Gamma, partly unstable,'
        ' while in the phonons measured by Kress et al. 1980 it lies above'
        ' the acoustic branches (see the phonon dispersion). Cp - Cv is'
        ' negligible here.' )
    s_comment = (
        'NIST-JANAF table Li-034, and the entropy of Osborne and Flotow 1978'
        ' (smoothed by the authors from their measured heat capacity, Table'
        ' 2 of the publication, from 15 to 350 K). The entropy of NIST-JANAF'
        ' implies phonon energies which'
        f' differ from those of {fn} by {signed( s[k] for k in ks )} at 100,'
        f' 298.15 and 500 K (phonondb {signed( spd[k] for k in ks )}),'
        ' positive where the measured entropy is lower, and by'
        f' {signed( ( s[at[1000]], spd[at[1000]] ) )} at 1000 K. The'
        f' entropy of {fn} is {os_( "f", ( 20, 50 ), "sr" )} from that of'
        ' Osborne and Flotow at 20 and 50 K (phonondb'
        f' {os_( "p", ( 20, 50 ), "sr" )}), from the excess of low phonon'
        ' energies seen in the heat capacity. At 100 and 298.15 K their'
        ' entropy implies phonon energies which differ from those of'
        f' {fn} by {os_( "f", ( 100, 298.15 ) )} (phonondb'
        f' {os_( "p", ( 100, 298.15 ) )}).' )
    def msd_comment( el ):
        ( u, e ), ( u4, _ ) = kw[293][el], kw[673][el]
        sites_txt = ( ', averaged over the two sites by multiplicity'
                      if el == 'Li' else '' )
        sz_txt = ', '.join(
            f'{szq[t][el][0]:.5f}({1e5 * szq[t][el][1]:.0f}) Aa^2 at'
            f' {t - 273.15:+.0f} C ({fn} {rel( m[t][el], szq[t][el][0] )},'
            f' phonondb {rel( mpd[t][el], szq[t][el][0] )})' for t in szq )
        text = ( f'Ueq of {el} (from U11 and U33{sites_txt}) of Schulz and'
                 ' Schwarz 1978 (X-ray diffraction on single crystals, Table'
                 ' 2 of the publication, thermal diffuse scattering accounted'
                 f' for only approximately): {sz_txt}. Kawada et al. 1986'
                 ' (neutron time of flight diffraction on a single crystal,'
                 ' only 18 reflections at room temperature, Table 1 of the'
                 ' publication) give at 20 C and 400 C'
                 f' {u:.4f}({1e4 * e:.0f}) and {u4:.4f} Aa^2 (no'
                 ' uncertainties given at 400 C). At 293 K'
                 f' {fn} gives {m[293][el]:.4f} Aa^2'
                 f' ({rel( m[293][el], u )}), phonondb {mpd[293][el]:.4f} Aa^2'
                 f' ({rel( mpd[293][el], u )}), at 673 K {m[673][el]:.4f}'
                 f' ({rel( m[673][el], u4 )}) and {mpd[673][el]:.4f} Aa^2'
                 f' ({rel( mpd[673][el], u4 )}).' )
        sites_el = [ k for k in sz[t293] if element( k ) == el ]
        per_axis = '. '.join(
            f'{k}: U11 {sz[t293][k][0]:.4f}({1e4 * sz[t293][k][1]:.0f}) and'
            f' U33 {sz[t293][k][2]:.4f}({1e4 * sz[t293][k][3]:.0f}) Aa^2'
            ' measured, phonopy with the force constants of phonondb'
            f' {pu["phonondb"][k][0][-1]:.4f} and'
            f' {pu["phonondb"][k][1][-1]:.4f} Aa^2' for k in sites_el )
        text += ( ' The data file has no uij, and the website can not show'
                  ' anisotropic displacements without them, so U11 and U33'
                  ' of each site are compared in the README of the material'
                  f' (Schulz and Schwarz at 20 C against phonopy at 293.15 K):'
                  f' {per_axis}.' )
        if el == 'Li':
            text += ( ' In both calculations most of U33 of'
                      ' the Li at 1/3,2/3,0 (Li2) comes from the unstable'
                      ' B2g branch near Gamma, which is stable in the'
                      ' measured phonons (see the phonon dispersion).' )
        return text
    disp_comment = (
        'Sound velocities from the elastic constants of Kress et al. 1980'
        ' (Table II, from the slopes of the acoustic branches measured by'
        ' inelastic neutron scattering on a single crystal of 7Li3N at room'
        ' temperature: c11, c33, c44 and c66 of'
        f' {kress["c11"]}, {kress["c33"]}, {kress["c44"]} and'
        f' {kress["c66"]} GPa), against the branches of the phonondb'
        f' calculation of {fn_phonondb}. Its sound velocities differ by'
        f' {signed( dv )} (LA, TA polarised in the basal plane and TA'
        ' polarised along c along Gamma-M, LA and TA along Gamma-A). Its'
        ' lowest branch is imaginary (drawn negative, down to'
        f' {abs( lowest ):.2f} THz) near Gamma: the silent B2g mode, in which'
        ' only the Li at 1/3,2/3,0 move, along c. Kress et al. find all'
        ' branches real, and their model has this one above the acoustic'
        ' branches (the measured branches are given in figures only). The'
        f' curves of {fn} come from an earlier version of the same'
        ' calculation, whose force constants are not available. xi is along'
        ' (xi,0,0) and (0,0,xi) in reciprocal lattice units.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "schulz1978_li3n_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "kawada1986_li3n_{el.lower()}"
element = "{el}"

''' for el in elements )
    msd2 = max( x['max_second_difference'] for x in ph_bands.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap (phonopy): the largest second difference along'
        f' a branch is {msd2:.2f} THz, and the curves were checked by eye.' )
    return f'''\
# Validation of {fn} against the heat capacity of Osborne and
# Flotow and the heat capacity and entropy of NIST-JANAF, the displacements
# of Li and N from X-ray and neutron diffraction on single crystals, and the
# sound velocities of the measured acoustic phonons.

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
xmax = 300

[[plot.data]]
literature = "osborne1978_li3n_cp"
divide_by = 4
gamma = [0, 0]

[[plot.data]]
literature = "janaf_li034_li3n"
divide_by = 4
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 50 K"
cfg = [""]
comment = {q( cp_low_comment )}
xmin = 5
xmax = 50

[[plot.data]]
literature = "osborne1978_li3n_cp"
divide_by = 4
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "osborne1978_li3n_entropy"
divide_by = 4
gamma = [0, 0]

[[plot.data]]
literature = "janaf_li034_li3n_entropy"
divide_by = 4
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-A"]
direction_vectors = {{ "Gamma-M" = [1, 0, 0], "Gamma-A" = [0, 0, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "kress1980_li3n_sound"

[[plot.data]]
literature = "togo_phonondb_mp2251_li3n"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Li3N is shown."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # Osborne and Flotow 1978, Kawada et al. 1986, Schulz and Schwarz 1978
    # and Kress et al. 1980, the branches of phonondb and the data file with
    # its phonon spectra.
    ph = calculations()[0][1]
    ph_bands = bands( ph )
    compare.export_validation( fn, validation( ph_bands, velocities( ph ) ) )
    compare.export_datafile( fn_phonondb )
    def ref( authors, title, publication, year, doi ):
        return { 'authors' : authors, 'title' : title,
                 'publication' : publication, 'year' : year, 'doi' : doi }
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Li-034 (lithium nitride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    origin = ( ' of crystalline Li3N per mol of Li3N, from 100 to'
               f' {T[-1]:g} K, from table Li-034 of NIST-JANAF. An evaluation'
               ' of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_li034_li3n', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_li034_li3n_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    oref = ref( [ 'D.W.Osborne', 'H.E.Flotow' ], 'Lithium nitride (Li3N):'
                ' heat capacity from 5 to 350 K and thermochemical properties'
                ' to 1086 K', 'Journal of Chemical Thermodynamics 10 (1978)'
                ' 675-682', 1978, '10.1016/0021-9614(78)90109-X' )
    To, cpo, eo = osborne_cp()
    compare.export_literature(
        'osborne1978_li3n_cp', oref, 'Heat capacity Cp of crystalline Li3N'
        ' per mol of Li3N, measured by adiabatic calorimetry on a powder'
        ' sample, corrected for 1.55 mass per cent of Li2O, Table 1 of the'
        f' publication, from {To[0]:g} K: the six values below 10 K are left'
        ' out, as the authors believe them too high (helium desorbed from'
        ' the powder). Uncertainties: the stated probable errors, 1% (stated'
        ' at 15 K) below 25 K and 0.2% above.', 'heat_capacity',
        [ { 'temperatures_K' : To.tolist(), 'cp_J_per_K_mol' : cpo.tolist(),
            'cp_err_J_per_K_mol' : [ round( float( x ), 5 ) for x in eo ] } ] )
    Ts, _, So = osborne_smoothed()
    compare.export_literature(
        'osborne1978_li3n_entropy', oref, 'Entropy of crystalline Li3N per'
        ' mol of Li3N from 15 to 350 K, Table 2 of the publication: smoothed'
        ' by the authors from their measured heat capacity (polynomial fits,'
        ' from 0 to 10 K a T^3 law), so shown as calculated. Stated'
        ' uncertainty 0.13 J/(K mol) at 298.15 K.', 'entropy',
        [ { 'temperatures_K' : Ts.tolist(), 's_J_per_K_mol' : So.tolist() } ],
        calculated = True )
    sref = ref( [ 'H.Schulz', 'K.H.Schwarz' ], 'Is there an N5- ion in the'
                ' crystal structure of the ionic conductor lithium nitride'
                ' (Li3N)?', 'Acta Crystallographica A34 (1978) 999-1005',
                1978, '10.1107/S0567739478002041' )
    szq = ueq( schulz() )
    for el in elements:
        sites_txt = ( ' of the sites Li(1) (1b) and Li(2) (2c), averaged by'
                      ' multiplicity' if el == 'Li' else '' )
        compare.export_literature(
            f'schulz1978_li3n_{el.lower()}', sref, 'Mean squared'
            f' displacement (Ueq = (2 U11 + U33)/3){sites_txt} of {el} in'
            ' Li3N from the anisotropic displacements of Table 2 of the'
            ' publication, refined from X-ray diffraction (Mo K alpha) on'
            ' single crystals at -120, -40 and 20 C (153.15, 233.15 and'
            ' 293.15 K) with the scattering factor of N3- of the best Watson'
            ' radius (1.39 Aa), thermal diffuse scattering accounted for only'
            ' approximately (through the scale factor), with the esd of U11'
            ' and U33 added in quadrature. The authors note that the'
            ' displacements depend strongly on the Watson radius.', 'msd',
            [ { 'temperatures_K' : list( szq ),
                'msd_AA2' : [ round( v[el][0], 5 ) for v in szq.values() ],
                'msd_err_AA2' : [ round( v[el][1], 5 )
                                  for v in szq.values() ] } ] )
    kref = ref( [ 'I.Kawada', 'M.Isobe', 'F.Okamura', 'T.Ishii', 'K.Ohsumi',
                  'H.Iwasaki', 'Y.Ishii', 'Y.Sakamoto' ],
                'Time-of-flight neutron diffraction study of Li3N at high'
                ' temperature', 'Mineralogical Journal 13 (1986) 28-37',
                1986, '10.2465/minerj.13.28' )
    kw = ueq( kawada )
    for el in elements:
        sites_txt = ( ' of the sites Li1 (1b) and Li2 (2c), averaged by'
                      ' multiplicity' if el == 'Li' else '' )
        u, e = kw[293][el]
        u4, _ = kw[673][el]
        compare.export_literature(
            f'kawada1986_li3n_{el.lower()}', kref, 'Mean squared'
            f' displacement (Ueq = (2 U11 + U33)/3){sites_txt} of {el} in'
            ' Li3N from the anisotropic displacements of Table 1 of the'
            ' publication, refined from neutron time of flight diffraction'
            ' (KENS) on a single crystal at 20 C and 400 C (293 and 673 K),'
            ' with the uncertainties of U11 and U33 at 20 C added in'
            ' quadrature (none are given at 400 C).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round( u, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] },
              { 'temperatures_K' : [ 673.0 ],
                'msd_AA2' : [ round( u4, 5 ) ] } ] )
    rho, v = measured_velocities()
    rref = ref( [ 'W.Kress', 'H.Grimm', 'W.Press', 'J.Lefebvre' ],
                'Lattice vibrations in lithium nitride, Li3N', 'Physical'
                ' Review B 22 (1980) 4620-4625', 1980,
                '10.1103/PhysRevB.22.4620' )
    compare.export_literature(
        'kress1980_li3n_sound', rref,
        'Sound velocities of Li3N at room temperature (taken as 293 K) from'
        ' the elastic constants of Table II of the publication (c11 = 114,'
        ' c33 = 118, c44 = 17 and c66 = 38 GPa), which come from the slopes'
        ' of the acoustic branches measured by coherent inelastic neutron'
        ' scattering on a single crystal of 7Li3N, as v = sqrt(c/rho) with'
        f' the density of 7Li3N, {rho / 1e3:.4f} g/cm^3 (a = 3.652, c = 3.866'
        ' Aa), along (xi,0,0) (Gamma-M, the same in all directions of the'
        ' basal plane) and (0,0,xi) (Gamma-A), one series per wave.',
        'sound_velocity', [ { 'temperature_K' : 293.0, 'direction' : dn,
                              'branch' : b,
                              'velocity_m_per_s' : round( float( v[c_] ) ),
                              'method' : 'elastic constants' }
                            for dn, b, c_ in sound ] )
    compare.export_literature(
        'togo_phonondb_mp2251_li3n', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of Li3N calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-{mpid},'
        f' https://mdr.nims.go.jp/datasets/{uuid}, the same calculation as'
        f' the phonon spectra of {fn_phonondb}, along (xi,0,0) (Gamma-M) and'
        ' (0,0,xi) (Gamma-A) in reciprocal lattice units of its relaxed cell'
        ' (a = 3.6039, c = 3.8428 Aa), xi in steps of 0.01, one series per'
        ' branch, followed through crossings by the overlap of the'
        ' eigenvectors at neighbouring wave vectors. Imaginary frequencies'
        ' (unstable modes) are given as negative.', 'dispersion',
        [ { 'direction' : dn, 'xi' : b['xi'],
            'frequency_THz' : [ round( float( x ), 3 ) + 0.0 for x in br ] }
          for dn, b in ph_bands.items() for br in b['branches'] ],
        terms = 'CC-BY-4.0', stated_at = f'https://mdr.nims.go.jp/datasets/'
        f'{uuid}', calculated = True )

def main():
    plt = plots.plt()
    kress_check()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    plot_vdos( plt )
    plot_thermo()
    plot_cp_low( plt )
    plot_msd( plt )
    Tu = np.linspace( 5, 700, 70 )
    pu = phonopy_uij( Tu )
    plot_uij( plt, pu, Tu )
    print_uij( pu, Tu )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
