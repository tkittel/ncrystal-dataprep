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

# Plots for the README: Bragg cross sections of the structures compared,
# check of the uij orientation, VDOS of the candidates, msd against the
# measured displacements, neutron-weighted DOS, total cross sections. Also
# the validation files for ncrystal-datalib (results/datalib/).

import json

import NCrystal as NC
import numpy as np
import produce
from measured import element_ueq, to_modes, uij_sets
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'LiFePO4'
elements = ( 'Li', 'Fe', 'P', 'O' )
fractions = { 'Li' : 1 / 7, 'Fe' : 1 / 7, 'P' : 1 / 7, 'O' : 4 / 7 }
hall = 292
labels = { 'mace-omat-0_2x3x3' : 'MACE-OMAT-0', 'mace-mpa-0' : 'MACE-MPA-0',
           'sevennet-ompa' : 'SevenNet-MF-ompa (MPA)',
           'sevennet-omat' : 'SevenNet-MF-ompa (OMat24 head)',
           'mattersim-5m' : 'MatterSim v1 5M' }

def out( f ):
    # Data files: the proposed one in results/, the candidates in output/.
    return matutils.subdir( 'results' if f == fn else 'output' ) / f

def files():
    # (label, path) of the proposed file and of the candidates.
    res = [ ( compare.proposed( labels[produce.proposed] ), out( fn ) ) ]
    for m in produce.others:
        f = out( fn.replace( '.ncmat', f'_{m}.ncmat' ) )
        if f.exists():
            res.append( ( compare.candidate( labels[m] ), f ) )
    return res

def structures():
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' )
    res = [ ( 'COD 4001849 (Janssen 2013, neutron), data file', new, '-' ) ]
    for lbl, f in ( ( 'COD 4001847 (Janssen 2013, X-ray)', 'cod_4001847.cif' ),
                    ( 'COD 4001845 (Janssen 2013, X-ray)', 'cod_4001845.cif' ),
                    ( 'COD 2100916 (Streltsov 1993, X-ray)',
                      'cod_2100916.cif' ),
                    ( 'COD 2018541 (Dal Bo 2012, oxidised)',
                      'cod_2018541.cif' ),
                    ( 'mp-19017 (relaxed)', 'mp-19017.cif' ) ):
        res.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return res

