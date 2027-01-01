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
# msd against the displacements of Schulz and Thiemann 1977, heat capacity
# and entropy against NIST-JANAF Al-071, the phonon branches against the
# Raman frequencies and the sound velocities of the elastic constants of
# McNeil et al. 1993, and total cross sections of the data file and the
# proposed one. Also the files for ncrystal-datalib: validation plots, the
# data sets, and the alternative data file.

import json

import NCrystal as NC
import numpy as np
from produce import a, c, cell, elements, fn, fn_mp, rows, z_n

from ncdataprep import compare, matutils, phonons, plots, review

janaf_table = 'Al-071'
NAT = 2 # atoms per formula unit
MEV_PER_THZ = 4.135667696
MEV_PER_INVCM = 0.1239841984 # meV per cm^-1 (h c)
HBAR_MEV_S = 6.582119569e-13 # meV s
# Density used by McNeil et al. 1993 (p. 1135, kg/m^3), and the error of
# their Raman frequencies (p. 1134, cm^-1).
RHO_MCNEIL = 3255.0
RAMAN_ERR = 1.0
PDB = compare.proposed( 'phonondb mp-661 (PBEsol, with LO-TO)' )
MP = compare.candidate( 'Materials Project mp-661 (pheasy)' )
OLD = compare.old( 'phonondb 2018, OCLIMAX (Ramic)' )

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file (Schulz 1977, phonondb)',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    out = matutils.subdir( 'output' )
    return ( ( OLD, files()[0][1] ), ( PDB, out / fn ), ( MP, out / fn_mp ) )

def ph( key = 'phonondb' ):
    return review.phonopy_results( key )

def schulz():
    # Schulz and Thiemann 1977: {element: (U11, U33, Ueq, error of Ueq)}
    # (Aa^2), Ueq = (2 U11 + U33)/3 with the errors of U11 and U33 combined.
    out = {}
    for r in rows( 'schulz1977.csv' ):
        u11, u33 = float( r['U11'] ), float( r['U33'] )
        e11, e33 = 1e-4 * float( r['U11_err'] ), 1e-4 * float( r['U33_err'] )
        out[r['site']] = ( u11, u33, ( 2 * u11 + u33 ) / 3,
                           float( np.hypot( 2 * e11, e33 ) / 3 ) )
    return out

def nipko():
    # Sound velocities (km/s) of polycrystalline AlN quoted by Nipko and Loong
    # 1998.
    return { x['label'] : float( x['value'] )
             for x in rows( 'nipko1998.csv' ) if x['quantity'] == 'velocity' }

def raman( unit = MEV_PER_INVCM ):
    # Raman energies of McNeil et al. 1993 (Table II), meV (or cm^-1 with
    # unit 1), the two E2 modes named E2(low) and E2(high) by energy.
    out = {}
    for x in sorted( rows( 'mcneil1993_table2.csv' ),
                     key = lambda x: float( x['frequency_invcm'] ) ):
        k = x['symmetry']
        if k == 'E2':
            k = 'E2(high)' if 'E2(low)' in out else 'E2(low)'
        out[k] = float( x['frequency_invcm'] ) * unit
    return out

def elastic():
    # Elastic constants of McNeil et al. 1993 (Table IV): {name: (GPa, err)}.
    return { r['constant'] : ( float( r['value_GPa'] ), float( r['err_GPa'] ) )
             for r in rows( 'mcneil1993_table4.csv' ) }

def christoffel( C, ct ):
    # Sound velocities (km/s, ascending) of a hexagonal crystal with elastic
    # constants C ({name: GPa}, arrays allowed) along a direction at cos(theta)
    # = ct to the c axis, with the density of McNeil et al.
    c11, c12, c13, c33, c44 = ( np.asarray( C[k], float ) for k in (
        'C11', 'C12', 'C13', 'C33', 'C44' ) )
    st = np.sqrt( 1 - ct * ct )
    G = np.zeros( ( *c11.shape, 3, 3 ) )
    G[...,0,0] = c11 * st**2 + c44 * ct**2
    G[...,1,1] = ( c11 - c12 ) / 2 * st**2 + c44 * ct**2
    G[...,2,2] = c44 * st**2 + c33 * ct**2
    G[...,0,2] = G[...,2,0] = ( c13 + c44 ) * st * ct
    return np.sqrt( np.linalg.eigvalsh( G ) * 1e9 / RHO_MCNEIL ) / 1e3

def debye_mean( C ):
    # Debye mean velocity <1/v^3>^(-1/3) over directions and branches (km/s),
    # as phonons.py takes it for the calculations.
    x, w = np.polynomial.legendre.leggauss( 16 )
    inv3 = sum( wi / 2 * np.mean( christoffel( C, xi )**-3.0, axis = -1 )
                for xi, wi in zip( x, w, strict = True ) )
    return inv3**( -1 / 3 )

