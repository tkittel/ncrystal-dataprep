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

# The data files. results/UF6_sg62_UraniumHexaflouride.ncmat is the file of
# NCrystal as it is. output/UF6_sg62_UraniumHexaflouride.ncmat, proposed for
# it: the same structure and VDOS curves, with the anisotropic displacements
# (uij) measured by Levy et al. 1976 (single crystal neutron diffraction at
# 293K, Table 3 of the publication) and an updated header. Also
# output/UF6_sg62_UraniumHexaflouride_phonondb.ncmat with the VDOS curves of
# the later phonondb entry instead, a candidate shown on the validation page.

import csv
import math
import re

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'UF6_sg62_UraniumHexaflouride.ncmat'
fractions = { 'U' : 1 / 7, 'F' : 6 / 7 }
hall = 292 # spglib's number of Pnma (-P 2ac 2n)
cell = { 'a' : 9.900, 'b' : 8.962, 'c' : 5.207, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
spacegroup = '62:abc'
# Atom labels of Levy et al. 1976 and their elements:
labels = { 'U' : 'U', 'F(1)' : 'F', 'F(2)' : 'F', 'F(3)' : 'F', 'F(4)' : 'F' }

def value( s ):
    # A number as printed, e.g. "-2 289(7)" (spaces between digit groups,
    # uncertainty in parentheses), without its uncertainty.
    return float( re.sub( r'\(.*\)', '', s ).replace( ' ', '' ) )

def table( name ):
    # Rows (dicts) of a CSV file in input/ (lines with # are comments).
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( ln for ln in f
                                     if not ln.startswith( '#' ) ) )

def digits( s ):
    # Significant digits of a number as printed (e.g. "-51(7)": 2).
    return len( re.sub( r'\(.*\)', '', s ).replace( ' ', '' )
                .replace( '-', '' ).replace( '.', '' ).lstrip( '0' ) )

def levy1976( rounded = False ):
    # Positions and uij (CIF convention, Aa^2) of Table 3 of Levy et al.
    # 1976: U_ij = beta_ij / (2 pi^2 a*_i a*_j), with a*_i = 1/a_i in the
    # orthorhombic cell. rounded: each U_ij with the significant digits of
    # its beta_ij (for the data file).
    abc = ( cell['a'], cell['b'], cell['c'] )
    out = {}
    for r in table( 'levy1976_table3.csv' ):
        pos = tuple( value( r[k] ) * 1e-4 for k in ( 'x', 'y', 'z' ) )
        keys = ( 'b11', 'b22', 'b33', 'b12', 'b13', 'b23' )
        ij = ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) )
        u = []
        for k, ( i, j ) in zip( keys, ij, strict = True ):
            x = value( r[k] ) * 1e-4 * abc[i] * abc[j] / ( 2 * math.pi**2 )
            if rounded and x:
                x = float( f'{x:.{digits( r[k] )}g}' )
            u.append( x )
        out[r['atom']] = ( pos, u )
    return out

def ueq_levy1976():
    # Ueq (Aa^2) per element of Levy et al. 1976, averaged over the sites
    # by multiplicity (4 for U, F(1), F(2), 8 for F(3), F(4)).
    mult = { 'U' : 4, 'F(1)' : 4, 'F(2)' : 4, 'F(3)' : 8, 'F(4)' : 8 }
    acc = {}
    for lbl, ( _, u ) in levy1976().items():
        e = labels[lbl]
        w, s = acc.get( e, ( 0, 0.0 ) )
        acc[e] = ( w + mult[lbl], s + mult[lbl] * sum( u[:3] ) / 3 )
    return { e : s / w for e, ( w, s ) in acc.items() }

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites, at the positions of COD 1008004
    # (those of the data file of NCrystal, z+1 for F(1) and F(4)).
    out = []
    for lbl, ( p0, u ) in levy1976( rounded = True ).items():
        p = tuple( x % 1.0 for x in p0 )
        out.append( ( labels[lbl], *p,
                      *( [ review.symmetrised_uij( u, p, cell, hall ) ]
                         if with_uij else [] ) ) )
    return out

