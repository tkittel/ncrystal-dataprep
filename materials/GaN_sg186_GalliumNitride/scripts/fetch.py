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


# Fetches the input files: the data file as it was, CIF files of the
# structures compared, the phonons of phonondb and the force constants of the
# Materials Project (VDOS curves), and the EXFOR subentries of elemental Ga
# and N at epithermal energies (scattering lengths). EXFOR has no cross
# sections of GaN (see README.md). Also the provenance of the heat
# capacities digitised once from the figures of Kremer et al. 2005 and
# Danilchenko et al. 2006 (see the headers of the files).

from ncdataprep import fetch

# Tables of publications (values as printed, uncertainties in brackets in
# units of the last digit).

# Schulz and Thiemann 1977, Table 2 (p. 816), GaN: position z of N (u, Ga
# at z=0) and displacement parameters (U of an isotropic refinement, R =
# 0.041, and U11 and U33 of an anisotropic one, R = 0.026, U11=U22=2U12,
# U13=U23=0), all U multiplied by 100 (Aa^2, from the temperature factor
# formula). The printed U is not (2 U11 + U33)/3 (Ga 0.437, N 0.547).
# The Ga-N distances of Table 3 (1.952(4) and 1.951(1) Aa) correspond to
# u of about 0.3762, within one esd of 0.377(1).
schulz = """\
# Schulz and Thiemann, Solid State Commun. 23 (1977) 815, Table 2 (p. 816),
# GaN rows. U values in Aa^2 times 100.
site,z,U,U11,U33
Ga,0,0.43(2),0.52(2),0.27(2)
N,0.377(1),0.51(7),0.70(8),0.24(9)
"""

# Ruf et al. 2001, Table I (p. 908): phonon frequencies (cm-1) at high
# symmetry points, inelastic X-ray scattering at 300 K and Raman scattering
# at 10 K (from Zhang et al. 1997), and the ab initio frequencies of the
# publication (0 K, unscaled, about 3% above the measurements). note:
# footnote d (IXS value extrapolated from qz=0.125 Gz, with a Raman value
# of 734.0 cm-1 at 300 K quoted from another work) or e (extrapolated from
# qz=0.0625 Gz).
ruf = """\
# Ruf, Serrano, Cardona, Pavone, Pabst, Krisch, D'Astuto, Suski, Grzegory
# and Leszczynski, Phys. Rev. Lett. 86 (2001) 906, Table I (p. 908).
# Frequencies in cm-1, empty where none is given.
point,mode,ixs,raman,theory,note
Gamma,E1(LO),,746.6(8),752.2,
Gamma,A1(LO),729(2),739.3(4),751.2,d
Gamma,B1,692(2),,718.9,e
Gamma,E2,,569.2(2),581.0,
Gamma,E1(TO),,560.0(2),571.7,
Gamma,A1(TO),,533.5(2),545.2,
Gamma,B1,329(1),,338.7,
Gamma,E2,,144.2(5),144.7,
A,BZE LO,711(2),,735.2,
A,BZE LA,231(1),,239.4,
M,BZE A1(TO),576(2),,601.6,
M,BZE E2,238(1),,240.7,
M,BZE E2,193(1),,199.6,
M,BZE TAz,184(1),,188.3,
M,BZE TAx,137(1),,140.5,
K,A1(TO)-like,614(2),,627.0,
K,TA-like,215(1),,215.7,
"""

# Polian et al. 1996, Table I (p. 3344), row "This work": elastic constants
# (GPa) of GaN from Brillouin scattering on a single crystal, with errors
# estimated from the spread of the data.
polian = """\
# Polian, Grimsditch and Grzegory, J. Appl. Phys. 79 (1996) 3343, Table I
# (p. 3344), row "This work". Elastic constants in GPa.
C11,C33,C44,C66,C12,C13
390(15),398(20),105(10),123(10),145(20),106(20)
"""

# Sedmidubsky et al. 2009, Table 1 (p. 405): entropy at 298.15 K and
# relative enthalpy, integrated from their measured heat capacity (2 to
# 320 K), GaN row. No uncertainty is printed (the accuracy of the heat
# capacity is claimed not to exceed 3%).
sedmidubsky = """\
# Sedmidubsky, Leitner, Svoboda, Sofer and Machacek, J. Therm. Anal.
# Calorim. 95 (2009) 403, Table 1 (p. 405), GaN row.
compound,S298_J_per_K_mol,H298_H0_kJ_per_mol
GaN,32.67,5.603
"""

