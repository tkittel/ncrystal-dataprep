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


# Plots for the README: Bragg cross sections of the structures compared, and
# heat capacity and entropy against NIST-JANAF (with the phonon energies the
# entropy implies). Also the files for ncrystal-datalib: validation plots and
# the heat capacities and entropies of NIST-JANAF.

import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots, review

el = 'Sr'
table = 'Sr-002'
# Electronic heat capacity coefficient adopted by C. B. Alcock, M. W. Chase
# and V. P. Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1 (section on Sr),
# from Roberts 1957: 3.64(18) mJ/(K^2 mol).
gamma = 3.64e-3

def stdlib():
    return matutils.subdir( 'results' ) / fn

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Sr_sg225.ncmat (a=6.0847)', n, '-' ),
          ( 'COD 9008484 (Wyckoff 1963)', cif( 'cod_9008484.cif' ), ':' ),
          ( 'COD 9012726 (Hirst et al. 1956, 298K, a=6.076)',
            cif( 'cod_9012726.cif' ), ':' ),
          ( 'mp-76 (DFT, a=6.0672)', cif( 'mp-76.cif' ), '--' ) ], 0, 'Sr',
        wl = np.linspace( 0.5, 8.0, 751 ) )

def thermo():
    T, cp, S = compare.janaf( table, tmin = 100, tmax = 820 )
    dev = compare.plot_thermo( [ ( compare.old( 'Buchenau et al. 1984' ),
                                   stdlib() ) ], T, cp - gamma * T,
                               S - gamma * T, 'NIST-JANAF, less gamma T',
                               820 )
    for dc, ds in dev.values():
        for t, c, s in zip( T, dc, ds, strict = True ):
            if t in ( 100, 200, 298.15, 500, 800 ):
                print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {c:+.3f}, phonon '
                       f'energies from entropy {100 * s:+.1f}%' )

def fill():
    # Share of the msd at 293.15K carried by the E^2 part below the grid.
    E, g = compare.full_vdos( stdlib() )
    kt = compare.KB * 293.15
    w = g[1:] / E[1:] / np.tanh( E[1:] / ( 2 * kt ) )
    lo = E[1:] < E[50]
    tot = np.trapezoid( w, E[1:] ) + 2 * kt * g[1] / E[1]**2 * E[1]
    part = np.trapezoid( w[lo], E[1:][lo] ) + 2 * kt * g[1] / E[1]**2 * E[1]
    modes = np.trapezoid( g[:51], E[:51] )
    print( f'grid from {1e3 * E[50]:.2f} meV: {modes:.3f} of the modes and '
           f'{part / tot:.2f} of the msd at 293.15K below it' )

validation = """
# Validation of Sr_sg225.ncmat against evaluated heat capacities and
# entropies.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 50
xmax = 820

[[plot.data]]
literature = "janaf1998_sr"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 50
xmax = 820

[[plot.data]]
literature = "janaf1998_sr_entropy"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectra of Buchenau et al. 1984 are shown only \
as the density of states of their force constant model, the source of the \
spectrum of Sr_sg225.ncmat."
"""

comments = {
    'COMMENT_CP' : """Values of NIST-JANAF for fcc (alpha) strontium, less
    the electronic part. The harmonic heat capacity of Sr_sg225.ncmat, from
    phonons at room temperature, is 1.3%, 2.6% and 4.0% below at 100, 200
    and 298 K, as thermal expansion and anharmonicity allow. No evaluated
    values below 100 K, where the heat capacity tests the low energy part
    of the spectrum, are shown.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon energies
    there. Sr_sg225.ncmat is 1.6%, 1.7% and 2.0% below the values of
    NIST-JANAF (less the electronic part) at 100, 200 and 298 K, which
    implies phonon energies 1.7%, 3.0% and 4.3% lower than those of the
    spectrum (the values at 100 K and above also carry the evaluation of
    the calorimetry below 100 K). Below 4.2 meV the spectrum is filled as
    E^2 by NCrystal, which carries 35% of the mean squared displacement at
    293 K. No measured Debye-Waller factor of fcc strontium was found.""",
}

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    T, cp, S = compare.janaf( table, tmin = 100, tmax = 820 )
    r = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
          ' Thermochemical Tables, Fourth Edition, table Sr-002 (strontium,'
          ' alpha)', 'publication' : 'Journal of Physical and Chemical'
          ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
          'doi' : '10.18434/T42S31',
          'url' : 'https://janaf.nist.gov/tables/Sr-002.html' }
    origin = ( ' of fcc (alpha) strontium from 100 to 820 K, the values of'
               ' the table, including the electronic part. An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf1998_sr', r, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ],
        calculated = True )
    compare.export_literature(
        'janaf1998_sr_entropy', r, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ],
        calculated = True )

def main():
    plot_structures()
    thermo()
    fill()
    datalib()
    review.summary( [ ( 'Sr_sg225.ncmat', stdlib() ) ], [ el ] )
    print( 'msd at 20, 80K:', [ f'{review.msd_at( stdlib(), t )[el]:.5f}'
                                for t in ( 20, 80 ) ] )

if __name__ == '__main__':
    main()
