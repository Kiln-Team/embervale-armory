// rdo <bc7|bc5|bc1> <width> <height> <lambda> <window> <in> <out>: makes finished block textures (all levels, largest first) repeat themselves more, so that a zip gets smaller.
// build: g++ -O3 -march=x86-64-v3 -std=c++17 -static -include cstdint -I<bc7enc_rdo> rdo.cpp <bc7enc_rdo>/{ert,bc7decomp,rgbcx}.cpp -o rdo.exe
// Format and size stay the same. Prints the error of the new blocks against the old ones per level 0. Needs bc7enc_rdo (MIT): ert.cpp, bc7decomp.cpp, rgbcx.cpp.
#include "ert.h"
#include "bc7decomp.h"
#include "rgbcx.h"
#include <fstream>
#include <iterator>
#include <algorithm>
static bool un7(const void* b, ert::color_rgba* p, uint32_t, void*) { return bc7decomp::unpack_bc7(b, (bc7decomp::color_rgba*)p); }
static bool un4(const void* b, ert::color_rgba* p, uint32_t, void*) { memset(p, 0, 64); for (int i = 0; i < 16; i++) p[i].m_c[3] = 255; rgbcx::unpack_bc4(b, (uint8_t*)p, 4); return true; }
static bool un1(const void* b, ert::color_rgba* p, uint32_t, void*) { rgbcx::unpack_bc1(b, p); return true; }
int main(int c, char** v) {
	if (c != 8) return 2;
	std::string k = v[1]; int w = atoi(v[2]), h = atoi(v[3]); std::ifstream f(v[6], std::ios::binary); std::vector<uint8_t> d((std::istreambuf_iterator<char>(f)), {}); rgbcx::init();
	const int size = k == "bc1" ? 8 : 16, part = k == "bc7" ? 16 : 8, comps = k == "bc7" ? 4 : k == "bc1" ? 3 : 1; auto un = k == "bc7" ? un7 : k == "bc1" ? un1 : un4; double err = 0, count = 0; size_t at = 0; bool first = true;
	while (at < d.size()) {
		uint32_t n = std::max(1, (w + 3) / 4) * std::max(1, (h + 3) / 4); if (at + (size_t)n * size > d.size()) { puts("bad size"); return 3; }
		for (int o = 0; o < size; o += part) {
			std::vector<ert::color_rgba> px(n * 16), now(16); std::vector<float> scale(n);
			ert::reduce_entropy_params p; p.m_lambda = (float)atof(v[4]); p.m_lookback_window_size = atoi(v[5]); p.m_try_two_matches = true; for (int q = comps; q < 4; q++) p.m_color_weights[q] = 0;
			for (uint32_t i = 0; i < n; i++) {
				un(&d[at + (size_t)i * size + o], &px[i * 16], i, nullptr); double most = 0;
				for (int q = 0; q < comps && q < 3; q++) { double s = 0, s2 = 0; for (int j = 0; j < 16; j++) { double x = px[i * 16 + j].m_c[q]; s += x; s2 += x * x; } most = std::max(most, sqrt(std::max(0.0, s2 / 16 - s * s / 256))); }
				double y = std::min(1.0, most / p.m_max_smooth_block_std_dev); scale[i] = (float)(p.m_smooth_block_max_mse_scale + (1.0 - p.m_smooth_block_max_mse_scale) * y * y);    // smooth places are kept better
			}
			uint32_t changed = 0; if (n > 1 && !ert::reduce_entropy(&d[at + o], n, size, part, 4, 4, comps, px.data(), p, changed, un, nullptr, &scale)) { puts("failed"); return 4; }
			if (first) for (uint32_t i = 0; i < n; i++) { un(&d[at + (size_t)i * size + o], now.data(), i, nullptr); for (int j = 0; j < 16; j++) for (int q = 0; q < std::min(comps, 3); q++) { double e = (double)now[j].m_c[q] - px[i * 16 + j].m_c[q]; err += e * e; count++; } }
		}
		at += (size_t)n * size; w = std::max(1, w / 2); h = std::max(1, h / 2); first = false;
	}
	std::ofstream(v[7], std::ios::binary).write((char*)d.data(), d.size()); printf("%.3f\n", sqrt(err / std::max(1.0, count))); return 0;
}
