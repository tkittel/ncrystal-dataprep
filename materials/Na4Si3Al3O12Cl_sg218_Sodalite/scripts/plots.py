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



# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (of the file, of phonondb and of the
# Materials Project), msd against the measured displacements, and total
# cross sections of the old and new file. Also a check of the uij
# orientation with independent structure factors, and the files for
# ncrystal-datalib: validation plots and the measured displacements.

import json

import NCrystal as NC
import numpy as np
from phonons import a
from produce import fn, site_list

from ncdataprep import compare, matutils, plots

mpid = 23145
uuid = 'c191b6f9-8353-48db-9ec5-ba9d31d89159'
elements = ( 'Na', 'Al', 'Si', 'O', 'Cl' )
fractions = { 'Na' : 4 / 23, 'Al' : 3 / 23, 'Si' : 3 / 23, 'O' : 12 / 23,
              'Cl' : 1 / 23 }
# Isotropic displacements (Uiso or Ueq) of the refinements (CIF files in
# input/), with their temperatures (K): Antao et al. 2008 (synchrotron
# powder, room temperature, not stated in the CIF file, taken as 293K) and
# Hassan et al. 2004 (synchrotron powder, 301 and 543K).
refinements = { 'cod_9013320.cif' : 293.0, 'cod_9003318.cif' : 301.15,
                'cod_9003323.cif' : 543.15 }

def cif_uiso( name ):
    # {element: Uiso or Ueq (Aa^2)} of a CIF file in input/, as given.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        r = dict( zip( cols, lines[i].split(), strict = True ) )
        out[r['label']] = float( r['U_iso_or_equiv'] )
        i += 1
    return out

def hassan():
    # {element: ([temperatures], [Uiso])} of Hassan et al. 2004, without O
    # (its Uiso at 301K is below the zero-point motion of the curves), and
    # without Al and Si (the same Uiso for both in each refinement, as if
    # constrained to be equal). The entry at 543K has no Cl.
    out = {}
    for name in ( 'cod_9003318.cif', 'cod_9003323.cif' ):
        for e, u in cif_uiso( name ).items():
            if e in ( 'Na', 'Cl' ):
                t, v = out.setdefault( e, ( [], [] ) )
                t.append( refinements[name] )
                v.append( u )
    return out

measured = { 'COD 9013320' : cif_uiso( 'cod_9013320.cif' ),
             'COD 9003318' : cif_uiso( 'cod_9003318.cif' ) }

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of the old file', matutils.subdir( 'output' )
               / fn ) )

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

