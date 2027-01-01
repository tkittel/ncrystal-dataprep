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


# Own phonon calculation for sphalerite with Quantum ESPRESSO (DFPT, PBE,
# SG15 pseudopotentials: Zn with 3s, 3p and 3d semicore states, 20
# electrons, S 6 electrons) at the measured cell, a=5.4093Aa (Skinner 1961,
# 25C, COD 9000107), with Born charges and dielectric tensor for the LO-TO
# splitting (ph.x computes them at Gamma for insulators). phonondb mp-10695
# is PBEsol at a=5.355Aa, 1% below the measured cell, and the TA modes of
# ZnS soften under compression (negative mode Grueneisen parameters), so the
# cell matters for the heat capacity from 20 to 60K. The folder has no
# thermal expansion data, so only the cell at 25C. Settings:
# - 80 Ry: the SG15 potentials are optimised up to wave vectors of 8.6 (S)
#   and 8.0 (Zn) 1/bohr, i.e. 75 and 64 Ry, and Zn needs 80 Ry for converged
#   stress (docs/tools.md).
# - k-points 6x6x6 (unshifted): an insulator (gap about 2 eV in PBE), whose
#   force constants converge quickly with the k-points.
# - q-points 6x6x6 (16 irreducible), which hold X and L, where the TA
#   branches are flat. Direct DFPT runs halfway from Gamma to X and to L
#   (not on the grid) check the Fourier interpolation of the TA branches.
# On four cores about 1.5 hours, estimated from the run of
# materials/Cs_sg229 (one atom, k-points 16x16x16, q-points 6x6x6, about 4
# hours): ph.x uses 1359 k-points summed over the q-points here (direct
# runs included), against 20263 there, but each costs about 5 times as
# much (6 perturbations against 3, 13 occupied bands against about 5, about
# as many plane waves). q-points 8x8x8 would take about 3 hours. Writes
# output/dfpt_fc.tar.xz (force constants of q2r with and without the dipole
# part, SCF input), output/vdos_dfpt.txt (VDOS per element, as
# scripts/phonons.py writes for phonondb) and output/dft.json (settings,
# pressure, Born charges, dielectric tensor, msd and mean energies, direct
# checks).

import json
import os
import pathlib
import re
import subprocess
import tarfile
import tempfile

import numpy as np

from ncdataprep import matutils, phonons, qe, tools

KGRID, QGRID, ECUT = ( 6, 6, 6 ), ( 6, 6, 6 ), 80.0
A = 5.4093
MASSES = { 'Zn' : 65.396, 'S' : 32.064 }    # as in NCrystal
SITES = { 'Zn' : ( 0, 0, 0 ), 'S' : ( 0.25, 0.25, 0.25 ) }
# Direct checks, in fractional coordinates of the reciprocal primitive cell:
# halfway from Gamma to X and to L.
CHECKS = { 'GX' : ( 0.25, 0.25, 0.0 ), 'GL' : ( 0.25, 0.25, 0.25 ) }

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

def phonopy_of( d, qgrid ):
    # Phonopy object from a directory with the files of output/dfpt_fc.tar.xz:
    # force constants on a supercell of the q-grid (with the dipole part),
    # Born charges and dielectric tensor for phonopy's non-analytic
    # correction. Returns it and the PH_Q2R object with the Born charges.
    import phonopy
    from phonopy.interface.qe import PH_Q2R, read_pwscf
    from phonopy.physical_units import get_physical_units
    from phonopy.structure.atoms import PhonopyAtoms
    d = pathlib.Path( d )
    uc, _ = read_pwscf( str( d / 'scf.in' ) )
    nac = PH_Q2R( str( d / 'x.fc' ) )
    nac.run( uc )
    fc = PH_Q2R( str( d / 'x_nonac.fc' ) )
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

