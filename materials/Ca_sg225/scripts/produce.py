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
# 4.4.6 (Stassis et al. 1983). Also two candidates in output/: the VDOS from
# the force constants of Stassis et al. (Ca_sg225.ncmat, the proposed file,
# for which the validation page is written) and from those fitted at 293K
# by Heiroth et al. 1986 (Ca_sg225_heiroth_fc.ncmat, an extra data file of
# the validation page).

import csv
import functools

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, compare, matutils

fn = 'Ca_sg225.ncmat'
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

# M. Heiroth et al., Phys. Rev. B 34 (1986) 6681, Table II
# (input/heiroth1986_table2.csv): axially symmetric force constants (N/m) of
# three-neighbour fits to the phonons of fcc Ca measured at 100, 293, 680
# and 705K, in the order 1xx 1zz 1xy 2xx 2yy 3xx 3yy 3yz 3xz.
heiroth = { int( r['T_K'] ) : [ float( v ) for k, v in r.items()
                                if k != 'T_K' ]
            for r in table( 'heiroth1986_table2.csv' ) }

# C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22
# (1993) 1, Tables 4-9 and 4-10 (input/alcock1993_tables4-9_4-10.csv):
# adopted Cp and S of alpha-Ca (J/(K mol)) to the transition at 716K, and
# the adopted electronic heat capacity coefficient (section 4.7).
alcock = { c : np.array( [ float( r[c] ) for r in
                           table( 'alcock1993_tables4-9_4-10.csv' ) ] )
           for c in ( 'T_K', 'cp_J_per_K_mol', 's_J_per_K_mol' ) }
gamma = 1.99e-3

def entropy_shifts( E, g ):
    # Relative change of the phonon energies of a curve implied by the
    # entropies of Alcock et al. 1993 less gamma T, at their temperatures:
    # (T, change).
    T = alcock['T_K']
    return T, compare.softening( E, g, T, alcock['s_J_per_K_mol'], gamma )

def entropy_text( E, g, tmax ):
    # Largest change of the phonon energies (%, as above) from 20K to tmax,
    # and the change at 298.15 and 716K.
    T, d = entropy_shifts( E, g )
    sel = ( T >= 20 ) & ( tmax >= T )
    return ( f'{100 * abs( d[sel] ).max():.1f}',
             f'{100 * d[T == 298.15][0]:.1f}',
             f'{-100 * d[T == 716][0]:.0f}' )

def cv_excess( E, g, t ):
    # Cv/(Cp - gamma T) - 1 (%) of a curve at temperature t (a row of Alcock
    # et al. 1993).
    i = list( alcock['T_K'] ).index( t )
    return 100 * ( compare.cv( E, g, t ) / ( alcock['cp_J_per_K_mol'][i]
                                              - gamma * t ) - 1 )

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
displacement at 293K {dmsd}% smaller ({msd_fc} against {msd}Aa^2). From 20
to 500K the measured entropies [1] imply phonon energies within {ds}% of
those of the curve. At 716K they are about {d716}% lower (anharmonicity
and thermal expansion), and the mean squared displacement about {m716}%
larger than from the curve. Below 50K the heat capacity is too high
({cv20}% at 20K).
"""

vdos_stassis = """
The VDOS curve was calculated for NCrystal from the force constants of an
eight-neighbour Born-von Karman fit to the phonons measured at 295K
(Table II) of:

   "Lattice dynamics of fcc Ca"
   Stassis, C., Zaretsky, J., Misemer, D. K., Skriver, H. L., Harmon,
   B. N. and Nicklow, R. M. [Physical Review B 27, 1983]
   DOI: https://dx.doi.org/10.1103/PhysRevB.27.3303

