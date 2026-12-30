#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>

class Envelope
{
public:
    enum class Mode { Loop, OneShot, Manual };

    struct Settings
    {
        std::array<float, 5> levels{{0.0f, 100.0f, 50.0f, 50.0f, 0.0f}};
        std::array<float, 4> durationsMs{{0.0f, 100.0f, 200.0f, 300.0f}};
        float timeScale = 1.0f;
    };

    Envelope() { reset(); }

    void configure(const Settings& settings)
    {
        settings_ = settings;
        settings_.timeScale = clamp(settings_.timeScale, 0.000001f, 1000000.0f);
        for (float& level : settings_.levels) level = clamp(level, 0.0f, 100.0f);
        for (float& duration : settings_.durationsMs) duration = std::max(0.0f, duration);
        if (positionMs_ > totalMs()) positionMs_ = totalMs();
    }

    void setMode(Mode mode)
    {
        if (mode_ == mode) return;
        mode_ = mode;
        positionMs_ = 0.0;
        active_ = mode_ == Mode::Loop;
    }

    Mode mode() const { return mode_; }

    void setManual(float percent)
    {
        manual_ = clamp(percent, 0.0f, 100.0f);
        if (mode_ == Mode::Manual) positionMs_ = totalMs() * manual_ / 100.0f;
    }

    void trigger()
    {
        if (mode_ == Mode::Manual) return;
        positionMs_ = 0.0;
        active_ = true;
    }

    void reset()
    {
        positionMs_ = 0.0;
        manual_ = 0.0f;
        active_ = false;
    }

    float totalMs() const
    {
        float total = 0.0f;
        for (float duration : settings_.durationsMs) total += duration * settings_.timeScale;
        return total;
    }

    float position() const { return static_cast<float>(positionMs_); }
    float value() const { return valueAt(positionMs_); }

    float advance(int frames, double sampleRate, bool playing)
    {
        if (frames <= 0 || sampleRate <= 0.0) return value();
        const double stepMs = frames * 1000.0 / sampleRate;
        switch (mode_)
        {
            case Mode::Loop:
                if (playing)
                {
                    active_ = true;
                    positionMs_ += stepMs;
                    const double total = totalMs();
                    if (total <= 0.0) positionMs_ = 0.0;
                    else if (positionMs_ >= total) positionMs_ = std::fmod(positionMs_, total);
                }
                break;
            case Mode::OneShot:
                if (active_)
                {
                    positionMs_ += stepMs;
                    const double total = totalMs();
                    if (positionMs_ >= total)
                    {
                        positionMs_ = total;
                        active_ = false;
                    }
                }
                break;
            case Mode::Manual:
                positionMs_ = totalMs() * manual_ / 100.0;
                active_ = false;
                break;
        }
        return value();
    }

    float valueAt(double position) const
    {
        const double total = totalMs();
        if (total <= 0.0) return settings_.levels[4];
        position = std::clamp(position, 0.0, total);
        double start = 0.0;
        for (std::size_t i = 0; i < settings_.durationsMs.size(); ++i)
        {
            const double duration = settings_.durationsMs[i] * settings_.timeScale;
            const double end = start + duration;
            if (position <= end || i + 1 == settings_.durationsMs.size())
            {
                if (duration <= 0.0) return settings_.levels[i + 1];
                const double t = std::clamp((position - start) / duration, 0.0, 1.0);
                return settings_.levels[i] + (settings_.levels[i + 1] - settings_.levels[i]) * static_cast<float>(t);
            }
            start = end;
        }
        return settings_.levels[4];
    }

private:
    static float clamp(float value, float low, float high)
    {
        return std::max(low, std::min(high, value));
    }

    Settings settings_{};
    Mode mode_ = Mode::Loop;
    double positionMs_ = 0.0;
    float manual_ = 0.0f;
    bool active_ = false;
};
