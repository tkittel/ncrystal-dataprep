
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
    # Energies (eV), values and all columns of an EXFOR subentry in input/
    # (energies or wavelengths), with values of its common data (e.g. TEMP).
    raw = json.loads( ( matutils.subdir( 'input' )
                        / f'exfor_{subentry}.json' ).read_text() )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    units = dict( zip( d['heads'], d['units'], strict = True ) )
    if 'EN' not in cols:
        f = { 'ANGSTROM' : 1.0, 'NM' : 10.0 }[ units['WVE-LN'] ]
        E = NC.wl2ekin( np.asarray( cols['WVE-LN'] ) * f )
    else:
        f = { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MEV' : 1e6 }[ units['EN'] ]
        E = np.asarray( cols['EN'] ) * f
    for c in raw.get( 'common', [] ):
        for h, v in zip( c['heads'], c['data'], strict = True ):
            cols.setdefault( h, v[0] )
    return E, np.asarray( cols['DATA'] ), cols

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

def plot_cv( files, table, tmax, natoms = 1, name = 'heatcapacity.svg' ):
    # Cv of the VDOS of data files (list of (label,path)) against Cp of a
    # NIST-JANAF table, per mol of atoms (natoms: atoms per formula unit of
    # the table). Returns Cv/Cp-1 per file at the temperatures of the table.
    plt = plots.plt()
    T = np.linspace( 5, tmax, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    Tj, cpj = janaf( table )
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

def export_janaf( table, natoms = 1, formula = None ):
    # Cp of the crystal from a NIST-JANAF table, per mol of atoms (natoms:
    # atoms per formula unit of the table), with its provenance, for
    # proposals/heat_capacity.md.
    prov = json.loads( ( matutils.subdir( 'input' ) / 'provenance.json'
                         ).read_text() )[ f'janaf_{table}.txt' ]
    T, cp = janaf( table )
    extra = {}
    if natoms != 1:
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
