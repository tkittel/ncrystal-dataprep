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

# Own phonon calculation for MgF2 with Quantum ESPRESSO (DFPT, LDA), with
# norm-conserving LDA pseudopotentials generated here with ld1.x of QE
# (Troullier-Martins, inputs below), for the relaxed cell (with ECUT), with
# Born charges and dielectric tensor (LO-TO splitting, with ECUT_PH), and a
# direct DFPT check at A=(1/2,1/2,1/2), which is not on the q-grid.
# Analysed with phonopy as the other candidates (scripts/phonons.py).
# Writes output/vdos_dfpt.txt, output/dfpt.json and output/dfpt_fc.tar.xz
# (force constants of q2r with and without the dipole part, SCF input with
# the relaxed cell).

import json
import os
import re
import subprocess
import tarfile

import numpy as np
from phonons import bands, gamma, sites, sound

from ncdataprep import matutils, paths, phonons, qe, tools

# Cutoffs (Ry): relaxation (stress converged to about 1 kbar, 0.1% in
# volume), and DFPT (finite difference force constants within 0.4% of
# those at 200 Ry). k-grid: 2x2x3 is 3% off in force constants, 3x3x5
# agrees with 4x4x6 and 6x6x9.
KGRID, QGRID, ECUT, ECUT_PH = ( 3, 3, 5 ), ( 2, 2, 3 ), 400.0, 150.0
MASSES = { 'Mg' : 24.305, 'F' : 18.998 }
CELL = ( 4.6213, 3.0519, 0.3028 )   # a, c (Aa) and x of F, measured

# ld1.x inputs (scalar relativistic, Perdew-Zunger LDA), generated for the
# ions as in the crystal. Mg: 2s and 2p semicore states (valence-only Mg
# with a core correction gives a pressure which depends strongly on its
# radii), 3s and 3p from the same projectors. F: 2s and 2p. Local part from
# the all-electron potential. Radii in bohr.
LD1 = {
    'Mg' : """\
&input
  title = 'Mg', zed = 12.0, rel = 1, config = '[He] 2s2 2p6',
  iswitch = 3, dft = 'PZ'
/
&inputp
  pseudotype = 1, file_pseudopw = 'Mg.upf', author = 'ncdataprep',
  lloc = -1, rcloc = 1.0, nlcc = .false., tm = .true.
/
2
2S  1  0  2.00  0.00  1.10  1.10
2P  2  1  6.00  0.00  1.10  1.10
""",
    'F' : """\
&input
  title = 'F', zed = 9.0, rel = 1, config = '[He] 2s2 2p5',
  iswitch = 3, dft = 'PZ'
/
&inputp
  pseudotype = 1, file_pseudopw = 'F.upf', author = 'ncdataprep',
  lloc = -1, rcloc = 1.1, nlcc = .false., tm = .true.
/
2
2S  1  0  2.00  0.00  1.10  1.10
2P  2  1  5.00  0.00  1.20  1.20
""" }

def pseudos():
    # Generates the pseudopotentials in build/qe/MgF2_ld1/ (date removed, so
    # reruns give the same files) -> {element:(mass,path)}.
    d = paths.build / 'qe' / 'MgF2_ld1'
    d.mkdir( parents = True, exist_ok = True )
    out = {}
    for el, text in LD1.items():
        ( d / f'{el}.in' ).write_text( text )
        with ( d / f'{el}.in' ).open() as fi, \
             ( d / f'{el}.out' ).open( 'w' ) as fo:
            subprocess.run( [ str( tools.env() / 'bin' / 'ld1.x' ) ],
                            stdin = fi, stdout = fo, cwd = d, check = True,
                            env = dict( os.environ, OMP_NUM_THREADS = '1' ) )
        u = ( d / f'{el}.upf' ).read_text()
        u = re.sub( r'Generation date: *\S+', 'Generation date:', u )
        u = re.sub( r' date="[^"]*"', ' date=""', u )
        ( d / f'{el}.upf' ).write_text( u )
        out[el] = ( MASSES[el], d / f'{el}.upf' )
    return out

