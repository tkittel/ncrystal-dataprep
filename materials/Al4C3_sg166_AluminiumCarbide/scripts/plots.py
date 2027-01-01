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
# VDOS curves (of the data file, of phonondb and of the Materials Project),
# msd against the displacements of Gesing and Jeitschko 1995, heat capacity
# and entropy against Furukawa et al. 1965, and total cross sections of the
# data file and the proposed one. Also the files for ncrystal-datalib:
# validation plots, the data of Furukawa et al., NIST-JANAF and Gesing and
# Jeitschko, and the candidate data files.

import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, gesing_sites

from ncdataprep import compare, matutils, plots

janaf_table = 'C-139'
elements = ( 'Al', 'C' )
NAT = 7 # atoms per formula unit

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file (Gesing 1995, phonondb)',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    out = matutils.subdir( 'output' )
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[0][1] ),
             ( compare.proposed( 'phonondb mp-1591 (PBEsol, with LO-TO)' ),
               out / fn ),
             ( compare.candidate( 'Materials Project mp-1591 (pheasy)' ),
               out / fn_mp ) )

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def furukawa_observed():
    # Observed heat capacity (Table 3): T (K), Cp (J/(K mol Al4C3)).
    r = read_csv( 'furukawa1965_table3.csv' )
    T = np.array( [ float( x['T_K'] ) for x in r ] )
    cp = np.array( [ float( x['Cp_J_per_K_mol'] ) for x in r ] )
    o = np.argsort( T )
    return T[o], cp[o]

def furukawa_smoothed( tmin = 20.0, tmax = 400.0 ):
    # Smoothed Cp and S (Appendix, J/(K mol Al4C3)) from tmin to tmax.
    r = [ x for x in read_csv( 'furukawa1965_appendix.csv' )
          if tmin <= float( x['T_K'] ) <= tmax ]
    return tuple( np.array( [ float( x[k] ) for x in r ] ) for k in (
        'T_K', 'Cp_J_per_K_mol', 'S_J_per_K_mol' ) )

def gesing():
    # Gesing and Jeitschko 1995: per element Ueq (Aa^2, mean over the sites
    # weighted by multiplicity) and its uncertainty, and the rows.
    rows = read_csv( 'gesing1995.csv' )
    mult = { '3a' : 3, '6c' : 6 }
    out = {}
    for el in elements:
        rs = [ r for r in rows if r['site'].rstrip( '12' ) == el ]
        w = np.array( [ mult[r['wyckoff']] for r in rs ], dtype = float )
        b = np.array( [ float( r['Beq'] ) for r in rs ] )
        e = np.array( [ float( r['Beq_err'] ) / 100 for r in rs ] )
        s = 8 * np.pi**2
        out[el] = ( float( ( w * b ).sum() / w.sum() / s ),
                    float( np.sqrt( ( ( w * e )**2 ).sum() ) / w.sum() / s ) )
    return out, rows

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def with_structure( f ):
    # The data file f with the structure of Gesing and Jeitschko 1995 (no
    # uij), for the effect of the structure alone.
    from produce import a, c
    comp = NC.NCMATComposer( f'{f}' )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    comp.set_atomsites( [ ( lbl[:-1], 0, 0, z )
                          for lbl, z in gesing_sites().items() ] )
    return comp

def without_uij( f ):
    comp = NC.NCMATComposer( f'{f}' )
    comp.set_atomsites( [ ( lbl[:-1], 0, 0, z )
                          for lbl, z in gesing_sites().items() ] )
    return comp

def bragg_diff( m1, m2, wl ):
    # Mean and largest relative difference of the Bragg cross sections of
    # two loaded materials (m2 against m1) where m1 is above 1% of its mean.
    x1, x2 = m1.scatter.xsect( wl = wl ), m2.scatter.xsect( wl = wl )
    sel = x1 > 0.01 * x1.mean()
    r = np.abs( x2[sel] / x1[sel] - 1 )
    return float( r.mean() ), float( r.max() )

def structures():
    inp = matutils.subdir( 'input' )
    f0 = files()[0][1]
    m = NC.load( f'{f0};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    return [ ( 'data file, COD 1540874 (von Stackelberg 1934)', m, '-' ),
             ( 'Gesing and Jeitschko 1995 (proposed)',
               with_structure( f0 ).load( 'temp=293.15K;comp=bragg' ), '-' ),
             ( 'COD 2310414 (Jeffrey and Wu 1966, R3m)',
               cif( 'cod_2310414.cif' ), ':' ),
             ( 'mp-1591 (DFT)', cif( 'mp-1591.cif' ), '--' ) ]

