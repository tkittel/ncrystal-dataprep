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
# curves (of the file, of phonondb and of the shell model IV of Verble
# 1967), heat capacity and entropy against NIST-JANAF, msd of H and Li
# against measurements, the phonon dispersion of 7LiD of phonondb and of the
# shell model against that measured by Verble 1967, the spectrum of H at 20.1
# K against that measured by Boronat et al. 2004, and total cross sections
# of the old and new file and of the variants. Also the files for
# ncrystal-datalib: validation plots, the data of NIST-JANAF, of Boronat et
# al. 2004, of Vidal and Vidal-Valat 1986 and of Calder et al. 1962, and the
# variants with the curves of phonondb and of the shell model.

import csv
import json

import NCrystal as NC
import numpy as np
from produce import a, fn, fn_phonondb, fn_shellmodel
from scipy.integrate import cumulative_trapezoid

from ncdataprep import compare, matutils, plots

LBL_FILE = compare.old( 'phonondb 2018, OCLIMAX (Ramic)' )
LBL_PDB = compare.candidate( 'phonondb (PBEsol, NIMS MDR)' )
LBL_SM = compare.candidate( 'shell model IV of Verble 1967 (7LiD, 300 K)' )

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
               / fn_phonondb ),
             ( 'new file, VDOS of the shell model', matutils.subdir( 'output' )
               / fn_shellmodel ) )

def read_curves( key = 'phonondb' ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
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
    Es, sm = read_curves( 'shellmodel' )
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
        ax.plot( 1e3 * Es, sm[el] / 1e3, lw = 1, label = 'shell model IV of'
                 ' Verble 1967 (7LiD, 300 K)' )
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
    lbls = ( LBL_FILE, LBL_PDB, LBL_SM )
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

# ------------------------------------------------- spectrum of H at 20.1 K

# Resolution of TOSCA-II (Gaussian FWHM as a fraction of the energy): 1.6 meV
# at the lower optical peak (Boronat et al. 2004, p. 13), within the 1.3 to
# 2.3% given for the whole range (p. 5).
TOSCA_FWHM = 0.016
# Energies (meV) of the comparison (those of the figure), and the split
# between the lower (TO) and upper (LO) optical band of H (the minimum of
# the measured Z_H between them).
ZH_RANGE = ( 60.0, 156.0 )
ZH_SPLIT = 115.0

def boronat_fig2():
    # Energies (meV) and Z_H (1/meV, normalised to 1 over all energies) of
    # LiH at 20.1 K, Fig. 2 of Boronat et al. 2004 (input/boronat2004_fig2.csv).
    f = matutils.subdir( 'input' ) / 'boronat2004_fig2.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    return ( np.array( [ float( r['energy_meV'] ) for r in rows ] ),
             np.array( [ float( r['Z_H_per_meV'] ) for r in rows ] ) )

def broadened_h( f, fwhm = TOSCA_FWHM ):
    # The VDOS of H of data file f (normalised to 1 over all energies) in
    # 1/meV on a grid of 0.1 meV, broadened by a Gaussian of FWHM fwhm*E.
    E, g = compare.full_vdos( f, 'H' )
    x = np.arange( 0.0, 200.05, 0.1 )
    gi = np.interp( x, 1e3 * E, g / 1e3, left = 0.0, right = 0.0 )
    s = np.maximum( fwhm * x, 0.05 ) / 2.3548
    k = np.exp( -0.5 * ( ( x[:,None] - x[None,:] ) / s[None,:] )**2 ) / (
        s[None,:] * np.sqrt( 2 * np.pi ) )
    return x, k @ gi * 0.1

def zh_stats( e, g ):
    # Area, mean energy, the energies below which 5, 50 and 95% of the area
    # lie, and the peaks of both optical bands of a spectrum of H over
    # ZH_RANGE (energies e in meV).
    m = ( e >= ZH_RANGE[0] ) & ( e <= ZH_RANGE[1] )
    e, g = e[m], g[m]
    c = cumulative_trapezoid( g, e, initial = 0.0 )
    out = { 'area' : c[-1], 'mean' : np.trapezoid( g * e, e ) / c[-1] }
    for p in ( 5, 50, 95 ):
        out[f'{p}%'] = np.interp( p / 100, c / c[-1], e )
    for band, sel in ( ( 'TO', e < ZH_SPLIT ), ( 'LO', e >= ZH_SPLIT ) ):
        out[f'{band} peak'] = e[sel][np.argmax( g[sel] )]
    return out

