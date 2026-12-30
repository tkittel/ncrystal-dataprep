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




# Writes BaO_sg225_BariumOxide.ncmat: rock salt structure with the lattice
# parameter measured at 25C by Zollweg (1955) instead of the a=5.523Aa of
# Wyckoff (1963, COD 9008599), and the VDOS curves of the earlier file.
# Also, in output/, the proposed data file with the VDOS curves of the
# shell model fitted to the phonons measured by Chang et al. 1975
# (scripts/shellmodel.py), and those of the other VDOS candidates
# (scripts/phonons.py): phonondb mp-1342 with the non-analytic term and
# the Materials Project. Also the measurements used here and in plots.py:
# heat capacity of Gmelin 1969, Debye-Waller factors of Vidal-Valat et al.
# 1978, elastic constants of Vetter and Bartels 1973 and the Debye
# temperature they give.

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'BaO_sg225_BariumOxide.ncmat'
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fractions = { 'Ba' : 0.5, 'O' : 0.5 }
# Zollweg (1955): 5.53912(13)Aa at 25C.
a = 5.5391
cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
# O at 1/2,1/2,1/2 as in COD 9008599 (0,0,1/2 in the earlier file: the
# same orbit).
sites = [ ( 'Ba', 0, 0, 0 ), ( 'O', 0.5, 0.5, 0.5 ) ]
janaf_table = 'Ba-034'
# Measured by Chang et al. (1975) at room temperature (text, p. 772), THz.
TO_MEASURED, LO_MEASURED = 4.32, 13.02
THZ2MEV = 4.135667696
# Debye temperature at 0K from Cp measured at 1.2 to 4.2K, Gmelin (1969),
# text of p. 1797.
THETA0 = 232.0
# Rows of the heat capacity table of Gmelin (1969) left out, as misprints:
# 4K is printed "1 936" (no decimal point, above the values at 5 to 10K),
# 130K 35 980 is 300 below the mean of 120 and 140K, where the table is
# smooth within 30, and 300K 47 500 is 810 above 290K (steps of 300 to 360
# from 250 to 290K, NIST-JANAF 47 329 at 300K).
GMELIN_LEFT_OUT = ( 4.0, 130.0, 300.0 )
# Emin (eV) of the shell model curves in the data file: below, NCrystal
# extends them as E^2 (VDOS/E^2 of Ba within 2% from 1 to 2meV).
EMIN_SHELL = 0.002
# Linear thermal expansion coefficient from 200 to 400K, Zollweg (1955).
EXPANSION = 12.8e-6 # [1/K]
KB = 8.617333262e-5 # [eV/K]
AMU = 1.66053906660e-27 # [kg]
MASS_BAO = 137.327 + 15.999 # [u]

header = """
Barium oxide (BaO, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 2286K.

Rock salt structure, with the lattice parameter measured at 25C
(a=5.5391Aa) in:

   "X-Ray Lattice Constant of Barium Oxide"
   Zollweg, R. J. [Physical Review 100, 671-673, 1955]
   DOI: https://dx.doi.org/10.1103/PhysRev.100.671

It agrees with a=5.539(3)Aa at 293K of Vidal-Valat et al. [VVK].
Crystallography Open Database entry 9008599 (Wyckoff 1963) gives
a=5.523Aa, close to the 5.524Aa that Zollweg estimates for 0K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008599.html
   https://www.crystallography.net/cod/1011362.html
   https://www.crystallography.net/cod/5910030.html
   https://www.materialsproject.org/materials/mp-1342

DYNAMICS

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).

References:
REFERENCES"""

# Comparisons with measurements, common to all candidates.
measured = """\
X-ray diffraction on a single crystal at 293K [VVK] gives mean squared
displacements of {uba:.4f} (Ba) and {uo:.4f}Aa^2 (O), from B = {bba} and
{bo}Aa^2. The heat capacity measured on a pressed powder [GMELIN] gives a
Debye temperature of {th0:.0f}K at 0K, and the elastic constants measured
on a single crystal at room temperature [VETTER] give {thel:.0f}K. The
curves give {thc:.0f}K at 2K, and Cv {c20:+.0%} at 20K, {c50:+.1%} at 50K,
{c100:+.1%} at 100K and {c200:+.1%} at 200K from the measured Cp
[GMELIN]."""

