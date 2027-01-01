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

# Files for ncrystal-datalib (results/datalib/), with the proposed data
# file (output/Si_sg227.ncmat) as the data file of the material: the
# validation plots, the literature data sets and the other data files.

import numpy as np
import plots as P
import produce
from produce import fn

from ncdataprep import compare

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

FS = ref( [ 'C.Flensburg', 'R.F.Stewart' ], 'Lattice dynamical Debye-Waller'
          ' factor for silicon', 'Physical Review B 60 (1999) 284-291', 1999,
          '10.1103/PhysRevB.60.284' )
NILSSON = ref( [ 'G.Nilsson', 'G.Nelin' ], 'Study of the homology between'
               ' silicon and germanium by thermal-neutron spectrometry',
               'Physical Review B 6 (1972) 3777-3786', 1972,
               '10.1103/PhysRevB.6.3777' )
FLUBACHER = ref( [ 'P.Flubacher', 'A.J.Leadbetter', 'J.A.Morrison' ],
                 'The heat capacity of pure silicon and germanium and'
                 ' properties of their vibrational frequency spectra',
                 'Philosophical Magazine 4 (1959) 273-294', 1959,
                 '10.1080/14786435908233340' )
BUTT = ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis', 'G.Heger' ],
            'Compilation of temperature factors of cubic elements',
            'Acta Crystallographica A44 (1988) 396-398', 1988,
            '10.1107/S0108767387011929' )
JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Si-001 (silicon, crystal)', 'Journal of'
             ' Physical and Chemical Reference Data, Monograph 9 (1998)',
             1998, '10.18434/T42S31' )
TOGO = ref( [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
MPREF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
               'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
               'K.A.Persson' ], 'Commentary: The Materials Project: A'
             ' materials genome approach to accelerating materials'
             ' innovation', 'APL Materials 1 (2013) 011002', 2013,
             '10.1063/1.4812323' )

def export_thermo():
    T, cp = produce.flubacher()
    compare.export_literature(
        'flubacher1959_si', FLUBACHER,
        'Heat capacity of pure silicon (eleven single crystal slabs of about'
        ' 100 ohm cm, broken into pieces of about 3 mm) from 7.72 to 300.45 K'
        ' by adiabatic calorimetry, Appendix I of the publication (converted'
        ' from cal with 1 cal = 4.1840 J), sorted by temperature. Stated'
        ' accuracy 0.2% above 20 K, 0.5% from 10 to 20 K and 2% at the lowest'
        ' temperatures (p. 279). The scatter below 20 K (up to 6%) is as'
        ' printed.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : [ round( x, 5 )
                                                  for x in cp ] } ] )
    s, ds = produce.flubacher_s298()
    compare.export_literature(
        'flubacher1959_si_entropy', FLUBACHER,
        'Entropy of silicon at 298.15 K, 4.497(9) cal/(K g atom) (converted'
        ' with 1 cal = 4.1840 J), Table 5 of the publication, from the'
        ' measured heat capacity.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ], 's_J_per_K_mol' : [ round( s, 3 ) ],
            's_err_J_per_K_mol' : [ round( ds, 3 ) ] } ] )
    Tj, _, Sj = compare.janaf( 'Si-001' )
    keep = ( Tj >= 100 ) & ( Tj <= 1000 )
    compare.export_literature(
        'janaf_si001_entropy', JANAF, 'Entropy of crystalline silicon from'
        ' 100 K to 1000 K, from table Si-001 of NIST-JANAF, an evaluation of'
        ' calorimetry, so shown as calculated.', 'entropy',
        [ { 'temperatures_K' : Tj[keep], 's_J_per_K_mol' : Sj[keep] } ],
        calculated = True )

