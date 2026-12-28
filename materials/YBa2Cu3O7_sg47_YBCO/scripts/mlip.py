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


# Harmonic phonons of YBa2Cu3O7 from a universal machine-learned potential:
# the cell of Williams et al. 1988 (neutron and X-ray powder, 297K) kept
# fixed, all oxygen sites full, the positions relaxed under the symmetry of
# Pmmm, then finite displacements (0.01 Aa) in a supercell with phonopy.
# Writes output/mlip_<model>[_<supercell>]/ with phonopy_params.yaml.xz
# (forces included), the relaxed positions and the zone-centre modes with
# their irreducible representations.
#
# Usage (in a Python environment with the model, phonopy and ase):
#   mlip.py <model> [supercell, default 4x4x1]

import contextlib
import json
import lzma
import os
import pathlib
import sys
import time

os.environ.setdefault( 'OMP_NUM_THREADS', '4' )

import numpy as np

# Williams et al. 1988 (297K, YBa2Cu3O6.91), Pmmm. Their O(1) is the chain
# O, O(4) the apical O.
cell = ( 3.82030, 3.88548, 11.68349 )
sites = { 'Y' : ( 0.5, 0.5, 0.5 ), 'Ba' : ( 0.5, 0.5, 0.18393 ),
          'Cu1' : ( 0.0, 0.0, 0.0 ), 'Cu2' : ( 0.0, 0.0, 0.35501 ),
          'O1' : ( 0.0, 0.5, 0.0 ), 'O2' : ( 0.5, 0.0, 0.37819 ),
          'O3' : ( 0.0, 0.5, 0.37693 ), 'O4' : ( 0.0, 0.0, 0.15840 ) }

def calculator( model ):
    import torch
    torch.set_num_threads( 4 )
    if model.startswith( 'mace-' ):
        from mace.calculators import mace_mp
        name = { 'mace-mp-0' : 'medium', 'mace-mpa-0' : 'medium-mpa-0',
                 'mace-omat-0' : 'medium-omat-0' }[model]
        return mace_mp( model = name, default_dtype = 'float64',
                        device = 'cpu' )
    if model == 'chgnet':
        from chgnet.model import CHGNet
        from chgnet.model.dynamics import CHGNetCalculator
        return CHGNetCalculator( CHGNet.load( model_name = '0.3.0' ),
                                 use_device = 'cpu' )
    if model == 'sevennet-0':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-0', device = 'cpu' )
    if model == 'sevennet-ompa':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-mf-ompa', modal = 'mpa',
                                   device = 'cpu' )
    if model == 'sevennet-omat':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-mf-ompa', modal = 'omat24',
                                   device = 'cpu' )
    if model == 'mattersim-5m':
        from mattersim.forcefield import MatterSimCalculator
        return MatterSimCalculator( load_path = 'MatterSim-v1.0.0-5M.pth',
                                    device = 'cpu' )
    raise SystemExit( f'unknown model {model}' )

def structure():
    from ase.spacegroup import crystal
    labels = list( sites )
    at = crystal( [ lbl.rstrip( '1234' ) for lbl in labels ],
                  [ sites[lbl] for lbl in labels ], spacegroup = 47,
                  cellpar = [ *cell, 90, 90, 90 ] )
    assert len( at ) == 13
    return at

def relax( at, calc ):
    from ase.constraints import FixSymmetry
    from ase.optimize import BFGS
    at = at.copy()
    at.calc = calc
    at.set_constraint( FixSymmetry( at, symprec = 1e-4 ) )
    f0 = np.abs( at.get_forces() ).max()
    opt = BFGS( at, logfile = None )
    opt.run( fmax = 2e-5, steps = 2000 )
    f1 = np.abs( at.get_forces() ).max()
    at.set_constraint()
    return at, float( f0 ), float( f1 ), opt.nsteps

