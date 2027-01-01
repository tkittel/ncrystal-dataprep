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

# Writes results/Ta_sg229.ncmat (a new file): the cell of Mueller 1977 (COD
# 1541266, with CuKa1 = 1.540598 Aa as the paper gives it) and the VDOS of
# a seventh-neighbour Born-von Karman model fitted by refit() by least
# squares to the phonon frequencies measured by Woods 1964 at 296K (Table
# I) and to the elastic constants of Featherston and Neighbours 1963 at
# 300K (Table II). Also output/, for comparisons: the force constants of
# Woods as printed (Ta_sg229_woods.ncmat), a third-neighbour model fitted
# exactly to the frequencies at H and N and to the elastic constants of
# Katahara et al. 1976 (Ta_sg229_zb.ncmat), and the harmonic phonons of the
# machine-learned potentials MACE-OMAT-0 and SevenNet-MF-ompa (OMat24 head)
# (Ta_sg229_mace-omat-0.ncmat, Ta_sg229_sevennet-omat.ncmat, from
# scripts/mlip.py and scripts/phonons.py).

import csv
import functools
import re
import textwrap

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, matutils, phonons

fn = 'Ta_sg229.ncmat'
# Mueller 1977: a = 3.30256(5) Aa at 22.8C with CuKa1 = 1.54051 Aa (as in
# COD 1541266), 3.30276(5) Aa with CuKa1 = 1.540598 Aa (input/).
a = 3.30276
mass = 180.948 # NCrystal's mass of natural Ta

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

# The force constants of the model: shells of a bcc lattice (neighbour in
# units of a/2) and the independent components of their matrices (N/m).
SHELLS = { '1' : ( ( 1, 1, 1 ), ( 'xx', 'xy' ) ),
           '2' : ( ( 2, 0, 0 ), ( 'xx', 'yy' ) ),
           '3' : ( ( 2, 2, 0 ), ( 'xx', 'zz', 'xy' ) ) }
PARAMS = [ ( s, c ) for s, ( _, cs ) in SHELLS.items() for c in cs ]

# Polarisations of the zone boundary phonons fitted (wave vector in units
# of 2pi/a): H (threefold), and at N the L, T1 (along [1,-1,0]) and T2
# (along [0,0,1]) branches.
POINTS = { ( 'H', 'LT' ) : ( ( 1, 0, 0 ), ( 1, 0, 0 ) ),
           ( 'N', 'L' ) : ( ( .5, .5, 0 ), ( 1, 1, 0 ) ),
           ( 'N', 'T1' ) : ( ( .5, .5, 0 ), ( 1, -1, 0 ) ),
           ( 'N', 'T2' ) : ( ( .5, .5, 0 ), ( 0, 0, 1 ) ) }

def shells( p ):
    # Shell matrices (for bvk) of the parameter values p (N/m, in the order
    # of PARAMS).
    out = {}
    for ( s, c ), v in zip( PARAMS, p, strict = True ):
        out.setdefault( s, {} )[c] = v
    return [ bvk.shell( SHELLS[s][0], **c ) for s, c in out.items() ]

def omega2( sh, q, e ):
    # e.D(q).e (rad/s)^2 for the polarisation e (an eigenvector by symmetry).
    rs, phis = bvk.neighbours( sh )
    w = 1.0 - np.cos( np.pi * np.asarray( q, dtype = float ) @ rs.T )
    D = np.einsum( 'n,nij->ij', w, phis ) / ( mass * bvk.AMU )
    e = np.asarray( e, dtype = float ) / np.linalg.norm( e )
    return e @ D @ e

def observables( sh ):
    # Elastic constants c11, c12, c44 (GPa, from the slopes of the acoustic
    # branches) and the squared frequencies (THz^2) of POINTS: all linear in
    # the force constants.
    rho = 2 * mass * bvk.AMU / ( a * 1e-10 )**3
    xi = 1e-4
    k2 = ( 2 * np.pi * xi / ( a * 1e-10 ) )**2
    c11 = rho * omega2( sh, ( xi, 0, 0 ), ( 1, 0, 0 ) ) / k2 / 1e9
    c44 = rho * omega2( sh, ( xi, 0, 0 ), ( 0, 1, 0 ) ) / k2 / 1e9
    cp = rho * omega2( sh, ( xi, xi, 0 ), ( 1, -1, 0 ) ) / ( 2 * k2 ) / 1e9
    nu2 = [ omega2( sh, q, e ) / ( 2e12 * np.pi )**2
            for q, e in POINTS.values() ]
    return np.array( [ c11, c11 - 2 * cp, c44, *nu2 ] )

