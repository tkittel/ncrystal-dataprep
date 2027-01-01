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


# Writes TlBr_sg221_ThaliumBromide.ncmat as it is in NCrystal (the review
# found no error that a quick fix would correct). Also, in output/, the
# proposed TlBr_sg221_ThaliumBromide.ncmat, with the VDOS curves of the
# shell model "model 14" of Cowley and Okazaki 1967 (scripts/shellmodel.py)
# and the header brought up to docs/ncmat_style.md, and
# TlBr_sg221_ThaliumBromide_phonondb.ncmat and TlBr_sg221_ThaliumBromide_mp
# .ncmat, the same with the VDOS curves of phonondb mp-22875 (with the LO-TO
# splitting from its Born charges) and of the Materials Project phonons
# (pheasy, with its Born charges), alternatives.

import csv
import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons

fn = 'TlBr_sg221_ThaliumBromide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
a = 3.98
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/29e3dea4-3723-4f61-9766-'
                 'e35b685378bd' )
# Start of the VDOS grids: the curves follow E^2 below 0.5meV, and the part
# below carries about 2% of the msd.
EMIN = 0.0005

header = """
Thallium bromide (TlBr, cubic, SG-221 / Pm-3m)

Under usual conditions this phase exists from 0 to 733K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Note: CsCl structure, cesium chloride structure"
   Wyckoff, R. W. G. (1963)
   Crystallography Open Database entry 9008825
   https://www.crystallography.net/cod/9008825.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008793.html
   https://www.materialsproject.org/materials/mp-22875

{vdos}
Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_shellmodel = """\
The VDOS curves were calculated from the shell model "model 14" of [1]
(parameters as published, fitted to the phonon frequencies of TlBr
measured at 100K by inelastic neutron scattering [1]), on a mesh of {n}^3
wave vectors (Gaussian broadening of 0.1meV). Their heat capacity is
within {cv:.0f}% of the calorimetry of [2] from 10 to 100K (but up to
{lo_hi:.1f}% above it from 10 to 25K, where the measurement is good to 0.5%),
and their entropy within {ent:.0f}% from 20 to 200K. The phonon frequencies
fall by a few per cent from 100 to 295K [1]: at room temperature the
measured entropy [2] implies phonon energies {soft:.1f}% below those of the
curves and {soft_pdb:.1f}% above those of phonondb mp-22875 (PBEsol). Their
mean squared displacements at 293K, {msd_tl:.4f}Aa^2 (Tl) and {msd_br:.4f}Aa^2
(Br), are {d_tl:.0f}% and {d_br:.0f}% below the mean of the two with their
energies scaled so.

References:
 [1]: E. R. Cowley and A. Okazaki, "The lattice dynamics of thallous
      bromide", Proceedings of the Royal Society of London A 300 (1967) 45,
      https://doi.org/10.1098/rspa.1967.0156
 [2]: Y. Takahashi and E. F. Westrum, "Thallous bromide and thallous
      iodide: heat capacities and thermodynamic properties from 5 to
      350K", Journal of Chemical and Engineering Data 10 (1965) 244,
      https://doi.org/10.1021/je60026a012
"""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-22875 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa). Their mean squared
displacements at 293K are {msd_tl:.4f}Aa^2 (Tl) and {msd_br:.4f}Aa^2 (Br).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for TlBr (mp-22875):
    {url}
"""

vdos_mp = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the phonons of mp-22875 in the Materials Project [2] (pheasy, with the
LO-TO splitting from its Born charges), at its relaxed cell
(a={a_mp:.4f}Aa). Their mean squared displacements at 293K are
{msd_tl:.4f}Aa^2 (Tl) and {msd_br:.4f}Aa^2 (Br).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: https://www.materialsproject.org/materials/mp-22875
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 221 )
    comp.set_atomsites( [ ( 'Tl', 0, 0, 0 ), ( 'Br', 0.5, 0.5, 0.5 ) ] )
    return comp

def curves( key ):
    # The VDOS curves of output/vdos_<key>.txt for a data file: {element:
    # (egrid, density)}.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1, emin = EMIN )
             for el in ( 'Tl', 'Br' ) }

def with_curves( comp, key ):
    for el, cv in curves( key ).items():
        comp.set_dyninfo_vdos( el, *cv )
    return comp

def msd_293( key ):
    # msd at 293K of the elements with the curves of key.
    c = with_curves( composer( '' ), key )
    info = NC.directMultiCreate( c.create_ncmat(), 'temp=293K' ).info
    return { x.atomData.displayLabel() : x.msd for x in info.atominfos }

