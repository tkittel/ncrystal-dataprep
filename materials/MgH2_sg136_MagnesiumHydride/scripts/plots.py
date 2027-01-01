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
# VDOS curves (of the file, phonondb and the Materials Project, also per
# principal axis of the displacements), heat capacity and entropy against
# NIST-JANAF and Bogdanovic et al. 1999, msd, and total cross sections
# against those measured by Granada et al. 2021. Also the files for
# ncrystal-datalib: validation plots, the data of NIST-JANAF and Bogdanovic
# et al. 1999, and the data file with the VDOS curves of phonondb.

import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_phonondb, fn_x0304

from ncdataprep import compare, matutils, plots, review

elements = ( 'H', 'Mg' )
janaf_table = 'H-056'
OLD = compare.old( 'Campi and Bernasconi (PBE), no uij' )
NEW = compare.proposed( 'the same VDOS, uij of phonondb' )
ALT = compare.candidate( 'phonondb mp-23710 (PBEsol), VDOS and uij' )
ALT_MP = compare.candidate( 'Materials Project mp-23710 (pheasy)' )

# B. Bogdanovic et al., J. Alloys Compd. 282 (1999) 84, p. 88, from the
# adiabatic and DSC calorimetry of U. Wolf et al. (their ref. 21): standard
# entropy S(298 K) = 30.64(5) J/(K mol), and Cp(T) = 2.8711 + 0.11061 T +
# 68611 / T^2 J/(K mol) from 298 to 373 K.
bogdanovic_s = ( 298.15, 30.64, 0.05 )
# NIST-JANAF H-056: S(298.15 K) = 31.09(84) J/(K mol).
janaf_s298 = ( 31.09, 0.84 )
bogdanovic_t = ( 298.15, 310.0, 323.15, 335.0, 348.15, 360.0, 373.15 )

def bogdanovic_cp( t ):
    return 2.8711 + 0.11061 * t + 68611.0 / t**2

# The sharp peak of the INS spectrum of MgH2 (TOSCA, ISIS), "near 75 meV"
# in the text of H. G. Schimmel et al., Mater. Sci. Eng. B 108 (2004) 38.
schimmel_peak = 75.0
# Mg in MgD2 at 260 K: Biso 0.56(5) Aa^2 from neutron powder diffraction (D1A,
# ILL), Table 1 of M. Bortz et al., J. Alloys Compd. 287 (1999) L4.
bortz_mg = ( 260, 0.56 / ( 8 * np.pi**2 ), 0.05 / ( 8 * np.pi**2 ) )
# H in MgH2 at 7 K: u^2 of the Debye-Waller factor fitted to the INS spectrum
# (SEQUOIA, SNS) in its multiphonon correction, 0.019 Aa^2, as quoted by V.
# E. Antonov et al., J. Alloys Compd. 905 (2022) 164208, Section 2.
kolesnikov_h = ( 7, 0.019 )

def path( where, f ):
    return matutils.subdir( where ) / f

def files():
    return ( ( OLD, path( 'input', fn ) ), ( NEW, path( 'output', fn ) ),
             ( ALT, path( 'output', fn_phonondb ) ) )

def phonopy( key ):
    E, c = review.read_curves( path( 'output', f'vdos_{key}.txt' ) )
    return E, c

def plot_structures():
    inp = matutils.subdir( 'input' )
    old = review.load( inp / fn, ';comp=bragg' )
    new = review.load( path( 'output', fn ), ';comp=bragg' )
    cif = lambda n, **kw: plots.bragg_from_cif( # noqa: E731
        inp / n, old.info, **kw )
    structs = [
        ( 'NCrystal 4.4.6 (COD 4124639, H x=0.306)', old, '-' ),
        ( 'with uij of phonondb', new, '-' ),
        ( 'with uij, H x=0.304 (Bortz et al. 1999, MgD2)', review.load(
            path( 'output', fn_x0304 ), ';comp=bragg' ), '-.' ),
        ( 'COD 2310994 (MgD2, D->H)', cif( 'cod_2310994.cif', remap = [
            ( 'D', 'H' ) ] ), ':' ),
        ( 'mp-23710 (DFT)', cif( 'mp-23710.cif' ), '--' ) ]
    review.print_distances( structs, [ ( 'Mg', 'H', 6 ) ] )
    review.plot_structures( structs, 0, 'MgH2',
                            wl = np.linspace( 0.5, 6.0, 2201 ) )

