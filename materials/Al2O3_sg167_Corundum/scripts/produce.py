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

# Writes Al2O3_sg167_Corundum.ncmat: structure of Kirfel and Eichhorn (1990,
# COD 9007498) with its representative positions, the VDOS curves of the
# earlier file, and the shape of the displacements (uij) of O from the
# synchrotron refinement (MUSY) of that paper. Also output/ with the
# proposed dynamics (VDOS curves of phonondb) and, for comparisons only,
# those of the Materials Project and of the own DFPT (scripts/dft.py).

import csv
import json
import textwrap

import numpy as np
from phonons import cell, sites

from ncdataprep import compare, matutils, review

fn = 'Al2O3_sg167_Corundum.ncmat'
fractions = { 'Al' : 0.4, 'O' : 0.6 }
hall = 460   # spglib, R-3c hexagonal axes
cellt = tuple( cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                  'gamma' ) )

def kirfel():
    # Table 6 of Kirfel and Eichhorn (1990): refinement -> {column: value}
    # (U in Aa^2, esd dropped).
    f = matutils.subdir( 'input' ) / 'kirfel1990_table6.csv'
    rows = csv.DictReader( line for line in f.read_text().splitlines()
                           if not line.startswith( '#' ) )
    return { r['refinement'] : { k : float( v.split( '(' )[0] ) * 1e-5
                                 for k, v in r.items() if k != 'refinement' }
             for r in rows }

def uij_measured( r ):
    # uij (CIF convention) of Al and O of a refinement of Table 6, with
    # the relations of their site symmetry.
    al = ( r['Al_U11'], r['Al_U11'], r['Al_U33'], r['Al_U11'] / 2, 0, 0 )
    o = ( r['O_U11'], r['O_U22'], r['O_U33'], r['O_U22'] / 2,
          r['O_U23'] / 2, r['O_U23'] )
    return { 'Al' : al, 'O' : o }

def anisotropy( u ):
    # Anisotropy (matutils.anisotropy) of uij in the cell of the file.
    A = review._lattice( cell )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return matutils.anisotropy( np.linalg.eigvalsh( A @ N @ U @ N @ A.T ) )

def site_list():
    # (element, x, y, z[, uij]) of the sites: uij of MUSY where the site is
    # anisotropic (matutils.ANISO_THRESHOLD).
    u = uij_measured( kirfel()['MUSY'] )
    out = []
    for el, p in sites.items():
        if anisotropy( u[el] ) > matutils.ANISO_THRESHOLD:
            out.append( ( el, *p, review.symmetrised_uij(
                u[el], p, cell, hall ) ) )
        else:
            out.append( ( el, *p ) )
    return out

def curves( key ):
    # VDOS curves of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions )

def cv_excess( c, temps ):
    # Harmonic Cv of curves c over the measured Cp (Ditmars et al.) - 1.
    f = matutils.subdir( 'input' ) / 'ditmars1982_table2.csv'
    T, cp = np.loadtxt( f, delimiter = ',', comments = '#', skiprows = 8,
                        unpack = True )
    out = []
    for t in temps:
        cv = sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
                  for el, v in c.items() )
        out.append( 5 * cv / cp[np.argmin( np.abs( T - t ) )] - 1 )
    return out

header = """
Corundum (alpha alumina, alpha-Al2O3, trigonal, SG-167 / R-3c)

Under usual conditions this phase exists from 0 to the melting point at
2327K (NIST-JANAF).

Structure converted from:

   "Accurate structure analysis with synchrotron radiation.
    The electron density in Al2O3 and Cu2O"
   Kirfel, A. and Eichhorn, K. [Acta Crystallographica A 46, 1990]
   DOI: https://dx.doi.org/10.1107/S0108767389012596
   Crystallography Open Database entry 9007498
   https://www.crystallography.net/cod/9007498.html
   (cell from their synchrotron data at 295K, positions from their
    refinement MULSF of the X-ray data of Lewis et al. [LEWIS])

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2300448.html
   https://www.crystallography.net/cod/2101056.html
   https://www.crystallography.net/cod/9007496.html
   https://www.crystallography.net/cod/9007634.html
   https://www.crystallography.net/cod/9008081.html
   https://www.materialsproject.org/materials/mp-1143

DYNAMICS
The shape of the anisotropic displacements (uij) of O is from the
refinement MUSY of the synchrotron X-ray data at 295K of Kirfel and
Eichhorn (Table 6). Only the shape is used, the magnitudes follow from the
VDOS curves. Al has no uij, as it is nearly isotropic there (anisotropy
{aal:.2f}, O {ao:.2f}).

References:
REFERENCES"""

dyn_old = """\
The VDOS curves were extracted by T. Kittelmann using the engauge digitizer
software from Figure 5 of:

  "Dynamical stability of the alpha and theta phases of alumina"
  Lodziana, Z. and Parlinski, K., Physical Review B 67 (2003) 174106
  https://doi.org/10.1103/PhysRevB.67.174106

WRAP They are softer than measurements show: their harmonic heat capacity
is above the measured one [CP] by {c100:.0%} at 100K and {c298:.0%} at 298K,
and the mean squared displacement of Al at 293K is {mal}Aa^2 (O {mo}Aa^2),
while X-ray diffraction at room temperature gives 0.0024 (Kirfel and
Eichhorn, MUSY) to 0.0029Aa^2 [LEWIS] (O 0.0029 to 0.0034Aa^2).
"""

