#include "mpc_plugin.h"

#include "AlsaMidi.h"
#include "Envelope.h"
#include "MidiSink.h"

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

namespace
{
float tempoTimeScale(const mpc::Transport& transport)
{
    if (!transport.valid || !transport.tempoValid || transport.bpm <= 0.0) return 1.0f;
    return static_cast<float>(120.0 / transport.bpm);
}
}

class Shaper : public mpc::Plugin
{
public:
    enum ParamIndex
    {
        kMode = 0,
        kCC = 1,
        kManual = 2,
        kPoint1 = 3,
        kTime1 = 4,
        kPoint2 = 5,
        kTime2 = 6,
        kPoint3 = 7,
        kTime3 = 8,
        kPoint4 = 9,
        kTime4 = 10,
        kPoint5 = 11,
        kTimeScale = 12,
        kNumParams
    };

    Shaper() : Shaper(nullptr) {}

    explicit Shaper(MidiSink* sink)
        : mpc::Plugin(makeInfo()),
          sink_(sink != nullptr ? sink : &alsa_),
          instance_(nextInstance_.fetch_add(1))
    {
        addParam(mpc::choiceParam("mode", "Mode", {"Loop", "1-Shot", "Manual"}, 0));
        std::vector<std::string> controllers;
        for (int controller = 0; controller < 128; ++controller)
            controllers.push_back(std::to_string(controller));
        addParam(mpc::choiceParam("cc", "CC", controllers, 1));
        addParam(mpc::floatParam("manual", "Manual", 0.0f, 100.0f, 0.0f, "%", 0));
        addParam(mpc::floatParam("point1", "Point 1", 0.0f, 100.0f, 0.0f, "%", 0));
        addParam(mpc::floatParam("time1", "Delay", 0.0f, 10000.0f, 0.0f, "ms", 0));
        addParam(mpc::floatParam("point2", "Point 2", 0.0f, 100.0f, 100.0f, "%", 0));
        addParam(mpc::floatParam("time2", "Attack", 0.0f, 10000.0f, 100.0f, "ms", 0));
        addParam(mpc::floatParam("point3", "Point 3", 0.0f, 100.0f, 50.0f, "%", 0));
        addParam(mpc::floatParam("time3", "Decay", 0.0f, 10000.0f, 200.0f, "ms", 0));
        addParam(mpc::floatParam("point4", "Point 4", 0.0f, 100.0f, 50.0f, "%", 0));
        addParam(mpc::floatParam("time4", "Release", 0.0f, 10000.0f, 300.0f, "ms", 0));
        addParam(mpc::floatParam("point5", "Point 5", 0.0f, 100.0f, 0.0f, "%", 0));
        addParam(mpc::floatParam("timescale", "Time Scale", 0.01f, 10.0f, 1.0f, "x", 2));
        addProgram("Init", {0, 1, 0, 0, 0, 100, 100, 50, 200, 50, 300, 0, 1});
    }

    ~Shaper() override { alsa_.close(); }

    void prepare(double sampleRate, int maxBlockSize) override
    {
        (void)sampleRate;
        (void)maxBlockSize;
        if (sink_ == &alsa_)
        {
            char name[64];
            if (instance_ <= 1) std::snprintf(name, sizeof(name), "Shaper Force");
            else std::snprintf(name, sizeof(name), "Shaper Force %d", instance_);
            if (!alsa_.open(name)) mpc::log("Shaper Force: ALSA is unavailable");
        }
        envelope_.reset();
        wasPlaying_ = false;
        lastCC_ = -1;
        lastController_ = -1;
    }

    void reset() override
    {
        envelope_.reset();
        wasPlaying_ = false;
        lastCC_ = -1;
        lastController_ = -1;
    }

    void process(mpc::ProcessContext& ctx) override
    {
        Envelope::Settings settings;
        settings.levels = {get(kPoint1), get(kPoint2), get(kPoint3), get(kPoint4), get(kPoint5)};
        settings.durationsMs = {get(kTime1), get(kTime2), get(kTime3), get(kTime4)};
        settings.timeScale = get(kTimeScale) * tempoTimeScale(ctx.transport);
        envelope_.configure(settings);

        const int mode = getInt(kMode);
        envelope_.setMode(mode == 1 ? Envelope::Mode::OneShot : mode == 2 ? Envelope::Mode::Manual : Envelope::Mode::Loop);
        envelope_.setManual(get(kManual));

        const bool playing = ctx.transport.valid && ctx.transport.playing;
        if (playing && !wasPlaying_) envelope_.trigger();
        wasPlaying_ = playing;

        const int controller = std::max(0, std::min(127, getInt(kCC)));
        int frame = 0;
        int midiIndex = 0;
        while (frame < ctx.numFrames)
        {
            while (midiIndex < ctx.numMidiEvents && ctx.midi[midiIndex].sampleOffset <= frame)
            {
                if (ctx.midi[midiIndex].isNoteOn()) envelope_.trigger();
                ++midiIndex;
            }

            int segmentEnd = ctx.numFrames;
            if (midiIndex < ctx.numMidiEvents)
                segmentEnd = std::max(frame + 1, std::min(ctx.numFrames, ctx.midi[midiIndex].sampleOffset));
            const int chunk = std::min(32, segmentEnd - frame);
            const float level = envelope_.advance(chunk, ctx.sampleRate, playing);
            const int value = std::max(0, std::min(127, static_cast<int>(std::lround(level * 127.0f / 100.0f))));
            if (value != lastCC_ || controller != lastController_)
            {
                sink_->sendCC(controller, value);
                lastCC_ = value;
                lastController_ = controller;
            }
            frame += chunk;
        }
    }

private:
    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo info;
        info.name = "Shaper Force";
        info.vendor = "adrienmeulien-beep";
        info.uniqueId = MPC_FOURCC('S', 'h', 'F', 'v');
        info.version = 1000;
        info.isInstrument = true;
        info.numInputs = 0;
        info.numOutputs = 2;
        info.wantsMidi = true;
        info.sendsMidi = false;
        return info;
    }

    static std::atomic<int> nextInstance_;
    Envelope envelope_;
    AlsaMidi alsa_;
    MidiSink* sink_;
    int instance_;
    bool wasPlaying_ = false;
    int lastCC_ = -1;
    int lastController_ = -1;
};

std::atomic<int> Shaper::nextInstance_{1};

MPC_PLUGIN_ENTRY(Shaper)