def zh_numbers():
    # The measured Z_H against the broadened spectra of H of the data files:
    # {label: stats} with the rms difference at the measured energies (also
    # as a fraction of the measured peak).
    Em, Zm = boronat_fig2()
    out = { 'measured' : zh_stats( Em, Zm ) }
    for lbl, f in files()[1:]:
        x, gb = broadened_h( f )
        out[lbl] = zh_stats( x, gb )
        rms = np.sqrt( np.mean( ( np.interp( Em, x, gb ) - Zm )**2 ) )
        out[lbl]['rms'] = rms
        out[lbl]['rms/peak'] = rms / Zm.max()
    for lbl, st in out.items():
        print( f'Z_H of LiH at 20.1 K, {lbl}:', ', '.join(
            f'{k} {v:.4f}' if k in ( 'area', 'rms', 'rms/peak' )
            else f'{k} {v:.1f} meV' for k, v in st.items() ) )
    return out

def plot_h_spectrum( plt ):
    # The measured Z_H of Boronat et al. 2004 against the spectra of H of the
    # data files, broadened by the resolution of TOSCA-II.
    Em, Zm = boronat_fig2()
    lbls = ( LBL_FILE, LBL_PDB, LBL_SM )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for ( _, f ), lbl, st in zip( files()[1:], lbls, compare.styles( lbls ),
                                  strict = True ):
        ax.plot( *broadened_h( f ), label = lbl, **st )
    ax.plot( Em, Zm, 'o', ms = 2.5, color = 'k', mfc = 'none',
             label = compare.measured( 'Boronat et al. 2004, INS, 20.1 K'
                                       ' (Fig. 2, digitised)' ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS of H [1/meV]' )
    ax.set_title( 'LiH, spectrum of H at 20.1 K (curves broadened by 1.6% of'
                  ' E, the TOSCA-II resolution)', fontsize = 8 )
    ax.set_xlim( 55, 160 )
    ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper right' )
    plots.save( fig, 'h_spectrum.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file (and the phonondb
    # variant), at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':', '-.' ),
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
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file, positive where the measured entropy is lower),
    # per data file, at the temperatures of NIST-JANAF from 100 to 900K (per
    # mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          compare.softening_file( f, T, S / 2 ) )
                        for _, f in files()[1:] ]

# ---------------------------------------------------------------- dispersion

# Phonon energy (meV) of an angular frequency of 1e13 rad/s, and of 1 THz.
RAD13_MEV = 1e13 * 1.054571817e-34 / 1.602176634e-19 * 1e3
THZ_MEV = 4.135667696
DISP_CALCS = { 'phonondb' : 'phonondb mp-23703 (PBEsol)',
               'shellmodel' : 'shell model IV of Verble 1967' }

def verble( n ):
    # Rows of Table n of Verble 1967 (input/verble1967_table<n>.csv).
    f = matutils.subdir( 'input' ) / f'verble1967_table{n}.csv'
    with f.open() as fh:
        return list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )

def verble_points():
    # [(path, branch, zeta, meV)]: the frequencies of 7LiD measured at 300 K
    # (Verble 1967, Tables 1 to 3).
    out = []
    for n, path in ( ( 1, 'Delta' ), ( 2, 'Sigma' ), ( 3, 'Lambda' ) ):
        for r in verble( n ):
            out += [ ( path, b, float( r['zeta'] ), float( v ) * RAD13_MEV )
                     for b, v in r.items() if b not in ( 'zeta', 'unsure' )
                     and v ]
    return out

def dispersion():
    # Branches of 7LiD and elastic constants (scripts/shellmodel.py).
    return json.loads( ( matutils.subdir( 'output' ) / 'dispersion_7lid.json' )
                       .read_text() )

