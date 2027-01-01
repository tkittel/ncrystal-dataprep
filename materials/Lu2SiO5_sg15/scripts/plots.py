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
# with other uij, Lu-O and Si-O distances, VDOS curves (of NCrystal 4.4.6,
# made with OCLIMAX, and made with phonopy from the same phonondb
# calculation), their low-energy limit, msd against the neutron and X-ray
# refinements, heat capacity against Cong et al. 2009, total cross
# sections, and measured total cross sections of Lu against the 1/v
# absorption of NCrystal. Also a check of the uij orientation with
# independent structure factors, the numbers of the header of the proposed
# file (output/numbers.json), and the files for ncrystal-datalib, written
# for the proposed file output/Lu2SiO5_sg15.ncmat.

import json

import NCrystal as NC
import numpy as np
from produce import cell, cif_sites, fn, phonondb_uij

from ncdataprep import compare, matutils, plots, review

elements = ( 'Lu', 'Si', 'O' )
fractions = { 'Lu' : 2 / 8, 'Si' : 1 / 8, 'O' : 5 / 8 }
OLD = compare.old( 'phonondb mp-16969 (PBEsol), OCLIMAX' )
NEW = compare.proposed( 'phonondb mp-16969 (PBEsol), phonopy' )
exfor_sets = ( ( '21025004', 'Brunner and Widder 1967, Lu2O3, O subtracted' ),
               ( '30224021', 'Zimmerman et al. 1967, Lu2O3, O subtracted' ),
               ( '14018002', 'Young 1968, Lu2O3, O subtracted' ),
               ( '21498012', 'Knorr and Schmatz 1970, Lu metal' ) )
# Ueq (Aa^2) and esd of the sites, from the CIF files: Gustafsson et al.
# 2001 (neutron, COD 2012009) and Cong et al. 2009 (X-ray, COD 2300211,
# labels of the neutron refinement in brackets).
neutron_ueq = { 'Lu1' : ( .0053, .0005 ), 'Lu2' : ( .0052, .0005 ),
                'Si' : ( .0042, .0007 ), 'O1' : ( .0093, .0006 ),
                'O2' : ( .0075, .0006 ), 'O3' : ( .0078, .0006 ),
                'O4' : ( .0082, .0006 ), 'O5' : ( .0063, .0006 ) }
xray_ueq = { 'Lu1 (Lu2)' : ( .00707, .00009 ), 'Lu2 (Lu1)' : ( .00744, .00009 ),
             'Si1 (Si)' : ( .0060, .0003 ), 'O1 (O3)' : ( .0105, .0008 ),
             'O6 (O2)' : ( .0101, .0008 ), 'O3 (O4)' : ( .0103, .0008 ),
             'O5 (O5)' : ( .0074, .0007 ), 'O7 (O1)' : ( .0108, .0008 ) }

def element_of( lbl ):
    return lbl.split()[0].rstrip( '1234567' )

def mean_ueq( table ):
    # Mean Ueq and mean esd per element (all sites have multiplicity 8).
    out = {}
    for e in elements:
        v = [ u for lbl, u in table.items() if element_of( lbl ) == e ]
        out[e] = ( float( np.mean( [ x for x, _ in v ] ) ),
                   float( np.mean( [ d for _, d in v ] ) ) )
    return out

def dyn():
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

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

