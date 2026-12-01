"""
sound.py - Procedural Sound Manager for Ultimate Speed Racing
Provides synthesized audio effects and background music with zero external file dependencies.
Handles mixer initialization, fallback modes, volume controls, and mute toggling safely.
"""

import math
import numpy as np
import pygame


class SoundManager:
    """Manages game audio effects, engine sounds, and music using procedural synthesis."""

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sfx_volume = 0.7
        self.music_volume = 0.5

        # Mixer initialization with safe fallback
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
            pygame.mixer.set_num_channels(16)
            self.enabled = True
        except Exception as e:
            print(f"[SoundManager] Audio initialization failed (silent fallback enabled): {e}")
            self.enabled = False

        self.sounds = {}
        self.music_channel = None
        self.engine_channel = None
        self.skid_channel = None

        if self.enabled:
            self._synthesize_audio_assets()
            try:
                self.music_channel = pygame.mixer.Channel(0)
                self.engine_channel = pygame.mixer.Channel(1)
                self.skid_channel = pygame.mixer.Channel(2)
            except Exception:
                pass

    def _synthesize_audio_assets(self):
        """Generates all game sound effects procedurally in memory."""
        sample_rate = 44100

        try:
            # 1. UI Click / Blip (Short 880Hz blip)
            duration = 0.08
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            envelope = np.exp(-t * 40)
            wave = 0.4 * np.sin(2 * np.pi * 880 * t) * envelope
            self.sounds["click"] = self._create_sound_from_array(wave, sample_rate)

            # 2. UI Select / Confirm (1050Hz upward chime)
            duration = 0.15
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            freq = np.linspace(520, 1040, len(t))
            envelope = np.exp(-t * 20)
            wave = 0.4 * np.sin(2 * np.pi * freq * t) * envelope
            self.sounds["select"] = self._create_sound_from_array(wave, sample_rate)

            # 3. Crash / Collision (Heavy low punch + white noise decay)
            duration = 0.65
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            low_thump = 0.6 * np.sin(2 * np.pi * 75 * np.exp(-t * 6) * t)
            noise = 0.7 * (np.random.rand(len(t)) * 2 - 1)
            envelope = np.exp(-t * 6.5)
            wave = (low_thump * 0.6 + noise * 0.4) * envelope
            self.sounds["crash"] = self._create_sound_from_array(wave, sample_rate)

            # 4. Tire Skid / Heavy Braking (Modulated noise)
            duration = 0.35
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            noise = (np.random.rand(len(t)) * 2 - 1)
            modulator = 0.5 + 0.5 * np.sin(2 * np.pi * 35 * t)
            envelope = np.minimum(t * 15, 1.0) * np.exp(-t * 5)
            wave = 0.35 * noise * modulator * envelope
            self.sounds["skid"] = self._create_sound_from_array(wave, sample_rate)

            # 5. Near Miss / Bonus Whoosh (Pitch shift laser/whoosh)
            duration = 0.28
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            freq = 1200 * np.exp(-t * 9) + 200
            envelope = np.sin(np.pi * (t / duration)) ** 1.5
            wave = 0.4 * np.sin(2 * np.pi * freq * t) * envelope
            self.sounds["near_miss"] = self._create_sound_from_array(wave, sample_rate)

            # 6. High Score Fanfare (Ascending major chord: C5 - E5 - G5 - C6)
            duration = 0.75
            total_samples = int(sample_rate * duration)
            wave = np.zeros(total_samples, dtype=np.float32)
            notes = [523.25, 659.25, 783.99, 1046.50]
            step = total_samples // 4
            for i, f in enumerate(notes):
                start = i * step
                n_t = np.linspace(0, (total_samples - start) / sample_rate, total_samples - start, False)
                env = np.exp(-n_t * 6)
                wave[start:] += 0.25 * np.sin(2 * np.pi * f * n_t) * env
            self.sounds["highscore"] = self._create_sound_from_array(wave, sample_rate)

            # 7. Looping Engine Rumble (Rich harmonic low-frequency loop)
            engine_dur = 1.0
            t_eng = np.linspace(0, engine_dur, int(sample_rate * engine_dur), False)
            f0 = 70.0  # Base idling RPM frequency
            eng_wave = (
                0.35 * np.sin(2 * np.pi * f0 * t_eng)
                + 0.25 * np.sin(2 * np.pi * (f0 * 2) * t_eng)
                + 0.15 * np.sin(2 * np.pi * (f0 * 3) * t_eng)
                + 0.10 * (np.random.rand(len(t_eng)) * 2 - 1) * 0.15
            )
            # Smooth loop boundary
            fade = int(sample_rate * 0.05)
            eng_wave[:fade] *= np.linspace(0, 1, fade)
            eng_wave[-fade:] *= np.linspace(1, 0, fade)
            self.sounds["engine"] = self._create_sound_from_array(eng_wave, sample_rate)

            # 8. Synthwave Background Music Loop (8-second rhythmic progression)
            self.sounds["bgm"] = self._generate_synthwave_bgm(sample_rate)

        except Exception as e:
            print(f"[SoundManager] Sound synthesis notice: {e}")

    def _generate_synthwave_bgm(self, sample_rate):
        """Generates an 8-second synthwave / electronic background music loop."""
        duration = 8.0
        total_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, total_samples, False)
        track = np.zeros(total_samples, dtype=np.float32)

        # Tempo: 120 BPM -> 0.5s per beat, 16 beats total
        beat_len = int(sample_rate * 0.5)
        eighth_len = int(sample_rate * 0.25)
        sixteenth_len = int(sample_rate * 0.125)

        # Bassline progression: Am - F - C - G (2 beats each, repeated)
        bass_freqs = [110.0, 110.0, 87.31, 87.31, 130.81, 130.81, 98.0, 98.0] * 2

        # 16th-note driving synth bass
        for idx, f in enumerate(bass_freqs):
            start_beat = idx * beat_len
            for sub in range(4):
                note_start = start_beat + sub * sixteenth_len
                sub_t = np.linspace(0, 0.125, sixteenth_len, False)
                env = np.exp(-sub_t * 18)
                # Sawtooth approximation
                saw = 0.18 * (
                    np.sin(2 * np.pi * f * sub_t)
                    + 0.5 * np.sin(4 * np.pi * f * sub_t)
                    + 0.25 * np.sin(6 * np.pi * f * sub_t)
                )
                track[note_start : note_start + sixteenth_len] += saw * env

        # Kick drum on every beat (thump + click)
        for b in range(16):
            k_start = b * beat_len
            k_len = int(sample_rate * 0.18)
            k_t = np.linspace(0, 0.18, k_len, False)
            k_freq = 140 * np.exp(-k_t * 28) + 45
            k_env = np.exp(-k_t * 14)
            kick = 0.45 * np.sin(2 * np.pi * k_freq * k_t) * k_env
            track[k_start : k_start + k_len] += kick

        # High hat on offbeats
        for b in range(16):
            hh_start = b * beat_len + eighth_len
            hh_len = int(sample_rate * 0.05)
            hh_t = np.linspace(0, 0.05, hh_len, False)
            hh_env = np.exp(-hh_t * 60)
            hh_noise = 0.12 * (np.random.rand(hh_len) * 2 - 1) * hh_env
            track[hh_start : hh_start + hh_len] += hh_noise

        # Lead arpeggio melody
        lead_notes = [440, 523, 659, 523, 349, 440, 523, 440, 523, 659, 784, 659, 392, 493, 587, 493]
        for idx, f in enumerate(lead_notes):
            m_start = idx * beat_len
            m_len = int(sample_rate * 0.45)
            m_t = np.linspace(0, 0.45, m_len, False)
            m_env = np.exp(-m_t * 5.0)
            lead = 0.15 * np.sin(2 * np.pi * f * m_t) * m_env
            track[m_start : m_start + m_len] += lead

        # Smooth loop boundary
        fade = int(sample_rate * 0.05)
        track[:fade] *= np.linspace(0, 1, fade)
        track[-fade:] *= np.linspace(1, 0, fade)

        return self._create_sound_from_array(track, sample_rate)

    def _create_sound_from_array(self, mono_array, sample_rate):
        """Converts a normalized 1D float numpy array to a Pygame 16-bit stereo Sound."""
        # Clip to [-1.0, 1.0]
        mono_array = np.clip(mono_array, -1.0, 1.0)
        # Convert to 16-bit integer PCM
        pcm16 = (mono_array * 32767).astype(np.int16)
        # Duplicate to stereo (N, 2)
        stereo = np.column_stack((pcm16, pcm16))
        return pygame.sndarray.make_sound(stereo)

    def play(self, sound_name):
        """Plays a one-shot sound effect if audio is enabled and not muted."""
        if not self.enabled or self.muted:
            return
        sound = self.sounds.get(sound_name)
        if sound:
            try:
                sound.set_volume(self.sfx_volume)
                sound.play()
            except Exception:
                pass

    def start_music(self):
        """Starts looping the synthesized background music."""
        if not self.enabled or self.muted:
            return
        bgm = self.sounds.get("bgm")
        if bgm and self.music_channel:
            try:
                if not self.music_channel.get_busy():
                    self.music_channel.set_volume(self.music_volume)
                    self.music_channel.play(bgm, loops=-1)
            except Exception:
                pass

    def stop_music(self):
        """Stops the background music."""
        if self.music_channel:
            try:
                self.music_channel.stop()
            except Exception:
                pass

    def start_engine_sound(self):
        """Starts the looping engine rumble."""
        if not self.enabled or self.muted:
            return
        eng = self.sounds.get("engine")
        if eng and self.engine_channel:
            try:
                if not self.engine_channel.get_busy():
                    self.engine_channel.set_volume(self.sfx_volume * 0.45)
                    self.engine_channel.play(eng, loops=-1)
            except Exception:
                pass

    def update_engine_pitch(self, speed_ratio):
        """Modulates engine rumble volume based on current speed (0.0 to 1.0)."""
        if not self.enabled or self.muted or not self.engine_channel:
            return
        try:
            # Dynamically adjust volume with speed for acceleration roar
            vol = min(1.0, max(0.2, self.sfx_volume * (0.35 + 0.55 * speed_ratio)))
            self.engine_channel.set_volume(vol)
        except Exception:
            pass

    def stop_engine_sound(self):
        """Stops the engine rumble."""
        if self.engine_channel:
            try:
                self.engine_channel.stop()
            except Exception:
                pass

    def play_skid(self):
        """Plays tire skid on sharp turns or braking."""
        if not self.enabled or self.muted:
            return
        skid = self.sounds.get("skid")
        if skid and self.skid_channel:
            try:
                if not self.skid_channel.get_busy():
                    self.skid_channel.set_volume(self.sfx_volume * 0.6)
                    self.skid_channel.play(skid)
            except Exception:
                pass

    def toggle_mute(self):
        """Toggles audio mute state."""
        self.muted = not self.muted
        if self.muted:
            self.stop_music()
            self.stop_engine_sound()
            if self.skid_channel:
                try:
                    self.skid_channel.stop()
                except Exception:
                    pass
        else:
            self.start_music()
        return self.muted

    def set_sfx_volume(self, volume):
        """Sets sound effects volume (0.0 to 1.0)."""
        self.sfx_volume = max(0.0, min(1.0, volume))

    def set_music_volume(self, volume):
        """Sets music volume (0.0 to 1.0)."""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.music_channel and not self.muted:
            try:
                self.music_channel.set_volume(self.music_volume)
            except Exception:
                pass
