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



# Writes ZnF2_sg136_ZincFlouride.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file ZnF2_sg136_ZincFlouride.ncmat: the same
# structure with F at the representative position of the CIF file, the
# shapes of the anisotropic displacements (uij) measured by O'Toole and
# Streltsov (2001), VDOS curves of phonondb mp-1873 with the phonon
# energies scaled to the measured heat capacity and Raman frequencies (see
# scales()), and a header following docs/ncmat_style.md. Also the same
# with the unscaled phonondb curves (_phonondb.ncmat) and with those of the
# Materials Project (_mp.ncmat), the alternatives on the validation page,
# and with the curves of the file of NCrystal (_uij.ncmat, for
# comparisons).

import csv
import textwrap

import numpy as np
from scipy.optimize import minimize_scalar

from ncdataprep import compare, matutils, phonons, review

fn = 'ZnF2_sg136_ZincFlouride.ncmat'
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_uij = fn.replace( '.ncmat', '_uij.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fractions = { 'Zn' : 1 / 3, 'F' : 2 / 3 }
cell = { 'a' : 4.7048, 'b' : 4.7048, 'c' : 3.1338, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Zn' : ( 0, 0, 0 ), 'F' : ( 0.3024, 0.3024, 0 ) }
hall = 419   # spglib, P4_2/mnm
phonondb_uuid = 'e9b6a153-cb57-4617-9c5d-51f828920c87'
# Energies (eV) below e1 are scaled by the low factor, those above e2 by
# the high one, linear in between (phonons.warp).
e1, e2 = 0.015, 0.030
# Raman modes above e2 used for the high factor.
raman_high = ( 'Eg', 'A1g', 'B2g' )
THZ_PER_INVCM = 0.0299792458
CAL = 4.184

header = """
Zinc fluoride (ZnF2, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to 1145K.

Structure converted from:

   "Rutile-type compounds. IV. SiO2, GeO2 and a comparison with other
    rutile-type structures"
   Baur, W. H. and Khan, A. A. [Acta Crystallographica B 27, 1971]
   DOI: https://dx.doi.org/10.1107/S0567740871005466
   Crystallography Open Database entry 9007539
   https://www.crystallography.net/cod/9007539.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2103615.html
   https://www.crystallography.net/cod/9009079.html
   https://www.materialsproject.org/materials/mp-1873

DYNAMICS

WRAP The shapes of the anisotropic displacements (uij) are those measured
by synchrotron X-ray diffraction on a single crystal at 293K [OTS]. Only
the shapes are used, the magnitudes of the displacements follow from the
VDOS curves.

References:
REFERENCES"""

dyn_fit = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-1873 (with Born charges) in phonondb [PHONONDB],
with all phonon energies scaled: those above {e2:.0f}meV by {shi:.3f}, the
mean ratio of the measured Raman frequencies of the Eg, A1g and B2g modes
[RAMAN] to the calculated ones, and those below {e1:.0f}meV by {slo:.3f}
(linear in between), fitted to the heat capacity measured from 11 to
150K [CP]. Unscaled, the calculated harmonic heat capacity is above the
measured one by {c20u:.0%} at 20K and {c50u:.0%} at 50K. Scaled, it is
within {cmax:.1%} of it from 15 to 150K, and its entropy at 298.16K is
{s298:+.1%} from the measured one. From 150 to 300K it is {chi0:.1%} to
{chi1:.1%} below the measured heat capacity, more than Cp-Cv estimated
with a calculated thermal expansion [GAN] ({ccv:.1%} of Cp at 299K). The
measured infrared TO frequencies from 30 to 48meV [RAMAN] are matched
within {iru:.1%} unscaled, and exceeded by {irs0:.1%} to {irs1:.1%} scaled.
The mean squared displacements at 293K are {mzn}Aa^2 (Zn) and {mf}Aa^2
(F), while X-ray diffraction gives 0.0088 (Zn) and 0.0123Aa^2 (F) [OTS].
"""

dyn_pdb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-1873 (with Born charges) in phonondb [PHONONDB].
Their harmonic heat capacity is above the measured one [CP] by {c20:.0%}
at 20K and {c50:.0%} at 50K, and their entropy at 298.16K {s298:+.1%} from
the measured one. The mean squared displacements at 293K are {mzn}Aa^2
(Zn) and {mf}Aa^2 (F), while X-ray diffraction gives 0.0088 (Zn) and
0.0123Aa^2 (F) [OTS].
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-1873 of the Materials Project [MP] (pheasy, with the Born
charges and dielectric tensor of the same calculation). Their harmonic heat
capacity is above the
measured one [CP] by {c20:.0%} at 20K and {c50:.0%} at 50K, and their
entropy at 298.16K {s298:+.1%} from the measured one. The mean squared
displacements at 293K are {mzn}Aa^2 (Zn) and {mf}Aa^2 (F), while X-ray
diffraction gives 0.0088 (Zn) and 0.0123Aa^2 (F) [OTS].
"""

dyn_old = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files
from phonondb [PHONONDB2018] and OCLIMAX [OCLIMAX] software by Kemal
Ramic from ESS Spallation Physics group. Their harmonic heat capacity is
above the measured one [CP] by {c20:.0%} at 20K and {c50:.0%} at 50K, and
their entropy at 298.16K {s298:+.1%} from the measured one. The mean
squared displacements at 293K are {mzn}Aa^2 (Zn) and {mf}Aa^2 (F), while
X-ray diffraction gives 0.0088 (Zn) and 0.0123Aa^2 (F) [OTS].
"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
 https://doi.org/10.1016/j.scriptamat.2015.07.021""",
    'PHONONDB' : f"""\
phonondb of A. Togo, ZnF2 (mp-1873):
https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'PHONONDB2018' : f"""\
Kyoto University database of phonon calculations (phonondb), files
for ZnF2 (mp-1873) of its version of 2018-04-17. A later version is
at: https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'MP' : """\
Materials Project, phonons of ZnF2 (mp-1873):
https://www.materialsproject.org/materials/mp-1873""",
    'RAMAN' : """\
Porto, S. P. S., Fleury, P. A. and Damen, T. C., "Raman spectra of
TiO2, MgF2, ZnF2, FeF2, and MnF2", Physical Review 154 (1967) 522,
https://doi.org/10.1103/PhysRev.154.522""",
    'CP' : """\
Stout, J. W. and Catalano, E., "Heat capacity of zinc fluoride from 11
to 300K. Thermodynamic functions of zinc fluoride ...", Journal of
Chemical Physics 23 (1955) 2013, https://doi.org/10.1063/1.1740657""",
    'GAN' : """\
Gan, C. K., Al-Sharif, A. I., Al-Shorman, A. and Qteish, A., "A
first-principles investigation of the linear thermal expansion
coefficients of BeF2: giant thermal expansion", RSC Advances 12 (2022)
26588, https://doi.org/10.1039/D2RA04860D""",
    'OTS' : """\
O'Toole, N. J. and Streltsov, V. A., "Synchrotron X-ray analysis of
the electron density in CoF2 and ZnF2", Acta Crystallographica B 57
(2001) 128, https://doi.org/10.1107/S0108768100017353""" }

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comment lines left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if line and not line.startswith( '#' ) ) )

