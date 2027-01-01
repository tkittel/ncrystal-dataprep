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

# Writes SiO2-alpha_sg154_AlphaQuartz.ncmat: structure of Antao et al. (2008,
# COD 9013321) with its representative positions, the VDOS curves of the
# file in NCrystal (VASP, Phonopy and OCLIMAX), and shapes of the
# displacements (uij) from phonondb (scripts/phonons.py). The same file is
# the proposed one (output/), as no other VDOS candidate does better
# against the measurements. Also data files with the VDOS of phonondb and of
# the Materials Project, for comparison. The numbers in the header are
# computed here from input/ (measured heat capacity, entropy and
# displacements).

import csv
import textwrap

import NCrystal as NC
import numpy as np
from phonons import cell, sites, spacegroup

from ncdataprep import compare, matutils, review

fn = 'SiO2-alpha_sg154_AlphaQuartz.ncmat'
fractions = { 'Si' : 1 / 3, 'O' : 2 / 3 }
hall = 443 # spglib's number of the setting
mol = 60.0843 # g/mol of SiO2
# Entropy of quartz at 298.15K, J/(K mol SiO2): CODATA (1976) as given by
# B. S. Hemingway, Am. Mineral. 72 (1987) 273, from the low temperature heat
# capacity of E. F. Westrum.
codata_s298 = ( 41.46, 0.20 )

header = """
Alpha-quartz (alpha-SiO2, low quartz, trigonal, SG-154 / P3_221)

Under usual conditions this phase exists from 0 to 847K, where it transforms
to beta-quartz (NIST-JANAF).

Structure converted from:

   "State-of-the-art high-resolution powder x-ray diffraction (HRPXRD)
    illustrated with Rietveld structure refinement of quartz, sodalite,
    tremolite, and meionite"
   Antao, S. M., Hassan, I., Wang, J., Lee, P. L. and Toby, B. H. [The
   Canadian Mineralogist 46, 2008]
   DOI: https://dx.doi.org/10.3749/canmin.46.5.1501
   Crystallography Open Database entry 9013321
   https://www.crystallography.net/cod/9013321.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves were calculated using VASP DFT [1], with Phonopy [2] and
OCLIMAX [3] software by Kemal Ramic from ESS Spallation Physics group. They
start at 9.5meV, below which NCrystal extrapolates them as E^2. Their
harmonic heat capacity is within {cvlo:+.1%} to {cvhi:+.1%} of the
measured one [4] from 20 to 300K, but {cv15:.0%} above it at 15K and
{cv10:.0%} above it at 10K, where the
extrapolation gives too many low energy phonons. That part below 9.5meV
holds {below_modes:.0%} of the modes but {below_si:.0%} (Si) and
{below_o:.0%} (O) of the mean squared displacements at 293K, which weigh
modes as 1/E^2. The heat capacity at T comes mostly from phonons near 4kT:
it shows too many phonons below about 7meV (Cv above Cp at 10 to 20K) and
too few near 10 to 17meV (Cv {cvmid_lo:.1%} to {cvmid_hi:.1%} below Cp at
30 to 50K), errors which shift the displacements in opposite directions, so
the net error of the displacements is not known. Their entropy at 298.15K is
{ds:.1%} below the measured one [5]. The mean squared displacements at 293K
are {msi}Aa^2 (Si) and {mo}Aa^2 (O), while single crystal diffraction
at room temperature gives {sirange}Aa^2 (Si) and {orange}Aa^2 (O), with
{kihara_si:.4f}Aa^2 and {kihara_o:.4f}Aa^2 by X-rays corrected for thermal
diffuse scattering at 298K [6]. The PBEsol phonons of mp-7000 in phonondb
[7] give mean squared displacements closer to those of [6] at 298K (Si
{pdb_si:+.1%} and O {pdb_o:+.1%}, against {f_si:+.1%} and {f_o:+.1%}),
but a heat capacity {pdb20:.0%} above the measured one at 20K and
{pdb50:.0%} above it at 50K, and an entropy at 298.15K {pdb_s:.1%} above
the measured one: their lowest phonons are too soft.

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy [2] for 293K from the PBEsol phonon calculation of mp-7000 in
phonondb [7]. That calculation is of the mirror image of the structure
(P3_121), so its uij were mapped onto P3_221 by inversion. The spread of their
principal values over the mean is {an_si:.2f} (Si) and {an_o:.2f} (O),
against {an_k_si:.2f} and {an_k_o:.2f} by X-ray diffraction at 298K [6].
Only the shapes are used,
the magnitudes of the displacements follow from the VDOS curves.

NCrystal treats inelastic scattering in the incoherent approximation, which
is poor for a single crystal of quartz, a coherent scatterer: without Bragg
scattering (bragg=0), the total cross section of single crystals measured
by Rustad et al. [8] is within {ru_lo:+.0%} to {ru_hi:+.0%} of the
calculated one from 1meV to 0.3eV, that of Harvey and Smith [9] {ha_lo:.0%}
to {ha_hi:.0%} above it from 1.5meV to 0.3eV (after removing its offset of
{ha_off:.1%} above the free cross section at 3 to 100eV).

References:
 [1]: Kresse, G. and Furthmuller, J., "Efficient iterative schemes for ab
      initio total-energy calculations using a plane-wave basis set",
      Physical Review B 54 (1996) 11169,
      https://doi.org/10.1103/PhysRevB.54.11169
 [2]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Corruccini, R. J. and Gniewek, J. J., "Specific heats and enthalpies
      of technical solids at low temperatures", NBS Monograph 21 (1960),
      Table 4, https://doi.org/10.6028/NBS.MONO.21
 [5]: CODATA (1976), 41.46(20)J/(K mol), as given by Hemingway, B. S.,
      "Quartz: heat capacities from 340 to 1000 K and revised values for
      the thermodynamic properties", American Mineralogist 72 (1987) 273
 [6]: Kihara, K., "An X-ray study of the temperature dependence of the
      quartz structure", European Journal of Mineralogy 2 (1990) 63,
      https://doi.org/10.1127/ejm/2/1/0063
 [7]: phonondb of A. Togo, SiO2 (mp-7000):
      https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d
 [8]: Rustad, B. M., Melkonian, E., Havens Jr., W. W., Taylor, T. I.,
      Gould, F. T. and Moore, J. A., "Neutron crystal spectrometer with
      range extended to subthermal energies", Review of Scientific
      Instruments 36 (1965) 887, https://doi.org/10.1063/1.1719779, EXFOR
      11586002
 [9]: Harvey, J. A. and Smith, H., ORELA (1998), EXFOR 14225002
"""