def without_uij():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 218 )
    c.set_atomsites( site_list( uij_of = () ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'old file', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9013320 (Antao et al. 2008)',
                  cif( 'cod_9013320.cif' ), ':' ),
                ( 'COD 2101556 (McMullan et al. 1996, neutron)',
                  cif( 'cod_2101556.cif' ), '--' ),
                ( 'COD 1000028 (Hassan and Grundy 1984)',
                  cif( 'cod_1000028.cif' ), '--' ),
                ( 'COD 9003318 (Hassan et al. 2004, 301K)',
                  cif( 'cod_9003318.cif' ), '--' ),
                ( 'COD 9003323 (Hassan et al. 2004, 543K)',
                  cif( 'cod_9003323.cif' ), '-.' ),
                ( 'COD 1011185 (Pauling 1930)', cif( 'cod_1011185.cif' ),
                  '-.' ),
                ( 'mp-23145 (DFT)', cif( 'mp-23145.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'9013320 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Sodalite at 293.15 K, structures compared '
                      '(dynamics of the new file)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 9013320 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Sodalite at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of P-43n of spglib, hall number 514),
    # also with the off-diagonal uij of O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] if len( p ) > 3 else [ 1, 1, 1, 0, 0, 0 ] )
          for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 514, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'input' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'old file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'new file (phonondb, '
                 'PBEsol, phonopy)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'old file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'new file' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, pheasy, a={am:.4f}Aa)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 5, figsize = ( 8.0, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Ueq)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[1].legend( frameon = False, fontsize = 6, loc = 'upper right' )
    plots.save( fig, 'msd.svg' )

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

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def validation():
    f = files()[1][1]
    antao = cif_uiso( 'cod_9013320.cif' )
    h = hassan()
    h301 = cif_uiso( 'cod_9003318.cif' )
    h543 = cif_uiso( 'cod_9003323.cif' )
    z = msd_at( f, 1 )
    def at( t ):
        return msd_at( f, t )
    intro = ( 'Ueq or Uiso from Rietveld refinements of synchrotron X-ray'
              ' powder diffraction: Antao et al. 2008 (COD 9013320, sodalite'
              ' from Bancroft, Ontario, room temperature, taken as 293 K)' )
    def antao_text( e ):
        return ( f' {antao[e]:.4f} Aa^2. {fn} gives {at( 293 )[e]:.4f} Aa^2'
                 f' at 293 K ({rel( at( 293 )[e], antao[e] )}).' )
    msd_comment = {
        'Na' : ( f'{intro}, and Hassan et al. 2004 (COD 9003318 and 9003323,'
                 ' 301 and 543 K): ' + ', '.join(
                     f'{u:.4f}' for u in [ antao['Na'], *h['Na'][1] ] )
                 + f' Aa^2. {fn} gives ' + ', '.join(
                     f'{at( t )["Na"]:.4f}' for t in [ 293, *h['Na'][0] ] )
                 + ' Aa^2 (' + ', '.join(
                     rel( at( t )['Na'], u ) for t, u in zip(
                         [ 293, *h['Na'][0] ], [ antao['Na'], *h['Na'][1] ],
                         strict = True ) ) + ').' ),
        'Cl' : ( f'{intro}, and Hassan et al. 2004 (COD 9003318, 301 K, Cl is'
                 ' not in the entry at 543 K): '
                 f'{antao["Cl"]:.4f} and {h["Cl"][1][0]:.4f} Aa^2. {fn} gives'
                 f' {at( 293 )["Cl"]:.4f} and {at( 301.15 )["Cl"]:.4f} Aa^2'
                 f' ({rel( at( 293 )["Cl"], antao["Cl"] )} and'
                 f' {rel( at( 301.15 )["Cl"], h["Cl"][1][0] )}).' ),
        'O' : ( f'{intro}:' + antao_text( 'O' ) + ' The Uiso of O of Hassan'
                f' et al. 2004 at 301 K, {h301["O"]:.4f} Aa^2, is below the'
                f' zero-point motion of O in the phonon spectrum'
                f' ({z["O"]:.4f} Aa^2), so the values of O of that study are'
                ' left out.' ) }
    for e in ( 'Al', 'Si' ):
        msd_comment[e] = (
            f'{intro}:' + antao_text( e ) + ' The values of Hassan et al.'
            ' 2004 are left out: Al and Si have the same Uiso in each of its'
            f' refinements ({h301[e]:.4f} Aa^2 at 301 K and {h543[e]:.4f}'
            ' Aa^2 at 543 K), as if constrained to be equal.' )
        assert h301['Al'] == h301['Si'] and h543['Al'] == h543['Si']
    def data( e ):
        out = ( f'[[plot.data]]\nliterature = "antao2008_sodalite_'
                f'{e.lower()}"\nelement = "{e}"\n\n' )
        if e in h:
            out += ( f'[[plot.data]]\nliterature = "hassan2004_sodalite_'
                     f'{e.lower()}"\nelement = "{e}"\n\n' )
        return out
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1000

{data( e )}''' for e in elements )
    return f'''\
# Validation of {fn} against the displacements of
# its atoms from synchrotron X-ray diffraction on powders.

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of sodalite was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots and the displacements of
    # Antao et al. 2008 and Hassan et al. 2004.
    compare.export_validation( fn, validation() )
    aref = { 'authors' : [ 'S.M.Antao', 'I.Hassan', 'J.Wang', 'P.L.Lee',
                           'B.H.Toby' ], 'title' : 'State-of-the-art'
             ' high-resolution powder X-ray diffraction (HRPXRD) illustrated'
             ' with Rietveld structure refinement of quartz, sodalite,'
             ' tremolite, and meionite', 'publication' : 'The Canadian'
             ' Mineralogist 46 (2008) 1501-1509', 'year' : 2008,
             'doi' : '10.3749/canmin.46.5.1501' }
    href = { 'authors' : [ 'I.Hassan', 'S.M.Antao', 'J.B.Parise' ],
             'title' : 'Sodalite: High-temperature structures obtained from'
             ' synchrotron radiation and Rietveld refinements',
             'publication' : 'American Mineralogist 89 (2004) 359-364',
             'year' : 2004, 'doi' : '10.2138/am-2004-2-315' }
    for e, u in cif_uiso( 'cod_9013320.cif' ).items():
        kind = 'Ueq' if e != 'Cl' else 'Uiso'
        compare.export_literature(
            f'antao2008_sodalite_{e.lower()}', aref, 'Mean squared'
            f' displacement ({kind}) of {e} in sodalite (Bancroft, Ontario),'
            ' from the Rietveld refinement of high-resolution synchrotron'
            ' X-ray powder diffraction at room temperature (not stated in the'
            ' CIF file, taken as 293 K), as given in COD entry 9013320'
            ' (without uncertainties).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ u ] } ] )
    for e, ( t, u ) in hassan().items():
        at = ( ' at 301 and 543 K, as given in COD entries 9003318 and'
               ' 9003323' if len( t ) > 1 else ' at 301 K, as given in COD'
               ' entry 9003318 (Cl is not in the entry at 543 K)' )
        compare.export_literature(
            f'hassan2004_sodalite_{e.lower()}', href, 'Mean squared'
            f' displacement (Uiso) of {e} in sodalite, from Rietveld'
            ' refinements of synchrotron X-ray powder diffraction' + at
            + ' (without uncertainties).', 'msd',
            [ { 'temperatures_K' : t, 'msd_AA2' : u } ] )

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
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
