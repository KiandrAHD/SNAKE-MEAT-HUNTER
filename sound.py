"""
MODUL AUDIO MANAGER
=================================
Menangani Background Music (BGM) chiptune 8-bit arcade dan Sound Effects (SFX)
yang disintesis **prosedural** menggunakan numpy + pygame.sndarray.
Tidak memerlukan file audio eksternal.
"""

import math

import numpy as np
import pygame

try:
    import pygame.sndarray
    _HAS_SNDARRAY = True
except ImportError:
    _HAS_SNDARRAY = False


# -----------------------------------------------------------------------------
# UTILITAS SINTESIS PROSEDURAL
# -----------------------------------------------------------------------------
def _make_tone(frequency, duration, sample_rate=44100, volume=0.5, waveform="square"):
    """
    Sintesis gelombang tunggal (square/sin/sawtooth) untuk durasi tertentu.
    Digunakan untuk membuat nada-nada SFX & melodi BGM.
    """
    n_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, n_samples, endpoint=False)

    if waveform == "sine" or waveform == "":
        wave = np.sin(2 * np.pi * frequency * t)
    elif waveform == "square":
        wave = np.sign(np.sin(2 * np.pi * frequency * t))
    elif waveform == "saw":
        wave = 2 * (t * frequency - np.floor(0.5 + t * frequency))
    else:
        wave = np.sin(2 * np.pi * frequency * t)

    # Envelope Attack-Decay sederhana agar tidak "tajam" di awal/akhir
    attack = int(0.005 * sample_rate)
    decay = int(0.005 * sample_rate)
    env = np.ones(n_samples)
    if attack > 0:
        env[:attack] = np.linspace(0, 1, attack)
    if decay > 0:
        env[-decay:] = np.linspace(1, 0, decay)

    samples = (wave * env * volume).astype(np.float32)
    return samples


