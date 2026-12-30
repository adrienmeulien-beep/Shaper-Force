#pragma once

class MidiSink
{
public:
    virtual ~MidiSink() = default;
    virtual void sendCC(int controller, int value) = 0;
};
