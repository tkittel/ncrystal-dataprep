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


# Writes CaH2_sg62_CalciumHydride.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file CaH2_sg62_CalciumHydride.ncmat (structure
# of the same source with its representative positions, uij of the neutron
# refinement of CaD2 at 298K of Wu et al. 2007, VDOS curves from the force
# constants of the Materials Project, header following docs/ncmat_style.md)
# and the alternative CaH2_sg62_CalciumHydride_phonondb.ncmat (the same with
# the VDOS curves of phonondb). The validation page is written for the
# proposed file as the data file.

import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'CaH2_sg62_CalciumHydride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
cell = { 'a' : 5.9696, 'b' : 3.6022, 'c' : 6.8336, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
spacegroup = '62:abc'
hall = 292 # Pnma
# Sites of Lang et al. 2010 (COD 4103660) with their labels: H1 has five Ca
# neighbours (D2 of Wu et al. 2007), H2 four (D1 there).
sites = { 'Ca' : ( 0.26043, 0.25, 0.39014 ), 'H1' : ( 0.029, 0.25, 0.672 ),
          'H2' : ( 0.138, 0.25, 0.072 ) }
wu_sites = { 'Ca1' : 'Ca', 'D2' : 'H1', 'D1' : 'H2' }
# U13 of D1 at 298K is printed -0.070(38)e-2 Aa^2 (1.8 esd from zero), while
# Wu et al. at 9K (+0.161(30)e-2), Verbraeken et al. at 298K (COD 7200685,
# +0.0013(6)) and both calculations give it positive, in the same setting.
# The data file takes it with the sign of these (factor by label of Wu).
u13_sign = { 'D1' : -1.0 }
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/90dc38af-e65c-4bf1-8988-'
                 '9376513af1a6' )
col_range = ( 62.0, 146.0 ) # meV, the H bands in the spectrum of Colognesi

def element( lbl ):
    return lbl.rstrip( '12' )

def value( t ):
    # Number of a text with esd in parentheses, and the esd.
    v, _, e = t.partition( '(' )
    if not e:
        return float( v ), 0.0
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), float( e.rstrip( ')' ) ) * 10.0**-d

def wu():
    # Wu et al. 2007: ({T: (a, b, c, V)}, {T: {site: row}}), values with esd
    # as (value, esd), U in Aa^2.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / 'wu2007_tables.csv'
                             ).read_text().splitlines()
              if ln and not ln.startswith( '#' ) ]
    i = next( k for k, ln in enumerate( lines ) if ',site,' in ln )
    cells = { float( ln.split( ',' )[0] ) : [ value( x ) for x in
                                              ln.split( ',' )[1:] ]
              for ln in lines[1:i] }
    keys = lines[i].split( ',' )
    rows = {}
    for ln in lines[i+1:]:
        r = dict( zip( keys, ln.split( ',' ), strict = True ) )
        d = { k : value( r[k] ) for k in keys[2:] }
        for k in ( 'Uiso', 'U11', 'U22', 'U33', 'U13' ):
            d[k] = ( 0.01 * d[k][0], 0.01 * d[k][1] )
        rows.setdefault( float( r['T_K'] ), {} )[r['site']] = d
    return cells, rows

def _ops():
    import spglib
    s = spglib.get_symmetry_from_database( hall )
    return list( zip( s['rotations'], s['translations'], strict = True ) )

def to_file_setting( pos, u, target ):
    # Position and uij (CIF convention, 11 22 33 12 13 23) of a site in the
    # setting of Wu et al. (and of COD 7200685), in that of the data file:
    # (1/2-x, y, 1/2-z), then the equivalent position of the space group
    # nearest to target, with the uij of that operation.
    T = np.diag( [ -1, 1, -1 ] )
    p = T @ np.asarray( pos ) + np.array( [ 0.5, 0.0, 0.5 ] )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    U = T @ U @ T
    best = None
    for R, t in _ops():
        q = R @ p + t
        d = q - np.asarray( target )
        d -= np.round( d )
        if best is None or np.linalg.norm( d ) < best[0]:
            best = ( np.linalg.norm( d ), q - np.round( q - np.asarray(
                target ) ), R @ U @ R.T )
    dist, q, Uq = best
    assert dist < 0.02, ( pos, target, dist )
    # orthorhombic: the operations are diagonal, so the uij stay CIF uij
    return q, [ Uq[0,0], Uq[1,1], Uq[2,2], Uq[0,1], Uq[0,2], Uq[1,2] ]