def brickwedde1948():
    # Temperatures (K), Cp and S (J/(K mol UF6)) of the solid, Table III of
    # Brickwedde et al. 1948 (heat capacity of the condensed phase under its
    # saturated vapour, which equals Cp within the precision of the
    # measurements), from international to absolute joules.
    f = 4.184 / 4.1833
    rows = [ r for r in table( 'brickwedde1948_table3.csv' )
             if 0 < float( r['T_K'] ) < 337.212 ]
    return ( np.array( [ float( r['T_K'] ) for r in rows ] ),
             f * np.array( [ float( r['csat_J_per_K_mol'] ) for r in rows ] ),
             f * np.array( [ float( r['s_J_per_K_mol'] ) for r in rows ] ) )

header = """
Uranium hexafluoride (UF6, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to 329.6K, where it
sublimes at 1 atm (the triple point is at 337.2K and 1.5 atm).

Structure converted from:

   "Structure of fluorides. Part XII. Single-crystal neutron diffraction
    study of uranium hexafluoride at 293 K"
   Levy, J. H., Taylor, J. C. and Wilson, P. W.
   [Journal of the Chemical Society, Dalton Transactions 1976, 219]
   DOI: https://dx.doi.org/10.1039/DT9760000219
   Crystallography Open Database entry 1008004
   https://www.crystallography.net/cod/1008004.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-2275

The anisotropic displacements (uij) are those measured by single crystal
neutron diffraction at 293K [4]. Only their shapes are used, the
magnitudes of the displacements follow from the VDOS curves.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. The
phonon calculation behind them is unstable (it has imaginary modes) and
was made at a cell {vol} larger in volume than measured at 293K. At 293K
their mean squared displacements, {mu}Aa^2 (U) and {mf}Aa^2 (F), are
{du} and {df} from the Ueq measured [4], and their harmonic entropy is
{ds} from the measured one [5]. Below {e0}meV NCrystal extends the curves
as E^2, and this part gives {tu} (U) and {tf} (F) of the msd at 293K: the
curves above give {au} and {af} of the Ueq, so the agreement depends on an
assumed part of the curves. On cooling the crystal contracts (its
volume is 7% smaller at 77K [6]) and its lattice modes stiffen: below
{tx}K the harmonic heat capacity of the curves exceeds the measured one
[5], by {c20} at 20K and {c50} at 50K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for UF6 (mp-2275) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/40b2b146-d7c4-4e4a-ae1c-9ab536c801a4
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Levy, J. H., Taylor, J. C. and Wilson, P. W., Journal of the
      Chemical Society, Dalton Transactions 1976, 219,
      https://doi.org/10.1039/DT9760000219
 [5]: Brickwedde, F. G., Hoge, H. J. and Scott, R. B., "The low
      temperature heat capacities, enthalpies, and entropies of UF4 and
      UF6", Journal of Chemical Physics 16 (1948) 429,
      https://doi.org/10.1063/1.1746914
 [6]: Levy, J. H., Taylor, J. C. and Waugh, A. B., "Neutron powder
      structural studies of UF6, MoF6 and WF6 at 77 K", Journal of
      Fluorine Chemistry 23 (1983) 29,
      https://doi.org/10.1016/S0022-1139(00)81276-2
"""