def atoms( x ):
    # Atoms [(element,x,y,z)] of the rutile structure with F at (x,x,0).
    return [ ( 'Mg', 0.0, 0.0, 0.0 ), ( 'Mg', 0.5, 0.5, 0.5 ),
             ( 'F', x, x, 0.0 ), ( 'F', 1 - x, 1 - x, 0.0 ),
             ( 'F', 0.5 + x, 0.5 - x, 0.5 ), ( 'F', 0.5 - x, 0.5 + x, 0.5 ) ]

def relaxed_atoms( rundir ):
    # Final fractional positions of the vc-relax run.
    out = ( rundir / 'relax.out' ).read_text()
    fin = out[ out.rindex( 'Begin final coordinates' ): ]
    m = re.search( r'ATOMIC_POSITIONS \(crystal\)\s*\n((?:.*\n){6})', fin )
    return [ ( s[0], *( float( x ) for x in s[1:4] ) )
             for s in ( line.split() for line in m.group(1).splitlines() ) ]

def strip_nac( text ):
    # Dynamical matrix file at Gamma without the dielectric tensor and Born
    # charges, so that q2r.x keeps the dipole part in the force constants
    # (as phonopy expects with its own non-analytic correction).
    return re.sub( r'\n *Dielectric Tensor:.*?(?=\n *(Dynamical  *Matrix|'
                   r'Diagonalizing))', '', text, flags = re.S )

def q2r_without_nac( rundir ):
    # Force constants without the dipole part removed: rundir/nonac/x.fc.
    d = rundir / 'nonac'
    d.mkdir( exist_ok = True )
    for f in rundir.glob( 'x.dyn*' ):
        t = f.read_text()
        ( d / f.name ).write_text( strip_nac( t ) if f.name == 'x.dyn1'
                                   else t )
    assert 'Dielectric' in ( rundir / 'x.dyn1' ).read_text()
    assert 'Dielectric' not in ( d / 'x.dyn1' ).read_text()
    ( d / 'q2r.in' ).write_text( "&input\n  fildyn = 'x.dyn'\n"
                                 "  zasr = 'crystal'\n  flfrc = 'x.fc'\n/\n" )
    with ( d / 'q2r.in' ).open() as fi, ( d / 'q2r.out' ).open( 'w' ) as fo:
        subprocess.run( [ str( tools.env() / 'bin' / 'q2r.x' ) ], stdin = fi,
                        stdout = fo, cwd = d, check = True,
                        env = dict( os.environ, OMP_NUM_THREADS = '1' ) )
    return d / 'x.fc'

def load( rundir, qgrid ):
    # Phonopy object: force constants on a supercell of the q-grid (with the
    # dipole part), Born charges and dielectric tensor from ph.x for
    # phonopy's non-analytic correction.
    import phonopy
    from phonopy.interface.qe import PH_Q2R, read_pwscf
    from phonopy.physical_units import get_physical_units
    from phonopy.structure.atoms import PhonopyAtoms
    uc, _ = read_pwscf( str( rundir / 'scf.in' ) )
    nac = PH_Q2R( str( rundir / 'x.fc' ) )
    nac.run( uc )
    fc = PH_Q2R( str( rundir / 'nonac' / 'x.fc' ) )
    fc.run( uc )
    assert nac.borns is not None and fc.borns is None
    ph = phonopy.Phonopy(
        PhonopyAtoms( symbols = uc.symbols, masses = uc.masses,
                      cell = uc.cell * qe.BOHR,
                      scaled_positions = uc.scaled_positions ),
        supercell_matrix = list( qgrid ), primitive_matrix = 'P',
        log_level = 0 )
    ph.force_constants = fc.fc * ( qe.RY2EV / qe.BOHR**2 )
    ph.symmetrize_force_constants()
    u = get_physical_units()
    ph.nac_params = { 'born' : nac.borns, 'dielectric' : nac.epsilon,
                      'factor' : u.Hartree * u.Bohr }
    return ph, nac

