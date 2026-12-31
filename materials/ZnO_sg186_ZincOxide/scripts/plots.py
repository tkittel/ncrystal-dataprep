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
# curves (of the file of NCrystal 4.4.6, phonondb and Materials Project), heat
# capacity and entropy against Ma et al. (2013, 1.9 to 303 K) and Robie and
# Hemingway (1995, 298.15 to 1800 K), msd against the measured displacements,
# and total cross sections of the file of NCrystal 4.4.6, the same with the
# quick fix and the proposed file. Also the files for ncrystal-datalib:
# validation plots, and the data of Ma et al., Robie and Hemingway, Sowa and
# Ahsbahs and Schreyer et al.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

elements = ( 'Zn', 'O' )
OLD = compare.old( 'Ramic (phonondb 2018, OCLIMAX), structure at 473K' )
FIX = compare.candidate( 'VDOS of NCrystal 4.4.6, structure at 293K' )
NEW = compare.proposed( 'phonondb mp-2133 (PBEsol), structure at 293K' )
MA = 'Ma et al. 2013'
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
# Cp - Cv = T V beta^2 K (printed, not removed), beta = 3 alpha: linear
# expansion coefficient (1e-6/K) of polycrystalline ZnO (recommended,
# within 7%) from Y. S. Touloukian, R. K. Kirby, R. E. Taylor and T. Y. R.
# Lee, Thermal Expansion: Nonmetallic Solids, Thermophysical Properties of
# Matter 13 (1977), Table 94R (p. 444), and the Reuss bulk modulus
# [(C11+C12) C33 - 2 C13^2] / (C11 + C12 + 2 C33 - 4 C13) of the elastic
# constants measured by Brillouin scattering on films by Carlotti et al.
# 1995 as quoted by P. Gopal and N. A. Spaldin, arXiv:cond-mat/0507217,
# Table III (p. 7): C11 206, C12 118, C13 118, C33 211 GPa.
alpha_tprc = ( ( 10, 25, 50, 75, 100, 150, 200, 250, 293, 400 ),
               ( 0.00, -0.19, -0.56, -0.52, -0.21, 1.2, 2.5, 3.5, 4.3, 5.5 ) )
c11, c12, c13, c33 = 206e9, 118e9, 118e9, 211e9
bulk_reuss = ( ( ( c11 + c12 ) * c33 - 2 * c13**2 )
               / ( c11 + c12 + 2 * c33 - 4 * c13 ) )
# Smoothed entropies of Ma et al. are used from this temperature (K): below,
# they are below 0.001 J/(K mol) with relative uncertainties up to 100%.
ma_tmin_s = 3.0
# Temperatures (K) of the comparisons with the smoothed values of Ma et al.,
# and ranges (K) of the means over their measured points.
ma_at = ( 5, 10, 20, 30, 50, 75, 100, 150, 200, 298.15 )
ma_ranges = ( ( 1.9, 5 ), ( 5, 10 ), ( 10, 20 ), ( 20, 40 ), ( 40, 70 ),
              ( 70, 100 ), ( 100, 200 ), ( 200, 305 ) )

def files():
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( FIX, matutils.subdir( 'results' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def thermo_files():
    # The data files with different VDOS curves (the quick fix keeps those
    # of NCrystal 4.4.6).
    return files()[0], files()[2]

def ma( n ):
    # Data set n (1: measured Cp, 2: smoothed Cp, 4: smoothed entropy) of
    # the ThermoML file of Ma et al. 2013: T (K), value and expanded
    # uncertainty (95%), per mol of ZnO.
    return compare.thermoml( 'ma2013', n )

def ma_s():
    t, S, u = ma( 4 )
    sel = t >= ma_tmin_s
    return t[sel], S[sel], u[sel]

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
    f = matutils.subdir( 'input' ) / fn
    Em, gm, _ = compare.mp_phonon_dos( 2133 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **compare.style( OLD ) )
        ax.plot( 1e3 * E, ph[el] / 1e3, label = NEW, **compare.style( NEW ) )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    lbl = compare.candidate( 'Materials Project mp-2133 (total)' )
    axs[1].plot( 1e3 * Em, gm / 1e3, label = lbl, **compare.style( lbl ) )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( thermo_files(), T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1800 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 400, 600, 1000, 1800 ) ) )
    return dev

