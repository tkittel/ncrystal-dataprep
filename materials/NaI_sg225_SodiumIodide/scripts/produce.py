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



# Writes NaI_sg225_SodiumIodide.ncmat to results/ as it is in NCrystal (the
# review found no error that a quick fix would correct). Also, in output/,
# the candidates shown on the validation page, with the header brought up
# to docs/ncmat_style.md: NaI_sg225_SodiumIodide_phonondb.ncmat with the
# VDOS curves of phonondb mp-23268 (with the LO-TO splitting from its Born
# charges), and NaI_sg225_SodiumIodide_scaled.ncmat with the same curves,
# their energies below 4meV scaled up to fit the measured heat capacity
# below 20K (scripts/phonons.py), NaI_sg225_SodiumIodide_cowley.ncmat with
# the VDOS curves of the shell model VI of Cowley et al. 1963
# (scripts/shellmodel.py), and the proposed data file
# NaI_sg225_SodiumIodide.ncmat (the scaled curves, see README.md).

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'NaI_sg225_SodiumIodide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_scaled = fn.replace( '.ncmat', '_scaled.ncmat' )
fn_cowley = fn.replace( '.ncmat', '_cowley.ncmat' )
a = 6.4728
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/b7d4b9cc-2889-44ae-9d62-'
                 'bb87943802b4' )
# Grid start of the VDOS curves (eV): from 1 to 1.5meV the curves of
# phonondb follow E^2 (below, the smearing of the mesh distorts them).
emin = 0.001

header = """
Sodium iodide (NaI, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 933K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    rocksalt structure"
   Wyckoff R W G [Crystal Structures 1, 1963]
   Crystallography Open Database entry 9008681
   https://www.crystallography.net/cod/9008681.html

That entry has a=6.4728Aa, the value of NBS Circular 539, vol. IV (1955)
at 26C (H. E. Swanson, R. K. Fuyat and G. M. Ugrinic,
https://doi.org/10.6028/NBS.CIRC.539v4).

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-23268

{vdos}
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for NaI (mp-23268):
    {url}
{refs}
Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23268 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa).
"""

vdos_scaled = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23268 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa). That calculation has
an elastic constant C44 {c44:.0f}% below the one measured at 4.2K [3] and
a heat capacity {cv_low:.0f}% above the one measured at 10K [4], so the
energies of the curves below {e1:.0f}meV were scaled up by {ps:.1f}%,
tapering to no change at {e2:.0f}meV, to fit the heat capacity measured
from 3 to 30K [4]: an empirical correction, not a model of the phonon
dispersion.
"""

vdos_cowley = """\
The VDOS curves were calculated from the shell model VI of Cowley et al.
[3] (parameters of their Table III), fitted to the phonon dispersion of NaI
measured by inelastic neutron scattering at 100K [4] and to the elastic and
high frequency dielectric constants, at the cell of their Table IV
(a={a_model:.4f}Aa), on a {mesh}x{mesh}x{mesh} mesh of the Brillouin zone,
with the E^2 law of sound waves below {emin:.1f}meV.
"""

refs_cowley = """\
 [3]: R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,
      "Lattice dynamics of alkali halide crystals. III. Theoretical", Phys.
      Rev. 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
 [4]: A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran,
      "Lattice dynamics of alkali halide crystals. II. Experimental studies
      of KBr and NaI", Phys. Rev. 131 (1963) 1025,
      https://doi.org/10.1103/PhysRev.131.1025
"""

refs_scaled = """\
 [3]: R. N. Claytor and B. J. Marshall, "Specific heat and elastic
      constants of sodium iodide at low temperatures", Phys. Rev. 120
      (1960) 332, https://doi.org/10.1103/PhysRev.120.332
 [4]: W. T. Berg and J. A. Morrison, "The thermal properties of alkali
      halide crystals. I.", Proc. R. Soc. A 242 (1957) 467,
      https://doi.org/10.1098/rspa.1957.0189
"""

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-23268_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def scaling():
    # The scaling of the low energies fitted in scripts/phonons.py.
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['scaled']

def curves( key = 'phonondb' ):
    # VDOS curves of output/vdos_<key>.txt (element -> (egrid, density)),
    # from emin.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1, emin = emin )
             for el in ( 'Na', 'I' ) }

def scaled_curves():
    s = scaling()
    return { el : phonons.warped( c, lambda E: phonons.warp(
        E, s['s'], s['e1'], s['e2'] ) ) for el, c in curves().items() }

def composer( vdos, refs, cv ):
    comp = NC.NCMATComposer()
    text = header.format( vdos = vdos, url = phonondb_url, refs = refs )
    if 'Cowley' in vdos:
        # The phonondb references are not cited by the shell model.
        text = text.replace( text[text.index( ' [1]:' ):text.index(
            ' [3]:' )], '' ).replace( ' [3]:', ' [1]:' ).replace(
                ' [4]:', ' [2]:' ).replace( 'Cowley et al.\n[3]', 'Cowley'
                                            ' et al.\n[1]' ).replace(
                    'at 100K [4]', 'at 100K [2]' )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Na', 0, 0, 0 ), ( 'I', 0.5, 0.5, 0.5 ) ] )
    for el, c in cv.items():
        comp.set_dyninfo_vdos( el, *c )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    a_pdb = cell_phonondb()
    matutils.write_ncmat( composer( vdos_phonondb.format( a_pdb = a_pdb ), '',
                                    curves() ), fn_phonondb, where = 'output' )
    s = scaling()
    el = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elastic']
    comp = composer( vdos_scaled.format(
        a_pdb = a_pdb, c44 = 100 * ( 1 - el['C44'] / s['c44_measured'] ),
        cv_low = 100 * s['cv10_excess'], e1 = 1e3 * s['e1'],
        e2 = 1e3 * s['e2'], ps = 100 * ( s['s'] - 1 ) ), refs_scaled,
                     scaled_curves() )
    for f in ( fn, fn_scaled ):
        matutils.write_ncmat( comp, f, where = 'output' )
    sm = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                     .read_text() )['models']['VI']
    matutils.write_ncmat( composer( vdos_cowley.format(
        a_model = sm['parameters']['a'], mesh = sm['mesh'],
        emin = 1e3 * emin ), refs_cowley, curves( 'cowleyVI' ) ), fn_cowley,
                          where = 'output' )

if __name__ == '__main__':
    main()