dyn_old = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files from
phonondb [PHONONDB2018] and OCLIMAX [OCLIMAX] software by Kemal Ramic from
ESS Spallation Physics group, without the non-analytic term of the Born
charges, and start at 5.25meV (NCrystal extends them as E^2 below). The
PBEsol calculation behind them puts the transverse optical phonons at the
zone centre at {to:.2f}THz ({tomev:.1f}meV), and with the non-analytic term
the longitudinal ones at {lo:.2f}THz ({lomev:.1f}meV), against {tom:.2f}THz
and {lom:.2f}THz measured by inelastic neutron scattering at room
temperature [CHANG]. Their mean squared displacements at 293K are {mba}
(Ba) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_phonondb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPYDOI] from the PBEsol
phonon calculation of mp-1342 in phonondb [PHONONDB] (with the
non-analytic term), at its relaxed cell (a={apdb:.4f}Aa). It puts the
transverse optical phonons at the zone centre at {to:.2f}THz
({tomev:.1f}meV) and the longitudinal ones at {lo:.2f}THz ({lomev:.1f}meV),
against {tom:.2f}THz and {lom:.2f}THz measured by inelastic neutron
scattering at room temperature [CHANG]. Their mean squared displacements at
293K are {mba} (Ba) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_shell = """\
WRAP The VDOS curves were calculated on a 100^3 mesh from a shell model
fitted to the {npts} phonon frequencies measured by inelastic neutron
scattering at room temperature [CHANG] (rms deviation {rms:.2f}THz) and
the sound velocities of the measured elastic constants [VETTER], at
a=5.5391Aa: short-range forces between the shells of nearest neighbours
and of O second neighbours, polarisable Ba and O, ionic charge {z:.2f}. It
gives the transverse and longitudinal optical phonons at the zone centre
at {to:.2f}THz and {lo:.2f}THz (measured {tom:.2f}THz and {lom:.2f}THz).
Its mean squared displacements at 293K are {mba} (Ba) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPYDOI] from the force
constants of mp-1342 of the Materials Project [MP] (pheasy), with the
non-analytic term from its Born charges, at its relaxed cell
(a={apdb:.4f}Aa). It puts the transverse optical phonons at the zone centre
at {to:.2f}THz ({tomev:.1f}meV) and the longitudinal ones at {lo:.2f}THz
({lomev:.1f}meV), against {tom:.2f}THz and {lom:.2f}THz measured by
inelastic neutron scattering at room temperature [CHANG]. Their mean
squared displacements at 293K are {mba} (Ba) and {mo}Aa^2 (O).

WRAP MEASURED
"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    # The same with its DOI, for the candidates (the data file in results/
    # keeps its reference as it is).
    'PHONOPYDOI' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
 https://doi.org/10.1016/j.scriptamat.2015.07.021""",
    'PHONONDB' : """\
phonondb of A. Togo, BaO (mp-1342):
https://mdr.nims.go.jp/datasets/0ffa73a5-793e-4941-be48-cb69d52f141e""",
    'PHONONDB2018' : """\
Kyoto University database of phonon calculations (phonondb), files
for BaO (mp-1342) of its version of 2018-04-17. A later version is
at: https://mdr.nims.go.jp/datasets/0ffa73a5-793e-4941-be48-cb69d52f141e""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'MP' : """\
Materials Project, phonons of BaO (mp-1342):
https://www.materialsproject.org/materials/mp-1342""",
    'GMELIN' : """\
Gmelin, E., "Thermal Properties of Alcaline-Earth-Oxides I. Specific
heat measurements", Z. Naturforsch. A 24 (1969) 1794,
https://doi.org/10.1515/zna-1969-1120""",
    'VETTER' : """\
Vetter, V. H. and Bartels, R. A., "BaO single crystal elastic constants
and their temperature dependence", J. Phys. Chem. Solids 34 (1973) 1448,
https://doi.org/10.1016/S0022-3697(73)80046-0""",
    'CHANG' : """\
Chang, S. S., Tompson, C. W., Gurmen, E. and Muhlestein, L. D.,
"Lattice dynamics of BaO", J. Phys. Chem. Solids 36 (1975) 769,
https://doi.org/10.1016/0022-3697(75)90100-6""",
    'VVK' : """\
Vidal-Valat, G., Vidal, J. P. and Kurki-Suonio, K., "X-ray study of the
atomic charge densities in MgO, CaO, SrO and BaO", Acta Cryst. A 34
(1978) 594, https://doi.org/10.1107/S0567739478001254""" }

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

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns (empty ones
    # left out).
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( p for p in out if p.strip() ) + (
        '\n' if t.endswith( '\n' ) else '' )

def composer( txt ):
    return review.composer( txt, cell, 225, sites )

def out( f ):
    return matutils.subdir( 'output' ) / f

def curves( key, emin = 0.002 ):
    # VDOS curves of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( out( f'vdos_{key}.txt' ), fractions,
                                emin = emin )