def tables( p ):
    for fn, text, origin, doi in (
            ( 'schulz1977_table2.csv', schulz, 'H. Schulz and K. H. '
              'Thiemann, Solid State Commun. 23 (1977) 815',
              '10.1016/0038-1098(77)90959-0' ),
            ( 'ruf2001_table1.csv', ruf, 'T. Ruf, J. Serrano, M. Cardona, '
              'P. Pavone, M. Pabst, M. Krisch, M. D\'Astuto, T. Suski, '
              'I. Grzegory and M. Leszczynski, Phys. Rev. Lett. 86 (2001) '
              '906', '10.1103/PhysRevLett.86.906' ),
            ( 'polian1996_table1.csv', polian, 'A. Polian, M. Grimsditch '
              'and I. Grzegory, J. Appl. Phys. 79 (1996) 3343',
              '10.1063/1.361236' ),
            ( 'sedmidubsky2009_table1.csv', sedmidubsky, 'D. Sedmidubsky, '
              'J. Leitner, P. Svoboda, Z. Sofer and J. Machacek, J. Therm. '
              'Anal. Calorim. 95 (2009) 403', '10.1007/s10973-008-9246-1' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = ( 'values transcribed from a table, checked against an'
                        ' independent transcription' ) ).write_text( text )

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    kremer = ( 'R. K. Kremer, M. Cardona, E. Schmitt, J. Blumm, S. K.'
               ' Estreicher, M. Sanati, M. Bockowski, I. Grzegory, T. Suski'
               ' and A. Jezowski, Phys. Rev. B 72 (2005) 075209' )
    danilchenko = ( 'B. A. Danilchenko, T. Paszkiewicz, S. Wolski, A.'
                    ' Jezowski and T. Plackowski, Appl. Phys. Lett. 89 (2006)'
                    ' 061901' )
    for fn, origin, doi, arxiv, fig in (
            ( 'kremer2005_fig4.csv', kremer, '10.1103/PhysRevB.72.075209',
              'cond-mat/0503522v1', 'Fig. 4' ),
            ( 'danilchenko2006_fig1.csv', danilchenko, '10.1063/1.2335373',
              'cond-mat/0604270v2', 'Fig. 1' ),
            ( 'danilchenko2006_fig2.csv', danilchenko, '10.1063/1.2335373',
              'cond-mat/0604270v2', 'Fig. 2' ) ):
        f = p.add( fn, origin = origin, url = f'https://arxiv.org/abs/{arxiv}',
                   doi = doi, terms = 'publication-values',
                   retrieved = '2026-12-31', note = (
                       f'points digitised from {fig} of the arXiv version'
                       ' (marker centres extracted from the vector graphics'
                       ' of the PDF by a script, not by eye), see the header'
                       ' of the file' ) )
        assert f.exists(), f

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'GaN_sg186_GalliumNitride.ncmat' )
    fetch.cod_cif( p, 9011658, note = ( 'Xu and Ching 1993, cell of Schulz '
                                        'and Thiemann 1977 with the ideal '
                                        'u=0.375, cited by the old file' ) )
    fetch.cod_cif( p, 7234259, note = 'Cai et al. 2015, X-ray, thin film' )
    fetch.cod_cif( p, 1535443, note = 'Miwa and Fukumoto 1993, LDA' )
    fetch.cod_cif( p, 1010168, note = ( 'Juza and Hahn 1938, positions not '
                                        'refined' ) )
    fetch.cod_cif( p, 9008868, note = 'Wyckoff 1963' )
    fetch.mp_cif( p, 804, note = 'DFT' )
    fetch.phonondb( p, 804, 'cac95cd9-d717-4dd7-b051-cd330d744e0a' )
    fetch.mp_force_constants( p, 804, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 804 )
    fetch.exfor( p, [ '30756002', '21953008', '13728002' ],
                 note = 'elemental Ga and N2 gas, epithermal' )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
