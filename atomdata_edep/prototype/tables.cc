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
#include "tables.hh"
#include <algorithm>
#include <array>
#include <cmath>

using namespace edep;

namespace {
  // P=1/(p-E) averaged for absorption and for scattering (see curves.cc), with
  // slopes, and upper bounds of the fourth derivatives of real and imaginary part.
  struct Shape { VD re[2], im[2]; double d4re, d4im; };

  // Average of 1/(s-v) and its derivative, for z=(v-s)*id=x+iy and n=|z|^2.
  struct Half { double vr, vi, dr, di; };

  // The first N+1 terms of -1/z*(1+1/2*t+3/4*t^2+15/8*t^3+105/16*t^4)*id with
  // t=1/z^2, and of t*(1+3/2*t+15/4*t^2+105/8*t^3+945/16*t^4)*id^2.
  template<int N = 4>
  inline Half series( double x, double y, double n, double id )
  {
    const double in = 1.0/n, a = x*in, b = -y*in, tr = a*a - b*b, ti = 2*a*b;
    constexpr double c[5] = { 1.0, 0.5, 0.75, 1.875, 6.5625 }, d[5] = { 1.0, 1.5, 3.75, 13.125, 59.0625 };
    double pr = c[N], pi = 0.0, r = d[N], i = 0.0;
    for ( int k = N - 1; k >= 0; --k ) {
      const double u = c[k] + pr*tr - pi*ti, v = d[k] + r*tr - i*ti;
      pi = pr*ti + pi*tr;
      pr = u;
      i = r*ti + i*tr;
      r = v;
    }
    return { -id*( pr*a - pi*b ), -id*( pr*b + pi*a ), id*id*( r*tr - i*ti ), id*id*( r*ti + i*tr ) };
  }

  inline Half faddeeva( double x, double y, double id )
  {
    // i*sqrt(pi)*w(z)*id. The relative precision is about 2e-5
    static const Weideman<24> wd;
    constexpr int nw = 24;
    const double cr = wd.L + y, in = 1.0/( cr*cr + x*x ), dr = cr*in, di = x*in; // 1/(L-iz)
    const double ur = ( wd.L - y )*dr - x*di, ui = ( wd.L - y )*di + x*dr;
    double r = wd.a[nw-1], i = 0.0;
    for ( int k = nw - 2; k >= 0; --k ) {
      const double t = r*ur - i*ui + wd.a[k];
      i = r*ui + i*ur;
      r = t;
    }
    const double tr = 2*( r*dr - i*di ) + 1.0/kSqrtPi, ti = 2*( r*di + i*dr );
    const double wr = tr*dr - ti*di, wi = tr*di + ti*dr, f = kSqrtPi*id;
    // w'=2i/sqrt(pi)-2zw
    return { -f*wi, f*wr, -2*f*id*( 1/kSqrtPi - ( x*wi + y*wr ) ), -2*f*id*( x*wr - y*wi ) };
  }

  // From v=sqrt(e), s=sr+i*si, a=kT/A and id=1/sqrt(a)
  inline Shape shape( double e, double v, double sr, double si, double a, double id )
  {
    constexpr double nseries = 30.0;
    Shape s;
    const double iv2 = 0.5/v, he = 0.5/e, k = 1.0/( e + 0.5*a );
    const double x = ( v - sr )*id, y = -si*id, n = x*x + y*y;
    const double x2 = -( v + sr )*id, n2 = x2*x2 + y*y;
    const Half g = n > nseries ? series( x, y, n, id ) : faddeeva( x, y, id );
    // The second term matters little, but at low energy the two must cancel
    const Half h = n2 > 1e4 ? series<2>( x2, y, n2, id ) : n2 > nseries ? series( x2, y, n2, id ) : faddeeva( x2, y, id );
    s.re[0].v = iv2*( g.vr - h.vr );
    s.im[0].v = iv2*( g.vi - h.vi );
    s.re[0].d = he*( 0.5*( g.dr + h.dr ) - s.re[0].v );
    s.im[0].d = he*( 0.5*( g.di + h.di ) - s.im[0].v );
    const double pr = 0.5*( g.vr + h.vr ), pi = 0.5*( g.vi + h.vi );
    const double qr = 0.5*iv2*( g.dr - h.dr ), qi = 0.5*iv2*( g.di - h.di );
    s.re[1].v = k*( sr*pr - si*pi - 1.0 );
    s.im[1].v = k*( sr*pi + si*pr );
    s.re[1].d = k*( sr*qr - si*qi - s.re[1].v );
    s.im[1].d = k*( sr*qi + si*qr - s.im[1].v );
    const double ide = id*iv2, id2 = ide*ide, id5 = id2*id2*ide;
    if ( n > nseries ) {
      const double in = 1.0/n, is = std::sqrt( in );
      s.d4re = 24*id5*in*in*is*( 1 + 20*in );
      s.d4im = s.d4re*std::min( 1.0, 5*y*is );
    } else {
      const double s2 = 1.0/( n + 1 ), is = std::sqrt( s2 );
      const double core = 21*std::exp( -0.5*x*x )/( 1 + 2*y*y ), wing = 24*s2*s2*is;
      s.d4re = id5*( core + wing );
      s.d4im = id5*( core + wing*std::min( 1.0, 5*y*is ) );
    }
    return s;
  }