def disp_deviations():
    # The measured points, and {calculation: relative differences of its
    # branches of 7LiD at the measured points}.
    pts = verble_points()
    meas = np.array( [ p[3] for p in pts ] )
    out = {}
    for k, br in dispersion()['branches_THz'].items():
        calc = []
        for path, b, z, _ in pts:
            zz = np.array( br[path]['zeta'] )
            i = int( np.argmin( np.abs( zz - z ) ) )
            assert abs( zz[i] - z ) < 1e-6
            calc.append( br[path][b][i] * THZ_MEV )
        out[k] = np.array( calc ) / meas - 1
    return pts, out

def stats( d ):
    # Mean, rms and largest relative difference, as a text.
    return ( f'{100 * d.mean():+.1f}% on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most'
             f' {100 * d[np.argmax( np.abs( d ) )]:+.1f}%)' )

def dispersion_numbers():
    # Per branch and in all: the frequencies of each calculation against the
    # measured ones. Returns {calculation: {group: array}}.
    pts, dev = disp_deviations()
    names = [ f'{p[0]} {p[1]}' for p in pts ]
    groups = { 'all' : np.ones( len( pts ), bool ),
               'acoustic' : np.array( [ 'A' in p[1].split( '(' )[1]
                                        for p in pts ] ) }
    groups['optic'] = ~groups['acoustic']
    for b in dict.fromkeys( names ):
        groups[b] = np.array( [ n == b for n in names ] )
    out = {}
    for k, d in dev.items():
        out[k] = { g : d[m] for g, m in groups.items() }
        for g, m in groups.items():
            print( f'7LiD, {DISP_CALCS[k]}, {g} ({m.sum()} points):'
                   f' {stats( d[m] )}' )
    return out

def plot_dispersion( plt ):
    # The branches of 7LiD of both calculations against the measured
    # frequencies.
    d = dispersion()['branches_THz']
    pts = verble_points()
    paths = { 'Delta' : ( 1.0, 'G-X [z00]' ), 'Sigma' : ( np.sqrt( 2 ),
                                                    'G-K-X [0zz]' ),
              'Lambda' : ( 0.5 * np.sqrt( 3 ), 'G-L [zzz]' ) }
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.0, 3.8 ), sharey = True,
                             width_ratios = [ w for w, _ in paths.values() ],
                             layout = 'constrained' )
    st = { 'phonondb' : { 'color' : 'C0', 'lw' : 1.0, 'ls' : '--' },
           'shellmodel' : { 'color' : 'C2', 'lw' : 1.0 } }
    for ax, ( path, ( w, title ) ) in zip( axs, paths.items(),
                                            strict = True ):
        s = w / max( d['phonondb'][path]['zeta'] )
        for k, lbl in DISP_CALCS.items():
            br = d[k][path]
            z = np.array( br['zeta'] ) * s
            for j, b in enumerate( k2 for k2 in br if k2 != 'zeta' ):
                ax.plot( z, np.array( br[b] ) * THZ_MEV,
                         label = f'{lbl}, 7Li and D masses' if j == 0
                         else None, **st[k] )
        p = [ x for x in pts if x[0] == path ]
        ax.plot( [ x[2] * s for x in p ], [ x[3] for x in p ], 'o', ms = 3,
                 color = 'k', mfc = 'none', label = compare.measured(
                     'Verble 1967, 7LiD, 300 K' ) )
        ax.set_title( title, loc = 'left', fontsize = 8 )
        ax.set_xlim( 0, w )
        ax.set_xlabel( '|q| a/2pi', fontsize = 7 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, None )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def debye_elastic( c11, c12, c44, mass, a, n = 96 ):
    # Debye temperature at 0 K (K) of the elastic constants (1e11 dyn/cm^2)
    # of a cubic crystal of the rock salt structure (mass of a formula unit
    # in u, cell a in Aa): the mean of 1/v^3 over the three acoustic waves
    # and all directions (Gauss-Legendre in cos(theta), uniform in phi).
    c = compare.elastic_cubic( 1e10 * c11, 1e10 * c12, 1e10 * c44 )
    rho = 4 * mass * 1.66053906660e-27 / ( a * 1e-10 )**3
    x, w = np.polynomial.legendre.leggauss( n )
    ph = ( np.arange( 2 * n ) + 0.5 ) * np.pi / n
    tot = 0.0
    for xi, wi in zip( x, w, strict = True ):
        si = np.sqrt( 1 - xi * xi )
        u = np.stack( [ si * np.cos( ph ), si * np.sin( ph ),
                        np.full_like( ph, xi ) ], 1 )
        tot += wi * np.sum( compare.christoffel( c, rho, u )**-3.0 ) * np.pi / n
    vm = ( tot / ( 4 * np.pi ) / 3 )**( -1 / 3 )
    nat = 8 / ( a * 1e-10 )**3
    return ( 1.054571817e-34 / 1.380649e-23 * vm
             * ( 6 * np.pi**2 * nat )**( 1 / 3 ) )

