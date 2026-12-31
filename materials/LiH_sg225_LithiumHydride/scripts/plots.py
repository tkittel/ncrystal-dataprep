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
# NIST-JANAF, msd of H and Li against measurements, and total cross sections
# of the old and new file and of the phonondb variant. Also the files for
# ncrystal-datalib: validation plots, the data of NIST-JANAF, of Boronat et
# al. 2004 and of Vidal and Vidal-Valat 1986, and the phonondb variant.

import csv
import json

import NCrystal as NC
import numpy as np
from produce import a, fn, fn_phonondb

from ncdataprep import compare, matutils, plots

janaf_table = 'H-014'
elements = ( 'H', 'Li' )
# Measured msd of H (Aa^2, per direction: the values of the paper are 3D,
# divided by 3), as given by Boronat et al., Phys. Rev. B 69 (2004) 174302
# (arXiv:cond-mat/0403322): their INS at 20.1K (with its uncertainty), and
# the extrapolation to 20K of the values of Vidal and Vidal-Valat 1986 (93
# to 293K) by Boronat et al. (README plot only).
ins_h = ( 20.1, 0.062 / 3, 0.001 / 3 )
extrapolated_h = ( 20, 0.0557 / 3 )

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '0.0151(2)' -> (0.0151, 0.0002).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def vidal():
    # Rows of input/vidal1986_tables1-2-4.csv (Vidal and Vidal-Valat 1986:
    # 7LiH, 7LiD, and Calder et al. 1962 as quoted in their Table 4, not
    # used), as {(compound, T): row}.
    f = matutils.subdir( 'input' ) / 'vidal1986_tables1-2-4.csv'
    with f.open() as fh:
        return { ( r['compound'], int( r['T'] ) ) : r for r in csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) }

def calder():
    # Table 1 of Calder et al. 1962 (natural LiH, room temperature): B and
    # its error (Aa^2) as {(atom, method): (B, error)}.
    f = matutils.subdir( 'input' ) / 'calder1962_table1.csv'
    with f.open() as fh:
        return { ( r['atom'], r['method'] ) : ( float( r['value'] ),
                                                float( r['sd'] ) )
                 for r in csv.DictReader( line for line in fh
                                          if not line.startswith( '#' ) )
                 if r['quantity'] == 'B (A^2)' }

# The neutron values of Calder et al. used, per element (H: Bragg and
# incoherent elastic scattering combined):
calder_neutron = { 'H' : ( 'H', 'neutrons combined' ),
                   'Li' : ( 'Li', 'neutrons' ) }

# B = 8 pi^2 <u^2>:
B2MSD = 1 / ( 8 * np.pi**2 )

def measured_msd( key, el ):
    # [(T, msd, uncertainty)] in K and Aa^2 of 7LiH (key '7LiH', from B of
    # the iterative Fourier method of Vidal and Vidal-Valat, preferred by
    # the authors, Table 4, with the sigma of their least squares refinement
    # of the same data) or of the neutron diffraction of Calder et al. 1962
    # (key 'Calder1962', room temperature taken as 293K), for element el
    # ('Li' or 'H').
    if key == 'Calder1962':
        b, e = calder()[calder_neutron[el]]
        return [ ( 293, b * B2MSD, e * B2MSD ) ]
    x = 'Li' if el == 'Li' else 'X'
    return [ ( t, float( r[f'B_{x}_iter'] ) * B2MSD,
               float( r[f'sB_{x}_LINEX'] ) * B2MSD )
             for ( c, t ), r in sorted( vidal().items() ) if c == key ]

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
                 'NIMS MDR)' )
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

def msd_el( f, T, el ):
    out = []
    for t in T:
        info = NC.createInfo( f'{f};temp={t}K' )
        out.append( { a.atomData.displayLabel() : a.msd
                      for a in info.atominfos }[el] )
    return np.array( out )

