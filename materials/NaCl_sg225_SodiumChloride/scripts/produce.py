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




# Writes NaCl_sg225_SodiumChloride.ncmat as it is in NCrystal (the review
# found no error that a quick fix would correct). Also, in output/, the data
# files of the VDOS candidates, each with the header brought up to
# docs/ncmat_style.md: NaCl_sg225_SodiumChloride_phonondb.ncmat with the VDOS
# curves of phonondb mp-22862 (with the LO-TO splitting from its Born
# charges), NaCl_sg225_SodiumChloride_raunio.ncmat with those of the shell
# model 2 of Raunio and Rolandson 1970, NaCl_sg225_SodiumChloride_mp.ncmat
# with those of the force constants of the Materials Project (mp-22862,
# pheasy, with its Born charges) and NaCl_sg225_SodiumChloride_schmunk.ncmat
# with those of the shell model II of Schmunk and Winder 1970 (300K). Each
# candidate is written under its own name, the proposed one (PROPOSED, the
# shell model II of Schmunk and Winder) as NaCl_sg225_SodiumChloride.ncmat
# instead. For the case that the VDOS curves are kept,
# NaCl_sg225_SodiumChloride_header.ncmat is the file of NCrystal with only its
# header brought up to date.

import json
import lzma

import branches
import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

fn = 'NaCl_sg225_SodiumChloride.ncmat'
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_raunio = fn.replace( '.ncmat', '_raunio.ncmat' )
fn_schmunk = fn.replace( '.ncmat', '_schmunk.ncmat' )
# The candidate proposed (key of the curves in output/vdos_<key>.txt).
PROPOSED = 'schmunk2'
elements = ( 'Na', 'Cl' )
fractions = { 'Na' : 0.5, 'Cl' : 0.5 }
janaf_table = 'Cl-053'
phonondb_uuid = '73f13b8a-e94f-433c-8457-02c6a9ddfaac'
a = 5.6401
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/73f13b8a-e94f-433c-8457-'
                 '02c6a9ddfaac' )

header = """
Sodium chloride (NaCl, halite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1073.8K.

Structure converted from:

   "Halite-sylvite thermoelasticity"
   Walker, D., Verma, P. K., Cranswick, L. M. D., Jones, R. L., Clark, S.
   M. and Buhre, S. [American Mineralogist 89, 2004]
   DOI: https://dx.doi.org/10.2138/am-2004-0124
   Crystallography Open Database entry 9003308
   https://www.crystallography.net/cod/9003308.html

That entry has a=5.6401Aa at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008678.html
   https://www.crystallography.net/cod/9006374.html
   https://www.crystallography.net/cod/7132177.html
   https://www.materialsproject.org/materials/mp-22862

{vdos}
Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-22862 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_calc:.4f}Aa). Their mean squared
displacements at 293K are {msd_na:.4f}Aa^2 (Na) and {msd_cl:.4f}Aa^2 (Cl).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for NaCl (mp-22862):
    {url}
"""

vdos_mp = """\
The VDOS curves were calculated with Phonopy[1] from the force constants of
the Materials Project entry mp-22862 [2] (DFT, calculated with pheasy, with
the LO-TO splitting from its Born charges), at its relaxed cell
(a={a_calc:.4f}Aa). Their mean squared displacements at 293K are
{msd_na:.4f}Aa^2 (Na) and {msd_cl:.4f}Aa^2 (Cl).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Materials Project, phonons of mp-22862:
    https://www.materialsproject.org/materials/mp-22862
"""

vdos_raunio = """\
The VDOS curves were calculated from the shell model 2 of Raunio and
Rolandson [1] (parameters of their Table I, with the erratum of 1972 [2]),
fitted to the phonon frequencies of NaCl measured by inelastic neutron
scattering at 80K [3], on a {mesh}x{mesh}x{mesh} mesh of the Brillouin zone,
with the E^2 law of sound waves below {emin:.1f}meV. The model gives the
frequencies measured at 80K with an rms deviation of {rms80:.1f}%. Their mean
squared displacements at 293K are {msd_na:.4f}Aa^2 (Na) and {msd_cl:.4f}Aa^2
(Cl).

References:
 [1]: "Lattice dynamics of NaCl, KCl, RbCl, and RbF",
       G. Raunio and S. Rolandson, Phys. Rev. B 2, 2098-2103 (1970),
       https://doi.org/10.1103/PhysRevB.2.2098
 [2]: Erratum, Phys. Rev. B 6, 2511 (1972),
       https://doi.org/10.1103/PhysRevB.6.2511
 [3]: "Phonon dispersion relations in NaCl", G. Raunio, L. Almqvist and
       R. Stedman, Phys. Rev. 178, 1496-1501 (1969),
       https://doi.org/10.1103/PhysRev.178.1496
"""

