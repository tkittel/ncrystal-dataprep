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

# Writes results/Si_sg227.ncmat: the cell of Wyckoff (1963, COD 9008565) and
# the VDOS curve of the file of NCrystal 4.4.6 (digitised from Liu et al.
# 2014, PBEsol). Also output/, for comparisons: the proposed file
# (Si_sg227.ncmat), with the VDOS of the force constants that Flensburg and
# Stewart (1999) fitted to the measured phonons, and the curves of phonondb
# (Si_sg227_phonondb.ncmat) and of the Materials Project (Si_sg227_mp.ncmat),
# from scripts/phonons.py. The numbers quoted in the headers are computed
# here from the curves, the measured phonons and heat capacity.

import csv
import json
import textwrap

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons

fn = 'Si_sg227.ncmat'
a = 5.4307
CAL = 4.184 # J

# Measured Raman frequency (THz) at 300K of J. H. Parker, D. W. Feldman and
# M. Ashkin (Phys. Rev. 155 (1967) 712), 15.59(1.5e-2) THz as quoted by
# Flensburg and Stewart (1999, p. 286).
raman = 15.595

# Measured msd (Aa^2) at room temperature: recommended by N. M. Butt et al.
# (Acta Cryst. A44 (1988) 396, Table 1: B=0.45(1) Aa^2 at 293K), and of
# M. A. Spackman (Acta Cryst. A42 (1986) 271, X-rays, 293 to 298K), as
# quoted by Flensburg and Stewart (1999, p. 290).
msd_butt = 0.45 / ( 8 * np.pi**2 )
msd_spackman = 0.005866

structure = """
Silicon (Si, diamond, cubic, SG-227 / Fd-3m)

Under usual conditions this phase exists from 0 to 1685K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008565
   https://www.crystallography.net/cod/9008565.html

That entry (AMCSD 0011243) has a=5.4307Aa at 300K.

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-149

{dynamics}
The site is cubic (-43m), so its displacements are isotropic (no uij).
"""

ref_fs = """\
   "Lattice dynamical Debye-Waller factor for silicon"
   C. Flensburg and R. F. Stewart, Phys. Rev. B 60 (1999) 284
   https://doi.org/10.1103/PhysRevB.60.284"""

ref_meas = """\
Measurements: the phonon frequencies at 300K are those of G. Nilsson and G.
Nelin, Phys. Rev. B 6 (1972) 3777, https://doi.org/10.1103/PhysRevB.6.3777,
the msd at 293K is 0.0057(1)Aa^2 (B=0.45(1)Aa^2, N. M. Butt et al., Acta
Cryst. A44 (1988) 396, https://doi.org/10.1107/S0108767387011929), and the
heat capacity and entropy are those of P. Flubacher, A. J. Leadbetter and
J. A. Morrison, Phil. Mag. 4 (1959) 273,
https://doi.org/10.1080/14786435908233340."""

dyn_fs = f"""
The VDOS curve was calculated for NCrystal from the force constants of
the sixth-neighbour Born-von Karman model fitted to the phonon dispersion
measured by neutron scattering, the Raman frequency and the elastic
constants, Table I of:

{ref_fs}

Its transverse acoustic branches are within {{ta}}% (rms) of the measured
phonon frequencies. The mean squared displacement (msd) at 293K is
{{msd}}Aa^2, {{dmsd}}% above the measured one and {{dspk}}% above that of
X-ray diffraction (M. A. Spackman, Acta Cryst. A42 (1986) 271). The heat
capacity is {{cvlo}} to +{{cvhi}}% from the measured one from 30 to 300K
(the transverse acoustic phonons stiffen by about 1% from 300 to 80K), and
the entropy at 298.15K, {{sval}}J/mol/K, equals the measured one,
18.82(4)J/mol/K.

{ref_meas}
"""

dyn_liu = f"""
The VDOS curve was digitised with the engauge digitizer software from one
of the three curves (calculated at three volumes, with the PBEsol
functional) of Figure 6 of:

   "Thermal expansion anomaly regulated by entropy"
   Z.-K. Liu, Y. Wang and S. Shang, Sci. Rep. 4 (2014) 7043
   https://doi.org/10.1038/srep07043

It is too soft at low energies: the mean squared displacement (msd) at
293K, {{msd}}Aa^2, is {{dmsd}}% above the measured one, the heat capacity
is {{cv100}}% above the measured one at 100K and {{cv30}}% at 30K, and the
entropy at 298.15K is {{s}}% above the measured one.

{ref_meas}
"""

dyn_dft = f"""
The VDOS curve was calculated for NCrystal with phonopy from the force
constants of {{src}}, at the relaxed cell (a={{a}}Aa). Its transverse
acoustic branches are {{ta}}% below the measured phonon frequencies (rms),
so the mean squared displacement (msd) at 293K, {{msd}}Aa^2, is {{dmsd}}%
above the measured one, the heat capacity is {{cv100}}% above the measured
one at 100K and {{cv30}}% at 30K, and the entropy at 298.15K is {{s}}%
above the measured one.

{ref_meas}
"""

src_dft = {
    'phonondb' : 'phonondb (A. Togo, PBEsol, entry mp-149,'
    ' https://mdr.nims.go.jp/datasets/634c64a4-2849-47ae-9011-f53d1cf6bcac,'
    ' described in A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,'
    ' https://doi.org/10.1016/j.scriptamat.2015.07.021)',
    'mp' : 'the Materials Project (PBE, pheasy, entry mp-149,'
    ' https://www.materialsproject.org/materials/mp-149)' }

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def flubacher():
    # Measured Cp of Flubacher et al. (Appendix I): T (K), Cp (J/(K mol)),
    # sorted by T.
    r = sorted( ( float( x['T'] ), CAL * float( x['Cp'] ) )
                for x in table( 'flubacher1959_appendix_si.csv' ) )
    return np.array( [ x[0] for x in r ] ), np.array( [ x[1] for x in r ] )