def at_gesing_cell( comp ):
    # A composer with its cell replaced by that of Gesing and Jeitschko 1995
    # (fractional positions kept), loaded for Bragg diffraction at 293.15 K:
    # for the effect of the positions alone.
    from produce import a, c
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    return comp.load( 'temp=293.15K;comp=bragg' )

def position_effects():
    # Mean and largest relative difference of the Bragg cross sections at
    # 293.15 K (0.5 to 7 Aa, dynamics of the data file) from those of the
    # positions of Gesing and Jeitschko 1995, all in their cell.
    import NCrystal.cifutils as ncc
    f0 = files()[0][1]
    info = NC.createInfo( str( f0 ) )
    ref = at_gesing_cell( with_structure( f0 ) )
    c = ncc.CIFLoader( ncc.CIFSource( matutils.subdir( 'input' )
                                      / 'mp-1591.cif' ),
                       quiet = True ).create_ncmat_composer()
    c.transfer_dyninfo_objects( info, strict = True )
    wl = np.linspace( 0.5, 7.0, 2601 )
    return { k : bragg_diff( ref, m, wl ) for k, m in (
        ( 'COD 1540874', at_gesing_cell( NC.NCMATComposer( str( f0 ) ) ) ),
        ( 'mp-1591', at_gesing_cell( c ) ) ) }