def export_msd():
    t, b, db = P.butt
    compare.export_literature(
        'butt1988_si', BUTT, 'Debye-Waller factor B of silicon at 293 K,'
        ' the value recommended in Table 1 from a compilation of X-ray,'
        ' neutron and gamma-ray diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ t ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    t, u, du = P.spackman
    compare.export_literature(
        'spackman1986_si', FS, 'Mean squared displacement of silicon from'
        ' X-ray diffraction (Ag and Mo K alpha), 0.005866(14) Aa^2, of M. A.'
        ' Spackman, Acta Cryst. A42 (1986) 271, as quoted on p. 290 of the'
        ' publication, for structure factors measured at 293 to 298 K (shown'
        ' at 293 K: that range alone spreads the value by 0.000099 Aa^2).',
        'msd', [ { 'temperatures_K' : [ t ], 'msd_AA2' : [ u ],
                   'msd_err_AA2' : [ du ] } ] )
    t, b, db = P.baisheng
    compare.export_literature(
        'baisheng1990_si', FS, 'Debye-Waller factor B of silicon at 284 K,'
        ' 0.45(2) Aa^2, from neutron powder diffraction by Z. Baisheng, Y.'
        ' Jilian, J. Lan and Y. Chuntang, Acta Cryst. A46 (1990) 435, as'
        ' quoted on p. 284 of the publication.', 'debye_waller_b',
        [ { 'temperatures_K' : [ t ], 'b_AA2' : [ b ],
            'b_err_AA2' : [ db ] } ] )
    t, b, db = P.hardy
    compare.export_literature(
        'hardy1974_si', ref( [ 'W.H.Hardy II' ], 'Debye-Waller measurements'
                             ' in silicon', 'Thesis, University of Illinois'
                             ' at Urbana-Champaign, report COO-1198-1075'
                             ' (1974)', 1974, '10.2172/4296998' ),
        'Debye-Waller factor B of silicon at 298 K, 0.470(4) Aa^2 (95%'
        ' confidence limits), from the X-ray structure factors of 2012'
        ' reflections of a single crystal (p. 14). The same work gives B from'
        ' 20 to 300 K only in figures, and finds the values below 100 K'
        ' unreliable (p. 54).', 'debye_waller_b',
        [ { 'temperatures_K' : [ t ], 'b_AA2' : [ b ],
            'b_err_AA2' : [ db ] } ] )
    t, u, du = P.fs_msd
    compare.export_literature(
        'flensburg1999_si', FS, 'Mean squared displacement of silicon at'
        ' 293 K, 0.005941(21) Aa^2 (B = 0.4691(16) Aa^2), from the frequency'
        ' distribution of their sixth-neighbour Born-von Karman model fitted'
        ' to the measured phonons, the model behind the phonon spectrum of'
        f' {fn}.', 'msd', [ { 'temperatures_K' : [ t ], 'msd_AA2' : [ u ],
                              'msd_err_AA2' : [ du ] } ], calculated = True )

def export_dispersion():
    pts = P.nilsson_points()
    series = []
    for T, bydir in pts.items():
        for dn, p in bydir.items():
            for lbl in sorted( { x[0] for x in p } ):
                q = sorted( ( x for x in p if x[0] == lbl ),
                            key = lambda x: x[1] )
                series.append( { 'temperature_K' : float( T ), 'direction' : dn,
                                 'branch' : lbl, 'xi' : [ x[1] for x in q ],
                                 'frequency_THz' : [ x[2] for x in q ] } )
    compare.export_literature(
        'nilsson1972_si', NILSSON,
        'Phonon frequencies of a single crystal of silicon measured by'
        ' inelastic neutron scattering (twin-crystal spectrometer at the R2'
        ' reactor in Studsvik) at 300 K,'
        ' Tables I and II of the publication, and at 80 K, Table II, along'
        ' [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the'
        ' cubic cell (the reduced wave vector of the publication), one series'
        ' per temperature, direction and branch, labelled as published. The'
        ' point at (0.7,0.4,0) of Table II, off these directions, is left'
        ' out.', 'dispersion', series )
    compare.export_literature(
        'parker1967_si_raman', FS,
        'Frequency of the Raman-active optical phonon of silicon at the zone'
        ' centre at 300 K, 15.595(15) THz, measured by J. H. Parker, D. W.'
        ' Feldman and M. Ashkin, Phys. Rev. 155 (1967) 712, as quoted on'
        ' p. 286 of the publication.', 'dispersion',
        [ { 'temperature_K' : 300.0, 'direction' : 'Gamma', 'method' : 'Raman',
            'xi' : [ 0.0 ], 'frequency_THz' : [ produce.raman ],
            'frequency_err_THz' : [ 0.015 ] } ] )
    calc = P.calc_bands()
    for key, ident, reference, origin, terms, stated_at in (
            ( 'bvk', 'flensburg1999_si_bvk', FS,
              'Phonon branches of silicon from the force constants of the'
              ' sixth-neighbour Born-von Karman model of the publication'
              ' (Table I), fitted to measured phonon frequencies, the Raman'
              ' frequency and the elastic constants, at a = 5.4307 Aa, the'
              f' model behind the phonon spectrum of {fn}',
              'publication-values', None ),
            ( 'phonondb', 'togo_phonondb_mp149_si', TOGO,
              'Phonon branches of silicon calculated with phonopy from the'
              ' force constants of phonondb (A. Togo, PBEsol), entry mp-149,'
              f' https://mdr.nims.go.jp/datasets/{P.phonondb_uuid}, the same'
              f' calculation as the phonon spectrum of {P.fn_pdb}',
              'CC-BY-4.0',
              f'https://mdr.nims.go.jp/datasets/{P.phonondb_uuid}' ),
            ( 'mp', 'materialsproject_mp149_si', MPREF,
              'Phonon branches of silicon calculated with phonopy from the'
              ' force constants of the Materials Project (pheasy), entry'
              ' mp-149, https://www.materialsproject.org/materials/mp-149,'
              f' the same calculation as the phonon spectrum of {P.fn_mp}',
              'CC-BY-4.0',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        series = [ { 'direction' : dn, 'xi' : b['xi'],
                     'frequency_THz' : [ x + 0.0 for x in f ] }
                   for dn, b in calc[key].items() for f in b['branches'] ]
        compare.export_literature(
            ident, reference, origin + ', along [xi,0,0] (Gamma-X), [xi,xi,0]'
            ' (Gamma-K-X) and [xi,xi,xi] (Gamma-L) in reciprocal units of the'
            ' cubic cell, xi in steps of 0.01, one series per branch, followed'
            ' through crossings by the overlap of the eigenvectors at'
            ' neighbouring wave vectors.', 'dispersion', series,
            terms = terms, stated_at = stated_at, calculated = True )

def d2( key ):
    # Largest second difference (THz) of the branches of a calculation.
    return max( b['max_second_difference']
                for b in P.calc_bands()[key].values() )

def validation( q, xs, bragg, ent ):
    lo = xs_text( xs, ( '10943002', '10943003' ) )
    rt = xs_text( xs, ( '10943004', '13733004' ) )
    line = ( 'Branches at steps of 0.01 in xi, followed through crossings by'
             ' eigenvector overlap: the largest second difference along a'
             ' branch is {:.2f} THz, and the curves were checked by eye.' )
    return f'''\
# Validation of {fn} against the total cross sections of single crystals and
# powders, the heat capacity, the entropy, the Debye-Waller factors from
# diffraction, the phonon dispersion and phonon spectra.

[[datafile]]
file = "{P.fn_pdb}"
label = "phonondb mp-149 (PBEsol)"
reason = "Phonon spectrum from the force constants of phonondb (PBEsol, \
mp-149): its transverse acoustic branches are {q['phonondb']['ta']}% below \
the measured ones (rms), so the mean squared displacement at 293K is \
{q['phonondb']['dmsd']}% above the measured one, the heat capacity \
{q['phonondb']['cv30']}% above it at 30K, and the entropy at 298K \
{q['phonondb']['s']}% high. The raw single crystal cross sections from 12meV \
to 1eV are closer to it, but only because the same measurements are 8 to \
11% above all curves above 5eV (see the plots of single crystals)."

[[datafile]]
file = "{P.fn_liu}"
label = "Liu et al. 2014 (PBEsol)"
reason = "Phonon spectrum digitised from a PBEsol calculation of Liu et al. \
2014 (one of the three volumes of their Figure 6): within 2% of phonondb in \
mean squared displacement and mean phonon energy, too soft at low energies, \
with a mean squared displacement at 293K {q['liu']['dmsd']}% above the \
measured one, a heat capacity \
{q['liu']['cv100']}% above the measured one at 100K and {q['liu']['cv30']}% \
at 30K, and an entropy at 298K {q['liu']['s']}% high."
extra = true

[[datafile]]
file = "{P.fn_mp}"
label = "Materials Project mp-149 (pheasy)"
reason = "Phonon spectrum from the force constants of the Materials Project \
(pheasy, mp-149): its transverse acoustic branches are {q['mp']['ta']}% \
below the measured ones (rms), so the mean squared displacement at 293K is \
{q['mp']['dmsd']}% above the measured one, and the heat capacity \
{q['mp']['cv30']}% above it at 30K."
extra = true

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = "Measured by Nilsson and Nelin 1972 at 300 K and 80 K, and the Raman \
frequency of Parker et al. 1967, against the branches of the force constants \
behind {fn} (Flensburg and Stewart 1999) and of the DFT calculations of \
phonondb and the Materials Project. xi is along [xi,0,0], [xi,xi,0] and \
[xi,xi,xi] in reciprocal units of the cubic cell. The transverse acoustic \
branches of {fn} are within {q['bvk']['ta']}% (rms) of the measured ones, \
those of phonondb and the Materials Project {q['phonondb']['ta']} and \
{q['mp']['ta']}% below them (11 to 12% at the X point), and their optical \
frequency at the zone centre is 2% below the Raman frequency. The phonon \
spectrum of Liu et al. 2014 is digitised from a published figure, without \
branches."

[[plot.data]]
literature = "nilsson1972_si"
extra_temperatures = [80]

[[plot.data]]
literature = "parker1967_si_raman"

[[plot.data]]
literature = "flensburg1999_si_bvk"
line = true
line_reason = "{line.format( d2( 'bvk' ) )}"
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp149_si"
line = true
line_reason = "{line.format( d2( 'phonondb' ) )}"
vdos_of_datafile = "{P.fn_pdb}"

[[plot.data]]
literature = "materialsproject_mp149_si"
line = true
line_reason = "{line.format( d2( 'mp' ) )}"
vdos_of_datafile = "{P.fn_mp}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Room temperature values from diffraction: B recommended by Butt et \
al. 1988, X-rays of Spackman 1986 (measured at 293 to 298 K, which alone \
spreads the value by 0.0001 Aa^2) and of Hardy 1974 (a single crystal, 95% \
limits), neutron powder diffraction of Baisheng et al. 1990 (Spackman and \
Baisheng et al. as quoted by Flensburg and Stewart 1999), and on request the \
value of the lattice dynamics of Flensburg and Stewart. No tabulated \
measurements at other temperatures were found. At 293 K {fn} gives \
{q['bvk']['msd']} Aa^2, {q['bvk']['dmsd']}% above the value of Butt et al. \
(1.8 standard deviations) and {q['bvk']['dspk']}% above that of Spackman, at \
298 K {q['bvk']['dhardy']}% above that of Hardy (just outside its 95% \
limits), phonondb and the Materials Project \
{q['phonondb']['msd']} Aa^2 ({q['phonondb']['dmsd']}% and \
{q['phonondb']['dspk']}% above), Liu et al. 2014 {q['liu']['msd']} Aa^2. \
With the larger displacements of these calculations the Bragg cross \
section at 293 K would be {bragg[1.0]:.0f}% lower at 1 Aa and \
{bragg[0.5]:.0f}% lower at 0.5 Aa."
xmin = 2
xmax = 900

[[plot.data]]
literature = "butt1988_si"
element = "Si"

[[plot.data]]
literature = "spackman1986_si"
element = "Si"

[[plot.data]]
literature = "baisheng1990_si"
element = "Si"

[[plot.data]]
literature = "hardy1974_si"
element = "Si"

[[plot.data]]
literature = "flensburg1999_si"
element = "Si"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Measured by Flubacher et al. 1959 on pure silicon, accurate to \
0.2% above 20 K (Cp - Cv is at most 0.1% up to 300 K). {fn} is \
{q['bvk']['cvlo']} to +{q['bvk']['cvhi']}% from the measured values from 30 \
to 300 K, outside that accuracy: its force constants describe the phonons at \
300 K, and the transverse acoustic phonons are 1% stiffer at 80 K (Cv up to \
4% high near 40 K), while on heating anharmonicity adds to the measured Cp \
(Cv 1 to 2% low at 250 to 300 K). No candidate meets the measured values \
within their accuracy. \
phonondb and the Materials Project are {q['phonondb']['cv100']}% above the \
measured values at 100 K and {q['phonondb']['cv30']}% at 30 K, Liu et al. \
2014 {q['liu']['cv100']} and {q['liu']['cv30']}%."
xmin = 5
xmax = 310

[[plot.data]]
literature = "flubacher1959_si"
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy at 298.15 K from the heat capacity measured by Flubacher \
et al. 1959, and from 100 to 1000 K that of the NIST-JANAF evaluation. {fn} \
gives the measured value at 298.15 K, phonondb and the Materials Project are \
{q['phonondb']['s']}% above it, Liu et al. 2014 {q['liu']['s']}%. On heating \
the phonons soften, which no fixed phonon spectrum follows: at \
{ent['T']} K the entropy of {fn} is {ent['bvk']:.1f}% below NIST-JANAF, as \
for phonon energies {ent['shift']:.0f}% too high. The softer DFT curves come \
closer there by accident: they are {ent['dft500']} above NIST-JANAF at \
500 K."
xmin = 50
xmax = 1000

[[plot.data]]
literature = "flubacher1959_si_entropy"
gamma = [0, 0]

[[plot.data]]
literature = "janaf_si001_entropy"
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
comment = "Phonon spectra measured by inelastic neutron scattering on a powder \
by Kim et al. 2015 (from the vector graphics of a figure, averaged over a \
wide range of momentum transfer as silicon scatters coherently, resolution \
not given), at \
100 and 300 K, and on request at 1000 and 1500 K. The spectrum of {fn} is the \
closest in shape at 100 to 300 K (rms difference 12% of the highest value, the \
DFT curves 16 to 23%), but 1.9 to 2.1% higher in mean energy (the DFT curves \
0.8 to 2.4% lower). The measured spectra at 100 to 300 K are themselves too \
soft for the measured entropy: their harmonic entropies are 7.0% (100 K) to \
1.8% (300 K) above those of NIST-JANAF, which {fn} matches within 1% in phonon \
energy, while from 600 to 1500 K they agree within 1%. The measured \
dispersion, heat capacity and Debye-Waller factors are the stronger tests."

[[plot.data]]
literature = "kim2015_si"
element = "Si"
extra_temperatures = [1000, 1500]

[[plot]]
kind = "total_xs"
title = "single crystals at 21 and 77 K"
cfg = ["temp=21K;bragg=0", "temp=77K;bragg=0"]
comment = "Single crystal of Brugger et al. 1979 (28.8 cm long), against \
the curves without Bragg scattering (bragg=0), in which coherent inelastic \
scattering is treated in the incoherent approximation. From 12 meV to 1 eV \
the measured values are {lo['bvk']} above {fn} at 21 and 77 K, and \
within {lo['dft']} of the DFT curves (phonondb, Materials Project, Liu et al. \
2014). But the same measurements are {lo['ep']} above all curves above \
5 eV, where the curves no longer depend on the phonons, and this excess is \
in the scattering: below 20 meV at 21 K, where absorption makes almost all \
of the cross section, they agree with all curves. Scaled to that level, \
the scattering of {fn} is within {lo['sbvk']:.0f}% of the measured one \
from 40 meV to 1 eV, those of the DFT curves up to {lo['sdft']:.0f}% \
below it."
xmin = 2e-3
xmax = 40

[[plot.data]]
exfor = "10943002"
note = "single crystal"

[[plot.data]]
exfor = "10943003"
note = "single crystal"

[[plot]]
kind = "total_xs"
title = "single crystals at room temperature"
cfg = ["bragg=0"]
extra_cfg = ["temp=868K;bragg=0"]
comment = "Single crystals, against the curves without Bragg scattering \
(bragg=0), in which coherent inelastic scattering is treated in the \
incoherent approximation. From 12 meV to 1 eV Brugger et al. 1979 (298 K) \
and Harvey and Mook 1982 are {rt['bvk']} above {fn}, and within \
{rt['dft']} of the DFT curves (phonondb, Materials Project, Liu et al. 2014). \
But the same measurements are {rt['ep']} above all curves above 5 eV, where \
the curves no longer depend on the phonons, and this excess is in the \
scattering (see the plot at 21 and 77 K). Scaled to that level, the scattering \
of {fn} is within {rt['sbvk']:.0f}% of the measured one from 40 meV to 1 eV, a \
flat ratio, while those of the DFT curves fall up to {rt['sdft']:.0f}% below \
it near 50 to 150 meV. Other measurements above 5 eV are only 1 to 3% above \
the curves (plot above 1 eV). The rod of Aizawa et al. 1985 and the crystal of \
Grabcev et al. 1979 are 10 to 25% below the other measurements at 25 meV to \
0.3 eV. Aizawa et al. also measured at 868 K."
xmin = 2e-3
xmax = 40

[[plot.data]]
exfor = "10943004"
note = "single crystal, 298 K"

[[plot.data]]
exfor = "13733004"
note = "single crystal"

[[plot.data]]
exfor = "22007002"
note = "rod"

[[plot.data]]
exfor = "30528003"
note = "single crystal"

[[plot.data]]
exfor = "22007003"
note = "rod"
extra = true

[[plot]]
kind = "total_xs"
title = "powders"
cfg = [""]
comment = "The powder of Adib et al. 1976 (in a perspex container) is 68 to \
70% above the curves at 2.5 to 6 meV, 18% above at 6 to 12 meV and 12 to 15% \
above from 12 meV to 5.7 eV. The transmission values of Koester et al. 1979 \
(sample form not given) are within 1.3% of the curves at 0.51 meV, 1.26 and \
5.19 eV. The early data read from curves of BNL-325 (samples not \
described) are 13 to 14% above the curves below the Bragg cut-off (2.1 meV, \
Rustad 1956) and 9% above from 12 meV to 1 eV (Rainwater et al. 1948). No \
reliable powder data test the Bragg scattering of the file."

[[plot.data]]
exfor = "30469002"
note = "powder"

[[plot.data]]
exfor = "20857018"

[[plot.data]]
exfor = "11595002"

[[plot.data]]
exfor = "11145005"

[[plot]]
kind = "total_xs"
title = "above 1 eV"
cfg = [""]
comment = "Above 1 eV the cross section no longer depends on the phonons: the \
curves tend to the free atom cross section from the bound coherent scattering \
length of silicon. The high resolution measurement of Larson et al. 1976 is \
3% above them at 5 to 200 eV, that of Alexandrov et al. 2003 within 2%."
xmin = 1
xmax = 200

[[plot.data]]
exfor = "10779002"

[[plot.data]]
exfor = "41382007"
'''

def xs_ratios():
    # Single crystals: mean measured/calculated-1 (%) from 12meV to 1eV
    # (key), from 5 to 40eV ('ep', the same for all curves within 0.1%),
    # and the lowest and highest measured/calculated-1 (%) of the
    # scattering from 40meV to 1eV relative to that at 5 to 40eV
    # ('s' + key): {subentry: {key: value}}.
    out = {}
    files = { 'liu' : P.out( P.fn_liu ), 'bvk' : P.out( fn ),
              'pdb' : P.out( P.fn_pdb ), 'mp' : P.out( P.fn_mp ) }
    for sub, T, _ in P.crystals:
        E, s, _ = compare.exfor( sub )
        sel = ( E >= 0.012 ) & ( E < 1 )
        ep = ( E >= 5 ) & ( E < 40 )
        out[sub] = { k : 100 * np.expm1( np.log(
            s[sel] / P.crystal_xs( f, T, E[sel] ) ).mean() )
                     for k, f in files.items() }
        out[sub]['ep'] = 100 * np.expm1( np.log(
            s[ep] / P.crystal_xs( files['bvk'], T, E[ep] ) ).mean() )
        for k, f in files.items():
            r = 100 * ( np.array( P.scattering_ratio( sub, T, f )[0] ) - 1 )
            out[sub][f's{k}'] = ( r.min(), r.max() )
    return out

def xs_text( xs, subs ):
    # Numbers for the comments of the plots of single crystals subs.
    def rng( key, i ):
        return min( xs[s][key][i] for s in subs )
    dft = max( abs( xs[s][k] ) for s in subs for k in ( 'liu', 'pdb', 'mp' ) )
    ep = sorted( { f'{xs[s]["ep"]:.0f}' for s in subs }, key = float )
    return { 'dft' : f'{dft:.0f}%',
             'bvk' : ' and '.join( f'{xs[s]["bvk"]:.0f}%' for s in subs ),
             'ep' : ' to '.join( ep ) + '%',
             'sbvk' : max( abs( xs[s]['sbvk'][i] ) for s in subs
                           for i in ( 0, 1 ) ),
             'sdft' : -min( rng( k, 0 ) for k in ( 'sliu', 'spdb', 'smp' ) ) }

def bragg_change():
    # Change (%, positive: lower) of the Bragg cross section at 293.15K with
    # the curve of phonondb instead of the proposed one, at 0.5 and 1 Aa.
    import NCrystal as NC
    x = { k : NC.createScatter( f'{f};temp=293.15K;comp=coh_elas' ).xsect(
        wl = [ 0.5, 1.0 ] ) for k, f in ( ( 'bvk', P.out( fn ) ),
                                          ( 'pdb', P.out( P.fn_pdb ) ) ) }
    return { w : 100 * ( 1 - p / b ) for w, p, b in zip(
        ( 0.5, 1.0 ), x['pdb'], x['bvk'], strict = True ) }

def entropy_numbers():
    # Entropy against NIST-JANAF at 1000K (proposed, %, and the shift of its
    # phonon energies that it implies, %) and of the DFT curves at 500K.
    Tj, _, Sj = compare.janaf( 'Si-001' )
    def dev( f, t ):
        return 100 * ( compare.entropy_file( f, [ t ] )[0]
                       / Sj[ Tj == t ][0] - 1 )
    E, g = compare.full_vdos( P.out( fn ) )
    shift = 100 * -compare.softening( E, g, [ 1000.0 ],
                                      [ Sj[ Tj == 1000 ][0] ] )[0]
    d = [ dev( P.out( f ), 500 ) for f in ( P.fn_liu, P.fn_pdb, P.fn_mp ) ]
    return { 'T' : 1000, 'bvk' : -dev( P.out( fn ), 1000 ), 'shift' : shift,
             'dft500' : f'{min( d ):.1f} to {max( d ):.1f}%' }

def export_kim():
    # Phonon spectra of Kim et al. 2015 at 100, 300 (refrigerator), 1000 and
    # 1500K, at the digitised points (energies above 0).
    series = []
    for r in produce.table( P.kim_file ):
        t = float( r['T_K'] )
        if t in ( 100, 300, 1000, 1500 ) and float( r['energy_meV'] ) > 0:
            if not series or series[-1]['temperature_K'] != t:
                series.append( { 'temperature_K' : t, 'energy_meV' : [],
                                 'dos' : [] } )
            series[-1]['energy_meV'].append( float( r['energy_meV'] ) )
            series[-1]['dos'].append( max( float( r['dos_per_meV'] ), 0.0 ) )
    compare.export_literature(
        'kim2015_si', ref(
            [ 'D.S.Kim', 'H.L.Smith', 'J.L.Niedziela', 'C.W.Li',
              'D.L.Abernathy', 'B.Fultz' ], 'Phonon anharmonicity in silicon'
            ' from 100 to 1500 K', 'Physical Review B 91 (2015) 014307', 2015,
            '10.1103/PhysRevB.91.014307' ),
        'Phonon density of states of silicon powder measured by inelastic'
        ' neutron scattering (incident energy 97.5 meV) at 100 and 300 K in'
        ' a closed-cycle refrigerator and at 1000 and 1500 K in a furnace,'
        ' corrected for background, multiple and multiphonon scattering and'
        ' averaged over 10 1/Aa of momentum transfer, normalised to unity.'
        ' The resolution is not given. Extracted by a script from the vector'
        ' graphics of Fig. 1 of the preprint of 8 October 2014'
        ' (https://www.osti.gov/servlets/purl/1185765, points every 1 meV),'
        ' negative values set to zero.', 'dos', series,
        internal_note = 'Vertices of the curves from the PDF, see'
        ' input/kim2015_fig1.csv and scripts/fetch.py.' )

def main():
    cs = produce.curves()
    q = { k : produce.numbers( c ) for k, c in cs.items() }
    for k in ( 'bvk', 'phonondb', 'mp' ):
        rms, _ = produce.ta_rms( k )
        q[k]['ta'] = f'{rms:.0f}' if k != 'bvk' else f'{rms:.1f}'
    t, b, _ = P.hardy
    d = produce.msd( P.out( fn ), t ) / ( b * P.B2U ) - 1
    q['bvk']['dhardy'] = f'{100 * d:.1f}'
    compare.export_validation( fn, validation(
        q, xs_ratios(), bragg_change(), entropy_numbers() ) )
    for f in ( P.fn_liu, P.fn_pdb, P.fn_mp ):
        compare.export_datafile( f )
    export_thermo()
    export_msd()
    export_dispersion()
    export_kim()
