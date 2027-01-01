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

# Writes output/CaSiO3_sg2_Wollastonite.ncmat, the proposed file: the
# structure of Ohashi (1984, COD 9005777), the VDOS curves and the shapes of
# the displacements (uij) from the force constants and Born effective
# charges of the Materials Project (scripts/phonons.py). Also
# results/CaSiO3_sg2_Wollastonite.ncmat with the same structure and the
# Debye model of the file in NCrystal 4.4.6 (isotropic, as there), until the
# maintainer decides on the VDOS curves.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons

fn = 'CaSiO3_sg2_Wollastonite.ncmat'
# COD 9005777 (a=7.9258, b=7.3202, c=7.0653, alpha=90.055, beta=95.217,
# gamma=103.426) with a and c swapped (x and z of the positions), the
# setting of the earlier file and of mp-4429.
cell = { 'a' : 7.0653, 'b' : 7.3202, 'c' : 7.9258, 'alpha' : 103.426,
         'beta' : 95.217, 'gamma' : 90.055 }
ohashi = { 'CaM1' : ( .76060, .42266, .19831 ),
           'CaM2' : ( .76401, .92919, .20241 ),
           'CaM3' : ( .52691, .75040, .50333 ),
           'Si1' : ( .26840, .38750, .18510 ),
           'Si2' : ( .26910, .95420, .18490 ),
           'Si3' : ( .05610, .72360, .39730 ),
           'OA1' : ( .46280, .46160, .30340 ),
           'OA2' : ( .46410, .93850, .30140 ),
           'OA3' : ( .19880, .76880, .57050 ),
           'OB1' : ( .26550, .37390, .98320 ),
           'OB2' : ( .26480, .86770, .98190 ),
           'OB3' : ( .82960, .72660, .40180 ),
           'OC1' : ( .22540, .17850, .21830 ),
           'OC2' : ( .09380, .87040, .27130 ),
           'OC3' : ( .09310, .51260, .27350 ) }

def element( lbl ):
    return lbl[:2].rstrip( 'ABC' )

header = """
Wollastonite (CaSiO3, wollastonite-1A, triclinic, SG-2 / P-1)

Under usual conditions this phase exists from 0 to 1398K.

Structure converted from:

   "Polysynthetically-twinned structures of enstatite and wollastonite"
   Ohashi, Y. [Physics and Chemistry of Minerals 10, 1984]
   DOI: https://dx.doi.org/10.1007/BF00309314
   Crystallography Open Database entry 9005777
   https://www.crystallography.net/cod/9005777.html

The axes a and c of that entry are swapped here (a=7.0653Aa, c=7.9258Aa,
alpha=103.426, gamma=90.055), as in the entries below.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012890.html
   https://www.materialsproject.org/materials/mp-4429

{dyn}
References:
{refs}"""

dyn_mp = """\
The VDOS curves and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, at its relaxed cell, whose volume
is within 0.1% of the measured one), with the Born effective charges and
dielectric tensor of the same calculation (LO-TO splitting). Only the
shapes of the uij are used, the magnitudes of the displacements follow
from the VDOS curves. The measured entropy [3,4] corresponds to phonon
energies within {sd} of those of the curves from 50 to 1300K. The curves
are too soft at low energies: their harmonic heat capacity is above the
measured Cp [3] below 250K, by {c200} at 200K, {c100} at 100K and {c50}
at 50K. The mean squared displacements at 293K (Ca {ca}Aa^2,
Si {si}Aa^2, O {o}Aa^2) are {oca}, {osi} and {oo} from the mean Ueq
measured in wollastonite-1A from Willsboro, New York (Ohashi 1984, the
structure source, Table 6), {mca}, {msi} and {mo} from the isotropic B of
a crystal from Broken Hill [5] (a crystal from Scawt Hill has 24 to 25%
larger B [5]), and {hca}, {hsi} and {ho} from the mean Ueq of
wollastonite-2M [6].
"""

dyn_debye = """\
The dynamics use one Debye temperature of 539K for all elements, as the
file in NCrystal 4.4.6, taken from [1], where it is fitted to the measured
heat capacity [2] below about 15K. It describes only the lowest acoustic
modes: the Debye model ends at 46meV, while the phonons of wollastonite
reach about 137meV. The entropy at 298.15K is {s298} above the measured
one [2], and the harmonic heat capacity {c298} above the measured Cp. The
displacements are isotropic, as in that file.
"""

refs_mp = """\
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-4429,
      https://www.materialsproject.org/materials/mp-4429
 [3]: {krupka}
 [4]: R. A. Robie and B. S. Hemingway, "Thermodynamic properties of
      minerals and related substances at 298.15 K and 1 bar (10^5 pascals)
      pressure and at higher temperatures", U.S. Geological Survey
      Bulletin 2131 (1995), https://doi.org/10.3133/b2131
 [5]: Y. Ohashi and L. W. Finger, "The role of octahedral cations in
      pyroxenoid crystal chemistry. I. Bustamite, wollastonite, and the
      pectolite-schizolite-serandite series", American Mineralogist 63
      (1978) 274
 [6]: K.-F. Hesse, "Refinement of the crystal structure of wollastonite-2M
      (parawollastonite)", Zeitschrift fur Kristallographie 168 (1984) 93,
      Crystallography Open Database entry 9011452
"""

