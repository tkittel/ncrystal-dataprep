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
# with uij of other shapes (of Courbion and Ferey, and of COD 1000236 with
# U12 and U23 exchanged), Na-F, Ca-F and Al-F distances, VDOS curves (of the
# Materials Project and phonondb), msd against the Ueq of Courbion and Ferey
# 1988, heat capacity of the candidates, and total cross sections. Also a
# check of the uij orientation with independent structure factors, the
# uij shapes against those of the CIF file, and the files for
# ncrystal-datalib: validation plots, data from publications and the data
# file of the phonondb candidate.

import NCrystal as NC
import numpy as np
from phonons import a, sites
from produce import elements, fn, fn_phonondb, hall, site_list

from ncdataprep import compare, matutils, plots, review

mpid = 555730
uuid = '47ba3351-ef85-4549-8f94-22cfa695ec26'
fractions = { 'Na' : 8 / 84, 'Ca' : 12 / 84, 'Al' : 8 / 84, 'F' : 56 / 84 }
multiplicity = { 'Ca' : 12, 'Al' : 8, 'Na' : 8, 'F1' : 24, 'F2' : 24,
                 'F3' : 8 }
PROP = compare.proposed( 'Materials Project mp-555730 (pheasy)' )
ALT1 = compare.candidate( 'phonondb mp-555730 (PBEsol)' )

# Courbion and Ferey 1988, Table II: uij (Aa^2, 11 22 33 12 13 23), with
# their uncertainties (last digit, 0 where none is given: fixed by
# symmetry). Single crystal X-ray, R=0.024, temperature not stated (assumed
# 293K). COD 1000236 has U12 and U23 of F1 and F2 exchanged.
cod_uij = { 'Ca' : ( ( .0078, .0091, .0078, 0, 0, 0 ), ( 1, 1, 1, 0, 0, 0 ) ),
            'Al' : ( ( .0075, .0075, .0075, -.0002, -.0002, -.0002 ),
                     ( 1, 1, 1, 1, 1, 1 ) ),
            'Na' : ( ( .0273, .0273, .0273, -.0088, -.0088, -.0088 ),
                     ( 2, 2, 2, 2, 2, 2 ) ),
            'F1' : ( ( .0114, .0127, .0125, -.0007, -.0029, .0025 ),
                     ( 2, 2, 2, 2, 2, 2 ) ),
            'F2' : ( ( .0131, .0147, .0154, -.0059, -.0006, .0026 ),
                     ( 2, 2, 2, 2, 2, 2 ) ),
            'F3' : ( ( .0104, .0104, .0104, .0014, .0014, .0014 ),
                     ( 1, 1, 1, 2, 2, 2 ) ) }

def swapped( u ):
    # uij with U12 and U23 exchanged.
    return ( u[0], u[1], u[2], u[5], u[4], u[3] )

def ueq_cod():
    # Ueq of the elements (F: mean of its sites by multiplicity).
    out = {}
    for el in elements:
        lbls = [ s for s in sites if s.rstrip( '123' ) == el ]
        out[el] = sum( multiplicity[s] * sum( cod_uij[s][0][:3] ) / 3
                       for s in lbls ) / sum( multiplicity[s] for s in lbls )
    return out

def files():
    return ( ( PROP, matutils.subdir( 'results' ) / fn ),
             ( ALT1, matutils.subdir( 'output' ) / fn_phonondb ) )

def variant( uij = None, a_ = a ):
    # The proposed file with other uij (label -> uij, None: isotropic) or
    # another lattice parameter, for Bragg cross sections.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a_, spacegroup = 199 )
    s = []
    for ( el, x, y, z, u ), lbl in zip( site_list( 'mp' ), sites,
                                         strict = True ):
        if uij is False:
            s.append( ( el, x, y, z ) )
        else:
            s.append( ( el, x, y, z, list( uij[lbl] ) if uij else u ) )
    c.set_atomsites( s )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = [ ( 'COD 1000236 (Courbion and Ferey 1988, uij of the CIF)',
               inp / 'cod_1000236.cif', None ),
             ( 'mp-555730 (DFT, PBE)', inp / 'mp-555730.cif', None ) ]
    return [ *review.structures( matutils.subdir( 'results' ) / fn,
                                 matutils.subdir( 'output' ) / fn_phonondb,
                                 'candidate (uij of phonondb)', cifs ),
             ( 'new file, a=10.264Aa (verneite)', variant( a_ = 10.264 ),
               '-.' ) ]

