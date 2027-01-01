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


# Writes results/K_sg229.ncmat: the room temperature cell of Liu (1986,
# COD 9011970) instead of the 78K one, and the VDOS curve of the file in
# NCrystal 4.4.6 (Landolt-Boernstein). Also candidates in output/ (not
# proposed, shown on the validation page): that curve with its energies
# scaled by the mean shift of the phonons measured at 299K by Buyers and
# Cowley (1969), and the curves of the force constants fitted by Cowley et
# al. (1966) and by Dolling and Meyer (1977, as listed by Landolt-Boernstein)
# to phonons measured at 9K.

import csv

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, compare, matutils

fn = 'K_sg229.ncmat'
fn_scaled = 'K_sg229_scaled.ncmat'
fn_cowley = 'K_sg229_cowley.ncmat'
fn_dolling = 'K_sg229_dolling.ncmat'
a = 5.328
mass = 39.098
THZ = 4.135667696 # meV per THz

# W. J. L. Buyers and R. A. Cowley, Phys. Rev. 180 (1969) 755, Table II:
# phonon frequencies nu at 9K (THz) and their shifts at 299K (THz), for the
# 29 phonons measured at 299K (Delta5, H15, P4, F1, Lambda1, G1, N4',
# Sigma1, Sigma3, in the order of the table, with the F1 phonon printed
# as -1.02 taken as 1.02).
buyers_nu = [ 0.68, 0.99, 1.28, 1.56, 1.79, 1.98, 2.07, 2.11, 2.19, 2.20,
              2.225, 1.79, 1.255, 1.05, 1.02, 1.20, 1.475, 2.12, 2.13, 1.68,
              0.94, 0.81, 0.53, 1.695, 1.93, 2.27, 0.66, 1.10, 1.355 ]
buyers_shift = [ -0.16, -0.19, -0.20, -0.23, -0.26, -0.26, -0.23, -0.24,
                 -0.26, -0.24, -0.16, -0.23, -0.24, -0.18, -0.10, -0.17,
                 -0.20, -0.17, -0.27, -0.21, -0.19, -0.09, -0.01, -0.19,
                 -0.19, -0.18, -0.05, -0.06, -0.17 ]

# Energy scale of the candidate curve: the unweighted mean of shift/nu above
# (-12.4%, standard error 0.9%), rounded.
scale = 0.88

# R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 (1966) 487:
# model A, axially symmetric force constants of five neighbour shells
# (radial and tangential, dyn/cm, Table II in input/), fitted to the phonons
# measured at 9K (Table I).
cowley_neighbours = ( ( 1, 1, 1 ), ( 2, 0, 0 ), ( 2, 2, 0 ), ( 3, 1, 1 ),
                      ( 2, 2, 2 ) )

def cowley_shells():
    # Shells (N/m) of model A.
    f = matutils.subdir( 'input' ) / 'cowley1966_table2.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    assert [ int( r['neighbor_i'] ) for r in rows ] == [ 1, 2, 3, 4, 5 ]
    return [ bvk.axial( n, 1e-3 * float( r['radial_dyn_per_cm'] ),
                        1e-3 * float( r['tangential_dyn_per_cm'] ) )
             for n, r in zip( cowley_neighbours, rows, strict = True ) ]

def lb_shells( column ):
    # Shells (N/m) of a column of Table 3 K of Landolt-Boernstein III/13a
    # (input/): 'phi_77Do1_N_per_m' (Dolling and Meyer 1977) or
    # 'phi_66Co1_N_per_m' (model A of Cowley et al., rounded).
    f = matutils.subdir( 'input' ) / 'lb1981_table3k.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    comps = {}
    for r in rows:
        comps.setdefault( r['m'], {} )[r['ij']] = float( r[column] )
    return [ bvk.shell( tuple( int( c ) for c in m ), **c )
             for m, c in comps.items() ]

def dolling_shells():
    return lb_shells( 'phi_77Do1_N_per_m' )