class AudioManager:
    """Manajer audio: BGM chiptune loop + SFX (makan, power-up, racun, game over)."""

    def __init__(self):
        self.enabled = True
        self.muted = False
        self.bgm_channel = None
        self.sfx_channels = []
        self.sample_rate = 44100

        # Coba inisialisasi mixer
        try:
            pygame.mixer.init(frequency=self.sample_rate, size=-16, channels=2, buffer=512)
        except pygame.error:
            pygame.mixer.init()

        pygame.mixer.set_num_channels(8)

        self._build_sfx()

        if _HAS_SNDARRAY:
            self._build_bgm()
        else:
            self.bgm_channel = None

    # ------------------------------------------------------------------
    def _make_sfx_sound(self, freq_start, freq_end, duration, volume=0.5):
        """Buat efek suara glissando (freq naik/turun) sebagai Sound pygame."""
        n = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n, endpoint=False)

        # Frekuensi linear dari start ke end
        freq = np.linspace(freq_start, freq_end, n)
        phase = 2 * np.pi * np.cumsum(freq) / self.sample_rate
        wave = np.sign(np.sin(phase))

        # Envelope
        env = np.ones(n)
        attack = int(0.01 * self.sample_rate)
        decay = int(0.05 * self.sample_rate)
        if attack > 0: env[:attack] = np.linspace(0, 1, attack)
        if decay > 0: env[-decay:] = np.linspace(1, 0, decay)

        # Buat stereo 2 channel
        stereo = np.zeros((n, 2), dtype=np.float32)
        stereo[:, 0] = wave * env * volume
        stereo[:, 1] = wave * env * volume

        # Konversi ke format uint16
        pcm16 = (stereo * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(pcm16)

    # ------------------------------------------------------------------
    def _build_sfx(self):
        """Bangun semua efek suara (chew, golden, poison, power-up, game over)."""
        self.sfx = {}
        self.sfx['eat'] = self._make_sfx_sound(400, 900, 0.15, volume=0.3)
        self.sfx['golden'] = self._make_sfx_sound(600, 1500, 0.4, volume=0.4)
        self.sfx['poison'] = self._make_sfx_sound(500, 150, 0.4, volume=0.3)
        self.sfx['powerup'] = self._make_sfx_sound(300, 1200, 0.5, volume=0.4)
        self.sfx['shield'] = self._make_sfx_sound(200, 800, 0.6, volume=0.3)
        self.sfx['gameover'] = self._make_sfx_sound(600, 60, 1.0, volume=0.5)
        self.sfx['levelup'] = self._make_sfx_sound(400, 1000, 0.6, volume=0.4)

    # ------------------------------------------------------------------
    def _build_bgm(self):
        """Bangun BGM chiptune 8-bit single-track loop (durasi ~4 detik)."""
        sample_rate = self.sample_rate

        # Melodi sederhana (frekuensi nada) — 8-bit arcade vibe
        melody = [
            392, 330, 392, 523, 392, 330, 392, 587,
            392, 330, 392, 659, 440, 392, 330, 294,
        ]
        note_dur = 0.25
        total_dur = len(melody) * note_dur
        n_total = int(sample_rate * total_dur)

        bgm = np.zeros(n_total, dtype=np.float32)
        for i, freq in enumerate(melody):
            start = int(i * note_dur * sample_rate)
            wave = _make_tone(freq, note_dur, sample_rate, volume=0.12, waveform="square")
            end = min(start + len(wave), n_total)
            bgm[start:end] += wave[:end - start]

        # Tambahan bass sederhana (turun oktaf tiap dua nada)
        for i, freq in enumerate(melody):
            if i % 2 == 1:
                start = int(i * note_dur * sample_rate)
                bass_wave = _make_tone(freq / 2, note_dur, sample_rate, volume=0.08, waveform="saw")
                end = min(start + len(bass_wave), n_total)
                bgm[start:end] += bass_wave[:end - start]

        # Stereo
        stereo = np.zeros((n_total, 2), dtype=np.float32)
        stereo[:, 0] = bgm
        stereo[:, 1] = bgm

        # Normalisasi
        max_abs = np.max(np.abs(stereo))
        if max_abs > 0:
            stereo = stereo / max_abs * 0.5

        pcm16 = (stereo * 32767).astype(np.int16)
        self.bgm_sound = pygame.sndarray.make_sound(pcm16)

    # ------------------------------------------------------------------
    # PUBLIC API
    # ------------------------------------------------------------------
    def set_muted(self, muted):
        self.muted = muted
        if muted:
            pygame.mixer.music.stop()
            pygame.mixer.stop()
        else:
            self._start_bgm()

    def toggle_mute(self):
        """Toggle mute/unmute. Return True jika sekarang mute."""
        self.set_muted(not self.muted)
        return self.muted

    def _start_bgm(self):
        if not self.enabled or self.muted:
            return
        if self.bgm_channel is None:
            self.bgm_channel = pygame.mixer.Channel(0)
        if hasattr(self, 'bgm_sound'):
            self.bgm_channel.play(self.bgm_sound, loops=-1)

    def start_bgm(self):
        if self.enabled:
            self._start_bgm()

    def stop(self):
        pygame.mixer.stop()
        if self.bgm_channel:
            self.bgm_channel.stop()

    # ------------------------------------------------------------------
    def play_sfx(self, name):
        """Putar efek suara by nama ('eat', 'golden', 'poison', 'powerup', 'shield',
        'levelup', 'gameover'). Mengabaikan jika muted/disabled."""
        if not self.enabled or self.muted:
            return
        sound = self.sfx.get(name)
        if sound:
            # Cari channel kosong
            for ch in range(1, 8):
                channel = pygame.mixer.Channel(ch)
                if not channel.get_busy():
                    channel.play(sound)
                    return
            # Jika semua sibuk, mainkan di channel 1 (override)
            pygame.mixer.Channel(1).play(sound)

    # ------------------------------------------------------------------
    def shutdown(self):
        """Bersihkan audio saat game ditutup."""
        pygame.mixer.quit()