def variant( uij = None ):
    # The proposed file with other uij (a dict of label: uij) or none.
    new = NC.createInfo( str( matutils.subdir( 'output' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '15:b1' )
    c.set_atomsites( [ ( el, *( x % 1 for x in pos ),
                         *( [ uij[lbl] ] if uij else [] ) )
                       for lbl, ( el, pos, _ ) in cif_sites().items() ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the proposed file and of
    # NCrystal 4.4.6, of the proposed file without and with the uij of the
    # neutron refinement, and of the CIF files with the dynamics of the
    # proposed file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'output' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    return [ ( 'proposed file (uij of phonondb)', new, '-' ),
             ( 'proposed file, uij of the neutron refinement', variant(
                 { lbl : u for lbl, ( _, _, u ) in cif_sites().items() } ),
               '--' ),
             ( 'proposed file without uij', variant(), '-.' ),
             ( 'COD 2012009 (Gustafsson et al. 2001, neutron)',
               cif( 'cod_2012009.cif' ), ':' ),
             ( 'NCrystal 4.4.6 (own dynamics, no uij)',
               load( inp / fn, ';comp=bragg' ), '-' ),
             ( 'COD 2300211 (Cong et al. 2009, X-ray)',
               cif( 'cod_2300211.cif' ), ':' ),
             ( 'mp-16969 (DFT)', cif( 'mp-16969.cif' ), '--' ) ]

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        so = compare.neighbours( i, 'Si', 'O', 4 )
        lo = compare.neighbours( i, 'Lu', 'O', 7 )
        print( f'{lbl}: V={i.structure_info["volume"]:.2f}Aa^3, density '
               f'{i.density:.4f}, Si-O {so.min():.3f}-{so.max():.3f} (mean '
               f'{so.mean():.3f}), Lu-O shortest {lo.min():.3f}, mean of 6 '
               f'nearest {lo[:,:6].mean():.3f} Aa' )

def bragg_diff( a, b, wl ):
    xa, xb = a.scatter.xsect( wl = wl ), b.scatter.xsect( wl = wl )
    return float( np.abs( xa - xb ).mean() / xb.mean() )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[3][1].scatter.xsect( wl = wl )
    out = {}
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 3:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            out[lbl] = np.abs( xs - ref ).mean() / ref.mean()
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'2012009 {out[lbl]:.2%} (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Lu2SiO5 at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 2012009 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )
    return out

def check_uij():
    # Structure factors of the proposed file against an independent sum
    # over the listed sites and uij (operations of C2/c of spglib, hall
    # number 90), also with the off-diagonal uij of all O negated (to show
    # that the check is sensitive to them).
    f = matutils.subdir( 'output' ) / fn
    u = phonondb_uij()
    s = [ ( el, tuple( x % 1 for x in pos ), u[lbl] )
          for lbl, ( el, pos, _ ) in cif_sites().items() ]
    flip = [ ( el, p, v[:3] + [ -x for x in v[3:] ] if el == 'O' else v )
             for el, p, v in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 90, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def uij_table():
    # Ueq and anisotropy (matutils.anisotropy: (largest - smallest principal
    # value)/mean) of the uij of the neutron refinement and of phonondb, per
    # site.
    ph = phonondb()['sites']
    for lbl, ( _, _, u ) in cif_sites().items():
        un = u
        up = ph[lbl]['uij']
        def an( v ):
            return matutils.anisotropy( np.linalg.eigvalsh( _cart( v ) ) )
        print( f'{lbl}: Ueq neutron {review.ueq( _cellt(), un ):.5f} '
               f'(anisotropy {an( un ):.2f}), phonondb '
               f'{review.ueq( _cellt(), up ):.5f} (anisotropy {an( up ):.2f})'
               ', principal axes: angle between largest axes '
               f'{_angle( un, up ):.0f} degrees' )

def _cellt():
    return tuple( cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                     'gamma' ) )

def _cart( u ):
    A = review._lattice( cell )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return A.T @ N @ U @ N @ A

def _angle( u1, u2 ):
    v1 = np.linalg.eigh( _cart( u1 ) )[1][:, -1]
    v2 = np.linalg.eigh( _cart( u2 ) )[1][:, -1]
    return float( np.degrees( np.arccos( min( 1.0, abs( v1 @ v2 ) ) ) ) )

def plot_vdos( plt ):
    E, _ = read_curves()
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    sts = compare.styles( [ OLD, NEW ] )
    tot = [ 0.0, 0.0 ]
    for ax, e in zip( axs, elements, strict = False ):
        for i, ( lbl, f ) in enumerate( dyn() ):
            Ef, gf = compare.full_vdos( f, e )
            ax.plot( 1e3 * Ef, gf / 1e3, label = lbl, **sts[i] )
            tot[i] = tot[i] + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
            sel = Ef < 0.010
            print( f'{lbl}, {e}: fraction of the VDOS below 10meV '
                   f'{np.trapezoid( gf[sel], Ef[sel] ):.3f}' )
        ax.set_title( e, loc = 'left' )
    for i, ( lbl, _ ) in enumerate( dyn() ):
        axs[-1].plot( 1e3 * E, tot[i] / 1e3, label = lbl, **sts[i] )
    axs[-1].set_title( 'Total (weighted by the fractions of the atoms)',
                       loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 135 )
    plots.save( fig, 'vdos.svg' )

def debye_level( f, e_max = 0.010 ):
    # Total VDOS divided by E^2 (1/eV^3, per atom) of a data file.
    E = np.linspace( 2e-4, e_max, 200 )
    g = sum( fractions[e] * np.interp( E, *compare.full_vdos( f, e ) )
             for e in elements )
    return E, g / E**2

HBAR_EVS = 6.582119569e-16

def tian_debye():
    # Debye level (g/E^2 of the normalised total VDOS, 1/eV^3) from the
    # Young's modulus measured by Tian et al. 2015 on dense polycrystalline
    # Lu2SiO5 (impulse excitation), with their Poisson ratio of 0.25 (from
    # DFT elastic constants, not measured) and the measured density of the
    # sample: isotropic velocities v_t = sqrt(G/rho), G = E/(2(1+nu)), v_l =
    # v_t sqrt(2(1-nu)/(1-2nu)), Debye mean (2/v_t^3 + 1/v_l^3)/3)^(-1/3),
    # and the number density of atoms of the data file. Also the same from
    # their DFT velocities (Table 3).
    import csv
    inp = matutils.subdir( 'input' )
    row = next( r for r in csv.DictReader(
        ( inp / 'tian2015_table3.csv' ).read_text().splitlines() )
                if r['material'] == 'Lu2SiO5' )
    rho = 1e3 * json.loads( ( inp / 'tian2015_density.json' ).read_text() )[
        'Lu2SiO5']
    E, nu = 1e9 * float( row['E_expt (GPa)'] ), float( row['v'] )
    vt = np.sqrt( E / ( 2 * ( 1 + nu ) ) / rho )
    vl = vt * np.sqrt( 2 * ( 1 - nu ) / ( 1 - 2 * nu ) )
    vm = ( ( 2 / vt**3 + 1 / vl**3 ) / 3 )**( -1 / 3 )
    info = NC.createInfo( str( matutils.subdir( 'output' ) / fn ) )
    si = info.structure_info
    n = si['n_positions'] / si['volume'] * 1e30
    level = lambda v: 3 / ( HBAR_EVS * v # noqa: E731
                            * ( 6 * np.pi**2 * n )**( 1 / 3 ) )**3
    return { 'v_t' : float( vt ), 'v_l' : float( vl ), 'v_m' : float( vm ),
             'level' : float( level( vm ) ),
             'v_m_dft' : float( row['vm (m/s)'] ),
             'level_dft' : float( level( float( row['vm (m/s)'] ) ) ) }

def plot_lowenergy( plt ):
    # The low-energy limit of the VDOS (g/E^2, which the Debye model gives
    # as 3/E_D^3), and the Debye level of the sound velocities of phonondb.
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles( [ OLD, NEW ] ),
                               strict = True ):
        E, c = debye_level( f )
        ax.plot( 1e3 * E, c, label = lbl, **st )
        print( f'{lbl}: g/E^2 at 1meV {c[np.argmin( abs( E - 1e-3 ) )]:.3g}'
               ' 1/eV^3' )
    for i, s in enumerate( phonondb()['sound'] ):
        ax.axhline( s['debye_coefficient_per_eV3'], color = f'C{i}', lw = 1,
                    ls = ':', label = 'Debye level of the acoustic branches '
                    f'of phonondb mp-16969 at q={s["q_inv_AA"]}/Aa (mean '
                    f'{s["v_debye_m_s"]:.0f} m/s)' )
        print( f'phonondb sound velocities at q={s["q_inv_AA"]}/Aa: branch '
               'means ' + ', '.join( f'{v:.0f}' for v in
                                     s['v_mean_branch_m_s'] )
               + f' m/s, Debye mean {s["v_debye_m_s"]:.0f} m/s, g/E^2 '
               f'{s["debye_coefficient_per_eV3"]:.3g} 1/eV^3' )
    td = tian_debye()
    ax.axhline( td['level'], color = 'k', lw = 1.5, label = compare.measured(
        'Debye level of the Young\'s modulus of Tian 2015 (Poisson ratio '
        f'0.25 of DFT, mean sound velocity {td["v_m"]:.0f} m/s)' ) )
    print( f'Tian 2015, measured E: v_t {td["v_t"]:.0f}, v_l '
           f'{td["v_l"]:.0f}, Debye mean {td["v_m"]:.0f} m/s, g/E^2 '
           f'{td["level"]:.3g} 1/eV^3 (from their DFT velocities, mean '
           f'{td["v_m_dft"]:.0f} m/s: {td["level_dft"]:.3g})' )
    for lbl, f in dyn():
        E, c = debye_level( f )
        print( f'{lbl}: g/E^2 at 1meV / Debye level of the measured '
               f'modulus {c[np.argmin( abs( E - 1e-3 ) )] / td["level"]:.2f}' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'Total VDOS / E^2 [1/eV^3]' )
    ax.set_xlim( 0, 10 )
    ax.set_ylim( 0, 4.4e5 )
    ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'lowenergy.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in dyn() ]
    ph = phonondb()['msd_dense']
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 3.8 ),
                             layout = 'constrained', sharey = True )
    sts = compare.styles( [ OLD, NEW ] )
    out = {}
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, _ ), m, st in zip( dyn(), msd, sts, strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph['msd'][e] ], 'C0s', ms = 4, mfc = 'none',
                 label = 'phonondb mp-16969 (phonopy, mesh '
                 f'{"x".join( str( x ) for x in ph["mesh"] )})' )
        for tab, mk, lbl in ( ( neutron_ueq, 'o', 'Gustafsson 2001, neutron' ),
                              ( xray_ueq, 'v', 'Cong 2009, X-ray' ) ):
            v = [ u for k, u in tab.items() if element_of( k ) == e ]
            ax.errorbar( [ 293 ] * len( v ), [ x for x, _ in v ],
                         [ d for _, d in v ], fmt = mk, ms = 3, color = 'k',
                         mfc = 'none' if mk == 'v' else 'k', capsize = 2,
                         label = compare.measured(
                             f'Ueq of the sites, {lbl}' ) )
        n, x = mean_ueq( neutron_ueq )[e], mean_ueq( xray_ueq )[e]
        vals = { lbl : msd_at( f, 293.15 )[e] for lbl, f in dyn() }
        out[e] = { 'neutron' : n, 'xray' : x, 'files' : vals,
                   'phonopy' : ph['msd'][e] }
        print( f'{e}: msd at 293.15K ' + ', '.join(
            f'{lbl} {v:.5f} ({v / n[0] - 1:+.1%} neutron, {v / x[0] - 1:+.1%}'
            ' X-ray)' for lbl, v in vals.items() )
            + f', phonopy {ph["msd"][e]:.5f}, mean Ueq neutron {n[0]:.5f}'
            f' (esd {n[1]:.4f}), X-ray {x[0]:.5f} (esd {x[1]:.5f}) Aa^2' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 800 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, 0.02 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    return out

def cong():
    return json.loads( ( matutils.subdir( 'input' ) / 'cong2009_cp.json' )
                       .read_text() )

def cong_cp( T ):
    c = cong()
    T = np.asarray( T, dtype = float )
    return c['fit_a'] + c['fit_b'] * T + c['fit_c'] / T**2

def read_table( name ):
    import csv
    text = ( matutils.subdir( 'input' ) / name ).read_text()
    return list( csv.DictReader( ln for ln in text.splitlines()
                                 if not ln.startswith( '#' ) ) )

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K_T (J/(K mol Lu2SiO5)): the volume and its
    # expansion beta from the fit of Table 4 of Cong et al. 2009 (303 to
    # 768 K), K_T from the Young's modulus of Tian et al. 2015 (172 GPa)
    # with their Poisson ratio of 0.25 (DFT), K = E / (3 (1 - 2 nu)).
    r = next( x for x in read_table( 'cong2009_table4.csv' )
              if x['quantity'] == 'V (nm^3)' )
    A, B, C = ( float( r[k] ) for k in 'ABC' )
    T = np.asarray( T, dtype = float )
    V = A + B * T + C * T**2
    beta = ( B + 2 * C * T ) / V
    t = next( x for x in read_table( 'tian2015_table3.csv' )
              if x['material'] == 'Lu2SiO5' )
    K = 1e9 * float( t['E_expt (GPa)'] ) / ( 3 * ( 1 - 2 * float( t['v'] ) ) )
    vmol = V * 1e-27 / 8 * 6.02214076e23
    return T * vmol * beta**2 * K, beta, K

def neumann_kopp():
    # {T: Cp} (J/(K mol Lu2SiO5)) at 100, 200 and 298.15K and S at 298.15K
    # of the Neumann-Kopp sum of measured Lu2O3 (Justice et al. 1969, Table
    # II) and quartz (NIST-JANAF O-037): an estimate, not a measurement
    # (typically within 3%, Tian et al. 2015, p. 1929).
    cal = 4.184
    lu = { float( r['T (K)'] ) : ( cal * float( r['Cp (cal/(K mol))'] ),
                                   cal * float( r['S (cal/(K mol))'] ) )
           for r in read_table( 'justice1969_table2.csv' ) }
    T, cp, S = compare.janaf( 'O-037', tmin = 100, tmax = 298.15 )
    q = { t : ( c, s ) for t, c, s in zip( T, cp, S, strict = True ) }
    return ( { t : lu[t][0] + q[t][0] for t in lu },
             lu[298.15][1] + q[298.15][1] )

def plot_cp( plt ):
    # Cv of the two sets of VDOS curves per mol of Lu2SiO5, at low
    # temperatures (no measurements found) and against the Cp of Cong et
    # al. 2009 (fit and values of the text, 293 to 673K).
    c = cong()
    T1 = np.geomspace( 2, 300, 120 )
    Tm = np.linspace( *c['fit_range_K'], 81 )
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.6, 3.2 ),
                             layout = 'constrained' )
    out = {}
    sts = compare.styles( [ OLD, NEW ] )
    for ( lbl, f ), st in zip( dyn(), sts, strict = True ):
        cv1 = 8 * compare.cv_file( f, T1 )
        axs[0].plot( T1, cv1, label = lbl, **st )
        cvm = 8 * compare.cv_file( f, Tm )
        axs[1].plot( Tm, cvm, **st )
        axs[2].plot( Tm, cvm / cong_cp( Tm ) - 1, **st )
        pts = [ 10, 20, 50, 100, 200, 298.15 ]
        out[lbl] = dict( zip( pts, 8 * compare.cv_file( f, pts ),
                              strict = True ) )
        print( f'{lbl}: Cv [J/(K mol Lu2SiO5)] at ' + ', '.join(
            f'{t}K {v:.2f}' for t, v in out[lbl].items() ) )
        print( f'{lbl}: Cv/Cp(Cong fit)-1 at ' + ', '.join(
            f'{t}K {8 * v / cong_cp( t ) - 1:+.3f}' for t, v in zip(
                ( 293.15, 373.15, 473.15, 573.15, 673.15 ), compare.cv_file(
                    f, [ 293.15, 373.15, 473.15, 573.15, 673.15 ] ),
                strict = True ) ) )
        print( f'{lbl}: Cv/Cp(Cong, text values)-1 at ' + ', '.join(
            f'{t}K {8 * v / cp - 1:+.3f}' for t, v, cp in zip(
                c['points_K'], compare.cv_file( f, c['points_K'] ),
                c['points_cp_J_per_K_mol'], strict = True ) ) )
        Tc = np.array( [ 293.15, 373.15, 473.15, 573.15, 673.15 ] )
        d = cp_minus_cv( Tc )[0]
        print( f'{lbl}: (Cv + Cp-Cv)/Cp(Cong fit)-1 at ' + ', '.join(
            f'{t:g}K {( 8 * v + x ) / cong_cp( t ) - 1:+.3f}' for t, v, x
            in zip( Tc, compare.cv_file( f, Tc ), d, strict = True ) ) )
    d, beta, K = cp_minus_cv( [ 293.15, 473.15, 673.15 ] )
    print( f'Cp - Cv (K_T {K / 1e9:.1f} GPa) at 293, 473, 673K: '
           + ', '.join( f'{x:.2f}' for x in d ) + ' J/(K mol), beta '
           + ', '.join( f'{1e6 * x:.2f}' for x in beta ) + 'e-6/K' )
    a, b = out[OLD], out[NEW]
    print( 'Cv of NCrystal 4.4.6 / proposed - 1: ' + ', '.join(
        f'{t}K {a[t] / b[t] - 1:+.3f}' for t in a ) )
    nk, nks = neumann_kopp()
    d298 = cp_minus_cv( [ 298.15 ] )[0][0]
    print( 'Neumann-Kopp (Lu2O3 of Justice et al. 1969 + quartz of NIST-JANAF)'
           ': Cp ' + ', '.join( f'{t:g}K {v:.2f}' for t, v in nk.items() )
           + f', S(298.15K) {nks:.2f} J/(K mol); Cong fit at 298.15K'
           f' {float( cong_cp( 298.15 ) ):.2f}'
           f' ({cong_cp( 298.15 ) / nk[298.15] - 1:+.3f}), Cp - Cv at'
           f' 298.15K {d298:.2f}' )
    for lbl, f in dyn():
        cv = 8 * compare.cv_file( f, list( nk ) )
        s = 8 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: against Neumann-Kopp, Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {v / c - 1:+.3f}' for ( t, c ), v in zip(
                nk.items(), cv, strict = True ) )
            + ', (Cv + Cp-Cv)/Cp-1 at 298.15K'
            f' {( cv[-1] + d298 ) / nk[298.15] - 1:+.3f} (Cv + Cp-Cv'
            f' {cv[-1] + d298:.2f}), S(298.15K) {s:.2f}'
            f' ({s / nks - 1:+.3f}); Cong fit / (Cv + Cp-Cv) - 1'
            f' {cong_cp( 298.15 ) / ( cv[-1] + d298 ) - 1:+.3f}' )
    axs[1].plot( Tm, cong_cp( Tm ), 'k-', lw = 1, label = compare.measured(
        'Cong 2009 (DSC, fit Eq. 16)' ) )
    axs[1].plot( c['points_K'], c['points_cp_J_per_K_mol'], 'ko', ms = 3,
                 label = compare.measured( 'Cong 2009 (values of the text)' ) )
    axs[2].plot( c['points_K'], [ 0 ] * 3, 'k-', lw = 0.5 )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_title( 'Cv of the curves', loc = 'left', fontsize = 8 )
    axs[1].set_title( 'Against Cp of Cong 2009', loc = 'left', fontsize = 8 )
    axs[2].set_title( 'Cv / Cp(fit) - 1', loc = 'left', fontsize = 8 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol Lu2SiO5)]' )
    axs[0].legend( frameon = False, fontsize = 5.5, loc = 'upper left' )
    axs[1].legend( frameon = False, fontsize = 5.5, loc = 'upper left' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].set_xlim( 2, 300 )
    plots.save( fig, 'heatcapacity.svg' )
    return out