def cp_minus_cv_bounds():
    # Bounds of (Cp - Cv)/Cp of LiH at 200 and 298.15 K (and an upper bound
    # at 100 K): T V beta^2 K, beta = 3 alpha with the mean linear expansion
    # of 7LiH of Anderson et al. 1970 (Table 3) from -190 to 25 C (low) and
    # from 25 to 140 C (high), K = (C11 + 2 C12)/3 with C11 of 7LiD measured
    # (Verble 1967, Table 5) and C12 of his model IV (low) and of phonondb
    # (high). Cp per mol of atoms from NIST-JANAF.
    f = matutils.subdir( 'input' ) / 'anderson1970_table3.csv'
    with f.open() as fh:
        r = next( r for r in csv.DictReader( ln for ln in fh
                                              if not ln.startswith( '#' ) )
                  if r['composition'] == '7LiH' )
    al = ( float( r['alpha -190..25C'] ), float( r['alpha 25..140C'] ) )
    t5 = { r['row'] : r for r in verble( 5 ) }
    c11 = float( t5['Experiment']['C11'] )
    c12 = ( float( t5['Model IV']['C12'] ),
            dispersion()['elastic']['phonondb']['C12'] )
    bulk = [ 1e10 * ( c11 + 2 * x ) / 3 for x in c12 ]
    T, cp, _ = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    sel = [ list( T ).index( t ) for t in ( 200, 298.15 ) ]
    f = matutils.subdir( 'results' ) / fn
    lo, hi = ( compare.cp_minus_cv( f, T[sel], 3e-6 * x, k ) / ( cp[sel] / 2 )
               for x, k in zip( al, bulk, strict = True ) )
    i100 = list( T ).index( 100 )
    up100 = compare.cp_minus_cv( f, 100, 3e-6 * al[0], bulk[1] ) / (
        cp[i100] / 2 )
    print( '(Cp - Cv)/Cp of LiH at 200 and 298.15 K:', lo.round( 4 ).tolist(),
           'to', hi.round( 4 ).tolist(), f'at 100 K below {up100:.4f}' )
    return lo, hi