def load( qgrid = None ):
    # Phonopy object and PH_Q2R object of output/dfpt_fc.tar.xz, by default
    # with the q-grid of output/dft.json (for scripts/produce.py and
    # scripts/plots.py).
    out = matutils.subdir( 'output' )
    if qgrid is None:
        qgrid = json.loads( ( out / 'dft.json' ).read_text() )['dft']['qgrid']
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open( out / 'dfpt_fc.tar.xz' ) as t:
            t.extractall( d, filter = 'data' )
        return phonopy_of( d, qgrid )

def direct( r, ph, name, f ):
    # Frequencies (THz) at q (fractional coordinates of the reciprocal cell)
    # from a direct DFPT run (in the directory of the run on the q-grid) and
    # interpolated from the force constants. q of ph.x is cartesian, in
    # units of 2pi/alat (alat: the length of the first cell vector).
    xq = np.asarray( f ) @ np.linalg.inv( r.cell ).T \
        * np.linalg.norm( r.cell[0] )
    r._exe( 'ph.x', f"phonons at {name}\n&inputph\n  prefix = 'x'\n"
            "  outdir = './tmp'\n  tr2_ph = 1e-16\n"
            f"  fildyn = '{name}.dyn'\n/\n"
            + ' '.join( f'{x:.10f}' for x in xq ) + '\n', f'ph_{name}' )
    out = ( r.dir / f'ph_{name}.out' ).read_text()
    dfpt = sorted( float( v ) for v in
                   re.findall( r'freq \(\s*\d+\) =\s*(\S+) \[THz\]', out ) )
    ph.run_qpoints( [ list( f ) ] )
    return { 'q' : list( f ), 'direct_thz' : [ round( v, 4 ) for v in dfpt ],
             'interpolated_thz' : [ round( float( v ), 4 ) for v in
                                    sorted( ph.qpoints.frequencies[0] ) ] }

def main():
    inp = matutils.subdir( 'input' )
    r = qe.Run( 'ZnS_sg216_Sphalerite', nprocs = 4,
                cell = 0.5 * A * np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ],
                                             [ 1, 1, 0 ] ] ),
                pseudos = { el : ( m, inp / f'{el}_ONCV_PBE-1.2.upf' )
                            for el, m in MASSES.items() },
                atoms = [ ( 'Zn', 0.0, 0.0, 0.0 ),
                          ( 'S', 0.25, 0.25, 0.25 ) ],
                kpts = KGRID, system = { 'ecutwfc' : ECUT } )
    r.dfpt( QGRID )
    q2r_without_nac( r.dir )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f, n in ( ( 'x.fc', 'x.fc' ), ( 'nonac/x.fc', 'x_nonac.fc' ),
                      ( 'scf.in', 'scf.in' ) ):
            t.add( r.dir / f, arcname = n )
    scf = ( r.dir / 'scf.out' ).read_text()
    res = { 'dft' : {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'PBE',
        'pseudopotentials' : 'Zn_ONCV_PBE-1.2.upf, S_ONCV_PBE-1.2.upf (SG15)',
        'ecutwfc_ry' : ECUT, 'kgrid' : list( KGRID ),
        'qgrid' : list( QGRID ), 'cell_aa' : A } }
    res['pressure_kbar'] = float( re.findall( r'P= *(\S+)', scf )[-1] )
    ph, nac = load( QGRID )
    res['epsilon_inf'] = np.round( nac.epsilon, 4 ).tolist()
    res['born'] = np.round( nac.borns, 4 ).tolist()
    res['checks'] = { k : direct( r, ph, k, f ) for k, f in CHECKS.items() }
    a = phonons.analyse( ph, temperature = 293.0, sites = SITES,
                         cell = A * np.eye( 3 ) )
    for k in [ k for k in a['curves'] if '[' in k ]:
        del a['curves'][k]
    for s in a['sites'].values():
        del s['axes']
    phonons.write_curves( out / 'vdos_dfpt.txt', a,
                          'ZnS, own DFPT (Quantum ESPRESSO, PBE) at '
                          f'a={A}Aa' )
    del a['curves']
    res.update( a )
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