def plot_xs( plt ):
    # Total cross sections of the two files, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( dyn(), ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    for t in ( '293.15K', '77K' ):
        a, b = ( NC.load( f'{f};temp={t};bragg=0' ).scatter.xsect( wl = wl )
                 for _, f in dyn() )
        print( f'Inelastic + incoherent scattering at {t}: NCrystal 4.4.6 / '
               f'proposed - 1, rms {np.sqrt( np.mean( ( a / b - 1 )**2 ) ):.2%}'
               f', max {np.abs( a / b - 1 ).max():.2%} (0.3-8Aa)' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'xs.svg' )

def plot_absorption( plt ):
    # Measured total cross sections of Lu (EXFOR) against the 1/v absorption
    # of NCrystal plus the free scattering cross section of Lu, per Lu atom.
    ad = NC.atomDB( 'Lu' )
    E = np.geomspace( 1e-4, 2.0, 400 )
    sa = ad.captureXS() * np.sqrt( 0.0253 / E )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    ax.plot( E, sa + ad.freeScatteringXS(), 'k-', lw = 1, label = (
        'NCrystal: 1/v absorption + free scattering' ) )
    ax.plot( E, sa, 'k:', lw = 1, label = 'NCrystal: 1/v absorption' )
    out = {}
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        e, xs, _ = compare.exfor( s )
        sel = e <= E[-1]
        ax.plot( e[sel], xs[sel], 'o', ms = 2, color = f'C{i}',
                 label = f'{lbl} (EXFOR {s})' )
        o = np.argsort( e )
        for e0 in ( 0.0005, 0.001, 0.003, 0.0253, 0.05, 0.144 ):
            if not e[o][0] <= e0 <= e[o][-1]:
                continue
            m = np.interp( np.log( e0 ), np.log( e[o] ), xs[o] )
            nc = ad.captureXS() * np.sqrt( 0.0253 / e0 ) \
                + ad.freeScatteringXS()
            out[( s, e0 )] = ( m, nc - ad.freeScatteringXS() )
            print( f'EXFOR {s} at {e0}eV: {m:.1f} barn, NCrystal 1/v '
                   f'absorption + free scattering {nc:.1f} barn '
                   f'({m / nc - 1:+.0%}), measured / 1/v absorption - 1 '
                   f'{m / ( nc - ad.freeScatteringXS() ) - 1:+.1%}' )
    print( f'NCrystal Lu: absorption {ad.captureXS():.2f} barn at 2200 m/s,'
           f' free scattering {ad.freeScatteringXS():.2f} barn' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/Lu]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 6.5 )
    plots.save( fig, 'absorption.svg' )
    return out

