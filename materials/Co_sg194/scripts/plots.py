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


# Plots and numbers for the README: Bragg cross sections of the structures
# compared and with the uij shape of a potential, the magnetic Bragg
# scattering NCrystal leaves out, VDOS curves, msd, heat capacity and
# entropy against NIST-JANAF (less the electronic part), the low
# temperature Debye temperatures, sound velocities and elastic Debye
# temperatures against the elastic constants of McSkimin 1955, the fcc
# phonons of the potentials against the Born-von Karman model, the hcp
# branches, and total cross sections against EXFOR. Also the files for
# ncrystal-datalib.

import csv
import json

import NCrystal as NC
import numpy as np
from phonons import DIRECTIONS, _directions, debye_elastic
from produce import cell, fn

from ncdataprep import compare, matutils, plots, review

R = 8.314462618
GAMMA = 4.73e-3  # J/(K^2 mol), Kittel (see README.md)
THETA0 = 445  # K, calorimetric Debye temperature at 0K, Kittel
MOMENT = 1.7  # Bohr magnetons per atom
P_PER_MU = 2.695  # fm per Bohr magneton (forward magnetic amplitude)
# Magnetic form factor <j0> of Co (Brown, International Tables for
# Crystallography C, table 4.4.5.1): A a B b C c D
J0 = ( 0.4139, 16.1616, 0.6013, 4.7805, -0.1518, 0.0210, 0.1345 )
NAMES = { 'mace-mp-0' : 'MACE-MP-0', 'mace-mpa-0' : 'MACE-MPA-0',
          'mace-omat-0' : 'MACE-OMAT-0', 'chgnet' : 'CHGNet 0.3.0',
          'sevennet-0' : 'SevenNet-0',
          'sevennet-ompa' : 'SevenNet-MF-ompa (MPtrj and sAlex head)',
          'sevennet-omat' : 'SevenNet-MF-ompa (OMat24 head)',
          'mattersim-5m' : 'MatterSim v1 5M' }
PROP = compare.proposed( 'Born-von Karman model of fcc Co0.92Fe0.08 '
                         '(Svensson et al. 1979)' )
ALT1 = compare.candidate( 'MACE-OMAT-0, relaxed cell' )
ALT2 = compare.candidate( 'SevenNet-MF-ompa (OMat24 head), relaxed cell' )
ALT3 = compare.candidate( 'MACE-OMAT-0, measured cell' )
exfor_sets = ( ( '30468005', 'Salama et al. 1973 (powder)' ),
               ( '11745003', 'Bernstein et al. 1952' ),
               ( '11751031', 'Wu et al. 1947' ),
               ( '20823004', 'Dilg et al. 1973' ),
               ( '20823006', 'Dilg et al. 1973' ),
               ( '20607004', 'Koester et al. 1973' ),
               ( '22451022', 'Knopf and Waschkowski 1997' ) )

def files():
    out = matutils.subdir( 'output' )
    return ( ( PROP, matutils.subdir( 'results' ) / fn ),
             ( ALT1, out / fn.replace( '.ncmat', '_mace-omat-0.ncmat' ) ),
             ( ALT2, out / fn.replace( '.ncmat', '_sevennet-omat.ncmat' ) ),
             ( ALT3, out / fn.replace( '.ncmat',
                                       '_mace-omat-0_measuredcell.ncmat' ) ) )

def phonon_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def elastic():
    # McSkimin 1955: constants (Pa), relative uncertainties, density.
    src = matutils.subdir( 'input' ) / 'mcskimin1955_elastic.csv'
    with src.open() as f:
        rows = list( csv.DictReader( line for line in f
                                     if not line.startswith( '#' ) ) )
    C, err = {}, {}
    for r in rows:
        C[r['c']] = float( r['value'] ) * 1e11
        err[r['c']] = float( r['uncertainty_percent'] ) / 100
    return C, err, 8836.0

