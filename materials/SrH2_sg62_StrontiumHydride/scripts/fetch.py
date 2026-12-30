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
# Colognesi et al. 2007 from the open copy of the publication. NIST-JANAF has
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
    p.write()

if __name__ == '__main__':
    main()