def pct( x ):
    return f'{100 * abs( x ):.0f}%'

def spct( x ):
    return f'{100 * x:+.0f}%'

def write_numbers( vol_diff, bragg_xray, msd, absorption ):
    # Numbers of the header of the proposed file (scripts/produce.py).
    num = { 'vol_diff' : vol_diff, 'bragg_xray' : bragg_xray,
            'msd_neutron' : { e : msd[e]['files'][NEW]
                              / msd[e]['neutron'][0] - 1 for e in elements },
            'xray_neutron' : { e : msd[e]['xray'][0] / msd[e]['neutron'][0]
                               - 1 for e in elements } }
    td = tian_debye()
    E, c = debye_level( matutils.subdir( 'output' ) / fn )
    num['debye_ratio'] = float( c[np.argmin( abs( E - 1e-3 ) )] / td['level'] )
    num['debye_vm'] = td['v_m']
    cold = [ 1 - m / nc for ( s, e0 ), ( m, nc ) in absorption.items()
             if s == '21498012' ]
    num['cold'] = [ float( f'{min( cold ):.3f}' ),
                    float( f'{max( cold ):.3f}' ) ]
    num = json.loads( json.dumps( num ), parse_float = lambda x: float(
        f'{float( x ):.4f}' ) )
    f = matutils.subdir( 'output' ) / 'numbers.json'
    old = f.read_text() if f.exists() else ''
    new = json.dumps( num, indent = 1 ) + '\n'
    f.write_text( new )
    if new != old:
        print( 'output/numbers.json changed: rerun produce.py' )