def christoffel( C, rho, n ):
    # Acoustic velocities (m/s) of a hexagonal crystal along unit vectors n
    # (cartesian, z along c), sorted.
    M = np.zeros( ( 6, 6 ) )
    M[0, 0] = M[1, 1] = C['C11']
    M[2, 2] = C['C33']
    M[0, 1] = M[1, 0] = C['C12']
    M[0, 2] = M[2, 0] = M[1, 2] = M[2, 1] = C['C13']
    M[3, 3] = M[4, 4] = C['C44']
    M[5, 5] = ( C['C11'] - C['C12'] ) / 2
    v = { ( 0, 0 ) : 0, ( 1, 1 ) : 1, ( 2, 2 ) : 2, ( 1, 2 ) : 3, ( 2, 1 ) : 3,
          ( 0, 2 ) : 4, ( 2, 0 ) : 4, ( 0, 1 ) : 5, ( 1, 0 ) : 5 }
    T = np.zeros( ( 3, 3, 3, 3 ) )
    for i in range( 3 ):
        for j in range( 3 ):
            for k in range( 3 ):
                for m in range( 3 ):
                    T[i, j, k, m] = M[v[i, j], v[k, m]]
    G = np.einsum( 'ijkl,nj,nl->nik', T, n, n ) / rho
    return np.sqrt( np.linalg.eigvalsh( G ) )

def measured_velocities():
    # Sound velocities (m/s) with uncertainties along [100] (Gamma-M) and
    # [001] (Gamma-A), and the elastic Debye temperature.
    C, err, rho = elastic()
    c66 = ( C['C11'] - C['C12'] ) / 2
    e66 = np.hypot( err['C11'] * C['C11'], err['C12'] * C['C12'] ) / 2 / c66
    def v( c, e ):
        return round( float( np.sqrt( c / rho ) ) ), round( float(
            np.sqrt( c / rho ) * e / 2 ) )
    out = { 'Gamma-M' : { 'TA1' : v( c66, e66 ),
                          'TA2' : v( C['C44'], err['C44'] ),
                          'LA' : v( C['C11'], err['C11'] ) },
            'Gamma-A' : { 'TA' : v( C['C44'], err['C44'] ),
                          'LA' : v( C['C33'], err['C33'] ) } }
    vol = np.sqrt( 3 ) / 2 * cell['a']**2 * cell['c'] / 2
    th = debye_elastic( christoffel( C, rho, _directions( 4000 ) ), vol )
    return out, th

def velocities():
    # Sound velocities and elastic Debye temperatures of the candidates
    # against the measured ones.
    meas, th = measured_velocities()
    print( f'McSkimin 1955: {meas}, elastic Debye temperature {th:.1f}K' )
    d = phonon_results()
    print( 'Born-von Karman model (fcc): elastic Debye temperature '
           f'{d["svensson1979"]["theta_elastic"]}K '
           f'({d["svensson1979"]["theta_elastic"] / th - 1:+.1%})' )
    for m, s in d['models'].items():
        for tag in ( 'measured', 'relaxed' ):
            x = s[tag]
            txt = []
            for dr, mv in meas.items():
                calc = sorted( b['velocity_m_per_s']
                               for b in x['sound_velocities'][dr] )
                ref = sorted( v for v, _ in mv.values() )
                if dr == 'Gamma-A':
                    ref = [ ref[0], ref[0], ref[1] ]
                txt.append( f'{dr} ' + ' '.join(
                    f'{c:.0f} ({c / r - 1:+.1%})'
                    for c, r in zip( calc, ref, strict = True ) ) )
            print( f'{NAMES[m]}, {tag} cell: velocities ' + ', '.join( txt )
                   + f'; elastic Debye temperature {x["theta_elastic"]:.0f}K'
                   f' ({x["theta_elastic"] / th - 1:+.1%})' )
    return meas, th

def phonon_table():
    # Per potential and cell: volume, fcc phonons against the
    # Born-von Karman model, msd, anisotropy and Gamma modes of hcp.
    d = phonon_results()
    for m, s in d['models'].items():
        for tag in ( 'measured', 'relaxed' ):
            x = s[tag]
            f = x['fcc_vs_svensson1979']
            print( f'{NAMES[m]}, {tag} cell: fcc phonons against the model '
                   f'{f["mean"]:+.1%} (T {f["mean_transverse"]:+.1%}, L '
                   f'{f["mean_longitudinal"]:+.1%}, mean abs '
                   f'{f["mean_abs"]:.1%}); hcp msd '
                   f'{x["elements"]["Co"]["msd"]:.5f}, U_plane '
                   f'{x["U_plane"]:.5f}, U_c {x["U_c"]:.5f}, anisotropy '
                   f'{x["anisotropy"]:.3f}, Gamma modes '
                   + ' '.join( f'{v:.2f}' for v in x['gamma_optical_THz'] )
                   + f' THz, imaginary modes {x["n_imaginary"]}' )
        print( f'{NAMES[m]}: relaxed volume {s["volume_per_atom_relaxed"]:.3f}'
               f' Aa^3/atom, cell {s["cell_relaxed"]}, hcp-fcc '
               f'{s["hcp_minus_fcc_meV"]:+.1f} meV/atom, moments '
               f'{s.get( "magmoms" )}' )
    print( 'Born-von Karman model:', d['svensson1979'], d['bvk_check'] )

