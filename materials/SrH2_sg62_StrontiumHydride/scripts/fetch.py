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



# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared (Sichla and Jacobs 1996, single crystal X-ray, used
# by the data file, and the neutron powder refinement of SrD2 of Verbraeken
# et al. 2009), the Materials Project entry mp-23714, its phonons in
# phonondb and its force constants in the Materials Project. Also traces the
# inelastic neutron scattering spectrum of SrH2 (TOSCA, 16K) of Fig. 3(b) of
# Colognesi et al. 2007 from the open copy of the publication, and writes
# tables of publications (transcribed as printed, in CSV files). NIST-JANAF has
# no table of SrH2, and EXFOR no cross sections of SrH2 or SrD2 (see
# README.md).

import numpy as np

from ncdataprep import digitise, fetch

_colognesi = ( 'https://ri.conicet.gov.ar/server/api/core/bitstreams/'
               'ff7f39f5-3008-4240-a22b-69a7d2d53c7a/content' )

def trace_colognesi( img ):
    # The spectrum of SrH2 in Fig. 3(b) (the third raster image of the open
    # copy), traced column by column: in each pixel column the dark run
    # connected to that of the column before (runs closer than 4 pixels
    # merged, so error bars and their caps join the curve), its middle row
    # taken as the curve, so that the steep flanks (long runs) are followed.
    # Axis calibration from the tick marks: E = (column - 15.1) / 3.296 meV
    # (ticks at 25 to 150 meV in columns 97.5 to 509.5) and Sigma = (743.5 -
    # row) / 52.33 (ticks at 0 to 6 in rows 744 to 430).
    dark = img.max( axis = 2 ) < 120
    x0, x1, ylo, yhi = 67, 507, 432, 742
    prev = ( 726, 730 )
    out = []
    for x in range( x0, x1 + 1 ):
        e = np.flatnonzero( np.diff( np.r_[0, dark[ylo:yhi, x].astype( int ),
                                           0] ) )
        runs = []
        for a, b in zip( e[::2], e[1::2], strict = True ):
            if runs and ylo + a - runs[-1][1] <= 4:
                runs[-1] = ( runs[-1][0], ylo + b - 1 )
            else:
                runs.append( ( ylo + a, ylo + b - 1 ) )
        cand = sorted( ( max( r[0] - prev[1], prev[0] - r[1], 0 ),
                         max( r[0], prev[0] ) - min( r[1], prev[1] ), r )
                       for r in runs if r[1] - r[0] <= 90 )
        if cand and cand[0][0] <= 6:
            prev = cand[0][2]
        # else: the curve runs along the frame (near 23 meV), kept as before
        out.append( ( ( x - 15.1 ) / 3.296,
                      ( 743.5 - 0.5 * ( prev[0] + prev[1] ) ) / 52.33 ) )
    return np.array( out )

def colognesi( p ):
    f = p.add( 'colognesi2007_fig3b.txt', origin = (
        'D. Colognesi, G. Barrera, A. J. Ramirez-Cuesta and M. Zoppi, J.'
        ' Alloys Compd. 427 (2007) 18, open copy in the CONICET repository'
        ' (https://hdl.handle.net/11336/102102)' ), url = _colognesi,
               doi = '10.1016/j.jallcom.2006.03.031',
               terms = 'publication-values',
               note = ( 'spectrum of SrH2 at 16K (TOSCA-II, ISIS) digitised'
                        ' from Fig. 3(b) by a script (not by eye), see the'
                        ' header of the file' ) )
    img = digitise.pdf_images( fetch.download( _colognesi ) )[2]
    t = trace_colognesi( img )
    np.savetxt( f, t, fmt = '%.2f %.3f', header = (
        'Colognesi et al., J. Alloys Compd. 427 (2007) 18, Fig. 3(b): the\n'
        'generalised self-inelastic structure factor Sigma(Q,E) of SrH2\n'
        'powder at 16K measured on TOSCA-II (ISIS), corrected for the empty\n'
        'cell, self-absorption and multiple scattering (multiphonon\n'
        'scattering is in it). Traced column by column from the raster image\n'
        'of the figure in the open copy of the publication, with the axis\n'
        'calibrated on its tick marks (scripts/fetch.py).\n'
        'Columns: E (meV), Sigma(Q,E) (arbitrary units, as on the axis)' ) )

BRESE = ( '10.1016/0022-4596(90)90255-V',
          "N. E. Brese, M. O'Keeffe and R. B. Von Dreele, J. Solid State"
          ' Chem. 88 (1990) 571' )