def elastic_sound():
    # Sound velocities (km/s) of the elastic constants of McNeil et al. along
    # a and c (ascending, each with its error), the Debye mean velocity and
    # Debye temperature with their errors (constants varied independently
    # within their errors).
    e = elastic()
    C = { k : v for k, ( v, _ ) in e.items() }
    out = {}
    for name, ct in ( ( 'a', 0.0 ), ( 'c', 1.0 ) ):
        v = christoffel( C, ct )
        # each velocity is sqrt(Cx/rho) of one constant (or of C66)
        cx = { 'a' : ( C['C44'], ( C['C11'] - C['C12'] ) / 2, C['C11'] ),
               'c' : ( C['C44'], C['C44'], C['C33'] ) }[name]
        ex = { 'a' : ( e['C44'][1], np.hypot( e['C11'][1], e['C12'][1] ) / 2,
                       e['C11'][1] ),
               'c' : ( e['C44'][1], e['C44'][1], e['C33'][1] ) }[name]
        out[name] = [ ( float( x ), float( x * dc / ( 2 * c_ ) ) )
                      for x, c_, dc in zip( v, cx, ex, strict = True ) ]
    rng = np.random.default_rng( 1 )
    mc = { k : rng.normal( v, dv, 4000 ) for k, ( v, dv ) in e.items() }
    vd = debye_mean( mc )
    out['debye_mean'] = ( float( debye_mean( C ) ), float( vd.std() ) )
    td = debye_temperature( vd )
    out['debye_temperature'] = ( float( debye_temperature(
        out['debye_mean'][0] ) ), float( td.std() ) )
    return out

def sedmidubsky():
    return { r['quantity'] : float( r['value'] )
             for r in rows( 'sedmidubsky2009.csv' ) }

def janaf_text():
    return { ( r['source'], r['quantity'] ) : float( r['value'] )
             for r in rows( 'janaf_Al-071_text.csv' ) }

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def bragg_diff( m1, m2, wl ):
    # Mean and largest relative difference of the Bragg cross sections of
    # two loaded materials (m2 against m1) where m1 is above 1% of its mean.
    x1, x2 = m1.scatter.xsect( wl = wl ), m2.scatter.xsect( wl = wl )
    sel = x1 > 0.01 * x1.mean()
    r = np.abs( x2[sel] / x1[sel] - 1 )
    return float( r.mean() ), float( r.max() )

def with_structure( f, uij = None ):
    # The data file f with the structure of Schulz and Thiemann 1977.
    comp = NC.NCMATComposer( f'{f}' )
    comp.set_cellsg( **cell, spacegroup = 186 )
    al = ( 'Al', 1 / 3, 2 / 3, 0 ) + ( ( uij, ) if uij else () )
    comp.set_atomsites( [ al, ( 'N', 1 / 3, 2 / 3, z_n ) ] )
    return comp

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    f0 = files()[0][1]
    m = NC.load( f'{f0};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    curves = [ ( 'data file, COD 9011657 (Xu and Ching 1993)', m, '-' ),
               ( 'Schulz and Thiemann 1977 (proposed)',
                 with_structure( f0 ).load( 'temp=293.15K;comp=bragg' ),
                 '--' ),
               ( 'COD 9008860 (Wyckoff 1963)', cif( 'cod_9008860.cif' ),
                 ':' ),
               ( 'COD 1010514 (Ott 1924)', cif( 'cod_1010514.cif' ), ':' ),
               ( 'mp-661 (DFT)', cif( 'mp-661.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 6.0, 2201 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        si = x.info.structure_info
        print( f'{lbl}: a {si["a"]:.4f}, c {si["c"]:.4f} Aa, volume'
               f' {si["volume"]:.3f} Aa^3, density {x.info.density:.4f}' )
    for lbl, x, _ in curves[1:]:
        md, mx = bragg_diff( curves[0][1], x, wl )
        print( f'Bragg cross section of {lbl} against the data file:'
               f' mean {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_title( 'AlN at 293.15 K (dynamics of the data file), structures'
                  ' compared', fontsize = 9 )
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
    axs[1].set_xlim( 0, 120 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    s = schulz()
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
        _, _, u, e = s[el]
        ax.errorbar( [ 293 ], [ u ], e, fmt = 'o', ms = 3, color = 'k',
                     label = compare.measured(
                         'Ueq, Schulz and Thiemann 1977 (X-ray, 293 K'
                         ' assumed)' ) if k == 0 else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def janaf_range( tmin = 100, tmax = 1000 ):
    T, cp, S = compare.janaf( janaf_table, tmin = tmin, tmax = tmax )
    return T, cp, S

def plot_thermo():
    T, cp, S = janaf_range()
    dev = compare.plot_thermo( vdos_files(), T, cp / NAT, S / NAT,
                               'NIST-JANAF Al-071', 1000, name = 'thermo.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at ' +
               ', '.join( f'{t:g}K {100 * x:+.1f}% {100 * y:+.1f}%'
                          for t, x, y in zip( T, dc, ds, strict = True ) ) )

def branches( key ):
    return ph( key )['bands']

def qlen( dn ):
    # |q| (1/Aa) at xi = 1 along a direction (cell of Schulz and Thiemann).
    astar = 4 * np.pi / ( np.sqrt( 3 ) * a )
    return { 'Gamma-M' : astar, 'Gamma-K' : np.sqrt( 3 ) * astar,
             'Gamma-A' : 2 * np.pi / c }[dn]

def plot_dispersion( plt ):
    # Branches of phonondb and of the Materials Project, with the Raman
    # frequencies at Gamma and the sound velocities of the elastic constants
    # of McNeil et al. 1993.
    ram = raman()
    snd = elastic_sound()
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 1, 0.58, 0.8 ]
                                             } )
    sts = dict( zip( ( PDB, MP ), compare.styles( [ PDB, MP ] ),
                     strict = True ) )
    for ax, dn in zip( axs, ( 'Gamma-M', 'Gamma-K', 'Gamma-A' ),
                       strict = True ):
        for key, lbl in ( ( 'phonondb', PDB ), ( 'mp', MP ) ):
            b = branches( key )[dn]
            st = sts[lbl]
            for i, f in enumerate( b['branches'] ):
                ax.plot( b['xi'], MEV_PER_THZ * np.array( f ), lw = 0.8,
                         color = st['color'], ls = st.get( 'ls', '-' ),
                         label = lbl if i == 0 else None )
        ax.plot( [ 0 ] * len( ram ), list( ram.values() ), 'ks', mfc = 'none',
                 ms = 5, label = compare.measured(
                     'Raman, McNeil et al. 1993' ) )
        xm = { 'Gamma-M' : 0.2, 'Gamma-K' : 0.12, 'Gamma-A' : 0.3 }[dn]
        for i, ( v, _ ) in enumerate( snd['c' if dn == 'Gamma-A' else 'a'] ):
            ax.plot( [ 0, xm ], [ 0, HBAR_MEV_S * v * 1e13 * qlen( dn ) * xm ],
                     'k-', lw = 1.6, label = compare.measured(
                         'sound velocities, elastic constants of McNeil et'
                         ' al. 1993' ) if i == 0 else None )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, b['xi'][-1] )
        ax.set_xlabel( 'xi [r.l.u.]' )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 120 )
    plots.save( fig, 'dispersion.svg' )

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 20 K, and the ratio of their parts other than Bragg diffraction.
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
            wl = [ 1.0, 4.0, 10.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the inelastic cross section'
               ' at 1, 4 and 10 Aa: ' + ', '.join(
                   f'{y / x - 1:+.4f}' for x, y in zip( *inel,
                                                         strict = True ) ) )
        print( f'{t}: proposed/data file - 1 of the cross section without'
               f' Bragg diffraction: largest {np.abs( r ).max():.4f}, at 1 Aa'
               f' {r[np.searchsorted( wl, 1.0 )]:+.4f}, at 4 Aa'
               f' {r[np.searchsorted( wl, 4.0 )]:+.4f}' )
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0, 4.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               ' section at 1, 2 and 4 Aa: ' + ', '.join(
                   f'{y / x - 1:+.4f}' for x, y in zip( *el, strict = True ) ) )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1,\nwithout Bragg diffraction' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def debye_temperature( v_kms ):
    # Debye temperature (K) of the mean sound velocity v (km/s), with the
    # number density of the cell of Schulz and Thiemann 1977.
    n = 4 / ( np.sqrt( 3 ) / 2 * a * a * c ) * 1e30
    return ( 1.054571817e-34 * v_kms * 1e3 * ( 6 * np.pi**2 * n )**( 1 / 3 )
             / 1.380649e-23 )