variant = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2275 in the later version of phonondb [2], made at its
relaxed cell ({vol} larger in volume than measured at 293K), after
symmetrising the force constants and leaving out the imaginary modes
({nim} on a mesh of {mesh}, the lowest at {fmin}THz). At 293K their mean
squared displacements, {mu}Aa^2 (U) and {mf}Aa^2 (F), are {du} and {df}
from the Ueq measured [4], and their harmonic entropy is {ds} from the
measured one [5]. Below {e0}meV NCrystal extends the curves as E^2, and
this part gives {tu} (U) and {tf} (F) of the msd at 293K. Below {tx}K
their harmonic heat capacity exceeds the measured one [5], by {c20} at 20K
and {c50} at 50K.
"""

def sgn( x, digits = 0 ):
    v = round( 100 * x, digits )
    return f'{v:+.{digits}f}%' if v else '0%'

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def composer( text, curves, with_uij = True ):
    return review.with_curves( review.composer(
        text, cell, spacegroup, site_list( with_uij ) ), curves )

def phonondb_curves():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', fractions )

def tail( c, t = 293.15 ):
    # Share of the msd at t (weight coth(E/2kT)/E) from the E^2 extension of
    # a curve (egrid, density) below its first point.
    E, g = compare.full_curve( *c )
    w = E > 0
    m = np.zeros_like( E )
    m[w] = g[w] / E[w] / np.tanh( E[w] / ( 2 * compare.KB * t ) )
    lo = np.less_equal( E, c[0][0] )
    return float( np.trapezoid( m[lo], E[lo] ) / np.trapezoid( m, E ) )

def numbers( curves ):
    # Numbers of the header for VDOS curves: msd at 293K against the Ueq of
    # Levy et al. 1976, entropy at 298.15K and heat capacity at 20 and 50K
    # against Brickwedde et al. 1948, and the highest temperature at which
    # the harmonic Cv exceeds the measured Cp.
    msd = review.msd( composer( '', curves ), 293 )
    ueq = ueq_levy1976()
    T, cp, S = brickwedde1948()
    def cv( t ):
        return 7 * sum( fractions[e] * compare.cv( *compare.full_curve( *c ),
                                                     t )
                        for e, c in curves.items() )
    i298 = int( np.argmin( np.abs( T - 298.16 ) ) )
    ds = 7 * review.entropy( curves, fractions, T[i298] ) / S[i298] - 1
    over = [ t for t, c in zip( T, cp, strict = True ) if cv( t ) > c ]
    at = { t : cv( t ) / cp[ list( T ).index( t ) ] - 1 for t in ( 20, 50 ) }
    v0 = cell['a'] * cell['b'] * cell['c']
    vol = review.phonopy_results()['phonopy_volume'] / v0 - 1
    tl = { e : tail( c ) for e, c in curves.items() }
    above = { e : ( 1 - tl[e] ) * float( msd[e] ) / ueq[e] for e in tl }
    return { 'mu' : msd['U'], 'mf' : msd['F'],
             'e0' : f'{1e3 * curves["U"][0][0]:.1f}',
             'tu' : f'{tl["U"]:.0%}', 'tf' : f'{tl["F"]:.0%}',
             'au' : f'{above["U"]:.0%}', 'af' : f'{above["F"]:.0%}',
             'du' : sgn( float( msd['U'] ) / ueq['U'] - 1 ),
             'df' : sgn( float( msd['F'] ) / ueq['F'] - 1 ),
             'ds' : sgn( ds, 1 ), 'tx' : f'{max( over ):g}' if over else '0',
             'c20' : sgn( at[20] ), 'c50' : sgn( at[50] ),
             'vol' : f'{vol:.1%}' }

def text():
    return header.format( **numbers( old() ) )

def variant_text():
    # The header with the curves of phonondb (without the reference to
    # OCLIMAX).
    t = text()
    p = review.phonopy_results()
    v = variant.format( nim = p['n_imaginary'],
                        mesh = 'x'.join( str( n ) for n in p['mesh'] ),
                        fmin = f'{p["min_frequency_THz"]:.2f}',
                        **numbers( phonondb_curves() ) )
    start = t.index( 'The VDOS curves were calculated' )
    refs = t.index( 'References:' )
    return ( t[:start] + v + '\n' + t[refs:t.index( ' [2]:' )]
             + ' [2]: phonondb of A. Togo, PBEsol calculation of mp-2275:\n'
             '    https://mdr.nims.go.jp/datasets/'
             '40b2b146-d7c4-4e4a-ae1c-9ab536c801a4\n'
             + t[t.index( ' [4]:' ):] )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat( composer( text(), old() ), fn, where = 'output' )
    matutils.write_ncmat( composer( variant_text(), phonondb_curves() ),
                          fn.replace( '.ncmat', '_phonondb.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