refs_debye = """\
 [1]: R. A. Robie, "Debye temperatures of selected silicate minerals",
      U.S. Geological Survey Open-File Report 88-663 (1988),
      https://doi.org/10.3133/ofr88663
 [2]: {krupka}
"""

krupka = """\
K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and
      J. Ito, "Low-temperature heat capacities and derived thermodynamic
      properties of anthophyllite, diopside, enstatite, bronzite, and
      wollastonite", American Mineralogist 70 (1985) 249"""

def read_table( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

# Cp and S (J/(K mol CaSiO3)) of K. M. Krupka et al., Am. Mineral. 70 (1985)
# 249, Table 13 (smoothed, input/krupka1985_table13.csv) at the temperatures
# below, and of R. A. Robie and B. S. Hemingway, USGS Bulletin 2131 (1995),
# p. 342 (wollastonite, above 380K, typed in here).
krupka_T = ( 20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 150, 200, 250, 298.15,
             350, 380 )
_k13 = { float( r['T_K'] ) : ( float( r['Cp'] ), float( r['S'] ) )
         for r in read_table( 'krupka1985_table13.csv' ) }
thermo_T = [ *krupka_T, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300,
             1400 ]
thermo_cp = [ *( _k13[t][0] for t in krupka_T ), 99.33, 107.40, 112.94,
              116.96, 120.02, 122.44, 124.42, 126.11, 127.60, 128.95, 130.22 ]
thermo_S = [ *( _k13[t][1] for t in krupka_T ), 109.02, 132.12, 152.22,
             169.94, 185.77, 200.05, 213.06, 225.00, 236.03, 246.30, 255.90 ]

def elements():
    return ( 'Ca', 'Si', 'O' )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def sites():
    # (element, position, uij) of the sites of Ohashi 1984, with the uij of
    # scripts/phonons.py.
    ph = phonopy_results()['sites']
    return [ ( element( lbl ), p,
               [ float( f'{u:.4g}' ) for u in ph[lbl]['uij'] ] )
             for lbl, p in ohashi.items() ]

def composer( dyn, refs, uij = True ):
    text = header.format( dyn = dyn, refs = refs.format( krupka = krupka ) )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = 2 )
    comp.set_atomsites( [ ( el, *p, *( [ u ] if uij else [] ) )
                          for el, p, u in sites() ] )
    return comp

def with_curves( comp ):
    curves = matutils.subdir( 'output' ) / 'vdos_mp.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in elements():
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    return comp

def softening( f ):
    # Relative change of the phonon energies of a data file implied by the
    # measured entropies, at thermo_T (see compare.softening_file).
    return compare.softening_file( f, thermo_T, np.asarray( thermo_S ) / 5 )

def entropy_dev( f ):
    # Largest |softening| of a data file from 50 to 1300K (wollastonite-1A
    # turns into pseudowollastonite at 1398K).
    return max( abs( d ) for t, d in zip( thermo_T, softening( f ),
                                          strict = True ) if 50 <= t <= 1300 )

def cv_excess( f, temps ):
    # Cv/Cp - 1 of a data file at temperatures of thermo_T, as percentages.
    c = compare.cv_file( f, temps ) / np.asarray(
        [ thermo_cp[thermo_T.index( t )] / 5 for t in temps ] ) - 1
    return [ f'{100 * x:.1f}%' for x in c ]

def pct( x, y ):
    return f'{100 * ( x / y - 1 ):+.0f}%'

def main():
    from plots import hesse_ueq, ohashi1984_ueq, ohashi_u
    comp = with_curves( composer( '', '' ) )
    info = comp.load( 'temp=293.15K;comp=bragg' ).info
    msd = { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }
    ref = { 'o' : ohashi1984_ueq(),
            'm' : { e : np.mean( u ) for e, u in ohashi_u()['Mn-WO'].items() },
            'h' : { e : np.mean( u ) for e, u in hesse_ueq().items() } }
    dev = { f'{k}{e.lower()}' : pct( msd[e], r[e] ) for k, r in ref.items()
            for e in elements() }
    tmp = matutils.write_ncmat( comp, fn, where = 'output' )
    c200, c100, c50 = cv_excess( tmp, ( 200, 100, 50 ) )
    dyn = dyn_mp.format( sd = f'{entropy_dev( tmp ):.1%}', c200 = c200,
                         c100 = c100, c50 = c50, ca = f'{msd["Ca"]:.4f}',
                         si = f'{msd["Si"]:.4f}', o = f'{msd["O"]:.4f}',
                         **dev )
    matutils.write_ncmat( with_curves( composer( dyn, refs_mp ) ), fn,
                          where = 'output' )
    def debye( dyn ):
        comp = composer( dyn, refs_debye, uij = False )
        for el in elements():
            comp.set_dyninfo_debyetemp( el, 539 )
        return comp
    tmp = matutils.write_ncmat( debye( '' ), fn )
    s298 = compare.entropy_file( tmp, [ 298.15 ] )[0] * 5
    c298 = compare.cv_file( tmp, [ 298.15 ] )[0] * 5 / _k13[298.15][0]
    matutils.write_ncmat( debye( dyn_debye.format(
        s298 = f'{100 * ( s298 / _k13[298.15][1] - 1 ):.0f}%',
        c298 = f'{100 * ( c298 - 1 ):.0f}%' ) ), fn )

if __name__ == '__main__':
    main()
