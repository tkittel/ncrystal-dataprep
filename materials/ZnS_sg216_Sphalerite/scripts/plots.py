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
# curves (of the file of NCrystal 4.4.6, phonondb, the own DFPT and Materials
# Project), heat capacity and entropy against Gurevich et al. (2016, 13 to
# 313 K) and Robie and Hemingway (1995, 298.15 to 1300 K), the phonon
# dispersion against Vagelatos et al. (1974), the displacements against Moss
# et al. (1980, 285 to 1173 K) and Reid (1983, calculated), and total cross
# sections of the file of NCrystal 4.4.6, the same with the quick fix, the
# proposed file and the DFPT candidate (its q-points are not converged, so it
# is shown in the README only). Elastic constants of the force constants
# against the measured ones, printed. Also the files for ncrystal-datalib:
# validation plots and the measured and calculated data.

import csv
import functools
import json

import branches
import NCrystal as NC
import numpy as np
from produce import fn_dfpt
from scipy.interpolate import PchipInterpolator

from ncdataprep import compare, matutils, plots

fn = 'ZnS_sg216_Sphalerite.ncmat'
elements = ( 'Zn', 'S' )
OLD = compare.old( 'Ramic (phonondb 2018, OCLIMAX), a=5.4145' )
FIX = compare.candidate( 'VDOS of NCrystal 4.4.6, a=5.4093 (Skinner 1961)' )
NEW = compare.proposed( 'phonondb mp-10695 (PBEsol), a=5.4093' )
DFPT = compare.candidate( 'own DFPT (PBE, q-points 6x6x6 not converged)'
                          ' at a=5.4093' )
GUR = 'Gurevich et al. 2016'
VAG = 'Vagelatos, Wehe and King 1974'
MOSS = 'Moss, McMullan and Koetzle 1980'
REID = 'Reid 1983'
# R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
# (1995), p. 170, sphalerite: T (K), Cp and S (J/(K mol ZnS)).
rh_T = ( 298.15, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300 )
rh_cp = ( 45.76, 45.82, 48.30, 49.93, 51.12, 52.04, 52.79, 53.42, 53.96,
          54.43, 54.85, 55.23 )
rh_S = ( 58.70, 58.98, 72.53, 83.50, 92.71, 100.66, 107.66, 113.92, 119.57,
         124.74, 129.49, 133.90 )
# Measured Cp of Gurevich et al. below this temperature (13.23, 16.01 and
# 17.97 K) are left out: they are 48, 27 and 10% below the smoothed values
# of the same publication, which do not follow them. Smoothed entropies are
# used from 14 K, within the measured range.
gur_tmin_cp, gur_tmin_s = 19.0, 14.0
# Cp - Cv = T V beta^2 K (printed, not removed), beta = 3 alpha: linear
# expansion coefficient (1e-6/K) of hot-pressed polycrystalline ZnS (Irtran
# 2, recommended, within 5%) from Y. S. Touloukian, R. K. Kirby, R. E.
# Taylor and T. Y. R. Lee, Thermal Expansion: Nonmetallic Solids,
# Thermophysical Properties of Matter 13 (1977), Table 337R (p. 1232), and
# the measured bulk modulus 76.9 GPa quoted in Table I of Cardona et al.,
# Phys. Rev. B 81 (2010) 075207.
alpha_tprc = ( ( 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280,
                 293, 300, 315, 325 ),
               ( 0.4, 0.8, 1.7, 2.6, 3.4, 4.1, 4.7, 5.2, 5.6, 6.0, 6.3, 6.6,
                 6.8, 6.9, 7.0, 7.1 ) )
bulk_cardona = 76.9e9
# Elastic constants C11, C12 and C44 (GPa, C44 at constant electric field) at
# room temperature of Berlincourt, Jaffe and Shiozawa, Phys. Rev. 129 (1963)
# 1009, as quoted in Table IV (p. 3615, "Observed") of Vagelatos et al.
# (1974), and C44 at constant electric displacement there: their difference
# is the measured piezoelectric stiffening of the TA mode along [110]
# polarised along [001].
cij_berlincourt = ( 104.5, 65.3, 46.13 )
c44d_berlincourt = 46.43

def files():
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( FIX, matutils.subdir( 'results' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ),
             ( DFPT, matutils.subdir( 'output' ) / fn_dfpt ) )

def thermo_files():
    # The data files with different VDOS curves (the quick fix keeps those
    # of NCrystal 4.4.6).
    return files()[0], files()[2], files()[3]

# Source of the branches (scripts/branches.py) of the data files with
# force constants.
BRANCHES = { NEW : 'phonondb', DFPT : 'dfpt' }

def gurevich( n ):
    # Data set n (1: measured Cp, 2: smoothed Cp, 3: smoothed entropy) of
    # the ThermoML file of Gurevich et al. 2016: T (K), value and expanded
    # uncertainty (95%), per mol of ZnS.
    return compare.thermoml( 'gurevich2016', n )

def gurevich_cp():
    # Measured Cp, with the points used (sel).
    t, cp, u = gurevich( 1 )
    return t, cp, u, t >= gur_tmin_cp

def gurevich_s():
    t, S, u = gurevich( 3 )
    sel = t >= gur_tmin_s
    return t[sel], S[sel], u[sel]

