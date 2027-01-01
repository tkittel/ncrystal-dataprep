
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


"""Comparisons of data files with measurements: heat capacity and entropy
(NIST-JANAF, publications) and total cross sections (EXFOR), from files
fetched into input/."""

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from . import checks, matutils, paths, plots

R = 8.314462618 # J/(K mol)
KB = 8.617333262e-5 # eV/K

def debye_vdos( th ):
    # VDOS of the Debye model with Debye temperature th, normalised.
    E = np.linspace( 0.0, KB * th, 2001 )
    return E, 3 * E**2 / E[-1]**3

def full_vdos( f, element = None ):
    # VDOS of an element in a data file from E=0 (as E^2 below the grid, as
    # in NCrystal), normalised. For vdosdebye, that of the Debye model.
    info = NC.createInfo( str( f ) )
    di = next( d for d in info.dyninfos
               if element in ( None, d.atomData.displayLabel() ) )
    if isinstance( di, NC.Info.DI_VDOSDebye ):
        return debye_vdos( di.debyeTemperature() )
    return full_curve( di.vdosOrigEgrid(), di.vdosOrigDensity() )

def full_curve( egrid, density ):
    # A VDOS curve as in a data file (egrid (emin,emax), density) from E=0
    # (as E^2 below emin, as in NCrystal), normalised.
    e0, e1 = egrid
    d = np.asarray( density )
    eg = np.linspace( e0, e1, len( d ) )
    # Geometric steps below emin, so that the chords of the E^2 law stay
    # within about 1e-4 of it down to 1e-4 emin.
    lo = np.concatenate( ( [ 0.0 ], e0 * np.geomspace( 1e-4, 1.0, 400,
                                                       endpoint = False ) ) )
    E = np.concatenate( ( lo, eg ) )
    g = np.concatenate( ( d[0] * ( lo / e0 )**2, d ) )
    return E, g / np.trapezoid( g, E )

def _fine( E, g, T ):
    # The VDOS curve (linear between its points, as in NCrystal) on its own
    # points and a grid of step kT/20 up to 80kT, so that the Bose weights
    # of integrals at temperature T are sampled finely at any T.
    h = KB * T / 20
    Ef = np.union1d( E, np.arange( E[0], min( E[-1], 80 * KB * T ), h ) )
    return Ef, np.interp( Ef, E, g )

def cv( E, g, T ):
    # Harmonic heat capacity per mole of atoms (J/(K mol)) of a VDOS.
    E, g = _fine( E, g, T )
    x = E[1:] / ( KB * T )
    w = x**2 * np.exp( -x ) / ( -np.expm1( -x ) )**2
    return 3 * R * np.trapezoid( np.concatenate( ( [ 1.0 ], w ) ) * g, E )

def entropy( E, g, T ):
    # Harmonic entropy per mol of atoms (J/(K mol)) of a VDOS.
    E, g = _fine( E, g, T )
    x = E[1:] / ( KB * T )
    s = x / np.expm1( x ) - np.log( -np.expm1( -x ) )
    return 3 * R * np.trapezoid( np.concatenate( ( [ 0.0 ], s ) ) * g, E )

def softening( E, g, T, S, gamma = 0.0 ):
    # Relative change of the phonon energies of a VDOS at temperatures T from
    # measured entropies S (J/(K mol atoms), electronic part gamma*T removed):
    # the factor 1 + f by which all its energies must be scaled for its
    # harmonic entropy to equal S (scaling E by 1 + f is T divided by 1 + f).
    # NaN where S is not finite.
    T = np.asarray( T, dtype = float )
    sm = np.asarray( S ) - gamma * T
    return np.array( [ brentq( lambda f, t = t, s = s:
                               entropy( E, g, t / ( 1 + f ) ) - s, -0.7, 2.0 )
                       if np.isfinite( s ) else np.nan
                       for t, s in zip( T, sm, strict = True ) ] )

def debye_from_entropy( T, S, gamma = 0.0 ):
    # Debye temperatures of the Debye models with the measured entropies S
    # (J/(K mol atoms), electronic part gamma*T removed) at temperatures T.
    return np.array( [ brentq( lambda th, t = t, s = s:
                               entropy( *debye_vdos( th ), t ) - s, 5, 5000 )
                       for t, s in zip( T, np.asarray( S ) - gamma
                                        * np.asarray( T ), strict = True ) ] )