  // Chebyshev polynomials T_n at the nodes cos(pi*(j+0.5)/N): [N*n+j]
  template<int N>
  const std::array<double,N*N>& chebyshev()
  {
    static const auto res = []
    {
      std::array<double,N*N> r;
      for ( int n = 0; n < N; ++n )
        for ( int j = 0; j < N; ++j )
          r[N*n+j] = std::cos( kPi*n*( j + 0.5 )/N );
      return r;
    }();
    return res;
  }

  // Add to coefficients the function with values y at the nodes
  template<int N, int M>
  void addCoefficients( const double (&y)[N][M], double (&c)[N][M] )
  {
    const auto& t = chebyshev<N>();
    for ( int n = 0; n < N; ++n )
      for ( int k = 0; k < M; ++k ) {
        double s = 0.0;
        for ( int j = 0; j < N; ++j )
          s += y[j][k]*t[N*n+j];
        c[n][k] += s*( n ? 2.0 : 1.0 )/N;
      }
  }
}

ResonanceSums::ResonanceSums( const Element& el, double temperature, double emax )
{
  // Windows from 0 to 1/4 eV, and then by factors of 2, are the first ones
  std::vector<Window> tops;
  for ( double lo = 0.0; lo < emax; lo = lo > 0.0 ? 2*lo : 0.25 ) {
    Window w{};
    w.lo = lo;
    w.hi = std::min( emax, lo > 0.0 ? 2*lo : 0.25 );
    tops.push_back( w );
  }
  // Energies for cubics of the background: enough of them, where the third
  // derivative of a spline changes, and halfway between those. Most of the latter
  // are the same.
  for ( int i = -192; i <= 0; i += i < -24 ? 2 : 1 )
    m_knots.push_back( 1100*std::pow( 10.0, i/24.0 ) );
  for ( auto& p : el.parts )
    for ( unsigned k = 0; k < p.nuc->nBack(); ++k ) {
      const VectD& x = p.nuc->back[k].x();
      for ( std::size_t i = 1; i + 1 < x.size(); ++i ) {
        const double mid = 0.5*( x[i-1] + x[i] );
        m_knots.push_back( x[i]*x[i] );
        m_knots.push_back( mid*mid );
      }
    }
  std::sort( m_knots.begin(), m_knots.end() );
  m_knots.erase( std::unique( m_knots.begin(), m_knots.end(), []( double a, double b ) { return b - a < 1e-5*b; } ), m_knots.end() );
  m_smooth.resize( nsums*m_knots.size() );
  m_poles.reserve( el.nPoles() );
  unsigned ipart = 0;
  for ( auto& p : el.parts ) {
    m_thermal.push_back( p.nuc->thermal( temperature ) );
    m_kappamax = std::max( m_kappamax, 2*std::sqrt( m_thermal.back() ) );
    addBackground( p, temperature );
    addPoles( p, ipart++, temperature, tops );
  }
  for ( std::size_t i = 0; i < m_smooth.size(); i += nsums )
    m_smooth[i].v += el.absadd;
  std::sort( m_poles.begin(), m_poles.end(), []( const Pole& a, const Pole& b ) { return a.e0 < b.e0; } );
  std::vector<unsigned> all( m_poles.size() );
  for ( std::size_t i = 0; i < all.size(); ++i )
    all[i] = i;
  for ( auto& w : tops )
    split( w, all, 0, 0 );
  for ( auto& w : m_windows )
    m_winlo.push_back( w.lo );
}