def plot_ma( plt ):
    # Cv of the curves against the Cp measured by Ma et al. (log scales),
    # Cv/Cp-1 with the uncertainty of Cp (band), and the harmonic entropy
    # against the smoothed one of the same publication, per mol of atoms.
    T, cp, u = ma( 1 )
    Ts, S, us = ma_s()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ),
                             layout = 'constrained' )
    Tc = np.geomspace( 1.5, 320, 300 )
    for ( lbl, f ), st in zip( thermo_files(),
                               compare.styles( [ OLD, NEW ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / ( cp / 2 ) - 1 ),
                     marker = 'o', ms = 3, label = lbl, **st )
        axs[2].plot( Ts, 100 * ( compare.entropy_file( f, Ts ) / ( S / 2 )
                                 - 1 ), marker = 'o', ms = 3, label = lbl,
                     **st )
    meas = compare.measured( f'{MA} (bulk ZnO, relaxation calorimetry)' )
    axs[0].errorbar( T, cp / 2, u / 2, fmt = 'o', ms = 3,
                     label = f'Cp, {meas}', **compare.style( meas ) )
    axs[1].fill_between( T, -100 * u / cp, 100 * u / cp, color = '0.85',
                         label = f'uncertainty of {MA} (95%)' )
    axs[2].fill_between( Ts, -100 * us / S, 100 * us / S, color = '0.85',
                         label = f'uncertainty of {MA} (95%)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    for ax in axs[1:]:
        ax.set_xscale( 'log' )
        ax.set_ylim( -10, 70 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.set_xlim( 1.5, 320 )
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'ma.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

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

def plot_msd( plt ):
    T = np.linspace( 5, 600, 40 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.2 ), sharey = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( thermo_files(),
                               compare.styles( [ OLD, NEW ] ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, el in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[el] for v in m ], label = lbl, **st )
    for ( lbl, t, u ), mk in zip( ueq, 'os', strict = True ):
        meas = compare.measured( lbl )
        for ax, el in zip( axs, elements, strict = True ):
            ax.errorbar( t, u[el][0], u[el][1], fmt = mk, ms = 4, color = 'k',
                         mfc = 'none', label = meas )
    for ax, el in zip( axs, elements, strict = True ):
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'lower right' )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, the same with the
    # quick fix and the proposed file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', ':', '-' ),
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

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def numbers():
    # Per data file of thermo_files(): Cv/Cp-1 and S/S-1 against the
    # smoothed values of Ma et al. at the temperatures of ma_at, with their
    # relative uncertainties, the mean Cv/Cp-1 over the measured points in
    # the ranges of ma_ranges, and the change of the phonon energies implied
    # by the entropy of Robie and Hemingway (dlnE, positive where the
    # measured entropy is lower) at their temperatures.
    Tm, cpm, um = ma( 2 )
    Tsm, Sm, usm = ma( 4 )
    at = [ int( np.argmin( abs( Tm - t ) ) ) for t in ma_at ]
    ats = [ int( np.argmin( abs( Tsm - t ) ) ) for t in ma_at ]
    t, cp, u = ma( 1 )
    ranges = [ ( t >= lo ) & ( t < hi ) for lo, hi in ma_ranges ]
    out = {}
    for lbl, f in thermo_files():
        r = compare.cv_file( f, t ) / ( cp / 2 ) - 1
        out[lbl] = {
            'cv' : compare.cv_file( f, Tm[at] ) / ( cpm[at] / 2 ) - 1,
            's' : compare.entropy_file( f, Tsm[ats] ) / ( Sm[ats] / 2 ) - 1,
            'raw' : [ r[x].mean() for x in ranges ],
            'dlnE' : ( compare.entropy_file( f, rh_T ) - np.asarray( rh_S )
                       / 2 ) / ( 3 * compare.R ) }
    unc = { 'cv' : um[at] / cpm[at], 's' : usm[ats] / Sm[ats],
            'raw' : [ ( u / cp )[x].mean() for x in ranges ] }
    return out, unc

def cp_minus_cv():
    # Cp - Cv over the smoothed Cp of Ma et al., and Cv/(Cp - (Cp - Cv)) - 1
    # of the curves, at 100, 150, 200 and 298.15K.
    Tm, cpm, _ = ma( 2 )
    at = np.array( [ 100.0, 150.0, 200.0, 298.15 ] )
    c = np.interp( at, Tm, cpm ) / 2
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_tprc )
    d = compare.cp_minus_cv( files()[2][1], at,
                             3e-6 * np.interp( at, ta, al ), bulk_reuss )
    print( f'Cp - Cv (K={bulk_reuss / 1e9:.1f}GPa) over Cp (Ma et al.) at',
           ', '.join( f'{t:g}K {x:.4f} J/(K mol atoms) {100 * x / y:.2f}%'
                      for t, x, y in zip( at, d, c, strict = True ) ) )
    for lbl, f in thermo_files():
        r = compare.cv_file( f, at ) / ( c - d ) - 1
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( at, r, strict = True ) ) )