def mesh_model( shells, n = 192 ):
    # Mesh energies and weights of a model on an n^3 mesh.
    return bvk.mesh_energies( shells, mass, 'bcc', n, n // 8, 4 )

# Table I of Cowley et al. (input/): the wave vectors of each direction as
# printed (units 2pi/a, xi the printed zeta), the path of ncrystal-datalib
# it lies on, and the polarisation of each branch: a vector (a mode pure by
# symmetry, checked) or the lower (0) or upper (1) of the two modes
# polarised in the plane of [1,1,0] and [0,0,1] (along (1/2,1/2,zeta) and
# (zeta,zeta,1), where [1,-1,0] is the third polarisation).
table1_directions = {
    '[00zeta]' : ( 'Gamma-H', lambda x: ( 0 * x, 0 * x, x ) ),
    '[zetazetazeta]' : ( 'Gamma-P-H', lambda x: ( x, x, x ) ),
    '[zetazeta0]' : ( 'Gamma-N', lambda x: ( x, x, 0 * x ) ),
    '[1/2 1/2 zeta]' : ( 'N-P', lambda x: ( 0 * x + 0.5, 0 * x + 0.5, x ) ),
    '[zetazeta1]' : ( 'H-N', lambda x: ( x, x, 0 * x + 1 ) ) }
table1_polarisations = {
    'Delta1' : ( 0, 0, 1 ), 'Delta5' : ( 1, 0, 0 ), 'Lambda1' : ( 1, 1, 1 ),
    'F1' : ( 1, 1, 1 ), 'Lambda3_F3' : ( 1, -1, 0 ), 'Sigma1' : ( 1, 1, 0 ),
    'Sigma3' : ( 0, 0, 1 ), 'D1' : 0, 'D3' : 1, 'D4' : ( 1, -1, 0 ),
    'G1' : 0, 'G3' : 1 }

def branch_energies( shells, direction, xi, pol ):
    # Energies (meV) of the branch with polarisation pol (as in
    # table1_polarisations) at xi along a direction of Table I.
    q = np.stack( table1_directions[direction][1]( np.asarray(
        xi, dtype = float ) ), axis = -1 )
    rs, phis = bvk.neighbours( shells )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    tol = 1e-9 * np.abs( D ).max()
    def pure( p ):
        e = np.asarray( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ), atol = tol )
        return lam
    if isinstance( pol, int ):
        pure( ( 1, -1, 0 ) )
        B = np.array( [ [ 1, 1, 0 ], [ 0, 0, 2**0.5 ] ] ) / 2**0.5
        lam = np.linalg.eigvalsh( B @ D @ B.T )[:, pol]
    else:
        lam = pure( pol )
    return bvk.HBAR * np.sqrt( np.clip( lam, 0.0, None ) ) / bvk.MEV

def table1():
    # Measured phonons of Table I: {(direction, branch): (xi, nu, error)}
    # (THz), in the order of the table.
    f = matutils.subdir( 'input' ) / 'cowley1966_table1.csv'
    out = {}
    with f.open() as fh:
        for r in csv.DictReader( ln for ln in fh if not ln.startswith( '#' ) ):
            out.setdefault( ( r['direction'], r['branch'] ), [] ).append(
                [ float( r[k] ) for k in ( 'xi', 'nu_1e12cps',
                                           'err_1e12cps' ) ] )
    return { k : tuple( np.array( v ).T ) for k, v in out.items() }

def dispersion_residuals( shells ):
    # Calculated minus measured frequencies (THz) of Table I, by branch.
    return { ( d, b ) : branch_energies( shells, d, x, table1_polarisations[b] )
             / THZ - y for ( d, b ), ( x, y, _ ) in table1().items() }

def dispersion_rms( shells ):
    # rms of the residuals over all phonons of Table I (THz).
    r = np.concatenate( list( dispersion_residuals( shells ).values() ) )
    return float( np.sqrt( ( r**2 ).mean() ) )