def measured_debye():
    # Debye mean of the longitudinal and shear velocities of Gerlich et al.
    # (polycrystal), and its Debye temperature.
    v = nipko()
    vm = ( ( 1 / v['longitudinal']**3 + 2 / v['shear']**3 ) / 3 )**( -1 / 3 )
    return vm, debye_temperature( vm )

def vdos_debye( f ):
    # Debye temperature (K) of the E^2 limit of the VDOS curves of a data
    # file at low energy (the first grid point, as NCrystal extends it), per
    # element.
    out = {}
    for el in elements:
        E, g = compare.full_vdos( f, el )
        i = np.nonzero( E > 0 )[0][0] + 49   # the first point of the grid
        out[el] = float( ( 3 * E[i]**2 / g[i] )**( 1 / 3 ) / compare.KB )
    return out

S_LO, S_HI, E_LO, E_HI = None, None, 0.030, 0.070

def scale_factors():
    # Ratios of measured to phonondb energies at Gamma: E2(low) for the low
    # energies, the mean of E2(high), A1(TO) and E1(TO) for the high ones.
    ram = raman()
    g = dict( ph()['gamma']['modes'] )
    modes = sorted( ph()['gamma']['modes'], key = lambda x: x[1] )
    e2 = [ MEV_PER_THZ * f for k, f in modes if k == 'E2' ]
    lo = ram['E2(low)'] / e2[0]
    hi = np.mean( [ ram['E2(high)'] / e2[1],
                    ram['A1(TO)'] / ( MEV_PER_THZ * g['A1'] ),
                    ram['E1(TO)'] / ( MEV_PER_THZ * g['E1'] ) ] )
    return float( lo ), float( hi )

def scaled_check( lo, hi ):
    # The proposed curves with the phonon energies scaled by lo below 30 meV
    # and by hi above 70 meV (linear in between): Cv/Cp-1 and S/S-1 against
    # NIST-JANAF, S against Sedmidubsky et al., msd at 293 K. A check, not a
    # candidate.
    def f( E ):
        w = np.clip( ( E_HI - E ) / ( E_HI - E_LO ), 0.0, 1.0 )
        return E * ( hi + ( lo - hi ) * w )
    src = matutils.subdir( 'output' ) / fn
    comp = NC.NCMATComposer( str( src ) )
    curves = {}
    for el, cv in review.old_curves( src ).items():
        e, g = phonons.warped( cv, f )
        comp.set_dyninfo_vdos( el, e, g )
        curves[el] = ( e, g )
    T, cp, S = janaf_range( 100, 600 )
    cvs = [ sum( 0.5 * compare.cv( *compare.full_curve( *curves[el] ), t )
                 for el in elements ) for t in T ]
    ss = [ review.entropy( curves, { 'Al' : 0.5, 'N' : 0.5 }, t ) for t in T ]
    m = review.msd( comp )
    s298 = NAT * review.entropy( curves, { 'Al' : 0.5, 'N' : 0.5 }, 298.15 )
    print( f'  S(298.15K) {s298:.3f} J/(K mol), Sedmidubsky'
           f' {100 * ( s298 / sedmidubsky()["S298"] - 1 ):+.1f}%' )
    print( f'scaled check (x{lo:.4f} below {1e3 * E_LO:g} meV, x{hi:.4f}'
           f' above {1e3 * E_HI:g} meV): ' + ', '.join(
               f'{t:g}K Cv/Cp-1 {100 * ( NAT * x / y - 1 ):+.1f}% S/S-1'
               f' {100 * ( NAT * s / z - 1 ):+.1f}%' for t, x, y, s, z in zip(
                   T, cvs, cp, ss, S, strict = True ) ) + f', msd {m}' )

