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

# The data files. results/Be3N2_sg206_BerylliumNitride.ncmat is the file of
# NCrystal as it is (no error that needs a quick fix was found).
# output/Be3N2_sg206_BerylliumNitride.ncmat, proposed for it: the same
# structure (at the representative positions of the CIF file) and VDOS
# curves, with the shapes of the anisotropic displacements (uij) of phonondb
# mp-18337 and a header following docs/ncmat_style.md (phase range, full
# references, the heat capacity and entropy of the curves against the
# calorimetry of Furukawa and Reilly 1970 and of Justice 1969). Also, the
# alternatives on the validation page, with the same structure, uij and
# header: the VDOS curves of phonondb mp-18337 (_phonondb.ncmat) and of the
# force constants of the Materials Project mp-18337 (_mp.ncmat).

import csv
import textwrap

import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils, review

fn = 'Be3N2_sg206_BerylliumNitride.ncmat'
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fractions = { 'Be' : 3 / 5, 'N' : 2 / 5 }
a = 8.14518
cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
hall = 502   # spglib, Ia-3 (-I 2b 2c 3)
# Sites as in COD 7222775 (labels as in phonons.py).
sites = { 'Be' : ( 0.3865, 0.1465, 0.3758 ), 'N1' : ( 0.9785, 0, 0.25 ),
          'N2' : ( 0.25, 0.25, 0.25 ) }
phonondb_uuid = '0d487846-2d76-4a7e-8dfa-a44dac59b913'

header = """
Beryllium nitride (alpha-Be3N2, cubic, SG-206 / Ia-3)

WRAP Under usual conditions this phase exists from 0 to about 1720K, where
it slowly transforms into hexagonal beta-Be3N2 (at 1450(50)C [PHASE]).

Structure converted from:

   "Rietveld refinement of the crystal structure of alpha-Be3N2 and the
    experimental determination of optical band gaps for Mg3N2, Ca3N2 and
    CaMg2N2"
   Reckeweg, O., Lind, C., Simon, A. and DiSalvo, F. J.
   [Zeitschrift fuer Naturforschung B 58, 2003]
   DOI: https://dx.doi.org/10.1515/znb-2003-0124
   Crystallography Open Database entry 7222775
   https://www.crystallography.net/cod/7222775.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-18337

WRAP The shapes of the anisotropic displacements (uij) are those of the
PBEsol phonon calculation of mp-18337 in phonondb [PHONONDB] at 293K
(none have been measured). Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves.

DYNAMICS

References:
REFERENCES"""

dyn_file = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files
from phonondb [PHONONDB2018] and OCLIMAX [OCLIMAX] software by Kemal Ramic
from ESS Spallation Physics group. They start at 31.5meV, below which
NCrystal extends them as E^2. Their harmonic heat capacity is below the
heat capacity measured by adiabatic calorimetry [CP] by {c20:.0%} at 20K,
{c50:.0%} at 50K, {c100:.1%} at 100K and {c298:.1%} at 298.15K, and their
entropy at 298.15K is {s298:.1%} below the measured one: the phonon
energies are on average about {soft:.1%} too high, more so the lowest
ones. Against the calorimetry of another sample [CP2] the heat capacity is
{j50:.0%} low at 50K and {j298:.1%} at 298.15K, the entropy at 298.15K
{sj298:.1%}. The mean squared displacements at 293K are {mbe}Aa^2 (Be) and
{mn}Aa^2 (N).
"""

dyn_pdb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-18337 in phonondb [PHONONDB] (force constants of
the conventional cell of 80 atoms, without Born charges). Their harmonic
heat capacity is below the heat capacity measured by adiabatic calorimetry
[CP] by {c20:.0%} at 20K, {c50:.0%} at 50K, {c100:.1%} at 100K and
{c298:.1%} at 298.15K, and their entropy at 298.15K is {s298:.1%} below
the measured one. Against the calorimetry of another sample [CP2] the
heat capacity is {j50:.0%} low at 50K and {j298:.1%} at 298.15K, the
entropy at 298.15K {sj298:.1%}. The mean squared displacements at 293K are
{mbe}Aa^2 (Be) and {mn}Aa^2 (N).
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-18337 of the Materials Project [MP] (pheasy, 320 atoms,
with Born charges). Their harmonic heat capacity is below the heat
capacity measured by adiabatic calorimetry [CP] by {c20:.0%} at 20K,
{c50:.0%} at 50K, {c100:.1%} at 100K and {c298:.1%} at 298.15K, and their
entropy at 298.15K is {s298:.1%} below the measured one. Against the
calorimetry of another sample [CP2] the heat capacity is {j50:.0%} low at
50K and {j298:.1%} at 298.15K, the entropy at 298.15K {sj298:.1%}. The
mean squared displacements at 293K are {mbe}Aa^2 (Be) and {mn}Aa^2 (N).
"""

references = {
    'PHASE' : """\
Wriedt, H. A. and Okamoto, H., "The Be-N (beryllium-nitrogen) system",
Bulletin of Alloy Phase Diagrams 8 (1987) 136,
https://doi.org/10.1007/BF02873199""",
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
 https://doi.org/10.1016/j.scriptamat.2015.07.021""",
    'PHONONDB' : f"""\
phonondb of A. Togo, Be3N2 (mp-18337):
https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'PHONONDB2018' : f"""\
Kyoto University database of phonon calculations (phonondb), files
for Be3N2 (mp-18337) of its version of 2018-04-17. A later version is
at:
  https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'MP' : """\
Materials Project, phonons of Be3N2 (mp-18337):
https://www.materialsproject.org/materials/mp-18337""",
    'CP' : """\
Furukawa, G. T. and Reilly, M. L., "Heat capacity and thermodynamic
properties of alpha-beryllium nitride, Be3N2, from 20 to 315 K",
Journal of Research of the National Bureau of Standards A 74 (1970)
617, https://doi.org/10.6028/jres.074A.049""",
    'CP2' : """\
Justice, B. H., "Heat capacities and thermodynamic properties of
alpha-beryllium nitride from 25 to 310 K", Journal of Chemical and
Engineering Data 14 (1969) 384, https://doi.org/10.1021/je60042a033""" }

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comment lines left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if line and not line.startswith( '#' ) ) )

