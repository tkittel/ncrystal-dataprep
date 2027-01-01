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

# Writes ZrF4-beta_sg84.ncmat: the header rewritten (it is the tetragonal
# alpha form, metastable, with a note on its too soft VDOS curves), the data
# lines as in the earlier file. Also the candidates of output/: the proposed
# ZrF4-beta_sg84.ncmat with the VDOS curves and the shapes of the
# displacements (uij) of the Materials Project phonons (mp-561384, with Born
# charges), at the sites of the CIF file, and ZrF4-beta_sg84_phonondb.ncmat
# with those of phonondb instead (scripts/phonons.py).

import json

from phonons import cell, sites

from ncdataprep import matutils, review

fn = 'ZrF4-beta_sg84.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
HALL = 358 # P4_2/m in spglib

title = """
Zirconium tetrafluoride (alpha-ZrF4, tetragonal, SG-84 / P4_2/m)

Despite the file name, this is the tetragonal alpha form. It is metastable
under usual conditions: the stable form is monoclinic beta-ZrF4, into
which it turns irreversibly when heated above about 780K [S].

Structure converted from:

   "Structure du tetrafluorure de zirconium, ZrF4 alpha"
   Papiernik, R., Mercurio, D. and Frit, B. [Acta Crystallographica B38,
   1982]
   DOI: https://dx.doi.org/10.1107/S0567740882008760
   Crystallography Open Database entry 2108041
   https://www.crystallography.net/cod/2108041.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-561384
"""

# The released curves, with a note on their quality:
vdos_old = """
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

The phonon calculation behind these curves (1x1x2 supercell) is unstable,
with imaginary modes down to {fmin:.1f}THz, and the curves are too soft: at
293K they give mean squared displacements of {mzr}Aa^2 (Zr) and {mf}Aa^2
(F), while single crystal X-ray diffraction at room temperature [S] gives
Ueq of 0.0029Aa^2 (Zr) and 0.0074 to 0.0106Aa^2 (F, mean 0.0086Aa^2). All
sites are anisotropic in phonon calculations, but no uij are given.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for ZrF4 (mp-561384) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/a65b2458-7a6a-4922-8c8d-dcba2bc3e376
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [S]: The structure reference above.
"""

# The curves of the Materials Project (proposed):
vdos_mp = """
The VDOS curves and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy[1] for 293K, from the force constants of the
Materials Project[2] (VASP and pheasy, DFT, 2x2x2 supercell, with its Born
charges), at its relaxed cell (a={a:.4f}Aa, c={c:.4f}Aa), which has no
imaginary modes. Only the shapes of the uij are used, the magnitudes of
the displacements follow from the VDOS curves. At 293K these give mean
squared displacements of {mzr}Aa^2 (Zr) and {mf}Aa^2 (F), while single
crystal X-ray diffraction at room temperature [S] gives Ueq of 0.0029Aa^2
(Zr) and 0.0074 to 0.0106Aa^2 (F, mean 0.0086Aa^2), without absorption
correction, which would raise them by about 0.0004Aa^2. The heat
capacity of alpha-ZrF4 has not been measured. For monoclinic beta-ZrF4 the
same kind of calculation (mp-1194272) gives a harmonic heat capacity
{b20:.0f}%, {b50:.0f}% and {b100:.0f}% above the one measured [3] at 20, 50 and
100K, so the low energy modes of these curves are probably too soft as
well. A PBEsol calculation of phonondb (mp-561384, 1x1x2 supercell) is
unstable.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Materials Project, phonons of mp-561384,
      https://www.materialsproject.org/materials/mp-561384
 [3]: Westrum, E. F., Jr., "Zirconium Tetrafluoride - Heat Capacity and
      Thermodynamic Properties from 5 to 307K", Journal of Chemical and
      Engineering Data 10 (1965) 140, https://doi.org/10.1021/je60025a021
 [S]: The structure reference above.
"""