def plot_structures( structs ):
    plt = plots.plt()
    wl = np.linspace( 0.5, 11.0, 1051 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            si = m.info.structure_info
            print( f'{lbl}: V={si["volume"]:.2f}Aa^3, density '
                   f'{m.info.density:.4f}, Bragg mean |difference| '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    s = [ ( el, p[:3], p[3] ) for el, *p in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el in ( 'O', 'Li' )
               else u ) for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O and Li negated', flip ) ):
        dev, n = compare.check_uij( out( fn ), ss, hall, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )
    nouij = review.composer( '', produce.cell, produce.spacegroup,
                             [ x[:4] for x in produce.site_list() ] )
    nouij.transfer_dyninfo_objects( NC.createInfo( str( out( fn ) ) ),
                                    strict = True )
    wl = np.linspace( 0.5, 11.0, 1051 )
    a = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = wl )
    b = NC.directLoad( nouij.create_ncmat(), 'temp=293.15K;comp=bragg'
                       ).scatter.xsect( wl = wl )
    print( 'Bragg cross section without uij: mean |difference| '
           f'{np.abs( b - a ).mean() / a.mean():.2%} (0.5-11Aa)' )

def curves():
    return [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
             for lbl, f in files() ]

def measured_msd():
    return [ ( compare.measured( f'{lbl}, {probe}' ), t, element_ueq( s ) )
             for lbl, t, probe, s in uij_sets() ]

def plot_nw():
    # Neutron-weighted DOS (4 meV FWHM) of the candidates, with the peaks
    # and the gap named in the text of Goel et al. 2014 (300K, IN4C).
    plt = plots.plt()
    E = np.arange( 0.5, 160, 0.25 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( curves(), compare.styles(
            [ lb for lb, _ in files() ] ), strict = True ):
        ax.plot( E, compare.neutron_weighted( c, fractions, E, 4.0 ),
                 label = lbl, **st )
    for p in ( 25, 55, 75, 120 ):
        ax.axvline( p, color = 'k', lw = 0.5, ls = ':' )
    ax.axvspan( 85, 105, color = '0.9' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'Neutron-weighted DOS [arb.]' )
    ax.set_title( 'Dotted: peaks, grey: gap, named by Goel et al. 2014 '
                  '(text)', fontsize = 8 )
    ax.set_xlim( 0, 160 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'neutron_weighted.svg' )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        m = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                       for ai in info.atominfos )
        s = 7 * compare.entropy_file( f, [ 298.15 ] )[0]
        cv = 7 * compare.cv_file( f, [ 10, 20, 50, 100, 200, 300 ] )
        print( f'{lbl}: density {info.density:.4f}, msd 293.15K {m}, '
               f'S(298.15K) {s:.2f} J/(K mol f.u.), Cv(10,20,50,100,200,'
               f'300K) ' + ' '.join( f'{x:.3g}' for x in cv ) )
        info20 = NC.createInfo( f'{f};temp=20K' )
        print( '   msd 20K: ' + ', '.join(
            f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
            for ai in info20.atominfos ) )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANSSEN = ref( [ 'Y.Janssen', 'D.Santhanagopalan', 'D.Qian', 'M.Chi',
                 'X.Wang', 'C.Hoffmann', 'Y.S.Meng', 'P.G.Khalifah' ],
               'Reciprocal Salt Flux Growth of LiFePO4 Single Crystals with'
               ' Controlled Defect Concentrations', 'Chemistry of Materials'
               ' 25 (2013) 4574-4584', 2013, '10.1021/cm4027682' )
TOFT = ref( [ 'R.Toft-Petersen', 'M.Reehuis', 'T.B.S.Jensen', 'N.H.Andersen',
              'J.Li', 'M.D.Le', 'M.Laver', 'C.Niedermayer', 'B.Klemke',
              'K.Lefmann', 'D.Vaknin' ], 'Anomalous magnetic structure and'
            ' spin dynamics in magnetoelectric LiFePO4', 'Physical Review B'
            ' 92 (2015) 024404', 2015, '10.1103/PhysRevB.92.024404' )
DALBO = ref( [ 'F.Dal Bo', 'F.Hatert' ], 'Li0.97FeII0.79FeIII0.15(PO4), a'
             ' new oxidized triphylite-type phosphate', 'Acta'
             ' Crystallographica C 68 (2012) i53-i55', 2012,
             '10.1107/S0108270112026649' )
STAN = ref( [ 'T.N.Stanislavchuk', 'D.S.Middlemiss', 'J.S.Syzdek',
              'Y.Janssen', 'R.Basistyy', 'A.A.Sirenko', 'P.G.Khalifah',
              'C.P.Grey', 'R.Kostecki' ], 'Infrared-active optical phonons in'
            ' LiFePO4 single crystals', 'Journal of Applied Physics 122'
            ' (2017) 045107', 2017, '10.1063/1.4995282' )
OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of LiFePO4'
        ' from the machine-learned potential MACE-OMAT-0, for '
        f'{fn}', 'publication' : 'ncrystal-dataprep (materials/'
        f'{fn.removesuffix( ".ncmat" )})', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        f'materials/{fn.removesuffix( ".ncmat" )}/README.md#own-calculation' }

LOOS = ref( [ 'S.Loos', 'D.Gruner', 'M.Abdel-Hafiez', 'J.Seidel', 'R.Huttl',
              'A.U.B.Wolter', 'K.Bohmhammel', 'F.Mertens' ], 'Heat capacity'
            ' (Cp) and entropy of olivine-type LiFePO4 in the temperature'
            ' range (2 to 773) K', 'Journal of Chemical Thermodynamics 85'
            ' (2015) 77-85', 2015, '10.1016/j.jct.2015.01.007' )

SETS = ( ( 'janssen2013_lifepo4_neutron', JANSSEN, 'neutron diffraction on'
           ' a single crystal (TOPAZ, SNS) at 293 K, as in COD 4001849' ),
         ( 'toftpetersen2015_lifepo4', TOFT, 'neutron diffraction on a single'
           ' crystal (E5, HZB) at room temperature (300 K), Table I of the'
           ' publication' ),
         ( 'janssen2013_lifepo4_xray', JANSSEN, 'X-ray diffraction on a single'
           ' crystal at 293 K, as in COD 4001847' ),
         ( 'dalbo2012_lifepo4', DALBO, 'X-ray diffraction on a single crystal'
           ' of oxidised natural triphylite (Li0.97Fe0.94PO4) at 293 K, as in'
           ' COD 2018541' ) )

