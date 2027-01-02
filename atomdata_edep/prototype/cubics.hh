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
#ifndef edep_cubics_hh
#define edep_cubics_hh

// Piecewise cubic functions of energy, and their products with NCrystal's
// cross section tables.

#include "NCrystal/internal/utils/NCIsoXSUtils.hh"
#include "NCrystal/internal/utils/NCMath.hh"
#include <algorithm>
#include <cmath>

namespace edep {

  using NCrystal::VectD;
  using NCrystal::IsoXSTable;

  // Value and derivative.
  struct VD { double v = 0.0, d = 0.0; };
  inline VD operator+( VD a, VD b ) { return { a.v+b.v, a.d+b.d }; }
  inline VD operator-( VD a, VD b ) { return { a.v-b.v, a.d-b.d }; }
  inline VD operator*( VD a, VD b ) { return { a.v*b.v, a.d*b.v+a.v*b.d }; }
  inline VD operator*( double a, VD b ) { return { a*b.v, a*b.d }; }
  inline VD& operator+=( VD& a, VD b ) { a.v += b.v; a.d += b.d; return a; }

  // Coefficients c0+c1*u+c2*u^2+c3*u^3 (u from 0 to 1) of the cubic with given
  // values and slopes (in energy) at the ends of an interval of width w.
  inline void hermite( double w, VD a, VD b, double* c )
  {
    const double dv = b.v - a.v, d0 = w*a.d, d1 = w*b.d;
    c[0] = a.v;
    c[1] = d0;
    c[2] = 3*dv - 2*d0 - d1;
    c[3] = d0 + d1 - 2*dv;
  }

  // Cubic polynomials c0+c1*u+c2*u^2+c3*u^3 in u=(e-E[i])/(E[i+1]-E[i]), and
  // constant outside the table. A constant function has no intervals.
  struct Cubics {
    VectD E, c;
    double below = 0.0, above = 0.0;
    static Cubics constant( double v ) { Cubics r; r.below = r.above = v; return r; }
    bool isConstant() const { return E.empty(); }
    double operator()( double e ) const;
  };

  // Several functions y[f(k)] (k<n) with values and slopes at energies e, each
  // described with as few of the energies as possible: the others are left out
  // as long as the cubics are within the tolerance there, tol(k,i). All functions
  // get the same energies. Slopes are limited so that no interval goes below zero
  // if it is not negative at both ends. If y0 is given, function k is y0[k] up to
  // where this is no longer within the tolerance (without a step there).
  template<class FctY, class FctTol>
  std::vector<Cubics> thinned( const VectD& e, std::size_t n, const FctY& y, const FctTol& tol,
                               const double* y0 = nullptr );

  // The table of xs(e)*g(e) summed over several products, from the energy elow. In
  // each interval the product of two cubics is replaced by the cubic with the
  // same values and slopes at both ends. What is left out is u^2*(1-u)^2*q(u)
  // with q quadratic, so at most max|q|/16, and the interval is bisected until
  // this is below reltol (relative to the smallest value of the sum in the
  // interval, or 1% of the largest). Nothing is left out, and no points are
  // added, where one factor is constant.
  IsoXSTable sumOfProducts( const std::vector<std::pair<const IsoXSTable*,const Cubics*>>&,
                            double reltol, double elow = 0.0 );

  // The first table up to the lowest energy of the second, which is used from
  // there on.
  IsoXSTable joined( IsoXSTable lower, const IsoXSTable& upper );

  template<class FctY, class FctTol>
  std::vector<Cubics> thinned( const VectD& e, std::size_t n, const FctY& yorig, const FctTol& tol, const double* y0 )
  {
    const std::size_t np = e.size();
    std::size_t ifirst = 0;
    if ( y0 ) {
      auto constant = [&]( std::size_t i )
      {
        for ( std::size_t k = 0; k < n; ++k )
          if ( !( std::fabs( yorig( k, i ).v - y0[k] ) <= tol( k, i ) ) )
            return false;
        return true;
      };
      while ( ifirst + 1 < np && constant( ifirst + 1 ) && constant( ifirst ) )
        ++ifirst;
    }
    const bool isconst = y0 && ifirst > 0;
    auto y = [&]( std::size_t k, std::size_t i ) { return isconst && i <= ifirst ? VD{ y0[k], 0.0 } : yorig( k, i ); };
    std::vector<Cubics> res( n );
    auto limited = [&]( std::size_t k, std::size_t i, std::size_t j, double* c )
    {
      const double w = e[j]-e[i];
      VD a = y( k, i ), b = y( k, j );
      if ( a.v >= 0.0 && b.v >= 0.0 ) {
        a.d = std::max( a.d, -3*a.v/w );
        b.d = std::min( b.d, 3*b.v/w );
      }
      hermite( w, a, b, c );
    };
    auto fits = [&]( std::size_t i, std::size_t j )
    {
      const double iw = 1.0/( e[j]-e[i] );
      for ( std::size_t k = 0; k < n; ++k ) {
        double c[4];
        limited( k, i, j, c );
        for ( std::size_t m = i+1; m < j; ++m ) {
          const double u = ( e[m]-e[i] )*iw;
          if ( !( std::fabs( c[0]+u*( c[1]+u*( c[2]+u*c[3] ) ) - y( k, m ).v ) <= tol( k, m ) ) )
            return false;
        }
      }
      return true;
    };
    for ( std::size_t k = 0; k < n; ++k ) {
      res[k].below = y( k, ifirst ).v;
      res[k].above = y( k, np-1 ).v;
      res[k].E.push_back( e[ifirst] );
    }
    std::size_t i = ifirst;
    if ( i + 1 == np )
      for ( auto& r : res ) {
        r.E.clear();
        r.above = r.below;
      }
    while ( i + 1 < np ) {
      std::size_t lo = 1, hi = 2; // lo: fits
      while ( i + hi < np && fits( i, i+hi ) ) { lo = hi; hi *= 2; }
      hi = std::min( hi, np-i );
      while ( lo + 1 < hi ) {
        const std::size_t mid = ( lo+hi )/2;
        ( fits( i, i+mid ) ? lo : hi ) = mid;
      }
      for ( std::size_t k = 0; k < n; ++k ) {
        double c[4];
        limited( k, i, i+lo, c );
        res[k].c.insert( res[k].c.end(), c, c+4 );
        res[k].E.push_back( e[i+lo] );
      }
      i += lo;
    }
    return res;
  }
}

#endif