def thermo_potentials():
    # Cv and entropy of the phonopy curves of all potentials (hcp, and fcc
    # minus hcp) against NIST-JANAF less gamma T.
    T, cp, _ = compare.janaf( 'Co-002', tmin = 100, tmax = 300 )
    ref = dict( zip( T, cp - GAMMA * T, strict = True ) )
    for m, s in phonon_results()['models'].items():
        for tag in ( 'measured', 'relaxed' ):
            h = s[tag]['thermal']
            f = s[tag]['fcc_vs_svensson1979']['thermal']
            print( f'{NAMES[m]}, {tag} cell, phonopy: Cv/(Cp - gamma T) - 1 '
                   + ', '.join( f'{t:g}K {c / ref[t] - 1:+.3f}' for t, c in
                                zip( h['temperatures_K'], h['cv'],
                                     strict = True ) )
                   + f'; S(298.15K) {h["entropy"][-1]:.2f} J/(K mol); fcc '
                   f'minus hcp: S(298.15K) '
                   f'{f["entropy"][-1] - h["entropy"][-1]:+.2f}, Cv(100K) '
                   f'{f["cv"][0] / h["cv"][0] - 1:+.3f}' )

def structures():
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K;'
                   'comp=bragg' )
    def cif( n ):
        return plots.bragg_from_cif( inp / n, new.info )
    return [ ( 'Co_sg194.ncmat, COD 9010967 (a=2.5074, c=4.0699)', new,
               '-' ),
             ( 'COD 9008492 (Wyckoff 1963, a=2.5071, c=4.0686)',
               cif( 'cod_9008492.cif' ), ':' ),
             ( 'COD 9012950 (Owen and Madoc Jones 1954, a=2.5054, '
               'c=4.0893)', cif( 'cod_9012950.cif' ), ':' ),
             ( 'COD 9011615 (Marick 1936, a=2.519, c=4.091)',
               cif( 'cod_9011615.cif' ), ':' ),
             ( 'mp-54 (DFT, a=2.472, c=4.021)', cif( 'mp-54.cif' ), '--' ),
             ( 'with the uij shape of MACE-OMAT-0', NC.load(
                 f'{matutils.subdir( "output" ) / "Co_sg194_uij.ncmat"};'
                 'temp=293.15K;comp=bragg' ), '-.' ) ]

def plot_structures():
    s = structures()
    review.print_distances( s[:5], [ ( 'Co', 'Co', 12 ) ] )
    review.plot_structures( s, 0, 'Co', wl = np.linspace( 0.5, 6.0, 2201 ) )

def j0( Q ):
    s2 = ( Q / ( 4 * np.pi ) )**2
    A, a, B, b, C, c, D = J0
    return A * np.exp( -a * s2 ) + B * np.exp( -b * s2 ) + C * np.exp(
        -c * s2 ) + D