def wu_uij( temp = 298.0, with_esd = False, as_file = False ):
    # uij of Wu et al. 2007 at temp, in the setting of the data file, by
    # label of the data file (and their esd). With as_file, U13 with the
    # signs of u13_sign, as in the data file.
    out = {}
    for s, r in wu()[1][temp].items():
        sg = u13_sign.get( s, 1.0 ) if as_file else 1.0
        u = [ r[k][0] for k in ( 'U11', 'U22', 'U33' ) ] + [
            0.0, sg * r['U13'][0], 0.0 ]
        p = ( r['x'][0], 0.25, r['z'][0] )
        lbl = wu_sites[s]
        _, uf = to_file_setting( p, u, sites[lbl] )
        e = [ r[k][1] for k in ( 'U11', 'U22', 'U33' ) ] + [ 0.0, r['U13'][1],
                                                            0.0 ]
        out[lbl] = ( [ float( f'{x:.5f}' ) + 0.0 for x in uf ], e ) \
            if with_esd else [ float( f'{x:.5f}' ) + 0.0 for x in uf ]
    return out

def site_list( with_uij = True ):
    u = wu_uij( as_file = True )
    return [ ( element( lbl ), *p, *( [ u[lbl] ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def curves( key ):
    # VDOS curves of output/vdos_<key>.txt for a data file.
    els = ( 'Ca', 'D' ) if key.endswith( '_D' ) else ( 'Ca', 'H' )
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', els )

def composer( text, key, with_uij = True, deuterated = False ):
    sl = site_list( with_uij )
    if deuterated:
        sl = [ ( 'D' if s[0] == 'H' else s[0], *s[1:] ) for s in sl ]
    c = review.composer( text, cell, spacegroup, sl )
    return review.with_curves( c, curves( key ) )

def msd( key, temp, deuterated = False ):
    # msd per element (Aa^2) of the curves of key at temp, as NCrystal
    # computes them.
    c = composer( '', key + ( '_D' if deuterated else '' ),
                  deuterated = deuterated )
    return { ai.atomData.displayLabel() : ai.msd
             for ai in c.load( f'temp={temp}K;comp=bragg' ).info.atominfos }

def colognesi():
    # The digitised spectrum of Colognesi et al. 2007 in col_range: E (meV),
    # intensity.
    E, y = np.loadtxt( matutils.subdir( 'input' ) / 'colognesi2007_fig3a.txt'
                       ).T
    s = ( col_range[0] <= E ) & ( col_range[1] >= E )
    return E[s], y[s]

def h_spectrum( curve, E, scale = 1.0, fwhm_rel = 0.02 ):
    # H VDOS (curve as in a data file) with energies times scale, broadened
    # by a Gaussian of FWHM fwhm_rel*E (the resolution of TOSCA is 1.5 to 3%
    # of E), at energies E (meV). For H in CaH2, the one-phonon spectrum of
    # TOSCA (Q^2 about proportional to E) follows the VDOS of H.
    x, g = compare.full_curve( *curve )
    xs = np.linspace( 30.0, 180.0, 3001 )
    gi = np.interp( xs, 1e3 * x * scale, g / scale, right = 0.0 )
    sg = fwhm_rel * np.asarray( E )[:, None] / 2.3548
    w = np.exp( -0.5 * ( ( xs[None, :] - np.asarray( E )[:, None] ) / sg )**2 )
    return ( w * gi ).sum( axis = 1 ) / w.sum( axis = 1 )

def fit_spectrum( curve, scale = 1.0 ):
    # Least squares fit of the spectrum of Colognesi et al. by the H curve
    # (energies times scale) plus a linear background: rms deviation
    # relative to the rms of the data, and the fitted model.
    E, y = colognesi()
    m = h_spectrum( curve, E, scale )
    A = np.c_[m, np.ones_like( E ), E]
    p, *_ = np.linalg.lstsq( A, y, rcond = None )
    return float( np.sqrt( np.mean( ( y - A @ p )**2 ) / np.mean( y**2 ) ) ), \
        A @ p

def best_scale( curve ):
    # Energy scale of the H curve that fits the spectrum best (0.2% steps).
    ss = np.arange( 0.90, 1.06, 0.002 )
    q = [ fit_spectrum( curve, s )[0] for s in ss ]
    return float( ss[int( np.argmin( q ) )] ), float( min( q ) )

def edges( E, f ):
    # Half-height energies (meV) of the rise of the lower H band (65 to 80
    # meV) and of the fall of the upper one (130 to 146 meV) of a spectrum.
    s = ( E > 65 ) & ( E < 80 )
    x, g = E[s], f[s]
    lo, top = g[:3].mean(), g.max()
    j = np.flatnonzero( g > lo + 0.5 * ( top - lo ) )[0]
    e1 = np.interp( lo + 0.5 * ( top - lo ), g[j-1:j+1], x[j-1:j+1] )
    s = ( E > 130 ) & ( E < 146 )
    x, g = E[s], f[s]
    k = int( np.argmax( g ) )
    lo, top = g[-3:].mean(), g[k]
    j = k + np.flatnonzero( g[k:] < lo + 0.5 * ( top - lo ) )[0]
    e2 = np.interp( lo + 0.5 * ( top - lo ), g[j-1:j+1][::-1],
                    x[j-1:j+1][::-1] )
    return float( e1 ), float( e2 )

def spectrum_edges( curve ):
    E, _ = colognesi()
    return edges( E, h_spectrum( curve, E ) )

def measured_edges():
    return edges( *colognesi() )

def ca_rise():
    # Rise of Uiso of Ca from 9 to 298K of Wu et al. 2007, with esd.
    r = wu()[1]
    u9, e9 = r[9.0]['Ca1']['Uiso']
    u298, e298 = r[298.0]['Ca1']['Uiso']
    return u298 - u9, float( np.hypot( e9, e298 ) )

def phonopy_cell( key ):
    # Lattice parameters (sorted as a, b, c of the data file) and volume of
    # the cell of a phonopy calculation (from output/phonons.json).
    A = np.abs( np.asarray( review.phonopy_results( key )['cell'] ) )
    abc = sorted( np.linalg.norm( A, axis = 1 ) )
    return ( abc[1], abc[0], abc[2] ), float( abs( np.linalg.det( A ) ) )

header = """
Calcium hydride (CaH2, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to about 1050K (it
transforms at 780C [1]).

Structure converted from:

   "Ca2LiC3H: A New Complex Carbide Hydride Phase Grown in Metal Flux"
   D. A. Lang, J. V. Zaikina, D. D. Lovingood, T. E. Gedris and
   S. E. Latturner [J. Am. Chem. Soc. 132 (2010) 17523]
   DOI: https://dx.doi.org/10.1021/ja107436n
   Crystallography Open Database entry 4103660
   https://www.crystallography.net/cod/4103660.html

That entry is a single crystal X-ray refinement at 150K (H isotropic).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/7200685.html [with H->D]
   https://www.crystallography.net/cod/1527087.html [with H->D]
   https://www.materialsproject.org/materials/mp-23713

The anisotropic displacements (uij) are those of CaD2 measured by neutron
powder diffraction at 298K [2] [with H->D], transformed to the sites listed
(H1 has five Ca neighbours, H2 four). U13 of H2 is printed negative there
(1.8 standard deviations from zero), but positive at 9K in [2], in another
neutron refinement at 298K (COD 7200685) and in the calculations, so it is
taken positive. Only their shapes are used, the magnitudes of the
displacements follow from the VDOS curves.

DYNAMICS

References:
 [1]: D. T. Peterson and V. G. Fattore, J. Phys. Chem. 65 (1961) 2062,
      https://doi.org/10.1021/j100828a034
 [2]: H. Wu, W. Zhou, T. J. Udovic, J. J. Rush and T. Yildirim, J. Alloys
      Compd. 436 (2007) 51, https://doi.org/10.1016/j.jallcom.2006.07.042
 [3]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [4]: D. Colognesi, G. Barrera, A. J. Ramirez-Cuesta and M. Zoppi, J. Alloys
      Compd. 427 (2007) 18, https://doi.org/10.1016/j.jallcom.2006.03.031
REFS"""

dyn_mp = """
The VDOS curves were calculated with Phonopy [3] from the force constants of
mp-23713 in the Materials Project [5] (VASP and pheasy, with Born charges),
made at its relaxed cell (V={vol:.1f}Aa^3). The H curve has its
upper band where the neutron spectrum of CaH2 at 20K [4] has it (upper edge
{e2:.1f}meV, measured {m2:.1f}meV), while its lower band starts {d1:.1f}meV
above the measured edge at {m1:.1f}meV. The rise of the mean squared
displacement of Ca from 9 to 298K, {rise:.5f}Aa^2 (with the mass of D for
H), agrees with that of CaD2 [2], {mrise:.5f}({merr:.0f})Aa^2. The mean
squared displacements at 293K are {mca:.4f} (Ca) and {mh:.4f}Aa^2 (H)."""

refs_mp = """ [5]: Materials Project, phonons of mp-23713:
      https://www.materialsproject.org/materials/mp-23713"""

dyn_phonondb = """
For comparisons only: VDOS curves calculated with Phonopy [3] from the
PBEsol phonon calculation of mp-23713 in phonondb [5] (with Born charges),
made at its relaxed cell (V={vol:.1f}Aa^3). The H curve has the upper edge of
its upper band at {e2:.1f}meV (neutron spectrum of CaH2 at 20K [4]:
{m2:.1f}meV), and its lower band starts {d1:.1f}meV above the measured edge
at {m1:.1f}meV. The rise of the mean squared displacement of Ca from 9 to
298K is {rise:.5f}Aa^2 (with the mass of D for H, CaD2 [2]:
{mrise:.5f}({merr:.0f})Aa^2). The mean squared displacements at 293K are
{mca:.4f} (Ca) and {mh:.4f}Aa^2 (H)."""

refs_phonondb = (
    " [5]: Kyoto University database of phonon calculations (phonondb), "
    "files\n      for CaH2 (mp-23713):\n    " + phonondb_url )

def numbers( key ):
    # Numbers of the text on the dynamics of the curves of key.
    m1, m2 = measured_edges()
    e1, e2 = spectrum_edges( curves( key )['H'] )
    m = msd( key, 293.15 )
    d9, d298 = msd( key, 9.0, True ), msd( key, 298.0, True )
    mrise, merr = ca_rise()
    return { 'vol' : phonopy_cell( key )[1], 'e2' : e2, 'm2' : m2,
             'd1' : e1 - m1, 'm1' : m1, 'rise' : d298['Ca'] - d9['Ca'],
             'mrise' : mrise, 'merr' : 1e5 * merr, 'mca' : m['Ca'],
             'mh' : m['H'] }

def text( key ):
    dyn, refs = { 'mp' : ( dyn_mp, refs_mp ),
                  'phonondb' : ( dyn_phonondb, refs_phonondb ) }[key]
    d = textwrap.fill( ' '.join( dyn.format( **numbers( key ) ).split() ),
                       width = 78, break_on_hyphens = False )
    return header.replace( 'DYNAMICS', d ).replace( 'REFS', refs ) + '\n'

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    for key, f in ( ( 'mp', fn ), ( 'phonondb', fn_phonondb ) ):
        matutils.write_ncmat( composer( text( key ), key ), f,
                              where = 'output' )

if __name__ == '__main__':
    main()
