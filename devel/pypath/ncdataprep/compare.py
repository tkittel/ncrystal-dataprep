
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


"""Comparisons of data files with measurements: heat capacity (NIST-JANAF)
and total cross sections (EXFOR), from files fetched into input/."""

import json

import NCrystal as NC
import numpy as np

from . import matutils, plots

R = 8.314462618 # J/(K mol)
KB = 8.617333262e-5 # eV/K

def full_vdos( f, element = None ):
    # VDOS of an element in a data file from E=0 (as E^2 below the grid, as
    # in NCrystal), normalised.
    info = NC.createInfo( str( f ) )
    di = next( d for d in info.dyninfos
               if element in ( None, d.atomData.displayLabel() ) )
    e0, e1 = di.vdosOrigEgrid()
    d = np.asarray( di.vdosOrigDensity() )
    eg = np.linspace( e0, e1, len( d ) )
    lo = np.linspace( 0.0, e0, 50, endpoint = False )
    E = np.concatenate( ( lo, eg ) )
    g = np.concatenate( ( d[0] * ( lo / e0 )**2, d ) )
    return E, g / np.trapezoid( g, E )

def cv( E, g, T ):
    # Harmonic heat capacity per mole of atoms (J/(K mol)) of a VDOS.
    x = E[1:] / ( KB * T )
    w = x**2 * np.exp( -x ) / ( -np.expm1( -x ) )**2
    return 3 * R * np.trapezoid( np.concatenate( ( [ 1.0 ], w ) ) * g, E )

def janaf( table ):
    # Temperatures and Cp of the crystal from a NIST-JANAF table in input/.
    rows = []
    for line in ( matutils.subdir( 'input' ) / f'janaf_{table}.txt'
                 ).read_text().splitlines()[3:]:
        if 'LIQUID' in line or 'Tr' in line:
            break
        p = line.split( '\t' )
        rows.append( ( float( p[0] ), float( p[1] ) ) )
    return np.array( rows ).T

def exfor( subentry ):
    # Energies (eV), values and all columns of an EXFOR subentry in input/.
    d = json.loads( ( matutils.subdir( 'input' )
                      / f'exfor_{subentry}.json' ).read_text() )['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    units = dict( zip( d['heads'], d['units'], strict = True ) )
    f = { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MEV' : 1e6 }[ units['EN'] ]
    return np.asarray( cols['EN'] ) * f, np.asarray( cols['DATA'] ), cols

def total_xs( m, wl ):
    return m.scatter.xsect( wl = wl ) + m.absorption.xsect( wl = wl )

def plot_cv( files, table, tmax, name = 'heatcapacity.svg' ):
    # Cv of the VDOS of data files (list of (label,path)) against Cp of a
    # NIST-JANAF table, for single element materials.
    plt = plots.plt()
    T = np.linspace( 5, tmax, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    Tj, cpj = janaf( table )
    for lbl, f in files:
        E, g = full_vdos( f )
        c = np.array( [ cv( E, g, t ) for t in T ] )
        axs[0].plot( T, c, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( Tj, np.interp( Tj, T, c ) / cpj - 1, 'o-', ms = 3,
                     lw = 1, label = lbl )
    axs[0].plot( Tj, cpj, 'ko', ms = 3, label = 'Cp, NIST-JANAF' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].legend( frameon = False, fontsize = 8 )
    plots.save( fig, name )
