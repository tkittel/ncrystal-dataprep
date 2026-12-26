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

# Writes results/Pb_sg225.ncmat: the cell of Wyckoff (1963, COD 9008477)
# and the VDOS curve of the file of NCrystal 4.4.6 (digitised from Gilat
# 1965), with an updated header. Also output/, for comparisons: the
# proposed file (Pb_sg225.ncmat), with the VDOS of force constants fitted
# to the phonon frequencies of Stedman et al. (1967) at 80K
# (scripts/fit.py), its energies scaled to the measured entropy at
# 298.15K, the same VDOS unscaled (Pb_sg225_80k.ncmat), scaled to the
# msd at 293K recommended by Butt et al. (1988) (Pb_sg225_butt.ncmat), and
# the VDOS of the force constants of Gilat (1965) (Pb_sg225_gilat.ncmat),
# and a copy of results/Pb_sg225.ncmat (Pb_sg225_digitised.ncmat).

import csv
import functools
import json
import textwrap

import bvk
import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils

fn = 'Pb_sg225.ncmat'
a = 4.9505
mass = 207.2

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended B of Pb at 293K, 2.42(7) Aa^2.
butt_B, butt_dB = 2.42, 0.07

# E. J. Lisher, Acta Cryst. A32 (1976) 506, Table 1: B of Pb measured by
# neutron powder diffraction from 296 to 550K (+-0.05 Aa^2), the column
# corrected for thermal diffuse scattering by the anisotropic method of
# Walker and Chipman (1972), which Lisher uses for his analysis.
lisher_col, lisher_dB = 'B_aWC', 0.05

structure = """
Lead (Pb, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 600K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008477
   https://www.crystallography.net/cod/9008477.html

That entry (also AMCSD 0011154) has a=4.9505Aa. Entry 9012004 (Straumanis
1949) has a=4.95004Aa at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012004.html
   https://www.materialsproject.org/materials/mp-20483

{dynamics}
The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

ref_stedman = """\
   "Phonon-frequency distributions and heat capacities of aluminum and
    lead"
   R. Stedman, L. Almqvist and G. Nilsson, Phys. Rev. 162 (1967) 549
   https://doi.org/10.1103/PhysRev.162.549"""

ref_gilat = """\
   "Phonon density states in lead"
   G. Gilat, Solid State Commun. 3 (1965) 101
   https://doi.org/10.1016/0038-1098(65)90232-2"""

ref_butt = """N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst.
A44 (1988) 396, https://doi.org/10.1107/S0108767387011929"""

ref_lisher = """E. J. Lisher, Acta Cryst. A32 (1976) 506,
https://doi.org/10.1107/S0567739476001101"""

ref_janaf = 'NIST-JANAF, table Pb-002, https://doi.org/10.18434/T42S31'

fit_text = f"""
The VDOS curve was calculated for NCrystal from the force constants of a
Born-von Karman model with 12 neighbour shells, fitted to the phonon
frequencies of lead at 80K of Table I of:

{ref_stedman}

(measured by inelastic neutron scattering on single crystals, Phys. Rev.
162 (1967) 545, and interpolated by them over the zone). The model is
within {{rms}}% (rms) of their 435 frequencies.
"""

dyn_proposed = fit_text + f"""
The phonons of lead soften on heating. The energies of the curve are
scaled by {{scale}} so that its entropy at 298.15K matches that of
{ref_janaf} (with the electronic part of [1] removed), which the heat
capacities measured from 4 to 298K compiled in [1] give within 0.2%. The
frequency shifts measured in [1] give a mean softening of 2.6% from 80 to
300K.

The mean squared displacement at 296K is {{msd}}Aa^2, {{dlis}}% below the
{{mlis}}Aa^2 measured by neutron powder diffraction ({ref_lisher}). At
293K it is {{msd293}}Aa^2, {{dbutt}}% below the {{mbutt}}Aa^2 recommended by
{ref_butt}, an average of that measurement and three X-ray studies. Above
room temperature
the measured displacement rises faster than any VDOS curve allows, as lead is
strongly anharmonic: it is {{d396}}% above this curve at 396K and {{d550}}% at
550K. The heat capacity of this curve is {{c10}}% above the measured one
at 10K, as the phonons are stiffer at low temperatures.

References:
 [1]: R. Stedman, L. Almqvist and G. Nilsson, Phys. Rev. 162 (1967) 549
"""

dyn_80k = fit_text + f"""
The curve describes the phonons at 80K. The mean squared displacement
at 296K is {{msd}}Aa^2, {{dlis}}% below the {{mlis}}Aa^2 measured by neutron
powder diffraction ({ref_lisher}).
"""