def targets( elastic ):
    # Measured values for the fit: the elastic constants of the row of
    # input/thompson2015_elastic.csv whose source starts with elastic, and
    # the frequencies of Table I of Savrasov and Savrasov (squared).
    r = next( r for r in table( 'thompson2015_elastic.csv' )
              if r['source'].startswith( elastic ) )
    nu = { ( t['point'], t['branch'] ) : float( t['exp_THz'] )
           for t in table( 'savrasov1996_table1.csv' ) }
    return np.array( [ float( r['c11_GPa'] ), float( r['c12_GPa'] ),
                       float( r['c44_GPa'] ),
                       *( nu[k]**2 for k in POINTS ) ] )

@functools.cache
def fit( elastic ):
    # Force constants (N/m, order of PARAMS) reproducing the seven measured
    # values exactly (seven parameters).
    A = np.array( [ observables( shells( np.eye( len( PARAMS ) )[i] ) )
                    for i in range( len( PARAMS ) ) ] ).T
    return np.linalg.solve( A, targets( elastic ) )

@functools.cache
def model( elastic, n = 64 ):
    # Mesh energies and weights of a fit on an n^3 mesh (64 for sums such as
    # the msd, 128 for the curves of the data files).
    return bvk.mesh_energies( shells( fit( elastic ) ), mass, 'bcc', n,
                              n // 8, 4 )

# The general seventh-neighbour model of Woods 1964 (notation of Woods et
# al. 1962): the shells (neighbour in units of a/2) and the components of
# the matrix of the first neighbour of each, named as in Table II of Woods.
GENERAL = { '1' : ( ( 1, 1, 1 ), { 'xx' : 'alpha', 'xy' : 'beta' } ),
            '2' : ( ( 2, 0, 0 ), { 'xx' : 'alpha', 'yy' : 'beta' } ),
            '3' : ( ( 2, 2, 0 ), { 'xx' : 'alpha', 'zz' : 'beta',
                                   'xy' : 'gamma' } ),
            '4' : ( ( 3, 1, 1 ), { 'xx' : 'alpha', 'yy' : 'beta',
                                   'yz' : 'gamma', 'xy' : 'delta' } ),
            '5' : ( ( 2, 2, 2 ), { 'xx' : 'alpha', 'xy' : 'beta' } ),
            '6' : ( ( 4, 0, 0 ), { 'xx' : 'alpha', 'yy' : 'beta' } ),
            '7' : ( ( 1, 3, 3 ), { 'xx' : 'alpha', 'yy' : 'beta',
                                   'yz' : 'gamma', 'xy' : 'delta' } ) }
# Shells 8 to 11 of the axially symmetric model of Woods (11, at (5,1,1),
# has the distance of 10, at (3,3,3)).
AXIAL = { '8' : ( ( 4, 2, 0 ), { 'xx' : 'alpha', 'yy' : 'beta',
                                 'zz' : 'gamma', 'xy' : 'delta' } ),
          '9' : ( ( 4, 2, 2 ), { 'xx' : 'alpha', 'yy' : 'beta',
                                 'yz' : 'gamma', 'xy' : 'delta' } ),
          '10' : ( ( 3, 3, 3 ), { 'xx' : 'alpha', 'xy' : 'beta' } ),
          '11' : ( ( 5, 1, 1 ), { 'xx' : 'alpha', 'yy' : 'beta',
                                  'yz' : 'gamma', 'xy' : 'delta' } ) }

def woods( column ):
    # Shell matrices of a model of Table II of Woods (column general7 or
    # axial10), force constants in N/m (1 dyn/cm = 1e-3 N/m). The formulas
    # printed for the axially symmetric model are evaluated.
    v = {}
    for r in table( 'woods1964_table2.csv' ):
        if r[column]:
            v[r['constant']] = r[column]
    def value( k ):
        x = v[k]
        if re.fullmatch( r'-?[0-9]+', x ):
            return float( x )
        expr = re.sub( r'([a-z]+)([0-9]+)', r"value('\1\2')",
                       re.sub( r'([0-9])([a-z(])', r'\1*\2', x ) )
        return eval( expr, { 'value' : value } )
    shells = { **GENERAL, **( AXIAL if column == 'axial10' else {} ) }
    return [ bvk.shell( r, **{ c : 1e-3 * value( n + s )
                               for c, n in comps.items() } )
             for s, ( r, comps ) in shells.items() ]

GPARAMS = [ ( s, c ) for s, ( _, cs ) in GENERAL.items() for c in cs ]

def gshells( p ):
    # Shell matrices of the general model with the values p (N/m, in the
    # order of GPARAMS).
    out = {}
    for ( s, c ), v in zip( GPARAMS, p, strict = True ):
        out.setdefault( s, {} )[c] = v
    return [ bvk.shell( GENERAL[s][0], **c ) for s, c in out.items() ]

# Branches of Table I of Woods: column, wave vector direction (units 2pi/a)
# and polarisation.
WOODS_BRANCHES = {
    'woods1964_table1a.csv' : { 'L100' : ( ( 1, 0, 0 ), ( 1, 0, 0 ) ),
                                'T100' : ( ( 1, 0, 0 ), ( 0, 1, 0 ) ),
                                'L111' : ( ( 1, 1, 1 ), ( 1, 1, 1 ) ),
                                'T111' : ( ( 1, 1, 1 ), ( 1, -1, 0 ) ) },
    'woods1964_table1b.csv' : { 'L110' : ( ( 1, 1, 0 ), ( 1, 1, 0 ) ),
                                'T1_110' : ( ( 1, 1, 0 ), ( 1, -1, 0 ) ),
                                'T2_110' : ( ( 1, 1, 0 ), ( 0, 0, 1 ) ) } }

def woods_modes():
    # The distinct modes of Table I of Woods: (column, z, wave vector,
    # polarisation, frequency and error in THz). H (z=1) is printed in all
    # four columns of [00z] and [zzz] and kept once.
    res = []
    for name, cols in WOODS_BRANCHES.items():
        for r in table( name ):
            z = float( r['z'] )
            for col, ( d, e ) in cols.items():
                if r[col] and not ( z == 1 and col != 'L100' ):
                    res.append( ( col, z, tuple( z * x for x in d ), e,
                                  float( r[col] ), float( r[col + '_err'] ) ) )
    return res

def featherston( T ):
    # c11, c12, c44 (GPa) of Table II of Featherston and Neighbours at T (K).
    r = next( r for r in table( 'featherston1963_table2.csv' )
              if float( r['T_K'] ) == T )
    return np.array( [ 100 * float( r[k] ) for k in ( 'c11', 'c12', 'c44' ) ] )

# Error of the elastic constants of Ta in the fit: 1.0%, the absolute error
# estimated by Featherston and Neighbours (p. 1326).
ELASTIC_ERR = 0.01

def lsq_observables( sh ):
    # The squared frequencies (THz^2) of woods_modes() and c11, c12, c44
    # (GPa), linear in the force constants.
    nu2 = [ omega2( sh, q, e ) / ( 2e12 * np.pi )**2
            for _, _, q, e, _, _ in woods_modes() ]
    return np.concatenate( [ nu2, observables( sh )[:3] ] )

@functools.cache
def refit():
    # Force constants (N/m, order of GPARAMS) of the general model fitted by
    # least squares to the frequencies of Table I of Woods (weighted by their
    # errors) and to the elastic constants of Featherston and Neighbours at
    # 300K (weighted by ELASTIC_ERR).
    A = np.array( [ lsq_observables( gshells( np.eye( len( GPARAMS ) )[i] ) )
                    for i in range( len( GPARAMS ) ) ] ).T
    m = woods_modes()
    nu = np.array( [ x[4] for x in m ] )
    sig = np.concatenate( [ 2 * nu * np.array( [ x[5] for x in m ] ),
                            ELASTIC_ERR * featherston( 300 ) ] )
    y = np.concatenate( [ nu**2, featherston( 300 ) ] )
    p, *_ = np.linalg.lstsq( A / sig[:, None], y / sig, rcond = None )
    return p

@functools.cache
def model_shells( name, n = 64 ):
    # Mesh energies and weights of a model by name: refit, woods (the
    # general model of Woods as printed) or woods10 (his axially symmetric
    # model), on an n^3 mesh.
    sh = { 'refit' : lambda: gshells( refit() ),
           'woods' : lambda: woods( 'general7' ),
           'woods10' : lambda: woods( 'axial10' ) }[name]()
    return bvk.mesh_energies( sh, mass, 'bcc', n, n // 8, 4 )

structure = """
Tantalum (Ta, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 3258K.

Structure converted from:

   "The lattice parameter of tantalum"
   M. H. Mueller, Scripta Metall. 11 (1977) 693
   DOI: https://dx.doi.org/10.1016/0036-9748(77)90141-7
   Crystallography Open Database entry 1541266
   https://www.crystallography.net/cod/1541266.html

with a=3.30276Aa, the value of the paper with CuKa1 = 1.540598Aa for the
X-ray wavelength, measured at 22.8C. The entry of the Crystallography Open
Database has 3.30256Aa, its value with CuKa1 = 1.54051Aa.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008552.html
   https://www.materialsproject.org/materials/mp-50

{dynamics}
The site is cubic (m-3m), so its displacements are isotropic (no uij).

{absorption}
"""

ref_woods = """\
   A. D. B. Woods, Phys. Rev. 136 (1964) A781,
   https://doi.org/10.1103/PhysRev.136.A781"""

ref_featherston = """\
   F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324,
   https://doi.org/10.1103/PhysRev.130.1324"""

ref_savrasov = """\
   S. Y. Savrasov and D. Y. Savrasov, Phys. Rev. B 54 (1996) 16487,
   https://doi.org/10.1103/PhysRevB.54.16487"""

ref_thompson = """\
   A. P. Thompson et al., J. Comput. Phys. 285 (2015) 316,
   https://doi.org/10.1016/j.jcp.2014.12.018"""

ref_butt = """\
N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
(1988) 396, https://doi.org/10.1107/S0108767387011929"""

dyn_refit = f"""
The VDOS curve was calculated for NCrystal from a seventh-neighbour
Born-von Karman model (19 force constants, the general model of Woods),
fitted by least squares to the {{nmodes}} phonon frequencies measured by
neutron scattering at 296K along [00z], [zz0] and [zzz] (Table I) in:

{ref_woods}

and to the elastic constants at 300K (Table II, c11, c12, c44 = 260.9,
157.4, 81.8GPa) in:

{ref_featherston}

The frequencies are reproduced with a root mean square deviation of
{{rms}}% (chi^2 per mode {{chi2}}). Against the heat capacity of the
normal state of R. J. Corruccini and J. J. Gniewek, NBS Monograph 21
(1960), less gamma T, its Cv is on average {{cv4}}% below from 4 to 10K
and {{cv10}}% below from 10 to 30K, {{cv30a}}% below at 30K and within
{{cv30}}% from 40 to 300K, its Debye temperature at 0K {{th0}}K against
{{th0m}}K measured. The mean squared
displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2), {{butt}}% above the
B=0.32(1)Aa^2 measured by X-ray diffraction and recommended by
{ref_butt}, which the measured dispersion does not support: the two
models of Woods and this one give {{msd_range}}Aa^2. The entropy is
{{s298}} that of NIST-JANAF (an evaluation) less gamma T at 298K.
Harmonic phonons of the universal machine-learned potentials tried give
{{mlip_msd}}% more msd (MACE-OMAT-0 30%): their transverse acoustic
branches are far too soft (c44 {{mlip_c44}}GPa against 81.8GPa
measured).
"""

dyn_woods = f"""
The VDOS curve was calculated for NCrystal from the force constants of the
general seventh-neighbour Born-von Karman model fitted to the phonon
dispersion measured at 296K, as printed (Table II) in:

{ref_woods}

Its elastic constants (c11, c12, c44 = {{c11}}, {{c12}}, {{c44}}GPa from
the slopes of the branches) are below the measured ones at 300K (260.9,
157.4, 81.8GPa, F. H. Featherston and J. R. Neighbours, Phys. Rev. 130
(1963) 1324). The mean squared displacement at 293K is {{msd}}Aa^2
(B={{b}}Aa^2).
"""

dyn_zb = f"""
The VDOS curve was calculated for NCrystal from a third-neighbour
Born-von Karman model of seven force constants, fitted exactly to the
phonon frequencies at the zone boundary points H and N measured by
neutron scattering at room temperature, as tabulated (Table I) in:

{ref_savrasov}

and to the elastic constants of Katahara et al. 1976 (c11, c12, c44 = 266,
161.1, 82.5GPa) quoted in:

{ref_thompson}

Between these points it departs from the measured dispersion (A. D. B.
Woods, Phys. Rev. 136 (1964) A781) by {{rms}}% (root mean square), and its
Cv is {{cv10}}% below the measured heat capacity from 10 to 30K. The mean
squared displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2).
"""

dyn_mlip = """
The VDOS curve was calculated for NCrystal from the harmonic phonons of
the universal machine-learned potential {pot} at the cell of COD 1541266
(a=3.30256Aa), with finite displacements in a supercell of {n}x{n}x{n}
cubic cells (phonopy). The mean squared displacement at 293K is
{msd}Aa^2, {butt}% above the B=0.32(1)Aa^2 measured by X-ray diffraction
(Butt et al., Acta Cryst. A44 (1988) 396). The elastic constants of the
potential (c11, c12, c44 = {c11}, {c12}, {c44}GPa from the acoustic
branches) are far from the measured ones (260.9, 157.4, 81.8GPa at 300K):
the transverse acoustic branches are too soft, which the zone boundary
frequencies (within {zb}% of the measured ones) do not show.
"""

absorption = """
NCrystal takes absorption as proportional to 1/v (20.6 barn at 2200m/s).
The resonances of 181Ta (the lowest at 4.28eV, and one below zero energy)
make the capture cross section of ENDF/B-VIII.0 rise above 1/v by {a1}% at
{e1}eV, {a2}% at 0.1eV, {a3}% at 0.2eV, {a4}% at 0.5eV and {a5}% at 1eV,
so above about 0.1eV the absorption of this file is too low (a nuclear
data library should be used there).
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ta', 0, 0, 0 ) ] )
    return comp

def fill( text ):
    # Paragraphs refilled to 74 columns (not at hyphens), except indented
    # ones (references).
    return '\n\n'.join(
        p if p.startswith( ' ' )
        else textwrap.fill( p, 74, break_on_hyphens = False,
                            break_long_words = False )
        for p in text.strip( '\n' ).split( '\n\n' ) )

def write( dyn, name, set_dyn, where = 'output', **kw ):
    # A data file with the dynamics text dyn (formatted with kw).
    c = composer( structure.format(
        dynamics = fill( dyn.format( **kw ) ) + '\n',
        absorption = fill( absorption.format( **quoted['absorption'] ) ) ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = where )

# Numbers quoted in the headers (printed by scripts/plots.py).
quoted = {
    'refit' : { 'nmodes' : '53', 'rms' : '2.3', 'chi2' : '0.94',
                'cv4' : '7', 'cv10' : '10', 'cv30a' : '4.0', 'cv30' : '2.6',
                'th0' : '256',
                'th0m' : '250', 'msd' : '0.00438', 'b' : '0.346',
                'butt' : '8.1', 'msd_range' : '0.00436 to 0.00439',
                's298' : '1.8% above', 'mlip_msd' : '27 to 136',
                'mlip_c44' : '9 to 61' },
    'woods' : { 'c11' : '258.0', 'c12' : '160.2', 'c44' : '74.2',
                'msd' : '0.00439', 'b' : '0.347' },
    'zb' : { 'rms' : '9.4', 'cv10' : '26', 'msd' : '0.00396', 'b' : '0.313' },
    'mace-omat-0' : { 'pot' : 'MACE-OMAT-0', 'n' : 6, 'msd' : '0.00572',
                      'butt' : '41', 'c11' : '223', 'c12' : '176',
                      'c44' : '33', 'zb' : '5' },
    'sevennet-omat' : { 'pot' : 'SevenNet-MF-ompa (OMat24 head)', 'n' : 5,
                        'msd' : '0.00568', 'butt' : '40', 'c11' : '212',
                        'c12' : '123', 'c44' : '42', 'zb' : '5' },
    'absorption' : { 'a1' : '1', 'e1' : '0.05', 'a2' : '2', 'a3' : '5',
                     'a4' : '16', 'a5' : '42' } }

# The machine-learned potentials written as data files, with the supercell
# used (output/mlip_<tag>).
MLIPS = { 'mace-omat-0' : 'mace-omat-0', 'sevennet-omat' : 'sevennet-omat_5' }

def curve_of( Ew ):
    # set_dyn function of mesh energies.
    E, g = bvk.curve( Ew )
    return lambda c: c.set_dyninfo_vdos( 'Ta', ( E[0], E[-1] ), g )

def main():
    write( dyn_refit, fn, curve_of( model_shells( 'refit', 128 ) ),
           where = 'results', **quoted['refit'] )
    write( dyn_woods, fn.replace( '.ncmat', '_woods.ncmat' ),
           curve_of( model_shells( 'woods', 128 ) ), **quoted['woods'] )
    write( dyn_zb, fn.replace( '.ncmat', '_zb.ncmat' ),
           curve_of( model( 'Katahara', 128 ) ), **quoted['zb'] )
    for name, tag in MLIPS.items():
        egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                          / f'vdos_{tag}.txt' )
        write( dyn_mlip, fn.replace( '.ncmat', f'_{name}.ncmat' ),
               lambda c, e = egrid, d = dens: c.set_dyninfo_vdos( 'Ta', e, d ),
               **quoted[name] )

if __name__ == '__main__':
    main()