def magnetic():
    # Magnetic Bragg intensity for unpolarised neutrons relative to the
    # nuclear one, per reflection: (p f(Q))^2 (1 - (c.Q)^2) / b^2 with the
    # moments along c, and the magnetic Bragg cross section against the
    # total of the file.
    f = str( matutils.subdir( 'results' ) / fn )
    info = NC.createInfo( f'{f};temp=293.15K' )
    b = info.atominfos[0].atomData.coherentScatLen() * 10
    p0 = P_PER_MU * MOMENT
    si = info.structure_info
    a, c, V = si['a'], si['c'], si['volume']
    rows = []
    for e in info.hklObjects():
        H, K, L = ( np.asarray( x, float ) for x in ( e.h, e.k, e.l ) )
        gp = 4 / 3 * ( H * H + H * K + K * K ) / a**2
        sin2 = float( ( gp / ( gp + ( L / c )**2 ) ).mean() )
        r = sin2 * ( p0 * j0( 2 * np.pi / e.d ) )**2 / b**2
        rows.append( ( e.hkl_label, e.d, e.mult, e.f2, r ) )
    print( f'Magnetic Bragg scattering (moment {MOMENT} muB along c, p = '
           f'{p0:.2f} fm, b = {b:.2f} fm), magnetic/nuclear: ' + ', '.join(
               f'({"".join( str( x ) for x in h )}) {r:.2f}'
               for h, d, m, f2, r in rows[:9] ) )
    out = {}
    def bragg( wl, magnetic ):
        # powder Bragg cross section (barn/atom), 2 atoms per cell
        return sum( m * d * f2 * ( r if magnetic else 1.0 )
                    for _, d, m, f2, r in rows
                    if 2 * d > wl ) * wl**2 / ( 2 * V * 2 )
    m = NC.load( f'{f};temp=293.15K' )
    for wl in ( 1.0, 1.5, 2.0, 3.0, 4.0 ):
        mag = bragg( wl, True )
        tot = float( compare.total_xs( m, wl ) )
        out[wl] = ( mag, bragg( wl, False ), tot )
        print( f'  {wl}Aa: magnetic Bragg {mag:.3f} b, nuclear '
               f'{out[wl][1]:.3f} b, total of the file {tot:.2f} b '
               f'(+{mag / tot:.1%})' )
    return rows, out

def vdos_curves():
    return [ ( lbl, { 'Co' : compare.full_vdos( f, 'Co' ) } )
             for lbl, f in files() ]

def plot_msd():
    d = phonon_results()['models']
    calc = [ ( f'phonopy, {NAMES[m]} (relaxed cell)', 293.15,
               { 'Co' : d[m]['relaxed']['elements']['Co']['msd'] } )
             for m in ( 'mace-mpa-0', 'sevennet-ompa', 'mace-mp-0' ) ]
    review.plot_msd( files(), [ 'Co' ], [], calc, tmax = 700 )
    for lbl, f in files():
        print( f'{lbl}: msd at 293.15K {review.msd_at( f, 293.15 )["Co"]:.5f}'
               f', at 20K {review.msd_at( f, 20 )["Co"]:.5f} Aa^2' )

def thermo():
    T, cp, S = compare.janaf( 'Co-002', tmin = 100, tmax = 700 )
    dev = compare.plot_thermo( files(), T, cp - GAMMA * T, S - GAMMA * T,
                               'NIST-JANAF less gamma T', 700 )
    for lbl, ( dc, ds ) in dev.items():
        f = dict( files() )[lbl]
        s298 = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: Cv/(Cp - gamma T) - 1 and phonon energies from '
               'entropy at ' + ', '.join(
                   f'{t:g}K {c:+.3f} {100 * s:+.1f}%'
                   for t, c, s in zip( T, dc, ds, strict = True )
                   if t <= 300 ) + f'; S(298.15K) {s298:.2f} J/(K mol)' )
    i = list( T ).index( 298.15 )
    print( f'NIST-JANAF at 298.15K: Cp {cp[i]:.3f}, S {S[i]:.3f}, less '
           f'gamma T {cp[i] - GAMMA * 298.15:.3f} and '
           f'{S[i] - GAMMA * 298.15:.3f} J/(K mol)' )
    for lbl, f in files():
        th = [ ( 12 * np.pi**4 / 5 * R * t**3 / compare.cv_file(
            f, [ t ] )[0] )**( 1 / 3 ) for t in ( 5, 10, 20, 50 ) ]
        print( f'{lbl}: Debye temperatures of Cv at 5, 10, 20, 50K: '
               + ', '.join( f'{x:.0f}' for x in th )
               + f' K (calorimetric at 0K {THETA0}K: '
               f'{th[0] / THETA0 - 1:+.1%})' )

