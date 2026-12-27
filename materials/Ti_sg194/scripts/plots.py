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
# the VDOS curve against the phonons of the Materials Project, msd, heat
# capacity and entropy against NIST-JANAF and total cross sections against
# EXFOR. Also the files for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

el = 'Ti'
mpid = 46
janaf_table = 'Ti-002'
tmax = 1166
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Ti:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Stassis
# et al. 1979 (the source of the VDOS curve, so not independent).
sears = ( 47.88, 8.74, 419, 3.772, 0.453 )
# N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
# Table 1: B 1.00(21) Aa^2 at 295(3) K, from Spreadborough and Christian
# 1959, not corrected for thermal diffuse scattering.
krishna = ( 295, 1.00, 0.21 )
exfor_sets = ( ( '11635004', 'Joki et al. 1961' ),
               ( '22241011', 'Koester et al. 1993' ),
               ( '11634002', 'Schmunk et al. 1960' ),
               ( '31581003', 'Kim et al. 2003' ),
               ( '12747002', 'Gabriel and Robson 1982' ) )

def data_file():
    return matutils.subdir( 'results' ) / fn

def kept():
    return compare.old( 'Stassis et al. 1979, kept' )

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
    f = { 'EV' : 1.0, 'MEV' : 1e6, 'MICRO-EV' : 1e-6 }[u]
    return np.asarray( cols['EN'] ) * f, np.asarray( cols['DATA'] )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Ti_sg194.ncmat, COD 9008517 (a=2.950, c=4.686)', new, '-' ),
               ( 'COD 9016190 (natural, a=2.95, c=4.68)',
                 cif( 'cod_9016190.cif' ), ':' ),
               ( 'COD 9017383 (natural)', cif( 'cod_9017383.cif' ), ':' ),
               ( 'mp-46 (DFT, a=2.935, c=4.639)', cif( 'mp-46.cif' ),
                 '--' ) ]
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
    ax.set_title( 'Ti at 293.15 K, structures compared' )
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
    ts = np.linspace( 100, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Stassis et al. 1979)' )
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
    bf = b * msd_at( data_file(), 293.15 )
    print( f'B at 293.15K: file {bf:.4f}, Sears and Shelley '
           f'{sears_b( 293.15 ):.4f} Aa^2; at {krishna[0]}K file '
           f'{b * msd_at( data_file(), krishna[0] ):.4f}, Gopi Krishna and '
           f'Sirdeshmukh {krishna[1]}({krishna[2]}) Aa^2' )
    for t, v in d['temperatures'].items():
        print( f'mp-{mpid} at {t}K: msd {v["msd"]:.5f}, U_plane '
               f'{v["U_plane"]:.5f}, U_c {v["U_c"]:.5f} Aa^2, anisotropy '
               f'{v["anisotropy"]:.3f}; file msd '
               f'{msd_at( data_file(), float( t ) ):.5f} Aa^2' )
    print( f'mp-{mpid}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'a={d["a"]:.4f} c={d["c"]:.4f} Aa' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'Ti_sg194.ncmat', data_file() ), ),
                              janaf_table, tmax )
    T, cp, S = compare.janaf( janaf_table )
    E, g = compare.full_vdos( data_file() )
    for t, c, s, x in zip( T, cp, S, dev['Ti_sg194.ncmat'], strict = True ):
        if t in ( 100, 200, 298.15, 400, 600 ):
            print( f'T={t:g}K: Cv {compare.cv( E, g, t ):.2f}, Cp(JANAF) '
                   f'{c:.3f}, Cv/Cp-1 {x:+.3f}; S '
                   f'{compare.entropy( E, g, t ):.2f}, S(JANAF) {s:.3f}' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 1e-7, 50, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Ti_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = exfor( s )
        sel = E < 50
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 1e-5 ), ( 1e-3, 3.1e-3 ), ( 3.1e-3, 0.1 ),
                        ( 0.02, 0.1 ), ( 0.1, 1 ), ( 1, 10 ), ( 10, 50 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.4 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Ti-002 (titanium, alpha)', 'Journal of Physical '
             'and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )

GAMMA_REASON = ( 'No evaluated electronic heat capacity coefficient of '
                 'titanium was at hand, so the values include the electronic '
                 'part.' )

validation = f"""
# Validation of Ti_sg194.ncmat against measured total cross sections and
# evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Schmunk et al. 1960 show the Bragg edges, and are 4 to 6% above \
Ti_sg194.ncmat below 0.1 eV, where absorption is a large part of the total. \
Joki et al. 1961 agree below 0.1 eV and are 2 to 4% below from 0.1 to 50 \
eV, Koester et al. 1993 (degassed metal, uncertainties 0.006 barn) 6 to 7% \
below at 1.26 to 18.6 eV. Far above the phonon energies, structure and \
phonons hardly matter. Kim et al. 2003 (shown on request) scatter from 12% \
below to 3 times above."
xmin = 1e-3
xmax = 50

[[plot.data]]
exfor = "11634002"

[[plot.data]]
exfor = "11635004"

[[plot.data]]
exfor = "22241011"

[[plot.data]]
exfor = "31581003"
extra = true

# EXFOR data which is not used:
# - 12747002 (Gabriel and Robson 1982): three points with ultracold neutrons
#   (0.2 to 0.3 micro-eV), 2 to 32% above with about 20% errors.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF from 100 K (its studies scatter by up to 2.5% below \
360 K). The values include the electronic part. Ti_sg194.ncmat, from phonons \
at 295 K, is 0.5% below at 100 K, close to the value that includes the \
electronic part: as the phonons of titanium stiffen on cooling, the curve \
is somewhat soft at low temperatures. Towards room temperature Cp exceeds \
the harmonic Cv by thermal expansion and anharmonicity."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_ti002_ti"
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "NIST-JANAF, including the electronic part. Ti_sg194.ncmat is \
3.4% below at 298 K."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_ti002_ti_entropy"
gamma_reason = "{GAMMA_REASON}"
"""

def datalib():
    compare.export_validation( fn, validation )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    for ident, q, k, v, what in (
            ( 'janaf_ti002_ti', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_ti002_ti_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of alpha-titanium from 100 to 1100 K, '
            'from table Ti-002 of NIST-JANAF. An evaluation of calorimetry, '
            'so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Ti_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
