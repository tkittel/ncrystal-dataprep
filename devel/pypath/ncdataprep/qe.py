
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


"""Phonons with Quantum ESPRESSO (DFPT). The programs (pw.x, ph.x, q2r.x,
mpirun) are taken from the tools environment (see tools.env and
docs/tools.md). Scripts using them record it with record_versions(...,
tools=True)."""

import os
import pathlib
import re
import shutil
import subprocess

import numpy as np

from . import paths, tools

BOHR = 0.529177210903 # Aa
RY2EV = 13.605693122994

def _exe( prog ):
    d = tools.env() / 'bin'
    if not ( d / prog ).is_file():
        raise SystemExit( f'{d / prog} not found (run "ncdataprep tools")' )
    return str( d / prog )

class Run:
    # A calculation in build/qe/<name>/ (git-ignored), with pseudopotentials
    # given as {element:(mass,path)}. Structure: cell vectors (rows, Aa) and
    # atoms [(element,x,y,z)] in fractional coordinates. Other parameters go
    # into the &system namelist. Resumes an interrupted run: steps already
    # done with the same input are skipped until one has to run, and ph.x
    # continues where it stopped.

    def __init__( self, name, *, pseudos, cell, atoms, system = None, kpts,
                  nprocs = None ):
        self.dir = paths.build / 'qe' / name
        if self.dir.exists() and any(
                not ( self.dir / f'{el}.upf' ).is_file()
                or ( self.dir / f'{el}.upf' ).read_bytes()
                != pathlib.Path( p ).read_bytes()
                for el, ( _, p ) in pseudos.items() ):
            shutil.rmtree( self.dir )
        self.dir.mkdir( parents = True, exist_ok = True )
        for el, ( _, p ) in pseudos.items():
            shutil.copyfile( p, self.dir / f'{el}.upf' )
        self._resume = True
        self.pseudos, self.atoms, self.kpts = pseudos, atoms, kpts
        self.cell = np.asarray( cell, dtype = float )
        self.system = system or {}
        self.nprocs = nprocs or os.cpu_count()
        self.version = None
        tools.check_fresh()

    def _exe( self, prog, inp, name ):
        fin, fout = self.dir / f'{name}.in', self.dir / f'{name}.out'
        same = self._resume and fin.is_file() and fin.read_text() == inp
        done = same and fout.is_file() and 'JOB DONE' in fout.read_text()
        if done:
            return self._parse_version( fout.read_text() )
        self._resume = False
        fin.write_text( inp )
        if same and prog == 'ph.x' and fout.is_file():
            inp = inp.replace( '&inputph\n', '&inputph\n  recover = .true.\n' )
            ( self.dir / f'{name}_recover.in' ).write_text( inp )
            fin = self.dir / f'{name}_recover.in'
        cmd = [ _exe( prog ), '-in', fin.name ]
        if self.nprocs > 1:
            cmd = [ _exe( 'mpirun' ), '--allow-run-as-root', '-np',
                    str( self.nprocs ), *cmd ]
        with ( self.dir / f'{name}.out' ).open( 'w' ) as fh:
            subprocess.run( cmd, cwd = self.dir, stdout = fh, check = True,
                            stderr = subprocess.STDOUT,
                            env = dict( os.environ, OMP_NUM_THREADS = '1' ) )
        out = fout.read_text()
        if prog == 'ph.x' and 'JOB DONE' in out:
            # Scratch of ph.x, needed only to recover an interrupted run (the
            # results are in the dynamical matrix files). The SCF data stay
            # for further ph.x runs.
            shutil.rmtree( self.dir / 'tmp' / '_ph0', ignore_errors = True )
        return self._parse_version( out )

    def _parse_version( self, out ):
        m = re.search( r'Program PWSCF v\.(\S+)', out )
        if m:
            self.version = m.group(1)
        return out

    def _pw_input( self, calculation ):
        sysp = { 'ibrav' : 0, 'nat' : len( self.atoms ),
                 'ntyp' : len( self.pseudos ), **self.system }
        nl = '\n'.join( f'  {k} = {v!r}' for k, v in sysp.items() )
        species = '\n'.join( f'  {el} {m} {el}.upf'
                             for el, ( m, _ ) in self.pseudos.items() )
        cell = '\n'.join( '  ' + ' '.join( f'{x:.12f}' for x in v )
                          for v in self.cell )
        pos = '\n'.join( f'  {el} {x!r} {y!r} {z!r}'
                         for el, x, y, z in self.atoms )
        k = ' '.join( str( n ) for n in self.kpts )
        return ( f"&control\n  calculation = '{calculation}'\n"
                 f"  prefix = 'x'\n  outdir = './tmp'\n  pseudo_dir = './'\n"
                 f"  tprnfor = .true.\n  tstress = .true.\n/\n"
                 f"&system\n{nl}\n/\n&electrons\n  conv_thr = 1e-12\n/\n"
                 f"&ions\n/\n&cell\n  press_conv_thr = 0.1\n/\n"
                 f"ATOMIC_SPECIES\n{species}\n"
                 f"CELL_PARAMETERS angstrom\n{cell}\n"
                 f"ATOMIC_POSITIONS crystal\n{pos}\n"
                 f"K_POINTS automatic\n  {k} 0 0 0\n" )

    def relax( self ):
        # Relaxes the cell (vc-relax, which keeps the symmetry) and atoms, and
        # updates the cell. Returns the relaxed cell vectors (Aa).
        out = self._exe( 'pw.x', self._pw_input( 'vc-relax' ), 'relax' )
        fin = out[ out.rindex( 'Begin final coordinates' ): ]
        m = re.search( r'CELL_PARAMETERS \(angstrom\)\s*\n((?:.*\n){3})',
                       fin )
        self.cell = np.array( [ [ float( x ) for x in line.split() ]
                                for line in m.group(1).splitlines() ] )
        return self.cell

    def relax_atoms( self ):
        # Relaxes the atoms at a fixed cell (relax) and updates them. Returns
        # the pressure (kbar) of the final structure.
        inp = self._pw_input( 'relax' ).replace(
            '&cell\n  press_conv_thr = 0.1\n/\n', '' )
        out = self._exe( 'pw.x', inp, 'relax' )
        fin = out[ out.rindex( 'Begin final coordinates' ): ]
        n = len( self.atoms )
        m = re.search( r'ATOMIC_POSITIONS \(crystal\)\s*\n((?:.*\n){'
                       + str( n ) + '})', fin )
        self.atoms = [ ( s[0], *( float( x ) for x in s[1:4] ) ) for s in
                       ( line.split() for line in m.group(1).splitlines() ) ]
        return float( re.findall( r'P= *(\S+)', out )[-1] )

    def dfpt( self, qgrid ):
        # SCF, DFPT on a q-grid, and real space force constants (x.fc).
        self._exe( 'pw.x', self._pw_input( 'scf' ), 'scf' )
        nq = ' '.join( f'nq{i+1} = {n}' for i, n in enumerate( qgrid ) )
        self._exe( 'ph.x', f"phonons\n&inputph\n  prefix = 'x'\n"
                   f"  outdir = './tmp'\n  tr2_ph = 1e-16\n  ldisp = .true.\n"
                   f"  {nq}\n  fildyn = 'x.dyn'\n/\n", 'ph' )
        self._exe( 'q2r.x', "&input\n  fildyn = 'x.dyn'\n  zasr = 'crystal'\n"
                   "  flfrc = 'x.fc'\n/\n", 'q2r' )
        return self.dir / 'x.fc'

def phonopy_from_fc( rundir, qgrid ):
    # A phonopy object with the force constants of a finished Run (by its
    # directory), on a supercell of the q-grid, for phonons.analyse. Lengths
    # in Aa and force constants in eV/Aa^2 (phonopy's default units). Only for
    # metals and other cases without Born charges.
    import phonopy
    from phonopy.interface.qe import PH_Q2R, read_pwscf
    from phonopy.structure.atoms import PhonopyAtoms
    rundir = pathlib.Path( rundir )
    cell, _ = read_pwscf( str( rundir / 'scf.in' ) )
    q2r = PH_Q2R( str( rundir / 'x.fc' ) )
    q2r.run( cell )
    if q2r.borns is not None:
        raise SystemExit( 'Born charges in force constants: not supported' )
    uc = PhonopyAtoms( symbols = cell.symbols, masses = cell.masses,
                       cell = cell.cell * BOHR,
                       scaled_positions = cell.scaled_positions )
    ph = phonopy.Phonopy( uc, supercell_matrix = list( qgrid ),
                          primitive_matrix = 'P', log_level = 0 )
    ph.force_constants = q2r.fc * ( RY2EV / BOHR**2 )
    ph.symmetrize_force_constants()
    return ph