def read_curves( name = 'vdos_phonondb.txt' ):
    f = matutils.subdir( 'output' ) / name
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'COD 9000107 (Skinner 1961, a=5.4093), proposed', new,
                 '-' ),
               ( 'COD 1100043 (Jumpertz 1955, a=5.4145), NCrystal 4.4.6',
                 cif( 'cod_1100043.cif' ), '-' ),
               ( 'COD 1538617 (Juza 1956, a=5.404)', cif( 'cod_1538617.cif' ),
                 ':' ),
               ( 'mp-10695 (DFT, a=5.387)', cif( 'mp-10695.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'ZnS (sphalerite) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    Ed, dp = read_curves( 'vdos_dfpt.txt' )
    f = matutils.subdir( 'input' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 10695 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **compare.style( OLD ) )
        ax.plot( 1e3 * E, ph[el] / 1e3, label = NEW, **compare.style( NEW ) )
        ax.plot( 1e3 * Ed, dp[el] / 1e3, label = DFPT,
                 **compare.style( DFPT ) )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    lbl = compare.candidate( f'Materials Project mp-10695 (total, a={am:.3f})' )
    axs[1].plot( 1e3 * Em, gm / 1e3, label = lbl,
                 **compare.style( lbl, 1 ) )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 50 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( thermo_files(), T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 500, 800, 1300 ) ) )

