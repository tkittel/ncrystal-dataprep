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
# heat capacity against Berg 1968, Phillips 1959 and Giauque and Meads 1941,
# total cross sections against EXFOR data. Also the parts of the cross
# section at eV energies.

import csv
import functools

import bvk
import NCrystal as NC
import numpy as np
import produce
from scipy.optimize import brentq

from ncdataprep import compare, matutils, plots

fn = produce.fn
mass = produce.mass


# M. Kresch et al., Phys. Rev. B 77 (2008) 024301, Table II: force constants
# (N/m) of Born-von Karman models fitted to the phonon DOS measured at 10,
# 150, 300, 525 and 775K, in the order 1xx 1xy 1zz 2xx 2yy 3xx 3xy 3yy 3yz
# 4xx 4xy 4zz 5xx 5xy 5yy 5zz 6xx 6xy 7xx 7xy 7xz 7yy 7yz 7zz 8xx 8yy
# (neighbours (110), (200), (211), (220), (310), (222), (321), (400) in units
# a/2). Shells 4 to 8 are the same at 10, 150 and 300K, and not used at 525
# and 775K.
kresch_far = [ 0.273, -0.051, 0.324, 0.469, 0.090, 0.229, 0.199, 0.144,
               -0.110, -0.061, 0.032, 0.016, -0.088, 0.011, -0.105, -0.536,
               -0.117 ]
kresch = { 10 : [ 10.112, 11.148, -1.356, 2.454, -0.532, -0.634, -0.185,
                  -0.298, -0.149, *kresch_far ],
           150 : [ 9.708, 10.697, -1.201, 2.408, -0.508, -0.636, -0.301,
                   -0.183, -0.147, *kresch_far ],
           300 : [ 9.708, 10.378, -2.059, 2.224, -0.367, -0.635, -0.294,
                   -0.181, -0.148, *kresch_far ],
           525 : [ 10.542, 9.232, -3.370, 1.972, -0.148, -0.707, -0.301,
                   -0.225, -0.151, *[ 0.0 ] * 17 ],
           775 : [ 10.112, 8.970, -3.463, 1.956, -0.144, -0.706, -0.299,
                   -0.222, -0.151, *[ 0.0 ] * 17 ] }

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

def shells( t ):
    c = kresch[t]
    return [ bvk.shell( ( 1, 1, 0 ), xx = c[0], xy = c[1], zz = c[2] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[3], yy = c[4] ),
             bvk.shell( ( 2, 1, 1 ), xx = c[5], xy = c[6], yy = c[7],
                        yz = c[8] ),
             bvk.shell( ( 2, 2, 0 ), xx = c[9], xy = c[10], zz = c[11] ),
             bvk.shell( ( 3, 1, 0 ), xx = c[12], xy = c[13], yy = c[14],
                        zz = c[15] ),
             bvk.shell( ( 2, 2, 2 ), xx = c[16], xy = c[17] ),
             bvk.shell( ( 3, 2, 1 ), xx = c[18], xy = c[19], xz = c[20],
                        yy = c[21], yz = c[22], zz = c[23] ),
             bvk.shell( ( 4, 0, 0 ), xx = c[24], yy = c[25] ) ]

@functools.cache
def model( t ):
    # Mesh energies and weights of the model at t (K).
    return bvk.mesh_energies( shells( t ), mass, 'fcc', 64, 8, 4 )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Al: nu_m 9.75 THz, T_m
    # 468K, f_-2 4.029, f_2 0.445), above T=0.2 T_m.
    y = np.asarray( T ) / 468
    J = 2 * 4.029 * y + 1 / ( 6 * y ) - 0.445 / ( 360 * y**3 )
    return 39.904 * J / ( 26.982 * 9.75 ) / ( 8 * np.pi**2 )