void ResonanceSums::addBackground( const Element::Part& p, double temperature )
{
  const Nuclide& n = *p.nuc;
  for ( std::size_t q = 0; q < m_knots.size(); ++q ) {
    const double e = m_knots[q], a = n.thermal( temperature ), es = e + 2*a, hd2 = 2*a*e;
    VD* s = &m_smooth[nsums*q];
    s[0] += p.weight*n.background( 0, e + a );
    s[3] += p.weight*n.background( 1, es );
    for ( unsigned j = 0; j < n.nstates; ++j ) {
      const double w = p.weight*n.weights[j];
      const VD re = n.background( 2+2*j, es ) + VD{ p.shift[j], 0.0 }, im = n.background( 3+2*j, es );
      s[1] += w*re;
      s[2] += w*im;
      // Including its change within the Doppler width
      s[3] += ( 4*kPi*w )*( re*re + im*im + VD{ hd2*( re.d*re.d + im.d*im.d ), 0.0 } );
    }
  }
}

void ResonanceSums::addPoles( const Element::Part& part, unsigned ipart, double temperature, std::vector<Window>& tops )
{
  const Nuclide& n = *part.nuc;
  if ( n.poles.empty() )
    return;
  // As elsewhere, smooth parts at the average speed of the collisions
  const double a = n.thermal( temperature ), ikappa = 0.5/std::sqrt( a );
  // conj(b_J) without resonances, for the nodes of the first windows
  struct Node { double e, re[2], im[2], sum; };
  std::vector<Node> nodes;
  const auto& cheb = chebyshev<npoly>();
  for ( auto& w : tops )
    for ( int j = 0; j < npoly; ++j ) {
      Node x{};
      x.e = 0.5*( w.lo + w.hi ) + 0.5*( w.hi - w.lo )*cheb[npoly+j] + 2*a;
      for ( unsigned s = 0; s < n.nstates; ++s ) {
        x.re[s] = n.background( 2+2*s, x.e ).v + part.shift[s];
        x.im[s] = -n.background( 3+2*s, x.e ).v;
      }
      nodes.push_back( x );
    }
  for ( auto& q : n.poles ) {
    Pole o{};
    o.e0 = q.e0;
    o.hw = q.hw;
    o.ikappa = ikappa;
    const std::complex<double> root = std::sqrt( std::complex<double>( q.e0, -q.hw ) );
    o.sr = root.real();
    o.si = root.imag();
    o.a = a;
    o.part = ipart;
    const double w = part.weight, rr = q.r.real(), ri = q.r.imag();
    o.c[0][0] = w*q.a[0];
    o.c[0][1] = w*part.level[&q - n.poles.data()]*q.a[1];
    if ( q.state < 0 ) {
      o.c[3][0] = w*rr;
      o.c[3][1] = w*ri;
    } else {
      const double g = w*n.weights[q.state], g4 = std::sqrt( 4*kPi*g ), g8 = 8*kPi*g;
      o.c[1][0] = o.c[2][1] = g*rr;
      o.c[1][1] = -g*ri;
      o.c[2][0] = g*ri;
      o.r[0] = g4*rr;
      o.r[1] = g4*ri;
      o.group = 2*ipart + q.state;
      // C=conj(b_J) without resonances, continued linearly to the pole. The
      // coefficient is 2*(sq+r*C). The rest of the sum over resonances,
      // 2*r*(C(E)-C)/(p-E), is smooth and goes into the polynomials.
      const VD br = n.background( 2+2*q.state, q.e0 ), bi = n.background( 3+2*q.state, q.e0 );
      const double cr = br.v + part.shift[q.state] - bi.d*q.hw, ci = -bi.v - br.d*q.hw;
      o.c[3][0] = g8*( q.sq.real() + rr*cr - ri*ci );
      o.c[3][1] = -g8*( q.sq.imag() + rr*ci + ri*cr );
      for ( auto& x : nodes ) {
        const double d = q.e0 - x.e, dr = x.re[q.state] - cr, di = x.im[q.state] - ci;
        x.sum += g8*( d*( rr*dr - ri*di ) - q.hw*( rr*di + ri*dr ) )/( d*d + q.hw*q.hw );
      }
    }
    m_poles.push_back( o );
  }
  for ( std::size_t i = 0; i < tops.size(); ++i ) {
    double y[npoly][nsums] = {};
    for ( int j = 0; j < npoly; ++j )
      y[j][3] = nodes[i*npoly+j].sum;
    addCoefficients( y, tops[i].far );
  }
}

