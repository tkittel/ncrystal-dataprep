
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


"""Plots for the READMEs of materials (in results/plots/), reproducibly."""

import NCrystal as NC
import NCrystal.cifutils as ncc

from . import matutils

def plt():
    # matplotlib.pyplot, set up for small and reproducible SVG files.
    import matplotlib
    matplotlib.use( 'Agg' )
    import matplotlib.pyplot
    matplotlib.pyplot.rcParams.update( { 'svg.fonttype' : 'none',
                                         'axes.unicode_minus' : False,
                                         'svg.hashsalt' : 'ncdataprep',
                                         'font.size' : 9 } )
    return matplotlib.pyplot

def save( fig, name ):
    d = matutils.subdir( 'results', create = True ) / 'plots'
    d.mkdir( exist_ok = True )
    fig.savefig( d / name, metadata = { 'Date' : None } )
    plt().close( fig )
    print( 'Wrote', d / name )

def bragg_from_cif( cif, dynamics, *, remap = None, cfg = 'temp=293.15K',
                    permissive = False ):
    # Loaded material with the structure of a CIF file (with labels remapped,
    # e.g. [('H','D')]) and the dynamics of another (an Info object), for
    # comparisons of Bragg cross sections (as in produce_validation_plot).
    # Sites with mixed occupancy get the dynamics of their main element.
    # permissive: NCrystal's permissive CIF mode (e.g. for symmetry operations
    # of a non-tabulated setting, or split sites).
    c = ncc.CIFLoader( ncc.CIFSource( cif ), quiet = True, remap = remap,
                       permissive = permissive ).create_ncmat_composer()
    comps = c.to_dict()['compositions']
    if any( len( v ) > 1 for v in comps.values() ):
        c.transfer_dyninfo_objects( dynamics, strict = True, mapping = {
            lbl : max( v )[1] for lbl, v in comps.items() } )
    else:
        c.transfer_dyninfo_objects( dynamics, strict = True )
    return NC.directLoad( c.create_ncmat(), f'{cfg};comp=bragg' )