# Validation plots for ncrystal-datalib. Cross sections: those it had, with
# Zhitarev 1981, Malik 1970 and the ultracold data at 33 and 95.5K added
# (Bally 1962 is left out: 25% above the other data beyond the Bragg
# cut-off). Heat capacity up to room temperature, the end of the
# measurements, where Cp is 4% above Cv. NIST-JANAF is left out: an
# evaluation, with only four values in this range, all covered by
# measurements. msd: Butt et al. only. The slopes of Nicklow and Young have
# no format in ncrystal-datalib yet (README plot), and Flinn and McManus are
# left out (no TDS correction, scatter beyond their error bars). The files
# of the other candidates are shown on request.
validation = f"""\
# Validation of {fn} against measured total cross sections, heat
# capacities, entropies and Debye-Waller factors.

[[datafile]]
file = "Al_sg225_gn80.ncmat"
label = "force constants at 80K"
reason = "Phonons of the force constants fitted by Gilat and Nicklow 1966 \
at 80K: closer to the measured heat capacity up to 100K (2% high to 4% \
low, where Al_sg225.ncmat is 1 to 19% high), but the mean squared \
displacement at room temperature is 7% low."
extra = true

[[datafile]]
file = "Al_sg225_dfpt.ncmat"
label = "DFPT"
reason = "Phonons from DFPT (PBE): heat capacity below 20K within 5% of \
the measured one, but the mean squared displacement at room temperature is \
7% low."
extra = true

[[plot]]
kind = "total_xs"
title = "cold neutrons at 100, 300 and 800K"
cfg = ["temp=100K", "temp=300K", "temp=800K"]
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
comment = "Measured Cp is above Cv by 2.4% at 200 K and 4.1% at 300 K \
(thermal expansion, Giauque and Meads 1941), so the plot stops at room \
temperature."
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

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy of a phonon spectrum at a temperature tests the \
phonon energies at that temperature (no Cp - Cv correction is needed). \
Al_sg225.ncmat describes the phonons near room temperature: its entropy is \
within 0.1% of the measured one at 300K and 1.5% at 200K, but 6% high at \
100K and 12% at 50K, as the phonons of Al stiffen on cooling. The phonons \
of the force constants fitted at 80K are within 1% at 50 to 100K, and 2.6% \
low at 300K."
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
comment = "The displacement measured at 293K is the only absolute value \
shown. Nicklow and Young 1966 measured the slope of the displacement \
against temperature from 100 to 290K by X-ray diffraction: the phonons \
soften by 3% over that range, as thermal expansion predicts. Near 290K \
their slope is 2% below that of Al_sg225.ncmat and 6% above that of the \
force constants fitted at 80K. Near 100K it is 7% below that of \
Al_sg225.ncmat, and within 1% of that of the force constants fitted at \
80K."
xmin = 2
xmax = 400

[[plot.data]]
literature = "butt1988_al"
element = "Al"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectra of aluminium we know of (e.g. \
Kresch et al. 2008) are published only as figures."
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
    # Rows of a CSV table in input/ (comment lines skipped), as floats.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    rows = list( csv.reader( r for r in lines if not r.startswith( '#' ) ) )
    return np.array( rows[1:], dtype = float )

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
    for lbl, Ew in ( ( gn80, produce.gilat_model( 80 ) ),
                     ( compare.candidate( 'Kresch et al. 2008, 300K model' ),
                       model( 300 ) ) ):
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

def plot_heatcapacity( plt, cs ):
    # Debye temperatures of the lattice heat capacity below 25K against Berg
    # 1968, Phillips 1959 and Giauque and Meads 1941, and Cv against the Cp
    # of Giauque and Meads (minus gamma T) above 25K, with their Cv for Cp-Cv.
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

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in zip( cs, compare.styles(
            [ c[0] for c in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 45 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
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
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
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
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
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
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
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
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )
    for f in ( 'Al_sg225_gn80.ncmat', 'Al_sg225_dfpt.ncmat' ):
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
    compare.export_literature(
        'butt1988_al', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature factors'
                            ' of cubic elements', 'Acta Crystallographica A44'
                            ' (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of aluminium at 293 K, the value recommended in'
        ' Table 1 of the publication from three diffraction measurements'
        ' (Table 2), corrected for thermal diffuse scattering (with rare'
        ' exceptions among the elements compiled). Shown as the only absolute'
        ' value: Flinn and McManus 1963 and Nicklow and Young 1966 measured'
        ' changes between temperatures.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def main():
    plt = plots.plt()
    cs = curves()
    check_gilat()
    plot_vdos( plt, cs )
    plot_heatcapacity( plt, cs )
    plot_msd( plt, cs )
    plot_debyewaller( plt, cs )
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