def check_A( r, ph ):
    # Frequencies (THz) at A=(1/2,1/2,1/2) from a direct DFPT run (after
    # the one on the q-grid, in the same directory) and interpolated from
    # the force constants. q of ph.x in units of 2 pi/a (cartesian).
    a, c = r.cell[0][0], r.cell[2][2]
    r._exe( 'ph.x', "phonons at A\n&inputph\n  prefix = 'x'\n"
             "  outdir = './tmp'\n  tr2_ph = 1e-16\n"
             "  fildyn = 'A.dyn'\n/\n"
             f"0.5 0.5 {0.5 * a / c:.10f}\n", 'phA' )
    out = ( r.dir / 'phA.out' ).read_text()
    direct = [ float( v ) for v in
               re.findall( r'freq \(\s*\d+\) =\s*(\S+) \[THz\]', out ) ]
    ph.run_qpoints( [ [ 0.5, 0.5, 0.5 ] ] )
    return { 'direct' : [ round( v, 4 ) for v in sorted( direct ) ],
             'interpolated' : [ round( float( v ), 4 ) for v in
                                sorted( ph.qpoints.frequencies[0] ) ] }

def dfpt( name, cell, atms, tag = '', extra = None ):
    # DFPT on QGRID for the cell (vectors, Aa) and atoms given, analysed as
    # the other candidates. Writes output/dfpt{tag}.json, vdos_dfpt{tag}.txt
    # and dfpt{tag}_fc.tar.xz.
    r = qe.Run( name, cell = cell, pseudos = pseudos(), atoms = atms,
                kpts = KGRID, system = { 'ecutwfc' : ECUT_PH } )
    r.dfpt( QGRID )
    q2r_without_nac( r.dir )
    ph, nac = load( r.dir, QGRID )
    xr = r.atoms[2][1]
    res = phonons.analyse( ph, temperature = 293.0, sites = {
        'Mg' : sites['Mg'], 'F' : ( xr, xr, 0 ) } )
    res['cell'] = [ round( float( v ), 5 )
                    for v in np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
    res['gamma'] = gamma( ph )
    res['sound'] = sound( ph )
    res['bands'] = bands( ph )
    res['check_A'] = check_A( r, ph )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / f'dfpt{tag}_fc.tar.xz', 'w:xz' ) as tf:
        for f, n in ( ( 'x.fc', 'x.fc' ), ( 'nonac/x.fc', 'x_nonac.fc' ),
                      ( 'scf.in', 'scf.in' ) ):
            tf.add( r.dir / f, arcname = n )
    what = ' at the measured cell' if tag else ''
    phonons.write_curves( out / f'vdos_dfpt{tag}.txt', res,
                          f'MgF2, own DFPT (Quantum ESPRESSO, LDA){what}' )
    del res['curves']
    res['dft'] = {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'LDA (PZ)',
        'pseudopotentials' : ( 'norm-conserving, generated with ld1.x '
                               '(scripts/dft.py)' ),
        'ecutwfc_ry' : ECUT, 'ecutwfc_dfpt_ry' : ECUT_PH,
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
        'volume_aa3' : round( abs( float( np.linalg.det( r.cell ) ) ), 4 ),
        'atoms' : [ [ e, *( round( v, 6 ) for v in p ) ]
                    for e, *p in r.atoms ],
        'epsilon_inf' : np.round( nac.epsilon, 4 ).tolist(),
        'born' : np.round( nac.borns, 4 ).tolist(), **( extra or {} ) }
    ( out / f'dfpt{tag}.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )

def main():
    # At the cell and positions relaxed with ECUT.
    a, c, x = CELL
    rel = qe.Run( 'MgF2_sg136_MagnesiumFlouride', cell = np.diag( [ a, a, c ] ),
                  pseudos = pseudos(), atoms = atoms( x ), kpts = KGRID,
                  system = { 'ecutwfc' : ECUT } )
    rel.relax()
    dfpt( 'MgF2_sg136_MagnesiumFlouride_ph', rel.cell,
          relaxed_atoms( rel.dir ) )
    matutils.record_versions( matutils.subdir( 'output' ), tools = True )

if __name__ == '__main__':
    main()