def debye_from_cv( T, C ):
    # Debye temperatures (20 to 3000K) of the Debye models with the heat
    # capacities C (J/(K mol atoms)) at temperatures T.
    return np.array( [ brentq( lambda th, t = t, c = c:
                               cv( *debye_vdos( th ), t ) - c, 20, 3000 )
                       for t, c in zip( T, C, strict = True ) ] )

def debye_t3( th, natoms = 1 ):
    # Cv/T^3 (J/(K^4 mol)) of the T^3 law of the Debye temperature th at 0K,
    # per mol of formula units of natoms atoms.
    return 12 * np.pi**4 / 5 * R * natoms / th**3

def debye_from_t3( c, natoms = 1 ):
    # Debye temperature at 0K of the T^3 law Cv/T^3 = c (J/(K^4 mol)), per
    # mol of formula units of natoms atoms.
    return ( 12 * np.pi**4 / 5 * R * natoms / c )**( 1 / 3 )

def theta0( E, g ):
    # Debye temperature at 0K of a VDOS (as NCrystal extends it, E^2 below
    # its grid, e.g. from full_vdos), from its Cv/T^3 at 1K.
    return debye_from_t3( cv( E, g, 1.0 ) )

def theta0_e2( f ):
    # Debye temperature at 0K of the VDOS of a data file with one element:
    # that of the E^2 law which NCrystal uses below the first point of the
    # curve.
    info = NC.createInfo( str( f ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    E, g = full_vdos( f )
    return ( 3 * e0**2 / np.interp( e0, E, g ) )**( 1 / 3 ) / KB

def elastic_cubic( c11, c12, c44 ):
    # Elastic constants (6x6, Voigt notation) of a cubic crystal.
    c = np.diag( [ c11, c11, c11, c44, c44, c44 ] ).astype( float )
    c[:3, :3] += c12 * ( 1 - np.eye( 3 ) )
    return c

def elastic_hexagonal( c11, c12, c13, c33, c44 ):
    # Elastic constants (6x6, Voigt notation) of a hexagonal crystal (z
    # along c).
    c = np.diag( [ c11, c11, c33, c44, c44, ( c11 - c12 ) / 2 ] )
    c[0, 1] = c[1, 0] = c12
    c[0, 2] = c[2, 0] = c[1, 2] = c[2, 1] = c13
    return c

def christoffel( c, rho, n ):
    # Sound velocities (ascending) along unit vectors n (cartesian, shape
    # (..., 3)) of a crystal with elastic constants c (6x6, Voigt notation,
    # e.g. elastic_cubic) and density rho: m/s for Pa and kg/m^3.
    voigt = ( 0, 5, 4, 5, 1, 3, 4, 3, 2 )
    t = np.asarray( c, float )[np.ix_( voigt, voigt )].reshape( 3, 3, 3, 3 )
    g = np.einsum( 'ijkl,...j,...l->...ik', t, n, n )
    return np.sqrt( np.linalg.eigvalsh( g ) / rho )

def sphere_directions( n ):
    # n unit vectors spread evenly over the sphere (Fibonacci lattice).
    i = np.arange( n ) + 0.5
    phi, th = np.arccos( 1 - 2 * i / n ), np.pi * ( 1 + 5**0.5 ) * i
    return np.stack( [ np.cos( th ) * np.sin( phi ),
                       np.sin( th ) * np.sin( phi ), np.cos( phi ) ], 1 )

def random_directions( n, seed = 1 ):
    # n random unit vectors (isotropic), from the numpy generator of seed.
    d = np.random.default_rng( seed ).normal( size = ( n, 3 ) )
    return d / np.linalg.norm( d, axis = 1 )[:, None]

def debye_from_sound( v, natoms ):
    # Debye temperature (K) at 0K of the sound velocities v (m/s, those of
    # all branches in directions spread evenly over the sphere, e.g. from
    # christoffel) of a crystal with natoms atoms per m^3: the mean of v^-3
    # gives that of the T^3 law.
    return float( 1.054571817e-34 / 1.380649e-23
                  * ( 6 * np.pi**2 * natoms )**( 1 / 3 )
                  * np.mean( np.asarray( v, float )**-3.0 )**( -1 / 3 ) )

def scaled_msd( f, T, s ):
    # msd (Aa^2) of a data file with a single element at temperatures T, with
    # the phonon energies (VDOS grid or Debye temperature) scaled by s (one
    # factor per temperature, e.g. 1 + the softening).
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    el = di.atomData.displayLabel()
    out = []
    for t, x in zip( T, s, strict = True ):
        c = NC.NCMATComposer( str( f ) )
        if isinstance( di, NC.Info.DI_VDOSDebye ):
            c.set_dyninfo_debyetemp( el, x * di.debyeTemperature() )
        else:
            e0, e1 = di.vdosOrigEgrid()
            c.set_dyninfo_vdos( el, ( x * e0, x * e1 ), di.vdosOrigDensity() )
        out.append( NC.directMultiCreate( c.create_ncmat(), f'temp={t}K'
                                         ).info.atominfos[0].msd )
    return np.array( out )

def janaf( table, tmin = 0.0, tmax = None ):
    # Temperatures, Cp and S of the crystal from a NIST-JANAF table in input/
    # (rows without values skipped), up to the melting point (excluded), or
    # from tmin to tmax: tables of one phase go on with metastable values.
    rows = []
    for line in ( matutils.subdir( 'input' ) / f'janaf_{table}.txt'
                 ).read_text().splitlines()[3:]:
        if tmax is None and 'LIQUID' in line:
            break
        p = line.split( '\t' )
        if p[1].strip() and tmin <= float( p[0] ) <= ( tmax or np.inf ):
            rows.append( ( float( p[0] ), float( p[1] ), float( p[2] ) ) )
    return np.array( rows ).T

def mono21( filename, mass ):
    # T (K), Cp (J/(K mol)) and H - H0 (J/mol) of a table of R. J. Corruccini
    # and J. J. Gniewek, NBS Monograph 21 (1960), Table 4, transcribed per
    # gram into input/<filename> (columns "T (K)", "Cp (J/(g K))" and
    # "H-H0 (J/g)", comment lines first), with the molar mass (g/mol).
    lines = ( matutils.subdir( 'input' ) / filename ).read_text().splitlines()
    rows = list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )
    T, cp, h = ( np.array( [ float( r[k] ) for r in rows ] ) for k in
                 ( 'T (K)', 'Cp (J/(g K))', 'H-H0 (J/g)' ) )
    return T, mass * cp, mass * h

def mono21_check( T, cp, h ):
    # Printed: Cp of a table of NBS Monograph 21 (as from mono21) integrated
    # in T (monotone cubic interpolation) against its H - H0, at 20, 50, 100
    # and 300K: a check of the transcription.
    f = PchipInterpolator( T, cp )
    tt = np.linspace( T[0], T[-1], 30001 )
    hc = h[0] + cumulative_trapezoid( f( tt ), tt, initial = 0 )
    print( 'Corruccini and Gniewek: Cp integrated against H - H0 at', ' '.join(
        f'{t:g}K {100 * ( np.interp( t, tt, hc ) / v - 1 ):+.1f}%'
        for t, v in zip( T, h, strict = True ) if t in ( 20, 50, 100, 300 ) ) )

def entropy_of_cp( T, c ):
    # Entropy (J/(K mol)) of a measured heat capacity c at temperatures T
    # (rows of a table, e.g. Cp less gamma T), as a function of T: c/T
    # integrated from T[0] (monotone cubic interpolation of c in ln T, and
    # integration in ln T), plus c/3 at T[0] (a T^3 law below).
    f = PchipInterpolator( np.log( T ), c )
    x = np.linspace( np.log( T[0] ), np.log( T[-1] ), 20001 )
    s = c[0] / 3 + cumulative_trapezoid( f( x ), x, initial = 0 )
    return lambda t: np.interp( np.log( t ), x, s )

def thermoml( name, n ):
    # Data set n of input/<name>_thermoml.json (fetch.thermoml), of one
    # compound: T (K), value and its expanded uncertainty (95%), in the units
    # of the file (e.g. J/(K mol) of the formula).
    d = json.loads( ( matutils.subdir( 'input' )
                      / f'{name}_thermoml.json' ).read_text() )
    p = next( p for p in d['PureOrMixtureData']
              if p['nPureOrMixtureDataNumber'] == n )
    assert len( p['Component'] ) == 1, f'{name}: data set {n} is a mixture'
    return np.array( [ ( v['VariableValue'][0]['nVarValue'],
                         v['PropertyValue'][0]['nPropValue'],
                         v['PropertyValue'][0]['CombinedUncertainty']
                         ['nCombExpandUncertValue'] )
                       for v in p['NumValues'] ] ).T

def molar_volume( f ):
    # Volume (m^3) per mol of atoms of the cell of a data file.
    s = NC.createInfo( str( f ) ).structure_info
    return 1e-30 * s['volume'] / s['n_positions'] * 6.02214076e23

def cp_minus_cv( f, T, beta, bulk ):
    # Cp - Cv = T V beta^2 K (J/(K mol atoms)) at temperatures T, with the
    # volume expansion coefficient beta (1/K, 3 alpha for cubic crystals and
    # mean linear expansions), the bulk modulus K (Pa) and V per mol of atoms
    # of the cell of data file f.
    return np.asarray( T ) * molar_volume( f ) * beta**2 * bulk

def in_ranges( T, ranges, closed = False ):
    # Masks of the temperatures T (rows of a table) in each of ranges (lo,
    # hi): lo <= T < hi (with the last row of T where hi is that row), or lo
    # <= T <= hi if closed. E.g. for the mean Cv/Cp - 1 in each range.
    T = np.asarray( T )
    if closed:
        return [ ( lo <= T ) & ( hi >= T ) for lo, hi in ranges ]
    return [ ( lo <= T ) & ( ( hi > T ) | ( hi == T[-1] ) )
             for lo, hi in ranges ]

# Energy units of EXFOR, in eV (MEV is MeV).
EXFOR_EV = { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MICRO-EV' : 1e-6, 'KEV' : 1e3,
             'MEV' : 1e6 }

def _exfor_raw( subentry ):
    return json.loads( ( matutils.subdir( 'input' )
                         / f'exfor_{subentry}.json' ).read_text() )

def exfor( subentry ):
    # Energies (eV), values and all columns of an EXFOR subentry in input/,
    # with values of its common data (e.g. TEMP). Energies from EN, from
    # bins (EN-MIN and EN-MAX, at their geometric mean), from wavelengths
    # (WVE-LN) or from one energy in the common data. Values from DATA, or
    # where it is not in barn and another column is (e.g. transmissions
    # and cross sections), from the first DATA column in barn.
    raw = _exfor_raw( subentry )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    units = dict( zip( d['heads'], d['units'], strict = True ) )
    common = {}
    for c in raw.get( 'common', [] ):
        for h, u, v in zip( c['heads'], c['units'], c['data'],
                            strict = True ):
            common.setdefault( h, ( u, v[0] ) )
    ks = [ h for h in d['heads'] if h.startswith( 'DATA' ) and 'ERR' not in h ]
    k = 'DATA' if 'DATA' in cols else ks[0]
    if units[k] != 'B':
        k = next( ( h for h in ks if units[h] == 'B' ), k )
    n = len( cols[k] )
    def ev( h ):
        return np.asarray( cols[h], dtype = float ) * EXFOR_EV[ units[h] ]
    if 'EN' in cols:
        E = ev( 'EN' )
    elif 'EN-MIN' in cols and 'EN-MAX' in cols:
        E = np.sqrt( ev( 'EN-MIN' ) * ev( 'EN-MAX' ) )
    elif 'WVE-LN' in cols:
        f = { 'ANGSTROM' : 1.0, 'NM' : 10.0 }[ units['WVE-LN'] ]
        E = NC.wl2ekin( np.asarray( cols['WVE-LN'], dtype = float ) * f )
    else:
        u, v = common['EN']
        E = np.full( n, v * EXFOR_EV[u] )
    for h, ( _, v ) in common.items():
        cols.setdefault( h, v )
    return E, np.asarray( cols[k] ), cols

def exfor_temperature( subentry, default = 293.15 ):
    # Temperature (K) in the common data of an EXFOR subentry in input/
    # (TEMP in K or DEG-C), or default.
    for c in _exfor_raw( subentry ).get( 'common', [] ):
        for h, u, v in zip( c['heads'], c['units'], c['data'],
                            strict = True ):
            if h == 'TEMP':
                return v[0] + ( 273.15 if u == 'DEG-C' else 0.0 )
    return default

def mp_phonon_dos( mpid ):
    # Total phonon DOS of a Materials Project entry in input/ (from
    # fetch.mp_phonon_dos): energies (eV, from 0), density normalised per eV,
    # and the lattice parameter a of the cell it was calculated for.
    d = json.loads( ( matutils.subdir( 'input' )
                      / f'mp-{mpid}_phonon_dos.json' ).read_text() )
    E = np.asarray( d['frequencies_THz'] ) * 4.135667696e-3
    g = np.asarray( d['densities'] )
    E, g = E[E >= 0], g[E >= 0]
    return E, g / np.trapezoid( g, E ), d['conventional_a']

def total_xs( m, wl ):
    return m.scatter.xsect( wl = wl ) + m.absorption.xsect( wl = wl )

def cv_file( f, T ):
    # Harmonic Cv per mol of atoms of a data file (VDOS of each element,
    # weighted by its fraction), at temperatures T.
    info = NC.createInfo( str( f ) )
    curves = [ ( d.fraction, full_vdos( f, d.atomData.displayLabel() ) )
               for d in info.dyninfos ]
    return np.array( [ sum( w * cv( E, g, t ) for w, ( E, g ) in curves )
                       for t in T ] )

def entropy_file( f, T ):
    # Harmonic entropy per mol of atoms of a data file, at temperatures T.
    info = NC.createInfo( str( f ) )
    curves = [ ( d.fraction, full_vdos( f, d.atomData.displayLabel() ) )
               for d in info.dyninfos ]
    return np.array( [ sum( w * entropy( E, g, t ) for w, ( E, g ) in curves )
                       for t in T ] )

def neutron_weighted( curves, fractions, E, fwhm ):
    # Neutron-weighted DOS (sum of fraction * sigma_scat/M * g, as measured
    # DOS are usually given) at energies E (meV) of VDOS curves
    # {element: (E in eV, density)}, each normalised, broadened by a
    # Gaussian of fwhm (meV) as an instrument resolution.
    E = np.asarray( E, dtype = float )
    tot = np.zeros_like( E )
    for el, ( x_eV, g_raw ) in curves.items():
        ad = NC.atomDB( el )
        x = 1e3 * np.asarray( x_eV, dtype = float )
        g = np.asarray( g_raw, dtype = float ) / np.trapezoid( g_raw, x )
        tot += ( fractions[el] * ad.scatteringXS() / ad.averageMassAMU()
                 * np.interp( E, x, g, left = 0.0, right = 0.0 ) )
    s = fwhm / 2.3548
    k = np.exp( -0.5 * ( ( E[:,None] - E[None,:] ) / s ) ** 2 )
    return k @ tot

# Labels of VDOS curves in plots, so that the curve of the released file,
# the one proposed for it and the alternatives are always clear: old(...)
# (labelled with the NCrystal version), proposed(...) and candidate(...),
# drawn with style(label), and measured(...) for data points.
def old( desc ):
    return f'NCrystal {matutils.release_version()} stdlib: {desc}'

def proposed( desc ):
    return f'PROPOSED: {desc}'

def candidate( desc ):
    return f'alternative: {desc}'

def measured( desc ):
    return f'MEASURED: {desc}'

def style( label, i = 0 ):
    # Plot keywords for a label of old() (thick grey), proposed() (thick red),
    # the i-th candidate() (thin, dashed) or measured() (black). Thin for
    # other labels.
    if label.startswith( 'NCrystal ' ) and ' stdlib: ' in label:
        return { 'color' : '0.55', 'lw' : 2.0 }
    if label.startswith( 'PROPOSED: ' ):
        return { 'color' : 'C3', 'lw' : 1.6 }
    if label.startswith( 'alternative: ' ):
        return { 'color' : ( 'C0', 'C2', 'C1', 'C4' )[i % 4], 'lw' : 1,
                 'ls' : '--' }
    if label.startswith( 'MEASURED' ):
        return { 'color' : 'k', 'lw' : 1 }
    return { 'lw' : 1 }

def styles( labels ):
    # style() for each of the labels, candidates numbered in order.
    out, i = [], 0
    for lbl in labels:
        out.append( style( lbl, i ) )
        i += lbl.startswith( 'alternative: ' )
    return out

def softening_file( f, T, S ):
    # Relative change of the phonon energies of a data file at temperatures
    # T from measured entropies S (J/(K mol atoms)), as softening: the factor
    # 1 + x by which all its energies must be scaled for its harmonic entropy
    # to equal S. NaN where S is not finite.
    info = NC.createInfo( str( f ) )
    curves = [ ( d.fraction, full_vdos( f, d.atomData.displayLabel() ) )
               for d in info.dyninfos ]
    def ent( t ):
        return sum( w * entropy( E, g, t ) for w, ( E, g ) in curves )
    return np.array( [ brentq( lambda x, t = t, s = s:
                               ent( t / ( 1 + x ) ) - s, -0.7, 2.0 )
                       if np.isfinite( s ) else np.nan
                       for t, s in zip( np.asarray( T, float ),
                                        np.asarray( S, float ),
                                        strict = True ) ] )

def plot_thermo( files, T, cp, S, src, tplot, name = 'thermo.svg' ):
    # Cv of data files (list of (label,path)) against measured Cp, and the
    # relative change of the energies of their phonons implied by the
    # measured entropy S (softening_file), all per mol of atoms at
    # temperatures T, up to tplot. src: label of the measurements. Returns
    # {label: (Cv/Cp-1, relative energy change)}.
    plt = plots.plt()
    T, cp, S = ( np.asarray( x, dtype = float ) for x in ( T, cp, S ) )
    Tc = np.linspace( 5, tplot, 300 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    out = {}
    for ( lbl, f ), st in zip( files, styles( [ lb for lb, _ in files ] ),
                               strict = True ):
        d = ( cv_file( f, T ) / cp - 1,
              softening_file( f, T, S ) )
        out[lbl] = d
        axs[0].plot( Tc, cv_file( f, Tc ), label = f'Cv, {lbl}', **st )
        axs[1].plot( T, d[0], marker = 'o', ms = 3, label = lbl, **st )
        axs[2].plot( T, 100 * d[1], marker = 'o', ms = 3, label = lbl, **st )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {src}' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, tplot )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, name )
    return out

def plot_cv( files, table, tplot, natoms = 1, name = 'heatcapacity.svg',
             tmin = 0.0, tmax = None ):
    # Cv of the VDOS of data files (list of (label,path)) against Cp of a
    # NIST-JANAF table (rows as in janaf), per mol of atoms (natoms: atoms per
    # formula unit of the table), up to tplot. Returns Cv/Cp-1 per file at
    # the temperatures of the table.
    plt = plots.plt()
    T = np.linspace( 5, tplot, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    Tj, cpj, _ = janaf( table, tmin, tmax )
    cpj = cpj / natoms
    out = {}
    for lbl, f in files:
        c = cv_file( f, T )
        out[lbl] = cv_file( f, Tj ) / cpj - 1
        axs[0].plot( T, c, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( Tj, out[lbl], 'o-', ms = 3, lw = 1, label = lbl )
    axs[0].plot( Tj, cpj, 'ko', ms = 3, label = 'Cp, NIST-JANAF' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].legend( frameon = False, fontsize = 8 )
    plots.save( fig, name )
    return Tj, out

def _fmt_json( obj, indent = '' ):
    # JSON as in ncrystal-datalib: one line per key, lists of numbers or
    # texts on one line.
    sub = indent + ' '
    if isinstance( obj, dict ) and obj:
        return '{\n' + ',\n'.join( f'{sub}{json.dumps(k)}: {_fmt_json(v,sub)}'
                                    for k, v in obj.items() ) + f'\n{indent}}}'
    if isinstance( obj, list ) and any( isinstance( e, ( dict, list ) )
                                        for e in obj ):
        return '[\n' + ',\n'.join( sub + _fmt_json( e, sub )
                                    for e in obj ) + f'\n{indent}]'
    return json.dumps( obj, ensure_ascii = False )

def _proposal_data( topic, name, obj ):
    # Writes data for a proposal in proposals/ (delivered to ncrystal-datalib
    # as docs/dataprep_proposals/data/<topic>/<name>.json).
    d = matutils.subdir( 'results' ) / 'datalib' / 'docs' / \
        'dataprep_proposals' / 'data' / topic
    d.mkdir( parents = True, exist_ok = True )
    ( d / f'{name}.json' ).write_text( _fmt_json( obj ) + '\n' )
    print( f'Wrote {d / name}.json' )

def _datalib( *parts ):
    # Directory results/datalib/<parts> (created), as in ncrystal-datalib.
    d = matutils.subdir( 'results' ).joinpath( 'datalib', *parts )
    d.mkdir( parents = True, exist_ok = True )
    return d

def export_literature( ident, reference, origin, quantity, series, *,
                       calculated = False, internal_note = None,
                       terms = 'publication-values', stated_at = None ):
    # Data from a publication for validation plots in ncrystal-datalib
    # (3rdparty/literature/<ident>.json, format in its literature.py):
    # reference (authors, title, publication, year, doi or url), what was
    # measured or calculated and how (origin), quantity and series (values
    # as published, in the units of the quantity). stated_at: where the
    # licence is stated (licence_stated_at), given exactly when the terms
    # are a licence (checks.LICENCES), as ncrystal-datalib requires.
    if ( terms in checks.LICENCES ) != bool( stated_at ):
        raise ValueError( f'{ident}: stated_at is needed for a licence as'
                          f' terms, and only then (terms {terms!r})' )
    obj = { 'id' : ident, 'reference' : reference, 'origin' : origin,
            'terms' : terms }
    if stated_at:
        obj['licence_stated_at'] = stated_at
    if internal_note:
        obj['internal_note'] = internal_note
    obj['quantity'] = quantity
    if calculated:
        obj['calculated'] = True
    obj['series'] = [ { k : _plain( v ) if hasattr( v, '__len__' )
                        and not isinstance( v, str ) else v
                        for k, v in s.items() } for s in series ]
    f = _datalib( '3rdparty', 'literature' ) / f'{ident}.json'
    f.write_text( _fmt_json( obj ) + '\n' )
    print( 'Wrote', paths.rel( f ) )

def export_validation( filename, text ):
    # Writes validation/<name>.toml for ncrystal-datalib (text: its plots
    # etc.), with the summary of results/summary.md at the top if there is
    # one (one or two paragraphs, at most 1000 characters).
    f = matutils.subdir( 'results' ) / 'summary.md'
    if f.exists():
        paras = [ ' '.join( p.split() ) for p in f.read_text().split( '\n\n' )
                  if p.strip() ]
        s = '\n\n'.join( paras )
        if len( paras ) > 2 or len( s ) > 1000 or '"""' in s:
            raise SystemExit( f'{f}: at most two paragraphs and 1000'
                              f' characters (has {len( paras )} and'
                              f' {len( s )})' )
        v = '.'.join( NC.__version__.split( '.' )[:3] )
        text = ( f'summary = """\n{s}\n"""\nsummary_ncrystal = "{v}"\n\n'
                 + text )
    out = _datalib( 'validation' ) / filename.replace( '.ncmat', '.toml' )
    out.write_text( text )
    print( 'Wrote', paths.rel( out ) )

def export_datafile( filename ):
    # Copies a data file in output/ to validation/datafiles/ of
    # ncrystal-datalib, for [[datafile]] in validation plots.
    src = matutils.subdir( 'output' ) / filename
    f = _datalib( 'validation', 'datafiles' ) / filename
    f.write_text( src.read_text() )
    print( 'Wrote', paths.rel( f ) )

def export_janaf( table, natoms = 1, formula = None, note = None,
                  tmin = 0.0, tmax = None ):
    # Cp of the crystal from a NIST-JANAF table (rows as in janaf), per mol
    # of atoms (natoms: atoms per formula unit of the table), with its
    # provenance (and note), for proposals/heat_capacity.md.
    prov = json.loads( ( matutils.subdir( 'input' ) / 'provenance.json'
                         ).read_text() )[ f'janaf_{table}.txt' ]
    T, cp, _ = janaf( table, tmin, tmax )
    extra = {}
    if note:
        extra['note'] = note
    elif natoms != 1:
        extra['note'] = ( f'Cp of crystalline {formula} per mol of atoms (the '
                          f'values of the table, per mol of {formula}, '
                          f'divided by {natoms})' )
    _proposal_data( 'heat_capacity', table, {
        'id' : table, **prov, **extra, 'temperature_K' : T.tolist(),
        'cp_J_per_mol_K' : [ round( x / natoms, 4 ) for x in cp ] } )

def export_cp( ident, T, cp, **meta ):
    # Cp of the crystal (J/(K mol of atoms)) from a publication, for
    # proposals/heat_capacity.md. meta: origin, url, doi, terms, note, ...
    _proposal_data( 'heat_capacity', ident, {
        'id' : ident, **meta, 'temperature_K' : _plain( T ),
        'cp_J_per_mol_K' : _plain( cp ) } )

def _plain( v ):
    # Numbers as given (numpy ones as Python ones), for JSON.
    return [ x.item() if hasattr( x, 'item' ) else x for x in v ]

def export_vdos( stdlib, curves ):
    # VDOS curves to compare with those of a stdlib file, for
    # proposals/vdos_comparison.md. curves: dicts with label, element,
    # origin, energy_eV and density (normalised here, 4 digits).
    out = []
    for c in curves:
        E, g = np.asarray( c['energy_eV'] ), np.asarray( c['density'] )
        g = g / np.trapezoid( g, E )
        out.append( { **c, 'energy_eV' : [ float( f'{x:.6g}' ) for x in E ],
                      'density' : [ float( f'{x:.4g}' ) for x in g ] } )
    _proposal_data( 'vdos', stdlib.removesuffix( '.ncmat' ),
                    { 'stdlib' : stdlib, 'curves' : out } )

def lattice( info ):
    # Lattice vectors (columns, Aa) of the cell of an NCrystal Info: a along
    # x, b in the xy plane.
    si = info.structure_info
    a, b, c = si['a'], si['b'], si['c']
    al, be, ga = np.radians( [ si['alpha'], si['beta'], si['gamma'] ] )
    cx = c * np.cos( be )
    cy = c * ( np.cos( al ) - np.cos( be ) * np.cos( ga ) ) / np.sin( ga )
    return np.array( [ [ a, 0.0, 0.0 ],
                       [ b * np.cos( ga ), b * np.sin( ga ), 0.0 ],
                       [ cx, cy, np.sqrt( c * c - cx * cx - cy * cy ) ] ] ).T

def neighbours( info, el1, el2, n ):
    # Distances (Aa) from each atom of element el1 in an NCrystal Info to its
    # n nearest atoms of element el2 (one sorted row per atom of el1). Labels
    # of the CIF loader like "O(a)" count as "O".
    A = lattice( info )
    pos = {}
    for ai in info.atominfos:
        pos.setdefault( ai.atomData.displayLabel().split( '(' )[0], []
                        ).extend( ai.positions )
    sh = np.array( [ ( i, j, k ) for i in ( -1, 0, 1 ) for j in ( -1, 0, 1 )
                     for k in ( -1, 0, 1 ) ] )
    out = []
    for p in pos[el1]:
        d = np.asarray( pos[el2] )[:, None, :] - np.asarray( p ) + sh
        r = np.linalg.norm( d.reshape( -1, 3 ) @ A.T, axis = 1 )
        out.append( np.sort( r[r > 1e-6] )[:n] )
    return np.array( out )

def check_uij( f, sites, hall_number, dcutoff = 0.6 ):
    # Largest relative deviation of the squared structure factors of a data
    # file at 293.15K (d>dcutoff) from an independent sum over its sites,
    # given as (element, position, uij) in the setting of the file, with the
    # operations of spglib's hall_number. The uij (CIF convention) are scaled
    # to the msd of the element, as NCrystal does (Ueq = msd).
    import spglib
    info = NC.createInfo( f'{f};temp=293.15K;dcutoff={dcutoff}' )
    A = lattice( info )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    ad = { ai.atomData.displayLabel() : ai for ai in info.atominfos }
    sym = spglib.get_symmetry_from_database( hall_number )
    hkl = np.array( [ v for h in info.hklObjects()
                      for v in zip( h.h, h.k, h.l, strict = True ) ] )
    f2 = np.array( [ h.f2 for h in info.hklObjects() for _ in h.h ] )
    F = np.zeros( len( hkl ), dtype = complex )
    for el, pos, u in sites:
        U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                        [ u[4], u[5], u[2] ] ] )
        Uf = N @ U @ N # covariance of fractional displacements
        Uf *= ad[el].msd / ( np.trace( A @ Uf @ A.T ) / 3 )
        b = ad[el].atomData.coherentScatLenFM() / 10
        seen = []
        for R, t in zip( sym['rotations'], sym['translations'],
                         strict = True ):
            p = R @ np.asarray( pos ) + t
            if any( np.allclose( d - np.round( d ), 0, atol = 1e-6 )
                    for d in ( p - s for s in seen ) ):
                continue
            seen.append( p )
            F += b * np.exp( 2j * np.pi * hkl @ p - 2 * np.pi**2
                             * np.einsum( 'ni,ij,nj->n', hkl, R @ Uf @ R.T,
                                          hkl ) )
    return float( np.abs( np.abs( F )**2 / f2 - 1 ).max() ), len( hkl )
