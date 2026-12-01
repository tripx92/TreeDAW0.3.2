#include "treedaw_api.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
#include <vector>

static int renderDemo(const char* outPath, double beats) {
    td_engine* e = td_create(1);
    int fd = ::open(outPath, O_CREAT | O_TRUNC | O_WRONLY, 0644);
    if (fd < 0) { std::perror(outPath); td_destroy(e); return 1; }
    int frames = td_export_fd(e, fd, 0, -1, 0, beats, 1.5, 0, 0, 24, 0, 0);
    ::close(fd);
    td_destroy(e);
    std::printf("rendered %d frames (%.2fs @ 48kHz) -> %s\n", frames, frames / 48000.0, outPath);
    return frames > 0 ? 0 : 1;
}

static int runSelfTest() {
    td_engine* e = td_create(1);
    float snap[16 + 128 * 8] = {};
    td_cmd(e, 1, 0, 0, 0, 0.f, 0.f);
    std::vector<float> buf(512 * 2);
    for (int i = 0; i < 40; i++) td_process(e, buf.data(), 512, nullptr, 0);
    td_snapshot(e, snap);
    float peak = 0.f;
    for (float x : buf) if (x > peak) peak = x;
    int pc = td_param_count(0);
    char fmt[32] = {}; td_param_format(0, 0, 0.85f, fmt, sizeof(fmt));
    float meta[16] = {}, notes[64 * 6] = {}; char err[128] = {};
    int ok = td_eval_strudel("note(\"f1 ab1 c2 eb2\").s(\"sawtooth\")", meta, notes, 64, err, sizeof(err));
    td_destroy(e);
    std::printf("beat=%.3f peak=%.3f params=%d 0.85=%s strudel=%d(%d notes)\n",
                snap[0], peak, pc, fmt, ok, (int)meta[12]);
    return (snap[0] > 0.f && peak > 0.001f && pc > 10 && ok == 1) ? 0 : 1;
}

int main(int argc, char** argv) {
    if (argc >= 2 && std::strcmp(argv[1], "--test") == 0) return runSelfTest();
    if (argc >= 2 && std::strcmp(argv[1], "--render") == 0) {
        const char* out = argc >= 3 ? argv[2] : "treedaw_demo.wav";
        double beats = argc >= 4 ? std::atof(argv[3]) : 16.0;
        return renderDemo(out, beats);
    }
    std::printf("usage: treedaw_cli --test | --render [out.wav] [beats]\n");
    return 0;
}
