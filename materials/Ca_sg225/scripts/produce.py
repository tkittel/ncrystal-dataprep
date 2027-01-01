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



# Writes results/Ca_sg225.ncmat: the room temperature cell of Bernstein and
# Smith (1959, COD 9011033), and the VDOS curve of the file in NCrystal
# 4.4.6 (Stassis et al. 1983). Also two candidates in output/, shown on the
# validation page: the VDOS from the force constants of Stassis et al.
# (Ca_sg225_stassis_fc.ncmat, the proposed file) and from those fitted at
# 293K by Heiroth et al. 1986 (Ca_sg225_heiroth_fc.ncmat).

import csv
import functools

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, matutils

fn = 'Ca_sg225.ncmat'
fn_stassis = 'Ca_sg225_stassis_fc.ncmat'
fn_heiroth = 'Ca_sg225_heiroth_fc.ncmat'
a = 5.5884
mass = 40.078

# Neighbour shells of fcc in units a/2, in the order of Table II of Stassis
# et al. 1983 (input/stassis1983_table2.csv).
neighbour = ( ( 1, 1, 0 ), ( 2, 0, 0 ), ( 2, 1, 1 ), ( 2, 2, 0 ), ( 3, 1, 0 ),
              ( 2, 2, 2 ), ( 3, 2, 1 ), ( 4, 0, 0 ) )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def stassis():
    # Force constants (N/m) of Table II of Stassis et al. 1983, fitted to the
    # phonons measured at 295K: {neighbour: {component: value}}.
    c = {}
    for r in table( 'stassis1983_table2.csv' ):
        if r['units'] == 'dyn/cm':
            n, k = r['constant'][0], r['constant'][1:].lower()
            c.setdefault( int( n ), {} )[k] = 1e-3 * float( r['value'] )
    return c

def stassis_elastic():
    # Elastic constants (Pa) of Table II of Stassis et al. 1983: c11, c12,
    # c44.
    c = { r['constant'] : 1e11 * float( r['value'] )
          for r in table( 'stassis1983_table2.csv' )
          if r['units'] != 'dyn/cm' }
    return c['c11'], c['c12'], c['c44']

# M. Heiroth et al., Phys. Rev. B 34 (1986) 6681, Table II: axially
# symmetric force constants (N/m) of three-neighbour fits to the phonons of
# fcc Ca measured at 100, 293, 680 and 705K, in the order 1xx 1zz 1xy 2xx
# 2yy 3xx 3yy 3yz 3xz.
heiroth = { 100 : [ 4.472, 0.293, 4.180, -1.000, -0.112, 0.020, -0.042, 0.021,
                    0.041 ],
            293 : [ 4.223, 0.236, 3.988, -0.902, -0.190, 0.056, -0.028, 0.028,
                    0.056 ],
            680 : [ 4.321, 0.153, 4.168, -0.472, -0.430, -0.040, -0.069,
                    0.010, 0.020 ],
            705 : [ 4.267, 0.064, 4.202, -0.506, -0.464, -0.027, -0.051,
                    0.008, 0.016 ] }

def shells( src ):
    # Shells of Stassis et al. ('stassis') or of Heiroth et al. at T (K).
    if src == 'stassis':
        return [ bvk.shell( neighbour[n - 1], **c )
                 for n, c in sorted( stassis().items() ) ]
    c = heiroth[src]
    return [ bvk.shell( ( 1, 1, 0 ), xx = c[0], zz = c[1], xy = c[2] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[3], yy = c[4] ),
             bvk.shell( ( 2, 1, 1 ), xx = c[5], yy = c[6], yz = c[7],
                        xz = c[8] ) ]

@functools.cache
def model( src ):
    # Mesh energies and weights of a model.
    return bvk.mesh_energies( shells( src ), mass, 'fcc', 64, 8, 4 )

def zone_boundary( src ):
    # Energies (THz) at X and L.
    q = np.array( [ [ 1, 0, 0 ], [ 0.5, 0.5, 0.5 ] ] )
    return bvk.energies( shells( src ), mass, q ) / 4.135667696

