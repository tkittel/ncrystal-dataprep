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


# Writes LaBr3_sg176_LanthanumBromide.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file LaBr3_sg176_LanthanumBromide.ncmat (the
# structure of COD 1540318 with Br at the position of the CIF file, VDOS
# curves and the shapes of the anisotropic displacements (uij) at 293K of
# the phonondb calculation with Born charges, header following
# docs/ncmat_style.md), and the same with the VDOS curves of the force
# constants and Born charges of the Materials Project (pheasy) as
# LaBr3_sg176_LanthanumBromide_mp.ncmat, an alternative shown on the
# validation page.

import textwrap

import numpy as np

from ncdataprep import matutils, review

fn = 'LaBr3_sg176_LanthanumBromide.ncmat'
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/76336d03-aa15-453a-b76f-'
                 '7baa0e0fb6f8' )
elements = ( 'La', 'Br' )
fractions = { 'La' : 1 / 4, 'Br' : 3 / 4 }
hall = 470 # spglib's number of P6_3/m
CM_PER_THZ = 33.35641
# Cell and sites of COD 1540318 (crystal 1 of Kraemer et al. 1989), La at
# 1/3,2/3,1/4 (0.3333,0.6667 in the CIF).
cell = { 'a' : 7.9648, 'b' : 7.9648, 'c' : 4.5119, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'La' : ( 1 / 3, 2 / 3, 0.25 ), 'Br' : ( 0.38506, 0.29878, 0.25 ) }

header = """
Lanthanum bromide (LaBr3, hexagonal, SG-176 / P6_3/m)

Under usual conditions this phase exists from 0 to 1060K (the melting
point selected by Konings and Kovacs [4]).

Structure converted from:

   "Three Bromides of Lanthanum: LaBr2, La2Br5, and LaBr3"
   Kraemer, K., Schleid, T., Schulze, M., Urland, W. and Meyer, G.
   [Zeitschrift fuer anorganische und allgemeine Chemie 575, 1989]
   DOI: https://dx.doi.org/10.1002/zaac.19895750109
   Crystallography Open Database entry 1540318
   https://www.crystallography.net/cod/1540318.html

Single crystal X-ray data (R=0.036), the first of two crystals refined in
the study (the second gave a=7.9713Aa and c=4.5216Aa).

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-23263

{vdos}
{uij}
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: {ref2}
 [3]: Asawa, C. K., "Raman Spectrum of LaBr3", Physical Review 173
      (1968) 869, https://doi.org/10.1103/PhysRev.173.869
 [4]: Konings, R. J. M. and Kovacs, A., "Thermodynamic properties of the
      lanthanide(III) halides", Handbook on the Physics and Chemistry of
      Rare Earths 33 (2003) 147,
      https://doi.org/10.1016/S0168-1273(02)33003-4
"""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy [1] from the PBEsol phonon
calculation of mp-23263 (with Born charges, so with the LO-TO splitting)
in phonondb [2], made at its relaxed cell (a={a:.4f}, c={c:.4f}Aa).
"""
vdos_mp = """\
The VDOS curves were calculated with Phonopy [1] from the force constants
and Born charges (so with the LO-TO splitting) of the phonons of mp-23263
in the Materials Project [2] (pheasy), made at its relaxed cell
(a={a:.4f}, c={c:.4f}Aa).
"""
vdos_common = """\
The six Raman active modes of this calculation are {r0:.0f} to {r1:.0f}%
below the frequencies measured by Asawa [3]. No heat capacity below room
temperature and no phonon spectrum of LaBr3 were found to test the curves
further. The mean squared displacements at 293K are {m_la}Aa^2 (La) and
{m_br}Aa^2 (Br). The single crystal X-ray refinement of the structure
gives Ueq of {k_la}Aa^2 (La) and {k_br}Aa^2 (Br), that of the second crystal
of the study {f_la:.1f} and {f_br:.1f} times more (temperature not stated).
"""

uij_text = """\
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the phonon calculation of mp-23263 in phonondb, with
Born charges{uijref}. Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves. Both refined crystals have the
largest displacement of La along c (U33/U11 of {r1:.2f} and {r2:.2f}), the
calculation the smallest ({rc:.2f}).
"""

ref2 = { 'phonondb' : f"""\
A. Togo, phonondb, PBEsol calculation of LaBr3 (mp-23263):
    {phonondb_url}""",
         'mp' : """\
Materials Project, phonons of mp-23263:
      https://www.materialsproject.org/materials/mp-23263""" }