# Files for ncrystal-datalib (the validation page of the proposed file).

GUSTAFSSON = { 'authors' : [ 'T.Gustafsson', 'M.Klintenberg', 'S.E.Derenzo',
                             'M.J.Weber', 'J.O.Thomas' ],
               'title' : 'Lu2SiO5 by single-crystal X-ray and neutron '
               'diffraction', 'publication' : 'Acta Crystallographica '
               'Section C 57 (2001) 668-669', 'year' : 2001,
               'doi' : '10.1107/S0108270101005352' }
CONG = { 'authors' : [ 'H.Cong', 'H.Zhang', 'J.Wang', 'W.Yu', 'J.Fan',
                       'X.Cheng', 'S.Sun', 'J.Zhang', 'Q.Lu', 'C.Jiang',
                       'R.I.Boughton' ],
         'title' : 'Structural and thermal properties of the monoclinic '
         'Lu2SiO5 single crystal: evaluation as a new laser matrix',
         'publication' : 'Journal of Applied Crystallography 42 (2009) '
         '284-294', 'year' : 2009, 'doi' : '10.1107/S0021889809004269' }
NEUTRON = ( 'single crystal neutron diffraction at 293 K (Studsvik R2 '
            'reactor, 1.207 Aa, anisotropic extinction correction, R(F) = '
            '0.035), as deposited in COD 2012009' )
