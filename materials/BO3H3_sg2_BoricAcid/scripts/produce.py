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


# Writes results/BO3H3_sg2_BoricAcid.ncmat: the room temperature cell of
# Zachariasen (1954), the positions and the shapes of the displacements
# (uij) of all atoms of the neutron study of Craven and Sabine (1966, on D3
# 11BO3, with D taken as H), and the VDOS curves of the data file of
# NCrystal 4.4.6.

import numpy as np

from ncdataprep import matutils, review

fn = 'BO3H3_sg2_BoricAcid.ncmat'
fractions = { 'B' : 1 / 7, 'O' : 3 / 7, 'H' : 3 / 7 }
hall = 2 # spglib's number of the setting
spacegroup = 2
# W. H. Zachariasen, Acta Cryst. 7 (1954) 305, p. 306 (room temperature):
cell = { 'a' : 7.039, 'b' : 7.053, 'c' : 6.578, 'alpha' : 92.58,
         'beta' : 101.17, 'gamma' : 119.83 }
# B. M. Craven and T. M. Sabine, Acta Cryst. 20 (1966) 214, Table 3 (x 10^4,
# refined in the cell above): x, y, z, b11, b22, b33, b12, b13, b23. The
# table gives the form exp(-(b11 h^2 + .. + b12 hk + ..)), but only the
# usual one, with 2 b12 hk etc., reproduces the rms amplitudes of its
# Table 6.
craven = { 'B1' : ( 6464, 4263, 2556, 147, 135, 387, 73, 74, 58 ),
           'B2' : ( 3052, 7575, 2382, 198, 158, 270, 95, 76, 75 ),
           'O1' : ( 4268, 3020, 2561, 156, 149, 440, 75, 132, 89 ),
           'O2' : ( 7713, 3255, 2510, 164, 150, 518, 66, 11, -44 ),
           'O3' : ( 7448, 6487, 2599, 226, 188, 510, 132, 104, 69 ),
           'O4' : ( 5334, 8850, 2443, 196, 171, 507, 100, 121, 76 ),
           'O5' : ( 2132, 5362, 2479, 189, 154, 453, 102, 72, 76 ),
           'O6' : ( 1777, 8507, 2352, 174, 163, 429, 92, 112, 38 ),
           'D1' : ( 3476, 3849, 2505, 196, 208, 526, 127, 109, 101 ),
           'D2' : ( 6863, 1671, 2478, 272, 247, 485, 181, 136, 72 ),
           'D3' : ( 8983, 7213, 2523, 198, 191, 613, 119, 177, 136 ),
           'D4' : ( 6047, 8008, 2562, 209, 219, 567, 123, 94, 45 ),
           'D5' : ( 496, 4775, 2432, 197, 207, 518, 117, 27, 0 ),
           'D6' : ( 2654, 10120, 2439, 200, 187, 513, 112, 116, 86 ) }