def plot_dispersion( plt, meas ):
    d = phonon_results()['models']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ), sharey = True,
                             layout = 'constrained' )
    cases = ( ( ALT1, 'mace-omat-0', 'relaxed' ),
              ( ALT2, 'sevennet-omat', 'relaxed' ),
              ( ALT3, 'mace-omat-0', 'measured' ) )
    rec = { 'Gamma-M' : 2 * np.pi / ( cell['a'] * np.sqrt( 3 ) / 2 ),
            'Gamma-K' : 4 * np.pi / ( 3 * cell['a'] ),
            'Gamma-A' : 2 * np.pi / cell['c'] }  # 1/Aa at xi = 1
    for ( lbl, m, tag ), st in zip( cases, compare.styles(
            [ c[0] for c in cases ] ), strict = True ):
        for ax, dr in zip( axs, DIRECTIONS, strict = True ):
            b = d[m][tag]['bands'][dr]
            for i, br in enumerate( b['branches'] ):
                ax.plot( b['xi'], br, label = lbl if (
                    i == 0 and dr == 'Gamma-M' ) else None, **st )
    for ax, dr in zip( axs, DIRECTIONS, strict = True ):
        if dr in meas:
            q = np.linspace( 0, 0.12, 2 )
            k = rec[dr] * 1e10
            for j, ( v, _ ) in enumerate( meas[dr].values() ):
                ax.plot( q, v * k * q / ( 2 * np.pi ) / 1e12, 'k', lw = 1.5,
                         label = compare.measured(
                             'sound velocities, McSkimin 1955' )
                         if ( j == 0 and dr == 'Gamma-M' ) else None )
        ax.set_title( dr, loc = 'left' )
        ax.set_xlabel( 'xi [r.l.u.]' )
        ax.set_xlim( 0, max( DIRECTIONS[dr] ) )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', frameon = False, fontsize = 6,
                ncols = 2 )
    plots.save( fig, 'dispersion.svg' )