compatible = ( 'https://www.crystallography.net/cod/9005017.html',
               'https://www.crystallography.net/cod/9000775.html',
               'https://www.crystallography.net/cod/2300370.html',
               'https://www.crystallography.net/cod/5000035.html',
               'https://www.materialsproject.org/materials/mp-6930' )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader( line for line in (
        matutils.subdir( 'input' ) / f ).read_text().splitlines()
                                 if not line.startswith( '#' ) ) )

def value( s ):
    # Number of a value as printed, e.g. "4697(1)" or "(0.4136(1)".
    return float( s.lstrip( '(' ).split( '(' )[0] )

def corruccini():
    # T (K) and Cp (J/(K mol of atoms)) of quartz of NBS Monograph 21.
    r = [ x for x in rows( 'corruccini1960_quartz.csv' )
          if x['Cp (J/(g K))'] ]
    return ( np.array( [ float( x['T (K)'] ) for x in r ] ),
             np.array( [ float( x['Cp (J/(g K))'] ) * mol / 3 for x in r ] ) )

def hemingway( tmax = 600 ):
    # T (K), Cp (J/(K mol SiO2)) and series of Hemingway (1987), up to tmax.
    r = [ x for x in rows( 'hemingway1987_table2.csv' )
          if float( x['T (K)'] ) <= tmax ]
    return ( np.array( [ float( x['T (K)'] ) for x in r ] ),
             np.array( [ float( x['Cp (J/(mol K))'] ) for x in r ] ),
             [ int( x['series'] ) for x in r ] )