vdos_schmunk = """\
The VDOS curves were calculated from the shell model II of Schmunk and
Winder [1] (parameters of their Table 2), fitted to the phonon dispersion
of NaCl measured by inelastic neutron scattering at 300K, to the elastic
constants at room temperature (with reduced weight) and to the high
frequency dielectric constant, at the lattice constant at 295K of [2], on
a {mesh}x{mesh}x{mesh} mesh of the Brillouin zone, with the E^2 law of
sound waves below {emin:.1f}meV. The model gives the frequencies measured
at Gamma, X and L at 300K [1], to which it was fitted, with an rms
deviation of {rms300:.1f}%. Their mean squared displacements at 293K are
{msd_na:.4f}Aa^2 (Na) and {msd_cl:.4f}Aa^2 (Cl).

References:
 [1]: "Lattice dynamics of sodium chloride at room temperature",
       R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31, 131-141
       (1970), https://doi.org/10.1016/0022-3697(70)90294-5
 [2]: "The elastic constants of NaCl at 77.3 K and 4.2 K", R. Q. Fugate and
       D. E. Schuele, J. Phys. Chem. Solids 27, 493-498 (1966),
       https://doi.org/10.1016/0022-3697(66)90191-0
"""

vdos_oclimax = """\
The VDOS curves were calculated by K. Ramic (ESS) with OCLIMAX [1] from
the Phonopy [2] input files of the phonondb calculation of mp-22862 of
2018 [3], without Born charges (so without the LO-TO splitting), on grids
from {cl0:.2f} to {cl1:.2f}meV (Cl) and {na0:.2f} to {na1:.2f}meV (Na), with
the E^2 law of sound waves below. Their mean squared displacements at 293K
are {msd_na:.4f}Aa^2 (Na) and {msd_cl:.4f}Aa^2 (Cl).

References:
 [1]: "Calculation of the thermal neutron scattering cross-section of
       solids using OCLIMAX", Y. Q. Cheng and A. J. Ramirez-Cuesta,
       J. Chem. Theory Comput., 16, 5212-5217 (2020),
       https://doi.org/10.1021/acs.jctc.0c00569
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: Kyoto University database of phonon calculations (phonondb), the
      same force constants as its later entry for NaCl (mp-22862):
    {url}
"""

def header_only( src ):
    # output/NaCl_sg225_SodiumChloride_header.ncmat: the data file of
    # NCrystal (src) with only its header brought up to date.
    info = NC.createInfo( str( src ) )
    eg = { d.atomData.displayLabel() : d.vdosOrigEgrid()
           for d in info.dyninfos }
    msd = msd_293_text( src.read_text() )
    text = header.format( vdos = vdos_oclimax.format(
        cl0 = 1e3 * eg['Cl'][0], cl1 = 1e3 * eg['Cl'][1],
        na0 = 1e3 * eg['Na'][0], na1 = 1e3 * eg['Na'][1],
        msd_na = msd['Na'], msd_cl = msd['Cl'], url = phonondb_url ) )
    matutils.write_ncmat_text( matutils.with_header( src, text ),
                               fn.replace( '.ncmat', '_header.ncmat' ),
                               where = 'output' )

def shell():
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )['models']

def rms80( freqs ):
    # rms relative deviation of frequencies at branches.measured_points
    # from the measured ones at 80K.
    pts = branches.measured_points()
    d = np.array( [ f / p['f'] - 1 for f, p in zip( freqs, pts, strict = True )
                    if p['temperature'] == 80.0 ] )
    return float( 100 * np.sqrt( np.mean( d**2 ) ) )

# Modes of Table 1 of Schmunk and Winder: (point, mode) -> direction of
# the bands and the index along it (Gamma: the limit of the LO splitting,
# from the entry gamma, or the branch at xi=0 without it).
SCHMUNK_AT = { 'X' : ( 'Gamma-X', -1 ), 'L' : ( 'Gamma-L', -1 ) }

