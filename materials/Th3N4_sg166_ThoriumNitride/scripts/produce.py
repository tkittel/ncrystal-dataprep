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



# Writes Th3N4_sg166_ThoriumNitride.ncmat to results/: the data file of
# NCrystal as it is (no error of cell, density or positions that a quick fix
# would correct). In output/: the data file proposed instead (the same name:
# same structure, VDOS curves and shapes of the displacements (uij) at 293K
# of the phonondb calculation with Born charges, header following
# docs/ncmat_style.md), Th3N4_sg166_ThoriumNitride_mp.ncmat (the same with
# the curves and uij of the Materials Project force constants, an
# alternative shown on the validation page) and
# Th3N4_sg166_ThoriumNitride_oclimax.ncmat (the data lines of NCrystal 4.4.6
# with the header updated, the proposal if its VDOS curves are kept).

import json

import NCrystal as NC

from ncdataprep import compare, matutils, phonons

fn = 'Th3N4_sg166_ThoriumNitride.ncmat'
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_oclimax = fn.replace( '.ncmat', '_oclimax.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/dadeedff-7e62-47ef-b592-'
                 '8fb73e4ab494' )
a, c = 3.875, 27.39
sites = { 'Th1' : ( 0, 0, 0 ), 'Th2' : ( 0, 0, 0.2221 ),
          'N1' : ( 0, 0, 0.132 ), 'N2' : ( 0, 0, 0.3766 ) }
elements = ( 'Th', 'N' )
fractions = { 'Th' : 3 / 7, 'N' : 4 / 7 }

def measured():
    # Values taken from publications (input/values.json, see fetch.py).
    return json.loads( ( matutils.subdir( 'input' ) / 'values.json' )
                       .read_text() )

top = """
Thorium nitride (Th3N4, trigonal, SG-166 / R-3m)

Under usual conditions this phase exists from 0 to about 2230K, where it
loses nitrogen and forms ThN (at 1960C under 1 atm of nitrogen [3,4],
at lower temperatures under less nitrogen).

Structure converted from:

   "The crystal structure of Th3N4"
   Bowman, A. L. and Arnold, G. P. [Acta Cryst. B 27, 243-244 (1971)]
   DOI: https://dx.doi.org/10.1107/S0567740871001973
   Crystallography Open Database entry 2107066
   https://www.crystallography.net/cod/2107066.html

Neutron powder diffraction, temperature not stated (room temperature).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2310341.html
   https://www.materialsproject.org/materials/mp-467
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-467 (with Born charges, so with the LO-TO splitting)
in phonondb [2], made at its relaxed cell (a={a:.4f}, c={c:.3f}Aa).
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants
of the phonons of mp-467 in the Materials Project [2] (pheasy, used
without Born charges), made at its relaxed cell (a={a:.4f}, c={c:.3f}Aa).
They then give imaginary frequencies (down to {fmin:.2f}THz), which are
left out.
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [5] from the phonopy [1] files of phonondb [2], without the
Born charges of the calculation: then some acoustic modes near Gamma are
unstable (imaginary), and the curves have too many low energy modes. They
start at 3.5meV (Th) and 5.5meV (N), and NCrystal extends them below as
E^2.
"""

refs = """
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: {ref2}
 [3]: Benz, R., Hoffman, C. G. and Rupert, G. N., "Some phase equilibria
       in the thorium-nitrogen system", J. Am. Chem. Soc. 89, 191-197
       (1967), https://doi.org/10.1021/ja00978a001
 [4]: Tagawa, H., "Thermodynamic properties of the actinide nitrides",
       J. At. Energy Soc. Japan 12, 658-665 (1970),
       https://doi.org/10.3327/jaesj.12.658
{ref6}"""

ref2_phonondb = f"""\
Kyoto University database of phonon calculations (phonondb), files
       for Th3N4 (mp-467):
       {phonondb_url}"""

ref2_mp = """\
Materials Project, phonons of mp-467:
       https://www.materialsproject.org/materials/mp-467"""

ref2_2018 = f"""\
Kyoto University database of phonon calculations (phonondb), files
       for Th3N4 (mp-467) of its version of 2018-04-17. A later version
       is at:
       {phonondb_url}"""