def plot_msd( plt ):
    T = np.linspace( 5, 500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    lbls = ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
             compare.candidate( 'phonondb (PBEsol, NIMS MDR)' ) )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( _, f ), lbl, st in zip( files()[1:], lbls,
                                      compare.styles( lbls ), strict = True ):
            ax.plot( T, msd_el( f, T, el ), label = lbl if last else None,
                     **st )
        for key, mk, lbl in ( ( '7LiH', 'o', 'Vidal and Vidal-Valat 1986'
                                ' (7LiH, neutron)' ),
                              ( 'Calder1962', 's', 'Calder et al. 1962'
                                ' (natural LiH, neutron)' ) ):
            t, u, e = zip( *measured_msd( key, el ), strict = True )
            ax.errorbar( t, u, e, fmt = mk, ms = 4, color = 'k',
                         mfc = 'none', label = compare.measured( lbl )
                         if last else None )
        if el == 'Li':
            b, e = calder()[( 'Li', 'X-rays' )]
            ax.errorbar( [ 293 ], [ b * B2MSD ], [ e * B2MSD ], fmt = '^',
                         ms = 4, color = 'grey', mfc = 'none', label =
                         'Calder et al. 1962, X-ray (form factor dependent)' )
        if el == 'H':
            ax.errorbar( [ ins_h[0] ], [ ins_h[1] ], [ ins_h[2] ], fmt = 'D',
                         ms = 4, color = 'k', label = compare.measured(
                             'INS, Boronat et al. 2004' ) )
            ax.plot( [ extrapolated_h[0] ], [ extrapolated_h[1] ], 'v',
                     ms = 4, color = 'grey', mfc = 'none', label =
                     'Vidal 1986 extrapolated to 20K by Boronat et al.' )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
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