def summary():
    s = schulz()
    sd = sedmidubsky()
    jt = janaf_text()
    cal = 4.184
    s_dem = cal * jt[( 'Demidenko1975', 'S298' )]
    for lbl, f in vdos_files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = msd_at( f, 293 )
        m20 = msd_at( f, 20 )
        S = NAT * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: density {info.density:.4f} g/cm3, S(298.15K)'
               f' {S:.3f} J/(K mol AlN)'
               f' (JANAF {100 * ( S / 20.142 - 1 ):+.1f}%,'
               f' Sedmidubsky {100 * ( S / sd["S298"] - 1 ):+.1f}%,'
               f' Demidenko {100 * ( S / s_dem - 1 ):+.1f}%), msd at 293K'
               ' [Aa^2]: ' + ', '.join(
                   f'{k} {v:.5f} ({100 * ( v / s[k][2] - 1 ):+.0f}% from'
                   ' Schulz)' for k, v in msd.items() ) + ', at 20K: '
               + ', '.join( f'{k} {v:.5f}' for k, v in m20.items() ) )
        vd = vdos_debye( f )
        print( '  Debye temperature of the E^2 limit: ' + ', '.join(
            f'{k} {v:.0f} K' for k, v in vd.items() ) + ', both'
               f' {np.mean( [ v**-3 for v in vd.values() ] )**( -1 / 3 ):.0f}'
               ' K' )
        for el in elements:
            E, gg = compare.full_vdos( f, el )
            lo = E < 0.02
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * gg, E ):.2f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV, weight below 20 meV'
                   f' {np.trapezoid( gg[lo], E[lo] ):.4f}' )
    vm, td = measured_debye()
    print( f'Gerlich et al. (as quoted): Debye mean velocity {vm:.3f} km/s,'
           f' Debye temperature {td:.0f} K' )
    es = elastic_sound()
    vm = es['debye_mean'][0]
    print( 'McNeil et al. 1993 (elastic constants): sound along a ' + ', '.join(
        f'{x:.3f}({1e3 * e:.0f})' for x, e in es['a'] ) + ', along c '
           + ', '.join( f'{x:.3f}({1e3 * e:.0f})' for x, e in es['c'] )
           + ' km/s, Debye mean velocity {:.3f}({:.0f}) km/s, Debye'
           ' temperature {:.0f}({:.0f}) K'.format(
               es['debye_mean'][0], 1e3 * es['debye_mean'][1],
               *es['debye_temperature'] ) )
    ram = raman()
    jT, jcp, _ = janaf_range( 100, 300 )
    for k in ( 'phonondb', 'phonondb_without_nac', 'mp' ):
        v = ph( k )
        c_ = v['msd_meshes']
        print( f'phonopy {k}: msd extrapolated ' + ', '.join(
            f'{el} {c_[el + "_extrapolated"]:.5f}' for el in elements )
               + f', imaginary modes {v["n_imaginary"]}, Debye mean velocity'
               f' {v["sound"]["debye_mean"]:.3f} km/s'
               f' ({100 * ( v["sound"]["debye_mean"] / vm - 1 ):+.1f}%),'
               ' Debye temperature'
               f' {debye_temperature( v["sound"]["debye_mean"] ):.0f} K' )
        print( '  sound along a ' + ', '.join(
            f'{x:.2f} ({100 * ( x / y - 1 ):+.1f}%)' for x, ( y, _ ) in zip(
                sorted( v['sound']['a'][0] ), es['a'], strict = True ) )
               + ', along c ' + ', '.join(
            f'{x:.2f} ({100 * ( x / y - 1 ):+.1f}%)' for x, ( y, _ ) in zip(
                sorted( v['sound']['c'][0] ), es['c'], strict = True ) )
               + ' km/s (against McNeil et al.)' )
        print( '  uij at 293K: ' + ', '.join(
            f'{st} U11 {x["uij"][0]:.5f} U33 {x["uij"][2]:.5f} anisotropy'
            f' {x["anisotropy"]:.3f}' for st, x in v['sites'].items() ) )
        th = v['thermal']
        r = [ np.interp( t, th['temperatures'], th['cv'] )
              / jcp[list( jT ).index( t )] - 1 for t in ( 100, 200, 298.15 ) ]
        print( '  phonopy mesh sums: Cv/Cp(JANAF)-1 at 100, 200 and 298.15K '
               + ', '.join( f'{100 * x:+.1f}%' for x in r ) + ', S(298.15K)'
               f' {np.interp( 298.15, th["temperatures"], th["entropy"] ):.2f}'
               ' J/(K mol AlN)' )
        g = v['gamma']
        print( '  Gamma (meV): ' + ', '.join(
            f'{lbl} {MEV_PER_THZ * f:.2f}' for lbl, f in g['modes'] )
               + '; LO along a ' + ', '.join( f'{MEV_PER_THZ * f:.2f}'
                                              for f in g['lo']['a']
                                              if f > 1 )
               + ', along c ' + ', '.join( f'{MEV_PER_THZ * f:.2f}'
                                           for f in g['lo']['c'] ) )
    print( 'Raman (meV): ' + ', '.join( f'{k} {x:.1f}' for k, x
                                       in ram.items() ) )
    for el, ( u11, u33, u, e ) in s.items():
        print( f'Schulz and Thiemann {el}: U11 {u11} U33 {u33} Ueq {u:.5f}'
               f' +- {e:.5f}, anisotropy'
               f' {matutils.anisotropy( [ u11, u11, u33 ] ):.3f}' )
    lo, hi = scale_factors()
    scaled_check( lo, hi )
    for s in ( 1.02, 1.035 ):
        scaled_check( s, s )
    f1 = matutils.subdir( 'output' ) / fn
    wl = np.linspace( 0.5, 6.0, 2201 )
    m1 = NC.load( f'{f1};temp=293.15K;comp=bragg' )
    m2 = with_structure( f1 ).load( 'temp=293.15K;comp=bragg' )
    md, mx = bragg_diff( m2, m1, wl )
    print( f'Bragg cross section, uij of Al alone (proposed with and'
           f' without): mean {100 * md:.3f}%, largest {100 * mx:.2f}%' )
    for lbl, f in vdos_files():
        print( f'{lbl}: H(298.15)-H(0) {NAT * enthalpy( f ):.3f} kJ/mol'
               f' (JANAF 3.871, Sedmidubsky {sd["H298-H0"]}, Demidenko'
               f' {cal * jt[( "Demidenko1975", "H298-H0" )] / 1e3:.3f})' )

