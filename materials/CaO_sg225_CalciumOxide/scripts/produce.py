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

# Writes CaO_sg225_CalciumOxide.ncmat to results/: the data file of NCrystal
# as it is (no error in cell, density or positions, so no quick fix). Also,
# in output/, data files with the same structure and a header following
# docs/ncmat_style.md, with the VDOS curves of the candidates: the shell
# model II of Saunderson and Peckham 1971 (scripts/shellmodel.py), proposed,
# as CaO_sg225_CalciumOxide.ncmat (the data file of the validation page),
# their shell model I, phonondb mp-2605 with the non-analytic term and the
# Materials Project mp-2605 (scripts/phonons.py).

import csv
import json
import textwrap

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons

fn = 'CaO_sg225_CalciumOxide.ncmat'
fn_shell1 = fn.replace( '.ncmat', '_shellmodel1.ncmat' )
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
a = 4.81072
elements = ( 'Ca', 'O' )
fractions = { 'Ca' : 0.5, 'O' : 0.5 }
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/36b17b1b-02dc-41de-b6d0-'
                 '436ed08644b9' )
# Lowest energy (eV) of the curves of the shell models in the data files:
# below, NCrystal extends them as E^2, as sound waves do (VDOS/E^2 of the
# curves on the 100^3 meshes is constant within 2% from 2 to 4.5meV).
emin_shell = 0.002

header = """
Calcium oxide (CaO, lime, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 3200K.

Structure converted from:

   "Structural and electrical properties of calcium and strontium hydrides"
   Verbraeken, M. C., Suard, E. and Irvine, J. T. S.
   [Journal of Materials Chemistry 19, 2766-2770, 2009]
   DOI: https://dx.doi.org/10.1039/b820173k
   Crystallography Open Database entry 7200686
   https://www.crystallography.net/cod/7200686.html

WRAP CaO was refined there as a secondary phase of a CaD2 sample (neutron
powder diffraction at 298K). Its lattice parameter agrees within 0.01% with
that of the NBS powder pattern at 27C (a=4.8105Aa, H. E. Swanson and E.
Tatge, NBS Circular 539, vol. I, 1953).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008605.html
   https://www.crystallography.net/cod/1000044.html
   https://www.crystallography.net/cod/1011094.html
   https://www.crystallography.net/cod/1011095.html
   https://www.crystallography.net/cod/1011327.html
   https://www.crystallography.net/cod/9006694.html
   https://www.crystallography.net/cod/9006712.html
   https://www.crystallography.net/cod/9006731.html
   https://www.materialsproject.org/materials/mp-2605

DYNAMICS

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).

References:
REFERENCES"""

measured = """\
WRAP X-ray diffraction on a single crystal at 293K, corrected for thermal
diffuse scattering, gives mean squared displacements of {vca:.4f} (Ca) and
{vo:.4f}Aa^2 (O) [VV]."""

dyn_shell2 = """\
WRAP The VDOS curves were calculated for NCrystal on a 100x100x100 mesh from
the shell model II of Saunderson and Peckham [SP] (Table 3: both ions
polarisable, short-range forces between nearest neighbours and between O
second neighbours), fitted to the phonons they measured by inelastic
neutron scattering at 293K and to the elastic and dielectric constants. It
gives their measured frequencies with an rms deviation of {rms:.2f}THz.
Below {emin:g}meV the curves follow the E^2 law of sound waves. Their
harmonic heat capacity differs from the measured one [GM] by {c60:+.1%} at
60K, {c100:+.1%} at 100K, {cmax:+.1%} at {tmax:.0f}K and {c200:+.1%} at
200K. It lies above the measured one by more than its uncertainty (0.8%)
from {tlo:.0f} to {thi:.0f}K, which a harmonic heat capacity can not, so
the curves do not agree with the measurements within their uncertainties.
Their entropy differs from that of NIST-JANAF [JANAF] by {s298:+.1%} at
298.15K. The curves describe
the phonons at room temperature: the transverse sound waves of the model
are {c44:.0%} faster than those of the measured elastic constants, so
below 40K its heat capacity is too low ({c20:+.0%} at 20K). Their mean
squared displacements at 293K are {mca} (Ca) and {mo}Aa^2 (O).

MEASURED"""

dyn_shell1 = """\
WRAP The VDOS curves were calculated for NCrystal on a 100x100x100 mesh from
the shell model I of Saunderson and Peckham [SP] (Table 3: rigid Ca, O
with a shell, short-range forces between nearest neighbours and between O
second neighbours), whose parameters follow from the measured elastic and
dielectric constants and infrared frequency. It gives the phonons they
measured by inelastic neutron scattering at 293K with an rms deviation of
{rms:.2f}THz. Below {emin:g}meV the curves follow the E^2 law of sound
waves. Their harmonic heat capacity differs from the measured one [GM] by
{c20:+.1%} at 20K, {c60:+.1%} at 60K, {c100:+.1%} at 100K and
{c200:+.1%} at 200K, and their entropy from that of NIST-JANAF [JANAF] by
{s298:+.1%} at 298.15K. Their mean squared displacements at 293K are {mca}
(Ca) and {mo}Aa^2 (O).

MEASURED"""