XRAY = ( 'single crystal X-ray diffraction at 293 K (Mo Ka, numerical '
         'absorption correction, R = 0.030), as deposited in COD 2300211' )

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def lu_uij():
    # uij of the two Lu sites at 293.15K: of the neutron refinement (at the
    # positions of the proposed file, which are those of the CIF) and as
    # NCrystal makes them from the proposed file (by position).
    f = matutils.subdir( 'output' ) / fn
    info = NC.createInfo( f'{f};temp=293.15K' )
    s = cif_sites()
    out = {}
    for lbl in ( 'Lu1', 'Lu2' ):
        pos = tuple( round( x % 1, 5 ) for x in s[lbl][1] )
        nc = phonondb_uij()[lbl]
        msd = next( a.msd for a in info.atominfos
                    if a.atomData.displayLabel() == 'Lu' )
        nc = np.array( nc ) * msd / review.ueq( _cellt(), nc )
        out[lbl] = ( pos, s[lbl][2], nc )
    return out

def export_literature():
    esd = { 'Lu1' : ( .0005, .0004, .0005 ), 'Lu2' : ( .0005, .0004, .0005 ) }
    for lbl, ( pos, un, _ ) in lu_uij().items():
        compare.export_literature(
            f'gustafsson2001_lu2sio5_{lbl.lower()}_uij', GUSTAFSSON,
            f'Anisotropic displacements (U11, U22, U33) of site {lbl} of '
            f'Lu2SiO5 from {NEUTRON}.', 'uij', [
                { 'site' : 'Lu', 'position' : list( pos ),
                  'component' : c, 'temperatures_K' : [ 293 ],
                  'uij_AA2' : [ u ], 'uij_err_AA2' : [ e ] }
                for c, u, e in zip( ( 'U11', 'U22', 'U33' ), un[:3],
                                    esd[lbl], strict = True ) ] )
    for ident, r, how, tab, lbls in (
            ( 'gustafsson2001_lu2sio5', GUSTAFSSON, NEUTRON, neutron_ueq,
              'Lu1, Lu2, Si, O1 to O5' ),
            ( 'cong2009_lu2sio5', CONG, XRAY, xray_ueq,
              'Lu1, Lu2, Si1, O1, O3, O5, O6, O7' ) ):
        for e, ( m, d ) in mean_ueq( tab ).items():
            v = [ x for k, ( x, _ ) in tab.items() if element_of( k ) == e ]
            compare.export_literature(
                f'{ident}_{e.lower()}', r,
                f'Equivalent isotropic displacement Ueq of {e} in Lu2SiO5 '
                f'from {how}: the mean of the values of its sites (of '
                f'the sites {lbls}, all of multiplicity 8: '
                + ', '.join( f'{x:g}' for x in v ) + ' Aa^2), with the mean '
                'of their standard uncertainties.', 'msd', [
                    { 'temperatures_K' : [ 293 ],
                      'msd_AA2' : [ float( f'{m:.5f}' ) ],
                      'msd_err_AA2' : [ float( f'{d:.2g}' ) ] } ] )
    c = cong()
    T = np.arange( 293.15, 673.2, 20.0 )
    compare.export_literature(
        'cong2009_lu2sio5_cp', CONG,
        'Heat capacity of a Lu2SiO5 single crystal (100.96 mg) measured by '
        'differential scanning calorimetry (Netzsch DSC 204 F1, 5 K/min, N2)'
        ' from 293.15 to 673.15 K, as the fit of Eq. 16 of the publication, '
        'Cp = 160.39 + 4.938e-2 T - 3.3145e6 / T^2 J/(K mol), evaluated '
        'every 20 K (the text gives 137.46 J/(K mol) at 293.15 K, 139.54 at '
        '303.15 K and 184.87 at 673.15 K, within 0.9% of the fit).',
        'heat_capacity', [ { 'temperatures_K' : [ float( f'{x:.2f}' )
                                                  for x in T ],
                             'cp_J_per_K_mol' : [ float( f'{x:.2f}' )
                                                  for x in cong_cp( T ) ] } ] )
    return c

