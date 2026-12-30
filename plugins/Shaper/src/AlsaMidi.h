#pragma once

#include "MidiSink.h"

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <dlfcn.h>

union SeqData
{
    unsigned char raw8[12];
    unsigned int raw32[3];
    struct
    {
        unsigned int length;
        void* pointer;
    } external;
};

struct SeqAddress
{
    unsigned char client;
    unsigned char port;
};

struct SeqEvent
{
    unsigned char type;
    unsigned char flags;
    char tag;
    unsigned char queue;
    unsigned int time[2];
    SeqAddress source;
    SeqAddress destination;
    SeqData data;
};

static_assert(sizeof(SeqEvent) == (sizeof(void*) == 8 ? 32u : 28u), "Unexpected ALSA event layout");

class AlsaMidi final : public MidiSink
{
public:
    ~AlsaMidi() override { close(); }

    bool open(const char* name)
    {
        close();
        library_ = dlopen("libasound.so.2", RTLD_NOW | RTLD_LOCAL);
        if (library_ == nullptr) return false;

        seqOpen = reinterpret_cast<SeqOpen>(dlsym(library_, "snd_seq_open"));
        seqClose = reinterpret_cast<SeqClose>(dlsym(library_, "snd_seq_close"));
        seqSetName = reinterpret_cast<SeqSetName>(dlsym(library_, "snd_seq_set_client_name"));
        seqCreatePort = reinterpret_cast<SeqCreatePort>(dlsym(library_, "snd_seq_create_simple_port"));
        seqNonBlock = reinterpret_cast<SeqNonBlock>(dlsym(library_, "snd_seq_nonblock"));
        seqClientId = reinterpret_cast<SeqClientId>(dlsym(library_, "snd_seq_client_id"));
        seqOutputDirect = reinterpret_cast<SeqOutputDirect>(dlsym(library_, "snd_seq_event_output_direct"));
        midiNew = reinterpret_cast<MidiNew>(dlsym(library_, "snd_midi_event_new"));
        midiEncode = reinterpret_cast<MidiEncode>(dlsym(library_, "snd_midi_event_encode"));
        midiReset = reinterpret_cast<MidiReset>(dlsym(library_, "snd_midi_event_reset_encode"));
        midiFree = reinterpret_cast<MidiFree>(dlsym(library_, "snd_midi_event_free"));

        if (seqOpen == nullptr || seqClose == nullptr || seqSetName == nullptr ||
            seqCreatePort == nullptr || seqOutputDirect == nullptr || midiNew == nullptr ||
            midiEncode == nullptr || midiReset == nullptr || midiFree == nullptr)
        {
            close();
            return false;
        }

        if (seqOpen(&sequence_, "default", 1, 0) < 0)
        {
            close();
            return false;
        }
        seqSetName(sequence_, name);
        port_ = seqCreatePort(sequence_, "MIDI Out", (1u << 0) | (1u << 5), (1u << 1) | (1u << 20));
        if (port_ < 0)
        {
            close();
            return false;
        }
        if (seqNonBlock != nullptr) seqNonBlock(sequence_, 1);
        if (midiNew(64, &encoder_) < 0)
        {
            close();
            return false;
        }
        ready_ = true;
        return true;
    }

    void close()
    {
        if (encoder_ != nullptr && midiFree != nullptr) midiFree(encoder_);
        if (sequence_ != nullptr && seqClose != nullptr) seqClose(sequence_);
        if (library_ != nullptr) dlclose(library_);
        encoder_ = nullptr;
        sequence_ = nullptr;
        library_ = nullptr;
        port_ = -1;
        ready_ = false;
    }

    void sendCC(int controller, int value) override
    {
        if (!ready_ || sequence_ == nullptr || encoder_ == nullptr) return;
        controller = std::max(0, std::min(127, controller));
        value = std::max(0, std::min(127, value));
        const unsigned char message[3] = {0xB0, static_cast<unsigned char>(controller), static_cast<unsigned char>(value)};
        SeqEvent event{};
        midiReset(encoder_);
        if (midiEncode(encoder_, message, 3, &event) <= 0) return;
        if (seqClientId != nullptr) event.source.client = static_cast<unsigned char>(seqClientId(sequence_));
        event.source.port = static_cast<unsigned char>(port_);
        event.destination.client = 254;
        event.destination.port = 253;
        event.queue = 253;
        seqOutputDirect(sequence_, &event);
    }

private:
    using SeqOpen = int (*)(void**, const char*, int, int);
    using SeqClose = int (*)(void*);
    using SeqSetName = int (*)(void*, const char*);
    using SeqCreatePort = int (*)(void*, const char*, unsigned int, unsigned int);
    using SeqNonBlock = int (*)(void*, int);
    using SeqClientId = int (*)(void*);
    using SeqOutputDirect = int (*)(void*, SeqEvent*);
    using MidiNew = int (*)(std::size_t, void**);
    using MidiEncode = long (*)(void*, const unsigned char*, long, SeqEvent*);
    using MidiReset = void (*)(void*);
    using MidiFree = void (*)(void*);

    void* library_ = nullptr;
    void* sequence_ = nullptr;
    void* encoder_ = nullptr;
    int port_ = -1;
    bool ready_ = false;

    SeqOpen seqOpen = nullptr;
    SeqClose seqClose = nullptr;
    SeqSetName seqSetName = nullptr;
    SeqCreatePort seqCreatePort = nullptr;
    SeqNonBlock seqNonBlock = nullptr;
    SeqClientId seqClientId = nullptr;
    SeqOutputDirect seqOutputDirect = nullptr;
    MidiNew midiNew = nullptr;
    MidiEncode midiEncode = nullptr;
    MidiReset midiReset = nullptr;
    MidiFree midiFree = nullptr;
};