def flubacher_s298():
    # Entropy at 298.15K (J/(K mol)) and its error, Table 5.
    s, ds = table( 'flubacher1959_table5_si.csv' )[0][
        'S at 298.15 K (cal/g atom deg)' ].split( '+-' )
    return CAL * float( s ), CAL * float( ds )

def flubacher_cp_cv():
    # Cp-Cv (J/(K mol)) at T of Table 2 (where printed).
    return { float( r['T (K)'] ) : CAL * float( r['Cp-Cv'] )
             for r in table( 'flubacher1959_table2_si.csv' ) if r['Cp-Cv'] }

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json'
                         ).read_text() )

def measured_phonons():
    # (label, q, nu, error) of Nilsson and Nelin at 300K, in the order of
    # 'at_measured' of output/phonons.json.
    import phonons as ph  # scripts/phonons.py

    return ph.measured()

def deviations( key ):
    # nu_meas/nu_calc-1 of the nearest branch of a calculation (key of
    # output/phonons.json) for each measured phonon: (label, nu, dev).
    calc = phonopy_results()[key]['at_measured']
    out = []
    for ( lbl, _q, nu, _e ), fc in zip( measured_phonons(), calc,
                                        strict = True ):
        f = np.asarray( fc )
        out.append( ( lbl, nu, nu / f[np.abs( f - nu ).argmin()] - 1 ) )
    return out

def ta_rms( key ):
    # rms of nu_calc/nu_meas-1 over the transverse acoustic phonons (those
    # of Table I of Nilsson and Nelin but the Sigma3 branch, in %), and the
    # mean.
    d = np.array( [ 1 / ( 1 + x ) - 1 for lbl, _, x in deviations( key )
                    if lbl in ( 'Delta5(A)', 'Lambda3(A)', 'Sigma4' ) ] )
    return 100 * np.sqrt( ( d**2 ).mean() ), 100 * d.mean()

def msd( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = '227:1' )
    comp.set_atomsites( [ ( 'Si', 0, 0, 0 ) ] )
    return comp

def fill( text ):
    # Paragraphs refilled to 74 columns, except indented ones (references).
    return '\n\n'.join( p if p.startswith( ' ' ) else textwrap.fill( p, 74 )
                        for p in text.strip( '\n' ).split( '\n\n' ) )

def curves():
    # {key: (egrid, density)} of the VDOS candidates.
    out = {}
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    out['liu'] = ( tuple( di.vdosOrigEgrid() ), list( di.vdosOrigDensity() ) )
    for k in ( 'bvk', 'phonondb', 'mp' ):
        out[k] = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                     / f'vdos_{k}.txt' )
    return out

def numbers( curve ):
    # Quoted numbers of a VDOS curve: msd at 293K (also against the measured
    # one of Butt et al. and that of Spackman, %), Cv/Cp-1 at 30 and 100K and
    # its range from 30 to 300K (measured Cp of Flubacher et al., Cp-Cv
    # neglected: at most 0.1%), and the entropy at 298.15K against the
    # measured one (%).
    c = composer( '' )
    c.set_dyninfo_vdos( 'Si', *curve )
    E, g = compare.full_curve( *curve )
    T, cp = flubacher()
    d = np.array( [ compare.cv( E, g, t ) for t in T ] ) / cp - 1
    sel = ( T >= 30 ) & ( T <= 300 )
    s, _ = flubacher_s298()
    m = NC.directMultiCreate( c.create_ncmat(), 'temp=293K'
                              ).info.atominfos[0].msd
    ds = 100 * abs( compare.entropy( E, g, 298.15 ) / s - 1 )
    return { 'msd' : f'{m:.5f}', 'msd_value' : m,
             'sval' : f'{compare.entropy( E, g, 298.15 ):.2f}',
             'dmsd' : f'{100 * ( m / msd_butt - 1 ):.0f}',
             'dspk' : f'{100 * ( m / msd_spackman - 1 ):.0f}',
             'cv30' : f'{100 * d[np.abs( T - 30 ).argmin()]:.0f}',
             'cv100' : f'{100 * d[np.abs( T - 100 ).argmin()]:.0f}',
             'cvlo' : f'{100 * d[sel].min():.0f}',
             'cvhi' : f'{100 * d[sel].max():.0f}',
             's' : f'{ds:.1f}' }

def write( curve, dyn, name, where, **kw ):
    c = composer( structure.format( dynamics = fill( dyn.format( **kw ) )
                                    + '\n' ) )
    c.set_dyninfo_vdos( 'Si', *curve )
    matutils.write_ncmat( c, name, where = where )

def main():
    cs = curves()
    q = {}
    for k, c in cs.items():
        q[k] = numbers( c )
        if k != 'liu':
            rms, _ = ta_rms( k )
            q[k]['ta'] = f'{rms:.0f}' if k != 'bvk' else f'{rms:.1f}'
        print( k, q[k] )
    for where in ( 'results', 'output' ):
        write( cs['liu'], dyn_liu, fn if where == 'results'
               else fn.replace( '.ncmat', '_liu.ncmat' ), where, **q['liu'] )
    write( cs['bvk'], dyn_fs, fn, 'output', **q['bvk'] )
    res = phonopy_results()
    for k in ( 'phonondb', 'mp' ):
        write( cs[k], dyn_dft, fn.replace( '.ncmat', f'_{k}.ncmat' ),
               'output', src = src_dft[k], a = f'{res[k]["a"]:.4f}', **q[k] )

if __name__ == '__main__':
    main()