void ResonanceSums::addFar( const Window& w, double e, VD* s )
{
  // Clenshaw, with derivatives
  const double ih = 2.0/( w.hi - w.lo ), t = ( e - 0.5*( w.lo + w.hi ) )*ih;
  double b0[nsums] = {}, b1[nsums] = {}, d0[nsums] = {}, d1[nsums] = {};
  for ( int i = npoly - 1; i > 0; --i )
    for ( int k = 0; k < nsums; ++k ) {
      const double b = w.far[i][k] + 2*t*b0[k] - b1[k], d = 2*b0[k] + 2*t*d0[k] - d1[k];
      b1[k] = b0[k];
      b0[k] = b;
      d1[k] = d0[k];
      d0[k] = d;
    }
  for ( int k = 0; k < nsums; ++k )
    s[k] += VD{ w.far[0][k] + t*b0[k] - b1[k], ( b0[k] + t*d0[k] - d1[k] )*ih };
}

void ResonanceSums::split( const Window& parent, std::vector<unsigned>& cand, std::size_t begin, int depth )
{
  // The polynomial is already the one for this range. Resonances are close if
  // within 2.5 half-widths of the window, and 6 Doppler widths of its edges,
  // or 30 where they are needed for the inelastic part. Windows with many close
  // resonances are halved. The close ones are added at the end of cand.
  const std::size_t end = cand.size();
  Window win = parent;
  const double c = 0.5*( win.lo + win.hi ), h = 0.5*( win.hi - win.lo ), D = width( win.hi );
  const double dist = std::max( 2.5*h, h + ( win.lo < kRestFade[1] ? 30 : 6 )*D );
  const auto& cheb = chebyshev<npoly>();
  double y[npoly][nsums] = {}, node[npoly];
  for ( int j = 0; j < npoly; ++j )
    node[j] = c + h*cheb[npoly+j];
  // For resonances which are not close, the averages of P=1/(p-E) are P*(1+c1*P+
  // c2*P^2+c3*P^3+c4*P^4), from their expansion in a=kT/A up to a^2.
  struct Average { double c[2][4][npoly]; };
  std::vector<Average> averages( m_thermal.size() );
  for ( std::size_t i = 0; i < averages.size(); ++i )
    for ( int j = 0; j < npoly; ++j ) {
      auto& r = averages[i].c;
      const double a = m_thermal[i], e = node[j], f = a*e/( e + 0.5*a );
      r[0][0][j] = 1.5*a;
      r[0][1][j] = a*( 2*e + 3.75*a );
      r[0][2][j] = 15*a*a*e;
      r[0][3][j] = 12*a*a*e*e;
      r[1][0][j] = f*( 2.5 + 0.75*a/e );
      r[1][1][j] = f*( 2*e + 9.75*a );
      r[1][2][j] = 21*f*a*e;
      r[1][3][j] = 12*f*a*e*e;
    }
  double z[nsums][npoly] = {};
  for ( std::size_t i = begin; i < end; ++i ) {
    const unsigned q = cand[i];
    const Pole& p = m_poles[q];
    const double hw2 = p.hw*p.hw;
    if ( ( p.e0 - c )*( p.e0 - c ) + hw2 < dist*dist ) {
      cand.push_back( q );
      continue;
    }
    const auto& r = averages[p.part].c;
    double pr[npoly], pi[npoly], ar[2][npoly], ai[2][npoly];
    for ( int j = 0; j < npoly; ++j ) {
      const double x = p.e0 - node[j], in = 1.0/( x*x + hw2 );
      pr[j] = x*in;
      pi[j] = p.hw*in;
    }
    for ( int l : { 0, 1 } )
      for ( int j = 0; j < npoly; ++j ) {
        double re = r[l][3][j], im = 0.0;
        for ( int n = 2; n >= 0; --n ) {
          const double t = re*pr[j] - im*pi[j] + r[l][n][j];
          im = re*pi[j] + im*pr[j];
          re = t;
        }
        const double t = re*pr[j] - im*pi[j] + 1.0;
        im = re*pi[j] + im*pr[j];
        ar[l][j] = t*pr[j] - im*pi[j];
        ai[l][j] = t*pi[j] + im*pr[j];
      }
    for ( int l = 0; l < nsums; ++l )
      for ( int j = 0; j < npoly; ++j )
        z[l][j] += p.c[l][0]*ar[l>0][j] + p.c[l][1]*ai[l>0][j];
  }
  for ( int j = 0; j < npoly; ++j )
    for ( int l = 0; l < nsums; ++l )
      y[j][l] = z[l][j];
  addCoefficients( y, win.far );
  if ( cand.size() - end > 6 && depth < 14 && h > 2*D ) {
    for ( int side = 0; side < 2; ++side ) {
      Window half{};
      half.lo = side ? c : win.lo;
      half.hi = side ? win.hi : c;
      double z[npoly][nsums];
      for ( int j = 0; j < npoly; ++j ) {
        VD v[nsums];
        addFar( win, 0.5*( half.lo + half.hi ) + 0.5*h*cheb[npoly+j], v );
        for ( int k = 0; k < nsums; ++k )
          z[j][k] = v[k].v;
      }
      addCoefficients( z, half.far );
      split( half, cand, end, depth + 1 );
    }
  } else {
    win.near0 = m_near.size();
    m_near.insert( m_near.end(), cand.begin() + end, cand.end() );
    win.near1 = m_near.size();
    // Fourth derivatives of T_n are largest at the ends of the window, and never
    // above n^2(n^2-1)(n^2-4)(n^2-9)/105*(m+t^2) with these numbers m
    static constexpr double m[npoly] = { 0, 0, 0, 0, 1, 0.25, 0.12, 0.03, 0.04, 0.01 };
    for ( int n = 4; n < npoly; ++n ) {
      const double n2 = n*n, f = n2*( n2 - 1 )*( n2 - 4 )*( n2 - 9 )/( 105*h*h*h*h );
      for ( int k = 0; k < nsums; ++k ) {
        win.d4[k][0] += f*m[n]*std::fabs( win.far[n][k] );
        win.d4[k][1] += n > 4 ? f*std::fabs( win.far[n][k] ) : 0.0;
      }
    }
    m_windows.push_back( win );
  }
  cand.resize( end );
}

