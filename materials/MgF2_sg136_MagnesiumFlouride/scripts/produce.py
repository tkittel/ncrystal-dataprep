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


# Writes MgF2_sg136_MagnesiumFlouride.ncmat: structure of Baur and Khan
# (1971, COD 9007534) with c=3.0519 instead of its 3.0159 (a misprint),
# VDOS curves of NCrystal 4.4.6, and shapes of the displacements (uij)
# from phonondb (scripts/phonons.py). Also output/ with the proposed
# dynamics (VDOS curves of the own DFPT at the measured cell,
# scripts/dft_measured.py) and, for comparisons only, those of the
# Materials Project, of phonondb and of the own DFPT at the relaxed cell
# (scripts/dft.py).

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'MgF2_sg136_MagnesiumFlouride.ncmat'
fractions = { 'Mg' : 1 / 3, 'F' : 2 / 3 }
cell = { 'a' : 4.6213, 'b' : 4.6213, 'c' : 3.0519, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Mg' : ( 0, 0, 0 ), 'F' : ( 0.3028, 0.3028, 0 ) }
hall = 419   # spglib, P4_2/mnm

header = """
Magnesium fluoride (MgF2, sellaite, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to 1536K.

Structure converted from:

   "Rutile-type compounds. IV. SiO2, GeO2 and a comparison with other
    rutile-type structures"
   Baur, W. H. and Khan, A. A. [Acta Crystallographica B 27, 1971]
   DOI: https://dx.doi.org/10.1107/S0567740871005466
   Crystallography Open Database entry 9007534
   https://www.crystallography.net/cod/9007534.html

The paper (Table 1) and that entry have c=3.0159Aa, a misprint: c=3.0519Aa
is used, as in Table 5 of the paper and in W. H. Baur, Acta Cryst. B 32
(1976) 2200. COD 9007434 and 9009075 (c=3.052Aa) and the NBS powder pattern
(a=4.623Aa, c=3.052Aa at 27C, H. E. Swanson et al., NBS Circular 539, vol.
IV, 1955) agree with it.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9007434.html
   https://www.crystallography.net/cod/9009075.html
   https://www.materialsproject.org/materials/mp-1249

DYNAMICS
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy [PHONOPY] for 293K, from the PBEsol phonon calculation of mp-1249
in phonondb [PHONONDB]. They agree with the shapes measured by neutron
diffraction at 300K [VV]. Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves.

References:
REFERENCES"""

dyn_old = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files from
phonondb [PHONONDB2018] and OCLIMAX [OCLIMAX]
software by Kemal Ramic from ESS Spallation Physics group. Their harmonic
heat capacity is above the measured one [CP] by {c60:.0%} at {t60:.0f}K and
{c100:.0%} at {t100:.0f}K. The mean squared displacements at 300K are {mmg}Aa^2
(Mg) and {mf}Aa^2 (F), while neutron diffraction on a single crystal
gives 0.0047 (Mg) and 0.0079Aa^2 (F) [VV].
"""

dyn_phonondb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-1249 in phonondb [PHONONDB] (a later version than
that of the curves of NCrystal 4.4.6). Their harmonic heat capacity is above
the measured one [CP] by {c60:.0%} at {t60:.0f}K and {c100:.0%} at
{t100:.0f}K. The mean squared displacements at 300K are {mmg}Aa^2 (Mg) and
{mf}Aa^2 (F), while neutron diffraction on a single crystal gives 0.0047
(Mg) and 0.0079Aa^2 (F) [VV].
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-1249 of the Materials Project [MP] (pheasy), with the Born
charges and dielectric tensor of the same calculation. These force constants
are unstable: the shear wave along [110] has imaginary frequencies near Gamma
(down to -1.5 THz), which are left out of the curves. Their harmonic heat
capacity differs from the measured one [CP] by {c60:+.1%} at {t60:.0f}K and
{c100:+.1%} at {t100:.0f}K, and their entropy gain from 51 to 298K by
{ds:+.1%}. The mean squared displacements at 300K are {mmg}Aa^2 (Mg) and
{mf}Aa^2 (F), while neutron diffraction on a single crystal gives 0.0047 (Mg)
and 0.0079Aa^2 (F) [VV].
"""

dyn_dfpt = """\
WRAP The VDOS curves were calculated for NCrystal with Phonopy [PHONOPY] from
Density Functional Perturbation Theory (DFPT) as implemented in Quantum
ESPRESSO {qe}, with the LDA functional and norm-conserving pseudopotentials
(cutoff {ecut:g} Ry for the relaxed cell, volume {vrel:.1%} below the
measured one at room temperature, and {ecut_ph:g} Ry for the phonons), with
a {k} k-point mesh, force constants from a {q} q-point grid, and the
non-analytic term from the calculated Born charges and dielectric tensor.
Their harmonic heat capacity differs from the measured one [CP] by
{c60:+.1%} at {t60:.0f}K and {c100:+.1%} at {t100:.0f}K, and their entropy
gain from 51 to 298K by {ds:+.1%}. The mean squared displacements at 300K are
{mmg}Aa^2 (Mg) and {mf}Aa^2 (F), while neutron diffraction on a single
crystal gives 0.0047 (Mg) and 0.0079Aa^2 (F) [VV].
"""

dyn_dfpt_measured = """\
WRAP The VDOS curves were calculated for NCrystal with Phonopy [PHONOPY]
from Density Functional Perturbation Theory (DFPT) as implemented in Quantum
ESPRESSO {qe}, with the LDA functional and norm-conserving pseudopotentials,
at the measured cell (a=4.6213Aa, c=3.0519Aa, where the LDA gives a pressure
of {p:.0f} kbar), with the position of F relaxed there (x={x:.4f}, cutoff
{ecut:g} Ry) and {ecut_ph:g} Ry for the phonons, with a {k} k-point mesh,
force constants from a {q} q-point grid, and the non-analytic term from the
calculated Born charges and dielectric tensor. Their harmonic heat capacity
differs from the measured one [CP] by {c60:+.1%} at {t60:.0f}K and
{c100:+.1%} at {t100:.0f}K, and their entropy gain from 51 to 298K by
{ds:+.1%}. The mean squared displacements at 300K are {mmg}Aa^2 (Mg) and
{mf}Aa^2 (F), while neutron diffraction on a single crystal gives 0.0047
(Mg) and 0.0079Aa^2 (F) [VV].
"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    'PHONONDB' : """\
phonondb of A. Togo, MgF2 (mp-1249):
https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5""",
    'PHONONDB2018' : """\
Kyoto University database of phonon calculations (phonondb), files
for MgF2 (mp-1249) of its version of 2018-04-17. A later version is
at: https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'MP' : """\
Materials Project, phonons of MgF2 (mp-1249):
https://www.materialsproject.org/materials/mp-1249""",
    'CP' : """\
Todd, S. S., "Heat capacities at low temperatures and entropies of
magnesium and calcium fluorides", J. Am. Chem. Soc. 71 (1949) 4115,
https://doi.org/10.1021/ja01180a068""",
    'VV' : """\
Vidal-Valat, G., Vidal, J.-P., Zeyen, C. M. E. and Kurki-Suonio,
K., "Neutron diffraction study of magnesium fluoride single
crystals", Acta Crystallographica B 35 (1979) 1584,
https://doi.org/10.1107/S0567740879007184""" }

