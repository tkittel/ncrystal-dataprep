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



# Writes SrH2_sg62_StrontiumHydride.ncmat: the file of NCrystal 4.4.6 as it
# is (structure of Sichla and Jacobs 1996, COD 4030810, VDOS curves from the
# phonondb of 2018 processed with OCLIMAX), as the review found no error of
# its data that a quick fix would correct. In output/:
# - SrH2_sg62_StrontiumHydride.ncmat, proposed: the neutron structure of
#   SrD2 of Verbraeken et al. 2009 (COD 7200688, D->H, D sites taken as
#   full), the VDOS curves and the shapes of the displacements (uij) from
#   the force constants of mp-23714 in the Materials Project
#   (scripts/phonons.py), and the header updated,
# - SrH2_sg62_StrontiumHydride_phonondb.ncmat, the same structure with the
#   VDOS curves and uij of phonondb mp-23714, an alternative shown on the
#   validation page,
# - SrH2_sg62_StrontiumHydride_header.ncmat, the file of NCrystal 4.4.6 with
#   only its header corrected (title, phase range, references, the address
#   of phonondb, the authors of OCLIMAX), in case the proposed file is not
#   taken.

import textwrap

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, review

fn = 'SrH2_sg62_StrontiumHydride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_header = fn.replace( '.ncmat', '_header.ncmat' )
cell = { 'a' : 6.3673, 'b' : 3.86291, 'c' : 7.30892, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
hall = 292 # Pnma
# Sites of COD 7200688 (labels of phonons.py: H1 is D1 there, with four Sr
# neighbours, H2 is D2, with five).
positions = ( ( 'Sr', 'Sr', ( 0.2399, 0.25, 0.11074 ) ),
              ( 'H1', 'H', ( 0.3542, 0.25, 0.4265 ) ),
              ( 'H2', 'H', ( 0.9742, 0.25, 0.678 ) ) )

head = """
Strontium hydride (SrH2, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to 1128K, where it
transforms into another phase (Peterson and Colburn, J. Phys. Chem. 70, 468
(1966)).

Structure converted from:

   "Structural and electrical properties of calcium and strontium hydrides"
   Verbraeken, M.C., Suard, E., Irvine, J.T.S. [J. Mater. Chem. 19, 2766
   (2009)]
   DOI: https://dx.doi.org/10.1039/b820173k
   Crystallography Open Database entry 7200688
   https://www.crystallography.net/cod/7200688.html [with D->H]

The structure is that of SrD2 from neutron powder diffraction at 298K. The D
sites, refined there with occupancies of 0.965 and 0.937 (SrD1.90), are taken
as fully occupied, for stoichiometric SrH2 (Peterson and Colburn found almost
exactly SrH2 in equilibrium with Sr below 500C). Single crystal X-ray
diffraction of SrD2 (Sichla and Jacobs, Eur. J. Solid State Inorg. Chem. 33,
453 (1996)) gives the same cell within 0.3% and Sr position, but H positions
known only to about 0.06Aa, which lie 0.11 and 0.17Aa from these. At 2K the
cell of SrH2 is 0.97% larger in volume than that of SrD2, with H positions
within 0.016Aa of these (neutron powder diffraction, Ting et al., Phys. Chem.
Chem. Phys. 12, 2083 (2010)), so the density here is likely about 1% too high
for SrH2.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/4030810.html [with D->H]
   https://www.materialsproject.org/materials/mp-23714
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants
and Born charges of the Materials Project for mp-23714 [2] (VASP and
pheasy, at its relaxed cell, a={a:.4f}, b={b:.4f}, c={c:.4f}Aa). They
reproduce the energies of the five main peaks of the spectrum of hydrogen
measured by inelastic neutron scattering at 16K [3] within 2.0meV. The
mean squared displacement of Sr at 293K is 0.0098Aa^2, while single
crystal X-ray diffraction of SrD2 gives 0.0089Aa^2 (Sichla and Jacobs).

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the same force constants. Only the shapes are used,
the magnitudes of the displacements follow from the VDOS curves.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Materials Project, phonons of mp-23714 (VASP and pheasy),
      https://www.materialsproject.org/materials/mp-23714
 [3]: Colognesi, D., Barrera, G., Ramirez-Cuesta, A.J., Zoppi, M.,
      "Hydrogen self-dynamics in orthorhombic alkaline earth hydrides
      through incoherent inelastic neutron scattering",
      J. Alloys Compd. 427, 18-24 (2007),
      https://doi.org/10.1016/j.jallcom.2006.03.031
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23714 (with Born charges) in the phonondb of A. Togo [2],
made at its relaxed cell (a={a:.4f}, b={b:.4f}, c={c:.4f}Aa, its volume
6.2% below that of the neutron refinement). The peaks of the spectrum of
hydrogen lie 1 to 4meV higher than those measured by inelastic neutron
scattering at 16K [3].

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the same phonon calculation. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Phonon database of A. Togo (phonondb), files for SrH2 (mp-23714):
    https://mdr.nims.go.jp/datasets/97808b94-52f3-47fa-9209-8ce6cffe4377
 [3]: Colognesi, D., Barrera, G., Ramirez-Cuesta, A.J., Zoppi, M.,
      "Hydrogen self-dynamics in orthorhombic alkaline earth hydrides
      through incoherent inelastic neutron scattering",
      J. Alloys Compd. 427, 18-24 (2007),
      https://doi.org/10.1016/j.jallcom.2006.03.031
"""

# Header of the file of NCrystal 4.4.6 corrected (data lines unchanged).
header_446 = """
Strontium hydride (SrH2, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to 1128K, where it
transforms into another phase (Peterson and Colburn, J. Phys. Chem. 70, 468
(1966)).

Structure converted from:

   "Single crystal X-ray structure determinations on calcium and strontium
    deuteride, CaD2 and SrD2"
   Sichla, T. and Jacobs, H. [Eur. J. Solid State Inorg. Chem. 33, 453
   (1996)]
   Crystallography Open Database entry 4030810
   https://www.crystallography.net/cod/4030810.html [with D->H]

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/7200688.html [with D->H]
   https://www.materialsproject.org/materials/mp-23714

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Phonon database of A. Togo (phonondb), files for SrH2 (mp-23714):
    https://mdr.nims.go.jp/datasets/97808b94-52f3-47fa-9209-8ce6cffe4377
 [3]: Cheng, Y. Q., Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX",
      J. Chem. Theory Comput. 16, 5212-5217 (2020)
"""

# One msd for both H sites, and the shapes of the uij of Sr (inserted into
# the VDOS texts before their references).
sites_text = """
This file has one VDOS curve for H, so both H sites get the mean squared
displacement of that curve ({msd_h:.4f}Aa^2 at 293K). The same
phonons give the site with four Sr neighbours {u1:.4f}Aa^2 and that with
five {u2:.4f}Aa^2 (Ueq at 293K), and neutron diffraction of SrD2 a ratio of
{ratio_meas:.2f} between the second and the first: here the msd of the
first is {d1:.0%} larger and that of the second {d2:.0%} smaller than
calculated. With one VDOS curve per site (from the same phonons) the Bragg
cross sections change by {bragg:.1%} at most, the total cross section from
1meV to 1eV by {xs:.1%} at most.

The uij of Sr measured in SrD2 are more anisotropic than these (spread of
the principal values over the mean {an_x:.2f} by single crystal X-ray
diffraction, {an_n:.2f} by neutron powder diffraction, against {an_c:.2f}),
but differ in form from each other (U33/U11 {r_x:.2f} and {r_n:.2f}). With
either measured shape the Bragg cross sections change by {sr_rms:.2%} rms.
"""

def anisotropy( u ):
    # (largest - smallest) / mean of the principal values of uij of an
    # orthorhombic cell (U12 = U23 = 0 on the sites of SrH2).
    e = np.linalg.eigvalsh( [ [ u[0], 0, u[4] ], [ 0, u[1], 0 ],
                              [ u[4], 0, u[2] ] ] )
    return float( ( e[-1] - e[0] ) / e.mean() )

def cif_uij( f ):
    # {label: [U11, U22, U33, U12, U13, U23]} of a CIF file of input/.
    lines = ( matutils.subdir( 'input' ) / f ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_U_11' )
    while lines[i].startswith( '_' ):
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and \
            not lines[i].startswith( ( 'loop_', '_' ) ):
        w = lines[i].split()
        out[w[0]] = [ float( x.partition( '(' )[0] ) for x in w[1:7] ]
        i += 1
    return out

def site_curve( key, lbl ):
    # VDOS curve of a site: the mean of its per-axis curves in
    # output/vdos_<key>.txt (from the mesh of the uij), in the form of
    # review.ncmat_curves.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    cols = f.read_text().splitlines()[2].split()[2:]
    d = np.loadtxt( f )
    E = d[:, 0]
    g = d[:, [ i for i, k in enumerate( cols )
               if k.startswith( f'{lbl}[' ) ]].mean( axis = 1 )
    sel = E >= 0.002 - 1e-9
    E, g = E[sel], g[sel]
    n = np.nonzero( g > 1e-6 * g.max() )[0].max() + 1
    return ( float( E[0] ), float( E[n-1] ) ), [
        float( f'{x:.5g}' ) for x in g[:n] / g.max() ]

def per_site( key ):
    # The structure of the proposed file with one VDOS curve per H site
    # (labels H1 and H2, written as X1 and X2 is H) from the phonons of key.
    st = sites( key )
    c = review.composer( '', cell, '62:abc', [
        ( 'Sr', *st[0][1:] ), ( 'H1', *st[1][1:] ), ( 'H2', *st[2][1:] ) ] )
    for lbl in ( 'H1', 'H2' ):
        c.set_composition( lbl, 'H' )
        c.set_dyninfo_vdos( lbl, *site_curve( key, lbl ) )
    c.set_dyninfo_vdos( 'Sr', *review.ncmat_curves(
        matutils.subdir( 'output' ) / f'vdos_{key}.txt', ( 'Sr', ) )['Sr'] )
    return c

def with_sr_uij( comp, key, u ):
    # The composer comp (with the uij of key) with the uij of Sr replaced
    # by u.
    c = comp.clone()
    st = sites( key )
    c.set_atomsites( [ ( 'Sr', *st[0][1:4], u ),
                       *( ( 'H', *x[1:] ) for x in st[1:] ) ] )
    return c

def differences( c1, c2 ):
    # Largest relative difference of the Bragg cross sections (0.5 to 7Aa,
    # where above 1e-3 barn/atom) and of the total cross sections (1meV to
    # 1eV, at 20 and 293.15K) of composers c2 against c1, and the rms of the
    # Bragg difference over the mean.
    wl = np.linspace( 0.5, 7.0, 2601 )
    a, b = ( c.load( 'temp=293.15K;comp=bragg' ).scatter.xsect( wl = wl )
             for c in ( c1, c2 ) )
    sel = a > 1e-3
    E = np.geomspace( 1e-3, 1.0, 300 )
    xs = 0.0
    for t in ( 20, 293.15 ):
        m1, m2 = ( c.load( f'temp={t}K' ) for c in ( c1, c2 ) )
        d = ( m2.scatter.xsect( E ) + m2.absorption.xsect( E ) ) / (
            m1.scatter.xsect( E ) + m1.absorption.xsect( E ) ) - 1
        xs = max( xs, float( np.abs( d ).max() ) )
    return ( float( np.abs( ( b - a ) / a )[sel].max() ), xs,
             float( np.sqrt( np.mean( ( b - a )**2 ) ) / a.mean() ) )

def sites_numbers( key, comp ):
    # The numbers of sites_text for the phonons of key and the composer of
    # the data file comp.
    ph = review.phonopy_results( key )['sites']
    u1, u2 = ( sum( ph[k]['uij'][:3] ) / 3 for k in ( 'H1', 'H2' ) )
    mean = 0.5 * ( u1 + u2 )
    v = cif_uij( 'cod_7200688.cif' )
    x = cif_uij( 'cod_4030810.cif' )['Sr']
    bragg, xs, _ = differences( comp, per_site( key ) )
    sr_rms = max( differences( comp, with_sr_uij( comp, key, u ) )[2]
                  for u in ( x, v['Sr'] ) )
    return { 'msd_h' : float( review.msd( comp )['H'] ), 'u1' : u1, 'u2' : u2,
             'ratio_meas' : sum( v['D2'][:3] ) / sum( v['D1'][:3] ),
             'd1' : mean / u1 - 1, 'd2' : 1 - mean / u2, 'bragg' : bragg,
             'xs' : xs, 'an_x' : anisotropy( x ),
             'an_n' : anisotropy( v['Sr'] ),
             'an_c' : anisotropy( ph['Sr']['uij'] ), 'r_x' : x[2] / x[0],
             'r_n' : v['Sr'][2] / v['Sr'][0], 'sr_rms' : sr_rms }

def header( key, comp = None ):
    # The header for the phonons of key, comp the composer of the data file
    # (for the numbers of sites_text, left out without it).
    a, b, c = review.phonopy_results( key )['cell_lengths']
    v = vdos_mp if key == 'mp' else vdos_phonondb
    text = v.format( a = a, b = b, c = c )
    if comp is not None:
        i = text.index( '\nReferences:' )
        t = sites_text.format( **sites_numbers( key, comp ) )
        t = '\n\n'.join( textwrap.fill( ' '.join( p.split() ), 77 )
                         for p in t.strip().split( '\n\n' ) )
        text = text[:i] + '\n' + t + '\n' + text[i:]
    return head + text

def sites( key ):
    # (element, x, y, z, uij) with the uij of key, symmetrised.
    ph = review.phonopy_results( key )['sites']
    return [ ( el, *p, review.symmetrised_uij( ph[lbl]['uij'], p, cell,
                                               hall ) )
             for lbl, el, p in positions ]

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output' )
    matutils.write_ncmat_text( ( inp / fn ).read_text(), fn )
    matutils.write_ncmat_text( matutils.with_header( inp / fn, header_446 ),
                               fn_header, where = 'output' )
    for key, f in ( ( 'mp', fn ), ( 'phonondb', fn_phonondb ) ):
        curves = review.ncmat_curves( out / f'vdos_{key}.txt', ( 'Sr', 'H' ) )
        c = review.with_curves( review.composer( '', cell, '62:abc',
                                                 sites( key ) ), curves )
        c = review.with_curves( review.composer( header( key, c ), cell,
                                                 '62:abc', sites( key ) ),
                                curves )
        matutils.write_ncmat( c, f, where = 'output' )
    review.check_uij( out / fn, [ ( el, *p ) for el, *p in sites( 'mp' ) ],
                      hall, lambda _el, u: [ u[0], u[1], u[2], u[3], -u[4],
                                             u[5] ],
                      'with U13 of opposite sign' )
    for lbl, g in ( ( 'NCrystal 4.4.6', inp / fn ), ( 'proposed', out / fn ),
                    ( 'phonondb', out / fn_phonondb ) ):
        info = NC.createInfo( f'{g};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K',
               ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                          for a in info.atominfos ) )

if __name__ == '__main__':
    main()