def elastic():
    return { r['Cij'] : 10.0 * float( r['value_1e11_dyn_per_cm2'] )
             for r in rows( 'rimai1977_abstract.csv' ) }   # GPa

# Volume expansion coefficient of ZnF2 at 300K (1/K), alpha_v = 2 alpha_a +
# alpha_c calculated by Gan et al. (2022, arXiv 2209.10087 p. 7: Grueneisen
# formalism, DFT).
# No measured value in a table is held (Chatterji et al. 2011 give their
# neutron diffraction data only in figures).
BETA_300 = 20.0e-6

def reuss():
    # Reuss bulk modulus (GPa) of the elastic constants of Rimai (1977,
    # abstract, adiabatic, room temperature): 1 / sum of the compliances
    # S_ij, i, j = 1 to 3.
    C = elastic()
    m = np.zeros( ( 6, 6 ) )
    m[0, 0] = m[1, 1] = C['C11']
    m[2, 2] = C['C33']
    m[0, 1] = m[1, 0] = C['C12']
    m[0, 2] = m[2, 0] = m[1, 2] = m[2, 1] = C['C13']
    m[3, 3] = m[4, 4] = C['C44']
    m[5, 5] = C['C66']
    return float( 1 / np.linalg.inv( m )[:3, :3].sum() )

def cp_cv( f, temps = ( 203, 247, 299 ) ):
    # (T, (Cp-Cv)/Cp) with the cell of data file f at the measured points
    # nearest to temps, with BETA_300
    # at all of them (an upper bound below 300K, as the expansion rises with
    # temperature) and the Reuss bulk modulus (adiabatic, close to the
    # isothermal one).
    T, cp = stout_cp()
    i = [ int( np.argmin( np.abs( T - t ) ) ) for t in temps ]
    d = compare.cp_minus_cv( f, T[i], BETA_300, 1e9 * reuss() )
    return T[i], d / ( cp[i] / 3 )