def plot_gurevich( plt ):
    # Cv of the curves against the Cp measured by Gurevich et al. (points
    # left out open), Cv/Cp-1 with the uncertainty of Cp (band), and the
    # harmonic entropy against the measured one, per mol of atoms.
    T, cp, u, sel = gurevich_cp()
    Ts, S, us = gurevich_s()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ),
                             layout = 'constrained' )
    Tc = np.linspace( 2, 120, 300 )
    for ( lbl, f ), st in zip( thermo_files(),
                               compare.styles( [ OLD, NEW, DFPT ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T[sel], 100 * ( compare.cv_file( f, T[sel] )
                                     / ( cp[sel] / 2 ) - 1 ),
                     marker = 'o', ms = 3, label = lbl, **st )
        axs[2].plot( Ts, 100 * ( compare.entropy_file( f, Ts ) / ( S / 2 )
                                 - 1 ), marker = 'o', ms = 3, label = lbl,
                     **st )
    meas = compare.measured( f'{GUR} (adiabatic calorimetry)' )
    axs[0].errorbar( T[sel], cp[sel] / 2, u[sel] / 2, fmt = 'o', ms = 3,
                     label = f'Cp, {meas}', **compare.style( meas ) )
    axs[0].plot( T[~sel], cp[~sel] / 2, 'o', ms = 3, mfc = 'none',
                 color = 'k', label = f'Cp, {GUR}, left out' )
    axs[1].fill_between( T[sel], -100 * u[sel] / cp[sel],
                         100 * u[sel] / cp[sel], color = '0.85',
                         label = f'uncertainty of {GUR} (95%)' )
    axs[2].fill_between( Ts, -100 * us / S, 100 * us / S, color = '0.85',
                         label = f'uncertainty of {GUR} (95%)' )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    for ax in axs[1:]:
        ax.set_xlim( 0, 320 )
        ax.set_ylim( -4, 20 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'gurevich.svg' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, the same with the
    # quick fix, the proposed file and the DFPT candidate, at 293.15 and
    # 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', ':', '-', '-.' ),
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

def table( name ):
    # Rows (dicts) of a CSV table in input/ (comment lines skipped).
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( x for x in lines
                                 if not x.startswith( '#' ) ) )

def moss( refinement = 'OPP' ):
    # Rows of Moss et al. (Tables I and III) of a refinement: T (K), and per
    # element B (Aa^2) and its standard deviation, as arrays.
    r = [ x for x in table( 'moss1980_tables1_3.csv' )
          if x['refinement'] == refinement ]
    col = lambda k: np.array( [ float( x[k] ) for x in r ] ) # noqa: E731
    return col( 'T_K' ), { el : ( col( f'B_{el}_AA2' ),
                                  col( f'B_{el}_err_AA2' ) )
                           for el in elements }

def moss_check():
    # B against 8pi^2 kT/alpha of the same column of Table III (a check of
    # the transcription and of the table), printed.
    for x in table( 'moss1980_tables1_3.csv' ):
        t = float( x['T_K'] )
        d = [ 8 * np.pi**2 * 1.380649e-16 * t
              / ( float( x[f'alpha_{el}'] ) * 1e-12 )
              / float( x[f'B_{el}_AA2'] ) - 1 for el in elements ]
        print( f'Moss et al. {x["refinement"]} {t:g}K: 8pi^2kT/alpha/B-1 Zn'
               f' {spct( d[0] )}, S {spct( d[1] )}' )

def moss_qs():
    # msd (Aa^2) at 285 K of the quantum refinement (QS) of Moss et al.: that
    # of the harmonic oscillator of their alpha (the printed B is 8pi^2
    # kT/alpha), per element.
    x = next( r for r in table( 'moss1980_tables1_3.csv' )
              if r['refinement'] == 'QS' )
    t, out = float( x['T_K'] ), {}
    for el in elements:
        k = float( x[f'alpha_{el}'] ) * 10.0 # N/m
        m = NC.atomDB( el ).averageMassAMU() * 1.66053906660e-27
        hw = 1.054571817e-34 * np.sqrt( k / m )
        out[el] = 1e20 * hw / ( 2 * k ) / np.tanh( hw / ( 2 * 1.380649e-23
                                                          * t ) )
    return out

def reid():
    # T (K) and B (Aa^2) per element of the valence shell model VSM(Ia) of
    # Reid (Fig. 9).
    r = table( 'reid1983_fig9.csv' )
    return np.array( [ float( x['T_K'] ) for x in r ] ), {
        el : np.array( [ float( x[f'B_{el}_AA2'] ) for x in r ] )
        for el in elements }

def measured_entropy( T ):
    # Measured entropy (J/(K mol atoms)) at T: the smoothed values of
    # Gurevich et al. up to 298.15 K, above those of Robie and Hemingway
    # (monotone cubic interpolation in ln T).
    Tg, Sg, _ = gurevich( 3 )
    rh = PchipInterpolator( np.log( rh_T ), rh_S )
    T = np.asarray( T, dtype = float )
    low = rh_T[0] >= T
    return np.where( low, np.interp( T, Tg, Sg ),
                     rh( np.log( np.maximum( T, rh_T[0] ) ) ) ) / 2

def msd_of( f, T, s = None ):
    # msd (Aa^2) per element of a data file at temperatures T, with all phonon
    # energies scaled by s (one factor per temperature, default 1), as
    # compare.scaled_msd for files with several elements.
    info = NC.createInfo( str( f ) )
    out = { el : [] for el in elements }
    for t, x in zip( T, np.ones( len( T ) ) if s is None else s,
                     strict = True ):
        if s is None:
            i = NC.createInfo( f'{f};temp={t}K' )
            for a in i.atominfos:
                out[a.atomData.displayLabel()].append( a.msd )
            continue
        c = NC.NCMATComposer( str( f ) )
        for di in info.dyninfos:
            e0, e1 = di.vdosOrigEgrid()
            c.set_dyninfo_vdos( di.atomData.displayLabel(),
                                ( x * e0, x * e1 ), di.vdosOrigDensity() )
        i = NC.directMultiCreate( c.create_ncmat(), f'temp={t}K' ).info
        for a in i.atominfos:
            out[a.atomData.displayLabel()].append( a.msd )
    return { el : np.array( v ) for el, v in out.items() }

@functools.cache
def msd_numbers():
    # Per data file of thermo_files(), at the temperatures of Moss et al.:
    # the relative change of the phonon energies implied by the measured
    # entropy (measured_entropy, compare.softening_file), and per element
    # msd/U-1 of the data file (harmonic) and with its energies so changed
    # (quasi-harmonic), U = B/8pi^2.
    T, B = moss()
    out = {}
    for lbl, f in thermo_files():
        s = compare.softening_file( f, T, measured_entropy( T ) )
        h, q = msd_of( f, T ), msd_of( f, T, 1 + s )
        out[lbl] = { 'soft' : s, **{
            el : ( h[el] * 8 * np.pi**2 / B[el][0] - 1,
                   q[el] * 8 * np.pi**2 / B[el][0] - 1 ) for el in elements } }
    return T, out

def print_msd():
    T, n = msd_numbers()
    _, B = moss()
    qs = moss_qs()
    print( f'{MOSS}, U=B/8pi^2 [Aa^2]: ' + '; '.join(
        f'{t:g}K ' + ' '.join( f'{el} {B[el][0][i] / ( 8 * np.pi**2 ):.5f}'
                               for el in elements )
        for i, t in enumerate( T ) ) )
    r = { el : qs[el] * 8 * np.pi**2 / B[el][0][0] - 1 for el in elements }
    print( '  QS refinement at 285 K, msd of its harmonic oscillators: '
           + ', '.join( f'{el} {qs[el]:.5f} ({spct( r[el] )})'
                        for el in elements ) )
    for lbl, d in n.items():
        print( f'{lbl}, msd/U-1 against {MOSS} (harmonic; with energies'
               ' changed by the entropy):' )
        for i, t in enumerate( T ):
            print( f'  {t:g} K ({spct( d["soft"][i] )}): ' + ', '.join(
                f'{el} {spct( d[el][0][i] )}; {spct( d[el][1][i] )}'
                for el in elements ) )
    Tr, Br = reid()
    for lbl, f in thermo_files():
        m = msd_of( f, [ 300.0 ] )
        k = list( Tr ).index( 300.0 )
        r = { el : m[el][0] * 8 * np.pi**2 / Br[el][k] - 1 for el in elements }
        print( f'{lbl}: msd at 300 K against {REID} (VSM(Ia), calculated): '
               + ', '.join( f'{el} {m[el][0]:.5f} ({spct( r[el] )})'
                            for el in elements ) )

def plot_msd( plt ):
    # msd of the data files against T, with U = B/8pi^2 of Moss et al. and of
    # Reid, and msd/U-1 at the temperatures of Moss et al., harmonic (full
    # symbols) and with the phonon energies changed as the measured entropy
    # implies (open symbols).
    T, B = moss()
    Tr, Br = reid()
    _, n = msd_numbers()
    Tc = np.linspace( 5, 1200, 60 )
    fig, axs = plt.subplots( 2, 2, figsize = ( 8.0, 6.4 ), sharex = True,
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in thermo_files() ]
    for ( lbl, f ), st in zip( thermo_files(), compare.styles( lbls ),
                               strict = True ):
        m = msd_of( f, Tc )
        for j, el in enumerate( elements ):
            axs[0, j].plot( Tc, m[el], label = lbl, **st )
            axs[1, j].plot( T, 100 * n[lbl][el][0], marker = 'o', ms = 3,
                            label = f'{lbl}, harmonic', **st )
            axs[1, j].plot( T, 100 * n[lbl][el][1], marker = 'o', ms = 4,
                            mfc = 'none', ls = ':', color = st['color'],
                            lw = 0.8, label = f'{lbl}, energies from the'
                            ' entropy' )
    meas = compare.measured( f'{MOSS} (neutron diffraction)' )
    for j, el in enumerate( elements ):
        u, e = ( x / ( 8 * np.pi**2 ) for x in B[el] )
        axs[0, j].errorbar( T, u, e, fmt = 'o', ms = 3, label = meas,
                            **compare.style( meas ) )
        axs[0, j].plot( Tr, Br[el] / ( 8 * np.pi**2 ), 'k:', lw = 1,
                        label = f'{REID}, VSM(Ia) (calculated)' )
        axs[1, j].fill_between( T, -100 * e / u, 100 * e / u,
                                color = '0.85',
                                label = f'standard deviation of {MOSS}' )
        axs[1, j].axhline( 0, color = 'k', lw = 0.5 )
        axs[0, j].set_title( el, loc = 'left' )
        axs[0, j].set_ylim( 0, None )
        axs[1, j].set_xlabel( 'Temperature [K]' )
        axs[1, j].set_xlim( 0, 1200 )
    axs[0, 0].set_ylabel( 'msd [Aa^2]' )
    axs[1, 0].set_ylabel( 'msd / U(measured) - 1 [%]' )
    axs[0, 0].legend( frameon = False, fontsize = 6 )
    axs[1, 1].legend( frameon = False, fontsize = 5 )
    plots.save( fig, 'msd.svg' )

def plot_dispersion( plt ):
    # Branches of the force constants of the proposed file and of the DFPT
    # candidate (scripts/branches.py) against the frequencies measured by
    # Vagelatos et al. (Table II).
    meas = branches.measured()
    dirs = list( branches.DIRECTIONS )
    fig, axs = plt.subplots(
        1, 3, figsize = ( 9.6, 4.2 ), sharey = True, layout = 'constrained',
        gridspec_kw = { 'width_ratios' : [ branches.DIRECTIONS[d][1]
                                           * np.linalg.norm(
                                               branches.DIRECTIONS[d][0] )
                                           for d in dirs ] } )
    for ( lbl, src ), st in zip( BRANCHES.items(),
                                 compare.styles( list( BRANCHES ) ),
                                 strict = True ):
        for ax, d in zip( axs, dirs, strict = True ):
            xi, b = branches.bands( src )[d]
            for i, f in enumerate( b.values() ):
                ax.plot( xi, f, label = lbl if i == 0 and d == dirs[0]
                         else None, **st )
    ml = compare.measured( f'{VAG} (room temperature)' )
    for ax, d in zip( axs, dirs, strict = True ):
        p = [ r for r in meas if r[0] in ( d, 'Gamma' ) ]
        ax.errorbar( [ r[1] for r in p ], [ r[3] for r in p ],
                     [ r[4] or 0.0 for r in p ], fmt = 'o', ms = 3,
                     mfc = 'none', color = 'k', lw = 0.8,
                     label = ml if d == dirs[0] else None )
        ax.set_title( d, fontsize = 9 )
        ax.set_xlim( 0, branches.DIRECTIONS[d][1] )
        ax.set_xlabel( 'xi [r.l.u.]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 11.5 )
    fig.legend( loc = 'outside upper center', ncols = 3, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

ACOUSTIC = ( 'TA', 'LA', 'Sigma1A2', 'Sigma1A1' )

def print_dispersion():
    # Measured frequencies against the branches: per direction and branch,
    # and over all and the acoustic ones, mean and rms of nu/nu_calc-1.
    for lbl, src in BRANCHES.items():
        print( f'{lbl}: {VAG} against the branches, nu/nu_calc-1 mean and'
               ' rms:' )
        for k, x in branches.deviations( src ).items():
            v = np.asarray( x )
            print( f'  {k[0]} {k[1]}: {len( v )} points, {spct( v.mean() )},'
                   f' {pct( np.sqrt( ( v**2 ).mean() ) )}' )
        for what, keys in ( ( 'all', None ), ( 'acoustic', [
                k for k in branches.deviations( src ) if k[1] in ACOUSTIC ] ) ):
            n, m, r, x = branches.summary( src, keys )
            print( f'  {what}: {n} points, mean {spct( m )}, rms {pct( r )},'
                   f' largest {spct( x )}' )
        print( f'  largest second difference along a branch'
               f' {branches.max_second_difference( src ):.4f} THz' )
    d = json.loads( ( matutils.subdir( 'output' ) / 'dft.json' ).read_text() )
    for k, c in d['checks'].items():
        print( f'DFPT at {k} {c["q"]}: interpolated/direct-1 ' + ', '.join(
            spct( i / x - 1 ) for i, x in zip( c['interpolated_thz'],
                                              c['direct_thz'], strict = True )
        ) )

def theta_sound( v, a ):
    # Debye temperature at 0 K of sound velocities v (m/s, all branches over
    # the sphere) of ZnS with lattice parameter a (Aa, 8 atoms per cell).
    return compare.debye_from_sound( np.ravel( v ), 8 / ( a * 1e-10 )**3 )

def theta_cij( c, rho, a ):
    # Debye temperature at 0 K of cubic elastic constants c (C11, C12, C44 in
    # GPa) at density rho (kg/m^3) and lattice parameter a (Aa).
    e = compare.elastic_cubic( *( 1e9 * x for x in c ) )
    d = compare.sphere_directions( 2000 )
    return theta_sound( compare.christoffel( e, rho, d ), a )

@functools.cache
def elastic( src ):
    # Elastic constants (GPa) of the force constants of src (BRANCHES) from
    # the acoustic slopes at xi = 0.01 (units 2pi/a of the cubic cell): C11
    # and C44 from LA and TA along [001], C11 - C12 from twice rho v^2 of the
    # TA mode along [110] polarised along [1-10] (modes without a
    # piezoelectric field). Also rho v^2 of the TA mode along [110] polarised
    # along [001] (C44 plus the piezoelectric stiffening that the
    # non-analytic term of the Born charges gives), and the Debye temperature
    # at 0 K of the Cij (Christoffel) and of the slopes over the sphere.
    ph = branches.phonopy_of( src )
    A = ph.primitive.cell
    a = ( 4 * abs( np.linalg.det( A ) ) )**( 1 / 3 )
    rho = 4 * sum( ph.primitive.masses ) * 1.66053906660e-27 \
        / ( a * 1e-10 )**3
    xi = 0.01
    def acoustic( dirs ):
        # Sound velocities (m/s), rho v^2 (GPa) and polarisations (cartesian
        # unit vectors, complex, per row) of the three acoustic modes along
        # unit vectors dirs, ascending.
        ph.run_qpoints( xi * np.asarray( dirs, float ) @ A.T / a,
                        with_eigenvectors = True )
        v = ph.qpoints.frequencies[:, :3] * 1e12 * a * 1e-10 / xi
        ev = ph.qpoints.eigenvectors[:, :, :3]
        pol = ev.reshape( len( v ), -1, 3, 3 ).sum( 1 ).transpose( 0, 2, 1 )
        pol = pol / np.linalg.norm( pol, axis = 2 )[..., None]
        return v, rho * v**2 / 1e9, pol
    _, c100, _ = acoustic( [ ( 0, 0, 1 ) ] )
    _, c110, p110 = acoustic( [ ( 0.5**0.5, 0.5**0.5, 0 ) ] )
    c11, c44 = c100[0][2], c100[0][0]
    c12 = c11 - 2 * c110[0][np.argmax( abs( p110[0] @ ( 1, -1, 0 ) ) )]
    t001 = c110[0][np.argmax( abs( p110[0][:, 2] ) )]
    v, _, _ = acoustic( compare.sphere_directions( 2000 ) )
    return { 'cij' : ( c11, c12, c44 ), 't001' : t001,
             'theta_cij' : theta_cij( ( c11, c12, c44 ), rho, a ),
             'theta_slopes' : theta_sound( v, a ) }

def theta_measured():
    # Debye temperature at 0 K of the elastic constants of Berlincourt et
    # al., at the density and cell of the data file.
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    return theta_cij( cij_berlincourt, 1e3 * info.density,
                      info.structure_info['a'] )

def theta_file( f ):
    # Debye temperature at 0 K of the curves of a data file (from Cv at 1 K,
    # E^2 below the first point of the curves).
    return compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] )

def print_elastic():
    print( f'Berlincourt et al. 1963 (in Table IV of {VAG}): C11, C12, C44'
           f' {", ".join( f"{x:g}" for x in cij_berlincourt )} GPa,'
           f' C44(D)-C44(E) {c44d_berlincourt - cij_berlincourt[2]:.2f} GPa,'
           f' theta0 {theta_measured():.0f} K' )
    for lbl, src in BRANCHES.items():
        e = elastic( src )
        print( f'{lbl}: C11, C12, C44 '
               f'{", ".join( f"{x:.1f}" for x in e["cij"] )} GPa, rho v^2 of'
               f' TA [110] polarised along [001] {e["t001"]:.1f} GPa, theta0'
               f' of the Cij {e["theta_cij"]:.0f} K, of the slopes'
               f' {e["theta_slopes"]:.0f} K' )
    for lbl, f in thermo_files():
        print( f'{lbl}: theta0 of the curves (Cv at 1 K) {theta_file( f ):.0f}'
               ' K' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t = 293.0 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def numbers():
    # Per data file of thermo_files(): Cv/Cp-1 and S/S-1 against the
    # smoothed values of Gurevich et al. at the temperatures of gur_at, with
    # their relative uncertainties, the mean Cv/Cp-1 over the measured
    # points in the ranges of gur_ranges, and the relative change of the
    # phonon energies implied by the entropy of Robie and Hemingway
    # (compare.softening_file, positive where the measured entropy is lower)
    # at their temperatures.
    Tg, cpg, ug = gurevich( 2 )
    _, Sg, usg = gurevich( 3 )
    at = [ int( np.argmin( abs( Tg - t ) ) ) for t in gur_at ]
    t, cp, u, sel = gurevich_cp()
    ranges = [ sel & ( t >= lo ) & ( t < hi ) for lo, hi in gur_ranges ]
    out = {}
    for lbl, f in thermo_files():
        r = compare.cv_file( f, t ) / ( cp / 2 ) - 1
        out[lbl] = {
            'cv' : compare.cv_file( f, Tg[at] ) / ( cpg[at] / 2 ) - 1,
            's' : compare.entropy_file( f, Tg[at] ) / ( Sg[at] / 2 ) - 1,
            'raw' : [ r[x].mean() for x in ranges ],
            'de' : compare.softening_file( f, rh_T, np.asarray( rh_S ) / 2 ) }
    unc = { 'cv' : ug[at] / cpg[at], 's' : usg[at] / Sg[at],
            'raw' : [ ( u / cp )[x].mean() for x in ranges ] }
    return out, unc

CP_CV_AT = ( 100.0, 150.0, 200.0, 300.0 )

def cp_minus_cv_of():
    # Cp - Cv (J/(K mol atoms)) and the smoothed Cp of Gurevich et al. at the
    # temperatures of CP_CV_AT.
    Tg, cpg, _ = gurevich( 2 )
    at = np.array( CP_CV_AT )
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_tprc )
    return ( compare.cp_minus_cv( files()[2][1], at,
                                  3e-6 * np.interp( at, ta, al ),
                                  bulk_cardona ),
             np.interp( at, Tg, cpg ) / 2 )

def cp_minus_cv():
    # Cp - Cv over the smoothed Cp of Gurevich et al., and Cv/(Cp - (Cp -
    # Cv)) - 1 of the curves, at 100, 150, 200 and 300K.
    at = np.array( CP_CV_AT )
    d, c = cp_minus_cv_of()
    print( 'Cp - Cv over Cp (Gurevich et al.) at', ', '.join(
        f'{t:g}K {x:.3f} J/(K mol atoms) {100 * x / y:.2f}%'
        for t, x, y in zip( at, d, c, strict = True ) ) )
    for lbl, f in thermo_files():
        r = compare.cv_file( f, at ) / ( c - d ) - 1
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( at, r, strict = True ) ) )

