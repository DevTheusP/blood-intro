#include <bit>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <memory>
#include <vector>
using U = uint64_t;
using std::string;
using std::to_string;
struct Body {
  double x, y, vx, vy;
};

string bodies() {
  std::vector<Body> ps;
  ps.reserve(1024);
  for (U i = 0; i < 1024; ++i)
    ps.push_back({double(i % 32), double(i / 32), 0, 0});
  for (int step = 0; step < 64; ++step) {
    for (auto &p : ps) {
      double ax = 0, ay = 0;
      for (const auto &q : ps) {
        double dx = q.x - p.x, dy = q.y - p.y;
        double r = dx * dx + dy * dy + 0.01;
        double f = 1.0 / (r * std::sqrt(r));
        ax += dx * f;
        ay += dy * f;
      }
      p.vx += ax * 0.01;
      p.vy += ay * 0.01;
    }
    for (auto &p : ps) {
      p.x += p.vx * 0.01;
      p.y += p.vy * 0.01;
    }
  }
  string out;
  for (auto p : ps)
    out += to_string(std::bit_cast<U>(p.x)) + " " +
           to_string(std::bit_cast<U>(p.y)) + " " +
           to_string(std::bit_cast<U>(p.vx)) + " " +
           to_string(std::bit_cast<U>(p.vy)) + "\n";
  return out;
}

string mandel() {
  string out;
  for (U row = 0; row < 800; row++) {
    double cy = row / 400.0 - 1.0;
    U sum = 0;
    for (U col = 0; col < 1200; col++) {
      double cx = col / 400.0 - 2.0, x = 0, y = 0;
      for (U k = 0; k < 384; k++) {
        if (x * x + y * y > 4.0)
          break;
        double nx = x * x - y * y + cx;
        y = 2.0 * x * y + cy;
        x = nx;
        sum += col + 1;
      }
    }
    out += to_string(sum) + "\n";
  }
  return out;
}

// Generated canonical NDJSON only.
string filter() {
  std::ifstream file("data.ndjson", std::ios::binary | std::ios::ate);
  file.exceptions(std::ios::badbit | std::ios::failbit);
  auto len = file.tellg();
  auto data = std::make_unique_for_overwrite<unsigned char[]>(len);
  file.seekg(0);
  file.read(reinterpret_cast<char *>(data.get()), len);
  U n = 0, id = 0, total = 0, count = 0;
  for (size_t i = 0; i < size_t(len); i++) {
    auto b = data[i];
    if (b >= 48 && b <= 57)
      n = n * 10 + (b - 48);
    else if (b == 44) {
      id = n;
      n = 0;
    } else if (b == 10) {
      if (n >= 900000) {
        total += id + n;
        count++;
      }
      n = 0;
    }
  }
  return to_string(count) + " " + to_string(total) + "\n";
}
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  string mode = argv[1];
  if (mode == "bodies")
    std::cout << bodies();
  else if (mode == "mandel")
    std::cout << mandel();
  else if (mode == "json")
    std::cout << filter();
  else
    return 1;
}