def plot_structures( plt ):
    curves = structures()
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    for lbl, x, _ in curves:
        si = x.info.structure_info
        print( f'{lbl}: a {si["a"]:.4f}, c {si["c"]:.4f} Aa, volume'
               f' {si["volume"]:.2f} Aa^3, density {x.info.density:.4f}' )
    for k, ( md, mx ) in position_effects().items():
        print( f'Bragg cross section with the positions of {k} against'
               f' those of Gesing and Jeitschko 1995 (same cell): mean'
               f' {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_title( 'Al4C3 at 293.15 K (dynamics of the data file),'
                  ' structures compared', fontsize = 9 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 115 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    g, _ = gesing()
    T = np.linspace( 5, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained', sharey = True )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if k == 0
                     else None, **st )
        u, e = g[el]
        ax.errorbar( [ 293 ], [ u ], e, fmt = 'o', ms = 3, color = 'k',
                     label = compare.measured(
                         'Ueq, Gesing and Jeitschko 1995 (X-ray, 293 K'
                         ' assumed)' ) if k == 0 else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    T, cp, S = furukawa_smoothed()
    dev = compare.plot_thermo( vdos_files(), T, cp / NAT, S / NAT,
                               'Furukawa et al. 1965', 400,
                               name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {100 * c:+.1f}% {100 * s:+.1f}%' for t, c,
                          s in zip( T, dc, ds, strict = True )
                          if t in ( 20, 30, 50, 100, 200, 298.15, 400 ) ) )

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 20 K, and the ratio of their parts other than Bragg diffraction
    # (inelastic, incoherent elastic and absorption), which the VDOS sets.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '20K' ) ):
        rest = []
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            m = NC.load( f'{f};temp={t}' )
            tot = compare.total_xs( m, wl )
            rest.append( tot - NC.load( f'{f};temp={t};comp=coh_elas' )
                         .scatter.xsect( wl = wl ) )
            axs[0].plot( wl, tot, ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        r = rest[1] / rest[0] - 1
        axs[1].plot( wl, r, color = f'C{i}', lw = 1, label = t )
        inel = [ NC.load( f'{f};temp={t};comp=inelas' ).scatter.xsect(
            wl = [ 4.0, 10.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the inelastic cross section'
               f' at 4 and 10 Aa: {inel[1][0] / inel[0][0] - 1:+.3f},'
               f' {inel[1][1] / inel[0][1] - 1:+.3f}' )
        print( f'{t}: proposed/data file - 1 of the cross section without'
               f' Bragg diffraction: {r[0]:+.3f} at {wl[0]:g} Aa,'
               f' {r[np.searchsorted( wl, 4.0 )]:+.3f} at 4 Aa,'
               f' {r[-1]:+.3f} at {wl[-1]:g} Aa' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1,\nwithout Bragg diffraction' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def scaled_check( s ):
    # The proposed curves with all phonon energies scaled by s: Cv/Cp-1 at
    # 50 and 100 K, S/S-1 at 298.15 K (Furukawa et al. smoothed) and msd at
    # 293 K per element.
    f = matutils.subdir( 'output' ) / fn
    info = NC.createInfo( str( f ) )
    curves = []
    comp = NC.NCMATComposer( str( f ) )
    for d in info.dyninfos:
        el = d.atomData.displayLabel()
        e0, e1 = d.vdosOrigEgrid()
        curves.append( ( d.fraction, compare.full_curve(
            ( s * e0, s * e1 ), d.vdosOrigDensity() ) ) )
        comp.set_dyninfo_vdos( el, ( s * e0, s * e1 ), d.vdosOrigDensity() )
    T, cp, S = furukawa_smoothed()
    out = {}
    for t in ( 50, 100, 298.15 ):
        i = list( T ).index( t )
        cv = NAT * sum( w * compare.cv( E, g, t ) for w, ( E, g ) in curves )
        st = NAT * sum( w * compare.entropy( E, g, t )
                        for w, ( E, g ) in curves )
        out[t] = ( cv / cp[i] - 1, st / S[i] - 1 )
    si = NC.directMultiCreate( comp.create_ncmat(), 'temp=293K' ).info
    m = { a.atomData.displayLabel() : a.msd for a in si.atominfos }
    return out, m

def summary():
    g, _ = gesing()
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    for lbl, f in vdos_files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = msd_at( f, 293 )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293K'
               ' [Aa^2]: ' + ', '.join(
                   f'{k} {v:.5f} ({100 * ( v / g[k][0] - 1 ):+.0f}% from'
                   ' Gesing)' for k, v in msd.items() ) )
        for el in elements:
            E, gg = compare.full_vdos( f, el )
            lo = E < 0.02
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * gg, E ):.2f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV, weight below 20 meV'
                   f' {np.trapezoid( gg[lo], E[lo] ):.4f}' )
    Ts, cps, _ = furukawa_smoothed()
    for k, v in ph.items():
        c = v['msd_meshes']
        print( f'phonopy {k} (extrapolated): ' + ', '.join(
            f'{el} {c[el + "_extrapolated"]:.5f}' for el in elements )
               + f', imaginary modes {v["n_imaginary"]}' )
        print( '  uij at 293K: ' + ', '.join(
            f'{s} U11 {x["uij"][0]:.5f} U33 {x["uij"][2]:.5f} anisotropy'
            f' {x["anisotropy"]:.3f}' for s, x in v['sites'].items() ) )
        th = v['thermal']
        r = [ np.interp( t, th['temperatures'], th['cv'] )
              / cps[list( Ts ).index( t )] - 1 for t in ( 30, 50, 100 ) ]
        print( '  Cv/Cp-1 (phonopy mesh sum, Furukawa et al. smoothed) at 30,'
               ' 50 and 100K: ' + ', '.join( f'{100 * x:+.1f}%' for x in r ) )
    for el, ( u, e ) in g.items():
        print( f'Gesing and Jeitschko 1995 {el}: Ueq {u:.5f} +- {e:.5f}' )
    _, rows = gesing()
    for r in rows:
        if r['B11']:
            b11, b33 = float( r['B11'] ), float( r['B33'] )
            print( f'  {r["site"]}: B33/B11 {b33 / b11:.2f}, anisotropy'
                   f' {matutils.anisotropy( [ b11, b11, b33 ] ):.3f}' )
    for s in ( 1.02, 1.03 ):
        out, m = scaled_check( s )
        print( f'proposed curves with energies x{s}: ' + ', '.join(
            f'{t:g}K Cv/Cp-1 {100 * c:+.1f}% S/S-1 {100 * x:+.1f}%'
            for t, ( c, x ) in out.items() ) + ', msd ' + ', '.join(
                f'{k} {v:.5f}' for k, v in m.items() ) )
    f1 = matutils.subdir( 'output' ) / fn
    wl = np.linspace( 0.5, 7.0, 2601 )
    m1 = NC.load( f'{f1};temp=293.15K;comp=bragg' )
    m2 = without_uij( f1 ).load( 'temp=293.15K;comp=bragg' )
    md, mx = bragg_diff( m2, m1, wl )
    print( f'Bragg cross section, uij alone (proposed with and without):'
           f' mean {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    for t in ( '293.15K', '20K' ):
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0, 4.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               ' section at 1, 2 and 4 Aa: ' + ', '.join(
                   f'{y / x - 1:+.4f}' for x, y in zip( *el,
                                                         strict = True ) ) )

def pct( x ):
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

temps = ( 30, 50, 100, 200, 298.15 )

def thermo_numbers():
    # Cv/Cp-1 and S/S-1 per candidate at temps, against the smoothed values
    # of Furukawa et al. 1965, and the entropies at 298.15 K.
    T, cp, S = furukawa_smoothed()
    idx = [ list( T ).index( t ) for t in temps ]
    out = []
    for _, f in vdos_files():
        cv = NAT * compare.cv_file( f, T[idx] )
        st = NAT * compare.entropy_file( f, T[idx] )
        out.append( ( cv / cp[idx] - 1, st / S[idx] - 1, st[-1] ) )
    return out, S[idx[-1]]

def validation():
    # Texts of the validation page, written for the proposed data file
    # (output/) as the data file of the material, with the curves of the
    # Materials Project as an alternative.
    ( _, ( cp_, sp_, sp ), ( cm, _, smp ) ), s298 = thermo_numbers()
    g, _ = gesing()
    vf = vdos_files()
    msd = [ msd_at( f, 293 ) for _, f in vf ]
    reason_mp = (
        'Same structure and kind of calculation, but with the VDOS and'
        ' shapes of the displacements from the force constants of the'
        ' phonons of mp-1591 in the Materials Project (pheasy, with Born'
        ' charges): an independent fit of the forces of a supercell of the'
        ' same size. Its harmonic Cv is'
        f' {signed( cm[:3] )} above the measured Cp at 30, 50 and 100 K'
        f' ({fn}: {signed( cp_[:3] )}), its harmonic entropy at 298.15 K'
        f' {smp:.2f} J/(K mol Al4C3) ({fn}: {sp:.2f}, measured'
        f' {s298:.3f}), its mean squared displacements at 293 K'
        f' {msd[2]["Al"]:.5f} (Al) and {msd[2]["C"]:.5f} Aa^2 (C)'
        f' ({fn}: {msd[1]["Al"]:.5f} and {msd[1]["C"]:.5f} Aa^2).' )
    T, cp, _ = furukawa_smoothed( 300, 400 )
    i4 = list( T ).index( 400 )
    cv4 = [ NAT * compare.cv_file( f, [ 400 ] )[0] / cp[i4] - 1
            for _, f in vf ]
    tobs, _ = furukawa_observed()
    cp_comment = (
        'Observed heat capacity of Furukawa et al. 1965 (adiabatic'
        f' calorimetry, {tobs[0]:.1f} to {tobs[-1]:.1f} K, Table 3), on a'
        ' sample of 94.8 wt% Al4C3, corrected by the authors for its free'
        ' Al (1.0 wt%), free C (1.0 wt%), AlN (1.3 wt%) and Al2O3 (2.2 wt%).'
        ' NIST-JANAF C-139 is based on it. The harmonic Cv of'
        f' {fn} is {signed( cp_ )} from the smoothed Cp of the same'
        ' publication at 30, 50, 100, 200 and 298.15 K. A harmonic Cv can not'
        ' exceed Cp: the phonons of the calculation are slightly too soft at'
        ' low energies. At 400 K Cp exceeds the harmonic Cv by'
        f' {pct( cv4[1] )}, through thermal expansion and anharmonicity, more'
        ' than the curves of the Materials Project differ from those of the'
        ' data file, so the plot ends at 300 K.' )
    s_comment = (
        'Entropy of Furukawa et al. 1965 from 20 to 400 K (smoothed values of'
        ' their Appendix, from their heat capacities, with a Debye'
        ' extrapolation below 18 K), and NIST-JANAF C-139, based on the same'
        ' measurements and drop calorimetry up to 1173 K. At 298.15 K the'
        f' measured value is {s298:.3f} J/(K mol Al4C3), the harmonic one of'
        f' {fn} {sp:.2f} ({100 * sp_[-1]:+.1f}%), consistent with the'
        ' slightly too high heat capacity at low temperatures.' )
    def msd_comment( el ):
        u, e = g[el]
        n = { 'Al' : 'the mean of its two sites, Al1 and Al2, both 6c',
              'C' : 'the mean of C1 (3a) and C2 (6c), weighted by their'
              ' multiplicity' }[el]
        extra = {
            'Al' : ( ' Displacements this large would need much softer Al'
                     ' modes, while the heat capacity shows that those of'
                     ' the calculation are, if anything, too soft: the'
                     ' refined values of Al are probably raised by'
                     ' systematic errors, as are often those of X-ray'
                     ' refinements.' ),
            'C' : ( ' The two sites differ much (Beq 0.54(9) and 0.23(6)'
                    ' Aa^2), while the phonon calculation gives similar'
                    ' values for them.' ) }[el]
        return (
            f'Equivalent isotropic displacement of {el} ({n}) from the single'
            ' crystal X-ray refinement of Gesing and Jeitschko 1995 (MoKa,'
            ' R = 0.033), temperature not stated (room temperature assumed),'
            f' Ueq = {u:.4f}({round( 1e4 * e ):d}) Aa^2, against'
            f' {msd[1][el]:.4f} Aa^2 from the VDOS curves of {fn} at 293 K.'
            + extra )
    return f'''\
# Validation of {fn} against the heat
# capacity and entropy of Furukawa et al. 1965 and the displacements of
# Gesing and Jeitschko 1995.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project phonons"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "furukawa1965_al4c3"
divide_by = {NAT}
gamma = [0, 0]

[[plot.data]]
literature = "janaf_c139_al4c3"
divide_by = {NAT}
gamma = [0, 0]
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "furukawa1965_al4c3_entropy"
divide_by = {NAT}
gamma = [0, 0]

[[plot.data]]
literature = "janaf_c139_al4c3_entropy"
divide_by = {NAT}
gamma = [0, 0]
extra = true

[[plot]]
kind = "msd"
title = "displacements of Al"
cfg = [""]
comment = {q( msd_comment( 'Al' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "gesing1995_al4c3_al"
element = "Al"

[[plot]]
kind = "msd"
title = "displacements of C"
cfg = [""]
comment = {q( msd_comment( 'C' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "gesing1995_al4c3_c"
element = "C"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of Al4C3 was found.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    fref = ref( [ 'G.T.Furukawa', 'T.B.Douglas', 'W.G.Saba', 'A.C.Victor' ],
                'Heat capacity and enthalpy measurements on aluminum carbide'
                ' (Al4C3) from 15 to 1173 K. Thermodynamic properties from 0'
                ' to 2000 K', 'Journal of Research of the National Bureau of'
                ' Standards A 69 (1965) 423-438', 1965,
                '10.6028/jres.069a.045' )
    sample = ( ' The sample (ALCOA, from aluminium powder and lampblack heated'
               ' to 1800 C) had 94.8 wt% Al4C3, 1.0 wt% free Al, 1.0 wt% free'
               ' C, 1.3 wt% AlN, 2.2 wt% Al2O3 and 0.06 wt% Fe: the authors'
               ' corrected the values for these impurities and for the helium'
               ' exchange gas.' )
    T, cp = furukawa_observed()
    compare.export_literature(
        'furukawa1965_al4c3', fref, 'Observed heat capacity of Al4C3 per mol'
        ' of Al4C3, from adiabatic calorimetry, Table 3 of the publication'
        ' (all runs).' + sample, 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ] )
    T, _, S = furukawa_smoothed()
    compare.export_literature(
        'furukawa1965_al4c3_entropy', fref, 'Entropy of Al4C3 per mol of'
        ' Al4C3, from the smoothed heat capacities of the adiabatic'
        ' calorimetry (with a Debye extrapolation below 18 K), from 20 to'
        ' 400 K, Appendix of the publication (values in joules).' + sample,
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ] )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table C-139 (aluminum carbide)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 2400 )
    origin = ( ' of crystalline Al4C3 per mol of Al4C3, from 100 to'
               f' {T[-1]:g} K, from table C-139 of NIST-JANAF, based on the'
               ' calorimetry of Furukawa et al., J. Res. Natl. Bur. Stand. 69A'
               ' (1965) 423. An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_c139_al4c3', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_c139_al4c3_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    g, _ = gesing()
    gref = ref( [ 'T.M.Gesing', 'W.Jeitschko' ], 'The Crystal Structure and'
                ' Chemical Properties of U2Al3C4 and Structure Refinement of'
                ' Al4C3', 'Zeitschrift fur Naturforschung B 50 (1995)'
                ' 196-200', 1995, '10.1515/znb-1995-0206' )
    for el, how in ( ( 'Al', 'the mean of the Beq of its two sites (Al1 and'
                       ' Al2, both 6c), each the equivalent of its'
                       ' anisotropic B' ),
                     ( 'C', 'the mean of the isotropic B of its two sites'
                       ' weighted by their multiplicity (C1 3a, C2 6c)' ) ):
        u, e = g[el]
        compare.export_literature(
            f'gesing1995_al4c3_{el.lower()}', gref, 'Mean squared'
            f' displacement of {el} in Al4C3 (Ueq = B/(8 pi^2)), from {how},'
            ' Table II of the publication, refined from single crystal X-ray'
            ' data (MoKa, four-circle diffractometer, empirical absorption'
            ' and isotropic secondary extinction corrections, R = 0.033 for'
            ' 135 structure factors). The temperature is not stated (taken'
            ' as 293 K).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round( u, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] } ] )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