def schmunk_points( res ):
    # Frequencies (THz) of a result (shellmodel.json or phonons.json entry)
    # at the measured modes of Table 1 of Schmunk and Winder 1970, and the
    # measured ones at 300K: list of (point, mode, calc, measured, error).
    out = []
    for r in branches.rows( 'schmunk1970_table1.csv' ):
        if not r['nu_300K']:
            continue
        if r['point'] == 'Gamma' and r['mode'] in res['gamma']:
            f = res['gamma'][r['mode']]
        elif r['point'] == 'Gamma':
            # without Born charges: the branch at xi=0
            b = res['bands']['Gamma-X']
            f = max( br[0] for n, br in zip( b['names'], b['branches'],
                                             strict = True )
                     if n == r['mode'] )
        else:
            # At the zone boundary the acoustic mode of a polarisation is
            # the lower one (the branches can exchange on the way there).
            d, i = SCHMUNK_AT[r['point']]
            b = res['bands'][d]
            fs = sorted( br[i] for n, br in zip( b['names'], b['branches'],
                                                 strict = True )
                         if n[0] == r['mode'][0] )
            f = fs[0] if r['mode'][1] == 'A' else fs[-1]
        out.append( ( r['point'], r['mode'], float( f ),
                      float( r['nu_300K'] ), float( r['err_300K'] ) ) )
    return out

def rms_schmunk( res ):
    # rms relative deviation (%) from Table 1 of Schmunk and Winder.
    d = np.array( [ c / m - 1 for _, _, c, m, _ in schmunk_points( res ) ] )
    return float( 100 * np.sqrt( np.mean( d**2 ) ) )

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-22862_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def cell_mp():
    # Lattice parameter (Aa) of the cubic cell of the Materials Project
    # force constants.
    with lzma.open( matutils.subdir( 'input' )
                    / 'mp-22862_force_constants.json.xz' ) as f:
        d = json.load( f )
    return float( ( 4 * abs( np.linalg.det( d['lattice'] ) ) )**( 1 / 3 ) )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Na', 0, 0, 0 ), ( 'Cl', 0.5, 0.5, 0.5 ) ] )
    return comp

def curves( key ):
    # The VDOS curves of output/vdos_<key>.txt for the data file: {element:
    # (egrid, density)}.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
             for el in ( 'Na', 'Cl' ) }

def msd_293( c ):
    # msd at 293K of the elements of a composer.
    return msd_293_text( c.create_ncmat() )

def msd_293_text( text ):
    # msd at 293K of the elements of the text of a data file.
    info = NC.directMultiCreate( text, 'temp=293K' ).info
    return { x.atomData.displayLabel() : x.msd for x in info.atominfos }

def variant( key, vdos, filename, **kw ):
    # Writes output/<filename> with the curves of output/vdos_<key>.txt and
    # the paragraph vdos on them (emin: start of the curves, meV).
    cv = curves( key )
    kw = dict( kw, emin = 1e3 * min( x[0][0] for x in cv.values() ) )
    c = composer( '' )
    for el, x in cv.items():
        c.set_dyninfo_vdos( el, *x )
    msd = msd_293( c )
    comp = composer( header.format( vdos = vdos.format(
        msd_na = msd['Na'], msd_cl = msd['Cl'], **kw ) ) )
    for el, x in cv.items():
        comp.set_dyninfo_vdos( el, *x )
    matutils.write_ncmat( comp, filename, where = 'output' )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    header_only( src )
    args = {
        'phonondb' : ( vdos_phonondb, fn_pdb, { 'a_calc' : cell_phonondb(),
                                                'url' : phonondb_url } ),
        'mp' : ( vdos_mp, fn_mp, { 'a_calc' : cell_mp() } ),
        'raunio2' : ( vdos_raunio, fn_raunio, {
            'mesh' : shell()['2']['mesh'], 'rms80' : rms80(
                shell()['2']['points'] ) } ),
        'schmunk2' : ( vdos_schmunk, fn_schmunk, {
            'mesh' : shell()['schmunk2']['mesh'],
            'rms300' : rms_schmunk( shell()['schmunk2'] ) } ) }
    for key, ( text, f, kw ) in args.items():
        variant( key, text, fn if key == PROPOSED else f, **kw )

if __name__ == '__main__':
    main()