def sound_theta0( shells ):
    # Debye temperature at 0K (K) of the sound velocities of a model (those
    # of all branches at |q| = 1e-4 (2pi/a) in 20000 random directions). It
    # does not depend on the cell: the velocities scale as a, the number
    # density as a^-3.
    u = compare.random_directions( 20000, seed = 2 )
    a = 1.0
    hv = bvk.energies( shells, mass, 1e-4 * u ) / ( 2e-4 * np.pi / a )
    ed3 = 18 * np.pi**2 / ( a**3 / 2 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return float( ed3**( 1 / 3 ) * 1e-3 / compare.KB )

header = """
Potassium (K, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 337K.

Structure converted from:

   "Compression and polymorphism of potassium to 400 kbar"
   Liu, L. [Journal of Physics and Chemistry of Solids 47, 1986]
   DOI: https://dx.doi.org/10.1016/0022-3697(86)90073-9
   Crystallography Open Database entry 9011970
   https://www.crystallography.net/cod/9011970.html

That entry has a=5.328Aa at zero pressure: the cell of the molar volume
of K at 297K used in that paper, 45.557cm3/mol (M. S. Anderson and C. A.
Swenson, Phys. Rev. B 28 (1983) 5395, from the thermal expansion of [2]).
[2] gives a=5.3269Aa at 293.15K. NCrystal does not model thermal
expansion: from 78 to 298K a grows by 1.50% [2] (at 78K a=5.247Aa,
Barrett 1956, entry 9011007 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011007.html
   https://www.materialsproject.org/materials/mp-58

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IA elements", J. Phys. Chem. Ref. Data 23
      (1994) 385, https://doi.org/10.1063/1.555945
 [2]: D. R. Schouten and C. A. Swenson, "Linear-thermal-expansion
      measurements on potassium metal from 2 to 320 K", Phys. Rev. B 10
      (1974) 2175, https://doi.org/10.1103/PhysRevB.10.2175
 [3]: W. J. L. Buyers and R. A. Cowley, "Crystal dynamics of potassium.
      II. The anharmonic effects", Phys. Rev. 180 (1969) 755,
      https://doi.org/10.1103/PhysRev.180.755
 [4]: B. Bednarz and D. W. Field, "An X-ray diffraction study of
      potassium", Acta Cryst. A38 (1982) 3,
      https://doi.org/10.1107/S0567739482000023
"""

vdos_old = """
The VDOS curve was taken from:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

It agrees with the force constant model fitted to the phonons measured at
9K by R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 (1966)
487, and reproduces the heat capacities and entropies evaluated in [1]
at low temperatures. At room temperature the phonons are softer
(anharmonicity and thermal expansion): their energies are about 10%
lower by the entropies of [1], and 12% lower on average when measured at
299K [3]. The Debye-Waller factor measured at 293K [4] gives a mean squared
displacement of 0.167(4)Aa^2 from the harmonic term of the fit
(B=13.2(3)Aa^2), 0.177 and 0.189Aa^2 for the two crystals with the
quartic term of the model judged best. This curve gives 0.130Aa^2 (22 to
31% less). With its energies scaled by 0.88, the curve would give an
entropy within 0.8% of [1] at 298K (phonon energies 2% too low) and
0.168Aa^2, with Bragg cross sections 26% lower at 293K (1 and 2Aa
wavelength), but would be too soft below 200K (Bragg cross sections 23%
lower at 77K and 1Aa, heat capacity 29% too high at 10K).
"""

vdos_new = """
The VDOS curve is that of:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

(which agrees with the force constant model fitted to the phonons
measured at 9K by R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev.
150 (1966) 487), with its energies scaled by {scale}, the unweighted mean
ratio of the energies of 29 phonons measured at 299K and 9K [3] (their
shifts range from 2 to 24%). The entropies of [1] imply phonon energies
2% higher than this curve at 298K and 11 to 12% higher at 10 to 100K,
where it is too soft: its heat capacity is about 30% too high below 20K
(29% at 10K), and by the entropy its Bragg cross sections are 12 to 19%
too low at 20 to 80K. Its mean squared displacement at 293K, 0.168Aa^2,
agrees with the harmonic term of the Debye-Waller factor measured at
293K, B=13.2(3)Aa^2 [4] (0.167(4)Aa^2), but is 5 and 11% below the 0.177
and 0.189Aa^2 of the two crystals with the quartic term of the model
judged best there.
"""

vdos_cowley = """
The VDOS curve is calculated from the force constants of model A (axially
symmetric, five neighbour shells) of:

   R. A. Cowley, A. D. B. Woods and G. Dolling, "Crystal dynamics of
   potassium. I. Pseudopotential analysis of phonon dispersion curves at
   0 K", Phys. Rev. 150 (1966) 487 (Table II)
   DOI: https://doi.org/10.1103/PhysRev.150.487

fitted there to the phonons measured by neutron scattering at 9K (Table
I), which it reproduces with an rms deviation of {rms:.3f}THz. The curve is
a histogram of the phonon energies on a mesh of 192^3 wave vectors. Its
Debye temperature at 0K is {th0:.1f}K ({the:.1f}K from the sound velocities
of the model). At room temperature the phonons are softer (anharmonicity
and thermal expansion): their energies are about 10% lower by the
entropies of [1], and 12% lower on average when measured at 299K [3]. The
Debye-Waller factor measured at 293K, B=13.2(3)Aa^2 [4], gives a mean
squared displacement of 0.167(4)Aa^2, the curve gives {msd:.3f}Aa^2.
"""

vdos_dolling = """
The VDOS curve is calculated from the force constants of G. Dolling and
J. Meyer, J. Phys. F 7 (1977) 775 (axially symmetric, five neighbour
shells, Table 3 K of the compilation below), as listed in:

   H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 1
   DOI: https://dx.doi.org/10.1007/b19988

whose spectrum of these force constants (Table 5 K) is the source of the
VDOS curve of K_sg229.ncmat. They reproduce the phonons measured by
neutron scattering at 9K by R. A. Cowley, A. D. B. Woods and G. Dolling,
Phys. Rev. 150 (1966) 487 (Table I) with an rms deviation of {rms:.3f}THz.
The curve is a histogram of the phonon energies on a mesh of 192^3 wave
vectors. Its Debye temperature at 0K is {th0:.1f}K ({the:.1f}K from the
sound velocities of the model). At room temperature the phonons are softer
(anharmonicity and thermal expansion): their energies are about 10% lower
by the entropies of [1], and 12% lower on average when measured at 299K
[3]. The Debye-Waller factor measured at 293K, B=13.2(3)Aa^2 [4], gives a
mean squared displacement of 0.167(4)Aa^2, the curve gives {msd:.3f}Aa^2.
"""

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.format( vdos = vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'K', 0, 0, 0 ) ] )
    return comp

