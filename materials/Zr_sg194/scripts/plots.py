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
# the VDOS curve against the phonons of the Materials Project, msd against
# the model of Sears and Shelley, heat capacity and entropy against
# NIST-JANAF and total cross sections against EXFOR. Also the files for
# ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

el = 'Zr'
mpid = 131
janaf_table = 'Zr-002'
tmax = 1135
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Zr:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Stassis
# et al. 1978 (measured dispersion at room temperature).
sears = ( 91.224, 6.29, 302, 4.136, 0.440 )
exfor_sets = ( ( '30468008', 'Salama et al. 1973' ),
               ( '11635006', 'Joki et al. 1961' ),
               ( '21144003', 'Egelstaff 1952' ),
               ( '30726002', 'Rapeanu et al. 1973' ),
               ( '21842023', 'Koester et al. 1981' ),
               ( '10501018', 'Malik et al. 1970' ) )
exfor_cold = '11782006'
units = { 'EV' : 1.0, 'KEV' : 1e3, 'MEV' : 1e6, 'MILLI-EV' : 1e-3,
          'MICRO-EV' : 1e-6 }

def data_file():
    return matutils.subdir( 'results' ) / fn

def kept():
    return compare.old( 'Crocombette et al. 2015, kept' )

def sears_b( T ):
    # Model B (Aa^2) of Sears and Shelley (eqs. 14 and 15), above 0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu )

def mp():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons_mp.json'
                      ).read_text() )
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_mp.txt',
                       unpack = True )
    return d, E, g