def phonopy( key ):
    return json.loads( out( 'phonons.json' ).read_text() )[key]

def janaf_ratio( c, t, col ):
    # Harmonic Cv (col 1) or entropy (col 2) of curves c over NIST-JANAF
    # Cp or S (per mol of BaO) - 1 at t.
    T, cp, S = compare.janaf( janaf_table )
    ref = ( cp if col == 1 else S )[np.argmin( np.abs( T - t ) )]
    f = compare.cv if col == 1 else compare.entropy
    return 2 * sum( fractions[el] * f( *compare.full_curve( *v ), t )
                    for el, v in c.items() ) / ref - 1

def debye_temperature( c, t = 2.0 ):
    # Apparent Debye temperature (K) of curves c at t (low temperature
    # limit).
    cv = sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
              for el, v in c.items() )
    return t * ( 12 * np.pi**4 / 5 * 8.314462618 / cv )**( 1 / 3 )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def gmelin( all_rows = False ):
    # T (K) and Cp (J/(K mol BaO)) of Gmelin (1969), without the rows of
    # GMELIN_LEFT_OUT unless all_rows.
    r = [ ( float( x['T_K'] ), float( x['Cp_mJ_per_K_mol'] ) / 1e3 )
          for x in rows( 'gmelin1969_cp.csv' ) ]
    r = [ x for x in r if all_rows or x[0] not in GMELIN_LEFT_OUT ]
    return np.array( [ x[0] for x in r ] ), np.array( [ x[1] for x in r ] )

def vidal():
    # {element: (B, dB)} (Aa^2) of Vidal-Valat et al. (1978) at 293K.
    v = { x['quantity'] : ( float( x['value'] ), float( x['err'] ) )
          for x in rows( 'vidalvalat1978.csv' ) }
    return { el : v[f'B_{el}_AA2'] for el in ( 'Ba', 'O' ) }

def vetter():
    # Elastic constants C11, C12, C44 (GPa) of Vetter and Bartels (1973)
    # at room temperature from the measured C44, C' = (C11-C12)/2 and Bs =
    # (C11+2C12)/3, and their temperature derivatives (GPa/K), with
    # uncertainties: {name: (value, err, dC/dT)}.
    r = { x['quantity'] : ( 100 * float( x['value_Mbar'] ),
                            100 * float( x['err_Mbar'] ),
                            0.01 * float( x['dCdT'] ) )
          for x in rows( 'vetter1973_table1.csv' ) }
    bs, cp, c44 = r['Bs'], r["C'"], r['C44']
    return { 'C11' : ( bs[0] + 4 * cp[0] / 3, np.hypot( bs[1], 4 * cp[1] / 3 ),
                       bs[2] + 4 * cp[2] / 3 ),
             'C12' : ( bs[0] - 2 * cp[0] / 3, np.hypot( bs[1], 2 * cp[1] / 3 ),
                       bs[2] - 2 * cp[2] / 3 ),
             'C44' : c44 }

def debye_elastic( c11, c12, c44, a_ = a, n = 4000 ):
    # Debye temperature (K) of the elastic constants (GPa) of a cubic
    # crystal of BaO with lattice parameter a_ (Aa): 3/v^3 averaged over
    # the directions (Christoffel equation, n directions on a Fibonacci
    # sphere) as the mean of 1/v^3 of the three waves.
    rho = 4 * MASS_BAO * AMU / ( 1e-10 * a_ )**3
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    ph = np.pi * ( 1 + 5**0.5 ) * i
    u = np.stack( [ np.sqrt( 1 - z * z ) * np.cos( ph ),
                    np.sqrt( 1 - z * z ) * np.sin( ph ), z ], axis = 1 )
    G = ( 1e9 * ( c12 + c44 ) * u[:,:,None] * u[:,None,:]
          + 1e9 * c44 * np.eye( 3 )[None] )
    G[:,np.arange( 3 ),np.arange( 3 )] += 1e9 * ( c11 - c12 - 2 * c44 ) * u**2
    v = np.sqrt( np.linalg.eigvalsh( G ) / rho )
    vm = ( 3 / np.mean( np.sum( v**-3, axis = 1 ) ) )**( 1 / 3 )
    natoms = 8 / ( 1e-10 * a_ )**3
    return float( 1.054571817e-34 * vm / 1.380649e-23
                  * ( 6 * np.pi**2 * natoms )**( 1 / 3 ) )

