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
#ifndef edep_curves_hh
#define edep_curves_hh

// Energy dependent scattering length and cross sections of atoms, from the
// data written by write_cpp.py. Here, all resonances are summed one by one at
// each energy, which is slow but simple. See tables.hh for the fast way.

#include "cubics.hh"
#include <complex>
#include <memory>
#include <string>

namespace edep {

  constexpr double kPi = 3.14159265358979323846;
  constexpr double kThermal = 0.02529886; // eV (2200 m/s)
  constexpr double kBoltz = 8.617333262e-5; // eV/K
  constexpr double kSqrtPi = 1.77245385090551602730;

  // Im(b) in sqrt(barn) per cross section*sqrt(E) in barn*sqrt(eV) (optical
  // theorem): 10*k/(4*pi) with the wavenumber k in 1/fm at 1 eV.
  const double kOptical = 10*std::sqrt( 1/2.07212e7 )/( 4*kPi );

  // The part of the scattering which is inelastic at any momentum transfer fades
  // out between these energies (eV), where hardly anything is elastic anyway.
  constexpr double kRestFade[2] = { 14.0, 20.0 };
  void fadeRest( double e, VD& rest );

  // Rational expansion of w(z)=exp(-z^2)*erfc(-iz) for Im(z)>=0 (Faddeeva
  // function) by J. A. C. Weideman, SIAM J. Numer. Anal. 31 (1994) 1497, with
  // coefficients from its defining integrals by the trapezoidal rule.
  template<int N>
  struct Weideman {
    double L, a[N];
    Weideman();
    std::complex<double> operator()( std::complex<double> z ) const;
  };

  // Cubic spline through points, and a straight line above the last one. Zero if
  // there are no points.
  class Spline {
  public:
    // Zero curvature at both ends (Natural), or the same third derivative on both
    // sides of the second and of the last but one point, which lie halfway between
    // their neighbours (Halfway). The latter gives a polynomial if there are less
    // than five points.
    enum class Ends { Natural, Halfway };
    Spline() = default;
    Spline( VectD x, VectD y, Ends );
    VD operator()( double x ) const;
    const VectD& x() const { return m_x; }
  private:
    VectD m_x, m_y, m_d2;
  };

  // Temperature independent description of one nuclide: the scattering length of
  // each spin state (at most two), absorption, and scattering which is in neither
  // of the scattering lengths.
  struct Nuclide {
    struct Pole {
      double e0, hw;
      int state;    // -1 if not in a scattering length
      double a[2];  // absorption*sqrt(E): a[0]*Re(P)+a[1]*Im(P)
      std::complex<double> r;  // scattering length: r*P (other scattering as for a)
      std::complex<double> sq; // |scattering length|^2: 2*Re(sq*P)
    };
    double awr;
    unsigned nstates;
    double weights[2];
    std::vector<Pole> poles; // sorted by energy
    // Background: absorption*sqrt(E), other scattering, and scattering lengths
    // (real and imaginary parts), as functions of sqrt(E)
    Spline back[6];
    // Above the resonances: logarithms of absorption*sqrt(E) and of all
    // scattering, as functions of log(E)
    Spline high[2];
    unsigned nBack() const { return 2 + 2*nstates; }
    // Instead of its average over the thermal motion, it is evaluated at the average
    // relative speed (squared): e+a for absorption, and e+2a for the others.
    VD background( unsigned k, double e ) const;
    // Above the resonances (0 for absorption, 1 for scattering)
    VD average( unsigned k, double e ) const;
    double last() const { return high[1].x().empty() ? 0.0 : std::exp( high[1].x().back() ); }
    // kT divided by the mass relative to the neutron. Its square root is the
    // width of the distribution of the relative speed, with speeds as sqrt(E).
    double thermal( double temperature ) const { return kBoltz*temperature/awr; }
    static std::shared_ptr<const Nuclide> load( unsigned Z, unsigned A );
  };

  // The values NCrystal has: b (sqrt(barn)), incoherent scattering, and
  // absorption at 2200 m/s (barn).
  struct Reference { double b, inc, abs; };

  // Absorption times sqrt(E), b, and cross sections: coherent, incoherent, and
  // the rest, which is inelastic at any momentum transfer (since the atom moves
  // while it scatters, the average of |b|^2 is not the square of the average).
  struct Values { VD abs, re, im, coh, inc, rest, tot; };

  // An element (A=0) or isotope, adjusted to agree with the reference values at
  // 2200 m/s:
  // - Constants are added to the scattering lengths of all spin states and
  //   isotopes: the same for all to get b, and one in proportion to their
  //   difference from b to get the incoherent cross section. Where this is not
  //   enough, a constant cross section is added. What is too much is removed by a
  //   factor where incoherent scattering is below its value at 2200 m/s, and by at
  //   most twice the change at 2200 m/s elsewhere.
  // - What is missing in absorption is shared between the levels of the nuclei
  //   which provide it at 2200 m/s, and what is not from levels within 1 keV and
  //   varies like 1/v. Each is changed by a factor, where the change of the factor
  //   is in proportion to how much it provides.
  // - The imaginary part of b follows from absorption, and from scattering above
  //   its value at 2200 m/s.
  //
  // All are averages over the thermal motion of the atoms (free gas): that of b and
  // scattering over the collisions, and that of absorption over the atoms.
  struct Element {
    struct Part {
      double weight;
      std::shared_ptr<const Nuclide> nuc;
      double shift[2];
      VectD level; // factors of absorption from each level
    };
    struct Change { double value = 1.0, diff = 0.0; }; // at 2200 m/s
    std::vector<Part> parts;
    Change inc;
    double incadd = 0.0;
    double absadd = 0.0; // added to absorption*sqrt(E)
    double f2 = 0.0; // factor from bound to free scattering
    double scatref = 0.0; // all scattering at 2200 m/s
    Element( unsigned Z, unsigned A, const Reference& );
    static VD change( VD, const Change& );
    void adjustAbsorption( double value );
    std::size_t nPoles() const;
    // From absorption*sqrt(E), Re(b), Im(b) from the resonances, all scattering, and
    // the part of it which is inelastic at any momentum transfer.
    Values adjusted( VD a, VD re, VD im, VD sca, VD rest, double e ) const;
    // At the given temperature. Slow. All resonances can be made wider, by the
    // given half width. This gives an average over energies around e, since each
    // sum is an analytic function above the real axis.
    Values direct( double temperature, double e, double wider = 0.0 ) const;
  };
}

#endif
