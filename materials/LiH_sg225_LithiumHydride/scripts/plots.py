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
# curves (of the file and of phonondb), heat capacity and entropy against
# NIST-JANAF, msd of H against measurements, and total cross sections of the
# old and new file and of the phonondb variant. Also the files for
# ncrystal-datalib: validation plots, the data of NIST-JANAF and of Boronat
# et al. 2004 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from produce import a, fn, fn_phonondb

from ncdataprep import compare, matutils, plots

janaf_table = 'H-014'
elements = ( 'H', 'Li' )
# Measured msd of H (Aa^2, per direction: the values of the paper are 3D,
# divided by 3), as given by Boronat et al., Phys. Rev. B 69 (2004) 174302
# (arXiv:cond-mat/0403322): their INS at 20K, the neutron diffraction of
# Vidal and Vidal-Valat (Acta Cryst. B 42 (1986) 131) at 293K and as they
# extrapolated it to 20K, and Calder et al. (J. Phys. Chem. Solids 23 (1962)
# 621) at room temperature.
msd_h = ( ( 'INS, Boronat et al. 2004', 20.1, 0.062 / 3 ),
          ( 'Vidal and Vidal-Valat 1986', 20, 0.0557 / 3 ),
          ( 'Vidal and Vidal-Valat 1986', 293, 0.0650 / 3 ),
          ( 'Calder et al. 1962', 293, 0.068 / 3 ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n, **kw: plots.bragg_from_cif( inp / n, new.info, # noqa: E731
                                               **kw )
    curves = [ ( 'new file (a=4.0834)', new, '-' ),
               ( 'old file, COD 2102764 (LiD, a=4.0735)',
                 cif( 'cod_2102764.cif', remap = [ ( 'D', 'H' ) ] ), '-' ),
               ( 'COD 1010895 (Zintl 1935, a=4.085)', cif( 'cod_1010895.cif' ),
                 ':' ),
               ( 'COD 9008668 (Wyckoff 1963, a=4.0271)',
                 cif( 'cod_9008668.cif' ), '-.' ),
               ( 'mp-23703 (DFT, a=4.017)', cif( 'mp-23703.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 5.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'LiH at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 23703 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = f'Materials Project mp-23703 (total, a={am:.3f})' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 150 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table )
    sel = ( T >= 100 ) & ( T <= 900 )
    dev = compare.plot_thermo( files()[1:], T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 900 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

def msd( f, T ):
    return np.array( [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                       for t in T ] )

def plot_msd( plt ):
    T = np.linspace( 5, 900, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, f in files()[1:]:
        ax.plot( T, msd( f, T ), lw = 1, label = lbl )
    for ( lbl, t, u ), mk in zip( msd_h, 'osDv', strict = True ):
        ax.plot( t, u, mk, ms = 4, color = 'k', mfc = 'none', label = lbl )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd of H [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def h_moments( E, g, t ):
    # Mean kinetic energy (meV, 3D) and Einstein energy (meV) of a VDOS at
    # temperature t, as defined by Boronat et al. 2004 (eq. 3).
    x = E[1:] / ( 2 * compare.KB * t )
    ec = np.concatenate( ( [ 2 * compare.KB * t ], E[1:] / np.tanh( x ) ) )
    return ( 750 * np.trapezoid( g * ec, E ),
             1e3 * np.sqrt( np.trapezoid( g * E**2, E ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file (and the phonondb
    # variant), at 293.15 and 77 K.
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

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF from 100 to 900K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 2 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

# The measured msd of H shown (label, id, temperature, msd and its
# uncertainty in Aa^2, per direction): those of msd_h, without the
# extrapolation to 20K of the values of Vidal and Vidal-Valat.
shown_h = ( ( 'inelastic neutron scattering at 20.1 K',
              'boronat2004_lih_h_ins', 20.1, 0.062 / 3, 0.001 / 3 ),
            ( 'diffraction of Vidal and Vidal-Valat 1986',
              'boronat2004_lih_h_vidal', 293, 0.0650 / 3, 0.0006 / 3 ),
            ( 'diffraction of Calder et al. 1962',
              'boronat2004_lih_h_calder', 293, 0.068 / 3, 0.001 / 3 ) )

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 900 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m293 = { k : msd( g, [ 293 ] )[0] for k, g in ( ( 'f', f ),
                                                    ( 'p', fpd ) ) }
    m20 = { k : msd( g, [ 20.1 ] )[0] for k, g in ( ( 'f', f ),
                                                    ( 'p', fpd ) ) }
    ( _, _, _, ui, ei ), ( _, _, _, uv, _ ), ( _, _, _, uc, _ ) = shown_h
    mom = { k : h_moments( *compare.full_vdos( g, 'H' ), 20.1 )
            for k, g in ( ( 'f', f ), ( 'p', fpd ) ) }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    ks = ( at[200], at[298.15], at[500] )
    cell = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['cell'][0][0]
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-23703, with Born charges) from which the curves of'
        f' {fn} were made, at its relaxed cell, with a lattice parameter'
        f' {pct( cell / a - 1 )} smaller than measured.'
        f' Its mean squared displacement of H at 293 K, {m293["p"]:.4f}'
        f' Aa^2, is {rel( m293["p"], uv )} from that measured by neutron'
        f' diffraction by Vidal and Vidal-Valat 1986 ({fn}:'
        f' {rel( m293["f"], uv )}), as it has less weight at low energies.'
        f' Its harmonic Cv is {pct( cpd[at[100]] )} below Cp of NIST-JANAF'
        f' at 100 K ({fn}: {pct( c[at[100]] )}), and the entropy implies'
        f' phonon energies {pct( spd[at[298.15]] )} below its own at 298.15 K'
        f' ({fn}: {pct( s[at[298.15]] )}).' )
    cp_comment = (
        'NIST-JANAF table H-014 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {pct( c[at[100]] )}, {pct( c[at[200]] )} and'
        f' {pct( c[at[298.15]] )} below Cp at 100, 200 and 298.15 K, that of'
        f' phonondb {pct( cpd[at[100]] )}, {pct( cpd[at[200]] )} and'
        f' {pct( cpd[at[298.15]] )}. At 298.15 K the two differ by'
        f' {pct( c[at[298.15]] - cpd[at[298.15]] )}, less than Cp exceeds'
        ' the harmonic Cv of either (by thermal expansion and'
        ' anharmonicity), so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table H-014. The entropy implies phonon energies which'
        f' differ from those of {fn} by {signed( s[k] for k in ks )} at 200,'
        f' 298.15 and 500 K (phonondb {signed( spd[k] for k in ks )}),'
        ' positive where the measured entropy is lower: both sets of curves'
        f' are too stiff, phonondb more so. At 900 K the differences are'
        f' {signed( ( s[at[900]], spd[at[900]] ) )}, as the phonons soften'
        ' with thermal expansion.' )
    msd_comment = (
        'Mean squared displacements of H (per direction, a third of the'
        ' values of the publications) from incoherent inelastic neutron'
        ' scattering at 20.1 K (Boronat et al. 2004) and from neutron'
        ' diffraction at room temperature (Vidal and Vidal-Valat 1986 and'
        ' Calder et al. 1962, taken as 293 K, as quoted by Boronat et al.).'
        f' At 20.1 K {fn} gives {m20["f"]:.4f} Aa^2 and phonondb'
        f' {m20["p"]:.4f} Aa^2, measured {ui:.4f}({1e4 * ei:.0f}) Aa^2. At'
        f' 293 K {fn} gives {m293["f"]:.4f} Aa^2 ({rel( m293["f"], uv )} and'
        f' {rel( m293["f"], uc )} from the two measurements) and phonondb'
        f' {m293["p"]:.4f} Aa^2 ({rel( m293["p"], uv )} and'
        f' {rel( m293["p"], uc )}). The extrapolation to 20 K of the values'
        ' of Vidal and Vidal-Valat (93 to 293 K) by Boronat et al. is not'
        ' shown. The same spectrum of H at 20.1 K gives a mean kinetic energy'
        f' of 80(1) meV and an Einstein energy of 109.2(9) meV: {fn} gives'
        f' {mom["f"][0]:.1f} and {mom["f"][1]:.1f} meV, phonondb'
        f' {mom["p"][0]:.1f} and {mom["p"][1]:.1f} meV.' )
    msd_data = ''.join( f'''\
[[plot.data]]
literature = "{ident}"
element = "H"
note = "{note}"

''' for note, ident, *_ in shown_h )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the measured displacements of H.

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
literature = "janaf_h014_lih"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 900

[[plot.data]]
literature = "janaf_h014_lih_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of H"
cfg = [""]
comment = {q( msd_comment )}
xmin = 5
xmax = 900

{msd_data}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of LiH is shown. The'
                     ' moments of the spectrum of H measured by inelastic'
                     ' neutron scattering at 20.1 K (Boronat et al. 2004)'
                     ' are compared in the comment of the plot of the'
                     ' displacements of H.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of Boronat et al. 2004, and the data file with the phonon spectra
    # of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table H-014 (lithium'
             ' hydride)', 'publication' : 'Journal of Physical and Chemical'
             ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    origin = ( ' of crystalline LiH per mol of LiH, from 100 to'
               f' {T[-1]:g} K, from table H-014 of NIST-JANAF (melting point'
               ' 961.8 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_h014_lih', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_h014_lih_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    bref = { 'authors' : [ 'J.Boronat', 'C.Cazorla', 'D.Colognesi',
                           'M.Zoppi' ], 'title' : 'Quantum hydrogen'
             ' vibrational dynamics in LiH: new neutron measurements and'
             ' variational Monte Carlo simulations', 'publication' :
             'Physical Review B 69 (2004) 174302', 'year' : 2004,
             'doi' : '10.1103/PhysRevB.69.174302' }
    origins = (
        'Mean squared displacement of H in LiH (natural Li, polycrystal) at'
        ' 20.1 K, from the spectrum of H measured by incoherent inelastic'
        ' neutron scattering (TOSCA-II, ISIS), Section II of the'
        ' publication: 0.062(1) Aa^2 in three dimensions, divided by 3 here'
        ' (along a direction).',
        'Mean squared displacement of H in 7LiH at room temperature (293 K),'
        ' from the neutron diffraction of J. P. Vidal and G. Vidal-Valat,'
        ' Acta Crystallographica B 42 (1986) 131, as quoted in Section IV of'
        ' the publication: 0.0650(6) Aa^2 in three dimensions, divided by 3'
        ' here (along a direction).',
        'Mean squared displacement of H in LiH at room temperature (taken'
        ' as 293 K), from the neutron diffraction of R. S. Calder, W.'
        ' Cochran, D. Griffiths and R. D. Lowde, Journal of Physics and'
        ' Chemistry of Solids 23 (1962) 621, as quoted in Section IV of the'
        ' publication: 0.068(1) Aa^2 in three dimensions, divided by 3 here'
        ' (along a direction).' )
    for ( _, ident, t, u, e ), origin in zip( shown_h, origins,
                                              strict = True ):
        compare.export_literature(
            ident, bref, origin, 'msd', [ {
                'temperatures_K' : [ float( t ) ],
                'msd_AA2' : [ round( u, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] } ] )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 20 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    E, ph = read_curves()
    curves = [ ( lbl, compare.full_vdos( f, 'H' ) ) for lbl, f in files()[1:] ]
    curves.append( ( 'phonopy', ( E, ph['H'] / np.trapezoid( ph['H'], E ) ) ) )
    for lbl, ( e, g ) in curves:
        k, w = h_moments( e, g, 20.1 )
        print( f'H, {lbl}: at 20.1K mean kinetic energy {k:.1f} meV, '
               f'Einstein energy {w:.1f} meV (measured 80(1) and 109.2(9))' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (NIST-JANAF '
               '10.019)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