# The curves of phonondb (a candidate):
vdos_phonondb = """
The VDOS curves and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy[1] for 293K, from the PBEsol phonon calculation of
mp-561384 (1x1x2 supercell, no Born charges) in phonondb[2]. It is
unstable: {nimag:.1f}% of the modes are imaginary (down to {fmin:.1f}THz),
and are left out. Only the shapes of the uij are used, the magnitudes of
the displacements follow from the VDOS curves. At 293K these give mean
squared displacements of {mzr}Aa^2 (Zr) and {mf}Aa^2 (F), while single
crystal X-ray diffraction at room temperature [S] gives Ueq of 0.0029Aa^2
(Zr) and 0.0074 to 0.0106Aa^2 (F, mean 0.0086Aa^2), without absorption
correction, which would raise them by about 0.0004Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb, mp-561384,
    https://mdr.nims.go.jp/datasets/a65b2458-7a6a-4922-8c8d-dcba2bc3e376
 [S]: The structure reference above.
"""

def phonopy( key ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def westrum():
    # T (K), Cp and S (J/(K mol ZrF4)) of Table II of Westrum 1965.
    rows = [ ln.split( ',' ) for ln in ( matutils.subdir( 'input' )
             / 'westrum1965_table2.csv' ).read_text().splitlines()
             if ln and not ln.startswith( ( '#', 'T,' ) ) ]
    return { float( t ) : ( 4.184 * float( c ), 4.184 * float( s ) )
             for t, c, s in rows }

def beta_excess( t ):
    # Cv of the Materials Project phonons of beta-ZrF4 over the Cp of Westrum
    # 1965, minus one, at temperature t.
    th = phonopy( 'mp_beta' )['thermal']
    return th['cv'][ th['temperatures'].index( t ) ] / westrum()[t][0] - 1

def site_list( key = 'mp' ):
    # (element, x, y, z, uij) of the sites of COD 2108041, uij of the
    # phonons of key, symmetrised and rounded.
    ph = phonopy( key )['sites']
    return [ ( lbl[:2].rstrip( '123456' ), *p, review.symmetrised_uij(
        ph[lbl]['uij'], p, cell, HALL ) ) for lbl, p in sites.items() ]

def curves( key ):
    # VDOS curves of phonons key for a data file, values below 1e-6 of the
    # maximum (in the gap of the spectrum) set to zero.
    out = review.ncmat_curves( matutils.subdir( 'output' )
                               / f'vdos_{key}.txt', ( 'Zr', 'F' ) )
    return { el : ( eg, [ x if x >= 1e-6 else 0.0 for x in g ] )
             for el, ( eg, g ) in out.items() }

def candidate( key, text ):
    # Composer of a candidate with the curves and uij of phonons key.
    return review.with_curves( review.composer( text, cell, 84,
                                                site_list( key ) ),
                               curves( key ) )

def main():
    src = matutils.subdir( 'input' ) / fn
    pdb = phonopy( 'phonondb' )
    m = review.msd( review.with_curves( review.composer( '', cell, 84,
        [ s[:4] for s in site_list() ] ), review.old_curves( src ) ) )
    header = title + vdos_old.format( fmin = pdb['min_frequency_THz'],
                                      mzr = m['Zr'], mf = m['F'] )
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    mp = phonopy( 'mp' )
    m = review.msd( candidate( 'mp', '' ) )
    text = title + vdos_mp.format(
        a = mp['cell'][0], c = mp['cell'][2], mzr = m['Zr'], mf = m['F'],
        **{ f'b{t}' : 100 * beta_excess( t ) for t in ( 20, 50, 100 ) } )
    matutils.write_ncmat( candidate( 'mp', text ), fn, where = 'output' )
    m = review.msd( candidate( 'phonondb', '' ) )
    th = pdb['thermal']
    text = title + vdos_phonondb.format(
        nimag = 100 * th['imaginary_fraction'], fmin = th['min_frequency_THz'],
        mzr = m['Zr'], mf = m['F'] )
    matutils.write_ncmat( candidate( 'phonondb', text ), fn_phonondb,
                          where = 'output' )

if __name__ == '__main__':
    main()