def table( name ):
    # Rows (dicts of text) of a csv file in input/, comments left out.
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def takahashi( tmin = 10, tmax = 100 ):
    # Takahashi and Westrum 1965, Table II, from tmin to tmax: T (K), Cp and S
    # per mol of atoms (J/K).
    rows = [ r for r in table( 'takahashi1965_table2.csv' )
             if tmin <= float( r['T_K'] ) <= tmax ]
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    return ( T, 4.184 / 2 * np.array( [ float( r['Cp_cal_per_K_mol'] )
                                        for r in rows ] ),
             4.184 / 2 * np.array( [ float( r['S_cal_per_K_mol'] )
                                     for r in rows ] ) )

def temporary( key, scale = 1.0 ):
    # A data file in output/ with the curves of key, their energies scaled.
    c = composer( '' )
    for el, ( eg, d ) in curves( key ).items():
        c.set_dyninfo_vdos( el, ( scale * eg[0], scale * eg[1] ), d )
    f = matutils.subdir( 'output' ) / f'.tmp_{key}.ncmat'
    f.write_text( c.create_ncmat() )
    return f

def cv_agreement( key, tmin = 10, tmax = 100, signed = False ):
    # Largest |Cv/Cp(measured)-1| (signed: largest Cv/Cp(measured)-1) from
    # tmin to tmax against Takahashi and Westrum 1965 (against Cp: Cp-Cv,
    # estimated in plots.py, rises to about 4% of Cp at 100K).
    T, cp, _ = takahashi( tmin, tmax )
    f = temporary( key )
    try:
        d = compare.cv_file( f, T ) / cp - 1
        return float( d.max() if signed else np.abs( d ).max() )
    finally:
        f.unlink()

def entropy_agreement( key ):
    # Largest |S/S(measured)-1| from 20 to 200K against Takahashi and
    # Westrum 1965.
    T, _, S = takahashi( 20, 200 )
    f = temporary( key )
    try:
        return float( np.abs( compare.entropy_file( f, T ) / S - 1 ).max() )
    finally:
        f.unlink()

def room_msd( key, t = 298.15 ):
    # msd at 293K of the curves of key with all energies scaled by 1 + s,
    # where s is the relative change that the entropy of Takahashi and
    # Westrum at t implies (compare.softening_file, most phonons are excited
    # there): s and {element: msd}.
    T, _, S = takahashi( t, t )
    f = temporary( key )
    try:
        s = float( compare.softening_file( f, T, S )[0] )
    finally:
        f.unlink()
    f = temporary( key, 1 + s )
    try:
        info = NC.createInfo( f'{f};temp=293K' )
        return s, { x.atomData.displayLabel() : x.msd
                    for x in info.atominfos }
    finally:
        f.unlink()

def main():
    out = matutils.subdir( 'output' )
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    ph = json.loads( ( out / 'phonons.json' ).read_text() )
    sm = json.loads( ( out / 'shellmodel.json' ).read_text() )
    room = room_msd( 'shellmodel' )
    room_pdb = room_msd( 'phonondb' )
    m0 = msd_293( 'shellmodel' )
    d = { e : 100 * ( 1 - 2 * m0[e] / ( room[1][e] + room_pdb[1][e] ) )
          for e in m0 }
    variants = (
        ( fn, 'shellmodel', vdos_shellmodel,
          { 'n' : sm['mesh'], 'cv' : 100 * cv_agreement( 'shellmodel' ),
            'lo_hi' : 100 * cv_agreement( 'shellmodel', 10, 25, True ),
            'ent' : 100 * entropy_agreement( 'shellmodel' ),
            'soft' : -100 * room[0], 'soft_pdb' : 100 * room_pdb[0],
            'd_tl' : d['Tl'], 'd_br' : d['Br'] } ),
        ( fn_phonondb, 'phonondb', vdos_phonondb,
          { 'a_pdb' : ph['cell_a'], 'url' : phonondb_url } ),
        ( fn_mp, 'mp', vdos_mp,
          { 'a_mp' : ph['materials_project']['cell_a'] } ) )
    for name, key, text, kw in variants:
        m = msd_293( key )
        comp = composer( header.format( vdos = text.format(
            msd_tl = m['Tl'], msd_br = m['Br'], **kw ) ) )
        matutils.write_ncmat( with_curves( comp, key ), name,
                              where = 'output' )

if __name__ == '__main__':
    main()