def infrared():
    # {'TO': [(mode, 1/cm)], 'LO': [...]} of ZnF2, Tables II and III of Porto
    # et al. (1967), quoted from Barker (1964), Eu modes in rising order.
    r = rows( 'porto1967_tables2_3.csv' )
    return { k : sorted( ( ( x['symmetry'], float( x[f'{k}_invcm'] ) )
                           for x in r ), key = lambda m: ( m[0], m[1] ) )
             for k in ( 'TO', 'LO' ) }

def ir_labels( k ):
    # [(label, 1/cm)] of the modes of infrared()[k], the Eu modes numbered in
    # rising order (e.g. 'Eu TO 1').
    out, n = [], 0
    for m, v in infrared()[k]:
        n = n + 1 if m == 'Eu' else n
        out.append( ( f'{m} {k} {n}' if m == 'Eu' else f'{m} {k}', v ) )
    return out

def ir_calc( key = 'phonondb' ):
    # {'TO': [(mode, THz)], 'LO': [...]} of the calculation key at Gamma, in
    # the order of infrared(): TO of Eu and A2u, LO of Eu (wave vector in
    # the ab plane) and A2u (along c).
    g = review.phonopy_results( key )['gamma']
    to = sorted( ( m for m in g['modes'] if m[0] in ( 'Eu', 'A2u' ) ),
                 key = lambda m: ( m[0], m[1] ) )
    lo = sorted( [ ( 'A2u', f ) for f in g['lo']['c'] ]
                 + [ ( 'Eu', f ) for f in g['lo']['a'] ],
                 key = lambda m: ( m[0], m[1] ) )
    return { 'TO' : to, 'LO' : lo }

def stout_cp():
    # T (K) and Cp (J/(K mol ZnF2)) of the measured points of Stout and
    # Catalano (1955, Table I: Delta H / Delta T at the mean temperature),
    # sorted by temperature.
    r = sorted( rows( 'stout1955_table1.csv' ),
                key = lambda x: float( x['T_av_K'] ) )
    return ( np.array( [ float( x['T_av_K'] ) for x in r ] ),
             CAL * np.array( [ float( x['dH_dT_cal_per_deg_mol'] )
                               for x in r ] ) )

def stout_smooth():
    # T (K), Cp and S (J/(K mol ZnF2)) of the smoothed values of Stout and
    # Catalano (1955, Table II) at the round temperatures (15 to 300K, the
    # rows at 273.16 and 298.16K left out).
    r = [ x for x in rows( 'stout1955_table2.csv' )
          if float( x['T_K'] ) == round( float( x['T_K'] ) ) ]
    return tuple( np.array( [ float( x[k] ) * ( 1 if k == 'T_K' else CAL )
                              for x in r ] )
                  for k in ( 'T_K', 'Cp_cal_per_deg_mol',
                             'S_cal_per_deg_mol' ) )

def stout_s298():
    # Entropy at 298.16K of Stout and Catalano (Table II), J/(K mol ZnF2),
    # and its stated error.
    x = next( x for x in rows( 'stout1955_table2.csv' )
              if x['T_K'] == '298.16' )
    return CAL * float( x['S_cal_per_deg_mol'] ), CAL * float( x['S_err'] )

def accuracy( T ):
    # Stated accuracy of the heat capacity of Stout and Catalano: 3% at 15K,
    # 1% at 20K, 0.2% from 40 to 200K, 0.5% at 300K (linear in between).
    return np.interp( T, [ 15, 20, 40, 200, 300 ],
                      [ 0.03, 0.01, 0.002, 0.002, 0.005 ] )

