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


# Writes NaBr_sg225_SodiumBromide.ncmat to results/ as it is in NCrystal
# 4.4.6 (no error needing a quick fix was found), and to output/ the
# proposals for the maintainer: the proposed data file
# NaBr_sg225_SodiumBromide.ncmat with the VDOS curves of the shell model II
# of Reid et al. 1970 (scripts/shellmodel.py), for which the validation
# page is written, and a copy of it as NaBr_sg225_SodiumBromide_reid.ncmat
# (the candidate in the README); data files with the VDOS curves of the
# other candidates, phonondb mp-22916 and the force constants of the
# Materials Project (scripts/phonons.py); and, as
# NaBr_sg225_SodiumBromide_header.ncmat, the file of NCrystal 4.4.6 with
# only its header brought up to date (data lines kept as they are), for
# the case that its VDOS is kept.

import csv
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'NaBr_sg225_SodiumBromide.ncmat'
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_reid = fn.replace( '.ncmat', '_reid.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_header = fn.replace( '.ncmat', '_header.ncmat' )
fractions = { 'Na' : 0.5, 'Br' : 0.5 }
elements = ( 'Na', 'Br' )
cell = { 'a' : 5.97324, 'b' : 5.97324, 'c' : 5.97324, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = [ ( 'Na', 0, 0, 0 ), ( 'Br', 0.5, 0.5, 0.5 ) ]
janaf_table = 'Br-027'
phonondb_uuid = '40b6c9b7-07a5-4426-9133-2ae72cd3f9bb'
emin = 0.002 # eV, below which the new curves are E^2

header = """
Sodium bromide (NaBr, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1020K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    rocksalt structure"
   Wyckoff, R. W. G. [Crystal Structures 1, 1963]
   Crystallography Open Database entry 9008677
   https://www.crystallography.net/cod/9008677.html

WRAP That entry has a=5.97324Aa (room temperature), in agreement with
Deshpande (1961, a=5.9738Aa at 31.5C).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9007464.html
   https://www.materialsproject.org/materials/mp-22916

DYNAMICS

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).

References:
REFERENCES"""

measured = """\
WRAP The heat capacity measured from 2.7 to 19.4K [BCW] gives a Debye
temperature of 224.6K at 0K, where the curves give {theta0:.0f}K: their heat
capacity is {b4:+.0%} from the measured one at 4K and {b18:+.0%} at 18K.
Their entropy is
{s100:+.1%} from that of NIST-JANAF [JANAF] at 100K and {s298:+.1%} at
298.15K. Their mean squared displacements at 297K are {mna} (Na) and
{mbr}Aa^2 (Br), where X-ray diffraction on a single crystal [CHEN] gives
0.0228 and 0.0215Aa^2 (24 reflections, no extinction correction) and on a
powder at 295K [GSS] 0.0196 and 0.0144Aa^2 (corrected for thermal diffuse
scattering), so the measured displacements do not decide between VDOS
curves.
"""

dyn_old = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files
from [PHONONDB2018] and OCLIMAX [OCLIMAX] software by Kemal Ramic from ESS
Spallation Physics group. They start at 4.25meV, below which NCrystal
extends them as E^2.

""" + measured

dyn_pdb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-22916 in phonondb [PHONONDB] (with the
non-analytic term), at its relaxed cell (a=5.9245Aa, 0.8% below the
measured one).

""" + measured

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-22916 in the Materials Project [MP] (pheasy, with the
non-analytic term from its Born charges), at its relaxed cell (a=5.9303Aa).

""" + measured

dyn_reid = """\
WRAP The VDOS curves were calculated for NCrystal on a 100x100x100 mesh from
the rigid-shell model II of Reid et al. [RSB] (their Table II), fitted to the
phonon frequencies they measured by inelastic neutron scattering at 295K,
which it gives with an rms deviation of {rms:.1f}%. The curves thus
describe the phonons at room temperature. Below {emin:g}meV they follow the
E^2 law of sound waves.

""" + measured

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
 https://doi.org/10.1016/j.scriptamat.2015.07.021""",
    'PHONONDB2018' : f"""\
Kyoto University database of phonon calculations (phonondb), files
for NaBr (mp-22916) of its version of 2018-04-17. A later version is
at:
https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'PHONONDB' : f"""\
phonondb of A. Togo, NaBr (mp-22916):
https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'MP' : """\
Materials Project, mp-22916 (force constants of the phonon calculation),
https://www.materialsproject.org/materials/mp-22916""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'RSB' : """\
Reid, J. S., Smith, T. and Buyers, W. J. L., "Phonon frequencies in
NaBr", Phys. Rev. B 1 (1970) 1833,
https://doi.org/10.1103/PhysRevB.1.1833""",
    'BCW' : """\
Birch, J. A., Collins, J. G. and White, G. K., "Heat capacities and
Gruneisen parameters for NaF and NaBr below 25K", Aust. J. Phys. 32
(1979) 463, https://doi.org/10.1071/PH790463""",
    'CHEN' : """\
Chen, Y.-C., personal communication to the Crystallography Open
Database (2025), 297K,
https://www.crystallography.net/cod/3500146.html""",
    'GSS' : """\
Geeta Krishna, P., Subhadra, K. G. and Sirdeshmukh, D. B., "X-ray
determination of Debye-Waller factors of NaBr and NaI", Acta Cryst. A54
(1998) 253, https://doi.org/10.1107/S0108767397017388""",
    'JANAF' : """\
NIST-JANAF Thermochemical Tables, table Br-027 (sodium bromide),
https://doi.org/10.18434/T42S31""" }

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation, paragraphs marked WRAP refilled.
    t = header.replace( 'DYNAMICS', dyn.rstrip( '\n' ) )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    t = t.replace( 'REFERENCES', '\n'.join( refs ) )
    return '\n\n'.join( textwrap.fill( ' '.join( par[5:].split() ), 76 )
                        if par.startswith( 'WRAP ' ) else par
                        for par in t.split( '\n\n' ) )

def composer( txt ):
    return review.composer( txt, cell, 225, sites )

def curves( key ):
    # VDOS curves of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions, emin = emin )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

# Rows of Table 1(b) of Birch et al. 1979 left out (T in K): 2.6% and 3.1%
# below a smooth fit of their neighbours (their stated scatter is below
# 1.5%), with Cp falling from 16.129 to 16.138 K and from 19.260 to
# 19.390 K.
birch_left_out = ( 16.138, 19.390 )

def birch( left_out = False ):
    # T (K) and Cp (J/(K mol NaBr)) of Table 1(b) of Birch et al. 1979,
    # without the rows of birch_left_out (or only those).
    r = rows( 'birch1979_table1b.csv' )
    T = np.array( [ float( x['T_K'] ) for x in r ] )
    cp = 1e-3 * np.array( [ float( x['Cp_mJ_per_K_mol'] ) for x in r ] )
    k = np.isin( T, birch_left_out ) == left_out
    return T[k], cp[k]

def cv_curves( c, T ):
    # Harmonic Cv per mol of NaBr of curves c at temperatures T.
    return np.array( [ 2 * sum( fractions[el] * compare.cv(
        *compare.full_curve( *v ), t ) for el, v in c.items() ) for t in T ] )

def birch_ratio( c, t ):
    # Cv of curves c over the measured Cp nearest to t - 1.
    T, cp = birch()
    i = np.argmin( np.abs( T - t ) )
    return cv_curves( c, [ T[i] ] )[0] / cp[i] - 1

def debye_temperature( c, t = 1.0 ):
    # Apparent Debye temperature (K) of curves c at t (low temperature
    # limit).
    cv = cv_curves( c, [ t ] )[0] / 2
    return t * ( 12 * np.pi**4 / 5 * 8.314462618 / cv )**( 1 / 3 )

def janaf_entropy_ratio( c, t ):
    T, _, S = compare.janaf( janaf_table )
    ref = S[np.argmin( np.abs( T - t ) )]
    return 2 * review.entropy( c, fractions, t ) / ref - 1

def numbers( c ):
    m = review.msd( review.with_curves( composer( '' ), c ), 297 )
    return { 'theta0' : debye_temperature( c ), 'b4' : birch_ratio( c, 4 ),
             'b18' : birch_ratio( c, 18 ),
             's100' : janaf_entropy_ratio( c, 100 ),
             's298' : janaf_entropy_ratio( c, 298.15 ), 'mna' : m['Na'],
             'mbr' : m['Br'] }

def table1_rms():
    import shellmodel
    return shellmodel.table1_rms()

def main():
    inp = matutils.subdir( 'input' )
    res = matutils.write_ncmat_text( ( inp / fn ).read_text(), fn,
                                     'results' )
    old = review.old_curves( res )
    matutils.write_ncmat_text( matutils.with_header(
        res, text( dyn_old.format( **numbers( old ) ) ) ), fn_header,
                              'output' )
    for c, dyn, kw, f in (
            ( curves( 'phonondb' ), dyn_pdb, {}, fn_pdb ),
            ( curves( 'mp' ), dyn_mp, {}, fn_mp ),
            ( curves( 'reidII' ), dyn_reid,
              { 'emin' : 1e3 * emin, 'rms' : 100 * table1_rms() }, fn_reid ) ):
        txt = text( dyn.format( **numbers( c ), **kw ) )
        for g in ( ( fn, f ) if f == fn_reid else ( f, ) ):
            matutils.write_ncmat( review.with_curves( composer( txt ), c ),
                                  g, where = 'output' )

if __name__ == '__main__':
    main()