def compare_uij():
    # Shapes of the uij of Courbion and Ferey (and of COD 1000236, with U12
    # and U23 exchanged) and of the phonons: anisotropy, and the angles
    # between the measured principal axes and those of the Materials
    # Project.
    import json
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    def tensor( u ):
        # cubic: cartesian components are those of the CIF convention
        return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                           [ u[4], u[5], u[2] ] ] )
    for lbl in sites:
        rows = { 'Courbion and Ferey' : cod_uij[lbl][0],
                 'COD 1000236' : swapped( cod_uij[lbl][0] ),
                 'Materials Project' : ph['mp']['sites'][lbl]['uij'],
                 'phonondb' : ph['phonondb']['sites'][lbl]['uij'] }
        ev = { k : np.linalg.eigh( tensor( u ) ) for k, u in rows.items() }
        txt = []
        for k, ( w, V ) in ev.items():
            ang = np.degrees( np.arccos( np.clip( np.abs( np.sum(
                V * ev['Materials Project'][1], axis = 0 ) ), 0, 1 ) ) )
            txt.append( f'{k}: Ueq {w.mean():.5f}, anisotropy '
                        f'{matutils.anisotropy( w ):.2f}, axes '
                        + ' '.join( f'{x:.5f}' for x in w )
                        + ( f', angles to MP {ang.round( 0 )}'
                            if k[0] == 'C' else '' ) )
        print( f'uij {lbl}: ' + '; '.join( txt ) )