def todd():
    # T (K) and Cp (J/(K mol MgF2)) of Todd (1949), Table I, measured rows.
    f = matutils.subdir( 'input' ) / 'todd1949_table1.csv'
    rows = [ r for r in csv.DictReader(
        line for line in f.read_text().splitlines()
        if not line.startswith( '#' ) ) if not r['note'] ]
    return ( np.array( [ float( r['T_K'] ) for r in rows ] ),
             4.184 * np.array( [ float( r['Cp_cal_per_deg_mol'] )
                                 for r in rows ] ) )

# Entropy at 298.16K of Todd (1949), J/(K mol MgF2), and its error, and
# its measured part, the gain from 51.00 to 298.16K (Table II).
todd_s298 = ( 13.68 * 4.184, 0.07 * 4.184 )
todd_ds = 13.14 * 4.184

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    t = header.replace( 'DYNAMICS', dyn )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return t.replace( 'REFERENCES', '\n'.join( refs ) )

def uij( site ):
    return [ float( f'{x:.4g}' ) + 0.0 for x in site['uij'] ]

def site_list():
    # (element, x, y, z, uij) with the uij of phonondb at 293K.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['phonondb']['sites']
    return [ ( el, *p, uij( ph[el] ) ) for el, p in sites.items() ]

def composer( txt ):
    return review.composer( txt, cell, 136, site_list() )

