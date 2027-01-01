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

# Writes CaCO3_sg62_Aragonite.ncmat: structure of Antao and Hassan (2009,
# COD 9013799) in its setting (Pmcn) with its representative positions,
# VDOS curves of the earlier file, and shapes of the displacements (uij)
# from the force constants of the Materials Project (scripts/phonons.py).
# Also output/ with the proposed dynamics: the VDOS curves of the same, and
# output/CaCO3_sg62_Aragonite_phonondb.ncmat with those of phonondb, a
# candidate shown on the validation page.

import json
import re
import textwrap

import NCrystal as NC
import numpy as np
import uij_compare
from phonons import cell, element, sites, spacegroup

from ncdataprep import compare, matutils, phonons

fn = 'CaCO3_sg62_Aragonite.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
# Cp and S, J/(K mol CaCO3), of Robie and Hemingway (1995), p. 267:
rh_T = [ 298.15, 300, 400, 500, 600, 700, 800, 900, 1000 ]
rh_cp = [ 82.31, 82.55, 92.67, 99.80, 105.76, 111.17, 116.28, 121.22,
          126.06 ]
rh_S = [ 87.99, 88.50, 113.75, 135.22, 153.96, 170.67, 185.85, 199.84,
         212.86 ]
S298 = rh_S[0]
# Smoothed Cp and S, cal/(K mol CaCO3) (cal = 4.184 J), of Staveley and
# Linford (1969), Table 2 (aragonite, measured from 22K, so the values at
# 10 and 20K are extrapolated and left out):
sl_T = list( range( 30, 300, 10 ) )
sl_cp = [ 0.660, 1.584, 2.843, 4.304, 5.702, 7.009, 8.215, 9.317, 10.315,
          11.215, 12.025, 12.75, 13.40, 13.99, 14.525, 15.02, 15.485, 15.92,
          16.345, 16.755, 17.16, 17.56, 17.955, 18.345, 18.72, 19.08, 19.42 ]
sl_S = [ 0.200, 0.502, 1.007, 1.654, 2.424, 3.271, 4.168, 5.091, 6.027,
         6.964, 7.894, 8.812, 9.714, 10.60, 11.465, 12.305, 13.13, 13.935,
         14.725, 15.495, 16.25, 16.985, 17.71, 18.425, 19.125, 19.81,
         20.485 ]
cal = 4.184

header = """
Aragonite (CaCO3, calcium carbonate, orthorhombic, SG-62 / Pnma)

Aragonite is the stable form of CaCO3 at high pressure. Under usual
conditions it is metastable, and turns into calcite when heated above
about 700K (the rate depends on the sample). The cell is given in the
setting Pmcn.

Structure converted from:

   "The orthorhombic structure of CaCO3, SrCO3, PbCO3 and BaCO3: Linear
    structural trends"
   Antao, S. M. and Hassan, I. [The Canadian Mineralogist 47, 2009]
   DOI: https://dx.doi.org/10.3749/canmin.47.5.1245
   Crystallography Open Database entry 9013799
   https://www.crystallography.net/cod/9013799.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

DYNAMICS
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the force constants of the Materials Project for
mp-4626 [MP], on a dense mesh of q-points (43x49x31) as the lowest branch
is unstable along a* and b*. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

SHAPES
"""

refs = """
 [4]: Robie, R. A. and Hemingway, B. S., "Thermodynamic properties of
      minerals and related substances at 298.15K and 1 bar (10^5 pascals)
      pressure and at higher temperatures", U.S. Geological Survey
      Bulletin 2131 (1995), https://doi.org/10.3133/b2131"""
ref6 = """
 [6]: Staveley, L. A. K. and Linford, R. G., "The heat capacity and
      entropy of calcite and aragonite, and their interpretation",
      Journal of Chemical Thermodynamics 1 (1969) 1,
      https://doi.org/10.1016/0021-9614(69)90031-7"""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
have too many modes below 5meV, so that the mean squared displacements at
293K are {mca}Aa^2 (Ca), {mc}Aa^2 (C) and {mo}Aa^2 (O), while the
structure reference gives 0.008Aa^2, 0.008Aa^2 and 0.012Aa^2, and the
heat capacity at 30K is {c30} above the measured one [6]. The measured
entropy [4] implies phonon energies {sd} higher than those of the curves
at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for CaCO3 (mp-4626) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569""" + refs + """
 [5]: Materials Project, phonons of mp-4626 (VASP and pheasy),
      https://www.materialsproject.org/materials/mp-4626""" + ref6 + '\n'

dyn_new = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the Materials Project for mp-4626 [5] (VASP and pheasy, at its relaxed
cell, with its Born effective charges), leaving out its imaginary modes
({nim} on a mesh of {mesh}, the lowest at {fmin:.2f}THz). The mean
squared displacements at 293K are {mca}Aa^2 (Ca), {mc}Aa^2 (C) and
{mo}Aa^2 (O), while the structure reference gives 0.008Aa^2, 0.008Aa^2
and 0.012Aa^2. The heat capacity at 30K is {c30} above the measured one
[6] (too many modes below 5meV), and the measured entropy [4] implies
phonon energies {sd} higher than those of the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021""" \
    + refs + """
 [5]: Materials Project, phonons of mp-4626,
      https://www.materialsproject.org/materials/mp-4626""" + ref6 + '\n'