TABLES = {
    'brese1990_tableII.csv' : ( *BRESE, '''\
# Brese et al., J. Solid State Chem. 88 (1990) 571, Table II (p. 573):
# positions (x, 1/4, z) and Uij (Aa^2, U12 = U23 = 0) of SrD2, Pnma, by
# time-of-flight neutron powder diffraction (HIPD, LANSCE) of a mixture of
# SrD2 and SrND at room temperature (no value stated), Rietveld refinement.
# Same setting as COD 7200688. Sr U22 is printed 0.0033(7), 7 times smaller
# than U11 and U33 with an error 7 times theirs, probably a misprint. Columns:
# quantity, value and error per site, unsure (0: read without doubt).
quantity,Sr,Sr_sd,D(1),D(1)_sd,D(2),D(2)_sd,unsure
x,0.2438,0.0006,0.3570,0.0004,-0.0307,0.0006,0
y,1/4,,1/4,,1/4,,0
z,0.1108,0.0003,0.4281,0.0005,0.6825,0.0004,0
U11,0.024,0.001,0.027,0.002,0.029,0.002,0
U22,0.0033,0.0007,0.027,0.002,0.032,0.002,0
U33,0.019,0.001,0.032,0.002,0.043,0.002,0
U13,-0.004,0.001,-0.005,0.001,-0.019,0.002,0
''' ),
    'brese1990_cell.csv' : ( *BRESE, '''\
# Brese et al., J. Solid State Chem. 88 (1990) 571, footnotes of Tables I
# and II (p. 573): cells (Aa) of SrD2 and SrND at room temperature.
phase,space_group,a (A),a_sd,b (A),b_sd,c (A),c_sd,unsure
SrD2,Pnma,6.3706,0.0004,3.8717,0.0002,7.3021,0.0004,0
SrND,Fm3m,5.4474,0.0001,,,,,0
''' ),
    'ting2010_table1.csv' : ( '10.1039/b914135a', (
        'V. P. Ting, P. F. Henry, H. Kohlmann, C. C. Wilson and M. T. Weller,'
        ' Phys. Chem. Chem. Phys. 12 (2010) 2083' ), '''\
# Ting et al., Phys. Chem. Chem. Phys. 12 (2010) 2083, Table 1 (p. 2085):
# cells and positions of SrH2, SrD2, BaH2 and BaD2 at 2 K, Pnma, all atoms on
# 4c (x, 1/4, z), by neutron powder diffraction (D20, ILL, 1.359 Aa), Rietveld
# refinement with isotropic displacements (not listed). H1 and H2 are D1 and
# D2 for the deuterides. SrD2 with less than 2 wt% SrND, BaH2 and BaD2 with
# less than 5 wt% BaO. The volume of SrD2 is printed 178.373(7), while a b c
# gives 178.361. Errors (sd) as printed in parentheses, in the units of the
# value. Columns: parameter, value and error per compound, unsure (0: read
# without doubt).
parameter,SrH2_2K,sd_SrH2,SrD2_2K,sd_SrD2,BaH2_2K,sd_BaH2,BaD2_2K,sd_BaD2,unsure
"(Sr,Ba) x",0.2598,0.0002,0.2607,0.0002,0.2591,0.0014,0.2606,0.0002,0
"(Sr,Ba) z",0.8890,0.0002,0.8882,0.0001,0.8849,0.0009,0.8868,0.0002,0
H1 x,0.6450,0.0004,0.6449,0.0002,0.6360,0.0022,0.6469,0.0002,0
H1 z,0.9267,0.0004,0.9274,0.0002,0.9209,0.0019,0.9280,0.0002,0
H2 x,0.0235,0.0005,0.0270,0.0002,0.0376,0.0020,0.0296,0.0002,0
H2 z,0.1771,0.0005,0.1787,0.0002,0.1823,0.0019,0.1818,0.0002,0
Cell volume (A^3),180.096,0.010,178.373,0.007,221.98,0.08,220.433,0.010,0
a (A),6.3713,0.0002,6.3508,0.0001,6.8012,0.0017,6.7777,0.0002,0
b (A),3.8619,0.0001,3.8487,0.0001,4.1514,0.0006,4.1454,0.0001,0
c (A),7.3194,0.0002,7.2972,0.0002,7.8621,0.0019,7.8456,0.0002,0
chi^2,3.66,,3.02,,6.46,,1.69,,0
RF^2,3.74,,3.13,,8.00,,3.30,,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SrH2_sg62_StrontiumHydride.ncmat' )
    fetch.cod_cif( p, 4030810, note = ( 'Sichla and Jacobs 1996, SrD2, single'
                                        ' crystal X-ray, 293K, structure of'
                                        ' the data file' ) )
    fetch.cod_cif( p, 7200688, note = ( 'Verbraeken et al. 2009, SrD2,'
                                        ' neutron powder, 298K, compared' ) )
    fetch.mp_cif( p, 23714, note = 'DFT, compared' )
    fetch.phonondb( p, 23714, '97808b94-52f3-47fa-9209-8ce6cffe4377',
                    note = 'VDOS and uij candidate' )
    fetch.mp_force_constants( p, 23714, note = ( 'DFT (VASP, pheasy), at its'
                                                 ' relaxed cell, compared' ) )
    fetch.mp_born( p, 23714 )
    colognesi( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
