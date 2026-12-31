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


# Plots for the README: VDOS curves (old file, proposed curve of the 300K
# force constants of Gilat and Nicklow 1966, other candidates), msd against
# the measured B of Butt et al. 1988 and other models, its change with
# temperature against Nicklow and Young 1966 and Flinn and McManus 1963,
# heat capacity against Berg 1968, Phillips 1959 and Giauque and Meads 1941
# (with Dickson et al. 2019 and Morishita et al. 2011 as checks), total
# cross sections against EXFOR data. Also the parts of the cross
# section at eV energies.

import csv
import functools
import json
import tarfile
import tempfile

import NCrystal as NC
import numpy as np
import produce
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from ncdataprep import bvk, compare, matutils, plots, qe

fn = produce.fn
mass = produce.mass


kresch = produce.kresch
shells = produce.kresch_shells
model = produce.kresch_model

# Kresch et al., Table I: phonon entropy (kB/atom, +-0.03) from the DOS
# measured at each temperature.
kresch_S = { 10 : 0.001, 150 : 1.628, 300 : 3.462, 525 : 5.146,
             775 : 6.332 }

# N. M. Butt et al., Acta Cryst. A44 (1988) 396, Table 1: recommended
# (measured) B of Al at 293K and its uncertainty (Aa^2).
butt = ( 0.86, 0.01 )

# Debye temperatures digitised from figures (input/, see their headers):
# Theta_M' of the derivative of the Debye-Waller factor of Nicklow and Young
# 1966 (Fig. 4, 100 to 290K), and the X-ray Theta of Flinn and McManus 1963
# (Fig. 1, 4.2 to 400K, from differences of intensities between
# temperatures).
dw_slope_file = 'nicklow1966_fig4.csv'
dw_change_file = 'flinn1963_fig1.csv'

# Also digitised (input/, see their headers): the Debye temperatures of B
# (with zero-point motion, corrected for TDS) of McDonald 1967 (Fig. 4,
# neutrons, 300 to 860K) and Chipman 1960 (Fig. 3, X-rays, 80 to 880K), the
# DOS measured by Kresch et al. 2008 (Fig. 2, 10 to 775K) and the
# dispersion of Stedman and Nilsson 1966 (Fig. 2, 80 and 300K).
dw_neutron_file = 'mcdonald1967_fig4.csv'
dw_xray_file = 'chipman1960_fig3.csv'
dos_file = 'kresch2008_fig2.csv'
disp_file = 'stedman1966_fig2.csv'
# Chipman p. 2014: absolute uncertainty of his Theta (K), added in
# quadrature to the relative errors of the figure, and the relative error
# at room temperature (K), where the marker hides the error bar.
chipman_abs, chipman_rel300 = 10.0, 3.0
# Kresch et al. replaced the elastic peak below 8 meV by a model (Eq. 10).
dos_emin = 8.0
# Kresch et al., Eq. 9: standard deviation (meV) of the Gaussian resolution
# of LRMECS at energy E (meV), for comparing curves with their DOS.
def kresch_sigma( E ):
    return 1.2744 - 0.0071 * np.asarray( E )