dyn_phonondb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-2605 (with Born charges, so with the LO-TO
splitting) in phonondb [PHONONDB], made at its relaxed cell
(a={apdb:.4f}Aa, {da:.1%} below the measured one). Their harmonic heat
capacity differs from the measured one [GM] by {c20:+.1%} at 20K,
{c60:+.1%} at 60K, {c100:+.1%} at 100K and {c200:+.1%} at 200K, and their
entropy from that of NIST-JANAF [JANAF] by {s298:+.1%} at 298.15K. Their
mean squared displacements at 293K are {mca} (Ca) and {mo}Aa^2 (O).

MEASURED"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-2605 of the Materials Project [MP] (pheasy), with the
non-analytic term from its Born charges. Their harmonic heat capacity
differs from the measured one [GM] by {c20:+.1%} at 20K, {c60:+.1%} at
60K, {c100:+.1%} at 100K and {c200:+.1%} at 200K, and their entropy from
that of NIST-JANAF [JANAF] by {s298:+.1%} at 298.15K. Their mean squared
displacements at 293K are {mca} (Ca) and {mo}Aa^2 (O).

MEASURED"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
 https://doi.org/10.1016/j.scriptamat.2015.07.021""",
    'PHONONDB' : f"""\
Kyoto University database of phonon calculations (phonondb), files
for CaO (mp-2605):
{phonondb_url}""",
    'MP' : """\
Materials Project, phonons of CaO (mp-2605):
https://www.materialsproject.org/materials/mp-2605""",
    'SP' : """\
Saunderson, D. H. and Peckham, G. E., "The lattice dynamics of
calcium oxide", J. Phys. C: Solid State Phys. 4 (1971) 2009,
https://doi.org/10.1088/0022-3719/4/14/016""",
    'GM' : """\
Gmelin, E., "Thermal properties of alcaline-earth-oxides. I.
Specific heat measurements", Z. Naturforsch. A 24 (1969) 1794,
https://doi.org/10.1515/zna-1969-1120""",
    'JANAF' : """\
NIST-JANAF Thermochemical Tables, table Ca-027 (calcium oxide),
https://doi.org/10.18434/T42S31""",
    'VV' : """\
Vidal-Valat, G., Vidal, J.-P. and Kurki-Suonio, K., "X-ray study of
the atomic charge densities in MgO, CaO, SrO and BaO", Acta Cryst. A
34 (1978) 594, https://doi.org/10.1107/S0567739478001254""" }

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def gmelin():
    # T (K) and Cp (J/(K mol CaO)) of the heat capacity table of Gmelin
    # 1969, without the misprint at 50K and the repeated row at 6K.
    T, cp = [], []
    for r in rows( 'gmelin1969_table4.csv' ):
        t = float( r['T_K'] )
        if r['flag'] == 'misprint' or t in T:
            continue
        T.append( t )
        cp.append( float( r['Cp_mJ_per_K_mol'] ) / 1e3 )
    return np.array( T ), np.array( cp )

def gmelin_ratio( f, t ):
    # Harmonic Cv of data file f over Cp of Gmelin at t - 1.
    T, cp = gmelin()
    return 2 * compare.cv_file( f, [ t ] )[0] / cp[t == T][0] - 1

def cv_excess( f ):
    # Largest Cv/Cp(Gmelin) - 1 of data file f from 60 to 300K, its
    # temperature, and the range where it exceeds the 0.8% uncertainty.
    T = gmelin()[0]
    T = T[( T >= 60 ) & ( T <= 300 )]
    r = np.array( [ gmelin_ratio( f, t ) for t in T ] )
    above = T[r > 0.008]
    return { 'cmax' : r.max(), 'tmax' : T[r.argmax()],
             'tlo' : above.min() if len( above ) else 0,
             'thi' : above.max() if len( above ) else 0 }

def janaf_ratio( f, t, col ):
    # Harmonic Cv (col 1) or entropy (col 2) of data file f over NIST-JANAF
    # Cp or S (per mol of CaO) at t - 1.
    T, cp, S = compare.janaf( 'Ca-027' )
    ref = ( cp if col == 1 else S )[np.argmin( np.abs( T - t ) )]
    fun = compare.cv_file if col == 1 else compare.entropy_file
    return 2 * fun( f, [ t ] )[0] / ref - 1

def vidalvalat():
    # msd (Aa^2) of Ca and O of Vidal-Valat et al. (B/(8 pi^2)), and errors.
    r = next( r for r in rows( 'vidalvalat1978.csv' )
              if r['compound'] == 'CaO' )
    s = 8 * np.pi**2
    return { 'Ca' : ( float( r['Bplus_AA2'] ) / s,
                      float( r['dBplus_AA2'] ) / s ),
             'O' : ( float( r['Bminus_AA2'] ) / s,
                     float( r['dBminus_AA2'] ) / s ) }