def lattice( a, c ):
    # Lattice vectors (columns, Aa) of the hexagonal cell.
    return np.array( [ [ a, 0, 0 ], [ -a / 2, a * np.sqrt( 3 ) / 2, 0 ],
                       [ 0, 0, c ] ] ).T

def from_beta( b, a, c ):
    # uij (CIF convention, Aa^2) from beta_ij (exp(-sum beta_ij h_i h_j)).
    s = ( 2 / ( a * np.sqrt( 3 ) ), 2 / ( a * np.sqrt( 3 ) ), 1 / c )
    ij = ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) )
    return [ x / ( 2 * np.pi**2 * s[i] * s[j] )
             for x, ( i, j ) in zip( b, ij, strict = True ) ]

def ueq( u ):
    # Ueq (trace/3 of the cartesian tensor) of uij of a hexagonal cell.
    return ( 4 / 3 * ( u[0] + u[1] - u[3] ) + u[2] ) / 3

def anisotropy( u, a = 4.9137, c = 5.4047 ):
    # (largest - smallest) / mean of the principal values of uij.
    A = lattice( a, c )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    e = np.linalg.eigvalsh( A @ N @ U @ N @ A.T )
    return ( e.max() - e.min() ) / e.mean()

def kihara():
    # {T: {element: uij}} of Kihara (1990), Tables 1 and 3 (b^ij x1e4 are
    # beta_ij), with the cell of each temperature: Si at (x,0,0) has
    # b12 = b22/2 and b13 = b23/2.
    cells = { int( r['T_K'] ) : ( value( r['a_A'] ), value( r['c_A'] ) )
              for r in rows( 'kihara1990_table1.csv' ) }
    out = {}
    for r in rows( 'kihara1990_table3.csv' ):
        t = int( r['T_K'] )
        b22, b23 = value( r['Si_b22'] ), value( r['Si_b23'] )
        bsi = ( value( r['Si_b11'] ), b22, value( r['Si_b33'] ), b22 / 2,
                b23 / 2, b23 )
        bo = [ value( r[f'O_b{k}'] ) for k in ( '11', '22', '33', '12', '13',
                                                '23' ) ]
        out[t] = { el : from_beta( [ 1e-4 * x for x in b ], *cells[t] )
                   for el, b in ( ( 'Si', bsi ), ( 'O', bo ) ) }
    return out

def wright( column ):
    # {element: uij} of a column of Table I of Wright and Lehmann (1981):
    # "This work" (neutrons) or "Le Page and Donnay (1)" (X-rays).
    t = { r['Parameter'] : r[column] for r in rows( 'wright1981_table1.csv' ) }
    out = {}
    for el in ( 'Si', 'O' ):
        u = { k : value( t[f'{el} {k}'] ) for k in ( 'U11', 'U22', 'U33',
                                                     'U23' ) }
        if el == 'Si':
            out[el] = [ u['U11'], u['U22'], u['U33'], u['U22'] / 2,
                        u['U23'] / 2, u['U23'] ]
        else:
            out[el] = [ u['U11'], u['U22'], u['U33'], value( t['O U12'] ),
                        value( t['O U13'] ), u['U23'] ]
    return out

def levien():
    # {element: uij} of Levien et al. (1980), Table 3 at 1 atm (beta_ij
    # x1e2, Si: beta12 = beta22/2 and beta23 = 2 beta13), with their cell
    # at 1 atm (a=4.916, c=5.4054Aa).
    t = { r['Parameter'] : value( r['1 atm'] )
          for r in rows( 'levien1980_table3.csv' ) }
    b22, b13 = t['beta22(Si) x1e2'], t['beta13(Si) x1e2']
    bsi = ( t['beta11(Si) x1e2'], b22, t['beta33(Si) x1e2'], b22 / 2, b13,
            2 * b13 )
    bo = [ t[f'beta{k}(O) x1e2'] for k in ( '11', '22', '33', '12', '13',
                                            '23' ) ]
    return { el : from_beta( [ 1e-2 * x for x in b ], 4.916, 5.4054 )
             for el, b in ( ( 'Si', bsi ), ( 'O', bo ) ) }