void ResonanceSums::operator()( double e, Sums& s ) const
{
  // Smooth part
  {
    const std::size_t j = std::upper_bound( m_knots.begin(), m_knots.end(), e ) - m_knots.begin();
    const std::size_t i = std::min( j ? j - 1 : 0, m_knots.size() - 2 );
    const double w = m_knots[i+1] - m_knots[i], iw = 1.0/w, u = ( e - m_knots[i] )*iw;
    const VD *a = &m_smooth[nsums*i], *b = a + nsums;
    for ( int k = 0; k < nsums; ++k ) {
      double c[4];
      hermite( w, a[k], b[k], c );
      s.v[k] = { c[0] + u*( c[1] + u*( c[2] + u*c[3] ) ), ( c[1] + u*( 2*c[2] + 3*u*c[3] ) )*iw };
    }
  }
  const std::size_t j = std::upper_bound( m_winlo.begin(), m_winlo.end(), e ) - m_winlo.begin();
  const Window& w = m_windows[j ? j - 1 : 0];
  addFar( w, e, s.v );
  const double t = ( 2*e - w.lo - w.hi )/( w.hi - w.lo );
  for ( int k = 0; k < nsums; ++k )
    s.d4[k] = w.d4[k][0] + t*t*w.d4[k][1];
  s.rest = VD{};
  // Close resonances
  struct Close { const Pole* p; VD re, im; };
  constexpr int maxclose = 64;
  Close close[maxclose];
  int nclose = 0;
  const double v = std::sqrt( e );
  for ( unsigned q = w.near0; q < w.near1; ++q ) {
    const Pole& p = m_poles[m_near[q]];
    const Shape P = shape( e, v, p.sr, p.si, p.a, 2*p.ikappa );
    for ( int k = 0; k < nsums; ++k ) {
      s.v[k] += p.c[k][0]*P.re[k>0] + p.c[k][1]*P.im[k>0];
      s.d4[k] += std::fabs( p.c[k][0] )*P.d4re + std::fabs( p.c[k][1] )*P.d4im;
    }
    if ( e < kRestFade[1] && nclose < maxclose && ( p.r[0] != 0.0 || p.r[1] != 0.0 ) )
      close[nclose++] = { &p, P.re[1], P.im[1] };
  }
  // Average of products minus products of averages, for all pairs of the same
  // isotope and spin state:
  // r_k*conj(r_j)*((P_k-conj(P_j))/(conj(p_j)-p_k)-P_k*conj(P_j))
  for ( int i = 0; i < nclose; ++i )
    for ( int l = i; l < nclose; ++l ) {
      const Close &A = close[i], &B = close[l];
      if ( A.p->group != B.p->group )
        continue;
      const double f = i == l ? 1.0 : 2.0;
      const double rr = f*( A.p->r[0]*B.p->r[0] + A.p->r[1]*B.p->r[1] );
      const double ri = f*( A.p->r[1]*B.p->r[0] - A.p->r[0]*B.p->r[1] );
      const double x = B.p->e0 - A.p->e0, y = B.p->hw + A.p->hw, in = 1.0/( x*x + y*y );
      const VD nr = A.re - B.re, ni = A.im + B.im;
      s.rest += rr*( ( x*in )*nr + ( y*in )*ni - ( A.re*B.re + A.im*B.im ) )
              - ri*( ( x*in )*ni - ( y*in )*nr - ( A.im*B.re - A.re*B.im ) );
    }
}