def theta_elastic():
    # Debye temperature (K) of the elastic constants of Vetter and Bartels
    # at room temperature, its uncertainty from those of C' and C44 (which
    # set it), and that of the constants extrapolated linearly to 0K with
    # their temperature derivatives at the cell of 0K (5.5240Aa, Zollweg),
    # an upper limit as dC/dT falls to zero at low temperatures.
    c = vetter()
    t = debye_elastic( c['C11'][0], c['C12'][0], c['C44'][0] )
    lo = debye_elastic( c['C11'][0] - c['C11'][1], c['C12'][0] + c['C12'][1],
                        c['C44'][0] - c['C44'][1] )
    t0 = debye_elastic( *( c[k][0] - 298.15 * c[k][2]
                           for k in ( 'C11', 'C12', 'C44' ) ), a_ = 5.524 )
    return t, t - lo, t0

def cp_minus_cv( t ):
    # (Cp - Cv)/Cp at t (K) from the volume expansion 3 EXPANSION of
    # Zollweg (1955), the adiabatic bulk modulus Bs of Vetter and Bartels
    # (1973) and the molar volume at a, with Cp of Gmelin (1969): an upper
    # limit below 200K, where the expansion is smaller.
    bs = ( vetter()['C11'][0] + 2 * vetter()['C12'][0] ) / 3
    v = 6.02214076e23 * ( 1e-10 * a )**3 / 4
    T, cp = gmelin()
    return ( ( 3 * EXPANSION )**2 * 1e9 * bs * v * t
             / np.interp( t, T, cp ) )

def cv_curves( c, t ):
    # Harmonic Cv (J/(K mol BaO)) of curves c at t.
    return 2 * sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
                    for el, v in c.items() )

def gmelin_ratio( c, t ):
    T, cp = gmelin()
    return cv_curves( c, t ) / cp[np.isclose( T, t )][0] - 1

def shell():
    return json.loads( out( 'shellmodel.json' ).read_text() )['models']

def write( c, dyn, filename, where, key = 'phonondb' ):
    m = review.msd( review.with_curves( composer( '' ), c ), 293 )
    g = phonopy( key ) if key in ( 'phonondb', 'mp' ) else shell()[key]
    lo = g['gamma']['LO']
    b = vidal()
    b2u = 1 / ( 8 * np.pi**2 )
    sh = shell()['O-O']
    txt = dyn.replace( 'MEASURED', measured ).format(
        to = g['gamma']['TO'], tomev = THZ2MEV * g['gamma']['TO'],
        lo = lo, lomev = THZ2MEV * lo, tom = TO_MEASURED, lom = LO_MEASURED,
        apdb = g.get( 'a', a ), mba = m['Ba'], mo = m['O'],
        uba = b2u * b['Ba'][0], uo = b2u * b['O'][0], bba = b['Ba'][0],
        bo = b['O'][0], th0 = THETA0, thel = theta_elastic()[0],
        thc = debye_temperature( c ), c20 = gmelin_ratio( c, 20.0 ),
        c50 = gmelin_ratio( c, 50.0 ),
        c100 = gmelin_ratio( c, 100.0 ), c200 = gmelin_ratio( c, 200.0 ),
        npts = len( sh['points'] ), rms = sh['rms_THz'],
        z = sh['parameters']['Z'] )
    comp = review.with_curves( composer( wrapped( text(
        txt.rstrip( '\n' ) ) ) ), c )
    matutils.write_ncmat( comp, filename, where = where )

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    write( old, dyn_old, fn, 'results' )
    write( curves( 'shell_O-O', EMIN_SHELL ), dyn_shell, fn, 'output',
           key = 'O-O' )
    write( curves( 'phonondb' ), dyn_phonondb, fn_pdb, 'output' )
    write( curves( 'mp' ), dyn_mp, fn_mp, 'output', key = 'mp' )

if __name__ == '__main__':
    main()