def elastic_numbers():
    # Elastic constants of 7LiD (Verble 1967, Table 5: measured C11 and C44,
    # and those of his models) against those of the branches of phonondb
    # and of the shell model IV, and the Debye temperatures at 0 K of LiH
    # from them (elastic constants do not depend on the masses in the
    # harmonic approximation) against those of the heat capacity of the data
    # files at 2 to 20 K. Returns the measured row, the calculated constants
    # and the Debye temperatures.
    t5 = { r['row'] : r for r in verble( 5 ) }
    ex = t5['Experiment']
    c11, c44 = float( ex['C11'] ), float( ex['C44'] )
    calc = dispersion()['elastic']
    for k, c in calc.items():
        print( f'elastic constants of 7LiD (1e11 dyn/cm^2), {DISP_CALCS[k]}:'
               f' C11 {c["C11"]:.2f} ({100 * ( c["C11"] / c11 - 1 ):+.0f}%),'
               f' C12 {c["C12"]:.2f}, C44 {c["C44"]:.2f}'
               f' ({100 * ( c["C44"] / c44 - 1 ):+.0f}%), measured C11 {c11}'
               f' C44 {c44}' )
    mass = sum( NC.atomDB( e ).averageMassAMU() for e in elements )
    c12s = { f'C12 of {r}' : float( t5[r]['C12'] ) for r in t5
             if r != 'Experiment' }
    c12s['C12 of phonondb'] = calc['phonondb']['C12']
    th = { k : debye_elastic( c11, c12, c44, mass, a )
           for k, c12 in c12s.items() }
    print( 'Debye temperature at 0 K of LiH from the measured C11 and C44 of'
           ' 7LiD with:', ', '.join( f'{k} ({c12s[k]}) {v:.0f} K'
                                    for k, v in th.items() ) )
    own = { k : debye_elastic( c['C11'], c['C12'], c['C44'], mass,
                               dispersion()['a0'] )
            for k, c in calc.items() }
    print( 'Debye temperature at 0 K of LiH from the elastic constants of',
           ', '.join( f'{DISP_CALCS[k]} {v:.0f} K' for k, v in own.items() ) )
    tc = ( 2, 5, 10, 20 )
    cv_th = {}
    for lbl, f in files()[1:]:
        cv_th[lbl] = [ float( compare.debye_from_cv( [ t ], compare.cv_file(
            f, [ t ] ) )[0] ) for t in tc ]
        print( f'{lbl}: Debye temperatures of the harmonic Cv at {tc} K:',
               ', '.join( f'{x:.0f}' for x in cv_th[lbl] ), 'K' )
    return ex, calc, th, own, cv_th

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
    T, ( ( c, s ), ( cpd, spd ), ( csm, ssm ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 900 ) }
    f, fpd, fsm = ( f for _, f in files()[1:] )
    trio = ( ( 'f', f ), ( 'p', fpd ), ( 'm', fsm ) )
    m293 = { k : msd( g, [ 293 ] )[0] for k, g in trio }
    m20 = { k : msd( g, [ 20.1 ] )[0] for k, g in trio }
    _, ui, ei = ins_h
    vh = { el : measured_msd( '7LiH', el ) for el in elements }
    ch = { el : measured_msd( 'Calder1962', el )[0] for el in elements }
    uv, uc = vh['H'][-1][1], ch['H'][1]
    li293 = { k : msd_el( g, [ 293 ], 'Li' )[0] for k, g in trio }
    assert vh['H'][-1][0] == 293
    mom = { k : h_moments( *compare.full_vdos( g, 'H' ), 20.1 )
            for k, g in trio }
    _, ddev = disp_deviations()
    ex, ecalc, _, _, _ = elastic_numbers()
    erel = { k : { c : e[c] / float( ex[c] ) - 1 for c in ( 'C11', 'C44' ) }
             for k, e in ecalc.items() }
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
        f' ({fn}: {pct( s[at[298.15]] )}).'
        f' Its branches of 7LiD (masses of 7Li and D) are off the frequencies'
        ' measured at 300 K by Verble 1967 (LA-3750, Tables 1 to 3) by'
        f' {stats( ddev["phonondb"] )}, its elastic constants C11 and C44 by'
        f' {signed( erel["phonondb"].values() )} from those measured (Table'
        ' 5): its acoustic branches are too stiff.' )
    lo, hi = cp_minus_cv_bounds()
    reason_sm = (
        'VDOS from the shell model IV of Verble 1967 (Los Alamos report'
        ' LA-3750, Table 4), fitted to the phonon frequencies of 7LiD'
        ' measured at 300 K by inelastic neutron scattering, to its elastic'
        ' constants C11 and C44 and to its high frequency dielectric'
        ' constant, with the same force constants and the masses of Li and'
        ' H (harmonic approximation). Its branches of 7LiD are off the'
        f' measured frequencies by {stats( ddev["shellmodel"] )}, its C11 and'
        f' C44 by {signed( erel["shellmodel"].values() )}. Its mean squared'
        f' displacement of H at 293 K, {m293["m"]:.4f} Aa^2, is'
        f' {rel( m293["m"], uv )} from that of Vidal and Vidal-Valat 1986'
        f' ({fn}: {rel( m293["f"], uv )}), that of Li, {li293["m"]:.4f}'
        f' Aa^2, {rel( li293["m"], vh["Li"][-1][1] )} ({fn}:'
        f' {rel( li293["f"], vh["Li"][-1][1] )}). Its harmonic Cv is'
        f' {100 * csm[at[100]]:+.1f}% from Cp of NIST-JANAF at 100 K, and the'
        f' entropy implies phonon energies {100 * ssm[at[298.15]]:+.1f}%'
        ' from its own at 298.15 K. Its spectrum of H at 20.1 K gives a mean'
        f' kinetic energy of {mom["m"][0]:.1f} meV and an Einstein energy of'
        f' {mom["m"][1]:.1f} meV, against 80(1) and 109.2(9) meV measured'
        ' (Boronat et al. 2004): its optic band of H is too low.' )
    cp_comment = (
        'NIST-JANAF table H-014 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {signed( c[at[t]] for t in ( 100, 200, 298.15 ) )}'
        ' from Cp at 100, 200 and 298.15 K, that of phonondb'
        f' {signed( cpd[at[t]] for t in ( 100, 200, 298.15 ) )}, that of the'
        ' shell model IV of Verble 1967'
        f' {signed( csm[at[t]] for t in ( 100, 200, 298.15 ) )}. Cv above Cp'
        ' is an error of at least that size. Cp exceeds the harmonic Cv by'
        ' thermal expansion and anharmonicity: T V beta^2 K, with the mean'
        ' expansion of 7LiH from -190 to 25 C or from 25 to 140 C (Anderson'
        ' et al. 1970) and a bulk modulus from the measured C11 of 7LiD'
        ' (Verble 1967) and C12 of his model IV or of phonondb, gives'
        f' {pct( lo[0] )} to {pct( hi[0] )} of Cp at 200 K ({pct( lo[1] )}'
        f' to {pct( hi[1] )} at 298.15 K), as much as the differences between'
        ' the curves there, so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table H-014. The entropy implies phonon energies which'
        f' differ from those of {fn} by {signed( s[k] for k in ks )} at 200,'
        f' 298.15 and 500 K (phonondb {signed( spd[k] for k in ks )}, shell'
        f' model IV of Verble 1967 {signed( ssm[k] for k in ks )}), positive'
        ' where the measured entropy is lower. At 900 K the differences are'
        f' {signed( ( s[at[900]], spd[at[900]], ssm[at[900]] ) )}, as the'
        ' phonons soften with thermal expansion.' )
    def vtxt( el ):
        # The values of Vidal and Vidal-Valat for el against both curves.
        out = []
        for t, u, e in vh[el]:
            a, b, m = ( msd_el( g, [ t ], el )[0] for g in ( f, fpd, fsm ) )
            out.append( f'{u:.4f}({1e4 * e:.0f}) Aa^2 at {t} K ({fn}'
                        f' {rel1( a, u )}, phonondb {rel1( b, u )}, shell'
                        f' model {rel1( m, u )})' )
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
                 f' ({rel( rise( el, fpd ), r )}), that of the shell model by'
                 f' {rise( el, fsm ):.4f} ({rel( rise( el, fsm ), r )}).' )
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
        f' At 20.1 K {fn} gives {m20["f"]:.4f} Aa^2, phonondb'
        f' {m20["p"]:.4f} Aa^2 and the shell model IV of Verble 1967'
        f' {m20["m"]:.4f} Aa^2, measured {ui:.4f}({1e4 * ei:.0f}) Aa^2. Vidal'
        f' and Vidal-Valat give {vtxt( "H" )}. {rise_txt( "H" )} Their value'
        ' at 93 K is below that at 20.1 K of Boronat et al., although the msd'
        ' can only rise with temperature, so one of the two (or both) is off'
        f' by at least {pct( vh["H"][0][1] / ui - 1 )}. Calder et al. give'
        f' {uc:.4f} Aa^2 at 293 K ({fn} {rel( m293["f"], uc )}, phonondb'
        f' {rel( m293["p"], uc )}, shell model {rel( m293["m"], uc )}). The'
        ' extrapolation to 20 K of the values of'
        ' Vidal and Vidal-Valat by Boronat et al. is not shown. The same'
        ' spectrum of H at 20.1 K gives a mean kinetic energy of 80(1) meV and'
        f' an Einstein energy of 109.2(9) meV: {fn} gives {mom["f"][0]:.1f}'
        f' and {mom["f"][1]:.1f} meV, phonondb {mom["p"][0]:.1f} and'
        f' {mom["p"][1]:.1f} meV, the shell model {mom["m"][0]:.1f} and'
        f' {mom["m"][1]:.1f} meV.' )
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
        f' {rel( msd_el( fpd, [ 293 ], "Li" )[0], uli[1] )}, shell model'
        f' {rel( msd_el( fsm, [ 293 ], "Li" )[0], uli[1] )}). Their X-ray'
        f' value, {xb * B2MSD:.4f}({1e4 * xe * B2MSD:.0f}) Aa^2, is not'
        ' shown: it depends on the form factor assumed for Li and has no'
        ' correction for thermal diffuse scattering.' )
    zh = zh_numbers()
    zm = zh['measured']
    zf, zp, zs = ( zh[lbl] for lbl, _ in files()[1:] )
    vdos_comment = (
        'Spectrum of H in LiH (natural Li, powder) at 20.1 K from incoherent'
        ' inelastic neutron scattering (Boronat et al. 2004, TOSCA-II at ISIS,'
        ' Fig. 2 of the publication, digitised), corrected for multiphonon'
        ' scattering, shown from 60 to 156 meV (the optical bands, more than'
        ' 97% of the spectrum of H). Measured, the peaks of the lower and'
        f' upper band are at {zm["TO peak"]:.1f} and {zm["LO peak"]:.1f} meV.'
        f' With the TOSCA-II resolution (1.6 meV there), {fn} has them at'
        f' {zf["TO peak"]:.1f} and {zf["LO peak"]:.1f} meV, phonondb at'
        f' {zp["TO peak"]:.1f} and {zp["LO peak"]:.1f} meV, the shell model IV'
        f' of Verble 1967 at {zs["TO peak"]:.1f} and {zs["LO peak"]:.1f} meV.'
        f' Mean energies over the same range: {zm["mean"]:.1f} meV measured,'
        f' {zf["mean"]:.1f}, {zp["mean"]:.1f} and {zs["mean"]:.1f} meV. The'
        ' measured bands are broader than all curves (5 to 95% of the area'
        f' from {zm["5%"]:.1f} to {zm["95%"]:.1f} meV, {fn}'
        f' {zf["5%"]:.1f} to {zf["95%"]:.1f} meV), which the authors ascribe'
        ' to the anharmonic dynamics of H. The phonon frequencies of 7LiD'
        ' measured at 300 K (Verble 1967) test the force constants of'
        ' phonondb and of the shell model through their branches with the'
        ' masses of 7Li and D: see the reasons of these data files.' )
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