VectD ResonanceSums::smoothEnergies( double emax ) const
{
  const std::size_t n = m_knots.size();
  // Largest errors, relative to the complete curves
  std::vector<std::array<double,nsums>> tol( n );
  Sums s;
  for ( std::size_t i = 0; i < n && m_knots[i] < emax; ++i ) {
    const double e = std::max( 1e-5, m_knots[i] ), t = 0.2*AtomTables::tolerance( e );
    ( *this )( e, s );
    const double tot = std::fabs( s.v[3].v ) + 1e-3;
    tol[i] = { t*( std::fabs( s.v[0].v ) + 0.01*tot*std::sqrt( e ) ), t*std::sqrt( tot/( 16*kPi ) ), 1e99, t*tot };
  }
  auto fits = [&]( std::size_t i, std::size_t j )
  {
    const double w = m_knots[j] - m_knots[i];
    double c[nsums][4];
    for ( int k = 0; k < nsums; ++k )
      hermite( w, m_smooth[nsums*i+k], m_smooth[nsums*j+k], c[k] );
    for ( std::size_t m = i + 1; m < j; ++m ) {
      const double u = ( m_knots[m] - m_knots[i] )/w;
      for ( int k = 0; k < nsums; ++k )
        if ( std::fabs( c[k][0] + u*( c[k][1] + u*( c[k][2] + u*c[k][3] ) ) - m_smooth[nsums*m+k].v ) > tol[m][k] )
          return false;
    }
    return true;
  };
  VectD r;
  std::size_t i = 0;
  while ( i + 1 < n && m_knots[i] < emax ) {
    std::size_t lo = 1, hi = 2;
    while ( i + hi < n && fits( i, i + hi ) ) {
      lo = hi;
      hi *= 2;
    }
    hi = std::min( hi, n - i );
    while ( lo + 1 < hi ) {
      const std::size_t m = ( lo + hi )/2;
      ( fits( i, i + m ) ? lo : hi ) = m;
    }
    i += lo;
    if ( i + 1 < n && m_knots[i] < emax )
      r.push_back( m_knots[i] );
  }
  return r;
}

