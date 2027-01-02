////////////////////////////////////////////////////////////////////////////////
//                                                                            //
//  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   //
//                                                                            //
//  Copyright 2015-2026 NCrystal developers                                   //
//                                                                            //
//  Licensed under the Apache License, Version 2.0 (the "License");           //
//  you may not use this file except in compliance with the License.          //
//  You may obtain a copy of the License at                                   //
//                                                                            //
//      http://www.apache.org/licenses/LICENSE-2.0                            //
//                                                                            //
//  Unless required by applicable law or agreed to in writing, software       //
//  distributed under the License is distributed on an "AS IS" BASIS,         //
//  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  //
//  See the License for the specific language governing permissions and       //
//  limitations under the License.                                            //
//                                                                            //
////////////////////////////////////////////////////////////////////////////////
#ifndef edep_tables_hh
#define edep_tables_hh

// Fast tables of the curves of an element or isotope.
//
// All its curves are linear sums over the same resonances: absorption*sqrt(E),
// Re(b), Im(b), and also all scattering. For the latter, a resonance with energy
// and half width p=e0-i*hw and strength r in the scattering length b_J of a spin
// state gets the coefficient 2*r*conj(b_J(conj(p))). All that is left is smooth.
//
// The energy range is split into windows. In each window, the sum over all
// resonances which are not close to it is a polynomial, and only those which are
// close are evaluated one by one. Windows are made by halving larger ones, where
// each half gets the polynomial of the larger one, plus the resonances which were
// close to that but are not close to the half.

#include "curves.hh"

namespace edep {

  class ResonanceSums {
  public:
    static constexpr int nsums = 4; // absorption, Re(b), Im(b), and scattering
    struct Sums {
      VD v[nsums];
      double d4[nsums]; // upper bounds of the fourth derivatives (of the first,
                        // second and fourth sum)
      VD rest;          // inelastic at any momentum transfer (without fade out)
    };
    struct Pole {
      double e0, hw, ikappa; // with the inverse Doppler width divided by sqrt(E)
      double sr, si, a;      // sqrt(e0-i*hw), and thermal energy (Nuclide::thermal)
      double c[nsums][2];    // c[0]*Re(P)+c[1]*Im(P)
      double r[2];           // strength times sqrt(4*pi*weight)
      unsigned part, group;  // isotope, and isotope with spin state
    };
    ResonanceSums( const Element&, double temperature, double emax );
    void operator()( double e, Sums& ) const;
    const std::vector<Pole>& poles() const { return m_poles; }
    std::size_t nWindows() const { return m_windows.size(); }
    // Energies where the smooth part changes too much for one cubic
    VectD smoothEnergies( double emax ) const;
  private:
    static constexpr int npoly = 10;
    struct Window {
      double lo, hi;
      unsigned near0, near1; // range in m_near
      double far[npoly][nsums]; // Chebyshev coefficients
      double d4[nsums][2];      // upper bounds of fourth derivatives, see split
    };
    double width( double e ) const { return m_kappamax*std::sqrt( e ); }
    static void addFar( const Window&, double e, VD* );
    void addBackground( const Element::Part&, double temperature );
    // The first of the windows, and resonances of one isotope (with its number)
    void addPoles( const Element::Part&, unsigned ipart, double temperature, std::vector<Window>& );
    void split( const Window& parent, std::vector<unsigned>& candidates, std::size_t begin, int depth );
    std::vector<Pole> m_poles; // sorted by energy
    std::vector<unsigned> m_near;
    std::vector<Window> m_windows;
    VectD m_winlo;
    VectD m_knots;   // energies of the smooth part
    std::vector<VD> m_smooth; // nsums per energy
    double m_kappamax = 0.0;
    VectD m_thermal; // of each isotope
  };

  // Largest relative errors compared with ENDF, of the data, the curves, and what
  // is made from them, together.
  constexpr double errorLimit( double e ) { return e <= 5.0 ? 1e-4 : ( e <= 20.0 ? 1e-3 : 1e-2 ); }

  // Curves at the energies needed to describe them by cubics. Their tolerances are
  // half of the limits, as the other half is for the data. The step to the next
  // energy follows from the error of cubics, which is the fourth derivative times
  // step^4/384, so all energies which are evaluated are also used.
  struct AtomTables {
    VectD E;
    std::vector<Values> v;
    static constexpr double tolerance( double e ) { return 0.5*errorLimit( e ); }
    // Energies are closer by safety^(1/4), and by a factor above efade, where the
    // user will change curves into averages.
    AtomTables( const Element&, double temperature, double emax, double efade, double safety = 0.25 );
  };

  // What replaces the resonances above emax, gradually from emax/sqrt(2) on. For
  // emax=1 keV these are the curves up to 16 MeV of the nuclides, where both are
  // adjusted by the factor needed at 1 keV, which changes gradually to 1 at
  // kLastFactor. Scattering is split into coherent and incoherent parts as in the
  // average around 0.75*emax. For other emax it is the average itself.
  class UpperEnd {
  public:
    UpperEnd() = default;
    UpperEnd( const Element&, double temperature, double emax );
    static double start( double emax ) { return emax*std::sqrt( 0.5 ); }
    static constexpr double kLastFactor = 1e5; // eV
    double last() const { return m_last; }
    Values operator()( double e ) const; // without resonances
    Values fade( const Values& resonances, double e ) const;
    // Fade the values in the tables, and extend them to last()
    void apply( AtomTables& ) const;
  private:
    double m_emax = 0.0, m_last = 0.0, m_factor = 0.0, m_absfactor = 1.0;
    Values m_average;
    std::vector<Element::Part> m_parts; // empty if the average is used
  };
}

#endif