gur_at = ( 20, 30, 50, 75, 100, 150, 200, 300 )
gur_ranges = ( ( 19, 30 ), ( 30, 60 ), ( 60, 90 ), ( 90, 150 ),
               ( 150, 320 ) )

def validation():
    n, unc = numbers()
    new, old = n[NEW], n[OLD]
    i = { t : k for k, t in enumerate( gur_at ) }
    r = { t : k for k, t in enumerate( rh_T ) }
    m = msd_at( files()[2][1] )
    cv3 = lambda d: ', '.join( pct( d['cv'][i[t]] ) # noqa: E731
                                for t in ( 20, 50, 100 ) )
    ela = elastic( 'phonondb' )
    d, c = cp_minus_cv_of()
    cp_comment = (
        f'{GUR} (adiabatic calorimetry, uncertainties of 95% evaluated by'
        f' NIST TRC) and Robie and Hemingway 1995 (an evaluation). The'
        f' harmonic Cv of {fn} (phonondb mp-10695) is above the measured Cp'
        f' by {cv3( new )} at 20, 50 and 100 K (uncertainties'
        f' {", ".join( pct( unc["cv"][i[t]] ) for t in ( 20, 50, 100 ) )}),'
        ' so it has too many modes at low energies (Cv can not exceed Cp, so'
        ' the excess is a lower bound of the error). These are not the'
        ' acoustic modes near the zone centre: the Debye temperature at 0 K'
        f' of its elastic constants is {ela["theta_cij"]:.0f} K, against'
        f' {theta_measured():.0f} K of those measured by Berlincourt, Jaffe'
        ' and Shiozawa 1963. The curves made with OCLIMAX from the'
        f' 2018 version of phonondb mp-10695 are softer, {cv3( old )} above.'
        ' From about 150 K both lie below Cp by more than they differ'
        f' ({spct( new["cv"][i[300]] )} and {spct( old["cv"][i[300]] )} at'
        f' 300 K, where Cp - Cv from thermal expansion is only'
        f' {pct( d[-1] / c[-1] )}: the rest is anharmonicity, or modes too'
        ' stiff at high energies), so only below 150 K does the heat capacity'
        ' tell them apart. The plot ends with the measurements, at 320 K.'
        ' The three points of Gurevich et al. below 19 K are left out: they'
        ' are 10 to 48% below the smoothed values of the publication, which'
        ' do not follow them.' )
    s_comment = (
        f'{GUR} (from 14 K) and Robie and Hemingway 1995. The harmonic'
        f' entropy of {fn} is {spct( new["s"][i[50]] )},'
        f' {spct( new["s"][i[100]] )} and {spct( new["s"][i[300]] )} from'
        f' that of {GUR} at 50, 100 and 300 K (uncertainties'
        f' {", ".join( pct( unc["s"][i[t]] ) for t in ( 50, 100, 300 ) )}),'
        ' that of the curves made with OCLIMAX from the 2018 version of'
        f' phonondb mp-10695 {spct( old["s"][i[50]] )},'
        f' {spct( old["s"][i[100]] )} and {spct( old["s"][i[300]] )}. At'
        ' higher temperatures the'
        ' phonons soften with thermal expansion: the entropy of Robie and'
        f' Hemingway implies phonon energies {pct( new["de"][r[800]] )}'
        f' below those of {fn} at 800 K and'
        f' {pct( new["de"][r[1300]] )} at 1300 K.' )
    vdos_reason = (
        'No measured phonon spectrum of ZnS was found: Vagelatos, Wehe and'
        ' King 1974 show only the spectra of their fitted models. The'
        ' measured phonon frequencies are in the plot of the phonon'
        f' dispersion. The mean squared displacements at 293 K are'
        f' {m["Zn"]:.4f} (Zn) and {m["S"]:.4f} Aa^2 (S), compared with'
        f' measured ones in the plots of the displacements.' )
    dev = branches.summary( 'phonondb' )
    Tm, mn = msd_numbers()
    k = { t : j for j, t in enumerate( Tm ) }
    dm = lambda lbl, el, t, j = 0: spct( mn[lbl][el][j][k[t]] ) # noqa: E731
    qs = moss_qs()
    _, B = moss()
    def msd_comment( el ):
        # Comment of the plot of the displacements of el.
        u0 = B[el][0][0] / ( 8 * np.pi**2 )
        return (
            f'Isotropic displacements of {el} in ZnS from single crystal'
            f' neutron diffraction on natural sphalerite by {MOSS} (Table'
            ' III, refinement with a one-particle potential, B = 8 pi^2 kT /'
            ' alpha), from 285 to 1173 K. The harmonic msd of'
            f' {fn} is {dm( NEW, el, 285 )} from them at 285 K and'
            f' {dm( NEW, el, 1173 )} at 1173 K. With its'
            ' phonon energies changed as the measured entropy implies'
            ' (thermal expansion, quasi-harmonic), that of'
            f' {fn} is {dm( NEW, el, 285, 1 )} and'
            f' {dm( NEW, el, 1173, 1 )} from them. The quantum form of the'
            f' same refinement gives {qs[el]:.5f} Aa^2 at 285 K,'
            f' {spct( qs[el] / u0 - 1 )} from the classical one. On request'
            f' the harmonic values of the lattice dynamical model of {REID}'
            ' (VSM(Ia), fitted to the phonon frequencies of Vagelatos et al.'
            ' 1974), calculated, not measured.' )
    disp_comment = (
        f'Phonon frequencies of ZnS measured at room temperature by {VAG}'
        ' (inelastic neutron scattering, Table II, with the branch labels as'
        ' published), against the branches of the force constants behind the'
        f' VDOS of {fn} (phonondb mp-10695, PBEsol, at its relaxed cell'
        f' a = 5.3551 Aa). Over the {dev[0]} measured frequencies they are'
        f' {spct( dev[1] )} on average from those of {fn} (rms'
        f' {pct( dev[2] )}, at most {spct( dev[3] )}, at small wave vectors'
        ' along Gamma-L, where its TA branch is stiffer than the measured'
        ' one).' )
    branch_reason = (
        'Each mode is named by its polarisation, as in the publication: along'
        ' (0,0,xi) and (xi,xi,xi) L along the line and T across it, along'
        ' (xi,xi,0) TA and TO polarised along [1-10] (Sigma2) and the other'
        ' modes (Sigma1) A2, A1, O2 and O1 in the order of frequency. Modes'
        ' of one kind do not cross, so the order of frequency follows each'
        ' branch.' )
    line_reason = 'Branches computed at steps of 0.01 in xi, smooth'
    msd_plots = ''.join( f"""
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "moss1980_zns_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "reid1983_zns_{el.lower()}"
element = "{el}"
extra = true
""" for el in elements )
    return f"""\
# Validation of {fn} against the heat capacity and entropy
# of Gurevich et al. 2016 and Robie and Hemingway 1995, the phonon
# frequencies of Vagelatos et al. 1974 and the Debye-Waller factors of Moss
# et al. 1980.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 320

[[plot.data]]
literature = "gurevich2016_zns"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zns"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1300

[[plot.data]]
literature = "gurevich2016_zns_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zns_entropy"
divide_by = 2
gamma = [0, 0]

{msd_plots}
[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "vagelatos1974_zns"

[[plot.data]]
literature = "togo_phonondb_mp10695_zns"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""
branch_reason = {q( branch_reason )}

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
"""