def rows( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def asawa():
    # Raman frequencies (cm-1) of Asawa 1968 by representation, in order.
    out = {}
    for r in rows( 'asawa1968_table1.csv' ):
        out.setdefault( r['representation'], [] ).append(
            float( r['energy(cm^-1)'] ) )
    return out

def kraemer():
    # Table 1 of Kraemer et al. 1989: {(crystal, element): (uij, esd)} with
    # uij (U11 U22 U33 U12 U13 U23, Aa^2) and the esds (0 where none is
    # printed, e.g. for values set by symmetry).
    out = {}
    for r in rows( 'kraemer1989_table1.csv' ):
        u = [ float( r[k] ) * 1e-4 for k in ( 'U11', 'U22', 'U33', 'U12' ) ]
        e = [ float( r[k + '_err'] or 0 ) * 1e-4
              for k in ( 'U11', 'U22', 'U33', 'U12' ) ]
        out[( int( r['crystal'] ), r['site'] )] = ( [ *u, 0.0, 0.0 ],
                                                    [ *e, 0.0, 0.0 ] )
    return out

def ueq( u, e = None ):
    # Ueq (trace/3 of the cartesian tensor) of uij of the hexagonal cell,
    # (4/3 (U11 + U22 - U12) + U33)/3, and its esd from independent esds.
    v = ( 4 / 3 * ( u[0] + u[1] - u[3] ) + u[2] ) / 3
    if e is None:
        return v
    return v, float( np.hypot( 4 / 3 * np.sqrt( e[0]**2 + e[1]**2 + e[3]**2 ),
                               e[2] ) / 3 )

def raman( key ):
    # (representation, calculated, measured) of the Raman active modes (Ag,
    # E1g, E2g, cm-1) of a candidate of output/phonons.json, paired in order
    # within each representation.
    meas = asawa()
    calc = {}
    for lbl, f in review.phonopy_results( key )['gamma']['modes']:
        if lbl in meas:
            calc.setdefault( lbl, [] ).append( f * CM_PER_THZ )
    return [ ( lbl, c, m ) for lbl in meas for c, m in
             zip( calc[lbl], meas[lbl], strict = True ) ]

def raman_range( key ):
    # Smallest and largest shortfall (%) of the calculated Raman modes.
    d = [ c / m - 1 for _, c, m in raman( key ) ]
    return -100 * max( d ), -100 * min( d )

def site_list():
    # (element, x, y, z, uij) of the sites, uij of phonondb (with Born
    # charges) at 293K, rounded to 4 digits: Br (site symmetry m, U13 = U23
    # = 0) symmetrised, La (site symmetry -6, U22 = U11, U12 = U11/2) kept
    # exact by hand.
    ph = review.phonopy_results( 'phonondb' )['sites']
    u11, u33 = ( float( f'{ph["La"]["uij"][i]:.4g}' ) for i in ( 0, 2 ) )
    return [ ( 'La', *sites['La'], [ u11, u11, u33, u11 / 2, 0.0, 0.0 ] ),
             ( 'Br', *sites['Br'], review.symmetrised_uij(
                 ph['Br']['uij'], sites['Br'], cell, hall ) ) ]

def curves( which ):
    c = review.ncmat_curves( matutils.subdir( 'output' )
                             / f'vdos_{which}.txt', elements )
    # Values below 1e-6 of the maximum (tails of the smearing) as 0:
    return { el : ( e, [ x if x > 1e-6 else 0.0 for x in g ] )
             for el, ( e, g ) in c.items() }

def fill( text ):
    # Paragraphs of text filled to 74 characters.
    return '\n\n'.join( textwrap.fill( ' '.join( p.split() ), 74 )
                         for p in text.strip().split( '\n\n' ) ) + '\n'

def composer( which ):
    c = curves( which )
    m = review.msd( review.with_curves( review.composer(
        '', cell, 176, site_list() ), c ) )
    r0, r1 = raman_range( which )
    kr = kraemer()
    q1, q2 = ( { el : ueq( kr[( cr, el )][0] ) for el in elements }
               for cr in ( 1, 2 ) )
    la = review.phonopy_results( 'phonondb' )['sites']['La']['uij']
    p = review.phonopy_results( which )
    vdos = ( vdos_phonondb if which == 'phonondb' else vdos_mp ).format(
        a = p['cell'][0], c = p['cell'][2] ) + vdos_common.format(
            r0 = r0, r1 = r1, m_la = m['La'], m_br = m['Br'],
            k_la = f'{q1["La"]:.4f}', k_br = f'{q1["Br"]:.4f}',
            f_la = q2['La'] / q1['La'], f_br = q2['Br'] / q1['Br'] )
    uij = fill( uij_text.format(
        uijref = ' [2]' if which == 'phonondb' else '',
        r1 = kr[( 1, 'La' )][0][2] / kr[( 1, 'La' )][0][0],
        r2 = kr[( 2, 'La' )][0][2] / kr[( 2, 'La' )][0][0],
        rc = la[2] / la[0] ) )
    if which != 'phonondb':
        uij += f'That calculation is at:\n   {phonondb_url}\n'
    text = header.format( vdos = fill( vdos ), uij = uij, ref2 = ref2[which] )
    comp = review.composer( text, cell, 176, site_list() )
    return review.with_curves( comp, c )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat( composer( 'phonondb' ), fn, where = 'output' )
    matutils.write_ncmat( composer( 'mp' ), fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
