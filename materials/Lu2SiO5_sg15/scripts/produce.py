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


# Writes results/Lu2SiO5_sg15.ncmat, the data file of NCrystal unchanged.
# Proposed is output/Lu2SiO5_sg15.ncmat: the structure of Gustafsson et al.
# 2001 (COD 2012009) at its CIF positions, with the shapes of the
# displacements (uij) from phonondb and VDOS curves made with phonopy from
# the same phonondb calculation (scripts/phonons.py), and a new header.

import json
import textwrap

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Lu2SiO5_sg15.ncmat'
# COD 2012009 (Gustafsson et al. 2001, neutron, 293K), setting C 1 2/c 1:
cell = { 'a' : 14.2774, 'b' : 6.6398, 'c' : 10.2465, 'alpha' : 90,
         'beta' : 122.224, 'gamma' : 90 }
# label: (position, uij of the neutron refinement), as in the CIF.
_cif = (
    ( 'Lu1', ( .53734, .75593, .46705 ),
      ( .0032, .0065, .0060, -.0006, .0024, -.0001 ) ),
    ( 'Lu2', ( .14093, .37735, -.16362 ),
      ( .0025, .0066, .0057, .0009, .0016, .0010 ) ),
    ( 'Si', ( .31792, .59171, .19311 ),
      ( .0012, .0054, .0048, -.0008, .0008, -.0004 ) ),
    ( 'O1', ( .41117, .50618, .36201 ),
      ( .0048, .0102, .0074, -.0016, -.0005, .0039 ) ),
    ( 'O2', ( .38016, .78834, .17623 ),
      ( .0060, .0065, .0108, -.0010, .0050, .0006 ) ),
    ( 'O3', ( .20230, .64896, .17684 ),
      ( .0029, .0122, .0085, .0010, .0031, .0018 ) ),
    ( 'O4', ( .29842, .42890, .06298 ),
      ( .0063, .0078, .0067, .0009, .0010, -.0024 ) ),
    ( 'O5', ( .01773, .40340, -.10250 ),
      ( .0039, .0084, .0068, -.0006, .0030, .0001 ) ) )

structure = """
Lutetium oxyorthosilicate (Lu2SiO5, LSO, monoclinic, SG-15 / C2/c)

Under usual conditions this phase exists from 0 to 2323K (the melting
point [3]).

Crystal structure of:

   "Lu2SiO5 by single-crystal X-ray and neutron diffraction"
   Gustafsson, T., Klintenberg, M., Derenzo, S. E., Weber, M. J. and
   Thomas, J. O.
   [Acta Crystallographica Section C 57, 2001]
   https://doi.org/10.1107/S0108270101005352
   Crystallography Open Database entry 2012009
   https://www.crystallography.net/cod/2012009.html

STRUCTURE

The Materials Project entry of this structure:

   https://www.materialsproject.org/materials/mp-16969
"""

refs = """
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: A. Togo, phonondb, PBEsol calculation of Lu2SiO5 (mp-16969):
    https://mdr.nims.go.jp/datasets/91bbc079-90b4-42dc-995c-f660b5808aca
 [3]: H. Cong, H. Zhang, J. Wang, W. Yu, J. Fan, X. Cheng, S. Sun, J.
      Zhang, Q. Lu, C. Jiang and R. I. Boughton, "Structural and thermal
      properties of the monoclinic Lu2SiO5 single crystal: evaluation as
      a new laser matrix", J. Appl. Cryst. 42 (2009) 284,
      https://doi.org/10.1107/S0021889809004269
 [4]: Z. Tian, L. Sun, J. Wang and J. Wang, "Theoretical prediction and
      experimental determination of the low lattice thermal conductivity
      of Lu2SiO5", J. Eur. Ceram. Soc. 35 (2015) 1923,
      https://doi.org/10.1016/j.jeurceramsoc.2015.01.001
"""

vdos = """
The VDOS curves and the shapes of the anisotropic displacements (uij)
were calculated with Phonopy [1] for 293K from the PBEsol phonon
calculation of mp-16969 in phonondb [2]. Only the shapes of the uij are
used, the magnitudes of the displacements follow from the VDOS curves.
VDOSNUMBERS
"""