dyn_butt = fit_text + f"""
The energies of the curve are scaled by {{scale}} so that the mean squared
displacement at 293K is the {{mbutt}}Aa^2 recommended by {ref_butt}. At
296K it is then {{dlis}}% above the {{mlis}}Aa^2 measured by neutron powder
diffraction ({ref_lisher}), and its entropy at 298.15K is {{sbutt}}% above
that of {ref_janaf}.
"""

dyn_gilat = f"""
The VDOS curve was calculated for NCrystal from the force constants of
the Born-von Karman model with eight neighbour shells, Table 1 of:

{ref_gilat}

fitted to the phonon dispersion measured at 100K by B. N. Brockhouse et
al. (Phys. Rev. 128 (1962) 1099). Its frequencies are {{rms}}% (rms) from
those at 80K of Stedman et al. (Phys. Rev. 162 (1967) 549, Table I),
{{mean}}% higher on average. The mean squared displacement at 293K is
{{msd}}Aa^2.
"""

dyn_old = f"""
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 1 of:

{ref_gilat}

a calculation with the force constants of a Born-von Karman model with
eight neighbour shells, fitted to the phonon dispersion measured at 100K
by B. N. Brockhouse et al. (Phys. Rev. 128 (1962) 1099). Its mean phonon
energy is {{mean}}% above that of force constants fitted to the frequencies
measured at 80K by R. Stedman et al. (Phys. Rev. 162 (1967) 545 and 549).
The mean squared displacement at 296K is {{msd}}Aa^2, {{dlis}}% below the
{{mlis}}Aa^2 measured by neutron powder diffraction ({ref_lisher}).
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Pb', 0, 0, 0 ) ] )
    return comp

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def lisher():
    # T (K) and B (Aa^2) of Table 1 of Lisher (1976), column lisher_col.
    rows = table( 'lisher1976_table1.csv' )
    return ( np.array( [ float( r['T'] ) for r in rows ] ),
             np.array( [ float( r[lisher_col] ) for r in rows ] ) )

def fc():
    # Results of scripts/fit.py.
    return json.loads( ( matutils.subdir( 'output' ) / 'stedman_fc.json'
                         ).read_text() )

def gilat_shells():
    # Force constant matrices (N/m) of Table 1 of Gilat (1965).
    out = {}
    for r in table( 'gilat1965_table1.csv' ):
        pos = tuple( int( x ) for x in
                     r['position'].split( '(' )[1].rstrip( ')' ).split( ',' ) )
        comp = r['symbol'].split( '<' )[1].rstrip( '>' ).replace(
            ',', '' ).replace( ' ', '' )
        out.setdefault( pos, {} )[ { 'zx' : 'xz' }.get( comp, comp ) ] = (
            1e-3 * float( r['value'] ) )
    return [ bvk.shell( p, **c ) for p, c in out.items() ]

def shells( key ):
    # Force constants of a model: 'stedman' (fitted at 80K) or 'gilat'.
    if key == 'gilat':
        return gilat_shells()
    return [ ( np.array( s['r'], dtype = float ),
               np.array( s['phi_N_per_m'] ) ) for s in fc()['shells'] ]

@functools.cache
def model( key, n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 is enough for
    # sums such as the msd, the curves of the data files use 128 against the
    # noise of the histogram).
    return bvk.mesh_energies( shells( key ), mass, 'fcc', n, n // 8, 4 )

@functools.cache
def curve( key ):
    # VDOS curve (E in eV, density) of a model for the data files.
    return bvk.curve( model( key, 128 ) )

def electronic_entropy( T ):
    # Electronic entropy (J/(K mol)) at T, from the electronic heat capacity
    # Ce of Table III of Stedman et al. (linear between its rows, and to 0
    # at 0K).
    rows = table( 'stedman1967_table3.csv' )
    tc = np.array( [ 0.0 ] + [ float( r['T'] ) for r in rows if r['Ce'] ] )
    ce = np.array( [ 0.0 ] + [ float( r['Ce'] ) for r in rows if r['Ce'] ] )
    t = np.linspace( 1e-3, T, 20001 )
    return np.trapezoid( np.interp( t, tc, ce ) / t, t )

def janaf_s( T ):
    t, _, s = compare.janaf( 'Pb-002' )
    return float( s[ np.argmin( abs( t - T ) ) ] )

def msd( E, g, T = 293.15 ):
    # msd (Aa^2) of a VDOS curve (E in eV from the first point) at T.
    c = composer( '' )
    c.set_dyninfo_vdos( 'Pb', ( E[0], E[-1] ), g )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={T}K'
                                 ).info.atominfos[0].msd

def scale_entropy():
    # Factor on the energies of the curve fitted at 80K which gives the
    # measured entropy (NIST-JANAF, electronic part removed) at 298.15K,
    # rounded to 0.001.
    E, g = compare.full_curve( *egrid( curve( 'stedman' ) ) )
    s = janaf_s( 298.15 ) - electronic_entropy( 298.15 )
    return round( float( np.exp( compare.softening( E, g, [ 298.15 ],
                                                    [ s ] )[0] ) ), 3 )

def scale_butt():
    # Factor on the energies of the curve fitted at 80K which gives the msd
    # at 293K of Butt et al., rounded to 0.001.
    E, g = curve( 'stedman' )
    m = butt_B / ( 8 * np.pi**2 )
    return round( brentq( lambda x : msd( x * E, g, 293 ) - m, 0.8, 1.1 ), 3 )

def egrid( c ):
    E, g = c
    return ( E[0], E[-1] ), g

def fill( text ):
    # Paragraphs refilled to 74 columns, except indented ones (references).
    return '\n\n'.join( p if p.startswith( ( ' ', 'References' ) )
                        else textwrap.fill( p, 74 )
                        for p in text.strip( '\n' ).split( '\n\n' ) )

def write( dyn, name, set_dyn, where = 'output', **kw ):
    # A data file with the dynamics text dyn (formatted with kw).
    c = composer( structure.format( dynamics = fill( dyn.format( **kw ) )
                                    + '\n' ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = where )

def vdos( c, s = 1.0 ):
    E, g = c
    return lambda comp: comp.set_dyninfo_vdos( 'Pb', ( s * E[0], s * E[-1] ),
                                               g )

# Numbers quoted in the headers (printed by scripts/plots.py): msd at 296K
# (Aa^2, at 293K for the force constants of Gilat, and msd293), its
# difference to Lisher (%, below or above as the text says), the curve
# below Butt et al. at 293K (%), Lisher above the curve at 396 and 550K
# (%), rms and mean deviation of the frequencies from Table I of Stedman et
# al. (%, for the old curve the mean phonon energy against the fit at 80K),
# entropy at 298.15K above NIST-JANAF (%) when scaled to Butt et al.,
# heat capacity at 10K against the measured one (%).
quoted = { 'proposed' : { 'msd' : '0.0275', 'dlis' : '1.9',
                          'msd293' : '0.0272', 'dbutt' : '11',
                          'd396' : '14', 'd550' : '44', 'c10' : '17' },
           '80k' : { 'msd' : '0.0257', 'dlis' : '8' },
           'butt' : { 'dlis' : '10', 'sbutt' : '2.3' },
           'gilat' : { 'msd' : '0.0233', 'rms' : '8.1', 'mean' : '3.0' },
           'old' : { 'msd' : '0.0239', 'dlis' : '15', 'mean' : '4' } }

def main():
    mbutt = f'{butt_B / ( 8 * np.pi**2 ):.4f}'
    T, B = lisher()
    mlis = ( f'{B[T == 296][0] / ( 8 * np.pi**2 ):.4f}'
             f'({round( 1e4 * lisher_dB / ( 8 * np.pi**2 ) )})' )
    rms = f"{100 * fc()['fit']['rms']:.1f}"
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    for name, where in ( ( fn, 'results' ), ( fn.replace(
            '.ncmat', '_digitised.ncmat' ), 'output' ) ):
        write( dyn_old, name, lambda c: c.set_dyninfo_vdos(
            'Pb', di.vdosOrigEgrid(), list( di.vdosOrigDensity() ) ),
               where = where, mbutt = mbutt, mlis = mlis,
               **quoted['old'] )
    se, sb = scale_entropy(), scale_butt()
    print( f'scale factors: entropy {se}, Butt et al. {sb}' )
    write( dyn_proposed, fn, vdos( curve( 'stedman' ), se ), rms = rms,
           scale = se, mbutt = mbutt, mlis = mlis, **quoted['proposed'] )
    write( dyn_80k, fn.replace( '.ncmat', '_80k.ncmat' ),
           vdos( curve( 'stedman' ) ), rms = rms, mlis = mlis,
           **quoted['80k'] )
    write( dyn_butt, fn.replace( '.ncmat', '_butt.ncmat' ),
           vdos( curve( 'stedman' ), sb ), rms = rms, scale = sb,
           mbutt = mbutt, mlis = mlis, **quoted['butt'] )
    write( dyn_gilat, fn.replace( '.ncmat', '_gilat.ncmat' ),
           vdos( curve( 'gilat' ) ), **quoted['gilat'] )

if __name__ == '__main__':
    main()