def validation( msd, uij, bragg_uij ):
    m = { e : ( msd[e]['files'][NEW], *msd[e]['neutron'], msd[e]['xray'][0] )
          for e in elements }
    rel = { e : m[e][0] / m[e][1] - 1 for e in elements }
    xr = { e : m[e][3] / m[e][1] - 1 for e in elements }
    T = ( 293.15, 373.15, 673.15 )
    cvt = 8 * compare.cv_file( matutils.subdir( 'output' ) / fn, T )
    dc = cvt / cong_cp( T ) - 1
    dcv = cp_minus_cv( [ 293.15, 673.15 ] )[0]
    r = { lbl : uij[lbl][2][:3] / np.array( uij[lbl][1][:3] ) - 1
          for lbl in uij }
    msd_comment = (
        'Ueq of single crystal refinements at 293 K, the mean over the '
        'sites of each element: neutron diffraction (Gustafsson et al. 2001)'
        ' and X-ray diffraction (Cong et al. 2009, on request). The mean '
        'squared displacements of Lu2SiO5_sg15.ncmat differ from the neutron'
        f' values by {spct( rel["Lu"] )} for Lu ({m["Lu"][0]:.5f} against '
        f'{m["Lu"][1]:.5f} +- {m["Lu"][2]:.4f} Aa^2), '
        f'{spct( rel["Si"] )} for Si and {spct( rel["O"] )} for O, each '
        'within the uncertainty of the refinement. The X-ray values are '
        f'{pct( xr["Lu"] )} (Lu), {pct( xr["Si"] )} (Si) and '
        f'{pct( xr["O"] )} (O) above the neutron values.' )
    comp = lambda i: ' and '.join( # noqa: E731
        spct( r[lbl][i] ) for lbl in ( 'Lu1', 'Lu2' ) )
    uij_comment = (
        'Anisotropic displacements of the two Lu sites from single crystal '
        'neutron diffraction at 293 K (Gustafsson et al. 2001). The curves '
        'have the shapes of the PBEsol phonons of phonondb (mp-16969), '
        'scaled to the mean squared displacement of the phonon spectrum of '
        'Lu. At 293 K they differ from the measured values of sites Lu1 and '
        f'Lu2 by {comp( 0 )} (U11), {comp( 1 )} (U22) and {comp( 2 )} '
        '(U33). The stated uncertainties of the refinement (0.0004 to 0.0005'
        ' Aa^2) are likely too small, as its goodness of fit is 2.91. The '
        'Bragg cross sections with the measured uij instead differ by '
        f'{bragg_uij:.2%} on average (0.5 to 7 Aa).' )
    nk, _ = neumann_kopp()
    d298 = cp_minus_cv( [ 298.15 ] )[0][0]
    c298 = 8 * compare.cv_file( matutils.subdir( 'output' ) / fn,
                                [ 298.15 ] )[0] + d298
    cp_comment = (
        'Differential scanning calorimetry of a single crystal (Cong et al. '
        '2009), as the fit of the publication. The harmonic Cv of '
        f'Lu2SiO5_sg15.ncmat is {pct( dc[0] )} above it at 293 K and '
        f'{pct( dc[1] )} at 373 K, and {pct( dc[2] )} below at 673 K. Cp -'
        ' Cv, from the expansion of the same crystal and the bulk modulus of'
        f' a measured Young modulus, is {100 * dcv[0] / cong_cp( 293.15 ):.1f}%'
        f' of Cp at 293 K and {100 * dcv[1] / cong_cp( 673.15 ):.1f}% at'
        ' 673 K. A harmonic Cv can not exceed the true Cp, so the phonon'
        ' spectrum or the calorimetry is wrong near room temperature. The'
        ' Neumann-Kopp sum of the measured heat capacities of Lu2O3 (Justice'
        ' et al. 1969) and quartz (NIST-JANAF), an estimate typically within'
        f' 3%, is {nk[298.15]:.1f} J/(K mol) at 298.15 K, while the fit gives'
        f' {float( cong_cp( 298.15 ) ):.1f}'
        f' ({100 * ( cong_cp( 298.15 ) / nk[298.15] - 1 ):+.1f}%) and Cv plus'
        f' Cp - Cv of Lu2SiO5_sg15.ncmat {c298:.1f}'
        f' ({100 * ( c298 / nk[298.15] - 1 ):+.1f}%). The calorimetry is thus'
        ' probably'
        ' a few percent low near room temperature (by'
        f' {100 * ( 1 - cong_cp( 298.15 ) / nk[298.15] ):.1f}% against the'
        ' Neumann-Kopp sum, by'
        f' {100 * ( 1 - cong_cp( 298.15 ) / c298 ):.1f}% against'
        ' Lu2SiO5_sg15.ncmat, whose curves may be 1 to 2% high, as phonopy'
        ' curves of phonondb are for isostructural Y2SiO5 at 250 K). No heat'
        ' capacity of Lu2SiO5 below room temperature was found.' )
    return f"""\
[[plot]]
kind = "msd"
title = "mean squared displacements"
cfg = [""]
comment = {q( msd_comment )}
xmin = 10
xmax = 1500

[[plot.data]]
literature = "gustafsson2001_lu2sio5_lu"
element = "Lu"
note = "neutron"

[[plot.data]]
literature = "gustafsson2001_lu2sio5_si"
element = "Si"
note = "neutron"

[[plot.data]]
literature = "gustafsson2001_lu2sio5_o"
element = "O"
note = "neutron"

[[plot.data]]
literature = "cong2009_lu2sio5_lu"
element = "Lu"
note = "X-ray"
extra = true

[[plot.data]]
literature = "cong2009_lu2sio5_si"
element = "Si"
note = "X-ray"
extra = true

[[plot.data]]
literature = "cong2009_lu2sio5_o"
element = "O"
note = "X-ray"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of Lu"
cfg = [""]
comment = {q( uij_comment )}
xmin = 10
xmax = 1500
max_shown = 12
max_shown_reason = "A curve and a measured value for each of the three \
diagonal components of the uij of the two Lu sites."

[[plot.data]]
literature = "gustafsson2001_lu2sio5_lu1_uij"
note = "site Lu1"

[[plot.data]]
literature = "gustafsson2001_lu2sio5_lu2_uij"
note = "site Lu2"

[[plot]]
kind = "heat_capacity"
title = "heat capacity from 293 to 673 K"
cfg = [""]
comment = {q( cp_comment )}
xmin = 280
xmax = 700

[[plot.data]]
literature = "cong2009_lu2sio5_cp"
divide_by = 8
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Lu2SiO5 was found."
"""