def plot_uij( plt ):
    new = review.load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    cases = ( ( 'no uij (isotropic)', variant( False ) ),
              ( 'uij shapes of Courbion and Ferey',
                variant( { k : v[0] for k, v in cod_uij.items() } ) ),
              ( 'uij shapes of COD 1000236 (U12 and U23 exchanged)',
                variant( { k : swapped( v[0] )
                           for k, v in cod_uij.items() } ) ) )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij shapes of the '
                 'Materials Project)' )
    for i, ( lbl, m ) in enumerate( cases ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}' )
        print( f'Bragg cross section with {lbl}: mean |difference| to the '
               f'new file {np.abs( xs - ref ).mean() / ref.mean():.2%} '
               '(0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Na2Ca3Al2F14 at 293.15 K, uij compared (msd of the '
                      'new file)' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def check_uij():
    review.check_uij( matutils.subdir( 'results' ) / fn, site_list( 'mp' ),
                      hall, lambda el, u: u[:3] + [ -x for x in u[3:] ]
                      if el == 'F' else u, 'off-diagonal uij of F negated',
                      dcutoff = 0.8 )

def vdos_curves():
    out = []
    for lbl, key in ( ( PROP, 'mp' ), ( ALT1, 'phonondb' ) ):
        E, c = review.read_curves( matutils.subdir( 'output' )
                                   / f'vdos_{key}.txt' )
        out.append( ( lbl, { e : ( E, c[e] ) for e in elements } ) )
    return out

def plot_vdos( plt ):
    review.plot_vdos( vdos_curves(), fractions, 0.095 )
    # Low energies, where the curves differ most (VDOS over E^2):
    fig, axs = plt.subplots( 1, 4, figsize = ( 6.4, 2.8 ), sharex = True,
                             layout = 'constrained' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    for ( lbl, c ), st in zip( vdos_curves(), compare.styles(
            [ PROP, ALT1 ] ), strict = True ):
        for ax, e in zip( axs, elements, strict = True ):
            E, g = c[e]
            s = ( E > 0.0005 ) & ( E < 0.012 )
            ax.plot( 1e3 * E[s], g[s] / ( 1e3 * E[s] )**2 / 1e3,
                     label = lbl if e == 'Na' else None, **st )
            ax.set_title( e, loc = 'left' )
            ax.set_xlabel( 'Energy [meV]' )
    axs[0].set_ylabel( 'VDOS / E^2 [1/meV^3]' )
    fig.legend( loc = 'outside lower center', frameon = False, fontsize = 6 )
    plots.save( fig, 'vdos_low.svg' )
    print( f'Materials Project total DOS: cell a={am:.4f}Aa, mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV' )

def plot_msd():
    u = ueq_cod()
    review.plot_msd( files(), elements, [ ( compare.measured(
        'Ueq, Courbion and Ferey 1988 (X-ray, at 293K: not stated)' ),
        293, u ) ], tmax = 1000 )
    for lbl, f in files():
        m = review.msd_at( f, 293.15 )
        print( f'{lbl}: msd at 293.15K and difference to the Ueq of '
               'Courbion and Ferey: ' + ', '.join(
                   f'{e} {m[e]:.5f} {m[e] / u[e] - 1:+.1%}'
                   for e in elements ) )
    print( 'Ueq of Courbion and Ferey (F: mean of the sites): ' + ', '.join(
        f'{e} {v:.5f}' for e, v in u.items() ) )

def plot_cv( plt ):
    # No measured heat capacity: Cv and entropy of the candidates only.
    T = np.linspace( 2, 1000, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    c = { lbl : compare.cv_file( f, T ) for lbl, f in files() }
    for ( lbl, v ), st in zip( c.items(), compare.styles( list( c ) ),
                               strict = True ):
        axs[0].plot( T, v, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, v / c[PROP] - 1, **st )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Relative to the proposed' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 2, 1000 )
    plots.save( fig, 'heatcapacity.svg' )
    for t in ( 5, 10, 20, 50, 100, 298.15 ):
        v = { lbl : compare.cv_file( f, [ t ] )[0] for lbl, f in files() }
        s = { lbl : compare.entropy_file( f, [ t ] )[0]
              for lbl, f in files() }
        print( f'{t}K: Cv ' + ', '.join( f'{lbl[:22]} {x:.4f}'
                                         for lbl, x in v.items() )
               + '; S ' + ', '.join( f'{x:.4f}' for x in s.values() )
               + ' J/(K mol atoms)' )

def plot_xs():
    review.plot_xs( [ ( 'proposed (Materials Project)', files()[0][1], '-' ),
                      ( 'phonondb', files()[1][1], '--' ) ],
                    ( 293.15, 20 ) )
    wl = np.array( [ 1.0, 1.8, 4.0, 8.0 ] )
    for t in ( 20, 293.15 ):
        for cfg in ( '', ';bragg=0' ):
            xs = [ compare.total_xs( NC.load( f'{f};temp={t}K{cfg}' ), wl )
                   for _, f in files() ]
            print( f'total xs{cfg} at {t}K, {wl} Aa: proposed '
                   f'{np.round( xs[0], 4 )}, phonondb/proposed-1 '
                   f'{np.round( xs[1] / xs[0] - 1, 4 )}' )

validation = """
# Validation of Na2Ca3Al2F14_sg199_NAC.ncmat against measured displacements.
# No measured neutron cross sections, heat capacities or phonon spectra of
# Na2Ca3Al2F14 were found.

[[datafile]]
file = "Na2Ca3Al2F14_sg199_NAC_phonondb.ncmat"
label = "VDOS of phonondb"
reason = "{reason}"
extra = true

[[plot]]
kind = "msd"
title = "mean squared displacements"
cfg = [""]
comment = "{comment_msd}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "courbion1988_nac_na"
element = "Na"

[[plot.data]]
literature = "courbion1988_nac_ca"
element = "Ca"

[[plot.data]]
literature = "courbion1988_nac_al"
element = "Al"

[[plot.data]]
literature = "courbion1988_nac_f"
element = "F"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Na"
cfg = [""]
comment = "{comment_uij}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "courbion1988_nac_uij_na"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Na2Ca3Al2F14 was found."
"""

def ref():
    return { 'authors' : [ 'G.Courbion', 'G.Ferey' ],
             'title' : ( 'Na2Ca3Al2F14: a new example of a structure with '
                         '"independent F-" - a new method of comparison '
                         'between fluorides and oxides of different formula' ),
             'publication' : 'Journal of Solid State Chemistry 76 (1988) 426',
             'year' : 1988, 'doi' : '10.1016/0022-4596(88)90239-3' }

def datalib():
    m = { lbl : review.msd_at( f, 293.15 ) for lbl, f in files() }
    u = ueq_cod()
    d = { lbl : { e : 100 * ( v[e] / u[e] - 1 ) for e in elements }
          for lbl, v in m.items() }
    def pct( lbl, e ):
        return f'{d[lbl][e]:+.0f}%'
    reason = (
        'The VDOS curves and uij shapes of the PBEsol calculation of '
        'phonondb (mp-555730, 84 atom supercell): mean squared '
        'displacements at 293 K ' + ', '.join(
            f'{pct( ALT1, e )} ({e})' for e in elements ) + ' from the Ueq '
        'of Courbion and Ferey 1988, where Na2Ca3Al2F14_sg199_NAC.ncmat '
        'has ' + ', '.join( pct( PROP, e ) for e in elements ) + '. Not '
        'proposed: its acoustic branches are unstable near Gamma (imaginary '
        'frequencies, transverse sound velocities up to 44% below those of '
        'the Materials Project calculation with a 336 atom supercell), '
        'which gives it 1.5 to 1.8 times the VDOS of the Materials Project '
        'from 2 to 6 meV, and the measured values are from one X-ray study '
        'at a temperature not stated.' )
    comment_msd = (
        'Ueq of the single crystal X-ray refinement of Courbion and Ferey '
        '1988 (R = 0.024), whose temperature is not stated (shown at '
        '293 K). For F, the mean of its three sites by multiplicity (0.0122,'
        ' 0.0144 and 0.0104 Aa^2). Na2Ca3Al2F14_sg199_NAC.ncmat is below '
        'them by ' + ', '.join( f'{-d[PROP][e]:.0f}% ({e}, {m[PROP][e]:.4f} '
                                f'against {u[e]:.4f} Aa^2)'
                                for e in elements )
        + ', the VDOS of phonondb (on request) above by ' + ', '.join(
            f'{d[ALT1][e]:.0f}%' for e in elements ) + '. Both calculations'
        ' are harmonic, for a lattice parameter 0.4% smaller than the '
        'measured one: at room temperature, thermal expansion and '
        'anharmonicity soften the phonons and raise the displacements.' )
    na = review.msd_at( files()[0][1], 293.15 )['Na']
    s = site_list( 'mp' )[2][4]
    k = na / ( sum( s[:3] ) / 3 )
    comment_uij = (
        'U11 (= U22 = U33) and U12 (= U13 = U23) of Na on the 3-fold axis, '
        'from the single crystal X-ray refinement of Courbion and Ferey '
        '1988, whose temperature is not stated (shown at 293 K). Na moves '
        'least along [111]: measured U12/U11 is -0.32, that of '
        f'Na2Ca3Al2F14_sg199_NAC.ncmat {s[3] / s[0]:.2f}. At 293 K the '
        f'curves give U11 {k * s[0]:.4f} and U12 {k * s[3]:.4f} Aa^2, '
        'measured 0.0273(2) and -0.0088(2).' )
    txt = validation.format( reason = reason, comment_msd = comment_msd,
                             comment_uij = comment_uij )
    compare.export_validation( fn, txt.lstrip( '\n' ) )
    compare.export_datafile( fn_phonondb )
    origin = ( 'Equivalent isotropic displacement Ueq (mean of U11, U22 and '
               'U33) of {what} in Na2Ca3Al2F14, from the anisotropic '
               'displacements of a single crystal X-ray refinement '
               '(R = 0.024, Table II). The temperature of the measurement '
               'is not stated: room temperature is assumed.' )
    for e in elements:
        what = ( 'F (mean of its three sites F1, F2 and F3, weighted by '
                 'their multiplicities 24, 24 and 8)' if e == 'F'
                 else e )
        compare.export_literature(
            f'courbion1988_nac_{e.lower()}', ref(),
            origin.format( what = what ), 'msd',
            [ { 'temperatures_K' : [ 293 ],
                'msd_AA2' : [ round( u[e], 5 ) ] } ] )
    ( u11, *_, u12, _, _ ), ( e11, *_, e12, _, _ ) = cod_uij['Na']
    compare.export_literature(
        'courbion1988_nac_uij_na', ref(),
        'Anisotropic displacements of Na (8a, on the 3-fold axis, so U11 = '
        'U22 = U33 and U12 = U13 = U23) in Na2Ca3Al2F14, from a single '
        'crystal X-ray refinement (R = 0.024, Table II), with their '
        'uncertainties. The temperature of the measurement is not stated: '
        'room temperature is assumed.', 'uij',
        [ { 'site' : 'Na', 'component' : c, 'temperatures_K' : [ 293 ],
            'uij_AA2' : [ v ], 'uij_err_AA2' : [ 1e-4 * e ] }
          for c, v, e in ( ( 'U11', u11, e11 ), ( 'U12', u12, e12 ) ) ] )

def main():
    plt = plots.plt()
    structs = structures()
    review.print_distances( structs, [ ( 'Al', 'F', 6 ), ( 'Ca', 'F', 8 ),
                                       ( 'Na', 'F', 7 ) ] )
    review.plot_structures( structs, 2, 'Na2Ca3Al2F14',
                            wl = np.linspace( 0.5, 7.0, 2601 ) )
    compare_uij()
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd()
    plot_cv( plt )
    plot_xs()
    datalib()
    review.summary( files(), elements )
    review.phonopy_summary( [ 'mp', 'phonondb' ] )

if __name__ == '__main__':
    main()