def curves( key ):
    # VDOS curves of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions )

def cv_excess( c, temps ):
    # (T, harmonic Cv of curves c over the measured Cp (Todd) - 1) at the
    # measured temperatures T nearest to temps.
    T, cp = todd()
    out = []
    for t in temps:
        i = np.argmin( np.abs( T - t ) )
        cv = sum( fractions[el] * compare.cv( *compare.full_curve( *v ), T[i] )
                  for el, v in c.items() )
        out.append( ( T[i], 3 * cv / cp[i] - 1 ) )
    return out

def ds_excess( c ):
    # Harmonic entropy gain of curves c from 51.00 to 298.16K over the
    # measured one of Todd - 1.
    s = [ sum( fractions[el] * compare.entropy( *compare.full_curve( *v ), t )
               for el, v in c.items() ) for t in ( 51.0, 298.16 ) ]
    return 3 * ( s[1] - s[0] ) / todd_ds - 1

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def dfpt_settings( tag = '' ):
    # Settings and results of an own DFPT (output/dfpt{tag}.json) for
    # dyn_dfpt and dyn_dfpt_measured.
    d = json.loads( ( matutils.subdir( 'output' ) / f'dfpt{tag}.json'
                     ).read_text() )['dft']
    v0 = cell['a']**2 * cell['c']
    res = { 'qe' : d['code'].split()[-1], 'ecut' : d['ecutwfc_ry'],
            'ecut_ph' : d['ecutwfc_dfpt_ry'],
            'vrel' : 1 - d['volume_aa3'] / v0,
            'k' : 'x'.join( str( n ) for n in d['kgrid'] ),
            'q' : 'x'.join( str( n ) for n in d['qgrid'] ) }
    if tag:
        res.update( p = d['pressure_kbar'], x = d['atoms'][2][1] )
    return res

def write( c, dyn, filename, where, **kw ):
    m = review.msd( review.with_curves( composer( '' ), c ), 300 )
    ( t60, c60 ), ( t100, c100 ) = cv_excess( c, ( 60, 100 ) )
    comp = review.with_curves( composer( text( wrapped( dyn.format(
        t60 = t60, c60 = c60, t100 = t100, c100 = c100, ds = ds_excess( c ),
        mmg = m['Mg'], mf = m['F'], **kw ) ) ) ), c )
    matutils.write_ncmat( comp, filename, where = where )

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    write( old, dyn_old, fn, 'results' )
    write( curves( 'dfpt_measured' ), dyn_dfpt_measured, fn, 'output',
           **dfpt_settings( '_measured' ) )
    write( curves( 'mp' ), dyn_mp, fn.replace( '.ncmat', '_mp.ncmat' ),
           'output' )
    write( curves( 'phonondb' ), dyn_phonondb,
           fn.replace( '.ncmat', '_phonondb.ncmat' ), 'output' )
    write( curves( 'dfpt' ), dyn_dfpt, fn.replace( '.ncmat', '_dfpt.ncmat' ),
           'output', **dfpt_settings() )

if __name__ == '__main__':
    main()