def table1():
    return rows( 'saunderson1971_table1.csv' )

def shell_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )

def table1_deviations( model ):
    # Calculated minus measured frequencies (THz) of Table 1 for a shell
    # model: at each point, the calculated mode nearest to the measured one.
    calc = shell_results()['models'][model]['table1']
    out = []
    for r, ( br, d, z, f ) in zip( table1(), calc, strict = True ):
        assert ( br, d, z ) == ( r['branch'], r['direction'],
                                 float( r['zeta'] ) )
        nu = float( r['nu_THz'] )
        out.append( min( f, key = lambda x: abs( x - nu ) ) - nu )
    return np.array( out )

def elastic_velocities( rho = None ):
    # Sound velocities (km/s) of the measured elastic constants of Table 2
    # of Saunderson and Peckham (1e12 dyn/cm2 = 100 GPa), with the density
    # rho (kg/m3, by default from the cell and the standard atomic
    # weights): [(direction, polarisation, v)] as in phonons.py.
    r = { x['quantity'] : float( x['value'] )
          for x in rows( 'saunderson1971_table2.csv' ) }
    c11, c12, c44 = ( 100e9 * r[k] for k in ( 'C11', 'C12', 'C44' ) )
    if rho is None:
        rho = ( 4 * ( 40.078 + 15.999 ) * 1.66053906660e-27
                / ( 1e-10 * a )**3 )
    v = { ( '[100]', '[100]' ) : c11, ( '[100]', '[010]' ) : c44,
          ( '[110]', '[110]' ) : ( c11 + c12 + 2 * c44 ) / 2,
          ( '[110]', '[1-10]' ) : ( c11 - c12 ) / 2,
          ( '[110]', '[001]' ) : c44,
          ( '[111]', '[111]' ) : ( c11 + 2 * c12 + 4 * c44 ) / 3,
          ( '[111]', '[1-10]' ) : ( c11 - c12 + c44 ) / 3 }
    return [ ( d, p, np.sqrt( c / rho ) / 1e3 ) for ( d, p ), c in v.items() ]

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation, paragraphs starting with WRAP refilled.
    t = header.replace( 'DYNAMICS', dyn )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    t = t.replace( 'REFERENCES', '\n'.join( refs ) )
    return '\n\n'.join( textwrap.fill( ' '.join( p[5:].split() ), 76 )
                        if p.startswith( 'WRAP ' ) else p
                        for p in t.split( '\n\n' ) )

def composer( txt, curves, emin = 0.002 ):
    # Data file with header txt and the VDOS curves of output/vdos_<curves>.txt
    # (from emin eV, below which NCrystal extends them as E^2).
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *txt.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ), ( 'O', 0.5, 0.5, 0.5 ) ] )
    f = matutils.subdir( 'output' ) / f'vdos_{curves}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    for el in elements:
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            f, keys.index( el ) + 1, emin = emin ) )
    return comp

def write( curves, dyn, filenames, ecut = 0.002, **kw ):
    # Data files in output/ with the curves of output/vdos_<curves>.txt and
    # the dynamics text dyn (its numbers from a first version without them).
    tmp = composer( text( '' ), curves, ecut )
    f = matutils.write_ncmat( tmp, filenames[0], where = 'output' )
    m = { e : f'{x:.4f}' for e, x in compare_msd( f ).items() }
    v = vidalvalat()
    txt = dyn.replace( 'MEASURED', measured ).format(
        c20 = gmelin_ratio( f, 20 ), c60 = gmelin_ratio( f, 60 ),
        c100 = gmelin_ratio( f, 100 ), c200 = gmelin_ratio( f, 200 ),
        s298 = janaf_ratio( f, 298.15, 2 ), mca = m['Ca'], mo = m['O'],
        vca = v['Ca'][0], vo = v['O'][0], **cv_excess( f ), **kw )
    comp = composer( text( txt ), curves, ecut )
    for x in filenames:
        matutils.write_ncmat( comp, x, where = 'output' )

def compare_msd( f, t = 293 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def c44_ratio( model ):
    # Speed of the transverse wave along [100] of a shell model over that of
    # the measured C44 - 1.
    s = shell_results()['models'][model]['sound']
    return s[1][2] / elastic_velocities()[1][2] - 1

def phonopy_cell():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['phonondb']['a']

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    for model, dyn, files in ( ( 'II', dyn_shell2, ( fn, ) ),
                               ( 'I', dyn_shell1, ( fn_shell1, ) ) ):
        d = table1_deviations( model )
        write( f'saunderson{model}', dyn, files, emin_shell,
               emin = 1e3 * emin_shell, rms = np.sqrt( np.mean( d**2 ) ),
               c44 = c44_ratio( model ) )
    apdb = phonopy_cell()
    write( 'phonondb', dyn_phonondb, ( fn_phonondb, ), apdb = apdb,
           da = 1 - apdb / a )
    write( 'mp', dyn_mp, ( fn_mp, ) )

if __name__ == '__main__':
    main()