def plot_xs_exfor( plt ):
    fs = files()[:2]
    def model( f, E ):
        return compare.total_xs( NC.load( f'{f};temp=293.15K' ), E )
    Em = np.geomspace( 1e-5, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( fs, compare.styles( [ x for x, _ in fs ] ),
                               strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        axs[0].plot( Em, m.scatter.xsect( ekin = Em ) + m.absorption.xsect(
            ekin = Em ), label = lbl, **st )
    ref = NC.load( f'{fs[0][1]};temp=293.15K' )
    def tot( E ):
        return ref.scatter.xsect( ekin = E ) + ref.absorption.xsect( ekin = E )
    alt = NC.load( f'{fs[1][1]};temp=293.15K' )
    brg = NC.load( f'{fs[0][1]};temp=293.15K;comp=bragg' )
    for E in ( 0.01, 0.0253, 0.1, 1.0 ):
        a = alt.scatter.xsect( ekin = E ) + alt.absorption.xsect( ekin = E )
        inel = ref.scatter.xsect( ekin = E ) - brg.scatter.xsect( ekin = E )
        print( f'total cross section at {E} eV: {tot( E ):.3f} b, '
               f'MACE-OMAT-0/proposed - 1 {a / tot( E ) - 1:+.2%}, '
               f'scattering other than Bragg {inel:.3f} b' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = E < 10
        E, xs = E[sel], np.asarray( xs, float )[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{compare.measured( lbl )} (EXFOR {s})' )
        r = xs / tot( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 4.3e-3 ), ( 4.3e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 10 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl} (EXFOR {s}): data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[0].set_title( 'Co at 293.15 K', loc = 'left' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.3 )
    axs[1].set_ylabel( 'Data / proposed file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi = None, url = None ):
    out = { 'authors' : authors, 'title' : title,
            'publication' : publication, 'year' : year }
    if doi:
        out['doi'] = doi
    if url:
        out['url'] = url
    return out

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Co-002 (cobalt, crystal)', 'Journal of Physical '
             'and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )
MCSKIMIN = ref( [ 'H.J.McSkimin' ], 'Measurement of the elastic constants '
                'of single crystal cobalt', 'Journal of Applied Physics 26 '
                '(1955) 406', 1955, '10.1063/1.1722007' )
OWN = ref( [ 'NCrystal developers' ], '{what}', 'ncrystal-dataprep '
           '(materials/Co_sg194)', 2026, url = (
               'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
               'materials/Co_sg194/README.md#own-calculation' ) )
GAMMA_REASON = ( 'The electronic heat capacity coefficient of cobalt, 4.73 '
                 'mJ/(K^2 mol) as compiled by C. Kittel (Introduction to '
                 'Solid State Physics, 8th edition, chapter 6, table 2), '
                 'with a margin of about 3% chosen here (not a measured '
                 'spread).' )

def validation_text( n ):
    return f"""
# Validation of Co_sg194.ncmat against measured total cross sections,
# evaluated heat capacities and entropies, and sound velocities from
# measured elastic constants. No measured displacements, phonon spectra or
# tabulated phonon dispersion of hcp cobalt were at hand.

[[datafile]]
file = "Co_sg194_mace-omat-0.ncmat"
label = "MACE-OMAT-0, relaxed cell"
reason = "{n['reason1']}"

[[datafile]]
file = "Co_sg194_sevennet-omat.ncmat"
label = "SevenNet-MF-ompa (OMat24 head), relaxed cell"
reason = "{n['reason2']}"
extra = true

[[datafile]]
file = "Co_sg194_mace-omat-0_measuredcell.ncmat"
label = "MACE-OMAT-0, measured cell"
reason = "{n['reason3']}"
extra = true

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "{n['comment_xs']}"
xmin = 1e-5
xmax = 10

[[plot.data]]
exfor = "30468005"

[[plot.data]]
exfor = "11745003"

[[plot.data]]
exfor = "20823004"

[[plot.data]]
exfor = "20607004"

[[plot.data]]
exfor = "11751031"
extra = true

[[plot.data]]
exfor = "20823006"
extra = true

[[plot.data]]
exfor = "22451022"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{n['comment_cp']}"
xmin = 50
xmax = 300

[[plot.data]]
literature = "janaf_co002_co"
gamma = [4.6e-3, 4.9e-3]
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{n['comment_s']}"
xmin = 50
xmax = 300

[[plot.data]]
literature = "janaf_co002_co_entropy"
gamma = [4.6e-3, 4.9e-3]
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "dispersion"
title = "sound velocities"
directions = ["Gamma-M", "Gamma-K", "Gamma-A"]
direction_vectors = {{ "Gamma-M" = [1, 0, 0], "Gamma-A" = [0, 0, 1] }}
comment = "{n['comment_disp']}"

[[plot.data]]
literature = "mcskimin1955_co"

[[plot.data]]
literature = "ncrystal_dataprep_maceomat_co"
line = true
line_reason = "{n['line_reason']}"
vdos_of_datafile = "Co_sg194_mace-omat-0.ncmat"

[[plot.data]]
literature = "ncrystal_dataprep_sevennetomat_co"
line = true
line_reason = "{n['line_reason']}"
vdos_of_datafile = "Co_sg194_sevennet-omat.ncmat"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of hcp cobalt was found \
in open sources."
"""

def datalib( n ):
    compare.export_validation( fn, validation_text( n ).lstrip( '\n' ) )
    for f in ( 'Co_sg194_mace-omat-0.ncmat', 'Co_sg194_sevennet-omat.ncmat',
               'Co_sg194_mace-omat-0_measuredcell.ncmat' ):
        compare.export_datafile( f )
    T, cp, S = compare.janaf( 'Co-002', tmin = 100, tmax = 700 )
    for ident, q, k, v, what in (
            ( 'janaf_co002_co', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_co002_co_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline cobalt (hcp below 700 K) '
            'from 100 to 700 K, from table Co-002 of NIST-JANAF, with the '
            'electronic part. An evaluation of calorimetry, so shown as '
            'calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )
    meas, _ = measured_velocities()
    compare.export_literature(
        'mcskimin1955_co', MCSKIMIN, 'Sound velocities of hcp cobalt at '
        '25 C from the elastic constants measured on a single crystal by '
        'ultrasonic pulses (C11, C33, C44, C12, C13 and the density 8.836 '
        'g/cm3 of the abstract): along [100] (Gamma-M) sqrt(C66/rho) (TA1, '
        'polarised in the basal plane), sqrt(C44/rho) (TA2, polarised along '
        'c) and sqrt(C11/rho) (LA), along [001] (Gamma-A) sqrt(C44/rho) '
        '(TA, twice) and sqrt(C33/rho) (LA). Uncertainties from those of the'
        ' constants (0.5%, C66 from C11 and C12).', 'sound_velocity',
        [ { 'direction' : dr, 'branch' : br, 'velocity_m_per_s' : v,
            'velocity_err_m_per_s' : e, 'method' : 'elastic constants' }
          for dr, bs in meas.items() for br, ( v, e ) in bs.items() ] )
    d = phonon_results()['models']
    for ident, m, what in (
            ( 'ncrystal_dataprep_maceomat_co', 'mace-omat-0', 'MACE-OMAT-0' ),
            ( 'ncrystal_dataprep_sevennetomat_co', 'sevennet-omat',
              'SevenNet-MF-ompa (OMat24 head)' ) ):
        b = d[m]['relaxed']['bands']
        r = dict( OWN, title = f'Phonons of hcp cobalt from the '
                  f'machine-learned potential {what}, for Co_sg194.ncmat' )
        compare.export_literature(
            ident, r, f'Phonon branches of hcp cobalt calculated with '
            f'phonopy from the machine-learned potential {what} (spin '
            'polarised training data), in the cell the potential relaxes to '
            f'(a={d[m]["cell_relaxed"][0]:.4f}, '
            f'c={d[m]["cell_relaxed"][1]:.4f} Aa), 4x4x3 supercell, along '
            '(xi,0,0) (Gamma-M), (xi,xi,0) (Gamma-K) and (0,0,xi) '
            '(Gamma-A), in steps of 0.0125 to 0.0083 in xi, one series per '
            'branch, followed through crossings by the band connection of '
            'phonopy. How it was done: the section Own calculation of the '
            'reference.', 'dispersion',
            [ { 'direction' : dr, 'xi' : v['xi'], 'frequency_THz' : br }
              for dr, v in b.items() for br in v['branches'] ],
            calculated = True, terms = 'Apache-2.0',
            stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plt = plots.plt()
    plot_structures()
    magnetic()
    phonon_table()
    meas, _ = velocities()
    review.plot_vdos( vdos_curves(), { 'Co' : 1.0 }, 0.045 )
    plot_msd()
    thermo()
    thermo_potentials()
    plot_dispersion( plt, meas )
    plot_xs_exfor( plt )
    review.summary( files(), [ 'Co' ] )
    datalib( texts() )

def texts():
    # Texts of the validation page, with numbers from the runs above (see
    # README.md).
    return {
        'reason1' : (
            'Phonons of the machine-learned potential MACE-OMAT-0 in the cell '
            'it relaxes to (volume 2.8% below the measured one). Its fcc '
            'phonons are 0.9% below the Born-von Karman model of the measured '
            'dispersion of fcc Co0.92Fe0.08, the best of eight potentials, '
            'and its Cv stays 1.6 to 2.4% below Cp of NIST-JANAF less gamma T'
            ' from 100 to 298 K. But it is too stiff at low energies: elastic '
            'Debye temperature 494 K against 453 K from the measured elastic '
            'constants, Debye temperature of Cv at 5 K 491 K against 445 K '
            'from calorimetry, entropy at 298 K 27.79 against 28.66 J/(K mol)'
            '. msd at 293 K 0.00443 Aa^2, 13% below Co_sg194.ncmat.' ),
        'reason2' : (
            'Phonons of the potential SevenNet-MF-ompa (OMat24 head) in the '
            'cell it relaxes to (volume 2.3% below the measured one): elastic '
            'Debye temperature 455 K (453 K from the measured elastic '
            'constants) and entropy at 298 K 28.80 J/(K mol) (NIST-JANAF less'
            ' gamma T 28.66), but its transverse sound velocities are 13 to '
            '17% off, its fcc phonons 3.9% below the model of the measured '
            'fcc dispersion, and its Cv 2.9% above Cp of NIST-JANAF less '
            'gamma T at 100 K. msd at 293 K 0.00489 Aa^2, 4% below '
            'Co_sg194.ncmat.' ),
        'reason3' : (
            'Phonons of MACE-OMAT-0 in the measured cell (volume 2.9% above '
            'that the potential relaxes to): softer than in its own cell, '
            'with Cv 5.7% above Cp of NIST-JANAF less gamma T at 100 K, which'
            ' rules it out, entropy at 298 K 29.35 J/(K mol) (28.66) and '
            'elastic Debye temperature 466 K (453 K). msd at 293 K 0.00501 '
            'Aa^2.' ),
        'comment_xs' : (
            'Absorption (37.2 barn at 0.0253 eV) and incoherent scattering '
            'make up most of the total: another phonon spectrum (MACE-OMAT-0)'
            ' changes it by less than 0.01%. Dilg et al. 1973, below the '
            'Bragg cut-off (4.3 meV), agree within 1.4% (median +0.3%). '
            'Bernstein et al. 1952 are 1 to 2% above from 0.03 to 1 eV, and '
            'the powder data of Salama et al. 1973 are 5 to 8% above below '
            '0.1 eV and 13% above from 0.1 to 1 eV (medians, single points '
            'scatter by up to 20%). Koester et al. 1973 (uncertainties 0.4 to '
            '0.6%) are '
            '5% above at 1.26 eV and 7% above at 5.19 eV, about 0.6 barn more'
            ' than the absorption and free scattering cross sections of the '
            'element data of NCrystal give. Part of it may come from the '
            'resonance of Co-59 at 132 eV, whose energy dependence NCrystal '
            'does not model. Wu et al. 1947 (13 to 17% above), Knopf and '
            'Waschkowski 1997 and another point of Dilg et al. 1973 are shown'
            ' on request.' ),
        'comment_cp' : (
            'NIST-JANAF from 100 K, with the electronic part gamma T '
            'subtracted in the plot (gamma = 4.73 mJ/(K^2 mol), Kittel). '
            'Co_sg194.ncmat is 1.7% above it at 100 K, and 0.9%, 1.9% and '
            '1.3% below at 200, 250 and 298 K. MACE-OMAT-0 in its relaxed '
            'cell is 1.6 to 2.4% below at these temperatures, SevenNet-MF-'
            'ompa (OMat24 head) 2.9% above at 100 K, and MACE-OMAT-0 in the '
            'measured cell 5.7% above. No measurement below 100 K was at '
            'hand: the Debye temperatures of Cv at 5 K are 433 K '
            '(Co_sg194.ncmat), 491, 453 and 463 K, against 445 K from '
            'calorimetry at low temperatures (compiled by Kittel). Towards '
            'room temperature Cp exceeds the harmonic Cv by thermal expansion'
            ' and anharmonicity, so the plot ends at 300 K.' ),
        'comment_s' : (
            'NIST-JANAF less the electronic part gamma T: 28.66 J/(K mol) at '
            '298 K. Co_sg194.ncmat gives 28.68, MACE-OMAT-0 in its relaxed '
            'cell 27.79 (too stiff), SevenNet-MF-ompa (OMat24 head) 28.80, '
            'and MACE-OMAT-0 in the measured cell 29.35. As Cp exceeds the '
            'harmonic Cv, a harmonic entropy slightly below the measured one '
            'is expected.' ),
        'comment_disp' : (
            'Sound velocities of hcp cobalt at 25 C from the elastic '
            'constants of McSkimin 1955: along [100] (Gamma-M) 2836 m/s (TA '
            'polarised in the basal plane), 2923 m/s (TA polarised along c) '
            'and 5895 m/s (LA), along [001] (Gamma-A) 2923 m/s (TA) and '
            '6366 m/s (LA), an elastic Debye temperature of 453 K. Branches '
            'of MACE-OMAT-0 in its relaxed cell (shown) and of SevenNet-MF-'
            'ompa, OMat24 head (on request), whose data files are on this '
            'page. MACE-OMAT-0 fits the lower TA along [100] and the TA along'
            ' [001] within 1%, but its upper TA along [100] is 19% high and '
            'its LA 2 and 10% high (elastic Debye temperature 494 K). '
            'SevenNet-MF-ompa has TA velocities 13 to 17% off (455 K). The '
            'Born-von Karman model of fcc Co0.92Fe0.08 behind Co_sg194.ncmat '
            'has no hcp branches: its elastic Debye temperature is 434 K. No '
            'tabulated measured dispersion of hcp cobalt was at hand.' ),
        'line_reason' : (
            'Branches at steps of 0.0125 (Gamma-M and Gamma-A) and 0.0083 '
            '(Gamma-K) in xi, followed through crossings by the band '
            'connection of phonopy: the largest second difference along a '
            'branch is 0.035 THz, and the curves were checked by eye.' ) }

if __name__ == '__main__':
    main()