header = """
Boric acid, B(OH)3 (orthoboric acid, sassolite, triclinic, SG-2 / P-1)

Under usual conditions this phase exists up to about 373K, where it starts
to lose water and turn into metaboric acid [1] (it melts at about 444K).

Structure from two studies at room temperature, the cell from:

   "The Precise Structure of Orthoboric Acid"
   Zachariasen, W. H. [Acta Crystallographica 7, 1954]
   DOI: https://dx.doi.org/10.1107/S0365110X54000886

and the positions and anisotropic displacements (uij) from neutron
diffraction on D3(11B)O3, with D taken as H:

   "A Neutron Diffraction Study of Orthoboric Acid D3 11BO3"
   Craven, B. M. and Sabine, T. M. [Acta Crystallographica 20, 1966]
   DOI: https://dx.doi.org/10.1107/S0365110X66000446

Only the shape of the uij is used, the magnitudes of the displacements
follow from the VDOS curves. H takes the uij of D: at room temperature
both are dominated by the motion of the molecules (the O-H modes add about
0.004Aa^2 more to H than to D). The cell agrees within 0.25% in volume
with that measured at 296K by [2] (273.4Aa^3).

This crystal structure is also compatible with structure obtained from the
entries below (at 105K and relaxed by DFT, with cells 4% and 9% smaller,
mostly normal to the layers):

   https://www.crystallography.net/cod/9007675.html
   https://www.materialsproject.org/materials/mp-23791

The VDOS curves were extracted by T. Kittelmann using the engauge digitizer
software from Figure 9 of:

   "Vibrational Properties of Bulk Boric Acid 2A and 3T Polymorphs and Their
    Two-Dimensional Layers: Measurements and Density Functional Theory
    Calculations"
   Bezerra da Silva, M., Santos, R. C. R., Freire, P. T. C., Caetano,
   E. W. S. and Freire, V. N., The Journal of Physical Chemistry A 122
   (2018) 1312, DOI: https://dx.doi.org/10.1021/acs.jpca.7b10083

These curves were calculated at a cell 6.5% smaller than that of
Zachariasen, and are too stiff: the mean squared displacements they give
at 293K (B {b}, O {o}, H {h}Aa^2) are {rb}, {ro} and {rh}
of those measured by Craven and Sabine (B {mb}, O {mo}, D {md}Aa^2,
and {an} times larger normal to the layers than in them). With the
measured values, Bragg cross sections at 293K would be lower by a factor
{br}.

References:
 [1]: M. A. Lonappan, "Thermal Expansion of Boric Acid", Proc. Indian
      Acad. Sci. A 42 (1955) 10, https://doi.org/10.1007/BF03053556
 [2]: Z. Wu, J. C. Roldao, F. Rauch, A. Friedrich, M. Ferger, F. Wuerthner,
      J. Gierschner and T. B. Marder, "Pure Boric Acid Does Not Show
      Room-Temperature Phosphorescence (RTP)", Angew. Chem. Int. Ed. 61
      (2022) e202200599, https://doi.org/10.1002/anie.202200599
"""

def element( lbl ):
    return 'H' if lbl[0] == 'D' else lbl[0]

def _recip( cell ):
    # Reciprocal lattice lengths a*, b*, c* (1/Aa, without 2pi).
    a = [ cell[k] for k in 'abc' ]
    ca = np.cos( np.radians( [ cell[k] for k in ( 'alpha', 'beta',
                                                   'gamma' ) ] ) )
    G = np.array( [ [ a[0]**2, a[0] * a[1] * ca[2], a[0] * a[2] * ca[1] ],
                    [ a[0] * a[1] * ca[2], a[1]**2, a[1] * a[2] * ca[0] ],
                    [ a[0] * a[2] * ca[1], a[1] * a[2] * ca[0], a[2]**2 ] ] )
    return np.sqrt( np.diag( np.linalg.inv( G ) ) )

def craven_uij( lbl ):
    # uij (CIF convention: 11 22 33 12 13 23, Aa^2) of a site of Craven and
    # Sabine, from b_ij = 2 pi^2 a*_i a*_j U_ij.
    r = _recip( cell )
    b = np.array( craven[lbl][3:] ) * 1e-4
    ij = ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) )
    return [ float( x / ( 2 * np.pi**2 * r[i] * r[j] ) )
             for x, ( i, j ) in zip( b, ij, strict = True ) ]

def measured_msd():
    # Mean over the sites of each element (H: D) of the msd of Craven and
    # Sabine (Aa^2): Ueq, in the layers (mean of two directions) and normal
    # to them (U33, as the layers are (001)).
    out = {}
    for lbl in craven:
        u = craven_uij( lbl )
        q = review.ueq( tuple( cell.values() ), u )
        out.setdefault( element( lbl ), [] ).append(
            ( q, ( 3 * q - u[2] ) / 2, u[2] ) )
    return { e : tuple( float( x ) for x in np.mean( v, axis = 0 ) )
             for e, v in out.items() }