dyn_new = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-1143 in phonondb [PHONONDB]. Their harmonic heat
capacity is above the measured one [CP] by {c100:.0%} at 100K and {c298:.1%}
at 298K, as the calculated acoustic phonons are about 5% softer than those
measured at 20K [DISP]. The mean squared displacements at 293K are
{mal}Aa^2 (Al) and {mo}Aa^2 (O), while X-ray diffraction at room
temperature gives 0.0024 (Kirfel and Eichhorn, MUSY) to 0.0029Aa^2
[LEWIS] (Al) and 0.0029 to 0.0034Aa^2 (O).
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-1143 of the Materials Project [MP] (PBE, pheasy), which have
no non-analytic term (no Born charges), so the longitudinal optical modes
near Gamma are too low. Their harmonic heat capacity is above the measured
one [CP] by {c100:.0%} at 100K and {c298:.1%} at 298K, and below it from 10
to 30K. The longitudinal acoustic branch along Gamma-Z is 20 to 30% softer
than measured at 20K [DISP]. The mean squared displacements at 293K are
{mal}Aa^2 (Al) and {mo}Aa^2 (O), while X-ray diffraction at room
temperature gives 0.0024 (Kirfel and Eichhorn, MUSY) to 0.0029Aa^2
[LEWIS] (Al) and 0.0029 to 0.0034Aa^2 (O).
"""

dyn_dfpt = """\
WRAP The VDOS curves were calculated for NCrystal with Phonopy [PHONOPY] from
Density Functional Perturbation Theory (DFPT) as implemented in Quantum
ESPRESSO {qe}, with the LDA functional and norm-conserving pseudopotentials
(cutoff {ecut:g} Ry for the relaxed cell, volume {vrel:.1%} below the
measured one at 295K, and {ecut_ph:g} Ry for the phonons), with a {k} k-point
mesh, force constants from a {q} q-point grid, and the non-analytic term
from the calculated Born charges and dielectric tensor. Their harmonic heat
capacity differs from the measured one [CP] by {c100:+.1%} at 100K and
{c298:+.1%} at 298K. The mean squared
displacements at 293K are {mal}Aa^2 (Al) and {mo}Aa^2 (O), while X-ray
diffraction at room temperature gives 0.0024 (Kirfel and Eichhorn, MUSY)
to 0.0029Aa^2 [LEWIS] (Al) and 0.0029 to 0.0034Aa^2 (O).
"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    'PHONONDB' : """\
phonondb of A. Togo, Al2O3 (mp-1143):
https://mdr.nims.go.jp/datasets/085cd23e-52cd-43fa-8d44-27371dcc82d5""",
    'CP' : """\
Ditmars, D. A. et al., "Enthalpy and heat-capacity standard
reference material: synthetic sapphire (alpha-Al2O3) from 10 to
2250K", J. Res. Natl. Bur. Stand. 87 (1982) 159,
https://doi.org/10.6028/jres.087.012""",
    'LEWIS' : """\
Lewis, J., Schwarzenbach, D. and Flack, H. D., "Electric field
gradients and charge density in corundum, alpha-Al2O3", Acta
Crystallographica A 38 (1982) 733,
https://doi.org/10.1107/S0567739482001478""",
    'MP' : """\
Materials Project, phonons of Al2O3 (mp-1143):
https://www.materialsproject.org/materials/mp-1143""",
    'DISP' : """\
Schober, H., Strauch, D. and Dorner, B., "Lattice dynamics of
sapphire (Al2O3)", Zeitschrift fuer Physik B 92 (1993) 273,
https://doi.org/10.1007/BF01308745""" }

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    u = uij_measured( kirfel()['MUSY'] )
    t = header.replace( 'DYNAMICS', dyn )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return t.replace( 'REFERENCES', '\n'.join( refs ) ).format(
        aal = anisotropy( u['Al'] ), ao = anisotropy( u['O'] ) )

def composer( txt ):
    return review.composer( txt, cell, '167:h', site_list() )

def msd( c ):
    return review.msd( review.with_curves( composer( '' ), c ), 293 )

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def dfpt_settings():
    # Settings and results of the own DFPT (output/dfpt.json) for dyn_dfpt.
    d = json.loads( ( matutils.subdir( 'output' ) / 'dfpt.json'
                     ).read_text() )['dft']
    v0 = np.linalg.det( review._lattice( cell ) ) / 3
    return { 'qe' : d['code'].split()[-1], 'ecut' : d['ecutwfc_ry'],
             'ecut_ph' : d['ecutwfc_dfpt_ry'],
             'vrel' : 1 - d['volume_aa3'] / v0,
             'k' : 'x'.join( str( n ) for n in d['kgrid'] ),
             'q' : 'x'.join( str( n ) for n in d['qgrid'] ) }

def write( c, dyn, filename, where, **kw ):
    m = msd( c )
    c100, c298 = cv_excess( c, ( 100, 298.15 ) )
    comp = review.with_curves( composer( text( wrapped( dyn.format(
        c100 = c100, c298 = c298, mal = m['Al'], mo = m['O'], **kw ) ) ) ),
                               c )
    matutils.write_ncmat( comp, filename, where = where )

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    write( old, dyn_old, fn, 'results' )
    write( curves( 'phonondb' ), dyn_new, fn, 'output' )
    write( curves( 'mp' ), dyn_mp, fn.replace( '.ncmat', '_mp.ncmat' ),
           'output' )
    write( curves( 'dfpt' ), dyn_dfpt, fn.replace( '.ncmat', '_dfpt.ncmat' ),
           'output', **dfpt_settings() )

if __name__ == '__main__':
    main()
