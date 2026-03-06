from typing import Optional

from polytrackermidi.parsers.patterns import Pattern, Note
from midiutil import MIDIFile

from polytrackermidi.parsers.project import Song


class BaseMidiExporter:
    """Base class for all midi exporters"""

    # midi utils uses either ticks of beats (quarter notes) as time
    # beats are expressed in floats
    # tracker uses 1/16 of s note
    # so this value is a tracker step duration to use with MIDIUtil
    MIDI_16TH_NOTE_TIME_VALUE = 0.25

    def write_midi_file(self, path: str):

        midi_file = self.generate_midi()

        with open(path, "wb") as output_file:
            midi_file.writeFile(output_file)


class PatternToMidiExporter(BaseMidiExporter):

    def __init__(self, pattern: Pattern, tempo_bpm=120):

        self.pattern = pattern
        # patterns themselves do not store tempo information
        # as it is set globally for the whole song, so we just
        # go with whatever is passed to us
        self.tempo_bpm = tempo_bpm

    @staticmethod
    def get_midi_note_value(note: Note):
        if note.is_empty():
            raise ValueError("Cannot get midi note value for empty note!")

        if note.is_off_fad_or_cut():
            raise ValueError("Cannot get midi note value for note off event!")

        # midi middle C (C4) is 60
        # tracker C4 is 48
        return note.value+12

    def generate_midi(self, midi_file: MIDIFile = None,
                      start_time_offset: float = 0) -> MIDIFile:

        TRACKER_MAX_TRACKS = 12
        channel = 0
        default_volume = 127

        if not midi_file:
            midi_file = MIDIFile(TRACKER_MAX_TRACKS)
            midi_file.addTempo(track=0, time=0, tempo=self.tempo_bpm)

            for i in range(TRACKER_MAX_TRACKS):
                midi_file.addTrackName(track=i, time=0, trackName=f"Tracker Track {i+1}")

        for track_idx, track in enumerate(self.pattern.tracks):
            for step_number in range(track.length):
                step = track.steps[step_number]
                step_time = start_time_offset + step_number * self.MIDI_16TH_NOTE_TIME_VALUE

                # Instrument hex mapping: Map Tracker 1-based instrument to MIDI 0-based PC
                if step.instrument_number is not None and 1 <= step.instrument_number <= 128:
                    midi_file.addProgramChange(track_idx, channel, step_time, step.instrument_number - 1)

                if step.note.is_empty():
                    continue

                if step.note.is_off_fad_or_cut():
                    continue

                note_end_position = None

                for inner_step_number in range(step_number + 1, track.length):
                    inner_step = track.steps[inner_step_number]
                    if inner_step.note.is_off_fad_or_cut() or not inner_step.note.is_empty():
                        note_end_position = inner_step_number
                        break

                if not note_end_position:
                    note_end_position = track.length

                duration = (note_end_position - step_number) * self.MIDI_16TH_NOTE_TIME_VALUE

                if step.get_arp():
                    arp = step.get_arp()
                    notes_iterator = arp.get_notes_iterator()

                    arp_note_start_time = step_time
                    arp_end_time = start_time_offset + note_end_position * self.MIDI_16TH_NOTE_TIME_VALUE
                    arp_note_duration = arp.division * self.MIDI_16TH_NOTE_TIME_VALUE

                    for note in notes_iterator:
                        if arp_note_start_time >= arp_end_time:
                            break

                        if arp_note_start_time + arp_note_duration >= arp_end_time:
                            arp_note_duration = arp_end_time - arp_note_start_time

                        midi_file.addNote(track=track_idx,
                                          channel=channel,
                                          pitch=self.get_midi_note_value(note),
                                          time=arp_note_start_time,
                                          duration=arp_note_duration,
                                          volume=default_volume)

                        arp_note_start_time += arp_note_duration

                else:
                    notes_to_play = []
                    if hasattr(step, 'get_chord') and step.get_chord():
                        notes_to_play = step.get_chord().notes
                    else:
                        notes_to_play = [step.note]

                    for note_obj in notes_to_play:
                        midi_file.addNote(
                            track=track_idx,
                            channel=channel,
                            pitch=self.get_midi_note_value(note_obj),
                            time=step_time,
                            duration=duration,
                            volume=default_volume,
                        )

        return midi_file


class SongToMidiExporter(BaseMidiExporter):

    def __init__(self, song: Song):
        self.song = song

    def generate_midi(self) -> MIDIFile:
        TRACKER_MAX_TRACKS = 12

        midi_file = MIDIFile(TRACKER_MAX_TRACKS)
        midi_file.addTempo(track=0, time=0, tempo=self.song.bpm)

        for i in range(TRACKER_MAX_TRACKS):
            midi_file.addTrackName(track=i, time=0, trackName=f"Tracker Track {i+1}")

        previous_pattern: Optional[Pattern] = None
        start_time_offset = 0

        for pattern in self.song.get_song_as_patterns():
            exporter = PatternToMidiExporter(pattern=pattern)

            if previous_pattern:
                start_time_offset += previous_pattern.tracks[0].length * self.MIDI_16TH_NOTE_TIME_VALUE

            midi_file = exporter.generate_midi(midi_file=midi_file,
                                               start_time_offset=start_time_offset)

            previous_pattern = pattern

        return midi_file