def write_summary( msd ):
    import textwrap
    m = { e : msd[e]['files'][NEW] / msd[e]['neutron'][0] - 1
          for e in elements }
    xr = [ msd[e]['xray'][0] / msd[e]['neutron'][0] - 1 for e in elements ]
    cvdsc = 8 * compare.cv_file( matutils.subdir( 'output' ) / fn,
                                 [ 293.15 ] )[0] / cong_cp( 293.15 ) - 1
    nkdsc = 1 - cong_cp( 298.15 ) / neumann_kopp()[0][298.15]
    paras = (
        'Lutetium oxyorthosilicate (LSO), the monoclinic form grown as '
        'scintillator crystals, stable up to its melting point at 2323K. The '
        'structure is the single crystal neutron refinement of Gustafsson et '
        'al. (2001) at 293K. The VDOS curves and the shapes of the '
        'anisotropic displacements come from the PBEsol phonons of phonondb '
        '(mp-16969), calculated with phonopy.',
        f'At 293K the mean squared displacements are within {pct( m["Lu"] )}'
        f' (Lu), {pct( m["Si"] )} (Si) and {pct( m["O"] )} (O) of the Ueq '
        'of the neutron refinement, while the X-ray refinement of Cong et '
        f'al. (2009) gives {pct( min( xr ) )} to {pct( max( xr ) )} larger '
        'values. At 293K the harmonic heat capacity is'
        f' {100 * cvdsc:.0f}% above the only measured one (calorimetry of'
        f' Cong et al.), which is also {100 * nkdsc:.0f}% below the sum of'
        ' the measured heat capacities of Lu2O3 and quartz.'
        ' No heat capacity below room temperature was found. The 1/v '
        'absorption misses the resonance of Lu-176 at 0.14eV, where the '
        'measured total cross section of Lu is 320 to 356 barn.' )
    text = '\n\n'.join( textwrap.fill( p, 76 ) for p in paras ) + '\n'
    f = matutils.subdir( 'results' ) / 'summary.md'
    f.write_text( text )
    print( f'Wrote {f} ({len( " ".join( text.split() ) )} characters)' )

def datalib( msd, bragg_uij ):
    write_summary( msd )
    uij = lu_uij()
    for lbl, ( pos, un, nc ) in uij.items():
        print( f'{lbl} at {pos}: uij neutron {un[:3]}, proposed file '
               f'{[ round( x, 5 ) for x in nc[:3] ]}' )
    export_literature()
    compare.export_validation( fn, validation( msd, uij, bragg_uij ) )

def main():
    plt = plots.plt()
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           'frequencies, msd at 293K ' + ', '.join(
               f'{e} {v["msd"]:.5f}' for e, v in d['elements'].items() )
           + f', on mesh {d["msd_dense"]["mesh"]}: ' + ', '.join(
               f'{e} {v:.5f}' for e, v in d['msd_dense']['msd'].items() ) )
    print( 'phonondb 2018 vs NIMS:', phonondb()['phonondb_2018'] )
    review.summary( [ ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
                      ( 'proposed', matutils.subdir( 'output' ) / fn ) ],
                    elements )
    structs = structures()
    print_distances( structs )
    bd = plot_structures( plt, structs )
    check_uij()
    uij_table()
    plot_vdos( plt )
    plot_lowenergy( plt )
    msd = plot_msd( plt )
    plot_cp( plt )
    plot_xs( plt )
    ab = plot_absorption( plt )
    v = { lbl : m.info.structure_info['volume'] for lbl, m, _ in structs }
    vol_diff = v['COD 2300211 (Cong et al. 2009, X-ray)'] / v[
        'COD 2012009 (Gustafsson et al. 2001, neutron)'] - 1
    write_numbers( vol_diff, bd['COD 2300211 (Cong et al. 2009, X-ray)'],
                   msd, ab )
    datalib( msd, bd['proposed file (uij of phonondb)'] )

if __name__ == '__main__':
    main()