# uij of COD 2300370 (Lignie et al. 2012, X-rays, 298K), in CIF order.
lignie = { 'Si' : [ 0.00752, 0.00582, 0.0068, 0.00291, -0.00008, -0.00015 ],
           'O' : [ 0.0162, 0.0118, 0.0125, 0.0094, -0.0029, -0.0044 ] }

def room_temperature_ueq():
    # {label: {element: Ueq}} of the single crystal refinements at room
    # temperature.
    return { label : { el : ueq( u ) for el, u in d.items() } for label, d in (
        ( 'Kihara 1990', kihara()[298] ),
        ( 'Wright and Lehmann 1981', wright( 'This work' ) ),
        ( 'Le Page and Donnay 1976', wright( 'Le Page and Donnay (1)' ) ),
        ( 'Levien et al. 1980', levien() ),
        ( 'Lignie et al. 2012', lignie ) ) }

def exfor_ratio( m, subentry, lo, hi ):
    # Mean of measured/calculated total cross sections of an EXFOR subentry
    # (per SiO2) from lo to hi (eV), for a loaded material m.
    E, xs, _ = compare.exfor( subentry )
    sel = ( lo <= E ) & ( hi > E )
    return float( np.mean( xs[sel] / 3
                           / compare.total_xs( m, NC.ekin2wl( E[sel] ) ) ) )

def single_crystal( m ):
    # Measured/calculated of Rustad et al. (range, 1meV to 0.3eV) and of
    # Harvey et al. (range of its bins from 1.5meV to 0.3eV, divided by its
    # offset at 3 to 100eV), and that offset, for a loaded material m
    # (bragg=0).
    E, xs, _ = compare.exfor( '11586002' )
    sel = ( E >= 1e-3 ) & ( E < 0.3 )
    ru = xs[sel] / 3 / compare.total_xs( m, NC.ekin2wl( E[sel] ) )
    off = exfor_ratio( m, '14225002', 3, 100 )
    ha = [ exfor_ratio( m, '14225002', lo, hi ) / off for lo, hi in (
        ( 0.0015, 0.004 ), ( 0.004, 0.01 ), ( 0.01, 0.03 ), ( 0.03, 0.1 ),
        ( 0.1, 0.3 ) ) ]
    return ru.min() - 1, ru.max() - 1, min( ha ) - 1, max( ha ) - 1, off - 1

