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


# Own phonon calculation for corundum with Quantum ESPRESSO (DFPT, LDA),
# with norm-conserving LDA pseudopotentials generated here with ld1.x of QE
# (Troullier-Martins, inputs below), for the relaxed cell (with ECUT), with
# Born charges and dielectric tensor (LO-TO splitting, with ECUT_PH).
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
import phonons as corundum

from ncdataprep import matutils, paths, phonons, qe, tools

# Cutoffs (Ry): relaxation (stress converged to about 1 kbar), and DFPT
# (forces and frequencies converge earlier).
KGRID, QGRID, ECUT, ECUT_PH = ( 3, 3, 3 ), ( 3, 3, 3 ), 130.0, 100.0
MASSES = { 'Al' : 26.9815, 'O' : 15.999 }

# ld1.x inputs (scalar relativistic, Perdew-Zunger LDA). Al: 3s and 3p
# projectors, nonlinear core correction, local part from the all-electron
# potential. O: 2s and 2p projectors. Radii in bohr.
LD1 = {
    'Al' : """\
&input
  title = 'Al', zed = 13.0, rel = 1, config = '[Ne] 3s2 3p1',
  iswitch = 3, dft = 'PZ'
/
&inputp
  pseudotype = 1, file_pseudopw = 'Al.upf', author = 'ncdataprep',
  lloc = -1, rcloc = 1.4, nlcc = .true., new_core_ps = .true.,
  rcore = 0.7, tm = .true.
/
2
3S  1  0  2.00  0.00  1.40  1.40
3P  2  1  1.00  0.00  1.50  1.50
""",
    'O' : """\
&input
  title = 'O', zed = 8.0, rel = 1, config = '[He] 2s2 2p4',
  iswitch = 3, dft = 'PZ'
/
&inputp
  pseudotype = 1, file_pseudopw = 'O.upf', author = 'ncdataprep',
  lloc = -1, rcloc = 1.3, nlcc = .false., tm = .true.
/
2
2S  1  0  2.00  0.00  1.35  1.35
2P  2  1  4.00  0.00  1.45  1.45
""" }

def pseudos():
    # Generates the pseudopotentials in build/qe/Al2O3_ld1/ (date removed,
    # so reruns give the same files) -> {element:(mass,path)}.
    d = paths.build / 'qe' / 'Al2O3_ld1'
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

def rhombohedral():
    # Primitive cell (rows, Aa) and atoms [(element,x,y,z)] of the
    # structure of scripts/phonons.py.
    a, c = corundum.cell['a'], corundum.cell['c']
    Ah = np.array( [ [ a, 0, 0 ], [ -a / 2, a * 3**0.5 / 2, 0 ],
                     [ 0, 0, c ] ] )
    Minv = np.linalg.inv( corundum.M )
    atoms = []
    inf = corundum.info( corundum.sites )
    for ai in inf.atominfos:
        el = ai.atomData.displayLabel()
        for p in ai.positions:
            f = np.round( np.array( p ) @ Minv, 10 ) % 1.0
            if not any( e == el and np.allclose( f, g ) for e, *g in atoms ):
                atoms.append( ( el, *( round( float( x ), 10 ) for x in f ) ) )
    assert len( atoms ) == 10
    return corundum.M @ Ah, atoms

def relaxed_atoms( rundir ):
    # Final fractional positions of the vc-relax run.
    out = ( rundir / 'relax.out' ).read_text()
    fin = out[ out.rindex( 'Begin final coordinates' ): ]
    m = re.search( r'ATOMIC_POSITIONS \(crystal\)\s*\n((?:.*\n){10})', fin )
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

def main():
    rcell, atoms = rhombohedral()
    pp = pseudos()
    rel = qe.Run( 'Al2O3_sg167_Corundum', cell = rcell, pseudos = pp,
                  atoms = atoms, kpts = KGRID, system = { 'ecutwfc' : ECUT } )
    rel.relax()
    r = qe.Run( 'Al2O3_sg167_Corundum_ph', cell = rel.cell, pseudos = pp,
                atoms = relaxed_atoms( rel.dir ), kpts = KGRID,
                system = { 'ecutwfc' : ECUT_PH } )
    r.dfpt( QGRID )
    q2r_without_nac( r.dir )
    ph, nac = load( r.dir, QGRID )
    Ah, t = corundum.hex_setting( ph, corundum.sites )
    shift = -np.linalg.solve( ph.unitcell.cell.T, Ah.T @ t )
    res = phonons.analyse( ph, temperature = 293.15, sites = corundum.sites,
                           cell = Ah, shift = shift )
    res['cell'] = [ round( float( x ), 5 )
                    for x in np.linalg.norm( Ah, axis = 1 ) ]
    disp = corundum.dispersion( ph )
    res['dispersion'] = disp
    res['schober'] = corundum.compare_dispersion( disp )
    res['bands'] = corundum.bands( ph )
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as tf:
        for f, name in ( ( 'x.fc', 'x.fc' ), ( 'nonac/x.fc', 'x_nonac.fc' ),
                         ( 'scf.in', 'scf.in' ) ):
            tf.add( r.dir / f, arcname = name )
    phonons.write_curves( out / 'vdos_dfpt.txt', res,
                          'Al2O3, own DFPT (Quantum ESPRESSO, LDA)' )
    del res['curves']
    v = abs( float( np.linalg.det( r.cell ) ) )
    res['dft'] = {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'LDA (PZ)',
        'pseudopotentials' : ( 'norm-conserving, generated with ld1.x '
                               '(scripts/dft.py)' ),
        'ecutwfc_ry' : ECUT, 'ecutwfc_dfpt_ry' : ECUT_PH,
        'kgrid' : list( KGRID ),
        'qgrid' : list( QGRID ),
        'volume_aa3' : round( v, 4 ),
        'atoms' : [ [ e, *( round( x, 6 ) for x in p ) ]
                    for e, *p in r.atoms ],
        'epsilon_inf' : np.round( nac.epsilon, 4 ).tolist(),
        'born' : np.round( nac.borns, 4 ).tolist(),
        'gamma_thz' : [ round( float( x ), 4 )
                        for x in ph.qpoints.frequencies[0] ] }
    ( out / 'dfpt.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