def cif_aniso( f ):
    # Cell (a, b, c, alpha, beta, gamma) and uij (11 22 33 12 13 23) per
    # label of the anisotropic sites of a CIF file.
    lines = [ ln.strip() for ln in f.read_text().splitlines() ]
    cell = tuple( float( next( ln.split()[1] for ln in lines
                               if ln.startswith( f'_cell_{k} ' ) )
                         .split( '(' )[0] )
                  for k in ( 'length_a', 'length_b', 'length_c', 'angle_alpha',
                             'angle_beta', 'angle_gamma' ) )
    i = lines.index( '_atom_site_aniso_label' )
    tags = []
    while lines[i].startswith( '_' ):
        tags.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and len( lines[i].split() ) == len( tags ):
        v = dict( zip( tags, lines[i].split(), strict = True ) )
        out[v['label']] = [ float( v[f'U_{k}'].split( '(' )[0] )
                            for k in ( 11, 22, 33, 12, 13, 23 ) ]
        i += 1
    return cell, out

def directions( f, normal ):
    # Mean over the sites of each element of Ueq, the msd in the layers and
    # normal to them (U_ii of the reciprocal axis normal to the layers), of
    # the uij of a CIF file.
    cell, us = cif_aniso( f )
    out = {}
    for lbl, u in us.items():
        q = review.ueq( cell, u )
        out.setdefault( lbl.rstrip( '0123456789' ), [] ).append(
            ( q, ( 3 * q - u[normal] ) / 2, u[normal] ) )
    return { e : np.mean( v, axis = 0 ) for e, v in out.items() }

def site_list():
    # (element, x, y, z, uij) of the sites (H with the uij of D).
    out = []
    for lbl, v in craven.items():
        p = tuple( x * 1e-4 for x in v[:3] )
        out.append( ( element( lbl ), *p, review.symmetrised_uij(
            craven_uij( lbl ), p, cell, hall ) ) )
    return out

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def scaled_curves( target, temp = 293 ):
    # The VDOS curves of old(), each scaled in energy so that the msd of its
    # element at temp is target[element] (Aa^2), and the scale factors.
    from scipy.optimize import brentq
    curves = old()
    def msd_el( el, s ):
        c = dict( curves )
        c[el] = ( tuple( np.asarray( curves[el][0] ) * s ), curves[el][1] )
        m = review.with_curves( composer( '' ), c ).load(
            f'temp={temp}K;comp=bragg' ).info
        return next( a.msd for a in m.atominfos
                     if a.atomData.displayLabel() == el )
    s = { el : brentq( lambda x, el = el: msd_el( el, x ) - target[el], 0.2,
                       3.0, xtol = 1e-5 ) for el in curves }
    return { el : ( tuple( np.asarray( v[0] ) * s[el] ), v[1] )
             for el, v in curves.items() }, s

def bragg_factors( wl, temp = 293 ):
    # Bragg cross sections of the file over those with the curves scaled to
    # the msd of Craven and Sabine, at wavelengths wl (Aa).
    mm = measured_msd()
    c, _ = scaled_curves( { e : v[0] for e, v in mm.items() }, temp )
    cfg = f'temp={temp}K;comp=bragg'
    f, m = ( review.with_curves( composer( '' ), x ).load( cfg ).scatter
             for x in ( old(), c ) )
    return f.xsect( wl = wl ) / m.xsect( wl = wl )

def text():
    comp = review.with_curves( composer( '' ), old() )
    m = review.msd( comp )
    mm = measured_msd()
    an = sorted( v[2] / v[1] for v in mm.values() )
    br = bragg_factors( np.array( [ 1.0, 3.0 ] ) )
    return header.format(
        br = f'{br[0]:.1f} at 1Aa and {br[1]:.2f} at 3Aa',
        b = m['B'], o = m['O'], h = m['H'],
        rb = f'{float( m["B"] ) / mm["B"][0]:.2f}',
        ro = f'{float( m["O"] ) / mm["O"][0]:.2f}',
        rh = f'{float( m["H"] ) / mm["H"][0]:.2f}',
        mb = f'{mm["B"][0]:.3f}', mo = f'{mm["O"][0]:.3f}',
        md = f'{mm["H"][0]:.3f}', an = f'{an[0]:.1f} to {an[-1]:.1f}' )

def main():
    for e, ( q, inpl, norm ) in measured_msd().items():
        print( f'Craven and Sabine, {e}: Ueq {q:.4f}, in the layers '
               f'{inpl:.4f}, normal {norm:.4f} Aa^2' )
    matutils.write_ncmat( review.with_curves( composer( text() ), old() ),
                          fn )

if __name__ == '__main__':
    main()