absorption = """
NCrystal models absorption as 1/v, which fails for Lu above about 0.02eV:
the resonance of Lu-176 at 0.14eV raises the measured total cross section
of Lu from about 80 barn at 0.03eV to 320 to 356 barn at 0.144eV (three
measurements), where the 1/v absorption is 31 barn. COLDNUMBERS
"""

def _pcts( d, sign = True ):
    v = [ f'{100 * d[e]:{"+" if sign else ""}.0f}% ({e})'
          for e in ( 'Lu', 'Si', 'O' ) ]
    return f'{v[0]}, {v[1]} and {v[2]}'

def header( num ):
    # The header, with the numbers computed by scripts/plots.py.
    num = { 'vol_diff' : 0, 'bragg_xray' : 0, 'cold' : [ 0, 0 ],
            'msd_neutron' : dict.fromkeys( ( 'Lu', 'Si', 'O' ), 0 ),
            'xray_neutron' : dict.fromkeys( ( 'Lu', 'Si', 'O' ), 0 ),
            'debye_ratio' : 0, 'debye_vm' : 0 } | num
    fill = lambda s: textwrap.fill( s, 74 ) # noqa: E731
    st = fill(
        'refined from single crystal neutron diffraction data at 293K. The '
        'single crystal X-ray refinement of Cong et al. at 293K [3] '
        '(Crystallography Open Database entry 2300211, '
        'https://www.crystallography.net/cod/2300211.html) has a cell '
        f'{100 * num["vol_diff"]:.2f}% larger in volume, and its Bragg cross'
        f' sections are within {100 * num["bragg_xray"]:.1f}% of those of '
        'this structure on average.' )
    vn = fill(
        'Their mean squared displacements at 293K differ from the mean Ueq of'
        ' the sites of the neutron refinement by '
        f'{_pcts( num["msd_neutron"] )}. The Ueq of the X-ray refinement [3]'
        f' are {_pcts( num["xray_neutron"], False )} above those of the '
        'neutron refinement. Below about 3meV the VDOS is '
        f'{num["debye_ratio"]:.2f} times the Debye level of the Young\'s '
        'modulus measured on dense polycrystalline Lu2SiO5 by Tian et al. '
        f'[4] (mean sound velocity {num["debye_vm"]:.0f}m/s, with their '
        'Poisson ratio of 0.25 from DFT), so the lowest phonon energies are '
        'somewhat too low.' )
    cold = ( 'The measured total cross section of Lu metal is '
             f'{100 * num["cold"][0]:.0f} to {100 * num["cold"][1]:.0f}% '
             'below the 1/v absorption from 0.5 to 3meV.' )
    text = structure + vdos + absorption + refs
    text = text.replace( 'STRUCTURE', st ).replace( 'VDOSNUMBERS', vn )
    a = text.index( 'NCrystal models absorption' )
    b = text.index( 'COLDNUMBERS' ) + len( 'COLDNUMBERS' )
    return text[:a] + fill( ' '.join(
        text[a:b].replace( 'COLDNUMBERS', cold ).split() ) ) + text[b:]

def cif_sites():
    # label: (element, position, uij of the neutron refinement).
    return { lbl : ( lbl.rstrip( '12345' ), pos, list( u ) )
             for lbl, pos, u in _cif }

def phonondb_uij():
    # uij of the sites at 293K from phonondb (scripts/phonons.py), 4 digits.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return { lbl : [ float( f'{u:.4g}' ) for u in ph[lbl]['uij'] ]
             for lbl in ph }

def numbers():
    # The numbers of the header, from output/numbers.json (scripts/plots.py),
    # or placeholders on a first run.
    f = matutils.subdir( 'output' ) / 'numbers.json'
    return json.loads( f.read_text() ) if f.exists() else {}

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *header( numbers() ).strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '15:b1' )
    uij = phonondb_uij()
    comp.set_atomsites( [ ( el, *( x % 1 for x in pos ), uij[lbl] )
                          for lbl, ( el, pos, _ ) in cif_sites().items() ] )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Lu', 'Si', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