def bands_series( src ):
    # Series of the branches of scripts/branches.py for ncrystal-datalib.
    return [ { 'direction' : d, 'branch' : br, 'xi' : xi.tolist(),
               'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in f ] }
             for d, ( xi, b ) in branches.bands( src ).items()
             for br, f in b.items() ]

def datalib_dynamics():
    # Literature files of the phonon frequencies of Vagelatos et al., the
    # Debye-Waller factors of Moss et al. and Reid, and the branches of
    # phonondb.
    along = (
        ', along (0,0,xi) (Gamma-X), (xi,xi,0) (Gamma-K-X, K at xi = 0.75 and'
        ' X at xi = 1) and (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the'
        ' cubic cell' )
    ref = { 'authors' : [ 'N.Vagelatos', 'D.Wehe', 'J.S.King' ], 'title' :
            'Phonon dispersion and phonon densities of states for ZnS and'
            ' ZnTe', 'publication' : 'Journal of Chemical Physics 60 (1974)'
            ' 3613-3618', 'year' : 1974, 'doi' : '10.1063/1.1681581' }
    # One series per direction and branch, and apart the frequencies
    # printed without error.
    series = {}
    for d, x, br, nu, err in branches.measured():
        s = series.setdefault( ( d, br, err is None ), {
            'direction' : d, 'branch' : br, 'xi' : [], 'frequency_THz' : [],
            **( {} if err is None else { 'frequency_err_THz' : [] } ),
            **( { 'method' : 'neutron' } if d == 'Gamma' else {} ) } )
        s['xi'].append( x )
        s['frequency_THz'].append( nu )
        if err is not None:
            s['frequency_err_THz'].append( err )
    compare.export_literature(
        'vagelatos1974_zns', ref, 'Phonon frequencies of ZnS (sphalerite) at'
        ' room temperature measured by coherent inelastic neutron scattering'
        ' (triple axis), the acoustic branches on a natural crystal, the'
        ' optic ones on a vapour grown crystal, with the statistical errors'
        ' printed, Table II of the publication' + along + ', xi from q/qmax'
        ' of the table. Branch labels as published: L and T for the'
        ' polarisation along or across the line, along (xi,xi,0) TA'
        ' polarised along [1-10] and the other modes by the representation'
        ' Sigma1 in order of frequency (A2, A1, O2, O1). The frequencies at'
        ' the zone centre, printed for each direction, are given once'
        ' (direction Gamma). Frequencies printed without error are in'
        ' series of their own.', 'dispersion', list( series.values() ) )
    ref = { 'authors' : [ 'B.Moss', 'R.K.McMullan', 'T.F.Koetzle' ],
            'title' : 'Temperature dependence of thermal vibrations in cubic'
            ' ZnS: A comparison of anharmonic models', 'publication' :
            'Journal of Chemical Physics 73 (1980) 495-508', 'year' : 1980,
            'doi' : '10.1063/1.439845' }
    T, B = moss()
    for el in elements:
        compare.export_literature(
            f'moss1980_zns_{el.lower()}', ref, f'Isotropic temperature factor'
            f' B of {el} in ZnS (natural sphalerite) from 285 to 1173 K, from'
            ' single crystal neutron diffraction (0.8218 Aa, corrected for'
            ' absorption, extinction and thermal diffuse scattering),'
            ' refinement with a one-particle potential (B = 8 pi^2 kT /'
            ' alpha, Table III of the publication), with the standard'
            ' deviations printed.', 'debye_waller_b',
            [ { 'temperatures_K' : T, 'b_AA2' : B[el][0],
                'b_err_AA2' : B[el][1] } ] )
    ref = { 'authors' : [ 'J.S.Reid' ], 'title' : 'Debye-Waller factors of'
            ' zinc-blende-structure materials - a lattice dynamical'
            ' comparison', 'publication' : 'Acta Crystallographica A39 (1983)'
            ' 1-13', 'year' : 1983, 'doi' : '10.1107/S010876738300001X' }
    Tr, Br = reid()
    for el in elements:
        compare.export_literature(
            f'reid1983_zns_{el.lower()}', ref, f'Debye-Waller factor B of'
            f' {el} in ZnS calculated (harmonic, fixed cell) from the valence'
            ' shell model VSM(Ia) fitted by Vagelatos, Wehe and King 1974 to'
            ' their measured phonon frequencies, the table in Fig. 9 of the'
            ' publication.', 'debye_waller_b',
            [ { 'temperatures_K' : Tr, 'b_AA2' : Br[el] } ],
            calculated = True )
    named = (
        ', xi in steps of 0.01 (1e-4 for xi = 0, with the LO-TO splitting),'
        ' the modes named by their polarisation as in Table II of Vagelatos,'
        ' Wehe and King 1974 (L along the line, T across it, along (xi,xi,0)'
        ' TA and TO polarised along [1-10] and the other modes Sigma1A2,'
        ' Sigma1A1, Sigma1O2 and Sigma1O1 in order of frequency), one series'
        ' per branch (one of the two degenerate transverse branches along'
        ' Gamma-X and Gamma-L).' )
    togo = { 'authors' : [ 'A.Togo' ], 'title' : 'First-principles phonon'
             ' calculations with phonopy and phono3py', 'publication' :
             'Journal of the Physical Society of Japan 92 (2023) 012001',
             'year' : 2023, 'doi' : '10.7566/JPSJ.92.012001' }
    url = 'https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410'
    compare.export_literature(
        'togo_phonondb_mp10695_zns', togo, 'Phonon branches of ZnS'
        ' calculated with phonopy from the force constants of phonondb (A.'
        ' Togo, PBEsol, with the non-analytic term from Born charges), entry'
        f' mp-10695, {url}, the same calculation as the phonon spectra of'
        f' {fn}, at its relaxed cell (a = 5.3551 Aa)' + along + named,
        'dispersion', bands_series( 'phonondb' ), terms = 'CC-BY-4.0',
        stated_at = url, calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Gurevich et al. 2016 and of Robie and
    # Hemingway 1995.
    compare.export_validation( fn, validation() )
    datalib_dynamics()
    ref = { 'authors' : [ 'V.M.Gurevich', 'V.O.Osadchii', 'V.B.Polyakov',
                          'K.S.Gavrichev', 'E.G.Osadchii' ], 'title' :
            'Heat capacity and thermodynamic functions of sphalerite:'
            ' Implication to sulfide solid-state galvanic cell measurements',
            'publication' : 'Thermochimica Acta 641 (2016) 14-23',
            'year' : 2016, 'doi' : '10.1016/j.tca.2016.08.006' }
    src = ( ' of sphalerite (cubic ZnS, 99.99%) per mol of ZnS, measured by'
            ' vacuum adiabatic calorimetry, from the ThermoML file of the'
            ' publication in the ThermoML archive of NIST TRC'
            ' (https://trc.nist.gov/ThermoML/10.1016/j.tca.2016.08.006.json),'
            ' with the expanded uncertainties (95%) evaluated there.' )
    T, cp, u, sel = gurevich_cp()
    compare.export_literature(
        'gurevich2016_zns', ref, 'Heat capacity Cp' + src + ' The measured'
        f' points (data set 1) from {T[sel][0]:g} to {T[sel][-1]:g} K. The'
        f' three points below {gur_tmin_cp:g} K (13.23, 16.01 and 17.97 K)'
        ' are left out: they are 48, 27 and 10% below the smoothed values of'
        ' the publication (data set 2), which do not follow them.',
        'heat_capacity', [ { 'temperatures_K' : T[sel],
                             'cp_J_per_K_mol' : cp[sel],
                             'cp_err_J_per_K_mol' : u[sel] } ],
        stated_at = 'https://www.nist.gov/open/license' )
    Ts, S, us = gurevich_s()
    compare.export_literature(
        'gurevich2016_zns_entropy', ref, 'Entropy' + src + ' The smoothed'
        f' values (data set 3) from {Ts[0]:g} K, in the measured range'
        ' (13 to 313 K), with the extrapolation of the publication below'
        ' 13 K.', 'entropy', [ { 'temperatures_K' : Ts,
                                 's_J_per_K_mol' : S,
                                 's_err_J_per_K_mol' : us } ],
        stated_at = 'https://www.nist.gov/open/license' )
    ref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
            'Thermodynamic properties of minerals and related substances at'
            ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
            ' temperatures', 'publication' : 'U.S. Geological Survey'
            ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
    origin = ( ' of sphalerite (cubic ZnS) per mol of ZnS, from 298.15 to'
               ' 1300 K, from the table of sphalerite on p. 170 of the'
               ' publication (cubic crystals to 1300 K). An evaluation of'
               ' calorimetric data, so shown as calculated.' )
    compare.export_literature(
        'robie1995_zns', ref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : list( rh_T ),
            'cp_J_per_K_mol' : list( rh_cp ) } ], calculated = True )
    compare.export_literature(
        'robie1995_zns_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : list( rh_T ),
            's_J_per_K_mol' : list( rh_S ) } ], calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 10695 )
    print( f'mp-10695 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in thermo_files():
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    n, unc = numbers()
    for lbl, f in thermo_files():
        d = n[lbl]
        print( f'{lbl}, against {GUR} (smoothed):' )
        for k, t in enumerate( gur_at ):
            print( f'  {t:g} K: Cv/Cp-1 {spct( d["cv"][k] )} (uncertainty'
                   f' {pct( unc["cv"][k] )}), S/S-1 {spct( d["s"][k] )}'
                   f' ({pct( unc["s"][k] )})' )
        print( '  mean Cv/Cp-1 over the measured points: ' + ', '.join(
            f'{lo}-{hi} K {spct( x )} ({pct( e )})' for ( lo, hi ), x, e
            in zip( gur_ranges, d['raw'], unc['raw'], strict = True ) ) )
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms) (Robie and'
               ' Hemingway 29.35)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_gurevich( plt )
    cp_minus_cv()
    plot_dispersion( plt )
    print_dispersion()
    print_elastic()
    moss_check()
    plot_msd( plt )
    print_msd()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
