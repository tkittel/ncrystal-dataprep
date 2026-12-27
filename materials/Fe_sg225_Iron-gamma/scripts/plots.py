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


# Plots for the README: Bragg cross sections of the structures compared at
# 1300K, msd against the model of Sears and Shelley 1991, and heat capacity
# and entropy against NIST-JANAF in the range of the phase. Also the files
# for ncrystal-datalib (summary and the phonon spectrum).

import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots, review

el = 'Fe'
mass = 55.847
temp = 1300

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, fcc
# Fe: nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller
# factor, fitted to the density of states of Zarestky and Stassis 1987.
sears = ( 7.43, 357, 3.453, 0.543 )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def sears_msd( T ):
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( mass * nu ) / ( 8 * np.pi**2 )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg', temp )
    cif = lambda f: plots.bragg_from_cif( # noqa: E731
        inp / f, n.info, cfg = f'temp={temp}K' )
    review.plot_structures(
        [ ( 'Fe_sg225_Iron-gamma.ncmat (a=3.658, 1300K)', n, '-' ),
          ( 'COD 9012706 (Basinski et al. 1955, 1189K, a=3.639)',
            cif( 'cod_9012706.cif' ), ':' ),
          ( 'COD 9012714 (Basinski et al. 1955, 1661K, a=3.679)',
            cif( 'cod_9012714.cif' ), ':' ),
          ( 'mp-150 (DFT, a=3.6556)', cif( 'mp-150.cif' ), '--' ) ], 0,
        'gamma-Fe', temp = temp )
    for t in ( 293, 1184, 1300, 1665 ):
        print( f'Seki and Nagata: a at {t}K {3.5519 + 8.1593e-5 * t:.4f} Aa' )

def plot_msd():
    ts = [ 293, 1184, 1300, 1428, 1665 ]
    review.plot_msd( [ ( compare.old( 'Zarestky and Stassis 1987 (1428 K)' ),
                         stdlib() ) ], [ el ], [],
                     [ ( 'model of Sears and Shelley 1991 (same spectrum)',
                         t, { el : float( sears_msd( t ) ) } )
                       for t in ( 293, 1300 ) ], tmax = 1700 )
    for t in ts:
        print( f'msd at {t}K: file {review.msd_at( stdlib(), t )[el]:.5f}, '
               f'Sears and Shelley {sears_msd( t ):.5f} Aa^2' )

def thermo():
    # Harmonic Cv and S against NIST-JANAF in the range of the phase: the
    # differences hold electronic, magnetic and anharmonic parts.
    T, cp, S = compare.janaf( 'Fe-005', tmin = 1184, tmax = 1665 )
    E, g = compare.full_vdos( stdlib() )
    for t, c, s in zip( T, cp, S, strict = True ):
        if t in ( 1184, 1300, 1400, 1600, 1665 ):
            print( f'T={t:g}K: Cv {compare.cv( E, g, t ):.2f}, Cp {c:.2f}; '
                   f'S {compare.entropy( E, g, t ):.2f}, NIST-JANAF {s:.2f}'
                   ' J/(K mol)' )

validation = """
# Validation of Fe_sg225_Iron-gamma.ncmat: no measurements to compare with.

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of gamma-iron was found: the \
spectrum of Fe_sg225_Iron-gamma.ncmat is calculated from force constants \
fitted to phonons measured at 1428 K (Zarestky and Stassis 1987). No total \
cross sections or displacements of gamma-iron were found either."
"""

def main():
    plot_structures()
    plot_msd()
    thermo()
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    review.summary( [ ( fn, stdlib() ) ], [ el ], temp = temp )

if __name__ == '__main__':
    main()