AtomTables::AtomTables( const Element& el, double temperature, double emax, double efade, double safety )
{
  const ResonanceSums sums( el, temperature, emax );
  ResonanceSums::Sums s;
  double step = 0.0;     // largest step at the last energy
  double itol[4] = {};   // 384/tolerance at the last energy, for each sum
  auto eval = [&]( double e )
  {
    sums( e, s );
    const Values x = el.adjusted( s.v[0], s.v[1], s.v[2], s.v[3], s.rest, e );
    const double f = 1.0/( tolerance( e )*384*safety ), b = std::sqrt( x.re.v*x.re.v + x.im.v*x.im.v );
    itol[0] = f/( std::fabs( x.abs.v ) + 0.01*x.tot.v*std::sqrt( e ) );
    itol[3] = 2*f/x.tot.v;
    itol[1] = itol[3]*8*kPi*b;
    double d4 = 1e-300;
    for ( int k : { 0, 1, 3 } )
      d4 = std::max( d4, s.d4[k]*itol[k] );
    // Smooth functions of log(E) need steps relative to E as well
    step = std::min( 1.0/std::sqrt( std::sqrt( d4 ) ), ( e < efade*0.999999 ? 0.7 : 0.05 )*e );
    return x;
  };
  auto add = [&]( double e, const Values& x )
  {
    // Where incoherent scattering reaches zero, the slope changes at once, so
    // find the energy
    auto zero = [&]( const Values& y ) { return y.inc.v <= el.incadd; };
    if ( !E.empty() && zero( x ) != zero( v.back() ) ) {
      const double keep = step;
      double a = E.back(), b = e;
      Values va = v.back(), vb = x;
      for ( int k = 0; k < 7; ++k ) {
        const double m = 0.5*( a + b );
        const Values vm = eval( m );
        if ( zero( vm ) == zero( va ) ) {
          a = m;
          va = vm;
        } else {
          b = m;
          vb = vm;
        }
      }
      step = keep;
      if ( a > E.back() ) {
        E.push_back( a );
        v.push_back( va );
      }
      if ( b < e ) {
        E.push_back( b );
        v.push_back( vb );
      }
    }
    E.push_back( e );
    v.push_back( x );
  };
  // Energies to include: the ends, where the smooth part changes, and resonances
  // unless they are too weak
  struct Fixed { double e, core; const ResonanceSums::Pole* p; };
  std::vector<Fixed> fixed{ { 1e-5, 0, nullptr }, { 5.0, 0, nullptr }, { 20.0, 0, nullptr }, { efade, 0, nullptr }, { emax, 0, nullptr } };
  for ( auto& p : sums.poles() )
    if ( p.e0 > 1e-4 && p.e0 < emax )
      fixed.push_back( { p.e0, 2.5*std::sqrt( p.e0 )/p.ikappa + 0.5*p.hw, &p } );
  for ( double e : sums.smoothEnergies( emax ) )
    if ( e > 1e-4 )
      fixed.push_back( { e, 0, nullptr } );
  std::sort( fixed.begin(), fixed.end(), []( const Fixed& a, const Fixed& b ) { return a.e < b.e; } );
  double e0 = fixed[0].e;
  add( e0, eval( e0 ) );
  double h0 = step;
  for ( std::size_t i = 1; i < fixed.size(); ++i ) {
    const double e1 = fixed[i].e;
    if ( e1 - e0 < 1e-9*e1 )
      continue;
    if ( auto p = fixed[i].p ) {
      // The step needed at its peak, for this resonance alone
      const double id = p->ikappa/std::sqrt( e1 ), y2 = 1 + p->hw*p->hw*id*id;
      double x = 0.0;
      for ( int k : { 0, 1, 3 } )
        x = std::max( x, itol[k]*( std::fabs( p->c[k][0] ) + std::fabs( p->c[k][1] ) ) );
      x *= id*id*id*id*id*( 21/( 2*y2 - 1 ) + 24/( y2*y2*std::sqrt( y2 ) ) );
      const double hp = 1.0/std::sqrt( std::sqrt( x ) );
      if ( hp > 3*fixed[i].core || ( hp > 0.7*h0 && e1 - e0 < 0.5*h0 ) )
        continue;
    }
    const Values v1 = eval( e1 );
    const double h1 = step;
    // March from e0 to e1. The steps change gradually from h0 to h1, and are h1
    // within the core of a resonance at e1.
    for (;;) {
      const double L = e1 - e0, core = h1 < h0 ? std::min( fixed[i].core, L ) : 0.0, L1 = L - core;
      const double r = h1/h0, lr = std::log( r );
      const bool same = std::fabs( r - 1 ) < 1e-3;
      const double n1 = same ? L1/h0 : L1*lr/( h1 - h0 ), n = n1 + core/h1; // steps left
      if ( !( n > 1.0 ) )
        break;
      const double f = std::ceil( n )/n; // steps get smaller by this
      double d;
      if ( n1*f <= 1.0 )
        d = L1 > 0.3*h1 ? L1 : L1 + h1/f;
      else
        d = same ? L1/( n1*f ) : L1/( r - 1 )*std::expm1( lr/( n1*f ) );
      d = std::min( std::max( d, 0.1*std::min( h0, h1 ) ), 0.999*L );
      const Values x = eval( e0 + d );
      const double h = step;
      if ( d*d > 0.9*h0*h ) {
        // The curves change faster than expected
        const double e = e0 + d*std::sqrt( h0 )/( std::sqrt( h0 ) + std::sqrt( h ) );
        add( e, eval( e ) );
      }
      e0 += d;
      h0 = h;
      add( e0, x );
    }
    e0 = e1;
    h0 = h1;
    add( e0, v1 );
  }
}