def plot_vdos( plt ):
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    curves = [ ( OLD, { el : compare.full_vdos( path( 'input', fn ), el )
                        for el in elements } ),
               ( ALT, dict( zip( elements, ( ( phonopy( 'phonondb' )[0],
                   phonopy( 'phonondb' )[1][el] ) for el in elements ),
                                 strict = True ) ) ),
               ( ALT_MP, dict( zip( elements, ( ( phonopy( 'mp' )[0],
                   phonopy( 'mp' )[1][el] ) for el in elements ),
                                    strict = True ) ) ) ]
    for ( lbl, c ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        for ax, el in zip( axs, elements, strict = True ):
            E, g = c[el]
            g = np.asarray( g ) / np.trapezoid( g, E )
            ax.plot( 1e3 * np.asarray( E ), g / 1e3, label = lbl, **st )
    axs[0].axvline( schimmel_peak, color = 'k', ls = ':', lw = 1,
                    label = compare.measured( 'sharp INS peak near 75 meV '
                                              '(Schimmel et al. 2004)' ) )
    for ax, el in zip( axs, elements, strict = True ):
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 200 )
    plots.save( fig, 'vdos.svg' )

def plot_vdos_axes( plt ):
    E, ph = phonopy( 'phonondb' )
    sites = review.phonopy_results()['sites']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'H', 'H at (.194,.806,1/2)' ),
                                          ( 'Mg', 'Mg at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( sites[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1, label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( f'{title}, phonondb mp-23710', loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 200 )
    plots.save( fig, 'vdos_axes.svg' )

def janaf():
    # NIST-JANAF H-056 up to 300 K, where it rests on the calorimetry of
    # Sinke and Hildenbrand (25-300 K): above, it is estimated. Per mol of
    # atoms.
    T, cp, S = compare.janaf( janaf_table, tmin = 1, tmax = 300 )
    return T, cp / 3, S / 3

def thermo_files():
    # The proposed file (with the VDOS curves of NCrystal 4.4.6) and phonondb.
    return files()[1:]

def plot_thermo( plt ):
    T, cp, S = janaf()
    tb = np.asarray( bogdanovic_t )
    cpb = bogdanovic_cp( tb ) / 3
    Tc = np.linspace( 5, 380, 300 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( thermo_files(), compare.styles(
            [ lb for lb, _ in thermo_files() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}', **st )
        axs[1].plot( T, compare.cv_file( f, T ) / cp - 1, marker = 'o',
                     ms = 3, **st )
        axs[1].plot( tb, compare.cv_file( f, tb ) / cpb - 1, marker = 's',
                     ms = 3, **st )
        ds = compare.softening_file( f, T, S )
        db = compare.softening_file( f, [ bogdanovic_s[0] ],
                                     [ bogdanovic_s[1] / 3 ] )[0]
        axs[2].plot( T, 100 * ds, marker = 'o', ms = 3, label = lbl, **st )
        axs[2].plot( [ bogdanovic_s[0] ], [ 100 * db ], marker = 's', ms = 4,
                     ls = 'none', color = st['color'] )
    axs[0].plot( T, cp, 'ko', ms = 3, label = compare.measured(
        'Cp, NIST-JANAF H-056 (Sinke and Hildenbrand)' ) )
    axs[0].plot( tb, cpb, 'ks', ms = 3, mfc = 'none', label = compare.measured(
        'Cp, Bogdanovic et al. 1999 (fit, 298-373 K)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1\n(o JANAF, s Bogdanovic)' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 380 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'thermo.svg' )

def plot_msd( plt ):
    # As review.plot_msd, with the measured values of both panels in the
    # legend.
    measured = [
        ( compare.measured( 'Mg in MgD2 at 260 K, neutron powder (Bortz et al.'
                            ' 1999)' ), bortz_mg[0], 'Mg', bortz_mg[1], 'o' ),
        ( compare.measured( 'H at 7 K, fit to the INS spectrum (Kolesnikov et'
                            ' al. 2011, as quoted by Antonov et al. 2022)' ),
          kolesnikov_h[0], 'H', kolesnikov_h[1], 'd' ) ]
    T = np.linspace( 5, 600, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.9 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( thermo_files(), compare.styles(
            [ lb for lb, _ in thermo_files() ] ), strict = True ):
        m = [ review.msd_at( f, t ) for t in T ]
        for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if k else None,
                     **st )
    for lbl, t, e, u, mk in measured:
        axs[elements.index( e )].plot( [ t ], [ u ], mk, ms = 5, mfc = 'none',
                                       color = 'k', label = lbl )
    for ax, e in zip( axs, elements, strict = True ):
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 1, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def granada():
    # [(T, E, total cross section per atom)] of Granada et al. 2021.
    d = json.loads( path( 'input', 'granada2021_mgh2.json' ).read_text() )
    return [ ( s['temperature_K'], np.asarray( s['energy_eV'] ),
               np.asarray( s['xs_barn'] ) / 3 ) for s in d['series'] ]

def model_xs( f, t, E ):
    m = NC.load( f'{f};temp={t}K' )
    return m.scatter.xsect( E ) + m.absorption.xsect( E )

RANGES = ( ( 0.0, 0.005 ), ( 0.005, 0.1 ), ( 0.0, 0.1 ), ( 0.1, 1.0 ),
           ( 1.0, 10.0 ) )

def xs_numbers():
    # {(label, T): [(rms, mean) of ln(model/data) in RANGES]}.
    out = {}
    for t, E, y in granada():
        for lbl, f in files():
            r = np.log( model_xs( f, t, E ) / y )
            out[( lbl, t )] = [ ( float( np.sqrt( np.mean( r[s]**2 ) ) ),
                                  float( np.mean( r[s] ) ) )
                                for lo, hi in RANGES
                                for s in [ ( lo <= E ) & ( hi > E ) ] ]
    return out

def plot_xs( plt ):
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.6 ), sharex = True,
                             layout = 'constrained',
                             height_ratios = ( 2, 1, 1 ) )
    Ec = np.geomspace( 1e-3, 10, 600 )
    sts = compare.styles( [ lb for lb, _ in files() ] )
    for i, ( t, E, y ) in enumerate( granada() ):
        axs[0].plot( E, y, 'os'[i], ms = 2.5, color = 'k', mfc = 'none',
                     label = compare.measured( f'Granada et al. 2021, {t:g} K'
                                               ) )
        for ( lbl, f ), st in zip( files(), sts, strict = True ):
            axs[0].plot( Ec, model_xs( f, t, Ec ),
                         label = lbl if i == 0 else None, **st )
            axs[i + 1].plot( E, model_xs( f, t, E ) / y - 1, **st )
        axs[i + 1].axhline( 0, color = 'k', lw = 0.5 )
        axs[i + 1].set_ylabel( 'calculated /\nmeasured - 1' )
        axs[i + 1].set_ylim( -0.1, 0.1 )
        axs[i + 1].set_title( f'{t:g} K', loc = 'left', fontsize = 8 )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_title( 'MgH2 powder at 20 K (lower curves) and 293 K',
                      loc = 'left', fontsize = 8 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].set_xlabel( 'Neutron energy [eV]' )
    axs[2].set_xlim( 1e-3, 10 )
    plots.save( fig, 'xs.svg' )

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def pct( x, sign = True ):
    return f'{100 * x:+.1f}%' if sign else f'{100 * abs( x ):.1f}%'

def msd_at( f, t ):
    return review.msd_at( f, t )

def thermo_numbers():
    T, cp, S = janaf()
    out = {}
    for lbl, f in thermo_files():
        out[lbl] = {
            'cv' : dict( zip( T, compare.cv_file( f, T ) / cp - 1,
                              strict = True ) ),
            'cvb' : dict( zip( bogdanovic_t, compare.cv_file(
                f, bogdanovic_t ) / ( bogdanovic_cp( np.asarray(
                    bogdanovic_t ) ) / 3 ) - 1, strict = True ) ),
            's' : dict( zip( T, compare.softening_file( f, T, S ),
                             strict = True ) ),
            's298' : 3 * compare.entropy_file( f, [ 298.15 ] )[0] }
    return out

def peak( E, g, lo = 0.060, hi = 0.080 ):
    # Energy (meV) of the highest point of a VDOS between lo and hi (eV).
    s = ( lo <= E ) & ( hi >= E )
    return 1e3 * E[s][ np.argmax( np.asarray( g )[s] ) ]

def peaks():
    E, g = compare.full_vdos( path( 'input', fn ), 'H' )
    out = { 'file' : peak( E, g ) }
    for k in ( 'phonondb', 'mp' ):
        E, c = phonopy( k )
        out[k] = peak( E, c['H'] )
    return out

def validation():
    xs = xs_numbers()
    th = thermo_numbers()
    pk = peaks()
    f, fpd = path( 'output', fn ), path( 'output', fn_phonondb )
    m = { k : msd_at( g, 293 ) for k, g in ( ( 'f', f ), ( 'p', fpd ) ) }
    m20 = { k : msd_at( g, 20 ) for k, g in ( ( 'f', f ), ( 'p', fpd ) ) }
    a, _, c = review.phonopy_results()['cell']
    r = lambda lbl, t, i: xs[( lbl, t )][i][0] # noqa: E731
    reason = (
        'VDOS calculated with phonopy from the PBEsol phonon calculation of'
        ' MgH2 in phonondb (mp-23710, with Born charges), at its relaxed cell'
        f' (a={a:.4f}, c={c:.4f} Aa), with the same uij as {fn}. Its mean'
        f' squared displacements at 293 K are {m["p"]["H"]:.4f} Aa^2 for H'
        f' and {m["p"]["Mg"]:.4f} Aa^2 for Mg ({fn}: {m["f"]["H"]:.4f} and'
        f' {m["f"]["Mg"]:.4f} Aa^2). Against the total cross sections of'
        ' Granada et al. 2021 below 0.1 eV, the rms of ln(calculated /'
        f' measured) is {r( ALT, 20.0, 2 ):.3f} at 20 K and'
        f' {r( ALT, 293.0, 2 ):.3f} at 293 K ({fn}: {r( NEW, 20.0, 2 ):.3f}'
        f' and {r( NEW, 293.0, 2 ):.3f}). Its harmonic Cv is'
        f' {pct( th[ALT]["cv"][100.0], False )} above Cp of NIST-JANAF at'
        f' 100 K ({fn}: {pct( th[NEW]["cv"][100.0], False )}), and its'
        f' sharp peak of H is at {pk["phonondb"]:.1f} meV ({fn}:'
        f' {pk["file"]:.1f} meV, measured near 75 meV).' )
    xs_comment = (
        'Total cross sections of MgH2 powder measured in transmission at 20'
        ' and 293 K on VESUVIO (ISIS) by Granada et al. 2021, per formula unit'
        ' and divided by 3. Below 0.1 eV, where the Bragg edges and the'
        ' elastic incoherent scattering of H matter, the rms of ln(calculated'
        f' / measured) is {r( NEW, 20.0, 2 ):.3f} at 20 K and'
        f' {r( NEW, 293.0, 2 ):.3f} at 293 K, with the VDOS curves of phonondb'
        f' {r( ALT, 20.0, 2 ):.3f} and {r( ALT, 293.0, 2 ):.3f}. From 1 to 9'
        ' eV, where the cross section is close to that of free atoms, the'
        ' calculated values are'
        f' {pct( xs[( NEW, 20.0 )][4][1] )} (20 K) and'
        f' {pct( xs[( NEW, 293.0 )][4][1] )} (293 K) from the measured ones'
        ' on average.' )
    def rng( d ):
        v = [ 100 * d[t] for t in ( 100.0, 200.0, 298.15 ) ]
        return f'{min( v ):.1f} to {max( v ):.1f}%'
    cp_comment = (
        'NIST-JANAF table H-056, based up to 300 K on the calorimetry of'
        ' Sinke and Hildenbrand (25 to 300 K, unpublished), and Cp from 298'
        ' to 373 K of the fit of Bogdanovic et al. 1999 to the calorimetry of'
        f' Wolf et al. The harmonic Cv of {fn} is'
        f' {pct( th[NEW]["cv"][100.0] )}, {pct( th[NEW]["cv"][200.0] )} and'
        f' {pct( th[NEW]["cv"][298.15] )} from Cp of NIST-JANAF at 100, 200'
        f' and 298.15 K, that of phonondb {pct( th[ALT]["cv"][100.0] )},'
        f' {pct( th[ALT]["cv"][200.0] )} and {pct( th[ALT]["cv"][298.15] )}.'
        ' A harmonic Cv should not exceed Cp, so neither data file passes this'
        ' test. It points to phonon energies too low in both, more so in'
        ' phonondb: by the entropy of NIST-JANAF'
        f' at 100 to 298.15 K by {rng( th[NEW]["s"] )} in {fn} and'
        f' {rng( th[ALT]["s"] )} in phonondb. At 298.15 K Cv is'
        f' {pct( th[NEW]["cvb"][298.15] )} ({fn}) and'
        f' {pct( th[ALT]["cvb"][298.15] )} (phonondb) from Cp of Bogdanovic'
        ' et al. 1999, so above about 300 K Cp exceeds Cv (thermal expansion,'
        ' anharmonicity) by more than the two differ, and the plot ends at'
        ' 380 K.' )
    s_comment = (
        'NIST-JANAF table H-056 (up to 300 K) and the standard entropy of'
        ' Bogdanovic et al. 1999, 30.64(5) J/(K mol) at 298.15 K, from the'
        ' calorimetry of Wolf et al. The harmonic entropy at 298.15 K is'
        f' {th[NEW]["s298"]:.2f} J/(K mol) for {fn} and'
        f' {th[ALT]["s298"]:.2f} for phonondb, against 31.09(84) of NIST-JANAF'
        f' ({fn} {pct( th[NEW]["s298"] / janaf_s298[0] - 1 )}, phonondb'
        f' {pct( th[ALT]["s298"] / janaf_s298[0] - 1 )}) and 30.64(5) of'
        f' Bogdanovic et al. ({pct( th[NEW]["s298"] / bogdanovic_s[1] - 1 )},'
        f' {( th[NEW]["s298"] - bogdanovic_s[1] ) / bogdanovic_s[2]:.0f} times'
        ' its uncertainty, and'
        f' {pct( th[ALT]["s298"] / bogdanovic_s[1] - 1 )}),'
        ' so neither passes this test either. The'
        ' entropy of NIST-JANAF implies phonon energies'
        f' {pct( th[NEW]["s"][100.0], False )},'
        f' {pct( th[NEW]["s"][200.0], False )} and'
        f' {pct( th[NEW]["s"][298.15], False )} above the mean of {fn} at 100,'
        f' 200 and 298.15 K (phonondb {pct( th[ALT]["s"][100.0], False )},'
        f' {pct( th[ALT]["s"][200.0], False )} and'
        f' {pct( th[ALT]["s"][298.15], False )}).' )
    vdos_reason = (
        'Measured phonon spectra of MgH2 (inelastic neutron scattering) are'
        ' only published as figures. Schimmel et al. 2004 observe a sharp'
        ' peak near 75 meV on TOSCA (ISIS), from a flat branch of H modes:'
        f' {fn} has it at {pk["file"]:.1f} meV, phonondb at'
        f' {pk["phonondb"]:.1f} meV. The mean squared displacement of H at'
        ' 20 K, mostly zero-point motion, sets the elastic incoherent cross'
        f' section of cold neutrons: {m20["f"]["H"]:.4f} Aa^2 for {fn},'
        f' {m20["p"]["H"]:.4f} Aa^2 for phonondb.' )
    return f'''\
# Validation of {fn} against the total
# cross sections measured by Granada et al. 2021 and the heat capacity and
# entropy of NIST-JANAF and Bogdanovic et al. 1999.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "total_xs"
title = "total cross sections"
cfg = ["temp=20K", "temp=293K"]
comment = {q( xs_comment )}
xmin = 1e-3

[[plot.data]]
literature = "granada2021_mgh2"
divide_by = 3

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 380

[[plot.data]]
literature = "janaf_h056_mgh2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "bogdanovic1999_mgh2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 380

[[plot.data]]
literature = "janaf_h056_mgh2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "bogdanovic1999_mgh2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of Bogdanovic et al. 1999, and the data file with the VDOS curves
    # of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table H-056 (magnesium'
             ' hydride)', 'publication' : 'Journal of Physical and Chemical'
             ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 1, tmax = 300 )
    origin = ( ' of crystalline MgH2 per mol of MgH2, from 100 to 300 K, from'
               ' table H-056 of NIST-JANAF, where it is based on the low'
               ' temperature calorimetry (25 to 300 K) of G. C. Sinke and D. L.'
               ' Hildenbrand (The Dow Chemical Company, personal communication,'
               ' 1958). Above 300 K the table is estimated, so not shown. An'
               ' evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_h056_mgh2', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_h056_mgh2_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    bref = { 'authors' : [ 'B.Bogdanovic', 'K.Bohmhammel', 'B.Christ',
                           'A.Reiser', 'K.Schlichte', 'R.Vehlen', 'U.Wolf' ],
             'title' : 'Thermodynamic investigation of the magnesium-hydrogen'
             ' system', 'publication' : 'Journal of Alloys and Compounds 282'
             ' (1999) 84-92', 'year' : 1999,
             'doi' : '10.1016/S0925-8388(98)00829-9' }
    src = ( ' of MgH2 per mol of MgH2, from the adiabatic low temperature'
            ' calorimetry and DSC of U. Wolf, K. Bohmhammel and G. Wolf'
            ' (Thermochimica Acta 310, 1998) on commercial MgH2, as given on'
            ' p. 88 of the publication' )
    compare.export_literature(
        'bogdanovic1999_mgh2', bref, 'Heat capacity Cp' + src + ': values'
        ' of its fit Cp = 2.8711 + 0.11061 T + 68611 / T^2 J/(K mol), valid'
        ' from 298 to 373 K.', 'heat_capacity', [ {
            'temperatures_K' : list( bogdanovic_t ),
            'cp_J_per_K_mol' : [ round( bogdanovic_cp( t ), 3 )
                                 for t in bogdanovic_t ] } ] )
    t, s, e = bogdanovic_s
    compare.export_literature(
        'bogdanovic1999_mgh2_entropy', bref, 'Standard entropy at 298 K'
        + src + ': 30.64(5) J/(K mol).', 'entropy', [ {
            'temperatures_K' : [ t ], 's_J_per_K_mol' : [ s ],
            's_err_J_per_K_mol' : [ e ] } ] )

def summary():
    review.summary( [ ( lbl, f ) for lbl, f in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for k, v in xs_numbers().items():
        print( 'Granada', k, ' | '.join(
            f'{lo:g}-{hi:g} eV rms {a:.4f} mean {b:+.4f}'
            for ( lo, hi ), ( a, b ) in zip( RANGES, v, strict = True ) ) )
    for k, v in thermo_numbers().items():
        print( k, { x : { t : round( float( y ), 4 ) for t, y in d.items() }
                    if isinstance( d, dict ) else round( float( d ), 3 )
                    for x, d in v.items() } )
    print( 'H peak near 75 meV:', peaks() )
    for t in ( 7, 20, 260, 293 ):
        for lbl, f in files():
            print( f'msd at {t} K, {lbl}:', { k : round( v, 5 ) for k, v
                                              in msd_at( f, t ).items() } )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_vdos_axes( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