[[datafile]]
file = "{fn_shellmodel}"
label = "shell model IV of Verble 1967"
reason = {q( reason_sm )}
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
comment = {q( vdos_comment )}

[[plot.data]]
literature = "boronat2004_lih_h_dos"
element = "H"
note = "neutron spectrum of H, 20.1 K"
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # of Boronat et al. 2004 (msd and spectrum of H), of Vidal and
    # Vidal-Valat 1986 and of Calder et al. 1962, and the data files with the
    # phonon spectra of phonondb and of the shell model.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( fn_shellmodel )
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
    Em, Zm = boronat_fig2()
    compare.export_literature(
        'boronat2004_lih_h_dos', bref,
        'Hydrogen-projected phonon density of states Z_H of LiH (natural Li,'
        ' powder) at 20.1 K from incoherent inelastic neutron scattering'
        ' (TOSCA-II, ISIS), corrected for absorption, multiple scattering, the'
        ' scattering of Li and multiphonon scattering, not for the resolution'
        ' (1.6 meV in the lower optical band), Fig. 2 of the publication, from'
        ' 60 to 156 meV (the optical bands, more than 97% of Z_H), in 1/meV'
        ' (Z_H normalised to 1 over all energies), digitised by a script (not'
        ' by eye) from the vector drawing of the figure.',
        'dos', [ { 'temperature_K' : 20.1, 'energy_meV' : [
            round( float( x ), 3 ) for x in Em ], 'dos' : [
                round( float( v ), 6 ) for v in Zm ] } ] )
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
    plot_dispersion( plt )
    dispersion_numbers()
    plot_h_spectrum( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