dyn_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-4626 in the later version of phonondb [2], made at its
relaxed cell, leaving out its imaginary modes ({nim} on a mesh of
{mesh}, the lowest at {fmin:.2f}THz). The mean squared displacements at 293K
are {mca}Aa^2 (Ca), {mc}Aa^2 (C) and {mo}Aa^2 (O), while the structure
reference gives 0.008Aa^2, 0.008Aa^2 and 0.012Aa^2. The heat capacity at
30K is {c30} above the measured one [6] (too many modes below 5meV), and
the measured entropy [4] implies phonon energies {sd} higher than those of
the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for CaCO3 (mp-4626):
    https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937""" \
    + refs + """
 [5]: Materials Project, phonons of mp-4626 (VASP and pheasy),
      https://www.materialsproject.org/materials/mp-4626""" + ref6 + '\n'

compatible = ( 'https://www.crystallography.net/cod/4001361.html',
               'https://www.crystallography.net/cod/4001363.html',
               'https://www.crystallography.net/cod/5000085.html',
               'https://www.crystallography.net/cod/9000229.html',
               'https://www.materialsproject.org/materials/mp-4626' )

def phonopy_results( key = 'mp' ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = phonopy_results()['sites']
    return [ ( element( lbl ), *p,
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def with_calc( key ):
    def add( comp ):
        curves = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
        keys = curves.read_text().splitlines()[2].split()[3:]
        for el in ( 'Ca', 'C', 'O' ):
            comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
                curves, keys.index( el ) + 1 ) )
        return comp
    return add

def dynamics( comp ):
    # msd at 293K, the change of phonon energies implied by the entropy at
    # 298.15K, and Cv/Cp-1 at 30K, of a composer with VDOS curves.
    info = comp.load( 'temp=293K;comp=bragg' ).info
    curves = [ ( di.fraction, compare.full_curve( di.vdosOrigEgrid(),
                                                  di.vdosOrigDensity() ) )
               for di in info.dyninfos ]
    c30 = sum( w * compare.cv( *c, 30.0 ) for w, c in curves )
    E = np.unique( np.concatenate( [ c[0] for _, c in curves ] ) )
    g = sum( w * np.interp( E, *c, right = 0.0 ) for w, c in curves )
    d = compare.softening( E, g, [ 298.15 ], [ S298 / 5 ] )[0]
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos } | { 'sd' : f'{d:.1%}', 'c30' :
             f'{c30 / ( sl_cp[0] * cal / 5 ) - 1:.0%}' }

def shapes():
    # How far the shapes of the uij are from those of Bevan et al. 2002, of
    # the other refinements and of phonondb (scripts/uij_compare.py).
    meas = uij_compare.measured()
    calc = uij_compare.calculated()[0]
    b = meas['Bevan 2002']
    o = [ uij_compare.overall( m, b ) for k, m in meas.items() if m is not b ]
    d = { k : f'{uij_compare.overall( c, b ):.2f}' for k, c in calc.items() }
    return textwrap.fill(
        'The shapes differ from those measured at 293K by Bevan, D. J. M. et'
        ' al. [Acta Crystallographica B 58, 2002,'
        ' https://doi.org/10.1107/S0108768102003294] by'
        f' {d["Materials Project"]} (norm of the difference of uij/Ueq over'
        ' sqrt(3), rms over the sites), those of the other refinements at'
        f' room temperature by {min( o ):.2f} to {max( o ):.2f}, and those of'
        f' phonondb for mp-4626 by {d["phonondb"]}.', 74,
        break_on_hyphens = False, break_long_words = False )

def renumbered( t ):
    # References numbered 1, 2, ... in the order of their numbers, leaving
    # out those not in the text t.
    nums = sorted( { int( x ) for x in re.findall( r'\[(\d)\]', t ) } )
    new = { n : i for i, n in enumerate( nums, 1 ) }
    return re.sub( r'\[(\d)\]', lambda m: f'[{new[int( m[1] )]}]', t )

def text( dyn ):
    return renumbered( header.replace( 'SHAPES', shapes() ).replace(
        'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn ).replace(
            '[MP]', '[5]' ) )

def main():
    p = phonopy_results()
    for dyn, add, where in ( ( dyn_old, with_old_curves, 'results' ),
                             ( dyn_new, with_calc( 'mp' ), 'output' ) ):
        d = dynamics( add( composer( '' ) ) )
        comp = add( composer( text( dyn.format(
            mca = d['Ca'], mc = d['C'], mo = d['O'], sd = d['sd'],
            c30 = d['c30'], nim = p['n_imaginary'],
            mesh = 'x'.join( str( n ) for n in p['mesh'] ),
            fmin = p['min_frequency_THz'] ) ) ) )
        matutils.write_ncmat( comp, fn, where = where )
    add = with_calc( 'phonondb' )
    d = dynamics( add( composer( '' ) ) )
    p = phonopy_results( 'phonondb' )
    comp = add( composer( text( dyn_phonondb.format(
        mca = d['Ca'], mc = d['C'], mo = d['O'], sd = d['sd'],
        c30 = d['c30'], nim = p['n_imaginary'],
        mesh = 'x'.join( str( n ) for n in p['mesh'] ),
        fmin = p['min_frequency_THz'] ) ) ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