def msd_at( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def exfor( s ):
    # As compare.exfor, also for other units of the energy.
    raw = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json'
                        ).read_text() )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    u = dict( zip( d['heads'], d['units'], strict = True ) )['EN']
    return ( np.asarray( cols['EN'] ) * units[u], np.asarray( cols['DATA'] ),
             cols )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Zr_sg194.ncmat, COD 9008523 (a=3.232, c=5.147)', new,
                 '-' ),
               ( 'mp-131 (DFT)', cif( 'mp-131.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} '
               '(0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Zr at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    d, Em, gm = mp()
    curves = ( ( kept(), compare.full_vdos( data_file() ) ),
               ( compare.candidate(
                   f'Materials Project mp-{mpid} (PBE, phonopy, '
                   f'{d["n_imaginary"]} imaginary modes on the mesh)' ),
                 ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, Cv at 100, 200,'
               ' 298.15K [J/(K mol)]: ' + ', '.join(
                   f'{compare.cv( E, g, t ):.2f}' for t in ( 100, 200,
                                                           298.15 ) ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    d, _, _ = mp()
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ts = np.linspace( 70, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Stassis et al. 1978)' )
    tm = [ float( t ) for t in d['temperatures'] ]
    ax.plot( tm, [ v['msd'] for v in d['temperatures'].values() ], 's',
             ms = 4, mfc = 'none', color = 'C2',
             label = f'Materials Project mp-{mpid} (phonopy)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmax )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t in ( 100, 293.15, 600, 1000 ):
        bf = b * msd_at( data_file(), t )
        print( f'B at {t}K: file {bf:.4f}, Sears and Shelley '
               f'{sears_b( t ):.4f} Aa^2, file/model-1 '
               f'{bf / sears_b( t ) - 1:+.1%}' )
    for t, v in d['temperatures'].items():
        print( f'mp-{mpid} at {t}K: msd {v["msd"]:.5f}, U_plane '
               f'{v["U_plane"]:.5f}, U_c {v["U_c"]:.5f} Aa^2, anisotropy '
               f'{v["anisotropy"]:.3f}; file msd '
               f'{msd_at( data_file(), float( t ) ):.5f} Aa^2' )
    print( f'mp-{mpid}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'a={d["a"]:.4f} c={d["c"]:.4f} Aa' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'Zr_sg194.ncmat', data_file() ), ),
                              janaf_table, tmax )
    T, cp, S = compare.janaf( janaf_table )
    E, g = compare.full_vdos( data_file() )
    for t, c, s, x in zip( T, cp, S, dev['Zr_sg194.ncmat'], strict = True ):
        if t in ( 100, 200, 298.15, 400, 600 ):
            print( f'T={t:g}K: Cv {compare.cv( E, g, t ):.2f}, Cp(JANAF) '
                   f'{c:.3f}, Cv/Cp-1 {x:+.3f}; S '
                   f'{compare.entropy( E, g, t ):.2f}, S(JANAF) {s:.3f}, '
                   f'S/S(JANAF)-1 {compare.entropy( E, g, t ) / s - 1:+.3f}' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 1e-3, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Zr_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs, _ = exfor( s )
        sel = ( E < 30 ) & ( E > 1e-3 )
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 1e-3, 2.6e-3 ), ( 2.6e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.3 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def plot_xs_cold( plt ):
    # Below the Bragg cut-off (2.61 meV): Palevsky 1955 at its three
    # temperatures (ratios below 2.4 meV, clear of the first Bragg edge).
    E, xs, cols = exfor( exfor_cold )
    T = np.asarray( cols['TEMP'] )
    Em = np.geomspace( 1e-4, 6e-3, 300 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( T ) ) ):
        m = NC.load( f'{data_file()};temp={t}K' )
        def model( e, m = m ):
            return m.scatter.xsect( ekin = e ) + m.absorption.xsect( ekin = e )
        k = t == T
        ax.plot( Em, model( Em ), color = f'C{i}', lw = 1,
                 label = f'Zr_sg194.ncmat, {t:g}K' )
        ax.plot( E[k], xs[k], 'o', ms = 3, color = f'C{i}',
                 label = f'Palevsky 1955, {t:g}K' )
        k &= E < 2.4e-3
        r = xs[k] / model( E[k] )
        print( f'Palevsky {t:g}K: data/file {r.min():.3f} to {r.max():.3f},'
               f' median {np.median( r ):.3f} ({k.sum()} points, '
               f'{1e3 * E[k].min():.2f} to {1e3 * E[k].max():.2f} meV)' )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_cold.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Zr-002 (zirconium, alpha)', 'Journal of '
             'Physical and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )

GAMMA_REASON = ( 'No evaluated electronic heat capacity coefficient of '
                 'zirconium was at hand, so the values include the '
                 'electronic part.' )

validation = f"""
# Validation of Zr_sg194.ncmat against measured total cross sections and
# evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Joki et al. 1961 agree within 3% (median) from 3 meV to 10 eV, \
Malik et al. 1970 and Koester et al. 1981 (shown on request) within 1.2%. \
Egelstaff 1952 is 4 to 10% above from 0.15 to 8 eV. Salama et al. 1973 \
scatter by up to 30% (5% errors stated). Rapeanu et al. 1973 are within 10% \
from 3.5 to 5.5 meV, but scatter from 12% to 250% above below the last Bragg \
edge (2.61 meV)."
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "30468008"

[[plot.data]]
exfor = "11635006"

[[plot.data]]
exfor = "21144003"

[[plot.data]]
exfor = "30726002"

[[plot.data]]
exfor = "21842023"
extra = true

[[plot.data]]
exfor = "10501018"
extra = true

[[plot]]
kind = "total_xs"
title = "below the Bragg cut-off"
cfg = ["temp=300K"]
extra_cfg = ["temp=120K", "temp=1039K"]
comment = "Below the last Bragg edge (2.61 meV) only absorption and \
inelastic scattering remain. Palevsky 1955 is 5 to 13% above Zr_sg194.ncmat \
at 300 K, and (shown on request) 16 to 38% above at 120 K and 37 to 48% \
above at 1039 K. A stiffer phonon spectrum, as the heat capacity calls for, \
would lower the curves further."
xmin = 3e-4
xmax = 5e-3

[[plot.data]]
exfor = "11782006"
extra_temperatures = [120, 1039]

# EXFOR data which is not used:
# - 14225003: a zirconia (ZrO2) crystal of unknown composition.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF from 100 K, including the electronic part. \
Zr_sg194.ncmat (from an embedded atom potential) is 2.8% above it at 100 K, \
which a harmonic heat capacity without the electronic part can not be: the \
phonon spectrum is too soft. Towards room temperature Cp exceeds the \
harmonic Cv by thermal expansion and anharmonicity."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_zr002_zr"
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "NIST-JANAF, including the electronic part. Zr_sg194.ncmat is \
6.0% above it at 100 K and 1.2% above at 298 K, which also points to a too \
soft phonon spectrum."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_zr002_zr_entropy"
gamma_reason = "{GAMMA_REASON}"
"""

def datalib():
    compare.export_validation( fn, validation )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    for ident, q, k, v, what in (
            ( 'janaf_zr002_zr', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_zr002_zr_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of alpha-zirconium from 100 to 1100 K, '
            'from table Zr-002 of NIST-JANAF. An evaluation of calorimetry, '
            'so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Zr_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_xs_exfor( plt )
    plot_xs_cold( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
