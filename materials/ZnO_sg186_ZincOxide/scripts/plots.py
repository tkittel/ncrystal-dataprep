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
# entropy against Robie and Hemingway (1995), msd against the measured
# displacements, and total cross sections of the file of NCrystal 4.4.6, the
# proposed file and the phonondb variant. Also the files for ncrystal-datalib:
# validation plots, the data of Robie and Hemingway, Sowa and Ahsbahs and
# Schreyer et al., and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

elements = ( 'Zn', 'O' )
# R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
# (1995), p. 227, zincite: T (K), Cp and S (J/(K mol ZnO)).
rh_T = ( 298.15, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300,
         1400, 1500, 1600, 1700, 1800 )
rh_cp = ( 40.42, 40.53, 44.56, 46.74, 48.22, 49.38, 50.37, 51.28, 52.13,
          52.94, 53.74, 54.52, 55.29, 56.06, 56.82, 57.58, 58.34 )
rh_S = ( 43.20, 43.45, 55.73, 65.93, 74.59, 82.11, 88.77, 94.76, 100.20,
         105.21, 109.85, 114.18, 118.25, 122.09, 125.74, 129.20, 132.52 )
# Measured isotropic displacements (Ueq or Uiso, Aa^2) at room temperature:
# Sowa and Ahsbahs 2006 (single crystal, COD 2300112) and Schreyer et al.
# 2014 (powder, COD 2300450).
ueq = ( ( 'Sowa and Ahsbahs 2006', 293, { 'Zn' : ( 0.0065, 0.0004 ),
                                          'O' : ( 0.0075, 0.0011 ) } ),
        ( 'Schreyer et al. 2014', 298, { 'Zn' : ( 0.00623, 0.00016 ),
                                         'O' : ( 0.00582, 0.00075 ) } ) )