def enthalpy( f, t = 298.15 ):
    # Harmonic H(t)-H(0) (kJ per mol of atoms) of a data file, from Cv.
    T = np.linspace( 0.5, t, 600 )
    return float( np.trapezoid( compare.cv_file( f, T ), T ) ) / 1e3

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def pct( x, nd = 1 ):
    return f'{round( 100 * x, nd ) + 0.0:+.{nd}f}%'

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF_REF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                 ' Edition, table Al-071 (aluminum nitride)', 'Journal of'
                 ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                 1998, '10.18434/T42S31' )
SCHULZ_REF = ref( [ 'H.Schulz', 'K.H.Thiemann' ], 'Crystal structure'
                  ' refinement of AlN and GaN', 'Solid State Communications'
                  ' 23 (1977) 815-819', 1977, '10.1016/0038-1098(77)90959-0' )
SEDM_REF = ref( [ 'D.Sedmidubsky', 'J.Leitner', 'P.Svoboda', 'Z.Sofer',
                  'J.Machacek' ], 'Heat capacity and phonon spectra of'
                ' A(III)N. Experiment and calculation', 'Journal of Thermal'
                ' Analysis and Calorimetry 95 (2009) 403-407', 2009,
                '10.1007/s10973-008-9246-1' )
MCNEIL_REF = ref( [ 'L.E.McNeil', 'M.Grimsditch', 'R.H.French' ],
                  'Vibrational spectroscopy of aluminum nitride', 'Journal'
                  ' of the American Ceramic Society 76 (1993) 1132-1136',
                  1993, '10.1111/j.1151-2916.1993.tb03730.x' )
PHONONDB_REF = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                    ' phonopy and phono3py', 'Journal of the Physical Society'
                    ' of Japan 92 (2023) 012001', 2023,
                    '10.7566/JPSJ.92.012001' )
MP_REF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
PHONONDB_URL = ( 'https://mdr.nims.go.jp/datasets/ffea10fa-87bd-42ee-ae3c-'
                 'aecfe5e0d7c9' )

def raman_dev( key ):
    # Calculated/measured - 1 of the zone centre energies: {label: value},
    # the LO energies of phonondb (with Born charges) along c (A1) and a
    # (E1).
    ram = raman()
    v = ph( key )
    modes = sorted( v['gamma']['modes'], key = lambda x: x[1] )
    e2 = [ MEV_PER_THZ * f for k, f in modes if k == 'E2' ]
    g = { k : MEV_PER_THZ * f for k, f in modes if k != 'E2' }
    out = { 'E2(low)' : e2[0] / ram['E2(low)'] - 1,
            'E2(high)' : e2[1] / ram['E2(high)'] - 1,
            'A1(TO)' : g['A1'] / ram['A1(TO)'] - 1,
            'E1(TO)' : g['E1'] / ram['E1(TO)'] - 1 }
    if v['gamma']['lo']['c']:
        out['A1(LO)'] = ( MEV_PER_THZ * max( v['gamma']['lo']['c'] )
                          / ram['A1(LO)'] - 1 )
        out['E1(LO)'] = ( MEV_PER_THZ * max( v['gamma']['lo']['a'] )
                          / ram['E1(LO)'] - 1 )
    return out

def thermo_dev( f, temps = ( 100, 200, 298.15 ) ):
    # Cv/Cp-1 and S/S-1 against NIST-JANAF at temps.
    T, cp, S = janaf_range( 100, 1000 )
    idx = [ list( T ).index( t ) for t in temps ]
    cv = NAT * compare.cv_file( f, T[idx] )
    s = NAT * compare.entropy_file( f, T[idx] )
    return cv / cp[idx] - 1, s / S[idx] - 1, s[-1]

def sdev( key ):
    # Sound velocities of a calculation against those of the elastic
    # constants of McNeil et al. (both ascending): {'a': [...], 'c': [...]}.
    es, v = elastic_sound(), ph( key )['sound']
    return { d : [ x / y - 1 for x, ( y, _ ) in zip( sorted( v[d][0] ), es[d],
                                                     strict = True ) ]
             for d in ( 'a', 'c' ) }