def furukawa():
    # T (K), Cp and S (J/(K mol Be3N2)) of Table 4 of Furukawa and Reilly
    # 1970 (smoothed values, corrected for the BeO and Be of the sample),
    # from 20K (the lowest measured temperature) up.
    r = [ x for x in rows( 'furukawa1970_table4.csv' )
          if float( x['T_K'] ) >= 20 ]
    return tuple( np.array( [ float( x[k] ) for x in r ] )
                  for k in ( 'T_K', 'Cp_J_per_K_mol', 'S_J_per_K_mol' ) )

CAL = 4.184 # J per cal, as defined by Justice 1969

def justice():
    # T (K) and Cp (J/(K mol Be3N2)) of the points of Table I of Justice
    # 1969 (corrected for the impurities of the sample), sorted by T.
    r = sorted( rows( 'justice1969_table1.csv' ),
                key = lambda x: float( x['T_K'] ) )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             CAL * np.array( [ float( x['Cp_cal_per_K_mol'] ) for x in r ] ) )

def justice_smoothed():
    # T (K), Cp and S (J/(K mol Be3N2)) of Table II of Justice 1969
    # (smoothed), from 30K (25K is extrapolated).
    r = [ x for x in rows( 'justice1969_table2.csv' )
          if x['extrapolated'] == '0' ]
    return tuple( np.array( [ float( x[k] ) for x in r ] )
                  * ( 1 if k == 'T_K' else CAL ) for k in ( 'T_K', 'Cp', 'S' ) )

def cp_at( t ):
    T, cp, _ = furukawa()
    return float( cp[ list( T ).index( t ) ] )

def s_at( t ):
    T, _, S = furukawa()
    return float( S[ list( T ).index( t ) ] )

def cv( c, T ):
    # Harmonic Cv (J/(K mol Be3N2)) of curves c at temperatures T.
    return np.array( [ 5 * sum( fractions[el] * compare.cv(
        *compare.full_curve( *v ), t ) for el, v in c.items() )
                       for t in np.atleast_1d( T ) ] )

def entropy( c, t ):
    return 5 * review.entropy( c, fractions, t )

def softening( c ):
    # Relative change of the phonon energies of curves c which matches the
    # entropy measured at 298.15K (as compare.softening, but positive where
    # the curves are too stiff).
    return -brentq( lambda f: entropy( c, 298.15 / ( 1 + f ) )
                    - s_at( 298.15 ), -0.7, 2.0 )

def site_list():
    # (element, x, y, z, uij) of the sites, uij of phonondb at 293K,
    # symmetrised and rounded.
    u = review.phonopy_results()['sites']
    return [ ( lbl[0] if lbl.startswith( 'N' ) else lbl, *p,
               review.symmetrised_uij( u[lbl]['uij'], p, cell, hall ) )
             for lbl, p in sites.items() ]

def composer( txt ):
    return review.composer( txt, cell, 206, site_list() )

def curves_file():
    # The curves of the file of NCrystal, with the upper end of their grid
    # (0.13424497132352942 eV) rounded to 6 digits (a change of 3e-7 of the
    # grid step).
    return { el : ( ( e[0], round( e[1], 6 ) ), g ) for el, ( e, g )
             in review.old_curves( matutils.subdir( 'input' ) / fn ).items() }

def curves_pdb():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', fractions )

def curves_mp():
    return review.ncmat_curves( matutils.subdir( 'output' ) / 'vdos_mp.txt',
                                fractions )

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    t = header.replace( 'DYNAMICS', dyn.strip( '\n' ) )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return wrapped( t.replace( 'REFERENCES', '\n'.join( refs ) ) )

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def numbers( c ):
    m = review.msd( review.with_curves( composer( '' ), c ), 293 )
    dev = { f'c{t}' : -( float( cv( c, t )[0] ) / cp_at( t ) - 1 )
            for t in ( 20, 50, 100 ) }
    dev['c298'] = -( float( cv( c, 298.15 )[0] ) / cp_at( 298.15 ) - 1 )
    Tj, cpj, Sj = justice_smoothed()
    i50, i298 = list( Tj ).index( 50 ), list( Tj ).index( 298.15 )
    dev['j50'] = -( float( cv( c, 50 )[0] ) / cpj[i50] - 1 )
    dev['j298'] = -( float( cv( c, 298.15 )[0] ) / cpj[i298] - 1 )
    dev['sj298'] = -( entropy( c, 298.15 ) / Sj[i298] - 1 )
    return { **dev, 's298' : -( entropy( c, 298.15 ) / s_at( 298.15 ) - 1 ),
             'soft' : softening( c ), 'mbe' : m['Be'], 'mn' : m['N'] }

def write( c, dyn, f ):
    comp = review.with_curves( composer( text( dyn.format(
        **numbers( c ) ) ) ), c )
    matutils.write_ncmat( comp, f, where = 'output' )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    write( curves_file(), dyn_file, fn )
    write( curves_pdb(), dyn_pdb, fn_pdb )
    write( curves_mp(), dyn_mp, fn_mp )

if __name__ == '__main__':
    main()