def files():
    return ( ( compare.old( 'Kihara and Donnay 1985 at 473K' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Kihara and Donnay 1985 at 293K' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb mp-2133 (PBEsol)' ),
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
    curves = [ ( 'COD 9004178 (Kihara 1985, 293K), proposed', new, '-' ),
               ( 'COD 9004179 (Kihara 1985, 473K), NCrystal 4.4.6',
                 cif( 'cod_9004179.cif' ), '-' ),
               ( 'COD 2300112 (Sowa 2006)', cif( 'cod_2300112.cif' ), ':' ),
               ( 'COD 2300450 (Schreyer 2014)', cif( 'cod_2300450.cif' ),
                 '-.' ),
               ( 'mp-2133 (DFT)', cif( 'mp-2133.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'ZnO at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, _ = compare.mp_phonon_dos( 2133 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb mp-2133 '
                 '(PBEsol, version of NIMS MDR)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = 'Materials Project mp-2133 (total)' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( files()[1:], T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1800 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 400, 600, 1000, 1800 ) ) )
    return dev

def scaled_msd( f, s, t ):
    # msd per element of a data file at temperature t, with all phonon
    # energies scaled by s.
    c = NC.NCMATComposer( str( f ) )
    old = NC.createInfo( str( f ) )
    for di in old.dyninfos:
        e0, e1 = di.vdosOrigEgrid()
        c.set_dyninfo_vdos( di.atomData.displayLabel(), ( s * e0, s * e1 ),
                            di.vdosOrigDensity() )
    info = NC.directMultiCreate( c.create_ncmat(), f'temp={t}K' ).info
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 600, 40 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.2 ), sharey = True,
                             layout = 'constrained' )
    for lbl, f in files()[1:]:
        m = [ msd_at( f, t ) for t in T ]
        for ax, el in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[el] for v in m ], lw = 1, label = lbl )
    for ( lbl, t, u ), mk in zip( ueq, 'os', strict = True ):
        for ax, el in zip( axs, elements, strict = True ):
            ax.errorbar( t, u[el][0], u[el][1], fmt = mk, ms = 4, color = 'k',
                         mfc = 'none', label = lbl )
    for ax, el in zip( axs, elements, strict = True ):
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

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
    at = { t : T.index( t ) for t in ( 298.15, 400, 600, 1000, 1800 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    x = np.exp( s[at[298.15]] )
    msc = scaled_msd( f, x, 293 )
    rel = lambda a, b: f'{100 * ( a / b - 1 ):+.0f}%' # noqa: E731
    sowa = ueq[0][2]
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-2133, with Born charges) from which the curves of'
        f' {fn} were made. The entropy of Robie and Hemingway 1995 at 298.15'
        f' K implies phonon energies {pct( spd[at[298.15]] )} above its own'
        f' ({fn}: {pct( s[at[298.15]] )}). Its mean squared displacements'
        f' at 293 K are {mpd["Zn"]:.4f} (Zn) and {mpd["O"]:.4f} Aa^2 (O),'
        f' {rel( mpd["Zn"], sowa["Zn"][0] )} and'
        f' {rel( mpd["O"], sowa["O"][0] )} from the Ueq of Sowa and Ahsbahs'
        f' 2006 ({fn}: {rel( m["Zn"], sowa["Zn"][0] )} and'
        f' {rel( m["O"], sowa["O"][0] )}).' )
    cp_comment = (
        'Robie and Hemingway 1995 (an evaluation of calorimetric data). The'
        f' harmonic Cv of {fn} is {pct( c[at[298.15]] )} below Cp at 298.15'
        f' K and {pct( c[at[400]] )} at 400 K, that of phonondb'
        f' {pct( cpd[at[298.15]] )} and {pct( cpd[at[400]] )}. Cp exceeds'
        ' the harmonic Cv by thermal expansion and anharmonicity, more than'
        f' the two differ (by at most {pct( max( abs( c - cpd ) ) )} up to'
        f' {T[-1]:g} K), so the heat capacity does not tell them apart and'
        ' the plot ends at 400 K. No heat capacities of ZnO below 298.15 K'
        ' are among the data used.' )
    s_comment = (
        'Robie and Hemingway 1995 (at 298.15 K from the low temperature'
        ' calorimetry of Robie, Haselton and Hemingway 1989). The entropy'
        f' implies phonon energies {pct( s[at[298.15]] )} above those of'
        f' {fn} at 298.15 K, {pct( s[at[600]] )} at 600 K and'
        f' {pct( s[at[1000]] )} at 1000 K (phonondb {pct( spd[at[298.15]] )},'
        f' {pct( spd[at[600]] )} and {pct( spd[at[1000]] )}), and'
        f' {pct( s[at[1800]] )} below at 1800 K'
        f' (phonondb {pct( spd[at[1800]] )}), as the phonons soften with'
        ' thermal expansion.' )
    def msd_comment( el ):
        u, du = sowa[el]
        us, dus = ueq[1][2][el]
        return (
            f'Ueq of {el} from the anisotropic displacements of Sowa and'
            ' Ahsbahs 2006 (single crystal X-ray diffraction at 293 K):'
            f' {u:.4f}({1e4 * du:.0f}) Aa^2. {fn} gives {m[el]:.4f} Aa^2 at'
            f' 293 K ({rel( m[el], u )}), phonondb {mpd[el]:.4f} Aa^2'
            f' ({rel( mpd[el], u )}). With all phonon energies of {fn}'
            f' scaled by {x:.3f}, to match the entropy at 298.15 K, it would'
            f' be {msc[el]:.4f} Aa^2. Shown on request: Uiso of Schreyer et'
            ' al. 2014 (Rietveld refinement of X-ray diffraction on a powder'
            f' mixture at 298 K), {us:.5f}({1e5 * dus:.0f}) Aa^2. X-ray'
            ' displacements can be biased low by thermal diffuse scattering'
            ' and absorption.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "sowa2006_zno_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "schreyer2014_zno_{el.lower()}"
element = "{el}"
note = "powder mixture"
extra = true

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of Robie and Hemingway 1995 and the displacements of Zn and O from X-ray
# diffraction.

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
literature = "robie1995_zno"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1800

[[plot.data]]
literature = "robie1995_zno_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of ZnO is among the data'
                     ' used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of Robie and
    # Hemingway 1995, Sowa and Ahsbahs 2006 and Schreyer et al. 2014, and
    # the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    rref = ref( [ 'R.A.Robie', 'B.S.Hemingway' ], 'Thermodynamic properties'
                ' of minerals and related substances at 298.15 K and 1 bar'
                ' (10^5 pascals) pressure and at higher temperatures', 'U.S.'
                ' Geological Survey Bulletin 2131 (1995)', 1995,
                '10.3133/b2131' )
    origin = ( ' of zincite (hexagonal ZnO) per mol of ZnO, from 298.15 to'
               ' 1800 K, from the table of zincite on p. 227 of the'
               ' publication (hexagonal crystals to 1800 K). An evaluation of'
               ' calorimetric data, so shown as calculated.' )
    compare.export_literature(
        'robie1995_zno', rref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : list( rh_T ),
            'cp_J_per_K_mol' : list( rh_cp ) } ], calculated = True )
    compare.export_literature(
        'robie1995_zno_entropy', rref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : list( rh_T ),
            's_J_per_K_mol' : list( rh_S ) } ], calculated = True )
    sref = ref( [ 'H.Sowa', 'H.Ahsbahs' ], 'High-pressure X-ray investigation'
                ' of zincite ZnO single crystals using diamond anvils with an'
                ' improved shape', 'Journal of Applied Crystallography 39'
                ' (2006) 169-175', 2006, '10.1107/S0021889805042457' )
    cref = ref( [ 'M.Schreyer', 'L.Guo', 'S.Thirunahari', 'F.Gao',
                  'M.Garland' ], 'Simultaneous determination of several'
                ' crystal structures from powder mixtures: the combination of'
                ' powder X-ray diffraction, band-target entropy minimization'
                ' and Rietveld methods', 'Journal of Applied Crystallography'
                ' 47 (2014) 659-667', 2014, '10.1107/S1600576714003379' )
    for el in elements:
        e = el.lower()
        ( _, t, u ), ( _, ts, us ) = ( ( a, b, c[el] ) for a, b, c in ueq )
        compare.export_literature(
            f'sowa2006_zno_{e}', sref, 'Mean squared displacement (Ueq, the'
            f' mean of U11, U22 and U33) of {el} in ZnO, from the refinement'
            ' of single crystal X-ray diffraction (Mo Kalpha) at 293 K, as'
            ' given in COD entry 2300112 (cell a=3.2494, c=5.2054 Aa).', 'msd',
            [ { 'temperatures_K' : [ float( t ) ], 'msd_AA2' : [ u[0] ],
                'msd_err_AA2' : [ u[1] ] } ] )
        compare.export_literature(
            f'schreyer2014_zno_{e}', cref, 'Mean squared displacement (Uiso)'
            f' of {el} in ZnO, from the Rietveld refinement of X-ray'
            ' diffraction (Cu Kalpha) on a powder mixture with other phases'
            ' at 298 K, as given in COD entry 2300450.', 'msd',
            [ { 'temperatures_K' : [ float( ts ) ], 'msd_AA2' : [ us[0] ],
                'msd_err_AA2' : [ us[1] ] } ] )

def summary( dev ):
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 2133 )
    print( f'mp-2133 (total): mean energy '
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
               'Hemingway 21.60)' )
        x = np.exp( dev[lbl][1][0] )
        m = scaled_msd( f, x, 293.15 )
        print( f'{lbl}: with energies scaled by {x:.3f} (entropy at '
               '298.15K), msd at 293.15K [Aa^2]: '
               + ', '.join( f'{k} {v:.5f}' for k, v in m.items() ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    dev = plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary( dev )

if __name__ == '__main__':
    main()