def cif_uij( f ):
    # {element: uij} of the anisotropic displacements of a CIF file of
    # input/ (digits as printed, esd left out).
    lines = ( matutils.subdir( 'input' ) / f ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_U_23' ) + 1
    res = {}
    while i < len( lines ) and len( p := lines[i].split() ) == 7:
        res[p[0]] = [ float( v.split( '(' )[0] ) + 0.0 for v in p[1:] ]
        i += 1
    return res

def site_list( uij = None ):
    # (element, x, y, z, uij) of the sites, uij of O'Toole and Streltsov
    # (COD 2103615, F at (x,x,0) as listed) unless given.
    u = cif_uij( 'cod_2103615.cif' ) if uij is None else uij
    return [ ( el, *p, u[el] ) for el, p in sites.items() ]

def composer( txt ):
    return review.composer( txt, cell, 136, site_list() )

def curves_pdb():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', fractions )

def curves_mp():
    return review.ncmat_curves( matutils.subdir( 'output' ) / 'vdos_mp.txt',
                                fractions )

def mapping( slo, shi ):
    # Energy map of the scaled phonondb curves (also for its branches).
    return lambda E: shi * phonons.warp( np.asarray( E ), slo / shi, e1,
                                          e2 )

def scaled( c, slo, shi ):
    return { el : phonons.warped( v, mapping( slo, shi ) )
             for el, v in c.items() }

def cv( c, T ):
    # Harmonic Cv (J/(K mol ZnF2)) of curves c at temperatures T.
    return np.array( [ 3 * sum( fractions[el] * compare.cv(
        *compare.full_curve( *v ), t ) for el, v in c.items() )
                       for t in T ] )

def entropy( c, t ):
    return 3 * review.entropy( c, fractions, t )

def raman_ratio():
    # {mode: measured / phonondb} of the Raman frequencies of Porto et al.
    # (1967) and of phonondb at Gamma.
    meas = { r['symmetry'] : float( r['ZnF2'] ) * THZ_PER_INVCM
             for r in rows( 'porto1967_table1.csv' ) }
    calc = dict( review.phonopy_results()['gamma']['modes'] )
    return { k : v / calc[k] for k, v in meas.items() }

def scales():
    # Factors (low, high) of the scaled phonondb curves: high, the mean of
    # the Raman ratios of raman_high, low, fitted to the measured Cp up to
    # 150K, weighted with the stated accuracy (3 decimals each).
    r = raman_ratio()
    shi = round( float( np.mean( [ r[k] for k in raman_high ] ) ), 3 )
    T, cp = stout_cp()
    sel = T <= 150
    c = curves_pdb()
    def chi2( s ):
        return float( np.sum( ( ( cv( scaled( c, s, shi ), T[sel] )
                                  / cp[sel] - 1 ) / accuracy( T[sel] ) )**2 ) )
    r = minimize_scalar( chi2, bounds = ( 1.0, 1.2 ), method = 'bounded',
                         options = { 'xatol' : 1e-5 } )
    return round( float( r.x ), 3 ), shi

def ir_to_devs( slo, shi ):
    # (unscaled, scaled) calculated / measured - 1 of the infrared TO modes
    # of ZnF2 measured at or above 30 meV (phonondb).
    meas = infrared()['TO']
    calc = ir_calc()['TO']
    ev = 4.135667696e-3   # eV per THz
    u, s = [], []
    for ( m, v ), ( mc, f ) in zip( meas, calc, strict = True ):
        assert m == mc
        e = v * THZ_PER_INVCM * ev
        if e >= 0.030:
            u.append( f * ev / e - 1 )
            s.append( float( mapping( slo, shi )( f * ev ) ) / e - 1 )
    return u, s

def cv_excess( c, temps ):
    # Cv/Cp-1 at the measured points nearest to temps.
    T, cp = stout_cp()
    i = [ int( np.argmin( np.abs( T - t ) ) ) for t in temps ]
    return list( cv( c, T[i] ) / cp[i] - 1 )

def s_excess( c ):
    return entropy( c, 298.16 ) / stout_s298()[0] - 1

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    t = header.replace( 'DYNAMICS', dyn.strip( '\n' ) )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return wrapped( t.replace( 'REFERENCES', '\n'.join( refs ) ) )

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def write( c, dyn, files, **kw ):
    m = review.msd( review.with_curves( composer( '' ), c ), 293 )
    c20, c50 = cv_excess( c, ( 20, 50 ) )
    comp = review.with_curves( composer( text( dyn.format(
        c20 = c20, c50 = c50, s298 = s_excess( c ), mzn = m['Zn'],
        mf = m['F'], **kw ) ) ), c )
    for f in files:
        matutils.write_ncmat( comp, f, where = 'output' )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    c = curves_pdb()
    slo, shi = scales()
    cs = scaled( c, slo, shi )
    T, cp = stout_cp()
    sel = ( T >= 15 ) & ( T <= 150 )
    c20u, c50u = cv_excess( c, ( 20, 50 ) )
    hi = T >= 150
    dhi = cv( cs, T[hi] ) / cp[hi] - 1
    iru, irs = ir_to_devs( slo, shi )
    write( cs, dyn_fit, ( fn, ), slo = slo, shi = shi,
           e1 = 1e3 * e1, e2 = 1e3 * e2, c20u = c20u, c50u = c50u,
           cmax = float( np.abs( cv( cs, T[sel] ) / cp[sel] - 1 ).max() ),
           chi0 = float( -dhi.max() ), chi1 = float( -dhi.min() ),
           ccv = float( cp_cv( src, ( 299, ) )[1][0] ),
           iru = max( abs( x ) for x in iru ), irs0 = min( irs ),
           irs1 = max( irs ) )
    write( c, dyn_pdb, ( fn_pdb, ) )
    write( curves_mp(), dyn_mp, ( fn_mp, ) )
    write( review.old_curves( src ), dyn_old, ( fn_uij, ) )

if __name__ == '__main__':
    main()