def export_msd():
    for ( ident, r, how ), ( _, t, _, s ) in zip( SETS, uij_sets(),
                                                  strict = True ):
        u = element_ueq( s )
        for el in elements:
            ss = [ k for k in s if k.rstrip( '123' ) == el ]
            avg = ( f' (mean of the Ueq of {", ".join( ss )}, weighted by'
                    ' multiplicity)' if len( ss ) > 1 else '' )
            compare.export_literature(
                f'{ident}_{el.lower()}', r,
                f'Mean squared displacement (Ueq) of {el} in LiFePO4 from '
                f'{how}{avg}.', 'msd',
                [ { 'temperatures_K' : [ float( t ) ],
                    'msd_AA2' : [ round( u[el], 5 ) ] } ] )

def export_uij():
    pos = list( produce.sites['Li'] )
    for ( ident, r, how ), ( _, t, _, s ) in list( zip(
            SETS, uij_sets(), strict = True ) )[:2]:
        compare.export_literature(
            f'{ident}_uij_li', r, 'Anisotropic displacements of Li in LiFePO4'
            f' from {how}.', 'uij',
            [ { 'site' : 'Li', 'position' : pos, 'component' : c,
                'temperatures_K' : [ float( t ) ], 'uij_AA2' : [ v ] }
              for c, v in zip( ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ),
                               s['Li'], strict = True ) ] )

def thin( v ):
    # Every second point of the 0.02 grid of phonons.py, and the zone
    # boundary: the file of the calculated branches stays below 100 kB.
    return [ *v[:-1:2], v[-1] ]