UpperEnd::UpperEnd( const Element& el, double temperature, double emax )
  : m_emax( emax ), m_last( emax ), m_average( el.direct( temperature, 0.75*emax, 0.25*emax ) )
{
  for ( auto k : { &Values::abs, &Values::re, &Values::im, &Values::coh, &Values::inc, &Values::rest, &Values::tot } )
    ( m_average.*k ).d = 0.0;
  if ( emax != 1000.0 )
    return;
  // Absorption and scattering at emax. To the latter, the shifts of the
  // scattering lengths and the changes of the incoherent part are added.
  double absn = 0.0, tot = 0.0, add = el.incadd + el.inc.diff;
  m_parts = el.parts;
  for ( auto& p : m_parts ) {
    absn += p.weight*p.nuc->average( 0, emax ).v;
    tot += p.weight*p.nuc->average( 1, emax ).v;
    m_last = std::max( m_last, p.nuc->last() );
    for ( unsigned j = 0; j < p.nuc->nstates; ++j )
      add += 4*kPi*p.weight*p.nuc->weights[j]*p.shift[j]*( 2*p.nuc->background( 2+2*j, emax ).v + p.shift[j] );
  }
  m_factor = std::max( 0.5, 1.0 + add/tot );
  m_absfactor = absn > 0.0 ? std::max( 0.0, 1.0 + el.absadd/absn ) : 1.0;
}

Values UpperEnd::operator()( double e ) const
{
  Values v = m_average;
  if ( m_parts.empty() )
    return v;
  VD a, s;
  for ( auto& p : m_parts ) {
    a += p.weight*p.nuc->average( 0, e );
    s += p.weight*p.nuc->average( 1, e );
  }
  // Factors change to 1, evenly in log(E) and with a smooth function
  const double iL = 1.0/std::log( kLastFactor/m_emax );
  const double x = std::min( 1.0, std::max( 0.0, std::log( e/m_emax )*iL ) );
  const VD left{ 1 - x*x*( 3 - 2*x ), -6*x*( 1 - x )*iL/e };
  auto factor = [&left]( double f ) { return VD{ 1 + ( f - 1 )*left.v, ( f - 1 )*left.d }; };
  v.abs = factor( m_absfactor )*a;
  // All parts of scattering change by the same factor
  const VD r = ( 1.0/m_average.tot.v )*( factor( m_factor )*s );
  for ( auto k : { &Values::coh, &Values::inc, &Values::rest, &Values::tot } )
    v.*k = ( m_average.*k ).v*r;
  const double q = std::sqrt( r.v );
  for ( auto k : { &Values::re, &Values::im } )
    v.*k = ( m_average.*k ).v*VD{ q, 0.5*r.d/q };
  return v;
}

Values UpperEnd::fade( const Values& v, double e ) const
{
  const double e0 = start( m_emax );
  if ( !( e > e0 ) )
    return v;
  const Values end = (*this)( e );
  if ( e >= m_emax )
    return end;
  const double iL = 1.0/std::log( m_emax/e0 ), x = std::log( e/e0 )*iL;
  const VD s{ x*x*( 3 - 2*x ), 6*x*( 1 - x )*iL/e }, r{ 1 - s.v, -s.d };
  Values f;
  for ( auto k : { &Values::abs, &Values::re, &Values::im, &Values::rest, &Values::tot } )
    f.*k = r*( v.*k ) + s*( end.*k );
  f.coh = ( 4*kPi )*( f.re*f.re + f.im*f.im );
  f.inc = f.tot - f.rest - f.coh; // not negative, if it is not in v and end
  return f;
}

void UpperEnd::apply( AtomTables& t ) const
{
  for ( std::size_t i = t.E.size(); i > 0 && t.E[i-1] > start( m_emax ); --i )
    t.v[i-1] = fade( t.v[i-1], t.E[i-1] );
  const int n = static_cast<int>( std::ceil( 8*std::log2( m_last/m_emax ) - 1e-6 ) );
  for ( int i = 1; i <= n; ++i ) {
    t.E.push_back( m_emax*std::pow( m_last/m_emax, double( i )/n ) );
    t.v.push_back( (*this)( t.E.back() ) );
  }
}
