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

# Calculations with a machine-learned interatomic potential (MACE), run by
# scripts/mlip.py with the Python of build/tools/mlip (PyTorch, mace-torch,
# ASE, phonopy), not with that of .venv/:
#
#   mlip_run.py CONFIG.json relax|harmonic|md
#
# relax: O position x at the fixed cell. harmonic: phonopy finite
# displacements (harmonic.yaml). md: molecular dynamics at the temperature of
# the config, in chunks (an interrupted run resumes with the next chunk):
# Langevin equilibration, then Nose-Hoover chain (NVT) production, storing
# velocities of every step and positions and forces of snapshots for an
# effective harmonic fit. All results go to the work directory of the config.

import json
import pathlib
import sys

import numpy as np

def setup( cfg ):
    import torch
    torch.set_num_threads( cfg['threads'] )
    from mace.calculators import MACECalculator
    return MACECalculator( model_paths = cfg['model'], device = 'cpu',
                           default_dtype = cfg['dtype'],
                           compile_mode = cfg.get( 'compile_mode' ) )

def unitcell( cfg, x ):
    from ase.spacegroup import crystal
    a, c = cfg['a'], cfg['c']
    return crystal( [ 'Ti', 'O' ], [ ( 0, 0, 0 ), ( x, x, 0 ) ],
                    spacegroup = 136, cellpar = [ a, a, c, 90, 90, 90 ] )

def relax( cfg, calc, wd ):
    from ase.constraints import FixSymmetry
    from ase.optimize import BFGS
    at = unitcell( cfg, cfg['x0'] )
    at.calc = calc
    at.set_constraint( FixSymmetry( at ) )
    BFGS( at, logfile = None ).run( fmax = 1e-5 )
    o = [ i for i, s in enumerate( at.get_chemical_symbols() ) if s == 'O' ]
    xs = at.get_scaled_positions()[o]
    x = float( xs[ np.argmin( np.abs( xs[:, 0] - cfg['x0'] )
                              + np.abs( xs[:, 2] ) ) ][0] )
    stress = ( at.get_stress( voigt = True ) * 160.21766 ).tolist()  # GPa
    ( wd / 'relax.json' ).write_text( json.dumps(
        { 'x' : x, 'stress_GPa' : stress }, indent = 1 ) + '\n' )

def phonopy_unitcell( cfg, x ):
    from phonopy.structure.atoms import PhonopyAtoms
    at = unitcell( cfg, x )
    return PhonopyAtoms( symbols = at.get_chemical_symbols(),
                         cell = at.cell[:], scaled_positions =
                         at.get_scaled_positions() )

def harmonic( cfg, calc, wd ):
    import phonopy
    from ase import Atoms
    x = json.loads( ( wd / 'relax.json' ).read_text() )['x']
    ph = phonopy.Phonopy( phonopy_unitcell( cfg, x ),
                          supercell_matrix = np.diag( cfg['supercell'] ) )
    ph.generate_displacements( distance = 0.01, is_plusminus = True )
    forces = []
    for sc in ph.supercells_with_displacements:
        at = Atoms( sc.symbols, cell = sc.cell, scaled_positions =
                    sc.scaled_positions, pbc = True )
        at.calc = calc
        f = at.get_forces()
        forces.append( f - f.mean( axis = 0 ) )
    ph.forces = np.array( forces )
    ph.save( wd / 'harmonic.yaml', settings = { 'force_constants' : False } )

def md( cfg, calc, wd ):
    from ase import units
    from ase.md.langevin import Langevin
    from ase.md.nose_hoover_chain import NoseHooverChainNVT
    from ase.md.velocitydistribution import (
        MaxwellBoltzmannDistribution,
        Stationary,
    )
    T, dt = cfg['temperature'], cfg['timestep_fs'] * units.fs
    x = json.loads( ( wd.parent / 'relax.json' ).read_text() )['x']
    at = unitcell( cfg, x ).repeat( cfg['supercell'] )
    at.calc = calc
    nchunk = cfg['equil_chunks'] + cfg['prod_chunks']
    done = len( list( wd.glob( 'chunk_*.npz' ) ) )
    if done:
        # The state at the end of the last chunk:
        s = np.load( wd / f'chunk_{done - 1:03d}.npz' )
        at.set_positions( s['positions'] )
        at.set_momenta( s['momenta'] )
    else:
        MaxwellBoltzmannDistribution( at, temperature_K = T,
                                      rng = np.random.default_rng( 1 ) )
        Stationary( at )
    for ic in range( done, nchunk ):
        prod = ic >= cfg['equil_chunks']
        if prod:
            dyn = NoseHooverChainNVT( at, dt, temperature_K = T,
                                      tdamp = cfg['tdamp_fs'] * units.fs )
            if ic > cfg['equil_chunks']:
                dyn._thermostat._eta = s['eta'].copy()
                dyn._thermostat._p_eta = s['p_eta'].copy()
        else:
            dyn = Langevin( at, dt, temperature_K = T,
                            friction = cfg['friction_per_fs'] / units.fs,
                            rng = np.random.default_rng( 100 + ic ) )
        n, ss = cfg['chunk_steps'], cfg['snapshot_stride']
        vel = np.empty( ( n, len( at ), 3 ), dtype = np.float32 )
        temp, epot, econs, snap_pos, snap_f = [], [], [], [], []
        for i in range( n ):
            dyn.run( 1 )
            vel[i] = at.get_velocities() * units.fs  # Aa/fs
            temp.append( at.get_temperature() )
            epot.append( at.get_potential_energy() )
            if prod:
                econs.append( dyn.get_conserved_energy() )
            if ( i + 1 ) % ss == 0:
                snap_pos.append( at.get_positions() )
                snap_f.append( at.get_forces() )
        out = { 'velocities' : vel, 'temperature' : np.array( temp ),
                'epot' : np.array( epot ), 'econs' : np.array( econs ),
                'snap_positions' : np.array( snap_pos ),
                'snap_forces' : np.array( snap_f ),
                'production' : np.array( prod ) }
        s = { 'positions' : at.get_positions(), 'momenta' : at.get_momenta(),
              'eta' : dyn._thermostat._eta if prod else np.zeros( 0 ),
              'p_eta' : dyn._thermostat._p_eta if prod else np.zeros( 0 ) }
        np.savez( wd / 'tmp_chunk.npz', **out, **s )
        ( wd / 'tmp_chunk.npz' ).replace( wd / f'chunk_{ic:03d}.npz' )
        print( f'chunk {ic + 1}/{nchunk} done, T={np.mean( temp ):.1f}K',
               flush = True )

def main():
    cfg = json.loads( pathlib.Path( sys.argv[1] ).read_text() )
    wd = pathlib.Path( cfg['workdir'] )
    wd.mkdir( parents = True, exist_ok = True )
    task = sys.argv[2]
    calc = setup( cfg )
    { 'relax' : relax, 'harmonic' : harmonic, 'md' : md }[task]( cfg, calc,
                                                                 wd )

if __name__ == '__main__':
    main()