# Directions of Table I of Stassis et al. 1983: start and direction (units
# 2pi/a), end of xi, and branches with their polarisation (a vector, or the
# lower or upper of the two branches that mix y and z along [0xi1]).
directions = {
    '[00xi]' : ( ( 0, 0, 0 ), ( 0, 0, 1 ), 1.0,
                 ( ( 'L', ( 0, 0, 1 ) ), ( 'T', ( 1, 0, 0 ) ) ) ),
    '[xixi0]' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), 1.0,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    '[xixixi]' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), 0.5,
                   ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ),
    '[0xi1]' : ( ( 0, 0, 1 ), ( 0, 1, 0 ), 1.0,
                 ( ( 'Lambda', 'lower' ), ( 'Pi', 'upper' ),
                   ( 'T100', ( 1, 0, 0 ) ) ) ) }

def branches( src, name, xi ):
    # Frequencies (THz) of the branches of a model along a direction at xi:
    # {label: array}.
    q0, v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells( src ) )
    q = np.asarray( q0, dtype = float ) + np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    yz = np.linalg.eigvalsh( D[:, 1:, 1:] )
    res = {}
    for lbl, p in pol:
        if isinstance( p, str ):
            lam = yz[:, int( p == 'upper' )]
        else:
            e = np.array( p, dtype = float ) / np.linalg.norm( p )
            De = D @ e
            lam = De @ e
            assert np.allclose( De, np.outer( lam, e ),
                                atol = 1e-9 * abs( D ).max() )
        res[lbl] = ( bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
                     / 4.135667696 )
    return res

def measured():
    # Phonons of Table I of Stassis et al. 1983: {(direction, branch): (xi,
    # nu, err)} (THz).
    res = {}
    for r in table( 'stassis1983_table1.csv' ):
        res.setdefault( ( r['direction'], r['branch'] ), [] ).append(
            [ float( r[c] ) for c in ( 'xi', 'nu_THz', 'err_THz' ) ] )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def dispersion( src ):
    # Model minus measured frequencies (THz) and the printed errors, per
    # branch of Table I: {(direction, branch): (xi, difference, err)}.
    return { k : ( x, branches( src, k[0], x )[k[1]] - y, dy )
             for k, ( x, y, dy ) in measured().items() }

def rms( src ):
    # rms of the model minus measured frequencies (THz) over Table I.
    d = np.concatenate( [ v[1] for v in dispersion( src ).values() ] )
    return float( np.sqrt( ( d**2 ).mean() ) )

header = """
Calcium (alpha-Ca, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 716K.

Structure converted from:

   "Coefficients of thermal expansion for face-centered cubic and
    body-centered cubic calcium"
   Bernstein, B. T. and Smith, J. F. [Acta Crystallographica 12, 1959]
   DOI: https://dx.doi.org/10.1107/S0365110X59001268
   Crystallography Open Database entry 9011033
   https://www.crystallography.net/cod/9011033.html

That entry has a=5.5884Aa at 26C, the value at 298K adopted in [1].

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008464.html
   https://www.crystallography.net/cod/9012731.html
   https://www.materialsproject.org/materials/mp-45

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Reference:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IIA elements", J. Phys. Chem. Ref. Data 22
      (1993) 1, https://doi.org/10.1063/1.555935
"""

vdos_old = """
The VDOS curve at 295K was taken from:

   "Lattice dynamics of fcc Ca"
   Stassis, C., Zaretsky, J., Misemer, D. K., Skriver, H. L., Harmon,
   B. N. and Nicklow, R. M. [Physical Review B 27, 1983]
   DOI: https://dx.doi.org/10.1103/PhysRevB.27.3303

The curve of the file starts at 7.3meV, below which NCrystal extends it as
E^2. The curve of that paper starts at 0, and its force constants give
fewer low energy modes than E^2 below 4meV, and a mean squared
displacement at 293K 6% smaller (0.0239 against 0.0254Aa^2). Up to 500K
the measured entropies [1] imply phonon energies within 4% of those of
the curve. At 716K they are about 8% lower (anharmonicity and thermal
expansion), and the mean squared displacement about 17% larger than from
this curve.
"""