def validation():
    # Texts of the validation page, written for the proposed data file
    # (output/) as the data file of the material, with the curves of the
    # Materials Project as an alternative.
    out = matutils.subdir( 'output' )
    fp, fm = out / fn, out / fn_mp
    dc, ds, sp = thermo_dev( fp )
    dcm, _, smp = thermo_dev( fm )
    sd = sedmidubsky()
    s = schulz()
    msd = msd_at( fp, 293 )
    msdm = msd_at( fm, 293 )
    rp, rm = raman_dev( 'phonondb' ), raman_dev( 'mp' )
    es = elastic_sound()
    vm, evm = es['debye_mean']
    td, etd = es['debye_temperature']
    vg, _ = measured_debye()
    vp = ph()['sound']['debye_mean']
    vmp = ph( 'mp' )['sound']['debye_mean']
    _, cp, _ = janaf_range( 100, 1000 )
    cv1000 = NAT * compare.cv_file( fp, [ 1000 ] )[0] / cp[-1] - 1
    reason_mp = (
        'Same structure and kind of calculation, but with the VDOS and the'
        ' shape of the displacements of Al and N from the force constants and'
        ' Born charges of the phonons of mp-661 in the Materials Project'
        ' (pheasy). Its harmonic Cv is'
        f' {pct( dcm[0] )}, {pct( dcm[1] )} and {pct( dcm[2] )} from the Cp'
        f' of NIST-JANAF at 100, 200 and 298.15 K ({fn}: {pct( dc[0] )},'
        f' {pct( dc[1] )} and {pct( dc[2] )}), its harmonic entropy at'
        f' 298.15 K {smp:.2f} J/(K mol AlN) ({fn}: {sp:.2f}), its lowest'
        f' Raman mode (E2) {pct( rm["E2(low)"] )} from the measured one'
        f' ({fn}: {pct( rp["E2(low)"] )}), its mean sound velocity'
        f' {pct( vmp / vm - 1 )} from that of the elastic constants of'
        f' McNeil et al. 1993 ({fn}: {pct( vp / vm - 1 )}), its longitudinal'
        f' acoustic branch along c {pct( sdev( "mp" )["c"][2] )} ({fn}:'
        f' {pct( sdev( "phonondb" )["c"][2] )}), and its mean squared'
        ' displacements'
        f' at 293 K {msdm["Al"]:.5f} (Al) and {msdm["N"]:.5f} Aa^2 (N)'
        f' ({fn}: {msd["Al"]:.5f} and {msd["N"]:.5f} Aa^2).' )
    cp_comment = (
        'Heat capacity of NIST-JANAF Al-071, based on the adiabatic'
        ' calorimetry of Mah et al. 1961 (53 to 296 K) and on drop'
        ' calorimetry at higher temperatures: an evaluation of measurements.'
        f' The harmonic Cv of {fn} is {pct( dc[0] )}, {pct( dc[1] )} and'
        f' {pct( dc[2] )} from it at 100, 200 and 298.15 K. A harmonic Cv can'
        ' not exceed Cp: the phonons of the calculation are slightly too soft'
        ' at low energies, as are the lowest Raman mode and the sound'
        ' velocities (see the plot of the phonon dispersion). At 1000 K Cv is'
        f' {pct( cv1000 )} from Cp, through thermal expansion and'
        ' anharmonicity.' )
    s_comment = (
        'Entropy of NIST-JANAF Al-071, from the calorimetry of Mah et al.'
        ' 1961, 20.14(21) J/(K mol AlN) at 298.15 K, and the value of'
        f' Sedmidubsky et al. 2009, {sd["S298"]:.2f} J/(K mol AlN), from'
        ' relaxation calorimetry from 2 to 300 K on a sintered pellet. The'
        f' harmonic entropy of {fn} at 298.15 K is {sp:.2f} J/(K mol AlN),'
        f' {pct( ds[2] )} from NIST-JANAF and'
        f' {pct( sp / sd["S298"] - 1 )} from Sedmidubsky et al.: the two'
        ' measurements differ by more than their stated uncertainties.' )
    def msd_comment( el ):
        _, _, u, e = s[el]
        extra = { 'Al' : '', 'N' : (
            ' The anisotropy of N is small (U11 0.0044(2), U33 0.0046(4)'
            ' Aa^2), so its displacements are isotropic in the data file.' ) }
        return (
            f'Equivalent isotropic displacement of {el} from the single'
            ' crystal X-ray refinement of Schulz and Thiemann 1977 (R ='
            ' 0.015), temperature not stated (room temperature assumed),'
            f' Ueq = {u:.5f}({round( 1e5 * e ):d}) Aa^2, against'
            f' {msd[el]:.5f} Aa^2 from the VDOS curves of {fn} at 293 K'
            f' ({pct( msd[el] / u - 1, 0 )}). Displacements this large would'
            ' need much softer phonons, while the heat capacity shows that'
            ' those of the calculation are, if anything, too soft: the'
            ' refined values are probably raised by systematic errors, as are'
            ' often those of X-ray refinements.' + extra[el] )
    ua = ph()['sites']['Al']
    uij_comment = (
        'Anisotropic displacements U11 (= U22) and U33 of Al from the single'
        ' crystal X-ray refinement of Schulz and Thiemann 1977, temperature'
        ' not stated (room temperature assumed). U12 = U11/2 and U13 = U23 ='
        f' 0 by symmetry. {fn} has the shape of the uij of the phonon'
        ' calculation (U33/U11 ='
        f' {ua["uij"][2] / ua["uij"][0]:.3f}, measured'
        f' {s["Al"][1] / s["Al"][0]:.3f}), scaled to the msd of its VDOS, so'
        ' at 293 K its values are about'
        f' {pct( msd["Al"] / s["Al"][2] - 1, 0 )} from the measured ones.' )
    def lst( r, keys ):
        return ', '.join( f'{k} {pct( r[k] )}' for k in keys )
    sp_, sm_ = sdev( 'phonondb' ), sdev( 'mp' )
    disp_comment = (
        'Raman energies of single crystal AlN at room temperature (McNeil et'
        ' al. 1993, +-1 cm^-1) and the sound velocities of the elastic'
        ' constants they measured by Brillouin scattering (with their'
        ' density, 3.255 g/cm^3). The phonon dispersion measured by inelastic'
        ' X-ray scattering (Schwoerer-Boehning et al. 1999, resolution about 9'
        f' meV) is published only as a figure. The branches of {fn},'
        ' phonondb mp-661 (PBEsol, with Born charges), give '
        + lst( rp, ( 'E2(low)', 'E2(high)', 'A1(TO)', 'E1(TO)', 'A1(LO)',
                     'E1(LO)' ) )
        + ' from the measured energies, transverse acoustic velocities'
        f' {pct( sp_["a"][0] )} and {pct( sp_["a"][1] )} along a and'
        f' {pct( sp_["c"][0] )} along c, longitudinal {pct( sp_["a"][2] )}'
        f' and {pct( sp_["c"][2] )}. Their mean sound velocity'
        f' <1/v^3>^(-1/3) is {vp:.2f} km/s, {pct( vp / vm - 1 )} from'
        f' {vm:.2f}({round( 100 * evm ):d}) km/s of the elastic constants, a'
        f' Debye temperature of {td:.0f}({etd:.0f}) K (polycrystalline AlN,'
        f' Gerlich et al. 1986: {vg:.2f} km/s). The force constants of the'
        ' Materials Project (mp-661, pheasy, with its Born charges) give '
        + lst( rm, ( 'E2(low)', 'E2(high)', 'A1(TO)', 'E1(TO)', 'A1(LO)',
                     'E1(LO)' ) )
        + f', transverse acoustic velocities {pct( sm_["a"][0] )},'
        f' {pct( sm_["a"][1] )} and {pct( sm_["c"][0] )}, longitudinal'
        f' {pct( sm_["a"][2] )} and {pct( sm_["c"][2] )}, and a mean sound'
        f' velocity of {vmp:.2f} km/s.' )
    sec = lambda k: max( ph( k )['bands'][d]['max_second_difference'] # noqa: E731
                         for d in ( 'Gamma-M', 'Gamma-K', 'Gamma-A' ) )
    def line_reason( k ):
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap: the largest second difference'
                 f' along a branch is {sec( k ):.2f} THz, and the curves were'
                 ' checked by eye.' )
    vdos_reason = (
        'The generalised phonon density of states of AlN measured by'
        ' inelastic neutron scattering on a powder (Nipko and Loong 1998) is'
        ' published only as a figure. It shows a broad band around 35 meV,'
        ' a gap from about 75 to 80 meV, sharp peaks near 85 and 92 meV and'
        ' a cut-off near 105 meV. The Raman energies and sound velocities'
        ' are in the plot of the phonon dispersion.' )
    return f'''\
# Validation of {fn} against the heat
# capacity and entropy of NIST-JANAF and Sedmidubsky et al. 2009, the
# displacements of Schulz and Thiemann 1977 and the Raman energies and
# elastic constants of McNeil et al. 1993.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project phonons (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_al071_aln"
divide_by = {NAT}
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_al071_aln_entropy"
divide_by = {NAT}
gamma = [0, 0]

[[plot.data]]
literature = "sedmidubsky2009_aln_entropy"
divide_by = {NAT}
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Al"
cfg = [""]
comment = {q( msd_comment( 'Al' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "schulz1977_aln_al"
element = "Al"

[[plot]]
kind = "msd"
title = "displacements of N"
cfg = [""]
comment = {q( msd_comment( 'N' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "schulz1977_aln_n"
element = "N"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Al"
cfg = [""]
comment = {q( uij_comment )}
xmin = 1
xmax = 600

[[plot.data]]
literature = "schulz1977_aln_uij_al"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-K", "Gamma-A"]
direction_vectors = {{ "Gamma-M" = [1, 0, 0], "Gamma-K" = [1, 1, 0],\
 "Gamma-A" = [0, 0, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "mcneil1993_aln_raman"

[[plot.data]]
literature = "mcneil1993_aln_sound"

[[plot.data]]
literature = "togo_phonondb_mp661_aln"
line = true
line_reason = {q( line_reason( 'phonondb' ) )}
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp661_aln"
line = true
line_reason = {q( line_reason( 'mp' ) )}
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def export_bands( key, ident, reference, origin, stated_at ):
    series = [ { 'direction' : dn, 'xi' : b['xi'],
                 'frequency_THz' : [ x + 0.0 for x in f ] }
               for dn, b in branches( key ).items() for f in b['branches'] ]
    compare.export_literature(
        ident, reference, origin + ', along (xi,0,0) (Gamma-M), (xi,xi,0)'
        ' (Gamma-K) and (0,0,xi) (Gamma-A), xi in reciprocal lattice units'
        ' of the hexagonal cell in steps of 0.01, one series per branch,'
        ' followed through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors.', 'dispersion', series,
        terms = 'CC-BY-4.0', stated_at = stated_at, calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final, with
    # the Materials Project as an extra data file.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    T, cp, S = janaf_range( 100, 1000 )
    origin = ( ' of crystalline AlN per mol of AlN, from 100 to'
               f' {T[-1]:g} K, from table Al-071 of NIST-JANAF, based on the'
               ' adiabatic calorimetry of Mah et al., U.S. Bureau of Mines'
               ' Report of Investigations 5716 (1961), 53 to 296 K, and on drop'
               ' calorimetry at higher temperatures. An evaluation of'
               ' calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_al071_aln', JANAF_REF, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_al071_aln_entropy', JANAF_REF, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    sd = sedmidubsky()
    compare.export_literature(
        'sedmidubsky2009_aln_entropy', SEDM_REF, 'Standard entropy of AlN at'
        ' 298.15 K per mol of AlN, from the heat capacity measured by'
        ' relaxation calorimetry (PPMS) from 2 to 300 K on a sintered pellet'
        ' of AlN powder (the accuracy of the heat capacity is claimed not to'
        ' exceed 3%), Table 1 of the publication, which gives no'
        ' uncertainty.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ],
            's_J_per_K_mol' : [ sd['S298'] ] } ] )
    s = schulz()
    sample = ( ' refined from single crystal X-ray data (automatic'
               ' diffractometer, absorption corrected by Gaussian'
               ' integration, isotropic extinction refined, R = 0.015),'
               ' Table 2 of the publication. The temperature is not stated'
               ' (taken as 293 K).' )
    for el in elements:
        u11, u33, u, e = s[el]
        compare.export_literature(
            f'schulz1977_aln_{el.lower()}', SCHULZ_REF, 'Mean squared'
            f' displacement of {el} in AlN, Ueq = (2 U11 + U33)/3 of its'
            f' anisotropic displacements (U11 = {u11}, U33 = {u33} Aa^2),'
            + sample, 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round( u, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] } ] )
    r = { x['site'] : x for x in rows( 'schulz1977.csv' ) }['Al']
    compare.export_literature(
        'schulz1977_aln_uij_al', SCHULZ_REF, 'Anisotropic displacements U11'
        ' (= U22) and U33 of Al in AlN (U12 = U11/2, U13 = U23 = 0 by'
        ' symmetry),' + sample, 'uij',
        [ { 'site' : 'Al', 'component' : comp, 'temperatures_K' : [ 293.0 ],
            'uij_AA2' : [ float( r[comp] ) ],
            'uij_err_AA2' : [ 1e-4 * float( r[comp + '_err'] ) ] }
          for comp in ( 'U11', 'U33' ) ] )
    sample = ( ' single crystal of AlN grown by sublimation-recondensation'
               ' at 2250 C (343(17) ppm by weight of oxygen), at room'
               ' temperature (taken as 293 K)' )
    compare.export_literature(
        'mcneil1993_aln_raman', MCNEIL_REF, 'Energies of the optical phonons'
        ' at the zone centre measured by Raman scattering on a' + sample
        + ', all with an error of 1.0 cm^-1, Table II of the publication, one'
        ' series per mode (A1 and E1 transverse (TO) and longitudinal (LO)'
        ' optical modes, low and high E2 modes, both printed E2).',
        'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : 'Gamma',
            'branch' : k.split( '(' )[0] if k.startswith( 'E2' ) else k,
            'method' : 'Raman', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [ v ],
            'wavenumber_err_invcm' : [ RAMAN_ERR ] }
          for k, v in raman( 1.0 ).items() ] )
    es = elastic_sound()
    pol = { 'a' : ( 'TA (along c)', 'TA (in plane)', 'LA' ),
            'c' : ( 'TA', 'TA', 'LA' ) }
    compare.export_literature(
        'mcneil1993_aln_sound', MCNEIL_REF, 'Sound velocities v = sqrt(C/rho)'
        ' of the elastic constants measured by Brillouin scattering on a'
        + sample + ', Table IV of the publication, with the density used'
        ' there, 3.255 g/cm^3: in the basal plane (the same along Gamma-M and'
        ' Gamma-K) sqrt(C44/rho) (TA polarised along c), sqrt(C66/rho) with'
        ' C66 = (C11-C12)/2 (TA in the plane) and sqrt(C11/rho) (LA), along c'
        ' sqrt(C44/rho) (both TA) and sqrt(C33/rho) (LA), with the errors of'
        ' the constants.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : b,
            'velocity_m_per_s' : round( 1e3 * v ),
            'velocity_err_m_per_s' : round( 1e3 * e ),
            'method' : 'elastic constants' }
          for d, k in ( ( 'Gamma-M', 'a' ), ( 'Gamma-K', 'a' ),
                        ( 'Gamma-A', 'c' ) )
          for i, ( b, ( v, e ) ) in enumerate( zip( pol[k], es[k],
                                                    strict = True ) )
          if not ( k == 'c' and i == 1 ) ] )
    export_bands(
        'phonondb', 'togo_phonondb_mp661_aln', PHONONDB_REF,
        'Phonon branches of AlN calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-661, {PHONONDB_URL}, the same'
        f' calculation as the phonon spectra of {fn}', PHONONDB_URL )
    export_bands(
        'mp', 'materialsproject_mp661_aln', MP_REF,
        'Phonon branches of AlN calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy), with the non-analytic'
        ' term from its Born charges, entry mp-661,'
        ' https://www.materialsproject.org/materials/mp-661, the same'
        f' calculation as the phonon spectra of {fn_mp}',
        'https://next-gen.materialsproject.org/about/terms' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_dispersion( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