They reproduce the 66 phonons measured there (Table I) within {rms:.2f}THz
rms. The curve starts at {e0:.2f}meV, below which NCrystal extends it as
E^2, in agreement with the elastic limit of the force constants. The mean
squared displacement at 293K is {msd}Aa^2. The force constants fitted by
Heiroth et al. (Phys. Rev. B 34 (1986) 6681) to phonons of a polycrystal
measured at 293K give the same within {dmsd}%, but {rms_heiroth:.2f}THz
rms against the phonons of Table I. From 20 to 500K the measured entropies
[1] imply phonon energies within {ds}% of those of the curve ({d298}% at
298K). At 716K they are about {d716}% lower (anharmonicity and thermal
expansion). Below 50K the heat capacity is too high ({cv20}% at 20K), as
the phonons stiffen on cooling.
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
force constants of Stassis et al. {rms_stassis:.2f}THz. From 20 to 400K
the measured entropies [1] imply phonon energies within {ds}% of those of
the curve ({d298}% at 298K). At 716K they are about {d716}% lower
(anharmonicity and thermal expansion).
"""

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.format( vdos = vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ) ] )
    return comp

def msd_of( comp, t, s = 1.0 ):
    # msd (Aa^2) of a composed data file at temperature t, with the phonon
    # energies scaled by s (the msd at t/s, divided by s).
    return comp.load( f'temp={t / s}K' ).info.atominfos[0].msd / s

def main():
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    old_curve = ( di.vdosOrigEgrid(), di.vdosOrigDensity() )
    for src in ( 'stassis', *heiroth ):
        E, w = model( src )
        print( f'{src}: X, L at', ' '.join(
            f'{v:.3f}' for v in zone_boundary( src ).ravel() ) + ' THz,',
            f'msd at 293.15K {bvk.msd( ( E, w ), mass, 293.15 ):.5f} Aa^2, '
            f'mean energy {np.average( E.mean( axis = 1 ), weights = w ):.3f}'
            ' meV' )
    curves = { src : bvk.curve( model( src ) ) for src in ( 'stassis', 293 ) }
    msd, full = {}, {}
    for k, c in ( ( 'old', old_curve ), *curves.items() ):
        comp = composer( '' )
        comp.set_dyninfo_vdos( 'Ca', *c )
        msd[k] = msd_of( comp, 293 )
        info = comp.load().info
        di = info.dyninfos[0]
        full[k] = compare.full_curve( di.vdosOrigEgrid(),
                                      di.vdosOrigDensity() )
    comp = composer( '' )
    comp.set_dyninfo_vdos( 'Ca', *old_curve )
    ds, _, d716 = entropy_text( *full['old'], 500 )
    s716 = 1 - float( d716 ) / 100
    m716 = 100 * ( msd_of( comp, 716, s716 ) / msd_of( comp, 716 ) - 1 )
    comp = composer( vdos_old.format(
        dmsd = f'{100 * ( 1 - msd["stassis"] / msd["old"] ):.0f}',
        msd_fc = f'{msd["stassis"]:.4f}', msd = f'{msd["old"]:.4f}', ds = ds,
        d716 = d716, m716 = f'{m716:.0f}',
        cv20 = f'{cv_excess( *full["old"], 20 ):.0f}' ) )
    comp.set_dyninfo_vdos( 'Ca', *old_curve )
    matutils.write_ncmat( comp, fn )
    lx = { s : zone_boundary( s )[0, 2] for s in ( 'stassis', 293 ) }
    ds, d298, d716 = entropy_text( *full['stassis'], 500 )
    text = vdos_stassis.format(
        rms = rms( 'stassis' ), e0 = 1e3 * curves['stassis'][0][0],
        msd = f'{msd["stassis"]:.4f}',
        dmsd = f'{100 * abs( msd[293] / msd["stassis"] - 1 ):.1f}',
        rms_heiroth = rms( 293 ), ds = ds, d298 = f'{float( d298 ):+.1f}',
        d716 = d716, cv20 = f'{cv_excess( *full["stassis"], 20 ):.0f}' )
    ds, d298, d716 = entropy_text( *full[293], 400 )
    text_h = vdos_heiroth.format(
        msd = f'{msd[293]:.4f}', lx = lx[293], lx_stassis = lx['stassis'],
        rms = rms( 293 ), rms_stassis = rms( 'stassis' ), ds = ds,
        d298 = f'{float( d298 ):+.1f}', d716 = d716 )
    for src, f, t in ( ( 'stassis', fn, text ), ( 293, fn_heiroth, text_h ) ):
        comp = composer( t )
        comp.set_dyninfo_vdos( 'Ca', *curves[src] )
        matutils.write_ncmat( comp, f, where = 'output' )

if __name__ == '__main__':
    main()