# The measured displacements shown, per element: (note, literature id).
shown = { 'H' : ( ( 'inelastic neutron scattering at 20.1 K',
                    'boronat2004_lih_h_ins' ),
                  ( 'diffraction on 7LiH', 'vidal1986_lih_h' ),
                  ( 'diffraction of Calder et al. 1962',
                    'calder1962_lih_h' ) ),
          'Li' : ( ( 'diffraction on 7LiH', 'vidal1986_lih_li' ),
                   ( 'diffraction of Calder et al. 1962',
                     'calder1962_lih_li' ) ) }

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 900 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m293 = { k : msd( g, [ 293 ] )[0] for k, g in ( ( 'f', f ),
                                                    ( 'p', fpd ) ) }
    m20 = { k : msd( g, [ 20.1 ] )[0] for k, g in ( ( 'f', f ),
                                                    ( 'p', fpd ) ) }
    _, ui, ei = ins_h
    vh = { el : measured_msd( '7LiH', el ) for el in elements }
    ch = { el : measured_msd( 'Calder1962', el )[0] for el in elements }
    uv, uc = vh['H'][-1][1], ch['H'][1]
    li293 = { k : msd_el( g, [ 293 ], 'Li' )[0] for k, g in ( ( 'f', f ),
                                                            ( 'p', fpd ) ) }
    assert vh['H'][-1][0] == 293
    mom = { k : h_moments( *compare.full_vdos( g, 'H' ), 20.1 )
            for k, g in ( ( 'f', f ), ( 'p', fpd ) ) }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    rel1 = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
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
        f' {rel( m293["f"], uv )}), as it has less weight at low energies,'
        f' and that of Li, {li293["p"]:.4f} Aa^2, is'
        f' {rel( li293["p"], vh["Li"][-1][1] )} ({fn}:'
        f' {rel( li293["f"], vh["Li"][-1][1] )}).'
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
    def vtxt( el ):
        # The values of Vidal and Vidal-Valat for el against both curves.
        out = []
        for t, u, e in vh[el]:
            a, b = ( msd_el( g, [ t ], el )[0] for g in ( f, fpd ) )
            out.append( f'{u:.4f}({1e4 * e:.0f}) Aa^2 at {t} K ({fn}'
                        f' {rel1( a, u )}, phonondb {rel1( b, u )})' )
        return ', '.join( out[:-1] ) + ' and ' + out[-1]
    def rise( el, g ):
        # The rise of the msd of el from 93 to 293 K.
        return msd_el( g, [ 293 ], el )[0] - msd_el( g, [ 93 ], el )[0]
    def rise_txt( el ):
        ( _, u0, e0 ), ( _, u1, e1 ) = vh[el][0], vh[el][-1]
        r = u1 - u0
        return ( f'From 93 to 293 K the measured msd of {el} rises by'
                 f' {r:.4f}({1e4 * np.hypot( e0, e1 ):.0f}) Aa^2, that of'
                 f' {fn} by {rise( el, f ):.4f} ({rel( rise( el, f ), r )}),'
                 f' that of phonondb by {rise( el, fpd ):.4f}'
                 f' ({rel( rise( el, fpd ), r )}).' )
    vidal_txt = (
        'Vidal and Vidal-Valat 1986 (neutron diffraction on a single crystal'
        ' of 7LiH, corrected for absorption, extinction and thermal diffuse'
        ' scattering, B of the iterative Fourier method, which they prefer,'
        ' Table 4 of the publication, divided by 8 pi^2, with the standard'
        ' deviations of their least squares refinement, within 1% of it)' )
    calder_txt = (
        'Calder et al. 1962 (neutron diffraction on a single crystal and'
        ' elastic incoherent scattering of a powder of natural LiH at room'
        ' temperature, taken as 293 K, Table 1 of the publication)' )
    msd_comment = (
        'Mean squared displacements of H (along a direction) from'
        ' incoherent inelastic neutron scattering at 20.1 K (Boronat et al.'
        ' 2004, a third of their value in three dimensions), from'
        f' {vidal_txt} and from {calder_txt}.'
        f' At 20.1 K {fn} gives {m20["f"]:.4f} Aa^2 and phonondb'
        f' {m20["p"]:.4f} Aa^2, measured {ui:.4f}({1e4 * ei:.0f}) Aa^2. Vidal'
        f' and Vidal-Valat give {vtxt( "H" )}. {rise_txt( "H" )} Their value'
        ' at 93 K is below that at 20.1 K of Boronat et al., although the msd'
        ' can only rise with temperature, so one of the two (or both) is off'
        f' by at least {pct( vh["H"][0][1] / ui - 1 )}. Calder et al. give'
        f' {uc:.4f} Aa^2 at 293 K ({fn} {rel( m293["f"], uc )}, phonondb'
        f' {rel( m293["p"], uc )}). The extrapolation to 20 K of the values of'
        ' Vidal and Vidal-Valat by Boronat et al. is not shown. The same'
        ' spectrum of H at 20.1 K gives a mean kinetic energy of 80(1) meV and'
        f' an Einstein energy of 109.2(9) meV: {fn} gives {mom["f"][0]:.1f}'
        f' and {mom["f"][1]:.1f} meV, phonondb {mom["p"][0]:.1f} and'
        f' {mom["p"][1]:.1f} meV.' )
    uli = ch['Li']
    xb, xe = calder()[( 'Li', 'X-rays' )]
    msd_li_comment = (
        f'Mean squared displacements of Li (along a direction) from'
        f' {vidal_txt}: {vtxt( "Li" )}. {rise_txt( "Li" )} The curves are'
        ' for natural Li, 1.1% lighter than 7Li, which raises their msd by'
        ' at most about 1%. Calder et al. 1962 (neutron diffraction on a'
        ' single crystal of natural LiH at room temperature, taken as 293 K)'
        f' give {uli[1]:.4f}({1e4 * uli[2]:.0f}) Aa^2 ({fn}'
        f' {rel( msd_el( f, [ 293 ], "Li" )[0], uli[1] )}, phonondb'
        f' {rel( msd_el( fpd, [ 293 ], "Li" )[0], uli[1] )}). Their X-ray'
        f' value, {xb * B2MSD:.4f}({1e4 * xe * B2MSD:.0f}) Aa^2, is not'
        ' shown: it depends on the form factor assumed for Li and has no'
        ' correction for thermal diffuse scattering.' )
    def msd_data( el ):
        return ''.join( f'''\
[[plot.data]]
literature = "{ident}"
element = "{el}"
note = "{note}"

''' for note, ident in shown[el] )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the measured displacements of H and Li.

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