# Directions of the panels of Fig. 2 of Stedman and Nilsson, as named in
# ncrystal-datalib: the panel, q = xi times the vector (units 2pi/a, xi up
# to the zone boundary), and the polarisations of the branches, fixed by
# symmetry along the direction (T doubly degenerate, T1 above T2).
directions = {
    'Gamma-X' : ( 'b', ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-K-X' : ( 'c', ( 1, 1, 0 ), 1.0,
                    ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 0, 0, 1 ) ),
                      ( 'T2', ( 1, -1, 0 ) ) ) ),
    'Gamma-L' : ( 'a', ( 1, 1, 1 ), 0.5,
                  ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Al: nu_m 9.75 THz, T_m
    # 468K, f_-2 4.029, f_2 0.445), above T=0.2 T_m.
    y = np.asarray( T ) / 468
    J = 2 * 4.029 * y + 1 / ( 6 * y ) - 0.445 / ( 360 * y**3 )
    return 39.904 * J / ( 26.982 * 9.75 ) / ( 8 * np.pi**2 )

# Validation plots for ncrystal-datalib. Cross sections: those it had, with
# Zhitarev 1981, Malik 1970 and the ultracold data at 33 and 95.5K added
# (Bally 1962 is left out: 25% above the other data beyond the Bragg cut-off).
# Heat capacity up to room temperature, the end of the measurements, where Cp
# is 4% above Cv. NIST-JANAF is left out: an evaluation, with only four values
# in this range, all covered by measurements. Dickson et al. 2019 is extra (an
# independent check, with larger uncertainties), Morishita et al. 2011 is left
# out (values below 20K to two or three digits, adds nothing). msd: the
# absolute values corrected for TDS (Butt et al., Chipman, McDonald), up to
# 900K to show the anharmonic rise. The slopes of Nicklow and Young have no
# format in ncrystal-datalib yet (README plot), and Flinn and McManus are left
# out (no TDS correction, scatter beyond their error bars). VDOS: all
# temperatures of Kresch et al., 300K by default. Dispersion: Stedman and
# Nilsson (300K, 80K extra) against the models with force constants that are
# data files (the own DFPT has no publication to cite, so it is only in the
# README plot). The files of the other candidates are extra.
line_reason = ( 'Each branch is computed from the force constants at steps'
                ' of 0.01 in xi, smooth by construction.' )
branch_reason = ( 'Branches are labelled by their polarisation, fixed by'
                  ' symmetry along each direction (checked as eigenvectors'
                  ' of the dynamical matrix): L along the wave vector, T'
                  ' (two equal branches) across it, and for [xi,xi,0] T1'
                  ' along [0,0,1] and T2 along [1,-1,0], as named by'
                  ' Stedman and Nilsson.' )
validation = f"""\
# Validation of {fn} against measured total cross sections, heat
# capacities, entropies, Debye-Waller factors, phonon spectra and phonon
# dispersion.

[[datafile]]
file = "Al_sg225_gn80.ncmat"
label = "Gilat and Nicklow 1966, 80K"
reason = "Phonons of the force constants fitted by Gilat and Nicklow 1966 \
to the dispersion measured at 80K: heat capacity within 2% of the measured \
one from 2 to 21K and 1 to 4% low from 20 to 100K (Al_sg225.ncmat 15 to \
19% high below 21K, 1 to 12% from 30 to 100K), but the mean squared \
displacement at 293K is 7% low and the entropy at 300K 2.6% low."
extra = true

[[datafile]]
file = "Al_sg225_kresch300.ncmat"
label = "Kresch et al. 2008, 300K"
reason = "Phonons of the force constants fitted by Kresch et al. 2008 to \
the phonon spectrum measured on a polycrystal at 300K: mean squared \
displacement at 293K 1.6% low (Al_sg225.ncmat 0.2% high), heat capacity 1 \
to 7% high below 21K and up to 11% at 30 to 50K (Al_sg225.ncmat 15 to 19% \
and 9 to 12%), but 3.1% (rms) from the phonon dispersion measured at 300K \
(Al_sg225.ncmat 1.8%), with the transverse branch at the X point 5% low."
extra = true

[[datafile]]
file = "Al_sg225_dfpt.ncmat"
label = "DFPT (Quantum ESPRESSO, PBE)"
reason = "Phonons calculated for NCrystal with DFPT in Quantum ESPRESSO \
7.6 (PBE functional, SG15 norm-conserving pseudopotential): heat capacity \
within 6.5% of the measured one from 2 to 100K, but the mean squared \
displacement at 293K is 7% low and the entropy at 300K 2.4% low. Its \
branches are 2.1% below the dispersion measured at 300K (mean, 3.7% rms) \
and close to that measured at 80K: the phonons at low temperatures."
extra = true

[[plot]]
kind = "total_xs"
title = "cold neutrons at 100, 300 and 800K"
cfg = ["temp=100K", "temp=300K", "temp=800K"]
comment = "Below the Bragg cut-off at 4.68 Aa only inelastic and \
incoherent scattering and absorption remain. There Palevsky et al. 1955 \
are 1 to 9% above Al_sg225.ncmat at 100 and 300 K, and Zhitarev 1981 at \
293 K within 1.5% (rms). At 800 K Palevsky et al. are 4 to 14% above, as \
the cell and the phonon spectrum of a data file are those of room \
temperature, while thermal expansion and anharmonic softening raise the \
inelastic scattering (and move the cut-off to longer wavelengths). The \
other data files give the same within 1%. The measured Bragg edges are \
smeared by the wavelength resolution: next to the cut-off measured and \
calculated values differ by up to a factor 1.8."
max_shown = 7
max_shown_reason = "One measured series for each temperature."

[[plot.data]]
exfor = "11782004"

[[plot.data]]
exfor = "41323002"

[[plot]]
kind = "total_xs"
title = "polycrystals and a single crystal"
cfg = ["", "bragg=0"]
comment = "The single crystal of Grabcev et al. 1979 is compared with the \
curves without Bragg scattering (bragg=0): from 1.0 to 4.5 Aa it is 2.3% \
above Al_sg225.ncmat (median of measured over calculated), 3.1% above \
Kresch et al. 2008, and 4.8% above Gilat and Nicklow 1966, 80K and DFPT, \
whose smaller displacements give less inelastic scattering. The \
polycrystal of Brown and Bollinger 1958 is 4 to 10% above the curve from \
0.3 to 3.9 Aa (median), with Bragg peaks up to 34% higher (texture) and \
edges smeared by the resolution."
xmin = 1e-07
xmax = 10
ymin = 0.3
ymax = 100

[[plot.data]]
exfor = "21017004"

[[plot.data]]
exfor = "11468002"

[[plot.data]]
exfor = "30528002"
note = "single crystal"

[[plot.data]]
exfor = "11361003"

[[plot.data]]
exfor = "10501003"
extra = true

[[plot]]
kind = "total_xs"
title = "ultracold neutrons"
cfg = ["temp=33K", "temp=95.5K", "temp=298K"]
comment = "Ultracold neutrons at three temperatures."
xmin = 1e-07
xmax = 1e-04

[[plot.data]]
exfor = "21017002"

[[plot.data]]
exfor = "21017003"

[[plot.data]]
exfor = "21017004"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The phonons of Al stiffen by about 3% on cooling, so the heat \
capacity of Al_sg225.ncmat, made for room temperature, is 15 to 19% above \
the measured one below 21 K, 9 to 12% at 30 to 50 K and 1% at 100 K. That \
of Gilat and Nicklow 1966, 80K is within 2% below 21 K and 1 to 4% low \
from 20 to 100 K, that of Kresch et al. 2008, 300K 1 to 7% high below \
21 K and up to 11% at 30 to 50 K, and DFPT within 6.5% from 2 to 100 K. \
Measured Cp is above Cv by 2.4% at 200 K and 4.1% at 300 K (thermal \
expansion, Giauque and Meads 1941), so the plot stops at room \
temperature. The relaxation calorimetry of Dickson et al. 2019 (on \
request, uncertainty 4 to 5%) is within 1.2% of Berg 1968 at 10 to 20 K \
and within 2.3% of Giauque and Meads from 25 K (lattice parts): against \
it, Al_sg225.ncmat is 16 to 17% high at 10 to 21 K, 9 to 15% at 29 to \
50 K and 2% at 100 K."
xmin = 2
xmax = 310

[[plot.data]]
literature = "phillips1959_al"
gamma = [1.340e-3, 1.360e-3]
gamma_reference = "10.1103/PhysRev.114.676"

[[plot.data]]
literature = "berg1968_al"
gamma = [1.340e-3, 1.360e-3]
gamma_reference = "10.1103/PhysRev.114.676"

[[plot.data]]
literature = "giauque1941_al"
gamma = [1.340e-3, 1.360e-3]
gamma_reference = "10.1103/PhysRev.114.676"

[[plot.data]]
literature = "dickson2019_al"
extra = true
gamma = [1.340e-3, 1.360e-3]
gamma_reference = "10.1103/PhysRev.114.676"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy of a phonon spectrum at a temperature tests the \
phonon energies at that temperature (no Cp - Cv correction is needed). \
Al_sg225.ncmat describes the phonons near room temperature: its entropy is \
within 0.1% of the measured one at 300K and 1.5% at 200K, but 6% high at \
100K and 12% at 50K, as the phonons of Al stiffen on cooling. Gilat and \
Nicklow 1966, 80K is within 1% at 50 to 100K, and 2.6% low at 300K, DFPT \
2.4% low at 300K, and Kresch et al. 2008, 300K 0.4% high at 300K."
xmin = 30
xmax = 310

[[plot.data]]
literature = "giauque1941_al_entropy"
gamma = [1.340e-3, 1.360e-3]
gamma_reference = "10.1103/PhysRev.114.676"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Measured B: Butt et al. 1988 at 293 K, and Chipman 1960 \
(X-rays) and McDonald 1967 (neutrons) from 80 to 880 K, both digitised \
from figures, with the uncertainty of their absolute scale. Above room \
temperature the measured values rise faster than any curve from a fixed \
phonon spectrum: Al_sg225.ncmat is 11% below them at 485 K and 32% \
at 863 K, from anharmonicity and thermal expansion. Nicklow and \
Young 1966 measured the slope of the displacement against temperature \
from 100 to 290 K by X-ray diffraction: near 290 K it is 2% below that of \
Al_sg225.ncmat and 6% above that of Gilat and Nicklow 1966, 80K. Near \
100 K it is 7% below that of Al_sg225.ncmat, and within 1% of that of \
Gilat and Nicklow 1966, 80K. At 293 K Kresch et al. 2008, 300K is 1.6% \
below Butt et al., Gilat and Nicklow 1966, 80K and DFPT 7% below."
xmin = 2
xmax = 900

[[plot.data]]
literature = "butt1988_al"
element = "Al"

[[plot.data]]
literature = "chipman1960_al"
element = "Al"

[[plot.data]]
literature = "mcdonald1967_al"
element = "Al"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
comment = "Measured on a polycrystal by Kresch et al. 2008 (digitised \
from a figure), with the instrument resolution (1.2 meV) not removed, and \
only from 8 meV (below, it was not measured). The spectrum softens by 3.2% \
from 10 to 300 K. At 300 K its mean energy above 8 meV is 2.5% below that \
of Al_sg225.ncmat (broadened by the resolution), 1.3% below that of \
Kresch et al. 2008, 300K (fitted to it), and 4 to 5% below those of \
Gilat and Nicklow 1966, 80K and DFPT. As Al scatters coherently, the \
scale of a spectrum measured on a polycrystal is less certain than that \
of the dispersion measured on a single crystal."

[[plot.data]]
literature = "kresch2008_al"
element = "Al"
extra_temperatures = [10, 150, 525, 775]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = "Measured at 300 K and 80 K by Stedman and Nilsson 1966, \
digitised from a figure, against the branches of the force constants \
behind Al_sg225.ncmat (Gilat and Nicklow 1966, 300 K) and the other data \
files with force constants. xi is along [xi,0,0], [xi,xi,0] and \
[xi,xi,xi] in reciprocal units of the cubic cell. At 300 K the measured \
energies are within 1.8% (rms) of the branches of Al_sg225.ncmat, 3.1% of \
those of Kresch et al. 2008, 300K, whose transverse branch is 5% low at \
the X point, and 3.1% of those of Gilat and Nicklow 1966, 80K (2.4% low \
on average). The branches of the DFPT calculation (2.1% low at 300 K, \
3.7% rms) have no publication to cite, so they are not shown."

[[plot.data]]
literature = "stedman1966_al"
extra_temperatures = [80]

[[plot.data]]
literature = "gilat1966_al_300k"
line = true
line_reason = "{line_reason}"
branch_reason = "{branch_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "kresch2008_al_300k"
line = true
line_reason = "{line_reason}"
branch_reason = "{branch_reason}"
vdos_of_datafile = "Al_sg225_kresch300.ncmat"

[[plot.data]]
literature = "gilat1966_al_80k"
line = true
line_reason = "{line_reason}"
branch_reason = "{branch_reason}"
vdos_of_datafile = "Al_sg225_gn80.ncmat"
extra = true
"""


# N. E. Phillips, Phys. Rev. 114 (1959) 676, p. 683: Cn = gamma T + beta T^3
# with gamma (J/(K^2 mol)) and the Debye temperature at 0K (K).
gamma = 1.350e-3
phillips_theta = ( 427.7, 1.0 )

# G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487, Table II: moments
# omega_-2, omega_-1, omega_0, omega_2, omega_4, omega_6 (1e13 rad/s) of
# the VDOS of their 80K and 300K models, to check our evaluation.
gilat_moments = { 80 : ( 5.303, 5.206, 5.207, 5.335, 5.473, 5.591 ),
                  300 : ( 5.094, 5.029, 5.051, 5.201, 5.367, 5.497 ) }

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as floats (nan
    # where empty).
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    rows = list( csv.reader( r for r in lines if not r.startswith( '#' ) ) )
    return np.array( [ [ x or 'nan' for x in r ] for r in rows[1:] ],
                     dtype = float )

def measured_lattice_cp():
    # Temperatures and lattice heat capacities (Cp - gamma T, J/(K mol))
    # measured by Berg 1968 and by Phillips 1959 (above 2K, where the lattice
    # part is above 6%), without the two inconsistent rows (see README).
    b = table( 'berg1968_table2.csv' )
    b = b[ b[:, 0] != 14.581 ]
    p = table( 'phillips1959_table2.csv' )
    p = p[ ( p[:, 0] > 2 ) & ( p[:, 0] != 3.0774 ) ]
    return ( ( b[:, 0], b[:, 1] - gamma * b[:, 0] ),
             ( p[:, 0], 1e-3 * p[:, 1] - gamma * p[:, 0] ) )

def giauque():
    # Cp (J/(K mol)) measured by Giauque and Meads 1941 (Table I), and their
    # smoothed Cp, Cv and S (Table III). They take 1 cal = 4.1833
    # international joules, 4.184 J within 0.01%.
    m, s = ( table( f'giauque1941_table{n}.csv' ) for n in ( 1, 3 ) )
    return ( m[:, 0], 4.184 * m[:, 1] ), ( s[:, 0], *( 4.184 * s[:, 1:].T ) )

def thermoml( name, n ):
    # Data set n of input/<name>_thermoml.json: T (K), Cp (J/(K mol)) and
    # expanded uncertainty (95%).
    d = json.loads( ( matutils.subdir( 'input' )
                      / f'{name}_thermoml.json' ).read_text() )
    p = next( p for p in d['PureOrMixtureData']
              if p['nPureOrMixtureDataNumber'] == n )
    return np.array( [ ( v['VariableValue'][0]['nVarValue'],
                         v['PropertyValue'][0]['nPropValue'],
                         v['PropertyValue'][0]['CombinedUncertainty']
                         ['nCombExpandUncertValue'] )
                       for v in p['NumValues'] ] ).T

def checks_cp():
    # The Cp measured by Dickson et al. 2019 (data set 2) and Morishita et
    # al. 2011 (data set 10), as {label: (T, Cp, uncertainty)}.
    return { 'Dickson et al. 2019' : thermoml( 'dickson2019', 2 ),
             'Morishita et al. 2011' : thermoml( 'morishita2011', 10 ) }

def lattice_sel( T, c, u ):
    # Points whose lattice part Cp - gamma T is known to 10% or better.
    return u / ( c - gamma * T ) < 0.1

def berg_lattice( T ):
    # Lattice heat capacity of Berg 1968 at T (2.77 to 20.6K), interpolated
    # in its Debye temperature.
    ( tb, cb ), _ = measured_lattice_cp()
    o = np.argsort( tb )
    th = np.interp( T, tb[o], theta( tb[o], cb[o] ) )
    return np.array( [ compare.cv( *compare.debye_vdos( x ), t )
                       for x, t in zip( th, T, strict = True ) ] )

def giauque_cp( T ):
    # Cp of Giauque and Meads 1941 (Table III, smoothed) at T (from 25K),
    # interpolated as ln Cp against ln T.
    _, ( ts, cps, _, _ ) = giauque()
    return np.exp( CubicSpline( np.log( ts ), np.log( cps ) )( np.log( T ) ) )

def entropy_298( T, c, u ):
    # Entropy (J/(K mol)) at 298.1K from Cp/T (trapezoids, from that of gamma
    # T and a T^3 lattice part at the first point), and its uncertainty for
    # fully correlated errors of Cp.
    t = np.append( T[T < 298.1], 298.1 )
    trap = lambda y: ( 0.5 * ( y[1:] + y[:-1] ) * np.diff( t ) ).sum() # noqa: E731
    S0 = gamma * T[0] + ( c[0] - gamma * T[0] ) / 3
    return ( S0 + trap( np.interp( t, T, c ) / t ),
             u[0] / 3 + trap( np.interp( t, T, u ) / t ) )

def theta( T, c ):
    # Debye temperatures with the heat capacities c (J/(K mol)) at T.
    return np.array( [ brentq( lambda th, t = t, x = x: compare.cv(
        *compare.debye_vdos( th ), t ) - x, 50, 2000 ) for t, x in zip(
            T, c, strict = True ) ] )

def mesh_cv( Ew, T ):
    # Harmonic Cv (J/(K mol)) of mesh energies and weights at T.
    E, w = Ew
    x = 1e-3 * E / ( compare.KB * T )
    return 3 * compare.R * ( ( x**2 * np.exp( -x ) / ( -np.expm1( -x ) )**2
                               ).mean( axis = 1 ) * w ).sum()

def moments( Ew ):
    # omega_n (1e13 rad/s) as in Gilat and Nicklow, Eqs. 7 and 8.
    E, w = Ew
    om, ww = E / 6.582119569, np.repeat( w[:, None], 3, 1 ) / 3
    m = { n : ( ( n + 3 ) / 3 * ( ww * om**n ).sum() )**( 1 / n )
          for n in ( -2, -1, 2, 4, 6 ) }
    m[0] = np.exp( 1 / 3 + ( ww * np.log( om ) ).sum() )
    return [ m[n] for n in ( -2, -1, 0, 2, 4, 6 ) ]

def theta0( shells ):
    # Debye temperature at T->0 (K) from the sound velocities of a model.
    u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    a = 4.04958
    hv = bvk.energies( shells, mass, 1e-4 * u ) / ( 2e-4 * np.pi / a )
    ed3 = 18 * np.pi**2 / ( a**3 / 4 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return ed3**( 1 / 3 ) * 1e-3 / compare.KB

def files():
    return ( ( compare.old( 'Togo and Tanaka 2015, digitised' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Gilat and Nicklow 1966, 300K model' ),
               matutils.subdir( 'output' ) / fn ),
             ( compare.candidate( 'Kresch et al. 2008, 300K model' ),
               matutils.subdir( 'output' )
               / fn.replace( '.ncmat', '_kresch300.ncmat' ) ),
             ( compare.candidate( 'own DFPT (PBE)' ), matutils.subdir(
                 'output' ) / fn.replace( '.ncmat', '_dfpt.ncmat' ) ) )

def curves():
    # Label, VDOS (E in eV, g), msd(T), Cv(T) and S(T) of each candidate: the
    # data files and the force constant models not in a file.
    out = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        out.append( ( lbl, ( E, g ), lambda t, f = f: NC.createInfo(
            f'{f};temp={t}K' ).atominfos[0].msd,
            lambda t, c = ( E, g ): compare.cv( *c, t ),
            lambda t, c = ( E, g ): compare.entropy( *c, t ) ) )
    gn80 = compare.candidate( 'Gilat and Nicklow 1966, 80K model' )
    for lbl, Ew in ( ( gn80, produce.gilat_model( 80 ) ), ):
        c = bvk.vdos( Ew, 0.2 )
        out.append( ( lbl, c, lambda t, Ew = Ew: bvk.msd( Ew, mass, t ),
                      lambda t, Ew = Ew: mesh_cv( Ew, t ),
                      lambda t, c = c: compare.entropy( *c, t ) ) )
    return out

def plot_msd( plt, cs ):
    # msd of the candidates against temperature, of each model of Kresch et
    # al. at its own temperature, the model of Sears and Shelley and the
    # measured B of Butt et al.
    T = np.linspace( 5, 900, 90 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, msd, _, _ ), st in zip( cs, compare.styles(
            [ c[0] for c in cs ] ), strict = True ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 20, 150, 293.15, 525, 775K', ' '.join(
            f'{msd( t ):.5f}' for t in ( 20, 150, 293.15, 525, 775 ) ),
            'Aa^2' )
    tk = list( kresch )
    mk = [ bvk.msd( model( t ), mass, t ) for t in tk ]
    ax.plot( tk, mk, 'D', ms = 4, color = 'C2', mfc = 'none', label =
             'force constants of Kresch et al. 2008 at their temperature' )
    ts = np.array( [ 100, 200, 293, 400, 500, 600, 700, 800, 900 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C4', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o',
                 ms = 4, mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2,'
                                           ' Butt et al. 1988' ) )
    for ( name, t, B, dB ), mk in zip( measured_b(), ( '^', 'v' ),
                                       strict = True ):
        ax.errorbar( t, B / b, dB / b, fmt = mk, ms = 4, mfc = 'none',
                     color = 'k', capsize = 2, lw = 0.8,
                     label = compare.measured( f'{name} (digitised)' ) )
        print( f'{name}: msd at', ' '.join(
            f'{x:.0f}K {y / b:.5f}({e / b:.5f})' for x, y, e in zip(
                t, B, dB, strict = True ) ), 'Aa^2' )
        for lbl, _, msd, _, _ in cs:
            r = np.array( [ msd( x ) for x in t ] ) / ( B / b )
            print( f'  {lbl}: curve/measured', ' '.join(
                f'{x:.0f}K {y:.3f}' for x, y in zip( t, r, strict = True ) ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 900 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t in tk:
        E, w = model( t )
        print( f'Kresch et al. {t}K set: msd at 293.15K '
               f'{bvk.msd( ( E, w ), mass, 293.15 ):.5f}, at {t}K '
               f'{bvk.msd( ( E, w ), mass, t ):.5f} Aa^2, mean energy '
               f'{np.average( E.mean( axis = 1 ), weights = w ):.3f} meV, '
               f'Theta_D(0) {theta0( shells( t ) ):.1f}K' )
    print( f'Sears and Shelley: msd at 293K {sears_msd( 293 ):.5f}, Butt '
           f'et al. {butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )

def measured_b():
    # B (Aa^2) and its uncertainty at the temperatures of McDonald 1967 and
    # Chipman 1960, from their Debye temperatures (Eq. 3 of McDonald, the
    # Debye msd of NCrystal times 8 pi^2) and error bars, as (name, T, B,
    # dB) for each.
    out = []
    for name, f in ( ( 'McDonald 1967', dw_neutron_file ),
                     ( 'Chipman 1960', dw_xray_file ) ):
        T, th, e = table( f ).T
        if f == dw_xray_file:
            e = np.hypot( np.where( np.isnan( e ), chipman_rel300, e ),
                          chipman_abs )
        b = 8 * np.pi**2
        B = np.array( [ b * debye_msd( x, t )
                        for x, t in zip( th, T, strict = True ) ] )
        dB = np.array( [ 0.5 * b * ( debye_msd( x - d, t )
                                     - debye_msd( x + d, t ) )
                         for x, d, t in zip( th, e, T, strict = True ) ] )
        out.append( ( name, T, B, dB ) )
    return out

def debye_msd( th, T ):
    # msd (Aa^2) at T of a Debye model with Debye temperature th (NCrystal).
    return NC.debyeIsotropicMSD( debye_temperature = th, temperature = T,
                                 mass = mass )

def slope( msd, T, d = 5.0 ):
    # dmsd/dT (Aa^2/K) at T of a curve, with its phonon spectrum fixed.
    return ( msd( T + d ) - msd( T - d ) ) / ( 2 * d )

def theta_slope( msd, T ):
    # Theta_M' of Nicklow and Young (Eq. 11): the Debye temperature of the
    # Debye model with the same dmsd/dT at T (at fixed volume).
    s = slope( msd, T )
    return brentq( lambda th: slope( lambda t: debye_msd( th, t ), T ) - s,
                   100, 2000 )

def plot_debyewaller( plt, cs ):
    # Changes of the msd with temperature: Theta_M' of the curves against
    # Nicklow and Young (top), and the msd from 4.2K against that of the
    # Theta of Flinn and McManus (bottom).
    ny, fl = table( dw_slope_file ), table( dw_change_file )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    T = np.linspace( 60, 320, 27 )
    for ( lbl, _, msd, _, _ ), st in zip( cs, compare.styles(
            [ c[0] for c in cs ] ), strict = True ):
        axs[0].plot( T, [ theta_slope( msd, t ) for t in T ], label = lbl,
                     **st )
        th = [ theta_slope( msd, t ) for t in ny[:, 0] ]
        print( f"{lbl}: Theta_M' at", ' '.join(
            f'{t:g}K {x:.1f}K' for t, x in zip( ny[:, 0], th, strict = True ) ),
               '; Nicklow and Young/curve-1', ' '.join(
                   f'{100 * ( y / x - 1 ):+.1f}%' for y, x in zip(
                       ny[:, 2], th, strict = True ) ) )
        axs[1].plot( np.linspace( 4.2, 420, 60 ), [
            msd( t ) - msd( 4.2 ) for t in np.linspace( 4.2, 420, 60 ) ],
                     label = lbl, **st )
        print( f'{lbl}: msd(T)-msd(4.2K) at', ' '.join(
            f'{t:g}K {msd( t ) - msd( 4.2 ):.5f}' for t in fl[1:, 0] ), 'Aa^2' )
    axs[0].errorbar( ny[:, 0], ny[:, 2], ny[:, 3], fmt = 'o', ms = 4,
                     mfc = 'none', color = 'k', capsize = 3, label =
                     compare.measured( 'Nicklow and Young 1966 (Fig. 4)' ) )
    print( 'Nicklow and Young: Theta_M\' at', ' '.join(
        f'{t:g}K {y:.1f}({e:.1f})K' for t, _, y, e in ny ) )
    def dmsd( th, t ):
        return debye_msd( th, t ) - debye_msd( fl[0, 2], fl[0, 0] )
    d = np.array( [ dmsd( th, t ) for t, _, th, _ in fl ] )
    lo = np.array( [ dmsd( th + e, t ) for t, _, th, e in fl ] )
    hi = np.array( [ dmsd( th - e, t ) for t, _, th, e in fl ] )
    axs[1].errorbar( fl[:, 0], d, [ d - lo, hi - d ], fmt = 's', ms = 4,
                     mfc = 'none', color = 'k', capsize = 3, label =
                     compare.measured( 'Flinn and McManus 1963 (Fig. 1)' ) )
    print( 'Flinn and McManus: msd(T)-msd(4.2K) at', ' '.join(
        f'{t:g}K {x:.5f} ({a:.5f} to {b:.5f})' for t, x, a, b in zip(
            fl[1:, 0], d[1:], lo[1:], hi[1:], strict = True ) ), 'Aa^2' )
    axs[0].set_xlim( 50, 330 )
    axs[0].set_ylim( 370, 420 )
    axs[0].set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( "Debye temperature of dmsd/dT [K]\n(Theta_M' of "
                       'Nicklow and Young)' )
    axs[0].legend( frameon = False, fontsize = 7, ncols = 2,
                   loc = 'lower left' )
    axs[1].set_xlim( 0, 420 )
    axs[1].set_ylim( 0, None )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'msd(T) - msd(4.2K) [Aa^2]' )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'debyewaller.svg' )

def stedman():
    # Phonon energies digitised from Fig. 2 of Stedman and Nilsson 1966:
    # {(direction, T): (xi, E in meV)}, sorted by xi.
    lines = ( matutils.subdir( 'input' ) / disp_file ).read_text()
    rows = list( csv.DictReader( r for r in lines.splitlines()
                                 if not r.startswith( '#' ) ) )
    out = {}
    for name, ( panel, *_ ) in directions.items():
        for T in ( 80, 300 ):
            r = sorted( ( float( x['xi'] ), float( x['E'] ) ) for x in rows
                        if x['panel'] == panel and int( x['T'] ) == T )
            x, y = zip( *r, strict = True )
            out[name, T] = ( np.array( x ), np.array( y ) )
    return out

def bvk_branches( shells, name, xi ):
    # Energies (meV) of the branches of a force constant model along a
    # direction at xi: {label: array}. Each polarisation of directions is an
    # eigenvector of the dynamical matrix there (checked), so its energy is
    # hbar sqrt(e.D.e).
    _, v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    out = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ), atol = 1e-9 * D.max() )
        out[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return out

@functools.cache
def dfpt_phonopy():
    # Phonopy object of the own DFPT force constants (output/dfpt_fc.tar.xz,
    # q-grid of scripts/dft.py).
    with tempfile.TemporaryDirectory() as d:
        f = matutils.subdir( 'output' ) / 'dfpt_fc.tar.xz'
        with tarfile.open( f ) as t:
            t.extractall( d, filter = 'data' )
        return qe.phonopy_from_fc( d, ( 8, 8, 8 ) )

def dfpt_branches( name, xi ):
    # As bvk_branches, for the own DFPT force constants: E^2 = e.D.e, the sum
    # over modes of |e.v|^2 E_mode^2, checked to be an eigenvalue (modes
    # with overlap above 0.001 within 1% in E^2) beyond xi = 0.05, where the
    # acoustic sum rule mixes modes. xi is relative to the zone of the
    # relaxed cell of the calculation.
    _, v, _, pol = directions[name]
    ph = dfpt_phonopy()
    cell = ph.primitive.cell
    a = np.linalg.norm( cell[0] ) * 2**0.5
    qred = np.outer( xi, v ) @ cell.T / a
    ph.run_qpoints( qred, with_eigenvectors = True )
    f2 = ( ph.qpoints.frequencies * 4.135667696 )**2
    out = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        ov = np.abs( np.einsum( 'i,qij->qj', e,
                                ph.qpoints.eigenvectors ) )**2
        E2 = ( ov * f2 ).sum( axis = 1 )
        bad = ( ov > 1e-3 ) & ( np.abs( f2 - E2[:, None] )
                                > 0.01 * E2[:, None] )
        assert not bad[ xi > 0.05 ].any(), name
        out[lbl] = np.sqrt( E2 )
    return out

def dispersion_models():
    # Label and function (direction, xi) -> branches of each candidate with
    # force constants.
    return [ ( compare.proposed( 'Gilat and Nicklow 1966, 300K model' ),
              lambda n, x: bvk_branches( produce.gilat_shells( 300 ), n, x ) ),
            ( compare.candidate( 'Kresch et al. 2008, 300K model' ),
              lambda n, x: bvk_branches( produce.kresch_shells( 300 ), n,
                                         x ) ),
            ( compare.candidate( 'own DFPT (PBE)' ), dfpt_branches ),
            ( compare.candidate( 'Gilat and Nicklow 1966, 80K model' ),
              lambda n, x: bvk_branches( produce.gilat_shells( 80 ), n, x ) ) ]

def plot_dispersion( plt ):
    # Branches of the candidates with force constants against the energies
    # of Stedman and Nilsson at 80 and 300K. Printed: mean and rms of
    # measured/calculated-1 (nearest branch) by temperature and direction.
    meas = stedman()
    models = dispersion_models()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.0 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 1.0, 0.87 ) )
    for ax, ( name, ( _, _, xmax, _ ) ) in zip( axs, directions.items(),
                                                strict = True ):
        xi = np.linspace( 0, xmax, 101 )
        for ( lbl, f ), st in zip( models, compare.styles(
                [ m[0] for m in models ] ), strict = True ):
            for i, y in enumerate( f( name, xi ).values() ):
                ax.plot( xi, y, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : min( st.get( 'lw', 1 ), 1.2 ) } )
        for T, mfc in ( ( 80, 'k' ), ( 300, 'none' ) ):
            x, y = meas[name, T]
            ax.plot( x, y, 'o', ms = 3, mfc = mfc, color = 'k', mew = 0.7,
                     label = compare.measured(
                         f'Stedman and Nilsson 1966, {T}K (digitised)' ) )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 42 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for lbl, f in models:
        for T in ( 80, 300 ):
            r = {}
            for name in directions:
                x, y = meas[name, T]
                c = np.array( list( f( name, x ).values() ) ).T
                near = c[ np.arange( len( y ) ),
                          np.argmin( np.abs( c - y[:, None] ), axis = 1 ) ]
                r[name] = y / near - 1
            a = np.concatenate( list( r.values() ) )
            print( f'{lbl}: Stedman and Nilsson {T}K/curve-1 mean '
                   f'{100 * a.mean():+.1f}% rms '
                   f'{100 * np.sqrt( ( a**2 ).mean() ):.1f}% ({len( a )}'
                   ' points);', ' '.join(
                       f'{n} {100 * v.mean():+.1f}%/'
                       f'{100 * np.sqrt( ( v**2 ).mean() ):.1f}%'
                       for n, v in r.items() ) )