def main():
    r = np.asarray( buyers_shift ) / np.asarray( buyers_nu )
    print( f'Buyers and Cowley, 299K: shift/nu mean {r.mean():+.4f}, median'
           f' {np.median( r ):+.4f}, from {r.min():+.3f} to {r.max():+.3f}'
           f' ({len( r )} phonons)' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp = composer( vdos_old )
    comp.set_dyninfo_vdos( 'K', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    e0, e1 = di.vdosOrigEgrid()
    comp = composer( vdos_new.format( scale = scale ) )
    comp.set_dyninfo_vdos( 'K', ( scale * e0, scale * e1 ),
                           di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn_scaled, where = 'output' )
    q = np.array( [ [ 1, 0, 0 ], [ 0.5, 0.5, 0 ], [ 0.5, 0.5, 0.5 ] ] )
    for lbl, sh in ( ( 'Cowley et al. model A', cowley_shells() ),
                     ( 'Dolling and Meyer', dolling_shells() ) ):
        print( f'{lbl}: H, N, P at', ' '.join(
            f'{v:.3f}' for v in bvk.energies( sh, mass, q ).ravel() / THZ ),
            'THz' )
    d = max( float( np.abs( x - y ).max() ) for ( _, x ), ( _, y ) in zip(
        lb_shells( 'phi_66Co1_N_per_m' ), cowley_shells(), strict = True ) )
    print( 'Landolt-Boernstein Table 3 K, column 66Co1 against Table II of'
           f' Cowley et al.: largest difference {d:.5f} N/m' )
    bvk_file( cowley_shells(), vdos_cowley, fn_cowley )
    table5k_check( bvk_file( dolling_shells(), vdos_dolling, fn_dolling ) )

def table5k_check( Ew ):
    # Printed: the histogram of the mesh energies and weights Ew of the force
    # constants of Dolling and Meyer, in bins of 0.025 THz centred on the
    # frequencies of Table 5 K of Landolt-Boernstein (input/), against that
    # table: rms and largest difference (1/THz), below 2.1 THz and overall.
    f = matutils.subdir( 'input' ) / 'lb1981_table5k.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    nu, g = ( np.array( [ float( r[k] ) for r in rows ] )
              for k in ( 'nu_THz', 'g_per_THz' ) )
    E, w = Ew
    h, _ = np.histogram( E / THZ, np.append( nu, nu[-1] + 0.025 ) - 0.0125,
                         weights = np.repeat( w[:, None] / 3, 3, 1 ) )
    d = h / 0.025 - g
    i = np.argmax( abs( d ) )
    print( 'Dolling and Meyer against Table 5 K: rms below 2.1 THz'
           f' {np.sqrt( ( d[nu < 2.1]**2 ).mean() ):.4f} (largest'
           f' {abs( d[nu < 2.1] ).max():.4f}), overall'
           f' {np.sqrt( ( d**2 ).mean() ):.4f} 1/THz, largest {d[i]:+.3f} at'
           f' {nu[i]:.3f} THz ({g[i]:.3f}); mean frequency'
           f' {( E.mean( axis = 1 ) * w ).sum() / THZ:.4f} THz (table'
           f' {( nu * g ).sum() / g.sum():.4f})' )

def bvk_file( sh, vdos, f ):
    # Writes output/f with the VDOS curve of the force constants sh, with
    # the header vdos (formatted with the rms deviation from Table I of
    # Cowley et al., the Debye temperatures at 0K of the curve and of the
    # sound velocities, and the msd at 293.15K). Returns the mesh energies
    # and weights.
    Ew = mesh_model( sh )
    E, g = bvk.curve( Ew )
    def comp( msd ):
        c = composer( vdos.format(
            rms = dispersion_rms( sh ), th0 = compare.theta0(
                *compare.full_curve( ( E[0], E[-1] ), g ) ),
            the = sound_theta0( sh ), msd = msd ) )
        c.set_dyninfo_vdos( 'K', ( E[0], E[-1] ), g )
        return c
    msd = NC.directMultiCreate( comp( 0 ).create_ncmat(),
                                'temp=293.15K' ).info.atominfos[0].msd
    matutils.write_ncmat( comp( msd ), f, where = 'output' )
    return Ew

if __name__ == '__main__':
    main()