{msd_data( 'H' )}[[plot]]
kind = "msd"
title = "displacements of Li"
cfg = [""]
comment = {q( msd_li_comment )}
xmin = 5
xmax = 900

{msd_data( 'Li' )}[[plot]]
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
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # of Boronat et al. 2004 and of Vidal and Vidal-Valat 1986, and the data
    # file with the phonon spectra of phonondb.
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
    t, u, e = ins_h
    compare.export_literature(
        'boronat2004_lih_h_ins', bref,
        'Mean squared displacement of H in LiH (natural Li, polycrystal) at'
        ' 20.1 K, from the spectrum of H measured by incoherent inelastic'
        ' neutron scattering (TOSCA-II, ISIS), Section II of the'
        ' publication: 0.062(1) Aa^2 in three dimensions, divided by 3 here'
        ' (along a direction).', 'msd', [ {
            'temperatures_K' : [ t ], 'msd_AA2' : [ round( u, 5 ) ],
            'msd_err_AA2' : [ round( e, 5 ) ] } ] )
    vref = { 'authors' : [ 'J.P.Vidal', 'G.Vidal-Valat' ], 'title' :
             'Accurate Debye-Waller factors of 7LiH and 7LiD by neutron'
             ' diffraction at three temperatures', 'publication' : 'Acta'
             ' Crystallographica B42 (1986) 131-137', 'year' : 1986,
             'doi' : '10.1107/S0108768186098476' }
    rows = vidal()
    for el, x in ( ( 'H', 'X' ), ( 'Li', 'Li' ) ):
        r = [ ( t, rows[( '7LiH', t )] ) for t in ( 93, 160, 293 ) ]
        compare.export_literature(
            f'vidal1986_lih_{el.lower()}', vref,
            f'Isotropic temperature factor B of {el} in 7LiH at 93, 160 and'
            ' 293 K, from neutron diffraction (D9, ILL, 0.5465 Aa) on a single'
            ' crystal, corrected for absorption, extinction and thermal'
            ' diffuse scattering, from the iterative Fourier method, which the'
            ' authors prefer (Table 4 of the publication), with the standard'
            ' deviations of their least squares refinement (LINEX) of the same'
            ' data, whose B are within 1%.',
            'debye_waller_b', [ {
                'temperatures_K' : [ float( t ) for t, _ in r ],
                'b_AA2' : [ float( v[f'B_{x}_iter'] ) for _, v in r ],
                'b_err_AA2' : [ float( v[f'sB_{x}_LINEX'] ) for _, v in r ]
            } ] )
    cref = { 'authors' : [ 'R.S.Calder', 'W.Cochran', 'D.Griffiths',
                           'R.D.Lowde' ], 'title' : 'An X-ray and neutron'
             ' diffraction analysis of lithium hydride', 'publication' :
             'Journal of Physics and Chemistry of Solids 23 (1962) 621-632',
             'year' : 1962, 'doi' : '10.1016/0022-3697(62)90522-X' }
    how = { 'H' : 'from the Bragg intensities of a single crystal and the'
            ' elastic incoherent scattering of a powder combined',
            'Li' : 'from the Bragg intensities of a single crystal' }
    for el in elements:
        b, e = calder()[calder_neutron[el]]
        compare.export_literature(
            f'calder1962_lih_{el.lower()}', cref,
            f'Isotropic temperature factor B of {el} in LiH (natural Li) at'
            f' room temperature (taken as 293 K), {how[el]} (Bragg'
            ' intensities corrected for extinction), Table 1 of the'
            ' publication.', 'debye_waller_b', [ {
                'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                'b_err_AA2' : [ e ] } ] )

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
