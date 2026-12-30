#include "../src/Shaper.cpp"

#include <cassert>
#include <iostream>
#include <utility>
#include <vector>

struct FakeSink : MidiSink
{
    std::vector<std::pair<int, int>> events;

    void sendCC(int controller, int value) override
    {
        events.emplace_back(controller, value);
    }
};

static mpc::ProcessContext makeContext(float* left, float* right, int frames, bool playing)
{
    mpc::ProcessContext context;
    static float* outputs[2];
    outputs[0] = left;
    outputs[1] = right;
    context.outputs = outputs;
    context.numInputs = 0;
    context.numOutputs = 2;
    context.numFrames = frames;
    context.sampleRate = 44100.0;
    context.transport.valid = true;
    context.transport.playing = playing;
    context.transport.ppqValid = true;
    context.transport.bpm = 120.0;
    return context;
}

static void setShape(Shaper& plugin, const std::array<float, 5>& levels, const std::array<float, 4>& times)
{
    plugin.set(Shaper::kPoint1, levels[0]);
    plugin.set(Shaper::kPoint2, levels[1]);
    plugin.set(Shaper::kPoint3, levels[2]);
    plugin.set(Shaper::kPoint4, levels[3]);
    plugin.set(Shaper::kPoint5, levels[4]);
    plugin.set(Shaper::kTime1, times[0]);
    plugin.set(Shaper::kTime2, times[1]);
    plugin.set(Shaper::kTime3, times[2]);
    plugin.set(Shaper::kTime4, times[3]);
    plugin.set(Shaper::kTimeScale, 1.0f);
}

static void testEnvelopeModes()
{
    Envelope envelope;
    Envelope::Settings settings;
    settings.levels = {0.0f, 100.0f, 0.0f, 100.0f, 0.0f};
    settings.durationsMs = {100.0f, 100.0f, 100.0f, 100.0f};
    envelope.configure(settings);

    envelope.setMode(Envelope::Mode::Manual);
    envelope.setManual(12.5f);
    assert(std::fabs(envelope.advance(0, 44100.0, false) - 50.0f) < 0.001f);
    assert(std::fabs(envelope.position() - 50.0f) < 0.001f);

    envelope.setMode(Envelope::Mode::Loop);
    envelope.trigger();
    envelope.advance(100, 1000.0, true);
    assert(std::fabs(envelope.position() - 100.0f) < 0.001f);
    assert(std::fabs(envelope.value() - 100.0f) < 0.001f);
    envelope.advance(100, 1000.0, true);
    assert(std::fabs(envelope.position() - 200.0f) < 0.001f);
    envelope.advance(200, 1000.0, true);
    assert(std::fabs(envelope.position() - 0.0f) < 0.001f);

    envelope.setMode(Envelope::Mode::OneShot);
    envelope.trigger();
    envelope.advance(100, 1000.0, true);
    assert(std::fabs(envelope.position() - 100.0f) < 0.001f);
    envelope.advance(1000, 1000.0, true);
    assert(std::fabs(envelope.position() - 400.0f) < 0.001f);
    assert(std::fabs(envelope.value() - 0.0f) < 0.001f);
    envelope.advance(100, 1000.0, true);
    assert(std::fabs(envelope.position() - 400.0f) < 0.001f);
}

static void testManualCCOutput()
{
    FakeSink sink;
    Shaper plugin(&sink);
    plugin.prepare(44100.0, 128);
    plugin.set(Shaper::kMode, 2);
    plugin.set(Shaper::kCC, 20);
    plugin.set(Shaper::kManual, 12.5f);
    setShape(plugin, {0.0f, 100.0f, 0.0f, 100.0f, 0.0f}, {100.0f, 100.0f, 100.0f, 100.0f});

    float left[128] = {};
    float right[128] = {};
    mpc::ProcessContext context = makeContext(left, right, 128, false);
    plugin.process(context);

    assert(!sink.events.empty());
    assert(sink.events.back().first == 20);
    assert(sink.events.back().second == 64);
}

static void testControllerChangeIsSent()
{
    FakeSink sink;
    Shaper plugin(&sink);
    plugin.prepare(44100.0, 128);
    plugin.set(Shaper::kMode, 2);
    plugin.set(Shaper::kManual, 50.0f);
    setShape(plugin, {0.0f, 100.0f, 0.0f, 100.0f, 0.0f}, {100.0f, 100.0f, 100.0f, 100.0f});

    float left[128] = {};
    float right[128] = {};
    mpc::ProcessContext context = makeContext(left, right, 128, false);
    plugin.process(context);
    plugin.set(Shaper::kCC, 7);
    plugin.process(context);

    assert(sink.events.size() >= 2);
    assert(sink.events[sink.events.size() - 2].first == 1);
    assert(sink.events.back().first == 7);
}

static int oneShotCCAtBpm(double bpm)
{
    FakeSink sink;
    Shaper plugin(&sink);
    plugin.prepare(1000.0, 128);
    plugin.set(Shaper::kMode, 1);
    plugin.set(Shaper::kTempoDivision, 2);
    setShape(plugin, {0.0f, 100.0f, 0.0f, 100.0f, 0.0f}, {100.0f, 100.0f, 100.0f, 100.0f});

    float left[100] = {};
    float right[100] = {};
    mpc::ProcessContext context = makeContext(left, right, 100, true);
    context.sampleRate = 1000.0;
    context.transport.tempoValid = true;
    context.transport.bpm = bpm;
    plugin.process(context);
    return sink.events.empty() ? -1 : sink.events.back().second;
}

static void testTempoSync()
{
    mpc::Transport transport;
    transport.valid = true;
    transport.tempoValid = true;
    transport.bpm = 120.0;
    assert(std::fabs(tempoDivisionScale(2, transport, 400.0f) - 1.25f) < 0.001f);
    assert(std::fabs(tempoDivisionScale(0, transport, 400.0f) - 5.0f) < 0.001f);
    transport.bpm = 60.0;
    assert(std::fabs(tempoDivisionScale(2, transport, 400.0f) - 2.5f) < 0.001f);
    assert(oneShotCCAtBpm(120.0) == 102);
    assert(oneShotCCAtBpm(60.0) == 51);

    transport.bpm = 120.0;
    Envelope envelope;
    Envelope::Settings settings;
    settings.durationsMs = {1.0f, 1.0f, 1.0f, 1.0f};
    settings.timeScale = tempoDivisionScale(0, transport, 4.0f);
    envelope.configure(settings);
    assert(std::fabs(envelope.totalMs() - 2000.0f) < 0.01f);
}

static void testEnvelopeParameterKinds()
{
    FakeSink sink;
    Shaper plugin(&sink);
    const int indices[] = {
        Shaper::kPoint1, Shaper::kTime1, Shaper::kPoint2, Shaper::kTime2, Shaper::kPoint3,
        Shaper::kTime3, Shaper::kPoint4, Shaper::kTime4, Shaper::kPoint5
    };
    for (int index : indices) assert(plugin.param(index).kind == mpc::Param::Kind::Int);
    assert(plugin.param(Shaper::kCC).kind == mpc::Param::Kind::Int);
    assert(plugin.param(Shaper::kTempoDivision).kind == mpc::Param::Kind::Choice);
}

int main()
{
    testEnvelopeModes();
    testManualCCOutput();
    testControllerChangeIsSent();
    testTempoSync();
    testEnvelopeParameterKinds();
    std::cout << "Shaper tests passed\n";
    return 0;
}