def plot_heatcapacity( plt, cs ):
    # Debye temperatures of the lattice heat capacity below 25K against Berg
    # 1968, Phillips 1959 and Giauque and Meads 1941, and Cv against the Cp
    # of Giauque and Meads (minus gamma T) above 25K, with their Cv for Cp-Cv.
    # Dickson et al. 2019 and Morishita et al. 2011 as checks of both.
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    T = np.linspace( 1.5, 25, 48 )
    ( tb, cb ), ( tp, cp ) = measured_lattice_cp()
    ( tg, cg ), ( ts, cps, cvs, Ss ) = giauque()
    lg = cg - gamma * tg
    lo = tg < 25
    i = ( tb > 10 ) & ( tb < 20 )
    m = ( tg > 20 ) & ( tg < 100 )
    near = [ np.abs( tg - t ).argmin() for t in ( 20, 30, 50, 100, 200, 300 ) ]
    k = [ np.abs( ts - t ).argmin() for t in ( 100, 200, 300 ) ]
    s298 = Ss[ ts == 298.1 ][0] - gamma * 298.1
    for ( lbl, _, _, cv, S ), st in zip( cs, compare.styles(
            [ c[0] for c in cs ] ), strict = True ):
        axs[0].plot( T, theta( T, [ cv( t ) for t in T ] ), label = lbl, **st )
        r = np.array( [ cv( t ) for t in tg ] ) / lg
        axs[1].plot( tg[~lo], r[~lo] - 1, 'o', ms = 2.5, color = st['color'],
                     label = lbl )
        rb = np.array( [ cv( t ) for t in tb ] ) / cb
        print( f'{lbl}: Cv/(Cp-gamma T) of Berg {rb[0]:.3f} at {tb[0]}K, '
               f'{rb[i].min():.3f} to {rb[i].max():.3f} at 10 to 20K; of '
               'Giauque and Meads', ' '.join( f'{tg[j]:g}K {r[j]:.3f}'
                                              for j in near ),
               f'({r[m].min():.3f} to {r[m].max():.3f} at 20 to 100K)'
               '; Cv/(Cv-gamma T) of their Table III', ' '.join(
                   f'{ts[j]:g}K {cv( ts[j] ) / ( cvs[j] - gamma * ts[j] ):.3f}'
                   for j in k ),
               f'; S-(S-gamma T) at 298.1K {S( 298.1 ) - s298:+.2f} J/(K mol)' )
    hi = ts >= 25
    axs[1].plot( ts[hi], ( ( cvs - gamma * ts ) / ( cps - gamma * ts ) - 1
                           )[hi], color = 'k', lw = 1, label = compare.measured(
                               'Cv of Giauque and Meads 1941 (Table III)' ) )
    print( 'Giauque and Meads: (Cp-Cv)/Cv at', ' '.join(
        f'{ts[j]:g}K {100 * ( cps[j] / cvs[j] - 1 ):.1f}%' for j in k ) )
    j = ( tg < 21.5 ) & ( tg > 15 )
    o = np.argsort( tb )
    rg = cg[j] / np.interp( tg[j], tb[o], ( cb + gamma * tb )[o] )
    print( 'Giauque and Meads Cp/Berg-1 at', ' '.join(
        f'{t:g}K {100 * ( x - 1 ):+.1f}%' for t, x in zip(
            tg[j], rg, strict = True ) ) )
    Tj, cpj, Sj = compare.janaf( 'Al-001' )
    print( 'NIST-JANAF/Giauque and Meads (Table III)-1: Cp at', ' '.join(
        f'{t:g}K {100 * ( cpj[Tj == t][0] / cps[ ts == u ][0] - 1 ):+.1f}%'
        for t, u in ( ( 100, 100 ), ( 200, 200 ), ( 298.15, 298.1 ) ) ),
           f'; S at 298.15K {Sj[Tj == 298.15][0]:.3f}, Giauque and Meads '
           f'{Ss[ ts == 298.1 ][0]:.3f} J/(K mol)' )
    axs[0].plot( tb, theta( tb, cb ), 'o', ms = 3, color = 'k', mfc = 'none',
                 label = compare.measured( 'Berg 1968' ) )
    axs[0].plot( tp, theta( tp, cp ), 's', ms = 3, color = 'k', mfc = 'none',
                 label = compare.measured( 'Phillips 1959' ) )
    axs[0].plot( tg[lo], theta( tg[lo], lg[lo] ), '^', ms = 4, color = 'k',
                 mfc = 'none', label = compare.measured(
                     'Giauque and Meads 1941' ) )
    for ( name, ( t, c, u ) ), mk in zip( checks_cp().items(), ( 'x', '+' ),
                                          strict = True ):
        mb = ( t >= tb.min() ) & ( t <= tb.max() )
        cl = berg_lattice( t[mb] )
        rt = c[mb] / ( cl + gamma * t[mb] ) - 1
        rl = ( c[mb] - gamma * t[mb] ) / cl - 1
        q = t[mb] >= 10
        h = t >= 25
        rg = ( c[h] - gamma * t[h] ) / ( giauque_cp( t[h] ) - gamma * t[h] ) - 1
        hh = t[h] >= 150
        print( f'{name}: uncertainty (95%) {100 * ( u / c ).min():.2g} to'
               f' {100 * ( u / c ).max():.2g}%; Cp/Berg-1 {100 * rt.min():+.1f}'
               f' to {100 * rt.max():+.1f}% at {t[mb][0]:g} to {t[mb][-1]:g}K'
               f' ({len( rt )} points, mean {100 * rt.mean():+.1f}%), lattice'
               f' part from 10K {100 * rl[q].min():+.1f} to'
               f' {100 * rl[q].max():+.1f}%; (Cp-gamma T)/that of Giauque and'
               f' Meads (Table III)-1 {100 * rg.min():+.1f} to'
               f' {100 * rg.max():+.1f}% at {t[h][0]:g} to {t[h][-1]:g}K'
               f' (mean {100 * rg.mean():+.1f}%, from 150K'
               f' {100 * rg[hh].min():+.1f} to {100 * rg[hh].max():+.1f}%)' )
        Sc, Su = entropy_298( t, c, u )
        print( f'{name}: S at 298.1K from Cp/T {Sc:.2f}({100 * Su:.0f})'
               f' J/(K mol), Giauque and Meads (Table III)'
               f' {Ss[ ts == 298.1 ][0]:.2f}; S-(S-gamma T) at 298.1K',
               ' '.join( f'{lbl.split( ":" )[-1].strip()}'
                         f' {S( 298.1 ) - Sc + gamma * 298.1:+.2f}'
                         for lbl, _, _, _, S in cs ) )
        s = lattice_sel( t, c, u )
        ls = c[s] - gamma * t[s]
        for lbl, _, _, cv, _ in cs:
            r = np.array( [ cv( x ) for x in t[s] ] ) / ls
            j = [ np.abs( t[s] - x ).argmin() for x in ( 10, 20, 30, 50, 100,
                                                         200, 300 ) ]
            a, b = ( t[s] >= 10 ) & ( t[s] <= 21 ), ( t[s] >= 29 ) & (
                t[s] <= 51 )
            print( f'  {lbl}: Cv/(Cp-gamma T) of {name}', ' '.join(
                f'{t[s][k]:g}K {r[k]:.3f}' for k in j ),
                   f'({r[a].min():.3f} to {r[a].max():.3f} at 10 to 21K,'
                   f' {r[b].min():.3f} to {r[b].max():.3f} at 29 to 51K)' )
        low = s & ( t < 25 )
        axs[0].plot( t[low], theta( t[low], c[low] - gamma * t[low] ), mk,
                     ms = 4, color = 'k', label = compare.measured( name ) )
        axs[1].plot( t[h], rg, mk, ms = 3, color = 'k', label =
                     compare.measured( f'{name}, Cp - gamma T' ) )
    axs[0].errorbar( [ 0.3 ], [ phillips_theta[0] ], [ phillips_theta[1] ],
                     fmt = 'D', ms = 4, color = 'k', capsize = 3, label =
                     compare.measured( 'Phillips 1959, T->0 (427.7(10)K)' ) )
    axs[0].set_xlim( 0, 25 )
    axs[0].set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( 'Debye temperature of the\nlattice heat capacity [K]' )
    axs[0].legend( frameon = False, fontsize = 7, ncols = 2 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlim( 0, 310 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1\n(Cp of Giauque and Meads'
                       ' 1941)' )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def entropies( cs ):
    # Harmonic entropy of the curves against the phonon entropy measured by
    # Kresch et al., and the shift of the phonon energies it implies.
    T = [ t for t in kresch_S if t > 10 ]
    S = [ kresch_S[t] * compare.R for t in T ]
    for lbl, c, *_ in cs:
        d = compare.softening( *c, T, S )
        print( f'{lbl}: energies from the entropy of Kresch et al.', ' '.join(
            f'{t}K {100 * x:+.1f}%' for t, x in zip( T, d, strict = True ) ) )
    for t, s in zip( T, S, strict = True ):
        c = bvk.vdos( model( t ), 0.05 )
        print( f'Kresch et al. {t}K set: entropy at {t}K '
               f'{compare.entropy( *c, t ) / compare.R:.3f} kB/atom, '
               f'measured {s / compare.R:.3f}' )

def bragg():
    # Change of the powder Bragg cross section from the file to the others.
    wl = ( 0.5, 1.0, 2.0, 4.0 )
    for t in ( 293.15, 20 ):
        xs = [ [ NC.createScatter( f'{f};temp={t}K;comp=coh_elas' ).xsect(
            wl = w ) for w in wl ] for _, f in files() ]
        for ( lbl, _ ), x in zip( files()[1:], xs[1:], strict = True ):
            print( f'{lbl}: Bragg at {t:g}K against the file, at',
                   ' '.join( f'{w:g}Aa {100 * ( a / b - 1 ):+.1f}%' for
                             w, a, b in zip( wl, x, xs[0], strict = True ) ) )

def check_gilat():
    # Our evaluation of the models of Gilat and Nicklow against their moments.
    for t, ref in gilat_moments.items():
        m = moments( produce.gilat_model( t ) )
        print( f'Gilat and Nicklow {t}K model: omega_n (n=-2,-1,0,2,4,6)',
               ' '.join( f'{x:.3f}' for x in m ), 'against Table II',
               ' '.join( f'{x:.3f}' for x in ref ), f'(1e13 rad/s), '
               f'Theta_D(0) {theta0( produce.gilat_shells( t ) ):.1f}K' )

def epithermal():
    # Parts of the scattering cross section at eV energies: Bragg scattering
    # against its incoherent approximation (the self term exp(-2W) averaged
    # over angles), and the total against the free atom.
    f = f'{files()[0][1]};temp=293.15K'
    info = NC.createInfo( f )
    a = info.atominfos[0]
    sfree = a.atomData.freeScatteringXS()
    scoh = a.atomData.coherentXS()
    for E in ( 1.0, 1.257, 5.19, 18.8 ):
        x = 4 * E * 1e3 / 2.072124 * a.msd
        coh = NC.createScatter( f'{f};comp=coh_elas' ).xsect( ekin = E )
        tot = NC.createScatter( f ).xsect( ekin = E )
        ci = scoh * -np.expm1( -x ) / x
        print( f'{E:g}eV: total/free-1 {100 * ( tot / sfree - 1 ):+.3f}%, '
               f'Bragg {coh:.5f}b, its incoherent approximation {ci:.5f}b '
               f'(ratio {coh / ci:.4f}), total with it instead/free-1 '
               f'{100 * ( ( tot - coh + ci ) / sfree - 1 ):+.3f}%' )

def kresch_dos():
    # DOS measured by Kresch et al. (Fig. 2): {T: (E in meV, g in 1/meV)},
    # from dos_emin up (below, not measured).
    a = table( dos_file )
    out = {}
    for T in sorted( set( a[:, 0] ) ):
        m = a[ ( a[:, 0] == T ) & ( a[:, 1] >= dos_emin ) ]
        out[int( T )] = ( m[:, 1], m[:, 2] )
    return out

def broadened( E, g, Em ):
    # A VDOS (E in meV, g) at the energies Em (meV) convolved with the
    # resolution of Kresch et al.
    sig = kresch_sigma( Em )
    k = np.exp( -0.5 * ( ( E[None, :] - Em[:, None] ) / sig[:, None] )**2 )
    return np.trapezoid( k * g, E, axis = 1 ) / ( sig * np.sqrt( 2 * np.pi ) )

def dos_stats( E, y ):
    # Mean energy and the energies of the two peaks (below and above 27 meV)
    # of a DOS y at energies E (meV).
    return ( np.trapezoid( y * E, E ) / np.trapezoid( y, E ),
             *( E[ np.argmax( np.where( sel, y, 0 ) ) ]
                for sel in ( E < 27, E > 27 ) ) )

def plot_vdos( plt, cs ):
    # VDOS curves against the DOS measured by Kresch et al. at 10 and 300K.
    # Printed, from dos_emin up: measured mean energy over that of each curve
    # broadened by the resolution, peak energies, and the rms difference
    # (curve scaled to the area of the data, relative to the highest value).
    kd = kresch_dos()
    fig, ax = plt.subplots( figsize = ( 6.4, 4.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in zip( cs, compare.styles(
            [ c[0] for c in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        for T, ( Em, gm ) in kd.items():
            gb = broadened( 1e3 * E, g / 1e3, Em )
            gb *= np.trapezoid( gm, Em ) / np.trapezoid( gb, Em )
            m, *pm = dos_stats( Em, gm )
            c, *pc = dos_stats( Em, gb )
            d = np.sqrt( np.mean( ( gm - gb )**2 ) ) / gm.max()
            print( f'{lbl}: Kresch et al. {T}K, mean energy above '
                   f'{dos_emin:g} meV measured/curve {m / c:.4f}, peaks '
                   f'measured {pm[0]:.1f}/{pm[1]:.1f} curve {pc[0]:.1f}/'
                   f'{pc[1]:.1f} meV, rms difference {d:.3f} of the highest'
                   ' value' )
    for T, mk in ( ( 10, 'v' ), ( 300, 'o' ) ):
        ax.plot( *kd[T], mk, ms = 3, mfc = 'none', color = 'k', mew = 0.6,
                 label = compare.measured(
                     f'Kresch et al. 2008, {T}K (digitised, with resolution)'
                     ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 45 )
    ax.set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def ratio( data, lbl, m, E, xs ):
    # Median of measured over calculated total cross sections.
    r = np.median( xs / compare.total_xs( m, NC.ekin2wl( E ) ) )
    print( f'{data}: data/model median {r:.3f} ({lbl})' )

def plot_xs_cold( plt ):
    # Below the Bragg cut-off: inelastic, incoherent and absorption only.
    E, xs, cols = compare.exfor( '11782004' )
    temps = np.asarray( cols['TEMP'] )
    Ez, xsz, _ = compare.exfor( '41323002' )
    wl = np.linspace( 4.0, 21.0, 500 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( temps ) ) ):
        sel = temps == t
        ax.plot( NC.ekin2wl( E[sel] ), xs[sel], 'o', ms = 3,
                 color = f'C{i}', label = f'Palevsky et al. 1955, {t:g}K' )
        if t == 300:
            ax.plot( NC.ekin2wl( Ez ), xsz, 's', ms = 3, color = f'C{i}',
                     label = 'Zhitarev 1981, 295K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-', '-.', ':' ),
                                   strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                     lw = 1, label = lbl if i == 0 else None )
            ratio( f'Palevsky et al. {t:g}K', lbl, m, E[sel], xs[sel] )
            if t == 300:
                ratio( 'Zhitarev', lbl, m, Ez, xsz )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs_cold.svg' )

def plot_xs( plt ):
    # Polycrystal (thermal), single crystal (Bragg off) and ultracold.
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    sets = ( ( axs[0], '', ( ( '11468002', 'Brown and Bollinger 1958' ),
                             ( '11361003', 'Havens 1952' ),
                             ( '30206002', 'Bally 1962' ),
                             ( '10501003', 'Malik 1970' ) ) ),
             ( axs[1], ';bragg=0', ( ( '30528002', 'Grabcev et al. 1979,'
                                       ' single crystal' ), ) ) )
    wl = np.linspace( 0.3, 7, 700 )
    for ax, cfg, data in sets:
        for i, ( s, lbl ) in enumerate( data ):
            E, xs, _ = compare.exfor( s )
            ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i+2}',
                     label = lbl )
        for ( lbl, f ), ls in zip( files(), ( '--', '-', '-.', ':' ),
                                   strict = True ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1, color = 'k',
                     label = lbl )
            if cfg:
                ratio( 'Grabcev et al.', lbl, m, *compare.exfor( s )[:2] )
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.legend( frameon = False, fontsize = 7 )
    # Ultracold neutrons, Steyerl and Vonach 1972 at three temperatures:
    ax = axs[2]
    wl = np.geomspace( 50, 700, 200 )
    for i, s in enumerate( ( '21017002', '21017003', '21017004' ) ):
        E, xs, cols = compare.exfor( s )
        t = cols['TEMP']
        ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i}',
                 label = f'Steyerl and Vonach 1972, {t:g}K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-', '-.', ':' ),
                                   strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1,
                     color = f'C{i}', label = lbl if i == 0 else None )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs.svg' )

def datalib():
    # Files for ncrystal-datalib: validation plots, measured data and the
    # data files of the other candidates.
    compare.export_validation( fn, validation )
    for f in ( 'Al_sg225_gn80.ncmat', 'Al_sg225_kresch300.ncmat',
               'Al_sg225_dfpt.ncmat' ):
        compare.export_datafile( f )
    def ref( authors, title, publication, year, doi ):
        return { 'authors' : authors, 'title' : title,
                 'publication' : publication, 'year' : year, 'doi' : doi }
    def cp( name ):
        return table( name ).T
    T, c = cp( 'phillips1959_table2.csv' )
    keep = ( T > 2 ) & ( T != 3.0774 )
    compare.export_literature(
        'phillips1959_al', ref( [ 'N.E.Phillips' ], 'Heat Capacity of Aluminum'
                                ' between 0.1 K and 4.0 K', 'Physical Review'
                                ' 114 (1959) 676-685', 1959,
                                '10.1103/PhysRev.114.676' ),
        'Heat capacity of aluminium in the normal state, measured by adiabatic'
        ' calorimetry, from Table II of the publication (converted from'
        ' mJ/(K mol)). Only the values above 2 K, where the heat capacity of'
        ' the lattice is more than 6% of the total, and without the value at'
        ' 3.0774 K, 4% below the fit of the publication.',
        'heat_capacity', [ { 'temperatures_K' : T[keep],
                             'cp_J_per_K_mol' : [ float( f'{x*1e-3:.5g}' )
                                                  for x in c[keep] ] } ] )
    T, c, _ = cp( 'berg1968_table2.csv' )
    keep = T != 14.581
    compare.export_literature(
        'berg1968_al', ref( [ 'W.T.Berg' ], 'Heat Capacity of Aluminum between'
                            ' 2.7 and 20 K', 'Physical Review 167 (1968)'
                            ' 583-586', 1968, '10.1103/PhysRev.167.583' ),
        'Heat capacity of aluminium, measured by adiabatic calorimetry, from'
        ' Table II of the publication (inaccuracy 2% below 4 K, 0.5% from 10 to'
        ' 20 K). Without the value printed at 14.581 K, whose heat capacity and'
        ' Debye temperature fit 14.851 K.',
        'heat_capacity', [ { 'temperatures_K' : T[keep],
                             'cp_J_per_K_mol' : c[keep] } ] )
    T, c = cp( 'giauque1941_table1.csv' )
    compare.export_literature(
        'giauque1941_al', ref( [ 'W.F.Giauque', 'P.F.Meads' ], 'The Heat'
                               ' Capacities and Entropies of Aluminum and'
                               ' Copper from 15 to 300 K', 'Journal of the'
                               ' American Chemical Society 63 (1941)'
                               ' 1897-1901', 1941, '10.1021/ja01852a027' ),
        'Heat capacity of single crystal aluminium (99.944%), measured by'
        ' calorimetry, from Table I of the publication, converted from'
        ' cal/(K mol) with 1 cal = 4.184 J, to 4 significant figures (the'
        ' publication takes 1 cal = 4.1833 international joules, the same'
        ' within 0.01%). The smooth'
        ' curve through the values is stated to be accurate to 0.1 to 0.2%'
        ' above 35 K, 1% at 20 K and 2 to 3% at 15 K.',
        'heat_capacity', [ { 'temperatures_K' : T,
                             'cp_J_per_K_mol' : [ float( f'{x*4.184:.4g}' )
                                                  for x in c ] } ] )
    T, *_, S = table( 'giauque1941_table3.csv' ).T
    keep = T >= 30
    compare.export_literature(
        'giauque1941_al_entropy', ref( [ 'W.F.Giauque', 'P.F.Meads' ], 'The'
                                       ' Heat Capacities and Entropies of'
                                       ' Aluminum and Copper from 15 to 300 K',
                                       'Journal of the American Chemical'
                                       ' Society 63 (1941) 1897-1901', 1941,
                                       '10.1021/ja01852a027' ),
        'Entropy of single crystal aluminium (99.944%), from the heat capacity'
        ' measured by calorimetry, as smoothed in Table III of the'
        ' publication, converted from cal/(K mol) with 1 cal = 4.184 J. Only'
        ' from 30 K: below, the values are printed to 0.001 cal/(K mol), and'
        ' the electronic entropy is 38% of the total at 20 K.',
        'entropy', [ { 'temperatures_K' : T[keep],
                       's_J_per_K_mol' : [ float( f'{x*4.184:.4g}' )
                                           for x in S[keep] ] } ] )
    t, c, u = checks_cp()['Dickson et al. 2019']
    keep = lattice_sel( t, c, u )
    doi = '10.1016/j.jct.2019.05.009'
    compare.export_literature(
        'dickson2019_al', ref( [ 'M.S.Dickson', 'J.J.Calvin', 'P.F.Rosen',
                                 'B.F.Woodfield' ], 'Low-temperature heat'
                               ' capacity measurements on insulating powders'
                               ' sealed under pressure', 'The Journal of'
                               ' Chemical Thermodynamics 136 (2019) 170-179',
                               2019, doi ),
        'Heat capacity Cp of aluminium (commercial, purity 99% as estimated by'
        ' NIST TRC), measured by relaxation calorimetry (data set 2), from the'
        ' ThermoML file of the publication in the ThermoML archive of NIST TRC'
        f' (https://trc.nist.gov/ThermoML/{doi}.json), with the expanded'
        ' uncertainties (95%) evaluated there, including the electronic part.'
        f' Only the {keep.sum()} values from {t[keep][0]:g} K, where the'
        ' uncertainty of Cp - gamma T is below 10%: below, the electronic'
        ' part dominates. Cp rounded to the 5 significant figures given'
        ' there, uncertainties to 2.',
        'heat_capacity', [ { 'temperatures_K' : t[keep],
                             'cp_J_per_K_mol' : [ float( f'{x:.5g}' )
                                                  for x in c[keep] ],
                             'cp_err_J_per_K_mol' : [ float( f'{x:.2g}' )
                                                      for x in u[keep] ] } ],
        stated_at = 'https://www.nist.gov/open/license' )
    compare.export_literature(
        'butt1988_al', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature factors'
                            ' of cubic elements', 'Acta Crystallographica A44'
                            ' (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of aluminium at 293 K, the value recommended in'
        ' Table 1 of the publication from three diffraction measurements'
        ' (Table 2), corrected for thermal diffuse scattering (with rare'
        ' exceptions among the elements compiled).',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )
    datalib_digitised()

def datalib_digitised():
    # Literature data for ncrystal-datalib digitised from figures: B of
    # McDonald 1967 and Chipman 1960, the DOS of Kresch et al. 2008 and the
    # dispersion of Stedman and Nilsson 1966, and the branches of the force
    # constant models (dense, labelled by polarisation).
    def ref( authors, title, publication, year, doi ):
        return { 'authors' : authors, 'title' : title,
                 'publication' : publication, 'year' : year, 'doi' : doi }
    def r4( x ):
        return [ float( f'{v:.4g}' ) for v in x ]
    ( _, T1, B1, dB1 ), ( _, T2, B2, dB2 ) = measured_b()
    compare.export_literature(
        'mcdonald1967_al', ref( [ 'D.L.McDonald' ], 'Neutron diffraction'
                                ' study of the Debye-Waller factor for'
                                ' aluminum', 'Acta Crystallographica 23'
                                ' (1967) 185-191', 1967,
                                '10.1107/S0365110X67002439' ),
        'Debye-Waller factor B of aluminium from 300 to 860 K, measured by'
        ' neutron diffraction (1.10 Aa) on single crystal cylinders, from the'
        ' 004 to 620 reflexions, corrected for extinction and for thermal'
        ' diffuse scattering. Digitised from Fig. 4 of the publication, which'
        ' gives the Debye temperature of B (with zero-point motion), and'
        ' converted to B with the Debye model of Eq. 3. The uncertainties are'
        ' the error bars of the figure (7 to 10 K in the Debye temperature).',
        'debye_waller_b', [ { 'temperatures_K' : r4( T1 ), 'b_AA2' : r4( B1 ),
                              'b_err_AA2' : r4( dB1 ) } ],
        internal_note = 'Digitised by a script from the page scan (marker'
        ' midpoints of the error bars, axes from the ticks), see'
        ' input/mcdonald1967_fig4.csv of the Al_sg225 material.' )
    compare.export_literature(
        'chipman1960_al', ref( [ 'D.R.Chipman' ], 'Temperature dependence of'
                               ' the Debye temperatures of aluminum, lead, and'
                               ' beta brass by an X-ray method', 'Journal of'
                               ' Applied Physics 31 (1960) 2012-2015', 1960,
                               '10.1063/1.1735487' ),
        'Debye-Waller factor B of aluminium from 80 to 880 K, measured by'
        ' X-ray diffraction (422 reflexion of annealed filings, Cu Ka) as'
        ' ratios of intensities to those at 300 K, corrected for thermal'
        ' diffuse scattering, and scaled with the Debye temperature chosen at'
        ' 300 K (390(10) K, p. 2014). Digitised from Fig. 3 of the'
        ' publication, which gives the Debye temperature of B (with'
        ' zero-point motion), and converted to B with the Debye model. The'
        ' uncertainties are the error bars of the figure (3 K at 300 K,'
        ' where the marker hides it) and the 10 K of the absolute scale,'
        ' added in quadrature.',
        'debye_waller_b', [ { 'temperatures_K' : r4( T2 ), 'b_AA2' : r4( B2 ),
                              'b_err_AA2' : r4( dB2 ) } ],
        internal_note = 'Digitised by a script from the page scan, see'
        ' input/chipman1960_fig3.csv of the Al_sg225 material.' )
    kresch_ref = ref( [ 'M.Kresch', 'M.Lucas', 'O.Delaire', 'J.Y.Y.Lin',
                        'B.Fultz' ], 'Phonons in aluminum at high'
                      ' temperatures studied by inelastic neutron scattering',
                      'Physical Review B 77 (2008) 024301', 2008,
                      '10.1103/PhysRevB.77.024301' )
    compare.export_literature(
        'kresch2008_al', kresch_ref,
        'Phonon density of states of aluminium at 10, 150, 300, 525 and 775 K'
        ' from inelastic neutron scattering on a polycrystal (LRMECS,'
        ' incident energy 59.1 meV), corrected for multiphonon and multiple'
        ' scattering. The instrument resolution (Gaussian, 1.2 meV standard'
        ' deviation) is not removed. Extracted from the vector graphics of'
        ' Fig. 2 of the publication. Only from 8 meV: below, the elastic peak'
        ' was replaced by a model.',
        'dos', [ { 'temperature_K' : float( T ), 'energy_meV' : r4( E ),
                   'dos' : r4( g ) } for T, ( E, g ) in kresch_dos().items() ],
        internal_note = 'Marker centres from the PDF, see'
        ' input/kresch2008_fig2.csv of the Al_sg225 material: the curves'
        ' integrate to 1.000 over all energies.' )
    sn = stedman()
    compare.export_literature(
        'stedman1966_al', ref( [ 'R.Stedman', 'G.Nilsson' ], 'Dispersion'
                               ' relations for phonons in aluminum at 80 and'
                               ' 300 K', 'Physical Review 145 (1966)'
                               ' 492-500', 1966, '10.1103/PhysRev.145.492' ),
        'Phonon energies of a single crystal of aluminium at 80 and 300 K'
        ' measured by inelastic neutron scattering (triple-axis'
        ' spectrometer), along [xi,0,0], [xi,xi,0] and [xi,xi,xi] in'
        ' reciprocal units of the cubic cell, all branches together.'
        ' Digitised from Fig. 2 of the publication (no table is printed),'
        ' converted from 1e13 rad/s. Markers drawn on the frame at the zone'
        ' boundary are left out, as are those hidden behind others.',
        'dispersion', [ { 'temperature_K' : float( T ), 'direction' : n,
                          'xi' : r4( x ), 'energy_meV' : r4( y ) }
                        for ( n, T ), ( x, y ) in sn.items() ],
        internal_note = 'Digitised by a script from the page scan, see'
        ' input/stedman1966_fig2.csv of the Al_sg225 material. Against the'
        ' 80 K values printed by Stedman, Almqvist and Nilsson 1967: within'
        ' 0.7%.' )
    gilat_ref = ref( [ 'G.Gilat', 'R.M.Nicklow' ], 'Normal vibrations in'
                     ' aluminum and derived thermodynamic properties',
                     'Physical Review 143 (1966) 487-494', 1966,
                     '10.1103/PhysRev.143.487' )
    for ident, reference, T, shells_, what in (
            ( 'gilat1966_al_300k', gilat_ref, 300,
              produce.gilat_shells( 300 ), 'the 8-neighbour Born-von Karman'
              ' model fitted by Gilat and Nicklow to the dispersion measured'
              ' at 300 K (force constants of their Table I)' ),
            ( 'gilat1966_al_80k', gilat_ref, 80, produce.gilat_shells( 80 ),
              'the 8-neighbour Born-von Karman model fitted by Gilat and'
              ' Nicklow to the dispersion measured at 80 K (force constants'
              ' of their Table I)' ),
            ( 'kresch2008_al_300k', kresch_ref, 300,
              produce.kresch_shells( 300 ), 'the 8-neighbour Born-von Karman'
              ' model fitted by Kresch et al. to the phonon density of states'
              ' measured at 300 K (force constants of their Table II)' ) ):
        series = []
        for name, ( _, _, xmax, _ ) in directions.items():
            xi = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100,
                           2 )
            br = bvk_branches( shells_, name, xi )
            series += [ { 'temperature_K' : float( T ), 'direction' : name,
                          'branch' : lbl, 'xi' : [ float( v ) for v in xi ],
                          'energy_meV' : r4( y ) } for lbl, y in br.items() ]
        compare.export_literature(
            ident, reference,
            f'Phonon branches of aluminium calculated from {what}, along'
            ' [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the'
            ' cubic cell, at steps of 0.01 in xi.', 'dispersion', series,
            calculated = True )

def main():
    plt = plots.plt()
    cs = curves()
    check_gilat()
    plot_vdos( plt, cs )
    plot_heatcapacity( plt, cs )
    plot_msd( plt, cs )
    plot_debyewaller( plt, cs )
    plot_dispersion( plt )
    entropies( cs )
    epithermal()
    bragg()
    plot_xs_cold( plt )
    plot_xs( plt )
    datalib()
    for lbl, f in files():
        m = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0]
        print( f'{lbl}: msd at 293.15K = {m.msd:.5f} Aa^2,'
               f' Debye temperature {m.debyeTemperature:.1f}K' )

if __name__ == '__main__':
    main()
