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
# entropy against NIST-JANAF, and total cross sections of the files of
# NCrystal 4.4.6 and results/ and of the phonondb variant. Also the files
# for ncrystal-datalib: validation plots, NIST-JANAF data and the phonondb
# variant.

import json

import NCrystal as NC
import numpy as np
from produce import a

from ncdataprep import compare, matutils, plots

fn = 'PbF2-beta_sg225_BetaLeadFlouride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
janaf_table = 'F-092'
elements = ( 'Pb', 'F' )

def files():
    return ( ( compare.old( 'a=5.9306 (Mills 2011)' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'a=5.9397 (Achary 2005)' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'a=5.9397, VDOS of phonondb mp-315' ),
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
    curves = [ ( compare.proposed( 'COD 9014557 (Achary 2005, a=5.9397)' ),
                 new, '-' ),
               ( compare.old( 'COD 9015789 (Mills 2011, a=5.9306)' ),
                 cif( 'cod_9015789.cif' ), '-' ),
               ( 'COD 9009027 (Wyckoff 1963, a=5.92732)',
                 cif( 'cod_9009027.cif' ), ':' ),
               ( 'COD 1530196 (Koto 1980, a=6.002)', cif( 'cod_1530196.cif' ),
                 '-.' ),
               ( 'mp-315 (DFT, a=5.916)', cif( 'mp-315.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'beta-PbF2 at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 315 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb mp-315'
                 ' (PBEsol, NIMS version)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = f'Materials Project mp-315 (total, a={am:.3f})' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 50 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table )
    dev = compare.plot_thermo( files()[1:], T, cp / 3, S / 3, 'NIST-JANAF',
                               1100 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 400, 500, 600, 1000 ) ) )

def plot_xs( plt ):
    # Total cross sections of the files of NCrystal 4.4.6 and results/ (and
    # the phonondb variant), at 293.15 and 77 K.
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

def msd( f, t = 293.0 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, negative where the measured entropy is higher), per data file,
    # at the temperatures of NIST-JANAF up to 600K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmax = 600 )
    out = []
    for _, f in files()[1:]:
        out.append( ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                      ( compare.entropy_file( f, T ) - S / 3 )
                      / ( 3 * compare.R ) ) )
    return list( T ), out

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    i298, i500 = T.index( 298.15 ), T.index( 500 )
    Tf, cpf, _ = compare.janaf( janaf_table )
    peak = cpf.argmax()
    mf, mp = ( msd( f ) for _, f in files()[1:] )
    reason = (
        'VDOS from the PBEsol phonon calculation of phonondb (mp-315, with'
        ' Born charges), made at a lattice parameter'
        f' {pct( cell_phonondb() / a - 1 )} below the measured one. Its mean'
        f' squared displacements at 293 K are {mp["Pb"]:.4f} (Pb) and'
        f' {mp["F"]:.4f} Aa^2 (F), against {mf["Pb"]:.4f} and {mf["F"]:.4f}'
        f' Aa^2 of {fn}. The entropy of NIST-JANAF at 298.15 K implies phonon'
        f' energies {pct( spd[i298] )} below its own ({fn}:'
        f' {pct( s[i298] )}).' )
    cp_comment = (
        'NIST-JANAF table F-092 (an evaluation, with Cp of beta-PbF2 from'
        ' enthalpy measurements from 321 to 1164 K). The harmonic Cv of'
        f' {fn} is {pct( c[i298] )} below Cp at 298.15 K and'
        f' {pct( c[i500] )} at 500 K. The phonon spectra of phonondb give a'
        f' Cv within {pct( max( abs( c - cpd ) ) )} of it up to 600 K, much'
        ' less than Cp exceeds Cv (by thermal expansion and anharmonicity),'
        ' so the heat capacity does not tell them apart. Above 500 K Cp rises'
        ' towards the superionic transition, with a peak of'
        f' {cpf[peak]:.0f} J/(K mol) of PbF2 at {Tf[peak]:g} K, which a'
        ' phonon spectrum does not describe: the plot ends at 600 K.' )
    s_comment = (
        'NIST-JANAF table F-092, whose entropy of beta-PbF2 is derived from'
        ' that of alpha-PbF2 and the transition at 583 K. It implies phonon'
        f' energies {pct( s[i298] )} below those of {fn} at 298.15 K and'
        f' {pct( s[i500] )} at 500 K, and {pct( spd[i298] )} and'
        f' {pct( spd[i500] )} below those of phonondb, as the phonons soften'
        ' with thermal expansion, which harmonic spectra at a fixed cell do'
        ' not include.' )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF.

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
xmax = 600

[[plot.data]]
literature = "janaf_f092_pbf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "janaf_f092_pbf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of PbF2 is shown: that of \
Dickens, Hutchings and Suck 1980 (inelastic neutron scattering) is not \
among the data used."
'''

def cell_phonondb():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )
    return d['cell'][0][0]

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
            ' Thermochemical Tables, Fourth Edition, table F-092 (lead'
            ' fluoride, beta)', 'publication' : 'Journal of Physical and'
            ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
            'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmax = 600 )
    origin = ( ' of beta-PbF2 per mol of PbF2, from 298.15 to 600 K, from'
               ' table F-092 of NIST-JANAF (the phase is metastable below the'
               ' transition from alpha-PbF2 at 583 K). Above 600 K the table'
               ' has the peak of the superionic transition. An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf_f092_pbf2', ref, 'Heat capacity Cp' + origin + ' Cp comes'
        ' from enthalpy measurements from 321 to 1164 K (Linsey 1970).',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f092_pbf2_entropy', ref, 'Entropy' + origin + ' The entropy'
        ' is derived from that of alpha-PbF2 and the enthalpy of the'
        ' transition, not from calorimetry of beta-PbF2 at low temperatures.',
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ], calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 315 )
    print( f'mp-315 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (NIST-JANAF '
               '38.133)' )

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
