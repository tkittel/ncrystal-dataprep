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
# VDOS curves (of the file, of phonondb and of the Materials Project), msd,
# heat capacity against NIST-JANAF, and total cross sections of the file.
# Also the files for ncrystal-datalib: validation plots, the data of
# NIST-JANAF and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from produce import a, cell_phonondb, fn, fn_phonondb

from ncdataprep import compare, matutils, plots

mpid = 981
janaf_table = 'F-102'
elements = ( 'Sr', 'F' )
fractions = { 'Sr' : 1 / 3, 'F' : 2 / 3 }

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    curves = [ ( 'new file (a=5.7996)', new, '-' ),
               ( 'COD 9009043 (Wyckoff 1963)', cif( 'cod_9009043.cif' ),
                 ':' ),
               ( 'COD 9016413 (strontiofluorite, a=5.713)',
                 cif( 'cod_9016413.cif' ), '--' ),
               ( 'mp-981 (DFT, a=5.7986)', cif( 'mp-981.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the new '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'SrF2 at 293.15 K, structures compared' )
    ax.set_xlim( 0.5, 7.0 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonondb' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, pheasy, a={am:.4f}Aa)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 60 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 1750, natoms = 3 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in d[:3] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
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

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, negative where the measured entropy is higher), per data file,
    # at the temperatures of NIST-JANAF from 100 to 1000K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 3 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 1000 ) }
    m, mpd = ( msd_at( f, 293 ) for _, f in files()[1:] )
    upto = at[298.15] + 1
    Tf, cpf, _ = compare.janaf( janaf_table, tmin = 1000, tmax = 1421 )
    sign = lambda x: 'above' if x > 0 else 'below' # noqa: E731
    def both( x, y ):
        # Two changes of the phonon energies, with their directions.
        if sign( x ) == sign( y ):
            return f'{pct( x )} and {pct( y )} {sign( y )}'
        return f'{pct( x )} {sign( x )} and {pct( y )} {sign( y )}'
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-981, with Born charges) from which the curves of'
        f' {fn} were made, at a lattice parameter'
        f' {pct( cell_phonondb() / a - 1 )} below the measured one. Its mean'
        f' squared displacements at 293 K are {mpd["Sr"]:.5f} (Sr) and'
        f' {mpd["F"]:.5f} Aa^2 (F), {rel( mpd["Sr"], m["Sr"] )} and'
        f' {rel( mpd["F"], m["F"] )} from those of {fn}. The entropy of'
        ' NIST-JANAF at 298.15 K implies phonon'
        f' energies {pct( spd[at[298.15]] )} {sign( spd[at[298.15]] )} its'
        f' own ({fn}: {pct( s[at[298.15]] )} {sign( s[at[298.15]] )}).' )
    cp_comment = (
        'NIST-JANAF table F-102 (an evaluation, with Cp up to 300 K from the'
        ' adiabatic calorimetry of Smith et al. from 11 to 300 K). The'
        f' harmonic Cv of {fn} is {100 * c[at[100]]:+.1f}%,'
        f' {100 * c[at[200]]:+.1f}% and {100 * c[at[298.15]]:+.1f}% from Cp'
        ' at 100, 200 and 298.15 K, that of phonondb'
        f' {100 * cpd[at[100]]:+.1f}%, {100 * cpd[at[200]]:+.1f}% and'
        f' {100 * cpd[at[298.15]]:+.1f}%. The two differ by at most'
        f' {pct( abs( c[:upto] - cpd[:upto] ).max() )} there, less than Cp'
        ' exceeds the harmonic Cv at 298.15 K (by thermal expansion and'
        ' anharmonicity), so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table F-102. The entropy implies phonon energies'
        f' {both( s[at[100]], s[at[298.15]] )} those of {fn} at 100 and'
        f' 298.15 K (phonondb: {both( spd[at[100]], spd[at[298.15]] )}),'
        f' and {pct( s[at[1000]] )} {sign( s[at[1000]] )} at 1000 K, as the'
        ' phonons soften with thermal expansion. Above 1000 K Cp rises'
        f' towards the superionic transition ({cpf[-1]:.0f} J/(K mol) of SrF2'
        f' at {Tf[-1]:g} K), as the F ions become mobile, which a phonon'
        ' spectrum does not describe: the plot ends at 1000 K.' )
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
xmax = 300

[[plot.data]]
literature = "janaf_f102_srf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_f102_srf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of SrF2 is shown. The'
                     ' phonon dispersion measured by Elcombe 1972 (inelastic'
                     ' neutron scattering) is not among the data used.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
            ' Thermochemical Tables, Fourth Edition, table F-102 (strontium'
            ' fluoride)', 'publication' : 'Journal of Physical and Chemical'
            ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
            'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    origin = ( ' of crystalline SrF2 (fluorite structure) per mol of SrF2,'
               f' from 100 to {T[-1]:g} K, from table F-102 of NIST-JANAF.'
               ' Up to 300 K the table follows the adiabatic calorimetry of'
               ' Smith et al. (11 to 300 K). Above 1000 K Cp rises towards'
               ' the superionic transition (1421 to 1484 K). An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf_f102_srf2', ref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f102_srf2_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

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
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