def export_dispersion():
    irrep = { 'a' : 'B3u', 'b' : 'B2u', 'c' : 'B1u' }
    series = []
    for ax, modes in to_modes().items():
        for n, w in modes:
            series.append( { 'direction' : 'Gamma', 'method' : 'IR',
                             'branch' : f'{irrep[ax]} {n}' if n
                             else f'{irrep[ax]} (broad)',
                             'xi' : [ 0.0 ], 'wavenumber_invcm' : [ w ] } )
    compare.export_literature(
        'stanislavchuk2017_lifepo4', STAN, 'Frequencies of the transverse'
        ' optical modes of LiFePO4 at 300 K, polarised along a (B3u), b'
        ' (B2u) and c (B1u), from spectroscopic ellipsometry on single'
        ' crystals, Table I of the publication, labelled by the numbers of'
        ' the publication. The broad feature at 372 cm-1 along c has no'
        ' number.', 'dispersion', series )
    b = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )['bands']
    compare.export_literature(
        'ncrystal_dataprep_maceomat_lifepo4', OWN, 'Phonon branches of'
        ' LiFePO4 calculated with phonopy from the machine-learned potential'
        ' MACE-OMAT-0 (positions relaxed in the cell of COD 4001849, 2x3x3'
        ' supercell), the calculation behind the VDOS of the data file,'
        ' along (xi,0,0) (Gamma-X), (0,xi,0) (Gamma-Y) and (0,0,xi)'
        ' (Gamma-Z), xi in steps of 0.04 to 0.48 and 0.5, one series per'
        ' branch, followed'
        ' through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors. No longitudinal optical splitting (no'
        ' Born charges). How it was done: the section Own calculation of the'
        ' reference.', 'dispersion',
        [ { 'direction' : dn, 'xi' : thin( d['xi'] ),
            'frequency_THz' : [ round( x, 2 ) for x in thin( f ) ] }
          for dn, d in b.items() for f in d['branches'] ],
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    return max( d['max_second_difference'] for d in b.values() )

def loos():
    # Table 8 of Loos et al. 2015: T (K), Cp (J/(K mol) of LiFePO4).
    d = np.genfromtxt( matutils.subdir( 'input' ) / 'loos2015_table8.csv',
                       delimiter = ',', comments = '#', skip_header = 9,
                       usecols = ( 0, 1 ) )
    return d[:,0], d[:,1]

def export_cp():
    T, cp = loos()
    o = np.argsort( T, kind = 'stable' )
    compare.export_literature(
        'loos2015_lifepo4', LOOS, 'Heat capacity Cp of LiFePO4 powder'
        ' (hydrothermal synthesis, crystallites of about 70 nm), per mol of'
        ' LiFePO4, Table 8 of the publication: relaxation calorimetry from 2'
        ' to 300 K and differential scanning calorimetry from 283 to 773 K.'
        ' Stated uncertainty 7% below 20 K and 2% above.', 'heat_capacity',
        [ { 'temperatures_K' : T[o], 'cp_J_per_K_mol' : cp[o] } ] )

def cp_comment():
    t, cp = loos()
    def dev( f, lo, hi ):
        m = ( t >= lo ) & ( t <= hi )
        return 100 * ( compare.cv_file( f, t[m] ) * 7 / cp[m] - 1 ).mean()
    def pc( x ):
        return f'{x:+.1f}%'
    c = { m : dev( out( fn.replace( '.ncmat', f'_{m}.ncmat' ) ), 100, 300 )
          for m in produce.others }
    return ( 'Measured on a powder of crystallites of about 70 nm (Loos et'
             ' al. 2015, uncertainty 2% above 20 K). The peak at 49 K is the'
             ' antiferromagnetic order of Fe, which the phonon spectra do not'
             ' contain, so below about 100 K the measured values are higher.'
             ' From 100 to 300 K the curve is'
             f' {pc( dev( out( fn ), 100, 300 ) )} from the measured values'
             ' on average, as expected for a heat capacity at constant volume'
             ' compared with one at constant pressure. The data files of'
             ' the other potentials (on request) give '
             + ', '.join( f'{pc( c[m] )} ({labels[m]})'
                          for m in produce.others )
             + ': MACE-MPA-0 is above the measured values, which a'
             ' harmonic heat capacity can not be. Above room temperature the'
             ' measured values rise beyond the classical limit of 3R per'
             ' atom (185.5 J/(K mol) at 760 K, against 174.6), so the harmonic'
             ' curve is 12% low at 700 K: LiFePO4 is strongly anharmonic'
             ' there. No electronic term is added, as LiFePO4 is an'
             ' insulator (the linear term that Loos et al. fit below 10 K'
             ' they ascribe to electronic states of defects).' )

def export_modes():
    # Zone-centre infrared modes of the candidate potentials and of the
    # hybrid DFT of Stanislavchuk et al. 2017, for the dispersion plot.
    irrep = { 'a' : 'B3u', 'b' : 'B2u', 'c' : 'B1u' }
    import validate
    from measured import to_modes_dft
    compare.export_literature(
        'stanislavchuk2017_lifepo4_dft', STAN, 'Frequencies of the'
        ' transverse optical modes of LiFePO4 calculated with hybrid density'
        ' functional theory at the measured cell of 300 K, Table I of the'
        ' publication, labelled by the numbers of the publication.',
        'dispersion',
        [ { 'direction' : 'Gamma',
            'branch' : f'{irrep[ax]} {n}', 'xi' : [ 0.0 ],
            'wavenumber_invcm' : [ w ] }
          for ax, modes in to_modes_dft().items() for n, w in modes ],
        calculated = True )
    ids = {}
    for m in produce.others:
        r = json.loads( ( out( f'mlip_{m}' ) / 'phonons.json' ).read_text() )
        ident = f'ncrystal_dataprep_{m.replace( "-", "" )}_lifepo4'
        ids[m] = ident
        compare.export_literature(
            ident, OWN | { 'title' : 'Phonons of LiFePO4 from the'
                           f' machine-learned potential {labels[m]}, for'
                           ' the candidate data file'
                           f' {fn.replace( ".ncmat", f"_{m}.ncmat" )}' },
            'Frequencies of the transverse optical modes of LiFePO4 at the'
            ' zone centre, calculated with phonopy from the machine-learned'
            f' potential {labels[m]} (positions relaxed in the cell of COD'
            ' 4001849, 1x2x2 supercell), the calculation behind the VDOS of'
            ' that candidate data file, numbered in order of energy within'
            ' each representation.', 'dispersion',
            [ { 'direction' : 'Gamma', 'branch' : f'{irrep[ax]} {i + 1}',
                'xi' : [ 0.0 ], 'wavenumber_invcm' : [ round( w, 1 ) ] }
              for ax in irrep
              for i, w in enumerate( validate.calc_axis_modes( r, ax ) ) ],
            calculated = True, terms = 'Apache-2.0',
            stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    return ids

def msd293( f ):
    info = NC.createInfo( f'{f};temp=293.15K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def texts():
    # Comments of the validation plots, with numbers from the data.
    msd = msd293( out( fn ) )
    sets = uij_sets()
    u = [ element_ueq( s ) for _, _, _, s in sets ]
    cand = { m : msd293( out( fn.replace( '.ncmat', f'_{m}.ncmat' ) ) )
             for m in produce.others }
    ref = { e : 0.5 * ( u[0][e] + u[1][e] ) for e in elements }
    def pc( x ):
        return f'{100 * x:+.1f}%'
    msd_comment = {}
    for e in elements:
        msd_comment[e] = (
            f'Room temperature refinements of single crystals: neutrons'
            f' (Janssen et al. 2013, Toft-Petersen et al. 2015, shown) and'
            f' X-rays (Janssen et al. 2013, Dal Bo and Hatert 2012, oxidised'
            f' natural triphylite, on request). At 293.15 K {fn} is'
            f' {pc( msd[e] / u[0][e] - 1 )} and {pc( msd[e] / u[1][e] - 1 )}'
            f' from the two neutron values, which differ by'
            f' {100 * abs( u[0][e] / u[1][e] - 1 ):.0f}%. The phonons are'
            ' harmonic, at the measured cell: no measurement at other'
            ' temperatures was found.' )
    msd_comment['Fe'] += ( ' The modes of Fe are the lowest, where machine-'
                           'learned potentials differ most: the data files'
                           ' of the other potentials (on request) give '
                           + ', '.join( pc( cand[m]['Fe'] / ref['Fe'] - 1 )
                                        for m in produce.others )
                           + ' against the mean of the neutron values.' )
    uij_comment = ( 'Neutron diffraction on single crystals at room'
                    ' temperature: Janssen et al. 2013 (the uij of the data'
                    ' file) and Toft-Petersen et al. 2015 (on request). The'
                    ' curves have the shape of the refinement of Janssen et'
                    ' al., scaled to the mean squared displacement of the'
                    ' phonon spectrum of Li. The two refinements differ in'
                    ' anisotropy (0.54 and 0.75, eigenvalue range over'
                    ' mean, the phonons 0.72), but the uij change the Bragg'
                    ' cross section by only 0.3% on average.' )
    vdos_reason = ( 'The measured spectrum (Goel et al. 2014, 300 K) is'
                    ' neutron-weighted and only shown in a figure, and the'
                    ' Fe partial spectrum of Rulev et al. 2025 (nuclear'
                    ' resonant scattering) was measured in an operando'
                    ' battery cell, also only in a figure.' )
    vdos_comment = ( 'Harmonic phonons of the machine-learned potential'
                     ' MACE-OMAT-0 at the measured cell. Weighted by the'
                     ' neutron cross sections and broadened by 4 meV, the'
                     ' curves have peaks at 26, 55, 70 to 76, 112 and 133'
                     ' meV and a gap from 81 to 107 meV, where Goel et al.'
                     ' name measured peaks at 25, 55, 75 and 120 meV and a'
                     ' gap from 85 to 105 meV. The Fe curve has peaks at 16'
                     ' and 22 meV, as the nuclear resonant data (near 15'
                     ' and 20 meV).' )
    disp_comment = ( 'Transverse optical modes at the zone centre, measured'
                     ' at 300 K by infrared ellipsometry on single crystals'
                     ' (Stanislavchuk et al. 2017), against the branches of'
                     ' the calculation behind the phonon spectra of'
                     f' {fn} (MACE-OMAT-0, no longitudinal optical'
                     ' splitting). Gamma-X, Gamma-Y and Gamma-Z are along a,'
                     ' b and c, and the modes polarised along a, b and c are'
                     ' B3u, B2u and B1u. Assigned in order of energy within'
                     ' each representation as in the publication, the 31'
                     ' calculated modes are 3.7% below the measured ones on'
                     ' average (4.0% mean absolute difference, the hybrid'
                     ' DFT of the publication +1.6% and 5.0%). The candidate'
                     ' potentials give -5.0% (SevenNet-MF-ompa, OMat24'
                     ' head), -5.9% (MatterSim) and -9.8% (MACE-MPA-0), and'
                     ' those trained on the Materials Project data only -12'
                     ' to -19%. Their modes and those of the hybrid DFT are'
                     ' shown on request.' )
    datafiles = ''.join( f"""
[[datafile]]
file = "{fn.replace( '.ncmat', f'_{m}.ncmat' )}"
label = "{labels[m]}"
reason = "{reason[m]}"
extra = true
""" for m in produce.others )
    return ( msd_comment, uij_comment, vdos_reason, vdos_comment,
             disp_comment, datafiles )

reason = {
    'sevennet-omat' : 'Phonons of the potential SevenNet-MF-ompa (OMat24'
    ' head), trained on the same data with another architecture: zone-centre'
    ' modes 5.0% low (MACE-OMAT-0 3.7%), msd of Li and Fe at 293 K 10 and 11%'
    ' above the mean of the neutron refinements (MACE-OMAT-0 2 and 3%). Its'
    ' heat capacity is close to that of MACE-OMAT-0.',
    'mattersim-5m' : 'Phonons of the potential MatterSim v1 5M: zone-centre'
    ' modes 5.9% low, msd of Fe, P and O at 293 K 12 to 23% above the mean of'
    ' the neutron refinements, heat capacity from 100 to 300 K slightly above'
    ' the measured one.',
    'mace-mpa-0' : 'Phonons of the potential MACE-MPA-0 (Materials Project and'
    ' Alexandria data): zone-centre modes 9.8% low, msd at 293 K 10 to 20%'
    ' above the mean of the neutron refinements, heat capacity from 100 to'
    ' 300 K 5% above the measured one.' }

def msd_data( ident, e, extra ):
    x = '\nextra = true' if extra else ''
    return f'''
[[plot.data]]
literature = "{ident}_{e.lower()}"
element = "{e}"{x}
'''

CAND_BRANCH = ( 'Numbered in order of energy within each representation, as'
                ' Stanislavchuk et al. 2017 assign the measured modes.' )
DFT_BRANCH = ( 'The mode numbers of Table I of the publication, which gives'
               ' the calculated and measured modes side by side.' )

def datalib( d2 ):
    ( msd_comment, uij_comment, vdos_reason, vdos_comment, disp_comment,
      datafiles ) = texts()
    msd_plots = '\n'.join( f"""
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = "{msd_comment[e]}"
xmin = 5
xmax = 600
{''.join( msd_data( ident, e, i > 1 )
          for i, ( ident, _, _ ) in enumerate( SETS ) )}""" for e in elements )
    uij_reason = ( 'A curve and a measured value for each of the six'
                   ' components of the uij of Li, whose site has no symmetry'
                   ' constraint.' )
    line_reason = ( 'Branches at steps of 0.04 in xi, followed through'
                    ' crossings by the overlap of the eigenvectors: the'
                    ' largest second difference along a branch is'
                    f' {d2:.2f} THz, and the curves were checked by eye.' )
    ids = export_modes()
    export_cp()
    modes = ''.join( f"""
[[plot.data]]
literature = "{ids[m]}"
note = "{labels[m]}"
extra = true
branch_reason = "{CAND_BRANCH}"
""" for m in produce.others )
    text = f"""# Validation of {fn}: measured
# displacements, zone-centre phonon frequencies and heat capacity.
{datafiles}{msd_plots}
[[plot]]
kind = "uij"
title = "anisotropic displacements of Li"
cfg = [""]
comment = "{uij_comment}"
xmin = 5
xmax = 600
max_shown = 12
max_shown_reason = "{uij_reason}"

[[plot.data]]
literature = "janssen2013_lifepo4_neutron_uij_li"

[[plot.data]]
literature = "toftpetersen2015_lifepo4_uij_li"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "{vdos_reason}"
comment = "{vdos_comment}"

[[plot]]
kind = "dispersion"
title = "zone-centre infrared modes"
directions = ["Gamma-X", "Gamma-Y", "Gamma-Z"]
comment = "{disp_comment}"

[[plot.data]]
literature = "stanislavchuk2017_lifepo4"

[[plot.data]]
literature = "ncrystal_dataprep_maceomat_lifepo4"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "stanislavchuk2017_lifepo4_dft"
extra = true
branch_reason = "{DFT_BRANCH}"
{modes}
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{cp_comment()}"
xmin = 2
xmax = 780

[[plot.data]]
literature = "loos2015_lifepo4"
divide_by = 7
gamma = [0, 0]
"""
    compare.export_validation( fn, text )
    for m in produce.others:
        f = fn.replace( '.ncmat', f'_{m}.ncmat' )
        if out( f ).exists():
            compare.export_datafile( f )

def main():
    structs = structures()
    plot_structures( structs )
    check_uij()
    review.plot_vdos( curves(), fractions, 0.15 )
    review.plot_msd( files(), elements, measured_msd(), tmax = 600 )
    plot_nw()
    review.plot_xs( [ ( 'LiFePO4_sg62_LithiumIronPhosphate.ncmat',
                        out( fn ), '-' ) ], ( 293.15, 20 ) )
    summary()
    export_msd()
    export_uij()
    datalib( export_dispersion() )

if __name__ == '__main__':
    main()