vdos_stassis = """
The VDOS curve was calculated for NCrystal from the force constants of an
eight-neighbour Born-von Karman fit to the phonons measured at 295K
(Table II) of:

   "Lattice dynamics of fcc Ca"
   Stassis, C., Zaretsky, J., Misemer, D. K., Skriver, H. L., Harmon,
   B. N. and Nicklow, R. M. [Physical Review B 27, 1983]
   DOI: https://dx.doi.org/10.1103/PhysRevB.27.3303

They reproduce the 66 phonons measured there (Table I) within
{rms:.2f}THz rms. The curve starts at 0. That of Ca_sg225.ncmat, from a
figure of the same paper, starts at 7.3meV, and NCrystal extends it as
E^2 below, with more modes than the force constants give: the mean
squared displacement at 293K is {msd}Aa^2 here, against {msd_file}Aa^2.
The force constants fitted by Heiroth et al. (Phys. Rev. B 34 (1986)
6681) to the phonons measured at 293K give the same within 0.5%. Up to
500K the measured entropies [1] imply phonon energies within 3.2% of those
of the curve. At 716K they are about 8% lower (anharmonicity and thermal
expansion).
"""

vdos_heiroth = """
The VDOS curve was calculated for NCrystal from the force constants of a
three-neighbour Born-von Karman fit to the phonons of polycrystalline fcc
Ca measured at 293K (Table II) of:

   "Lattice dynamics of fcc and bcc calcium"
   Heiroth, M., Buchenau, U., Schober, H. R. and Evers, J. [Physical
   Review B 34, 1986]
   DOI: https://dx.doi.org/10.1103/PhysRevB.34.6681

The mean squared displacement at 293K is {msd}Aa^2. These force
constants put the longitudinal phonon at the zone boundary X at
{lx:.2f}THz, those fitted to the single crystal measurements of Stassis et
al. (Phys. Rev. B 27 (1983) 3303) at {lx_stassis:.2f}THz (measured 4.52THz).
Against the 66 phonons measured there they give {rms:.2f}THz rms, the
force constants of Stassis et al. {rms_stassis:.2f}THz. Up to 400K the
measured entropies [1] imply phonon energies within 2% of those of the
curve. At 716K they are about 10% lower (anharmonicity and thermal
expansion).
"""

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.format( vdos = vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ) ] )
    return comp

def main():
    comp = composer( vdos_old )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Ca', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    for src in ( 'stassis', *heiroth ):
        E, w = model( src )
        print( f'{src}: X, L at', ' '.join(
            f'{v:.3f}' for v in zone_boundary( src ).ravel() ), 'THz,',
            f'msd at 293.15K {bvk.msd( ( E, w ), mass, 293.15 ):.5f} Aa^2, '
            f'mean energy {np.average( E.mean( axis = 1 ), weights = w ):.3f}'
            ' meV' )
    msd_file = NC.createInfo( f'{matutils.subdir( "results" ) / fn};'
                              'temp=293K' ).atominfos[0].msd
    lx = { s : zone_boundary( s )[0, 2] for s in ( 'stassis', 293 ) }
    for src, f, text in ( ( 'stassis', fn_stassis, vdos_stassis ),
                          ( 293, fn_heiroth, vdos_heiroth ) ):
        curve = bvk.curve( model( src ) )
        c = composer( '' )
        c.set_dyninfo_vdos( 'Ca', *curve )
        msd = c.load( 'temp=293K' ).info.atominfos[0].msd
        comp = composer( text.format(
            msd = f'{msd:.4f}', msd_file = f'{msd_file:.4f}', lx = lx[src],
            lx_stassis = lx['stassis'], rms = rms( src ),
            rms_stassis = rms( 'stassis' ) ) )
        comp.set_dyninfo_vdos( 'Ca', *curve )
        matutils.write_ncmat( comp, f, where = 'output' )

if __name__ == '__main__':
    main()