ref6 = """ [5]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the
       Thermal Neutron Scattering Cross-Section of Solids Using OCLIMAX",
       J. Chem. Theory Comput. 16, 5212-5217 (2020),
       https://doi.org/10.1021/acs.jctc.0c00569
"""

uij_note = """
The shapes of the anisotropic displacements (uij) of the sites were
calculated with Phonopy for 293K from the same phonon calculation. Only the
shapes are used, the magnitudes of the displacements follow from the VDOS
curves. The largest and smallest displacements differ by {th1:.0f}% (Th at
0,0,0), {th2:.0f}% (Th at 0,0,0.2221), {n1:.0f}% (N at 0,0,0.132) and
{n2:.0f}% (N at 0,0,0.3766).
"""

noaniso_note = """
No uij: the measured structure has none.
"""

def results( which ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[which]

def uij( u ):
    # uij of a site at (0,0,z), site symmetry -3m or 3m: U22 = U11,
    # U12 = U11/2, U13 = U23 = 0, kept exact after rounding.
    u11, u33 = float( f'{u[0]:.4g}' ), float( f'{u[2]:.4g}' )
    return [ u11, u11, u33, u11 / 2, 0.0, 0.0 ]

def with_uij( ph ):
    # Sites with the uij of phonopy, for all sites of an element where one of
    # them has an anisotropy of at least matutils.ANISO_THRESHOLD (NCrystal
    # takes uij for all sites of an element or for none).
    aniso = { el : max( ph['sites'][lbl]['anisotropy'] for lbl in sites
                        if lbl[:-1] == el ) for el in elements }
    return [ ( lbl[:-1], *p, uij( ph['sites'][lbl]['uij'] ) )
             if aniso[lbl[:-1]] >= matutils.ANISO_THRESHOLD
             else ( lbl[:-1], *p ) for lbl, p in sites.items() ]

def curves( which ):
    f = matutils.subdir( 'output' ) / f'vdos_{which}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    out = {}
    for el in elements:
        egrid, g = phonons.ncmat_vdos( f, keys.index( el ) + 1 )
        # Values below 1e-6 of the maximum (tails of the smearing) as 0:
        out[el] = ( egrid, [ x if x > 1e-6 else 0.0 for x in g ] )
    return out

def old_curves():
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    return { di.atomData.displayLabel() : ( tuple( di.vdosOrigEgrid() ),
                                            list( di.vdosOrigDensity() ) )
             for di in info.dyninfos }

def entropy( cv, t = 298.15 ):
    # Harmonic entropy (J/(K mol Th3N4)) of VDOS curves.
    return 7 * sum( fractions[el] * compare.entropy(
        *compare.full_curve( *cv[el] ), t ) for el in elements )

def header( which ):
    if which == 'oclimax':
        body = vdos_oclimax
        return ( top + body + refs.format( ref2 = ref2_2018, ref6 = ref6 )
                 + noaniso_note )
    ph = results( which )
    cell = ph['cell']
    kw = { 'a' : ( cell[0][0]**2 + cell[0][1]**2 )**0.5, 'c' : cell[2][2],
           'fmin' : ph['min_frequency_THz'] }
    body = ( vdos_phonondb if which == 'phonondb' else vdos_mp ).format( **kw )
    note = uij_note.format( **{ lbl.lower() : 100 * s['anisotropy']
                                for lbl, s in ph['sites'].items() } )
    return ( top + body + refs.format(
        ref2 = ref2_phonondb if which == 'phonondb' else ref2_mp, ref6 = '' )
             + note )

def composer( which ):
    cv = curves( which )
    text = header( which )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    ph = results( which )
    comp.set_atomsites( with_uij( ph ) )
    for el in elements:
        comp.set_dyninfo_vdos( el, *cv[el] )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat( composer( 'phonondb' ), fn, where = 'output' )
    matutils.write_ncmat( composer( 'mp' ), fn_mp, where = 'output' )
    matutils.write_ncmat_text( matutils.with_header(
        src, header( 'oclimax' ) ), fn_oclimax,
                               where = 'output' )
    for lbl, cv in ( ( 'NCrystal 4.4.6', old_curves() ),
                     ( 'phonondb', curves( 'phonondb' ) ),
                     ( 'Materials Project', curves( 'mp' ) ) ):
        print( f'{lbl}: S(298.15K) {entropy( cv ):.2f} J/(K mol Th3N4)' )

if __name__ == '__main__':
    main()