def main():
    model = sys.argv[1]
    sc = [ int( x ) for x in ( sys.argv[2] if len( sys.argv ) > 2
                               else '4x4x1' ).split( 'x' ) ]
    tag = model + ( '' if sc == [ 4, 4, 1 ] else '_' + 'x'.join(
        str( x ) for x in sc ) )
    out = pathlib.Path( __file__ ).resolve().parent.parent / 'output' \
        / f'mlip_{tag}'
    out.mkdir( parents = True, exist_ok = True )
    import phonopy
    from phonopy import Phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    t0 = time.process_time()
    calc = calculator( model )
    at, f0, f1, nsteps = relax( structure(), calc )
    unit = PhonopyAtoms( symbols = at.get_chemical_symbols(),
                         cell = at.cell[:], scaled_positions =
                         at.get_scaled_positions() )
    ph = Phonopy( unit, supercell_matrix = np.diag( sc ),
                  primitive_matrix = None )
    ph.generate_displacements( distance = 0.01, is_plusminus = True )
    forces = []
    from ase import Atoms
    for s in ph.supercells_with_displacements:
        a = Atoms( s.symbols, cell = s.cell, scaled_positions =
                   s.scaled_positions, pbc = True )
        a.calc = calc
        f = a.get_forces()
        forces.append( f - f.mean( axis = 0 ) )
    ph.forces = np.array( forces )
    ph.produce_force_constants()
    ph.symmetrize_force_constants()
    ph.save( out / 'phonopy_params.yaml', settings = {
        'force_sets' : True, 'force_constants' : False,
        'born_effective_charge' : False, 'dielectric_constant' : False } )
    raw = ( out / 'phonopy_params.yaml' ).read_bytes()
    ( out / 'phonopy_params.yaml.xz' ).write_bytes( lzma.compress( raw ) )
    ( out / 'phonopy_params.yaml' ).unlink()
    ph.set_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-4 )
    modes = []
    irr = ph.irreps
    for deg, lbl in zip( irr.band_indices, irr._ir_labels, strict = True ):
        f = float( irr.frequencies[deg[0]] )
        modes.extend( { 'freq_THz' : round( f, 5 ),
                        'freq_cm1' : round( f * 33.35641, 2 ),
                        'irrep' : lbl } for _ in deg )
    cpu = time.process_time() - t0
    res = { 'model' : model, 'supercell' : sc,
            'cell' : at.cell[:].round( 6 ).tolist(),
            'max_force_start' : f0, 'max_force_relaxed' : f1,
            'relax_steps' : nsteps,
            'stress_GPa' : ( at.get_stress() / 0.006241509 ).round( 3 )
            .tolist(), 'n_displacements' : len( forces ),
            'scaled_positions' : at.get_scaled_positions().round( 6 )
            .tolist(), 'symbols' : at.get_chemical_symbols(),
            'gamma_modes' : modes, 'cpu_seconds' : round( cpu ),
            'versions' : { 'phonopy' : phonopy.__version__ } }
    if hasattr( calc, 'results' ) and 'magmoms' in calc.results:
        res['magmoms'] = np.asarray( calc.results['magmoms'] ).round( 3 )\
            .tolist()
    import importlib.metadata as md
    for p in ( 'torch', 'ase', 'mace-torch', 'chgnet', 'sevenn',
               'mattersim' ):
        with contextlib.suppress( md.PackageNotFoundError ):
            res['versions'][p] = md.version( p )
    ( out / 'result.json' ).write_text( json.dumps( res, indent = 1 )
                                        + '\n' )
    print( f'{model}: max force {f0:.3f} -> {f1:.1e} eV/Aa in {nsteps} '
           f'steps, stress {res["stress_GPa"]} GPa, {len( forces )} '
           f'displacements, {cpu:.0f} s CPU' )
    print( 'lowest Gamma modes (cm-1):', [ ( m['freq_cm1'], m['irrep'] )
                                          for m in modes[:12] ] )

if __name__ == '__main__':
    main()
