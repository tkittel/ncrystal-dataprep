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


# Harmonic phonons of hcp and fcc cobalt from universal machine-learned
# potentials, with phonopy (finite displacements of 0.01 Aa, plus and
# minus). Phonons at the measured cells (Taylor and Floyd 1950, COD 9010967
# and 9010968), and also at the cell the potential relaxes to (symmetry
# kept), to see how the volume changes them. Writes output/mlip_<model>/
# with phonopy_params_<structure>.yaml.xz (forces included) and result.json
# (cells, stresses, energies, magnetic moments where the model gives them).
#
# Usage (in a Python environment with the model, phonopy and ase, see
# README.md):
#   mlip.py <model>
# Models: mace-mp-0, mace-mpa-0, mace-omat-0, chgnet, sevennet-0,
# sevennet-ompa, sevennet-omat, mattersim-5m.

import contextlib
import json
import lzma
import os
import pathlib
import sys
import time

os.environ.setdefault( 'OMP_NUM_THREADS', '1' )

import numpy as np

# Measured cells (Aa): hcp COD 9010967, fcc COD 9010968.
hcp_ac = ( 2.5074, 4.0699 )
fcc_a = 3.5442
supercells = { 'hcp' : ( 4, 4, 3 ), 'fcc' : ( 3, 3, 3 ) }

def calculator( model ):
    import torch
    torch.set_num_threads( 1 )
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

def structure( kind, scale = 1.0 ):
    from ase.build import bulk
    if kind == 'hcp':
        a, c = hcp_ac
        return bulk( 'Co', 'hcp', a = a * scale, c = c * scale )
    return bulk( 'Co', 'fcc', a = fcc_a * scale, cubic = True )

def relaxed( at, calc ):
    # The cell the potential relaxes to, with the symmetry kept (for hcp,
    # a and c free).
    from ase.constraints import FixSymmetry
    from ase.filters import FrechetCellFilter
    from ase.optimize import BFGS
    at = at.copy()
    at.calc = calc
    at.set_constraint( FixSymmetry( at, symprec = 1e-4 ) )
    opt = BFGS( FrechetCellFilter( at ), logfile = None )
    opt.run( fmax = 1e-5, steps = 500 )
    at.set_constraint()
    return at

def phonons( at, calc, sc, fn ):
    from ase import Atoms
    from phonopy import Phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    unit = PhonopyAtoms( symbols = at.get_chemical_symbols(),
                         cell = at.cell[:], scaled_positions =
                         at.get_scaled_positions() )
    ph = Phonopy( unit, supercell_matrix = np.diag( sc ),
                  primitive_matrix = 'auto' )
    ph.generate_displacements( distance = 0.01, is_plusminus = True )
    forces = []
    for s in ph.supercells_with_displacements:
        a = Atoms( s.symbols, cell = s.cell, scaled_positions =
                   s.scaled_positions, pbc = True )
        a.calc = calc
        f = a.get_forces()
        forces.append( f - f.mean( axis = 0 ) )
    ph.forces = np.array( forces )
    ph.produce_force_constants()
    ph.symmetrize_force_constants()
    ph.save( fn, settings = { 'force_sets' : True,
                              'force_constants' : False,
                              'born_effective_charge' : False,
                              'dielectric_constant' : False } )
    raw = fn.read_bytes()
    fn.with_suffix( '.yaml.xz' ).write_bytes( lzma.compress( raw ) )
    fn.unlink()
    return len( forces )

def state( at, calc ):
    at = at.copy()
    at.calc = calc
    n = len( at )
    out = { 'cell' : at.cell.cellpar().round( 6 ).tolist(),
            'volume_per_atom' : round( float( at.get_volume() ) / n, 5 ),
            'energy_per_atom' : round( float( at.get_potential_energy() )
                                       / n, 6 ),
            'stress_GPa' : ( at.get_stress() / 0.006241509 ).round( 3 )
            .astype( float ).tolist() }
    res = getattr( calc, 'results', {} )
    if 'magmoms' in res:
        out['magmoms'] = np.asarray( res['magmoms'], dtype = float ).round(
            3 ).tolist()
    return out

def main():
    model = sys.argv[1]
    out = pathlib.Path( __file__ ).resolve().parent.parent / 'output' \
        / f'mlip_{model}'
    out.mkdir( parents = True, exist_ok = True )
    import phonopy
    t0 = time.process_time()
    calc = calculator( model )
    res = { 'model' : model, 'supercells' : supercells, 'structures' : {},
            'versions' : { 'phonopy' : phonopy.__version__ } }
    for kind in ( 'hcp', 'fcc' ):
        at = structure( kind )
        rel = relaxed( at, calc )
        r = { 'measured' : state( at, calc ), 'relaxed' : state( rel, calc ) }
        r['energy_volume'] = [ ( round( s, 3 ), *(
            state( structure( kind, s ), calc )[k] for k in
            ( 'volume_per_atom', 'energy_per_atom' ) ) )
                               for s in np.arange( 0.96, 1.021, 0.01 ) ]
        for tag, a in ( ( 'measured', at ), ( 'relaxed', rel ) ):
            r[tag]['n_displacements'] = phonons(
                a, calc, supercells[kind],
                out / f'phonopy_params_{kind}_{tag}.yaml' )
        res['structures'][kind] = r
    res['cpu_seconds'] = round( time.process_time() - t0 )
    import importlib.metadata as md
    for p in ( 'torch', 'ase', 'mace-torch', 'chgnet', 'sevenn',
               'mattersim' ):
        with contextlib.suppress( md.PackageNotFoundError ):
            res['versions'][p] = md.version( p )
    ( out / 'result.json' ).write_text( json.dumps( res, indent = 1 )
                                        + '\n' )
    print( json.dumps( { k : res['structures'][k]['relaxed']
                         for k in res['structures'] }, indent = 1 ) )
    print( f'{res["cpu_seconds"]} s CPU' )

if __name__ == '__main__':
    main()