def msd_below_grid( f, T = 293 ):
    # Share of the modes, and of the msd at T, of each element of data file
    # f that come from the E^2 law below the first point of its VDOS
    # ({element: (modes, msd)}). The msd weighs modes as coth(E/2kT)/E.
    out = {}
    info = NC.createInfo( str( f ) )
    for d in info.dyninfos:
        e0 = d.vdosOrigEgrid()[0]
        E, g = compare.full_curve( d.vdosOrigEgrid(), d.vdosOrigDensity() )
        E, g = E[1:], g[1:]
        w = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
        lo = e0 >= E
        out[d.atomData.displayLabel()] = (
            float( np.trapezoid( g[lo], E[lo] ) ),
            float( np.trapezoid( w[lo], E[lo] ) / np.trapezoid( w, E ) ) )
    return out

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = review.phonopy_results()['sites']
    return [ ( lbl, *p, *( [ review.symmetrised_uij(
        ph[lbl]['uij'], p, cell, hall ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    return review.composer( text, cell, spacegroup, site_list( with_uij ) )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def text():
    c = review.with_curves( composer( '' ), old() )
    m = review.msd( c )
    f = matutils.subdir( 'input' ) / fn # same curves, for heat capacities
    T, cp = corruccini()
    r = compare.cv_file( f, T ) / cp - 1
    sel = ( T >= 20 ) & ( T <= 300 )
    mid = -r[ ( T >= 30 ) & ( T <= 50 ) ]
    below = msd_below_grid( f )
    s = 3 * compare.entropy_file( f, [ 298.15 ] )[0]
    rt = room_temperature_ueq()
    k = rt['Kihara 1990']
    def rng( el ):
        v = [ x[el] for x in rt.values() ]
        return f'{min( v ):.4f} to {max( v ):.4f}'
    uij = { lbl : u for lbl, *_, u in site_list() }
    k298 = kihara()[298]
    ru_lo, ru_hi, ha_lo, ha_hi, ha_off = single_crystal(
        c.load( 'temp=293.15K;bragg=0' ) )
    pdb = matutils.subdir( 'output' ) / fn.replace( '.ncmat',
                                                     '_phonondb.ncmat' )
    rp = compare.cv_file( pdb, T ) / cp - 1
    k298u = { el : ueq( u ) for el, u in k298.items() }
    def dmsd( f, el ):
        return review.msd_at( f, 298 )[el] / k298u[el] - 1
    return wrapped( header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            cvlo = r[sel].min(), cvhi = r[sel].max(),
            cv15 = r[ T == 15 ][0], cv10 = r[ T == 10 ][0],
            cvmid_lo = mid.min(), cvmid_hi = mid.max(),
            below_modes = below['Si'][0], below_si = below['Si'][1],
            below_o = below['O'][1],
            ds = 1 - s / codata_s298[0], msi = m['Si'], mo = m['O'],
            sirange = rng( 'Si' ), orange = rng( 'O' ),
            kihara_si = k['Si'], kihara_o = k['O'],
            an_si = anisotropy( uij['Si'] ), an_o = anisotropy( uij['O'] ),
            an_k_si = anisotropy( k298['Si'] ),
            an_k_o = anisotropy( k298['O'] ),
            ru_lo = ru_lo, ru_hi = ru_hi, ha_lo = ha_lo, ha_hi = ha_hi,
            ha_off = ha_off, pdb_si = dmsd( pdb, 'Si' ),
            pdb_o = dmsd( pdb, 'O' ), f_si = dmsd( f, 'Si' ),
            f_o = dmsd( f, 'O' ), pdb20 = rp[ T == 20 ][0],
            pdb50 = rp[ T == 50 ][0],
            pdb_s = 3 * compare.entropy_file( pdb, [ 298.15 ] )[0]
            / codata_s298[0] - 1 ) )

def wrapped( t ):
    # Paragraphs of prose (no indented lines) filled to 77 characters.
    return '\n\n'.join( p if any( x.startswith( ' ' ) for x in p.split( '\n' ) )
                        else textwrap.fill( ' '.join( p.split() ), 77 )
                        for p in t.split( '\n\n' ) )

def candidate( key ):
    # File name and composer of a data file with the phonopy curves of key
    # (output/vdos_<key>.txt), for comparisons. Its header says what it is.
    name, desc = {
        'phonondb' : ( 'phonondb', 'the PBEsol phonons of mp-7000 in phonondb'
                       ' (A. Togo, https://mdr.nims.go.jp/datasets/'
                       'ee371b43-32fd-4451-a705-f02fe8f2fb2d)' ),
        'mp' : ( 'the Materials Project', 'the force constants of mp-6930 of'
                 ' the Materials Project (VASP and pheasy, with its Born'
                 ' effective charges,'
                 ' https://www.materialsproject.org/materials/mp-6930)' ) }[key]
    ph = review.phonopy_results( key )
    m = 'x'.join( str( x ) for x in ph['mesh'] )
    imag = ( f' The {ph["n_imaginary"]} imaginary modes on the {m} mesh'
             f' (down to {ph["min_frequency_THz"]:.2f} THz) are left out.'
             if ph['n_imaginary'] else '' )
    c = review.ncmat_curves( matutils.subdir( 'output' ) / f'vdos_{key}.txt',
                             fractions )
    return ( fn.replace( '.ncmat', f'_{key}.ncmat' ), review.with_curves(
        composer( wrapped( f'Alpha-quartz with the VDOS curves of {name}, for'
                           f' comparison with {fn}: the curves were'
                           f' calculated with Phonopy from {desc}.{imag}'
                           f' Structure and uij as in {fn}.' ) ), c ) )

def main():
    # The candidates first: the header of the main file quotes phonondb.
    for key in ( 'phonondb', 'mp' ):
        f, c = candidate( key )
        matutils.write_ncmat( c, f, where = 'output' )
    c = review.with_curves( composer( text() ), old() )
    matutils.write_ncmat( c, fn )
    matutils.write_ncmat( c, fn, where = 'output' )

if __name__ == '__main__':
    main()