def validation():
    n, unc = numbers()
    new, old = n[NEW], n[OLD]
    i = { t : k for k, t in enumerate( ma_at ) }
    r = { t : k for k, t in enumerate( rh_T ) }
    fo, f = files()[0][1], files()[2][1]
    m, mo = msd_at( f, 293 ), msd_at( fo, 293 )
    x = np.exp( new['dlnE'][r[298.15]] )
    msc = scaled_msd( f, x, 293 )
    rel = lambda a, b: f'{100 * ( a / b - 1 ):+.0f}%' # noqa: E731
    sowa = ueq[0][2]
    def lst( d, k, ts ):
        # The values of d[k] at the temperatures ts, as "a, b, c and d".
        v = [ pct( d[k][i[t]] ) for t in ts ]
        return ', '.join( v[:-1] ) + ' and ' + v[-1]
    cp_t = ( 10, 20, 50, 100 )
    cp_comment = (
        f'{MA} (relaxation calorimetry on bulk ZnO of 99.99%, uncertainties'
        ' of 95% evaluated by NIST TRC) and Robie and Hemingway 1995 (an'
        f' evaluation). The harmonic Cv of {fn} (phonondb mp-2133) is above'
        f' the measured Cp by {lst( new, "cv", cp_t )} at 10, 20, 50 and'
        f' 100 K (uncertainties {lst( unc, "cv", cp_t )}): its acoustic'
        ' phonons are too soft (Cv can not exceed Cp, so the excess is a'
        ' lower bound of the error). The curves made with OCLIMAX from the'
        ' 2018 version of phonondb mp-2133 are softer still,'
        f' {lst( old, "cv", cp_t )} above. Above about 50 K the two differ'
        ' by less than the uncertainty of the measurements, and from about'
        ' 200 K both are within it (thermal expansion and anharmonicity'
        ' raise Cp above Cv:'
        f' {spct( new["cv"][i[298.15]] )} and {spct( old["cv"][i[298.15]] )}'
        ' at 298.15 K), so only below about 50 K does the heat capacity'
        ' tell them apart. The plot ends with the measurements, at 310 K.' )
    s_t = ( 20, 50, 100, 298.15 )
    s_comment = (
        f'{MA} (smoothed, from {ma_tmin_s:g} K, uncertainties of 95%'
        ' evaluated by NIST TRC, the publication gives 0.9% at 298.15 K) and'
        f' Robie and Hemingway 1995. The harmonic entropy of {fn} is'
        f' {lst( new, "s", s_t )} above that of {MA} at 20, 50, 100 and'
        f' 298.15 K (uncertainties {lst( unc, "s", s_t )}), that of the'
        ' curves made with OCLIMAX from the 2018 version of phonondb'
        f' mp-2133 {lst( old, "s", s_t )}. Robie and Hemingway agree at'
        ' 298.15 K (43.20 against 43.09 J/(K mol ZnO)). At higher'
        ' temperatures the phonons soften with thermal expansion: the'
        ' entropy of Robie and Hemingway implies phonon energies'
        f' {pct( new["dlnE"][r[1000]] )} above those of {fn} at 1000 K and'
        f' {pct( new["dlnE"][r[1800]] )} below at 1800 K.' )
    vdos_reason = (
        'No measured phonon spectrum of ZnO is among the data used. The mean'
        f' squared displacements of {fn} at 293 K are {m["Zn"]:.4f} (Zn) and'
        f' {m["O"]:.4f} Aa^2 (O), those of the curves made with OCLIMAX from'
        f' the 2018 version of phonondb mp-2133 {mo["Zn"]:.4f} and'
        f' {mo["O"]:.4f} Aa^2.' )
    def msd_comment( el ):
        u, du = sowa[el]
        us, dus = ueq[1][2][el]
        return (
            f'Ueq of {el} from the anisotropic displacements of Sowa and'
            ' Ahsbahs 2006 (single crystal X-ray diffraction at 293 K):'
            f' {u:.4f}({1e4 * du:.0f}) Aa^2. {fn} gives {m[el]:.4f} Aa^2 at'
            f' 293 K ({rel( m[el], u )}), the curves made with OCLIMAX from'
            f' the 2018 version of phonondb mp-2133 {mo[el]:.4f} Aa^2'
            f' ({rel( mo[el], u )}). With all phonon energies of {fn} scaled'
            f' by {x:.3f}, to match the entropy at 298.15 K, it would be'
            f' {msc[el]:.4f} Aa^2. Shown on request: Uiso of Schreyer et al.'
            ' 2014 (Rietveld refinement of X-ray diffraction on a powder'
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
# of Ma et al. 2013 and Robie and Hemingway 1995 and the displacements of Zn
# and O from X-ray diffraction.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 310

[[plot.data]]
literature = "ma2013_zno"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zno"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = {ma_tmin_s:g}
xmax = 1800

[[plot.data]]
literature = "ma2013_zno_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zno_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Ma et al. 2013, Robie and Hemingway
    # 1995, Sowa and Ahsbahs 2006 and Schreyer et al. 2014.
    compare.export_validation( fn, validation() )
    mref = ref( [ 'C.Ma', 'Q.Shi', 'B.F.Woodfield', 'A.Navrotsky' ], 'Low'
                ' temperature heat capacity of bulk and nanophase ZnO and'
                ' Zn1-xCoxO wurtzite phases', 'The Journal of Chemical'
                ' Thermodynamics 60 (2013) 191-196', 2013,
                '10.1016/j.jct.2013.01.004' )
    src = ( ' of bulk zincite (hexagonal ZnO, commercial, 99.99% as stated'
            ' by the supplier) per mol of ZnO, measured by relaxation'
            ' calorimetry (PPMS), from the ThermoML file of the publication'
            ' in the ThermoML archive of NIST TRC'
            ' (https://trc.nist.gov/ThermoML/10.1016/j.jct.2013.01.004.json),'
            ' with the expanded uncertainties (95%) evaluated there.' )
    T, cp, u = ma( 1 )
    compare.export_literature(
        'ma2013_zno', mref, 'Heat capacity Cp' + src + ' All measured'
        f' points (data set 1), from {T[0]:g} to {T[-1]:g} K.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
                             'cp_err_J_per_K_mol' : u } ],
        stated_at = 'https://www.nist.gov/open/license' )
    Ts, S, us = ma_s()
    compare.export_literature(
        'ma2013_zno_entropy', mref, 'Entropy' + src + ' The smoothed values'
        f' (data set 4) from {Ts[0]:g} K, in the measured range (1.9 to'
        ' 303 K): below, they are below 0.001 J/(K mol) with relative'
        ' uncertainties up to 100%.', 'entropy',
        [ { 'temperatures_K' : Ts, 's_J_per_K_mol' : S,
            's_err_J_per_K_mol' : us } ],
        stated_at = 'https://www.nist.gov/open/license' )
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
    Tm, cpm, _ = ma( 2 )
    r = [ ( t, compare.cv( Em, gm, t ) / ( c / 2 ) - 1 )
          for t, c in zip( Tm, cpm, strict = True ) if t in ma_at ]
    print( 'mp-2133 (total), Cv/Cp-1 against the smoothed Cp of Ma et al.: '
           + ', '.join( f'{t:g} K {spct( x )}' for t, x in r ) )
    for el in elements:
        for lbl, f in thermo_files():
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    n, unc = numbers()
    for lbl, f in thermo_files():
        d = n[lbl]
        print( f'{lbl}, against {MA} (smoothed):' )
        for k, t in enumerate( ma_at ):
            print( f'  {t:g} K: Cv/Cp-1 {spct( d["cv"][k] )} (uncertainty'
                   f' {pct( unc["cv"][k] )}), S/S-1 {spct( d["s"][k] )}'
                   f' ({pct( unc["s"][k] )})' )
        print( '  mean Cv/Cp-1 over the measured points: ' + ', '.join(
            f'{lo:g}-{hi:g} K {spct( x )} ({pct( e )})' for ( lo, hi ), x, e
            in zip( ma_ranges, d['raw'], unc['raw'], strict = True ) ) )
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms) (Robie and'
               ' Hemingway 21.60, Ma et al. 21.545)' )
        x = np.exp( dev[lbl][1][0] )
        m = scaled_msd( f, x, 293.15 )
        print( f'  with energies scaled by {x:.3f} (entropy of Robie and'
               ' Hemingway at 298.15K), msd at 293.15K [Aa^2]: '
               + ', '.join( f'{k} {v:.5f}' for k, v in m.items() ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    dev = plot_thermo()
    plot_ma( plt )
    cp_minus_cv()
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary( dev )

if __name__ == '__main__':
    main()
