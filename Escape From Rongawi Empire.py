import array
import json
import math
import os
import random
import re
import struct
import subprocess
import sys
import threading
from collections import deque

import pygame


SCREEN_W, SCREEN_H = 1280, 820
HUD_H = 68
FPS = 60

MAX_LEVEL = 30
PLAYER_STEP_MS = 120
LOOP_CHANCE = 0.32
CHASER_WAKE_MS = 5000
RESPAWN_FREEZE_MS = 1200
INVINCIBLE_DURATION_MS = 1500


BULLET_START_LEVEL = 15
HINT_START_LEVEL = 16
MAX_BULLETS = 4
BULLET_STUN_MS = 10000
BULLET_SPEED_CELLS_PER_SEC = 18.0
BOSS_MAX_HP = 10
FINAL_TIME_LIMIT_MS = 5 * 60 * 1000

SIDES = ["atas", "bawah", "kiri", "kanan"]
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


PLAYER_IMG_FILE = "pemain.jpeg"
CHASER_IMG_FILES = ["pengejar1.jpeg", "pengejar2.jpeg", "pengejar3.jpg"]
CHASER_FALLBACK_FILE = "pengejar.jpg"
BOSS_IMG_FILE = "bos.jpeg"
BULLET_IMG_FILES = ["images.jpg", "peluru.png", "peluru.jpg", "bullet.png", "bullet.jpg"]
EMPTY_AMMO_AUDIO_FILES = [
    "i_need_more_bullets.wav",
    "i_need_more_bullets.ogg",
    "sfxbullets.mp3",
    "need_more_bullets.wav",
    "need_more_bullets.ogg",
    "need_more_bullets.mp3",
]

BOSS_DIALOGUE_AUDIO_FILES = [
    "BossDialogue.mp3",
    "BossDialogue.ogg",
    "BossDialogue.wav",
    "bossdialogue.mp3",
    "bossdialogue.ogg",
    "bossdialogue.wav",
]

LAST_DIALOGUE_AUDIO_FILES = [
    "LastDialogue.mp3",
    "LastDialogue.ogg",
    "LastDialogue.wav",
    "lastdialogue.mp3",
    "lastdialogue.ogg",
    "lastdialogue.wav",
]

BGM_FILES = {
    "lvl_1_15": ["Lvl_1-15.mp3", "Lvl_1-15.ogg", "Lvl_1-15.wav"],
    "final_win": ["FinalWin.mp3", "FinalWin.ogg", "FinalWin.wav"],
    "interface": ["Interface.mp3", "Interface.ogg", "Interface.wav"],
    "boss_battle": ["BossBattle.mp3", "BossBattle.ogg", "BossBattle.wav"],
    "lvl_29": ["Lvl_29.mp3", "Lvl_29.ogg", "Lvl_29.wav"],
    "lvl_16_28": ["Lvl_16-28.mp3", "Lvl_16-28.ogg", "Lvl_16-28.wav"],
}
LEADERBOARD_FILE = "leaderboard_rongawi.json"

PAL_VOID = (7, 6, 7)
PAL_ABYSS = (21, 16, 23)
PAL_STONE_DARK = (38, 26, 43)
PAL_STONE_MID = (60, 42, 69)
PAL_STONE_LIGHT = (92, 68, 104)
PAL_PARCHMENT = (205, 191, 214)

BG = PAL_VOID
WALL_FILL = PAL_STONE_DARK
WALL_EDGE = PAL_PARCHMENT
FLOOR = PAL_ABYSS
DOT = PAL_STONE_MID
WHITE = PAL_PARCHMENT
GOLD = (232, 186, 98)
RED = (214, 68, 86)
DARK_RED = (96, 26, 38)
GREEN = (108, 212, 148)
CYAN = (118, 206, 232)
ORANGE = (228, 146, 78)
PURPLE = (168, 118, 214)
TEXT_MUTED = (154, 138, 168)

DIFFICULTIES = {
    "normal": {
        "label": "NORMAL",
        "desc": "Pejuang lebih lincah, +1 nyawa, soal lebih sedikit, musuh lebih lambat & bos lebih tangguh.",
        "life_delta": 1,
        "blocker_mult": 0.70,
        "chaser_delta": -1,
        "chaser_interval_mult": 1.47,  # Sebelumnya 1.25 -> kecepatan pengejar dikurangi ~15%
        "player_step_mult": 0.88,
        "boss_hp": 7,
        "boss_interval_mult": 1.06,    # Sebelumnya 1.25 -> kecepatan boss ditambah ~15%
    },
    "hard": {
        "label": "SUSAH",
        "desc": "Standar Kekaisaran Rongawi. Keseimbangan taktik, kecepatan, dan ujian kalkulus.",
        "life_delta": 0,
        "blocker_mult": 1.00,
        "chaser_delta": 0,
        "chaser_interval_mult": 1.18,  # Sebelumnya 1.00 -> kecepatan pengejar dikurangi ~15%
        "player_step_mult": 1.00,
        "boss_hp": 10,
        "boss_interval_mult": 0.85,    # Sebelumnya 1.00 -> kecepatan boss ditambah ~15%
    },
    "very_hard": {
        "label": "SANGAT SUSAH",
        "desc": "Mimpi buruk bawah tanah! -1 nyawa, jebakan padat, pengejar & bos lebih buas.",
        "life_delta": -1,
        "blocker_mult": 1.35,
        "chaser_delta": 1,
        "chaser_interval_mult": 0.94,  # Sebelumnya 0.80 -> kecepatan pengejar dikurangi ~15%
        "player_step_mult": 1.12,
        "boss_hp": 14,
        "boss_interval_mult": 0.66,    # Sebelumnya 0.78 -> kecepatan boss ditambah ~15%
    },
}

LORE_PAGES = [
    {
        "bab": "BAB I — PENJARA BAWAH TANAH",
        "judul": "TAHUN 1842 — TIRANI KEKAISARAN RONGAWI",
        "lokasi": "SEL BAWAH TANAH BENTENG RONGAWI (SEKTOR 0)",
        "paragraf": [
            "Kekaisaran Rongawi menaklukkan daratan timur dengan tangan besi dan memadamkan seluruh pemberontakan rakyat.",
            "Benteng Labirin Bawah Tanah dibangun jauh di perut bumi untuk mengurung para komandan pembebasan yang menolak tunduk.",
            "Malam ini, saat pergantian jaga di lorong terdalam, jeruji besi selmu berhasil dibobol. Pelarian menuju kebebasan dimulai!",
        ],
    },
    {
        "bab": "BAB II — GERBANG SEGEL KALKULUS",
        "judul": "MISI MENEMBUS 30 TINGKAT LABIRIN",
        "lokasi": "LORONG BATU SANDI & TAKHTA PANGLIMA (STAGE 1 - 30)",
        "paragraf": [
            "Untuk mencapai dunia luar, kamu harus menembus 30 tingkat labirin bawah tanah yang dijaga ketat Pasukan Elite Rongawi.",
            "Setiap lorong disegel oleh Batu Sandi Kuno dan gerbang pelarian selalu dijaga rapat tepat di depan pintu keluarnya.",
            "Di ruang terdalam (Stage 30), Panglima Tertinggi Rongawi menanti. Tumbangkan dia dengan peluru suci dan ilmu kalkulusmu!",
        ],
    },
]

DEFAULT_KEYBINDS = {
    "up": pygame.K_w,
    "down": pygame.K_s,
    "left": pygame.K_a,
    "right": pygame.K_d,
    "shoot": pygame.K_SPACE,
    "hint": pygame.K_h,
    "pause": pygame.K_ESCAPE,
}

KEYBIND_LABELS = [
    ("up", "Gerak Atas"),
    ("down", "Gerak Bawah"),
    ("left", "Gerak Kiri"),
    ("right", "Gerak Kanan"),
    ("shoot", "Tembak Peluru"),
    ("hint", "Gunakan Hint (Lv 16+)"),
    ("pause", "Menu Pause"),
]


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sfx_volume = 0.75
        self.bgm_volume = 0.45
        self.sounds = {}
        self.bgm_paths = {}
        self.current_bgm_key = None
        self.current_bgm_loops = -1
        self.using_fallback_bgm = False
        self.fallback_bgm_sound = None
        self.fallback_bgm_channel = None
        self.final_win_sound = None
        self.final_win_channel = None
        self.empty_ammo_sound = None
        self.empty_ammo_channel = None
        self.boss_dialogue_sound = None
        self.boss_dialogue_channel = None
        self.last_dialogue_sound = None
        self.last_dialogue_channel = None
        self._tts_speaking = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
            self._build_assets()
        except pygame.error:
            self.enabled = False

    def _make_wave(self, notes, wave_type="square", base_gain=0.25):
        mixer_init = pygame.mixer.get_init()
        sr = mixer_init[0] if mixer_init else 44100
        channels = mixer_init[2] if mixer_init else 1
        buf = array.array("h")
        for freq, dur in notes:
            n_samples = max(1, int(sr * dur))
            for i in range(n_samples):
                t = i / sr
                env = min(1.0, i / max(1, int(sr * 0.01))) * max(0.0, 1.0 - (i / n_samples) * 0.75)
                if freq <= 0:
                    val = 0.0
                else:
                    phase = 2.0 * math.pi * freq * t
                    if wave_type == "square":
                        val = 1.0 if math.sin(phase) >= 0 else -1.0
                    elif wave_type == "triangle":
                        val = (2.0 / math.pi) * math.asin(math.sin(phase))
                    else:
                        val = math.sin(phase)
                sample = int(max(-32767, min(32767, val * env * base_gain * 32767)))
                if channels == 2:
                    buf.append(sample)
                    buf.append(sample)
                else:
                    buf.append(sample)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _find_audio_file(self, candidates):
        folder = resource_dir()
        for fname in candidates:
            fpath = os.path.join(folder, fname)
            if os.path.exists(fpath):
                return fpath
        return None

    def _load_sound_from_candidates(self, candidates):
        fpath = self._find_audio_file(candidates)
        if fpath:
            try:
                return pygame.mixer.Sound(fpath)
            except pygame.error:
                pass
        return None

    def _build_assets(self):
        self.sounds["ui_move"] = self._make_wave([(420, 0.04)], "square", 0.16)
        self.sounds["ui_select"] = self._make_wave([(520, 0.05), (780, 0.08)], "square", 0.22)
        self.sounds["shoot"] = self._make_wave([(880, 0.03), (440, 0.05), (210, 0.06)], "square", 0.26)
        self.sounds["pickup"] = self._make_wave([(587, 0.05), (880, 0.09)], "triangle", 0.24)
        self.sounds["correct"] = self._make_wave([(523, 0.06), (659, 0.06), (784, 0.10)], "triangle", 0.26)
        self.sounds["wrong"] = self._make_wave([(220, 0.09), (165, 0.14)], "square", 0.26)
        self.sounds["hit"] = self._make_wave([(310, 0.04), (620, 0.08)], "square", 0.28)
        self.sounds["explode"] = self._make_wave(
            [(180, 0.04), (130, 0.05), (95, 0.07), (65, 0.11)], "square", 0.34
        )
        self.sounds["hint"] = self._make_wave([(660, 0.06), (990, 0.08), (1320, 0.10)], "triangle", 0.24)
        self.sounds["clear"] = self._make_wave([(440, 0.07), (554, 0.07), (659, 0.07), (880, 0.16)], "triangle", 0.28)
        self.sounds["blip"] = self._make_wave([(195, 0.025)], "square", 0.12)

        self.empty_ammo_sound = self._load_sound_from_candidates(EMPTY_AMMO_AUDIO_FILES)
        self.boss_dialogue_sound = self._load_sound_from_candidates(BOSS_DIALOGUE_AUDIO_FILES)
        self.last_dialogue_sound = self._load_sound_from_candidates(LAST_DIALOGUE_AUDIO_FILES)

        if self.boss_dialogue_sound is None:
            # Fallback bass voice synth jika file BossDialogue belum ada di folder
            self.boss_dialogue_sound = self._make_wave(
                [(110, 0.18), (98, 0.22), (82, 0.25), (92, 0.20), (73, 0.30)],
                "square",
                0.18,
            )

        for key, candidates in BGM_FILES.items():
            fpath = self._find_audio_file(candidates)
            if fpath:
                self.bgm_paths[key] = fpath

        if "final_win" in self.bgm_paths:
            try:
                self.final_win_sound = pygame.mixer.Sound(self.bgm_paths["final_win"])
            except pygame.error:
                self.final_win_sound = None

        dungeon_seq = [
            (110.0, 0.36), (130.8, 0.36), (146.8, 0.36), (130.8, 0.36),
            (110.0, 0.36), (98.0, 0.36), (110.0, 0.72),
            (130.8, 0.36), (146.8, 0.36), (164.8, 0.36), (146.8, 0.36),
            (130.8, 0.36), (110.0, 0.36), (98.0, 0.72),
        ]
        self.fallback_bgm_sound = self._make_wave(dungeon_seq, "triangle", 0.16)
        self.apply_volumes()
        self.play_bgm("interface", loops=-1)

    def _stop_fallback_bgm(self):
        if self.fallback_bgm_channel is not None:
            try:
                self.fallback_bgm_channel.stop()
            except pygame.error:
                pass
            self.fallback_bgm_channel = None
        self.using_fallback_bgm = False

    def _start_fallback_bgm(self):
        if self.fallback_bgm_sound is None:
            return
        if not self.using_fallback_bgm or self.fallback_bgm_channel is None or not self.fallback_bgm_channel.get_busy():
            self.fallback_bgm_sound.set_volume(self.bgm_volume)
            self.fallback_bgm_channel = self.fallback_bgm_sound.play(loops=-1)
            if self.fallback_bgm_channel is not None:
                self.fallback_bgm_channel.set_volume(self.bgm_volume)
            self.using_fallback_bgm = True

    def stop_bgm(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass
        self._stop_fallback_bgm()
        self.current_bgm_key = None

    def stop_final_win(self):
        if self.final_win_channel is not None:
            try:
                self.final_win_channel.stop()
            except pygame.error:
                pass
            self.final_win_channel = None

    def start_boss_dialogue_audio(self):
        if not self.enabled:
            return
        self.stop_bgm()
        self.stop_boss_dialogue_audio()
        if self.boss_dialogue_sound is not None and max(self.sfx_volume, self.bgm_volume) > 0.001:
            vol = max(self.sfx_volume, self.bgm_volume)
            self.boss_dialogue_sound.set_volume(vol)
            self.boss_dialogue_channel = self.boss_dialogue_sound.play(loops=-1)

    def stop_boss_dialogue_audio(self):
        if self.boss_dialogue_channel is not None:
            try:
                self.boss_dialogue_channel.stop()
            except pygame.error:
                pass
            self.boss_dialogue_channel = None

    def play_last_dialogue_audio(self):
        if not self.enabled:
            return
        self.stop_boss_dialogue_audio()
        if self.last_dialogue_channel is not None:
            try:
                self.last_dialogue_channel.stop()
            except pygame.error:
                pass
            self.last_dialogue_channel = None
        if self.last_dialogue_sound is not None and self.sfx_volume > 0.001:
            self.last_dialogue_sound.set_volume(min(1.0, self.sfx_volume * 1.15))
            self.last_dialogue_channel = self.last_dialogue_sound.play(loops=0)
        else:
            self._speak_tts_once("Enyahlah! Hae! Antek-antek asing!")

    def stop_all_dialogue_audio(self):
        self.stop_boss_dialogue_audio()
        if self.last_dialogue_channel is not None:
            try:
                self.last_dialogue_channel.stop()
            except pygame.error:
                pass
            self.last_dialogue_channel = None

    def play_bgm(self, key, loops=-1, restart=False):
        if not self.enabled:
            return
        if self.current_bgm_key == key and not restart:
            if key in self.bgm_paths:
                try:
                    if pygame.mixer.music.get_busy():
                        pygame.mixer.music.set_volume(self.bgm_volume)
                        return
                except pygame.error:
                    pass
            elif self.using_fallback_bgm:
                return

        self.current_bgm_key = key
        self.current_bgm_loops = loops
        fpath = self.bgm_paths.get(key)
        if fpath:
            self._stop_fallback_bgm()
            try:
                pygame.mixer.music.load(fpath)
                pygame.mixer.music.set_volume(self.bgm_volume)
                pygame.mixer.music.play(loops=loops)
                return
            except pygame.error:
                pass

        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass
        self._start_fallback_bgm()

    def play_final_win_sfx(self):
        if not self.enabled:
            return
        self.stop_bgm()
        self.stop_final_win()
        if self.final_win_sound is not None and self.sfx_volume > 0.001:
            self.final_win_sound.set_volume(self.sfx_volume)
            self.final_win_channel = self.final_win_sound.play()
        elif "final_win" in self.bgm_paths and self.bgm_volume > 0.001:
            try:
                pygame.mixer.music.load(self.bgm_paths["final_win"])
                pygame.mixer.music.set_volume(max(self.sfx_volume, self.bgm_volume))
                pygame.mixer.music.play(loops=0)
                self.current_bgm_key = "final_win"
            except pygame.error:
                self.play("clear")
        else:
            self.play("clear")

    def sync_audio_state(self, state, level, boss_intro_active=False):
        if not self.enabled:
            return

        if boss_intro_active:
            return

        if state in ("boss_victory_anim", "victory"):
            return

        self.stop_final_win()

        lobby_states = (
            "main_menu",
            "settings",
            "name_entry",
            "difficulty",
            "lore",
            "tutorial",
            "leaderboard",
        )
        if state in lobby_states:
            self.stop_all_dialogue_audio()
            self.play_bgm("interface", loops=-1)
            return

        if 1 <= level <= 15:
            self.play_bgm("lvl_1_15", loops=-1)
        elif 16 <= level <= 28:
            self.play_bgm("lvl_16_28", loops=-1)
        elif level == 29:
            self.play_bgm("lvl_29", loops=-1)
        elif level >= MAX_LEVEL:
            self.play_bgm("boss_battle", loops=-1)

    def apply_volumes(self):
        if not self.enabled:
            return
        for snd in self.sounds.values():
            snd.set_volume(self.sfx_volume)
        if self.empty_ammo_sound is not None:
            self.empty_ammo_sound.set_volume(min(1.0, self.sfx_volume * 1.15))
        if self.boss_dialogue_sound is not None:
            self.boss_dialogue_sound.set_volume(max(self.sfx_volume, self.bgm_volume))
        if self.boss_dialogue_channel is not None:
            self.boss_dialogue_channel.set_volume(max(self.sfx_volume, self.bgm_volume))
        if self.last_dialogue_sound is not None:
            self.last_dialogue_sound.set_volume(min(1.0, self.sfx_volume * 1.15))
        if self.last_dialogue_channel is not None:
            self.last_dialogue_channel.set_volume(min(1.0, self.sfx_volume * 1.15))
        if self.final_win_sound is not None:
            self.final_win_sound.set_volume(self.sfx_volume)
        if self.final_win_channel is not None:
            self.final_win_channel.set_volume(self.sfx_volume)
        try:
            pygame.mixer.music.set_volume(self.bgm_volume)
        except pygame.error:
            pass
        if self.fallback_bgm_sound is not None:
            self.fallback_bgm_sound.set_volume(self.bgm_volume)
        if self.fallback_bgm_channel is not None:
            self.fallback_bgm_channel.set_volume(self.bgm_volume)

    def play(self, name):
        if not self.enabled or self.sfx_volume <= 0.001:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.set_volume(self.sfx_volume)
            snd.play()

    def _speak_tts_once(self, phrase):
        if self._tts_speaking:
            return
        self._tts_speaking = True

        def worker():
            try:
                try:
                    import pyttsx3  # type: ignore
                    engine = pyttsx3.init()
                    engine.setProperty("rate", 165)
                    engine.setProperty("volume", max(0.2, min(1.0, self.sfx_volume)))
                    engine.say(phrase)
                    engine.runAndWait()
                    return
                except Exception:
                    pass

                if sys.platform.startswith("win"):
                    vol = int(max(10, min(100, self.sfx_volume * 100)))
                    ps_cmd = (
                        "Add-Type -AssemblyName System.Speech; "
                        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                        f"$s.Volume = {vol}; $s.Rate = 1; "
                        f"$s.Speak('{phrase}');"
                    )
                    subprocess.run(
                        ["powershell", "-NoProfile", "-Command", ps_cmd],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=6,
                    )
                elif sys.platform == "darwin":
                    subprocess.run(
                        ["say", phrase],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=6,
                    )
                else:
                    subprocess.run(
                        ["espeak", phrase],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=6,
                    )
            except Exception:
                pass
            finally:
                self._tts_speaking = False

        threading.Thread(target=worker, daemon=True).start()

    def play_need_more_bullets(self):
        if self.sfx_volume <= 0.001:
            return
        if self.enabled and self.empty_ammo_sound is not None:
            if self.empty_ammo_channel is not None and self.empty_ammo_channel.get_busy():
                return
            self.empty_ammo_sound.set_volume(min(1.0, self.sfx_volume * 1.15))
            self.empty_ammo_channel = self.empty_ammo_sound.play()
        else:
            self._speak_tts_once("I need more bullets")


def is_boss_math_level(level):
    # Level 29 secara teknis adalah stage normal (ada peluru, batu suci, bukan stage ujian/bonus)
    if level == 29:
        return False
    return 9 <= level < MAX_LEVEL and level % 3 == 0


def lives_for(level, diff_key="hard"):
    delta = DIFFICULTIES.get(diff_key, DIFFICULTIES["hard"])["life_delta"]
    if level == MAX_LEVEL:
        return max(3, 7 + delta)
    return max(2, 4 - (level - 1) // 4 + delta)


def gates_for(level):
    if level == MAX_LEVEL:
        return 0
    return max(2, 4 - (level - 1) // 3)


def chase_interval_for(level, diff_key="hard"):
    mult = DIFFICULTIES.get(diff_key, DIFFICULTIES["hard"])["chaser_interval_mult"]
    if level == MAX_LEVEL:
        boss_mult = DIFFICULTIES.get(diff_key, DIFFICULTIES["hard"])["boss_interval_mult"]
        return max(150, int(400 * boss_mult))
    base = max(350, 500 - 15 * (level - 1))
    return max(210, int(base * mult))


def chasers_for(level, diff_key="hard"):
    # Khusus Level 29: hilangkan pasukan Rongawi, namun tetap stage normal
    if level == 29 or level == MAX_LEVEL or is_boss_math_level(level):
        return 0
    base = 1 + (1 if level >= 3 else 0) + (1 if level >= 6 else 0) + (1 if level >= 10 else 0) + (1 if level >= 18 else 0)
    delta = DIFFICULTIES.get(diff_key, DIFFICULTIES["hard"])["chaser_delta"]
    return max(1, base + delta)


def blockers_for(level, diff_key="hard"):
    if level == MAX_LEVEL:
        return 0
    mult = DIFFICULTIES.get(diff_key, DIFFICULTIES["hard"])["blocker_mult"]
    base = min(18, 4 + level)
    return max(2, min(24, int(round(base * mult))))


def maze_size_for(level):
    if level == MAX_LEVEL:
        return 45, 31
    w = min(35, 17 + 2 * ((level - 1) // 2))
    h = min(25, 13 + 2 * ((level - 1) // 3))
    if w % 2 == 0:
        w -= 1
    if h % 2 == 0:
        h -= 1
    return w, h


def circle(surf, color, pos, r, width=0):
    pygame.draw.circle(surf, color, (round(pos[0]), round(pos[1])), max(1, round(r)), width)


def resource_dir():
    """Folder tempat aset gambar & audio dibungkus oleh PyInstaller."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def base_dir():
    """Folder tempat menyimpan data permanen (seperti leaderboard_rongawi.json)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def load_avatar(filename):
    path = os.path.join(resource_dir(), filename)
    if os.path.exists(path):
        try:
            return pygame.image.load(path).convert_alpha()
        except pygame.error:
            return None
    return None


def build_fallback_pixel_bullet():
    pattern = [
        "......KK......",
        ".....KYYK.....",
        "....KYYYYK....",
        "....KYWWYK....",
        "...KYYWWYYK...",
        "...KYYWWYYK...",
        "..KKYYWWYYKK..",
        "..KOYYWWYYOK..",
        "..KOYYWWYYOK..",
        "..KOYYWWYYOK..",
        "..KKYYWWYYKK..",
        "..K.KYYYYK.K..",
        "..K.KYYYYK.K..",
        ".KK.KKYYKK.KK.",
        "KOOOKYYYYKOOOK",
        "KOOYYYYYYYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYWWWWYYOOK",
        "KOOYYYYYYYYOOK",
        ".KKKKKKKKKKKK.",
        "..............",
    ]
    palette = {
        ".": (0, 0, 0, 0),
        "K": (16, 12, 10, 255),
        "O": (206, 118, 28, 255),
        "Y": (244, 182, 46, 255),
        "W": (255, 244, 158, 255),
    }
    w, h = len(pattern[0]), len(pattern)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            surf.set_at((x, y), palette[ch])
    return surf


def load_bullet_sprite():
    folder = resource_dir()
    raw = None
    for fname in BULLET_IMG_FILES:
        path = os.path.join(folder, fname)
        if os.path.exists(path):
            try:
                raw = pygame.image.load(path).convert_alpha()
                break
            except pygame.error:
                raw = None

    if raw is None:
        return build_fallback_pixel_bullet()

    iw, ih = raw.get_size()
    crop_h = max(16, int(ih * 0.85))
    cropped = raw.subsurface(pygame.Rect(0, 0, iw, crop_h)).copy()
    cw, ch = cropped.get_size()

    corners = [
        cropped.get_at((0, 0)),
        cropped.get_at((cw - 1, 0)),
        cropped.get_at((0, ch - 1)),
        cropped.get_at((cw - 1, ch - 1)),
    ]
    bg_r = sum(c.r for c in corners) // 4
    bg_g = sum(c.g for c in corners) // 4
    bg_b = sum(c.b for c in corners) // 4

    visited = bytearray(cw * ch)
    q = deque()

    def is_bg_pixel(px, py):
        c = cropped.get_at((px, py))
        if c.a < 20:
            return True
        dist = abs(int(c.r) - bg_r) + abs(int(c.g) - bg_g) + abs(int(c.b) - bg_b)
        is_neutral_light = (
            abs(int(c.r) - int(c.g)) < 18
            and abs(int(c.g) - int(c.b)) < 18
            and c.r > 155
        )
        return dist < 72 or is_neutral_light

    for x in range(cw):
        for y in (0, ch - 1):
            idx = y * cw + x
            if not visited[idx] and is_bg_pixel(x, y):
                visited[idx] = 1
                q.append((x, y))
    for y in range(ch):
        for x in (0, cw - 1):
            idx = y * cw + x
            if not visited[idx] and is_bg_pixel(x, y):
                visited[idx] = 1
                q.append((x, y))

    min_x, min_y, max_x, max_y = cw, ch, -1, -1
    while q:
        x, y = q.popleft()
        cropped.set_at((x, y), (0, 0, 0, 0))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < cw and 0 <= ny < ch:
                nidx = ny * cw + nx
                if not visited[nidx] and is_bg_pixel(nx, ny):
                    visited[nidx] = 1
                    q.append((nx, ny))

    for y in range(ch):
        for x in range(cw):
            if cropped.get_at((x, y)).a > 30:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y

    if max_x >= min_x and max_y >= min_y:
        pad = 2
        bx0 = max(0, min_x - pad)
        by0 = max(0, min_y - pad)
        bx1 = min(cw, max_x + 1 + pad)
        by1 = min(ch, max_y + 1 + pad)
        return cropped.subsurface(pygame.Rect(bx0, by0, bx1 - bx0, by1 - by0)).copy()

    return build_fallback_pixel_bullet()


def make_circle_sprite(img, diameter, border_color):
    d = max(10, round(diameter))
    surf = pygame.Surface((d, d), pygame.SRCALPHA)

    iw, ih = img.get_size()
    side = min(iw, ih)
    crop_rect = pygame.Rect((iw - side) // 2, (ih - side) // 2, side, side)
    cropped = img.subsurface(crop_rect)
    scaled = pygame.transform.smoothscale(cropped, (d, d))

    mask = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255, 255, 255, 255), (d // 2, d // 2), d // 2)

    surf.blit(scaled, (0, 0))
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    pygame.draw.circle(surf, border_color, (d // 2, d // 2), d // 2, max(2, d // 15))
    return surf


def load_leaderboard():
    path = os.path.join(base_dir(), LEADERBOARD_FILE)
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    except (OSError, json.JSONDecodeError):
        pass
    return []


def save_leaderboard(entries):
    path = os.path.join(base_dir(), LEADERBOARD_FILE)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def sort_leaderboard(entries):
    def sort_key(item):
        completed = bool(item.get("completed", False))
        stage = int(item.get("stage_reached", 1))
        time_ms = int(item.get("time_ms", 999999999))
        score = int(item.get("score", 0))
        if completed:
            return (0, time_ms, -score)
        return (1, -stage, time_ms, -score)

    return sorted(entries, key=sort_key)


def record_leaderboard_entry(name, completed, stage_reached, time_ms, score, difficulty="SUSAH"):
    entries = load_leaderboard()
    entries.append({
        "name": name,
        "completed": completed,
        "stage_reached": stage_reached,
        "time_ms": int(time_ms),
        "score": int(score),
        "difficulty": difficulty,
    })
    entries = sort_leaderboard(entries)[:50]
    save_leaderboard(entries)
    return entries


def format_duration_ms(ms):
    total_sec = max(0, int(ms // 1000))
    mins, secs = divmod(total_sec, 60)
    hrs, mins = divmod(mins, 60)
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def build_mcq(question_text, correct_val, distractors, hint_text=""):
    correct_str = str(correct_val)
    clean_dist = []
    for d in distractors:
        ds = str(d)
        if ds != correct_str and ds not in clean_dist:
            clean_dist.append(ds)

    while len(clean_dist) < 3:
        if isinstance(correct_val, int):
            cand = str(correct_val + random.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        else:
            cand = f"{random.randint(2, 9)}x + {random.randint(1, 9)}"
        if cand != correct_str and cand not in clean_dist:
            clean_dist.append(cand)

    options = [correct_str] + clean_dist[:3]
    random.shuffle(options)
    correct_idx = options.index(correct_str)
    return {
        "text": question_text,
        "options": options,
        "answer_idx": correct_idx,
        "answer_str": correct_str,
        "hint": hint_text if hint_text else f"Periksa langkah operasi secara bertahap hingga mendekati {correct_str[:2]}...",
    }


def make_calculus_question():
    ri = random.randint
    q_type = random.choice(["limit_sub", "limit_factor", "limit_inf", "deriv_val", "deriv_poly"])

    if q_type == "limit_sub":
        c = ri(1, 4)
        a = ri(1, 4)
        b = ri(-5, 6)
        d = ri(-5, 8)
        ans = a * (c ** 2) + b * c + d
        b_str = f"+ {b}x" if b >= 0 else f"- {abs(b)}x"
        d_str = f"+ {d}" if d >= 0 else f"- {abs(d)}"
        q = f"lim (x→{c}) [{a}x² {b_str} {d_str}]"
        dists = [ans + a, ans - c, a * c + b + d, ans + ri(2, 6)]
        hint = f"Substitusikan x = {c} langsung: {a}({c})² + ({b})({c}) + ({d}) = {a * c * c} + {b * c} + {d}."
        return build_mcq(q, ans, dists, hint)

    elif q_type == "limit_factor":
        a = ri(2, 9)
        ans = 2 * a
        q = f"lim (x→{a}) [(x² - {a*a}) / (x - {a})]"
        dists = [a, a * a, 0, 2 * a + 2]
        hint = f"Faktorkan pembilang: (x² - {a*a}) = (x - {a})(x + {a}), coret (x - {a}), lalu hitung {a} + {a}."
        return build_mcq(q, ans, dists, hint)

    elif q_type == "limit_inf":
        k = ri(2, 6)
        d = ri(1, 4)
        a = k * d
        b, c, e, f = ri(1, 9), ri(1, 9), ri(1, 9), ri(1, 9)
        q = f"lim (x→∞) [({a}x² + {b}x + {c}) / ({d}x² + {e}x + {f})]"
        dists = [0, a, d, k + 1]
        hint = f"Pangkat tertinggi sama (x²), bagi koefisien pangkat tertinggi: {a} ÷ {d}."
        return build_mcq(q, k, dists, hint)

    elif q_type == "deriv_val":
        a = ri(1, 3)
        b = ri(1, 5)
        c = ri(-6, 6)
        d = ri(1, 9)
        x0 = ri(1, 3)
        ans = 3 * a * (x0 ** 2) + 2 * b * x0 + c
        c_str = f"+ {c}x" if c >= 0 else f"- {abs(c)}x"
        q = f"f(x) = {a}x³ + {b}x² {c_str} + {d}. Nilai f'({x0})?"
        dists = [
            a * (x0 ** 3) + b * (x0 ** 2) + c * x0 + d,
            3 * a * x0 + 2 * b + c,
            ans + 3,
            ans - 2,
        ]
        hint = f"Turunkan dulu: f'(x) = {3*a}x² + {2*b}x + ({c}), lalu masukkan x = {x0}."
        return build_mcq(q, ans, dists, hint)

    else:
        a = ri(2, 5)
        b = ri(2, 6)
        c = ri(1, 9)
        q = f"Turunan pertama f(x) = {a}x³ + {b}x² + {c}x adalah..."
        ans = f"{3*a}x² + {2*b}x + {c}"
        dists = [
            f"{3*a}x² + {b}x + {c}",
            f"{a}x² + {2*b}x + {c}",
            f"{3*a}x³ + {2*b}x² + {c}",
            f"{6*a}x + {2*b}",
        ]
        hint = f"Gunakan aturan pangkat d/dx(xⁿ) = n·xⁿ⁻¹: suku depan menjadi {a}×3 = {3*a}x²."
        return build_mcq(q, ans, dists, hint)


def make_question(level):
    if is_boss_math_level(level) or level == MAX_LEVEL:
        return make_calculus_question()

    ri = random.randint

    def t1():
        if random.random() < 0.5:
            a, b = ri(2, 15), ri(2, 15)
            ans = a + b
            return build_mcq(f"{a} + {b}", ans, [ans + 1, ans - 1, ans + 2], f"Jumlahkan satuan terlebih dahulu: ({a % 10} + {b % 10}).")
        a = ri(8, 25)
        b = ri(2, a - 1)
        ans = a - b
        return build_mcq(f"{a} - {b}", ans, [ans + 1, ans - 1, ans + 3], f"Hitung selisih dari {b} menuju {a}.")

    def t2():
        k = random.choice(["add", "sub", "mul"])
        if k == "add":
            a, b = ri(15, 60), ri(10, 40)
            ans = a + b
            return build_mcq(f"{a} + {b}", ans, [ans + 10, ans - 2, ans + 2], f"Pisahkan puluhan: ({a//10*10} + {b//10*10}) + ({a%10} + {b%10}).")
        if k == "sub":
            a = ri(30, 99)
            b = ri(10, a - 1)
            ans = a - b
            return build_mcq(f"{a} - {b}", ans, [ans + 10, ans - 10, ans + 1], f"Kurangi puluhan dulu: {a} - {b//10*10} = {a - b//10*10}, lalu kurangi {b%10}.")
        a, b = ri(2, 9), ri(2, 9)
        ans = a * b
        return build_mcq(f"{a} × {b}", ans, [ans + a, ans - b, a + b], f"Penjumlahan berulang {a} sebanyak {b} kali.")

    def t3():
        if random.random() < 0.7:
            a, b = ri(3, 12), ri(3, 12)
            ans = a * b
            return build_mcq(f"{a} × {b}", ans, [ans + a, ans - b, ans + 2], f"Ingat kelipatan {a}: {a} × {b-1} = {a*(b-1)}, lalu tambah {a}.")
        a, b = ri(100, 450), ri(50, 400)
        ans = a + b
        return build_mcq(f"{a} + {b}", ans, [ans + 10, ans - 10, ans + 100], f"Jumlahkan ratusan dulu: {(a//100 + b//100)*100}, lalu sisanya {(a%100)+(b%100)}.")

    def t4():
        if random.random() < 0.6:
            b, q = ri(2, 12), ri(2, 12)
            return build_mcq(f"{b * q} ÷ {b}", q, [q + 1, q - 1, q + 2], f"Cari bilangan yang jika dikali {b} hasilnya {b * q}.")
        a, b = ri(6, 15), ri(6, 15)
        ans = a * b
        return build_mcq(f"{a} × {b}", ans, [ans + a, ans - a, ans + 4], f"Pecah perkalian: ({a} × 10) + ({a} × {b - 10}) = {a*10} + {a*(b-10)}.")

    def t5():
        a, b, c = ri(2, 20), ri(2, 9), ri(2, 9)
        if random.random() < 0.5:
            ans = a + b * c
            return build_mcq(f"{a} + {b} × {c}", ans, [(a + b) * c, ans + b, ans - c], f"Kerjakan perkalian dahulu: {b} × {c} = {b * c}, lalu tambah {a}.")
        a = ri(b * c + 1, b * c + 25)
        ans = a - b * c
        return build_mcq(f"{a} - {b} × {c}", ans, [abs((a - b) * c), ans + c, ans - b], f"Kerjakan perkalian dahulu: {b} × {c} = {b * c}, lalu {a} - {b * c}.")

    def t6():
        if random.random() < 0.5:
            a, b, c = ri(2, 15), ri(2, 15), ri(2, 9)
            ans = (a + b) * c
            return build_mcq(f"({a} + {b}) × {c}", ans, [a + b * c, ans + c, ans - c], f"Hitung di dalam kurung dulu: {a} + {b} = {a + b}, lalu kali {c}.")
        a, b = ri(3, 12), ri(3, 12)
        c = ri(1, a * b - 1)
        ans = a * b - c
        return build_mcq(f"{a} × {b} - {c}", ans, [a * (b - c), ans + c, ans - 2], f"Hitung {a} × {b} = {a * b} terlebih dahulu, kemudian kurangi {c}.")

    def t7():
        if random.random() < 0.5:
            a, b = ri(11, 25), ri(3, 9)
            ans = a * b
            return build_mcq(f"{a} × {b}", ans, [ans + b, ans - b, ans + 10], f"Pisahkan puluhan: ({a//10*10} × {b}) + ({a%10} × {b}) = {a//10*10*b} + {(a%10)*b}.")
        b, q = ri(3, 12), ri(12, 30)
        return build_mcq(f"{b * q} ÷ {b}", q, [q + 2, q - 2, q + 1], f"Bagi bertahap: {b * 10} ÷ {b} = 10, sisanya {(b*q - b*10)} ÷ {b} = {q - 10}.")

    def t8():
        if random.random() < 0.5:
            a, b, c, d = ri(2, 12), ri(2, 12), ri(2, 12), ri(2, 12)
            ans = a * b + c * d
            return build_mcq(f"{a} × {b} + {c} × {d}", ans, [ans + a, ans - d, ans + 5], f"Hitung dua perkalian terpisah: ({a*b}) + ({c*d}).")
        a, b, c, d = ri(10, 30), ri(2, 9), ri(2, 9), ri(1, 20)
        ans = (a - b) * c + d
        return build_mcq(f"({a} - {b}) × {c} + {d}", ans, [a - b * c + d, ans + c, ans - d], f"Kurung dulu: ({a - b}) × {c} = {(a - b)*c}, lalu ditambah {d}.")

    tiers = [None, t1, t2, t3, t4, t5, t6, t7, t8]
    t = min(level, 8)
    pick = random.choice([max(1, t - 1), t, t])
    return tiers[pick]()


def generate_maze(W, H):
    g = [[1] * W for _ in range(H)]
    g[1][1] = 0
    stack = [(1, 1)]
    while stack:
        c, r = stack[-1]
        opts = []
        for dc, dr in DIRS:
            nc, nr = c + dc * 2, r + dr * 2
            if 1 <= nc <= W - 2 and 1 <= nr <= H - 2 and g[nr][nc] == 1:
                opts.append((dc, dr, nc, nr))
        if opts:
            dc, dr, nc, nr = random.choice(opts)
            g[r + dr][c + dc] = 0
            g[nr][nc] = 0
            stack.append((nc, nr))
        else:
            stack.pop()
    for r in range(1, H - 1):
        for c in range(1, W - 1):
            if g[r][c] == 1 and (r + c) % 2 == 1 and random.random() < LOOP_CHANCE:
                g[r][c] = 0
    return g


class Mover:
    def __init__(self, cell, interval):
        self.interval = interval
        self.reset(cell)

    def reset(self, cell):
        self.cell = cell
        self.prev = cell
        self.t0 = -10 ** 9

    def move_to(self, cell, now):
        self.prev = self.cell
        self.cell = cell
        self.t0 = now

    def draw_pos(self, now):
        k = min(1.0, (now - self.t0) / max(1, self.interval))
        return (self.prev[0] + (self.cell[0] - self.prev[0]) * k,
                self.prev[1] + (self.cell[1] - self.prev[1]) * k)


class Chaser(Mover):
    def __init__(self, cell, interval, sprite_idx=0):
        super().__init__(cell, interval)
        self.spawn = cell
        self.next_move = 0
        self.freeze_until = 0
        self.sprite_idx = sprite_idx


class Boss(Mover):
    def __init__(self, cell, interval, max_hp=BOSS_MAX_HP):
        super().__init__(cell, interval)
        self.spawn = cell
        self.next_move = 0
        self.freeze_until = 0
        self.max_hp = max_hp
        self.hp = max_hp
        self.hit_flash_until = 0


class BulletProjectile:
    def __init__(self, start_cell, direction):
        self.x = start_cell[0] + 0.5
        self.y = start_cell[1] + 0.5
        self.dx = direction[0]
        self.dy = direction[1]
        self.active = True
        self.trail = [(self.x, self.y)]


class PixelExplosion:
    def __init__(self, cell_x, cell_y, start_ms, scale=1.0):
        self.cx = cell_x
        self.cy = cell_y
        self.start_ms = start_ms
        self.duration_ms = int(420 * max(0.85, scale))
        self.scale = scale
        self.blocks = []
        colors = [
            (255, 250, 200),
            GOLD,
            ORANGE,
            RED,
            CYAN,
            WHITE,
        ]
        count = int(22 * max(1.0, scale))
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(1.4, 5.2) * scale
            sz = random.choice([3, 4, 5, 6])
            col = random.choice(colors)
            self.blocks.append([0.0, 0.0, math.cos(ang) * spd, math.sin(ang) * spd, sz, col])

    def update(self, dt_sec, now):
        for b in self.blocks:
            b[0] += b[2] * dt_sec
            b[1] += b[3] * dt_sec
            b[2] *= 0.92
            b[3] *= 0.92
        return (now - self.start_ms) < self.duration_ms


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Escape From Rongawi Empire")
        self.base_w, self.base_h = SCREEN_W, SCREEN_H
        self.window_size = (SCREEN_W, SCREEN_H)
        self.fullscreen = False
        self.display_surface = None
        self.screen = pygame.Surface((self.base_w, self.base_h))
        self.view_rect = pygame.Rect(0, 0, self.base_w, self.base_h)
        self.apply_display_mode()
        self.clock = pygame.time.Clock()

        def font(size, bold=False):
            return pygame.font.SysFont("arial,dejavusans,freesans", size, bold=bold)

        self.f_title = font(50, True)
        self.f_big = font(32, True)
        self.f_mid = font(21, True)
        self.f_small = font(17)
        self.f_tiny = font(14, True)
        self.f_dialogue = pygame.font.SysFont("consolas,couriernew,dejavusansmono,arial", 22, bold=True)
        self.f_dialogue_shout = pygame.font.SysFont("consolas,couriernew,dejavusansmono,arial", 26, bold=True)

        self.sfx = SoundManager()

        self.player_raw_img = load_avatar(PLAYER_IMG_FILE)
        self.boss_raw_img = load_avatar(BOSS_IMG_FILE)
        self.bullet_raw_img = load_bullet_sprite()

        self.chaser_raw_imgs = []
        for fname in CHASER_IMG_FILES:
            img = load_avatar(fname)
            if img is not None:
                self.chaser_raw_imgs.append(img)
        if not self.chaser_raw_imgs:
            fb = load_avatar(CHASER_FALLBACK_FILE)
            if fb is not None:
                self.chaser_raw_imgs.append(fb)

        self.sprite_cache = {}
        self.bullet_sprite_cache = {}
        self.tile_cache = {}

        self.player_name = ""
        self.name_input = ""
        self.name_error = ""
        self.difficulty = "hard"
        self.diff_selected = 1
        self.main_menu_selected = 0
        self.pause_menu_selected = 0
        self.settings_selected = 0
        self.waiting_rebind = None
        self.keybinds = dict(DEFAULT_KEYBINDS)
        self.return_after_settings = "main_menu"
        self.return_after_tutorial = "main_menu"
        self.tutorial_page = 0
        self.lore_page = 0

        self.state = "main_menu"
        self.leaderboard_cache = sort_leaderboard(load_leaderboard())

        self.level = 1
        self.score = 0
        self.run_start_ms = 0
        self.paused_total_ms = 0
        self.pause_started_ms = None
        self.final_elapsed_ms = 0

        self.facing = (1, 0)
        self.ammo = 0
        self.ammo_pickups = set()
        self.bullets = []
        self.explosions = []
        self.pending_ammo_cell = None
        self.boss = None
        self.victory_anim_start = 0
        self.victory_particles = []

        # Invincibility setelah terkena serangan
        self.invincible_until = 0

        # Cutscene / Dialog Undertale-style di Level 30
        self.boss_intro_active = False
        self.boss_intro_start_ms = 0
        self.boss_intro_lines = []
        self.boss_intro_shout = ""
        self.boss_intro_last_played = False
        self.boss_intro_dialogue_stopped = False
        self.boss_intro_prev_chars = 0

        self.question = None
        self.active_hint_text = None
        self.hint_path = []
        self.toast = None
        self.state_until = 0
        self.fail_msg = ""
        self.timer_end = None
        self.option_rects = []
        self.ui_rects = []

    def apply_display_mode(self):
        if self.fullscreen:
            info = pygame.display.Info()
            fw = info.current_w if info.current_w > 0 else 0
            fh = info.current_h if info.current_h > 0 else 0
            self.display_surface = pygame.display.set_mode((fw, fh), pygame.FULLSCREEN)
        else:
            w = max(640, self.window_size[0])
            h = max(420, self.window_size[1])
            self.display_surface = pygame.display.set_mode((w, h), pygame.RESIZABLE)
        self.update_view_rect()

    def update_view_rect(self):
        if self.display_surface is None:
            self.view_rect = pygame.Rect(0, 0, self.base_w, self.base_h)
            return
        cur_w, cur_h = self.display_surface.get_size()
        if cur_w <= 0 or cur_h <= 0:
            self.view_rect = pygame.Rect(0, 0, self.base_w, self.base_h)
            return
        if self.fullscreen:
            self.view_rect = pygame.Rect(0, 0, cur_w, cur_h)
        else:
            scale = min(cur_w / self.base_w, cur_h / self.base_h)
            vw = max(1, int(self.base_w * scale))
            vh = max(1, int(self.base_h * scale))
            vx = (cur_w - vw) // 2
            vy = (cur_h - vh) // 2
            self.view_rect = pygame.Rect(vx, vy, vw, vh)

    def present(self):
        self.update_view_rect()
        if self.view_rect.size == (self.base_w, self.base_h) and self.view_rect.topleft == (0, 0):
            self.display_surface.blit(self.screen, (0, 0))
        else:
            self.display_surface.fill(BG)
            scaled = pygame.transform.smoothscale(self.screen, self.view_rect.size)
            self.display_surface.blit(scaled, self.view_rect.topleft)
        pygame.display.flip()

    def toggle_fullscreen(self, now):
        if not self.fullscreen and self.display_surface is not None:
            self.window_size = self.display_surface.get_size()
        self.fullscreen = not self.fullscreen
        self.apply_display_mode()
        mode_label = "FULLSCREEN (F11)" if self.fullscreen else "MODE JENDELA (F11)"
        if self.state == "playing":
            self.set_toast(f"Tampilan: {mode_label}", CYAN, now, 1200)

    def map_mouse_pos(self, pos):
        self.update_view_rect()
        vr = self.view_rect
        if vr.width <= 0 or vr.height <= 0:
            return pos
        mx = int((pos[0] - vr.x) * self.base_w / vr.width)
        my = int((pos[1] - vr.y) * self.base_h / vr.height)
        mx = max(0, min(self.base_w - 1, mx))
        my = max(0, min(self.base_h - 1, my))
        return (mx, my)

    def get_run_elapsed_ms(self, now):
        if self.state in ("victory", "gameover"):
            return self.final_elapsed_ms
        extra_pause = (now - self.pause_started_ms) if self.pause_started_ms is not None else 0
        return max(0, now - self.run_start_ms - self.paused_total_ms - extra_pause)

    def add_score(self, pts):
        self.score = max(0, self.score + pts)

    def alive_lives_count(self):
        return sum(1 for a in self.lives if a)

    def get_player_step_ms(self):
        mult = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])["player_step_mult"]
        return max(70, int(round(PLAYER_STEP_MS * mult)))

    def get_bullet_sprite(self, height_px, angle_deg=0):
        h = max(10, round(height_px))
        key = (h, angle_deg)
        if key not in self.bullet_sprite_cache:
            iw, ih = self.bullet_raw_img.get_size()
            aspect = iw / max(1, ih)
            w = max(5, round(h * aspect))
            scaled = pygame.transform.scale(self.bullet_raw_img, (w, h))
            if angle_deg != 0:
                scaled = pygame.transform.rotate(scaled, angle_deg)
            self.bullet_sprite_cache[key] = scaled
        return self.bullet_sprite_cache[key]

    def get_avatar_sprite(self, role, diameter, variant_idx=0):
        d = max(10, round(diameter))
        key = (role, d, variant_idx)
        if key not in self.sprite_cache:
            if role == "player":
                raw = self.player_raw_img
                border = CYAN
            elif role == "boss":
                raw = self.boss_raw_img if self.boss_raw_img is not None else (
                    self.chaser_raw_imgs[0] if self.chaser_raw_imgs else None
                )
                border = GOLD
            else:
                if self.chaser_raw_imgs:
                    raw = self.chaser_raw_imgs[variant_idx % len(self.chaser_raw_imgs)]
                else:
                    raw = None
                border_palette = [RED, ORANGE, PURPLE]
                border = border_palette[variant_idx % len(border_palette)]

            if raw is not None:
                self.sprite_cache[key] = make_circle_sprite(raw, d, border)
            else:
                self.sprite_cache[key] = None
        return self.sprite_cache[key]

    def get_dungeon_tiles(self, T, is_final):
        key = (T, is_final)
        if key in self.tile_cache:
            return self.tile_cache[key]

        floor_tile = pygame.Surface((T, T))
        floor_tile.fill(PAL_STONE_DARK)
        mortar_col = PAL_ABYSS
        crack_col = PAL_VOID
        speck_col = PAL_STONE_MID

        pygame.draw.rect(floor_tile, mortar_col, (0, 0, T, T), 1)
        mid = T // 2
        if T >= 14:
            pygame.draw.line(floor_tile, mortar_col, (0, mid), (T, mid), 1)
            pygame.draw.line(floor_tile, mortar_col, (mid, 0), (mid, mid), 1)
            pygame.draw.line(floor_tile, mortar_col, (T // 4, mid), (T // 4, T), 1)
            pygame.draw.line(floor_tile, speck_col, (2, 2), (max(3, mid - 2), 2), 1)
            pygame.draw.line(floor_tile, speck_col, (mid + 2, mid + 2), (max(mid + 3, T - 3), mid + 2), 1)
            pygame.draw.line(floor_tile, crack_col, (mid - 3, mid - 4), (mid - 1, mid - 2), 1)
            pygame.draw.line(floor_tile, crack_col, (T - 5, T - 5), (T - 3, T - 3), 1)

        wall_tile = pygame.Surface((T, T))
        wall_base = (48, 22, 46) if is_final else PAL_STONE_MID
        wall_tile.fill(wall_base)
        brick_dark = PAL_VOID
        brick_highlight = (224, 154, 186) if is_final else PAL_PARCHMENT
        brick_shadow = PAL_ABYSS

        cap_h = max(3, T // 4)
        pygame.draw.rect(wall_tile, brick_highlight, (0, 0, T, cap_h))
        pygame.draw.line(wall_tile, brick_shadow, (0, cap_h), (T, cap_h), 1)
        step = max(4, T // 3)
        for bx in range(step, T, step):
            pygame.draw.line(wall_tile, brick_shadow, (bx, 0), (bx, cap_h - 1), 1)

        body_y = cap_h + 1
        body_h = max(1, T - body_y)
        rows = 3 if T >= 18 else 2
        rh = max(2, body_h // rows)
        for r_i in range(rows):
            ry = body_y + r_i * rh
            pygame.draw.line(wall_tile, brick_dark, (0, ry), (T, ry), 1)
            offset = (r_i % 2) * (T // 3)
            for cx_b in range(offset, T, max(5, T // 2)):
                pygame.draw.line(wall_tile, brick_dark, (cx_b, ry), (cx_b, min(T - 1, ry + rh)), 1)
            if ry + 1 < T - 1:
                pygame.draw.line(wall_tile, PAL_STONE_LIGHT, (1, ry + 1), (T - 2, ry + 1), 1)

        pygame.draw.rect(wall_tile, brick_dark, (0, 0, T, T), 1)

        self.tile_cache[key] = (floor_tile, wall_tile)
        return floor_tile, wall_tile

    def validate_and_set_name(self, raw_text):
        cleaned = re.sub(r"\s+", " ", raw_text).strip()
        if not cleaned:
            self.name_error = "Nama pejuang tidak boleh kosong!"
            return False
        if len(cleaned) > 14:
            self.name_error = "Nama maksimal 14 karakter!"
            return False
        if not re.match(r"^[A-Za-z0-9 _-]+$", cleaned):
            self.name_error = "Gunakan huruf, angka, spasi, '-' atau '_' saja!"
            return False
        self.player_name = cleaned
        self.name_error = ""
        return True

    def new_game(self, now):
        self.score = 0
        self.run_start_ms = now
        self.paused_total_ms = 0
        self.pause_started_ms = None
        self.final_elapsed_ms = 0
        self.start_level(1)

    def start_level(self, level):
        self.level = level
        self.sides = random.sample(SIDES, gates_for(level))
        self.closed = set()
        self.build_stage()

    def active_gates(self):
        return [s for s in self.sides if s not in self.closed]

    def spawn_rng_ammo(self, count, forbidden_cells):
        candidates = [
            c for c in self.dist
            if c not in forbidden_cells
            and c not in self.blockers
            and c not in self.gate_at
            and c not in self.ammo_pickups
        ]
        if not candidates:
            return
        random.shuffle(candidates)
        for cell in candidates[:count]:
            self.ammo_pickups.add(cell)

    def start_boss_intro_cutscene(self, now):
        pname = self.player_name if self.player_name else "Pejuang"
        self.boss_intro_active = True
        self.boss_intro_start_ms = now
        self.boss_intro_last_played = False
        self.boss_intro_dialogue_stopped = False
        self.boss_intro_prev_chars = 0
        self.boss_intro_lines = [
            f"Jadi kau telah sampai kesini, {pname}",
            "Kau telah melewati tiap perangkapku.",
            'Tiap-tiap pasukanku, tiap tiap "Batu Suci" itu.',
            "Kuakui, aku benci orang pintar, aku benci para pakar.",
            "Tapi kali ini, kunyatakan satu hal...",
            "Kau-lah satu-satunya yang bisa melewati ini semua dalam 700 tahun.",
            "Namun tetap saja, bayaran atas tahanan yang kabur, hanya ada satu.",
        ]
        self.boss_intro_shout = "ENYAHLAH, HAAEEE, ANTEK ANTEK ASINGG!!!"
        self.sfx.start_boss_dialogue_audio()

    def finish_boss_intro_cutscene(self, now):
        self.boss_intro_active = False
        self.sfx.stop_all_dialogue_audio()
        # Keduanya (pemain & boss) langsung bisa bergerak bersamaan setelah dialog usai
        self.wake_at = now
        self.player_next = now
        if self.boss is not None:
            self.boss.next_move = now
            self.boss.freeze_until = 0
        self.timer_end = now + FINAL_TIME_LIMIT_MS
        self.sfx.sync_audio_state(self.state, self.level, boss_intro_active=False)
        self.set_toast("PERTARUNGAN DIMULAI! Ambil amunisi & jawab kalkulus!", GOLD, now, 1800)

    def build_stage(self):
        now = pygame.time.get_ticks()
        lv = self.level
        is_final = (lv == MAX_LEVEL)
        diff_cfg = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])

        self.W, self.H = maze_size_for(lv)
        W, H = self.W, self.H
        self.T = min((SCREEN_W - 20) // W, (SCREEN_H - HUD_H - 14) // H)
        self.ox = (SCREEN_W - W * self.T) // 2
        self.oy = HUD_H + (SCREEN_H - HUD_H - H * self.T) // 2

        self.grid = generate_maze(W, H)

        start = ((W // 2) | 1, (H // 2) | 1)
        self.start = start
        self.facing = (1, 0)
        self.invincible_until = 0

        self.gates = {}
        self.gate_at = {}
        gate_adjacent_cells = set()

        if not is_final:
            for side in self.sides:
                if side == "atas":
                    cell = (random.randrange(1, W - 1, 2), 0)
                    inside = (cell[0], 1)
                elif side == "bawah":
                    cell = (random.randrange(1, W - 1, 2), H - 1)
                    inside = (cell[0], H - 2)
                elif side == "kiri":
                    cell = (0, random.randrange(1, H - 1, 2))
                    inside = (1, cell[1])
                else:
                    cell = (W - 1, random.randrange(1, H - 1, 2))
                    inside = (W - 2, cell[1])

                self.grid[cell[1]][cell[0]] = 0
                self.grid[inside[1]][inside[0]] = 0
                self.gates[side] = cell
                self.gate_at[cell] = side
                if inside != start:
                    gate_adjacent_cells.add(inside)

        self.dist = self.bfs_dist(start)

        self.ammo = 0
        self.ammo_pickups = set()
        self.bullets = []
        self.explosions = []
        self.pending_ammo_cell = None
        self.active_hint_text = None
        self.hint_path = []

        self.chasers = []
        self.boss = None
        self.chase_ms = chase_interval_for(lv, self.difficulty)

        if is_final:
            far = sorted(self.dist, key=lambda c: -self.dist[c])
            boss_spawn = far[0] if far else (1, 1)
            self.boss = Boss(boss_spawn, self.chase_ms, max_hp=diff_cfg["boss_hp"])
        else:
            num_chasers = chasers_for(lv, self.difficulty)
            spawns = []
            if num_chasers > 0:
                far = sorted(self.dist, key=lambda c: -self.dist[c])
                pool = far[:max(6, len(far) // 8)]
                random.shuffle(pool)
                for cell in pool:
                    if cell in gate_adjacent_cells:
                        continue
                    if all(abs(cell[0] - s[0]) + abs(cell[1] - s[1]) >= 5 for s in spawns):
                        spawns.append(cell)
                    if len(spawns) >= num_chasers:
                        break
                while len(spawns) < num_chasers:
                    spawns.append(pool[len(spawns) % len(pool)])

            img_count = max(1, len(self.chaser_raw_imgs) if self.chaser_raw_imgs else 3)
            order = list(range(img_count))
            random.shuffle(order)
            for idx, c in enumerate(spawns):
                variant = order[idx % img_count]
                self.chasers.append(Chaser(c, self.chase_ms, sprite_idx=variant))

        self.player = Mover(start, self.get_player_step_ms())
        self.player_next = 0

        self.blockers = {}
        if not is_final:
            for adj_cell in gate_adjacent_cells:
                self.blockers[adj_cell] = make_question(lv)

            num_blockers = blockers_for(lv, self.difficulty)
            cands = [
                c for c in self.dist
                if self.dist[c] >= 4
                and self.open_neighbors(c) == 2
                and c not in gate_adjacent_cells
                and all(c != ch.spawn for ch in self.chasers)
            ]
            random.shuffle(cands)
            chosen = []
            for cell in cands:
                if all(abs(cell[0] - o[0]) + abs(cell[1] - o[1]) >= 3 for o in chosen):
                    chosen.append(cell)
                if len(chosen) >= num_blockers:
                    break
            for cell in chosen:
                self.blockers[cell] = make_question(lv)

        if lv >= BULLET_START_LEVEL and (not is_boss_math_level(lv) or is_final):
            forbidden = {start} | set(self.blockers.keys()) | {ch.spawn for ch in self.chasers}
            if self.boss is not None:
                forbidden.add(self.boss.spawn)
            initial_ammo_nodes = 5 if is_final else 4
            self.spawn_rng_ammo(initial_ammo_nodes, forbidden)

        # Level 29 punya timer stage normal (tanpa pasukan & tanpa label stage bonus)
        if is_final:
            self.timer_end = None
        elif lv == 29:
            self.timer_end = now + 3 * 60 * 1000
        elif len(self.chasers) == 0:
            mins = random.randint(2, 4)
            self.timer_end = now + mins * 60 * 1000
        else:
            self.timer_end = None

        self.max_lives = lives_for(lv, self.difficulty)
        self.lives = [True] * self.max_lives
        self.question = None
        self.option_rects = []
        self.toast = None
        self.wake_at = now + CHASER_WAKE_MS
        for ch in self.chasers:
            ch.next_move = self.wake_at
            ch.freeze_until = 0
        if self.boss is not None:
            self.boss.next_move = self.wake_at
            self.boss.freeze_until = 0

        self.flash_until = 0
        self.state = "playing"
        self.boss_intro_active = False
        self.render_maze()

        if is_final:
            self.start_boss_intro_cutscene(now)
        else:
            self.sfx.sync_audio_state(self.state, self.level, boss_intro_active=False)

    def is_floor(self, cell):
        c, r = cell
        return 0 <= c < self.W and 0 <= r < self.H and self.grid[r][c] == 0

    def open_neighbors(self, cell):
        return sum(1 for dc, dr in DIRS if self.is_floor((cell[0] + dc, cell[1] + dr)))

    def bfs_dist(self, start):
        dist = {start: 0}
        q = deque([start])
        while q:
            cur = q.popleft()
            for dc, dr in DIRS:
                n = (cur[0] + dc, cur[1] + dr)
                if n not in dist and self.is_floor(n):
                    dist[n] = dist[cur] + 1
                    q.append(n)
        return dist

    def bfs_path(self, start, goal):
        if start == goal:
            return [start]
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            for dc, dr in DIRS:
                n = (cur[0] + dc, cur[1] + dr)
                if n not in prev and self.is_floor(n):
                    prev[n] = cur
                    q.append(n)
        if goal not in prev:
            return []
        path = []
        cur = goal
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path

    def bfs_next(self, start, goal, ignore_blockers=False):
        if start == goal:
            return None
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            for dc, dr in DIRS:
                n = (cur[0] + dc, cur[1] + dr)
                if n in prev or not self.is_floor(n):
                    continue
                if n in self.blockers and not ignore_blockers:
                    continue
                prev[n] = cur
                q.append(n)
        if goal not in prev:
            return None
        cur = goal
        while prev[cur] != start:
            cur = prev[cur]
        return cur

    def cell_rect(self, cell):
        return pygame.Rect(self.ox + cell[0] * self.T, self.oy + cell[1] * self.T, self.T, self.T)

    def cell_center(self, pos):
        return (self.ox + (pos[0] + 0.5) * self.T, self.oy + (pos[1] + 0.5) * self.T)

    def render_maze(self):
        T = self.T
        is_final = (self.level == MAX_LEVEL)
        surf = pygame.Surface((self.W * T, self.H * T))
        surf.fill(PAL_VOID)
        floor_tile, wall_tile = self.get_dungeon_tiles(T, is_final)
        rim_col = (224, 154, 186) if is_final else PAL_PARCHMENT
        rim_w = 2 if T < 22 else 3

        for r in range(self.H):
            for c in range(self.W):
                x, y = c * T, r * T
                if self.grid[r][c] == 1:
                    surf.blit(wall_tile, (x, y))
                    for dc, dr, p1, p2 in (
                        (0, -1, (x, y), (x + T - 1, y)),
                        (0, 1, (x, y + T - 1), (x + T - 1, y + T - 1)),
                        (-1, 0, (x, y), (x, y + T - 1)),
                        (1, 0, (x + T - 1, y), (x + T - 1, y + T - 1)),
                    ):
                        if self.is_floor((c + dc, r + dr)):
                            pygame.draw.line(surf, rim_col, p1, p2, rim_w)
                else:
                    surf.blit(floor_tile, (x, y))
                    if r > 0 and self.grid[r - 1][c] == 1:
                        pygame.draw.rect(surf, PAL_VOID, (x, y, T, max(2, T // 5)))
                    if c > 0 and self.grid[r][c - 1] == 1:
                        pygame.draw.rect(surf, PAL_ABYSS, (x, y, max(1, T // 8), T))
        self.maze_surf = surf

    def spawn_pixel_explosion(self, cell_x, cell_y, now, scale=1.0):
        self.explosions.append(PixelExplosion(cell_x, cell_y, now, scale=scale))
        self.sfx.play("explode")

    def use_hint(self, now):
        if self.boss_intro_active:
            return
        if self.level < HINT_START_LEVEL:
            self.set_toast(f"Hint baru terbuka mulai Stage {HINT_START_LEVEL}!", ORANGE, now, 1300)
            return
        alive = self.alive_lives_count()
        if alive <= 1:
            self.sfx.play("wrong")
            self.set_toast("Nyawa tinggal 1! Tidak bisa mengorbankan nyawa untuk Hint!", RED, now, 1600)
            return

        if self.question is not None:
            if self.question.get("hint_used"):
                self.set_toast("Hint untuk soal ini sudah aktif!", CYAN, now, 1100)
                return
            self.lose_life(now)
            if self.state != "playing":
                return
            self.question["hint_used"] = True
            self.sfx.play("hint")
            self.set_toast("Mengorbankan 1 nyawa: Petunjuk soal ditampilkan!", GOLD, now, 1600)
            return

        self.lose_life(now)
        if self.state != "playing":
            return
        self.sfx.play("hint")
        if self.level == MAX_LEVEL:
            if self.ammo_pickups:
                target = min(self.ammo_pickups, key=lambda c: abs(c[0] - self.player.cell[0]) + abs(c[1] - self.player.cell[1]))
                self.hint_path = self.bfs_path(self.player.cell, target)
                self.set_toast("Hint (-1 nyawa): Jalur emas menuju segel amunisi suci terdekat!", GOLD, now, 2200)
            else:
                self.set_toast("Hint (-1 nyawa): Tembak Panglima Rongawi dengan SPASI!", GOLD, now, 2000)
        else:
            open_gates = [self.gates[s] for s in self.active_gates() if s in self.gates]
            if open_gates:
                best_path = []
                for gcell in open_gates:
                    p = self.bfs_path(self.player.cell, gcell)
                    if p and (not best_path or len(p) < len(best_path)):
                        best_path = p
                self.hint_path = best_path
                self.set_toast("Hint (-1 nyawa): Jalur emas menuntun ke gerbang pelarian terdekat!", GOLD, now, 2400)

    def fire_bullet(self, now):
        if self.boss_intro_active:
            return
        if self.level < BULLET_START_LEVEL or (is_boss_math_level(self.level) and self.level != MAX_LEVEL):
            return
        if self.question is not None or self.state != "playing":
            return
        if self.ammo <= 0:
            self.sfx.play_need_more_bullets()
            self.set_toast('"I need more bullets!" — Cari peluru di labirin.', ORANGE, now, 1300)
            return

        self.ammo -= 1
        proj = BulletProjectile(self.player.cell, self.facing)
        self.bullets.append(proj)
        self.sfx.play("shoot")
        self.set_toast(f"DOR! Peluru ditembakkan (Sisa: {self.ammo}/{MAX_BULLETS})", CYAN, now, 1000)

    def update_bullets(self, dt_sec, now):
        if not self.bullets:
            return

        for b in self.bullets:
            if not b.active:
                continue

            total_dist = BULLET_SPEED_CELLS_PER_SEC * dt_sec
            steps = max(1, math.ceil(total_dist / 0.15))
            step_dist = total_dist / steps

            for _ in range(steps):
                nx = b.x + b.dx * step_dist
                ny = b.y + b.dy * step_dist
                cx = int(math.floor(nx))
                cy = int(math.floor(ny))

                if cx < 0 or cx >= self.W or cy < 0 or cy >= self.H or self.grid[cy][cx] == 1:
                    b.active = False
                    self.spawn_pixel_explosion(b.x, b.y, now, scale=0.85)
                    self.add_score(-15)
                    self.set_toast("Peluru meleset menghantam dinding! (-15 poin)", ORANGE, now, 1100)
                    break

                if (cx, cy) in self.blockers:
                    b.active = False
                    self.spawn_pixel_explosion(nx, ny, now, scale=0.95)
                    self.add_score(-15)
                    self.set_toast("Peluru tertahan batu sandi!", ORANGE, now, 1100)
                    break

                hit_enemy = False
                for ch in self.chasers:
                    ch_pos = ch.draw_pos(now)
                    dist_to_ch = math.hypot(nx - (ch_pos[0] + 0.5), ny - (ch_pos[1] + 0.5))
                    if (cx, cy) == ch.cell or dist_to_ch <= 0.48:
                        ch.freeze_until = now + BULLET_STUN_MS
                        ch.next_move = max(ch.next_move, ch.freeze_until)
                        b.active = False
                        hit_enemy = True
                        self.spawn_pixel_explosion(ch_pos[0] + 0.5, ch_pos[1] + 0.5, now, scale=1.25)
                        self.sfx.play("hit")
                        self.add_score(60)
                        self.set_toast("TEPAT SASARAN! Pengejar lumpuh 10 detik! (+60)", GREEN, now, 1500)
                        break
                if hit_enemy:
                    break

                if self.boss is not None and self.boss.hp > 0:
                    boss_pos = self.boss.draw_pos(now)
                    dist_to_boss = math.hypot(nx - (boss_pos[0] + 0.5), ny - (boss_pos[1] + 0.5))
                    if (cx, cy) == self.boss.cell or dist_to_boss <= 0.55:
                        self.boss.hp -= 1
                        self.boss.hit_flash_until = now + 350
                        self.boss.freeze_until = now + 1200
                        b.active = False
                        self.spawn_pixel_explosion(boss_pos[0] + 0.5, boss_pos[1] + 0.5, now, scale=1.55)
                        self.sfx.play("hit")
                        self.add_score(120)

                        if self.boss.hp <= 0:
                            self.on_boss_defeated(now)
                        else:
                            self.set_toast(
                                f"BOS TERKENA TEMBAKAN! Sisa Nyawa Bos: {self.boss.hp}/{self.boss.max_hp}",
                                GOLD, now, 1600
                            )
                        break

                b.x = nx
                b.y = ny
                b.trail.append((b.x, b.y))
                if len(b.trail) > 6:
                    b.trail.pop(0)

        self.bullets = [b for b in self.bullets if b.active]

    def on_boss_defeated(self, now):
        self.boss.hp = 0
        self.bullets.clear()
        self.question = None
        self.pending_ammo_cell = None
        self.sfx.play_final_win_sfx()

        self.final_elapsed_ms = self.get_run_elapsed_ms(now)
        rem_sec = max(0, (self.timer_end - now) // 1000) if self.timer_end else 0
        self.add_score(1000 + int(rem_sec * 2))

        diff_label = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])["label"]
        self.leaderboard_cache = record_leaderboard_entry(
            name=self.player_name,
            completed=True,
            stage_reached=MAX_LEVEL,
            time_ms=self.final_elapsed_ms,
            score=self.score,
            difficulty=diff_label,
        )

        self.state = "boss_victory_anim"
        self.victory_anim_start = now
        bx, by = self.cell_center(self.boss.draw_pos(now))
        self.victory_particles = []
        for _ in range(70):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(60, 280)
            col = random.choice([GOLD, CYAN, GREEN, WHITE, ORANGE])
            self.victory_particles.append([bx, by, math.cos(ang) * spd, math.sin(ang) * spd, col])

    def trigger_gameover(self, reason, now):
        self.question = None
        self.pending_ammo_cell = None
        self.bullets.clear()
        self.explosions.clear()
        self.boss_intro_active = False
        self.sfx.stop_all_dialogue_audio()
        self.fail_msg = reason
        self.final_elapsed_ms = self.get_run_elapsed_ms(now)
        diff_label = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])["label"]
        self.leaderboard_cache = record_leaderboard_entry(
            name=self.player_name,
            completed=False,
            stage_reached=self.level,
            time_ms=self.final_elapsed_ms,
            score=self.score,
            difficulty=diff_label,
        )
        self.state = "gameover"

    def lose_life(self, now):
        for i in range(self.max_lives - 1, -1, -1):
            if self.lives[i]:
                self.lives[i] = False
                break
        self.flash_until = now + 400
        if not any(self.lives):
            if is_boss_math_level(self.level) or self.level == MAX_LEVEL:
                self.trigger_gameover(f"Nyawa habis di Stage {self.level}!", now)
            else:
                self.stage_fail(now)

    def stage_fail(self, now):
        self.question = None
        self.pending_ammo_cell = None
        # Reset posisi saat nyawa benar-benar habis
        self.player.reset(self.start)
        self.invincible_until = 0
        avail = self.active_gates()
        if not avail:
            self.trigger_gameover(f"Semua gerbang tertutup di Stage {self.level}!", now)
            return
        gate = random.choice(avail)
        self.closed.add(gate)
        left = len(self.active_gates())
        if left == 0:
            self.fail_msg = f"Gerbang {gate.upper()} tertutup permanen!"
        else:
            self.fail_msg = f"Gerbang {gate.upper()} tertutup permanen! Sisa gerbang: {left}"
        self.state = "failed"
        self.state_until = now + 2600

    def caught(self, now):
        # Tidak langsung reset posisi saat terkena serangan!
        # Langsung kurangi nyawa dan beri mode kebal sementara (1.5 detik) + berkedip.
        if now < self.invincible_until:
            return
        self.question = None
        self.pending_ammo_cell = None
        self.invincible_until = now + INVINCIBLE_DURATION_MS
        self.sfx.play("wrong")
        self.add_score(-40)
        self.set_toast("Terkena serangan! Kebal sesaat (1.5 dtk), segera menghindar!", RED, now, 1500)
        self.lose_life(now)

    def set_toast(self, text, color, now, ms=1400):
        self.toast = (text, color, now + ms)

    def open_blocker_question(self, cell):
        qdata = self.blockers[cell]
        self.pending_ammo_cell = None
        self.question = {
            "mode": "blocker",
            "cell": cell,
            "text": qdata["text"],
            "options": qdata["options"],
            "answer_idx": qdata["answer_idx"],
            "hint": qdata.get("hint", ""),
            "hint_used": False,
            "selected": 0,
            "msg": "",
        }

    def open_ammo_calculus_question(self, cell):
        qdata = make_calculus_question()
        self.pending_ammo_cell = cell
        self.question = {
            "mode": "ammo",
            "cell": cell,
            "text": qdata["text"],
            "options": qdata["options"],
            "answer_idx": qdata["answer_idx"],
            "hint": qdata.get("hint", ""),
            "hint_used": False,
            "selected": 0,
            "msg": "",
        }

    def submit_choice(self, choice_idx, now):
        qd = self.question
        if qd is None or not (0 <= choice_idx < 4):
            return

        if choice_idx == qd["answer_idx"]:
            self.sfx.play("correct")
            if qd["mode"] == "blocker":
                if qd["cell"] in self.blockers:
                    del self.blockers[qd["cell"]]
                self.add_score(50)
                self.set_toast("Benar! Jalan terbuka (+50 poin)", GREEN, now)
            elif qd["mode"] == "ammo":
                cell = qd["cell"]
                if cell in self.ammo_pickups:
                    self.ammo_pickups.remove(cell)
                if self.ammo < MAX_BULLETS:
                    self.ammo += 1
                self.add_score(80)
                self.set_toast(f"Kalkulus Tepat! Peluru didapat ({self.ammo}/{MAX_BULLETS}) (+80)", CYAN, now)

                forbidden = {self.player.cell, self.boss.cell} if self.boss else {self.player.cell}
                if len(self.ammo_pickups) < 3:
                    self.spawn_rng_ammo(1, forbidden)

            self.question = None
            self.pending_ammo_cell = None
            self.option_rects = []
        else:
            self.sfx.play("wrong")
            self.add_score(-20)
            self.lose_life(now)
            if self.state != "playing":
                return
            if qd["mode"] == "blocker":
                new_q = make_question(self.level)
                self.blockers[qd["cell"]] = new_q
            else:
                new_q = make_calculus_question()

            qd.update(
                text=new_q["text"],
                options=new_q["options"],
                answer_idx=new_q["answer_idx"],
                hint=new_q.get("hint", ""),
                hint_used=False,
                selected=0,
                msg="Jawaban salah (-1 nyawa)! Soal baru muncul!",
            )

    def handle_pickup_at(self, cell, now):
        if cell not in self.ammo_pickups:
            return
        if self.ammo >= MAX_BULLETS:
            self.set_toast(f"Kapasitas peluru penuh! (Maks {MAX_BULLETS})", ORANGE, now, 1000)
            return

        if self.level == MAX_LEVEL:
            self.open_ammo_calculus_question(cell)
        else:
            self.ammo_pickups.remove(cell)
            self.ammo += 1
            self.sfx.play("pickup")
            self.add_score(30)
            shoot_key = pygame.key.name(self.keybinds["shoot"]).upper()
            self.set_toast(f"Peluru diambil! ({self.ammo}/{MAX_BULLETS}) Tekan [{shoot_key}] untuk menembak", CYAN, now, 1500)

    def update_boss_intro(self, now):
        elapsed = now - self.boss_intro_start_ms
        # Dialog berdurasi 15.000 ms (15 detik), teks muncul lebih cepat (36% durasi slot)
        # Jeda hening setelah BossDialogue berhenti: 15.000 - 16.200 ms (1.2 detik)
        # Teriakan terakhir ("ENYAHLAH...") + audio LastDialogue: 16.200 - 19.200 ms (3.0 detik)
        if elapsed < 15000:
            # Hitung karakter yang sudah diketik untuk efek blip retro Undertale
            line_slot_ms = 15000.0 / len(self.boss_intro_lines)
            idx = min(len(self.boss_intro_lines) - 1, int(elapsed // line_slot_ms))
            local_t = elapsed - idx * line_slot_ms
            full_line = self.boss_intro_lines[idx]
            type_dur = line_slot_ms * 0.36
            char_cnt = len(full_line) if local_t >= type_dur else int((local_t / max(1.0, type_dur)) * len(full_line))
            total_progress_key = idx * 200 + char_cnt
            if total_progress_key > self.boss_intro_prev_chars and char_cnt % 2 == 1:
                self.sfx.play("blip")
            self.boss_intro_prev_chars = total_progress_key
        elif elapsed < 16200:
            if not self.boss_intro_dialogue_stopped:
                self.boss_intro_dialogue_stopped = True
                self.sfx.stop_boss_dialogue_audio()
        elif elapsed < 19200:
            if not self.boss_intro_last_played:
                self.boss_intro_last_played = True
                self.sfx.play_last_dialogue_audio()
        else:
            self.finish_boss_intro_cutscene(now)

    def update_playing(self, dt_sec, now):
        # Selama cutscene dialog Bos di Level 30, pemain dan bos nge-freeze
        if self.boss_intro_active:
            self.update_boss_intro(now)
            return

        if self.timer_end is not None and now >= self.timer_end:
            self.trigger_gameover(f"Waktu habis di Stage {self.level}!", now)
            return

        self.update_bullets(dt_sec, now)
        if self.explosions:
            self.explosions = [ex for ex in self.explosions if ex.update(dt_sec, now)]
        if self.state != "playing":
            return

        if self.question is None and now >= self.player_next:
            keys = pygame.key.get_pressed()
            d = None
            if keys[self.keybinds["left"]] or keys[pygame.K_LEFT]:
                d = (-1, 0)
            elif keys[self.keybinds["right"]] or keys[pygame.K_RIGHT]:
                d = (1, 0)
            elif keys[self.keybinds["up"]] or keys[pygame.K_UP]:
                d = (0, -1)
            elif keys[self.keybinds["down"]] or keys[pygame.K_DOWN]:
                d = (0, 1)

            if d:
                self.facing = d
                tgt = (self.player.cell[0] + d[0], self.player.cell[1] + d[1])
                side = self.gate_at.get(tgt)
                if side is not None and side not in self.closed:
                    self.player.move_to(tgt, now)
                    self.sfx.play("clear")
                    self.add_score(150 + self.level * 10)
                    self.state = "clear"
                    self.state_until = now + 2000
                    return
                if tgt in self.blockers:
                    # Tetap tidak bisa melewati batu sandi meski sedang invincible
                    self.open_blocker_question(tgt)
                    self.player_next = now + 150
                elif self.is_floor(tgt):
                    step_ms = self.get_player_step_ms()
                    self.player.interval = step_ms
                    self.player.move_to(tgt, now)
                    self.player_next = now + step_ms
                    self.handle_pickup_at(tgt, now)

        if self.chasers and now >= self.wake_at:
            for ch in self.chasers:
                if now < ch.freeze_until or now < ch.next_move:
                    continue
                nxt = self.bfs_next(ch.cell, self.player.cell)
                if nxt is None:
                    nxt = self.bfs_next(ch.cell, self.player.cell, ignore_blockers=True)
                if nxt is not None:
                    ch.move_to(nxt, now)
                ch.next_move = now + self.chase_ms

        if self.boss is not None and self.boss.hp > 0 and now >= self.wake_at:
            if now >= self.boss.freeze_until and now >= self.boss.next_move:
                nxt = self.bfs_next(self.boss.cell, self.player.cell, ignore_blockers=True)
                if nxt is not None:
                    self.boss.move_to(nxt, now)
                self.boss.next_move = now + self.chase_ms

        # Cek tabrakan hanya jika pemain tidak dalam masa kebal sementara (1.5 detik)
        if now >= self.invincible_until:
            for ch in self.chasers:
                if now < ch.freeze_until:
                    continue
                same = ch.cell == self.player.cell
                swap = ch.cell == self.player.prev and ch.prev == self.player.cell
                if same or swap:
                    self.caught(now)
                    return

            if self.boss is not None and self.boss.hp > 0 and now >= self.boss.freeze_until:
                same = self.boss.cell == self.player.cell
                swap = self.boss.cell == self.player.prev and self.boss.prev == self.player.cell
                if same or swap:
                    self.caught(now)
                    return

    def update(self, dt_sec, now):
        self.sfx.sync_audio_state(self.state, self.level, boss_intro_active=self.boss_intro_active)
        if self.state == "playing":
            self.update_playing(dt_sec, now)
        elif self.state == "clear" and now >= self.state_until:
            self.start_level(self.level + 1)
        elif self.state == "failed" and now >= self.state_until:
            if not self.active_gates():
                self.trigger_gameover(f"Semua gerbang tertutup. Kamu sampai Stage {self.level}", now)
            else:
                self.build_stage()
        elif self.state == "boss_victory_anim":
            if self.explosions:
                self.explosions = [ex for ex in self.explosions if ex.update(dt_sec, now)]
            for p in self.victory_particles:
                p[0] += p[2] * dt_sec
                p[1] += p[3] * dt_sec
                p[3] += 180 * dt_sec
            if now - self.victory_anim_start >= 3200:
                self.state = "victory"

    def enter_pause(self, now):
        if self.state == "playing":
            self.pause_started_ms = now
            self.pause_menu_selected = 0
            self.state = "paused"
            self.sfx.play("ui_select")

    def resume_from_pause(self, now):
        if self.pause_started_ms is not None:
            pause_dur = now - self.pause_started_ms
            self.paused_total_ms += pause_dur
            if self.boss_intro_active:
                self.boss_intro_start_ms += pause_dur
            if self.invincible_until > self.pause_started_ms:
                self.invincible_until += pause_dur
            self.pause_started_ms = None
        self.state = "playing"
        self.sfx.play("ui_select")

    def open_settings(self, from_state, now):
        self.return_after_settings = from_state
        self.settings_selected = 0
        self.waiting_rebind = None
        self.state = "settings"
        self.sfx.play("ui_select")

    def close_settings(self, now):
        self.waiting_rebind = None
        self.state = self.return_after_settings
        self.sfx.play("ui_select")

    def activate_main_menu_item(self, idx, now):
        self.sfx.play("ui_select")
        if idx == 0:
            self.name_input = self.player_name
            self.name_error = ""
            self.state = "name_entry"
        elif idx == 1:
            self.open_settings("main_menu", now)
        elif idx == 2:
            self.tutorial_page = 0
            self.return_after_tutorial = "main_menu"
            self.state = "tutorial"
        elif idx == 3:
            self.leaderboard_cache = sort_leaderboard(load_leaderboard())
            self.state = "leaderboard"
        elif idx == 4:
            pygame.quit()
            sys.exit()

    def activate_pause_menu_item(self, idx, now):
        self.sfx.play("ui_select")
        if idx == 0:
            self.resume_from_pause(now)
        elif idx == 1:
            self.paused_total_ms = 0
            self.pause_started_ms = None
            self.boss_intro_active = False
            self.sfx.stop_all_dialogue_audio()
            self.new_game(now)
        elif idx == 2:
            self.open_settings("paused", now)
        elif idx == 3:
            self.pause_started_ms = None
            self.boss_intro_active = False
            self.sfx.stop_all_dialogue_audio()
            self.state = "main_menu"
        elif idx == 4:
            pygame.quit()
            sys.exit()

    def handle_events(self, now):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if e.type == pygame.VIDEORESIZE and not self.fullscreen:
                w = max(640, e.w)
                h = max(420, e.h)
                self.window_size = (w, h)
                self.display_surface = pygame.display.set_mode((w, h), pygame.RESIZABLE)
                self.update_view_rect()
                continue

            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_F11 or (
                    e.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and (e.mod & pygame.KMOD_ALT)
                ):
                    self.toggle_fullscreen(now)
                    continue

            if self.state == "main_menu":
                if e.type == pygame.MOUSEMOTION:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.main_menu_selected = idx
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.main_menu_selected = idx
                            self.activate_main_menu_item(idx, now)
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_UP, pygame.K_w):
                        self.main_menu_selected = (self.main_menu_selected - 1) % 5
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_DOWN, pygame.K_s):
                        self.main_menu_selected = (self.main_menu_selected + 1) % 5
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.activate_main_menu_item(self.main_menu_selected, now)
                continue

            if self.state == "settings":
                total_rows = 2 + len(KEYBIND_LABELS) + 2
                if self.waiting_rebind is not None:
                    if e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_ESCAPE:
                            self.waiting_rebind = None
                            self.sfx.play("ui_move")
                        else:
                            self.keybinds[self.waiting_rebind] = e.key
                            self.waiting_rebind = None
                            self.sfx.play("ui_select")
                    continue

                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.settings_selected = idx
                            if idx == 0:
                                rel_x = max(0.0, min(1.0, (pos[0] - rect.x) / max(1, rect.width)))
                                self.sfx.sfx_volume = round(rel_x, 2)
                                self.sfx.apply_volumes()
                                self.sfx.play("ui_select")
                            elif idx == 1:
                                rel_x = max(0.0, min(1.0, (pos[0] - rect.x) / max(1, rect.width)))
                                self.sfx.bgm_volume = round(rel_x, 2)
                                self.sfx.apply_volumes()
                            elif 2 <= idx < 2 + len(KEYBIND_LABELS):
                                self.waiting_rebind = KEYBIND_LABELS[idx - 2][0]
                                self.sfx.play("ui_select")
                            elif idx == 2 + len(KEYBIND_LABELS):
                                self.keybinds = dict(DEFAULT_KEYBINDS)
                                self.sfx.play("ui_select")
                            else:
                                self.close_settings(now)
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        self.close_settings(now)
                    elif e.key == pygame.K_UP:
                        self.settings_selected = (self.settings_selected - 1) % total_rows
                        self.sfx.play("ui_move")
                    elif e.key == pygame.K_DOWN:
                        self.settings_selected = (self.settings_selected + 1) % total_rows
                        self.sfx.play("ui_move")
                    elif e.key == pygame.K_LEFT:
                        if self.settings_selected == 0:
                            self.sfx.sfx_volume = max(0.0, round(self.sfx.sfx_volume - 0.05, 2))
                            self.sfx.apply_volumes()
                            self.sfx.play("ui_move")
                        elif self.settings_selected == 1:
                            self.sfx.bgm_volume = max(0.0, round(self.sfx.bgm_volume - 0.05, 2))
                            self.sfx.apply_volumes()
                    elif e.key == pygame.K_RIGHT:
                        if self.settings_selected == 0:
                            self.sfx.sfx_volume = min(1.0, round(self.sfx.sfx_volume + 0.05, 2))
                            self.sfx.apply_volumes()
                            self.sfx.play("ui_move")
                        elif self.settings_selected == 1:
                            self.sfx.bgm_volume = min(1.0, round(self.sfx.bgm_volume + 0.05, 2))
                            self.sfx.apply_volumes()
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if 2 <= self.settings_selected < 2 + len(KEYBIND_LABELS):
                            self.waiting_rebind = KEYBIND_LABELS[self.settings_selected - 2][0]
                            self.sfx.play("ui_select")
                        elif self.settings_selected == 2 + len(KEYBIND_LABELS):
                            self.keybinds = dict(DEFAULT_KEYBINDS)
                            self.sfx.play("ui_select")
                        elif self.settings_selected == total_rows - 1:
                            self.close_settings(now)
                continue

            if self.state == "name_entry":
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if self.validate_and_set_name(self.name_input):
                            self.diff_selected = 1
                            self.state = "difficulty"
                            self.sfx.play("ui_select")
                    elif e.key == pygame.K_ESCAPE:
                        self.state = "main_menu"
                        self.sfx.play("ui_move")
                    elif e.key == pygame.K_BACKSPACE:
                        self.name_input = self.name_input[:-1]
                        self.name_error = ""
                    else:
                        ch = e.unicode
                        if ch and ch.isprintable() and len(self.name_input) < 14:
                            if re.match(r"^[A-Za-z0-9 _-]$", ch):
                                self.name_input += ch
                                self.name_error = ""
                continue

            if self.state == "difficulty":
                diff_keys = ["normal", "hard", "very_hard"]
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.diff_selected = idx
                            self.difficulty = diff_keys[idx]
                            self.lore_page = 0
                            self.state = "lore"
                            self.sfx.play("ui_select")
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        self.state = "name_entry"
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_LEFT, pygame.K_UP, pygame.K_a, pygame.K_w):
                        self.diff_selected = (self.diff_selected - 1) % 3
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_d, pygame.K_s):
                        self.diff_selected = (self.diff_selected + 1) % 3
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.difficulty = diff_keys[self.diff_selected]
                        self.lore_page = 0
                        self.state = "lore"
                        self.sfx.play("ui_select")
                continue

            if self.state == "lore":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            if idx == 0 and self.lore_page > 0:
                                self.lore_page -= 1
                                self.sfx.play("ui_move")
                            elif idx == 1:
                                if self.lore_page < len(LORE_PAGES) - 1:
                                    self.lore_page += 1
                                    self.sfx.play("ui_move")
                                else:
                                    self.tutorial_page = 0
                                    self.return_after_tutorial = "start_game"
                                    self.state = "tutorial"
                                    self.sfx.play("ui_select")
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_RIGHT):
                        if self.lore_page < len(LORE_PAGES) - 1:
                            self.lore_page += 1
                            self.sfx.play("ui_move")
                        else:
                            self.tutorial_page = 0
                            self.return_after_tutorial = "start_game"
                            self.state = "tutorial"
                            self.sfx.play("ui_select")
                    elif e.key == pygame.K_LEFT and self.lore_page > 0:
                        self.lore_page -= 1
                        self.sfx.play("ui_move")
                    elif e.key == pygame.K_ESCAPE:
                        self.state = "difficulty"
                        self.sfx.play("ui_move")
                continue

            if self.state == "tutorial":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            if idx == 0 and self.tutorial_page > 0:
                                self.tutorial_page -= 1
                                self.sfx.play("ui_move")
                            elif idx == 1:
                                if self.tutorial_page < 1:
                                    self.tutorial_page += 1
                                    self.sfx.play("ui_move")
                                elif self.return_after_tutorial == "start_game":
                                    self.new_game(now)
                                    self.sfx.play("ui_select")
                                else:
                                    self.state = "main_menu"
                                    self.sfx.play("ui_select")
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_RIGHT):
                        if self.tutorial_page < 1:
                            self.tutorial_page += 1
                            self.sfx.play("ui_move")
                        elif self.return_after_tutorial == "start_game":
                            self.new_game(now)
                            self.sfx.play("ui_select")
                        else:
                            self.state = "main_menu"
                            self.sfx.play("ui_select")
                    elif e.key == pygame.K_LEFT and self.tutorial_page > 0:
                        self.tutorial_page -= 1
                        self.sfx.play("ui_move")
                    elif e.key == pygame.K_ESCAPE:
                        if self.return_after_tutorial == "start_game":
                            self.state = "lore"
                        else:
                            self.state = "main_menu"
                        self.sfx.play("ui_move")
                continue

            if self.state == "paused":
                if e.type == pygame.MOUSEMOTION:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.pause_menu_selected = idx
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.ui_rects):
                        if rect.collidepoint(pos):
                            self.pause_menu_selected = idx
                            self.activate_pause_menu_item(idx, now)
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE or e.key == self.keybinds["pause"]:
                        self.resume_from_pause(now)
                    elif e.key in (pygame.K_UP, pygame.K_w):
                        self.pause_menu_selected = (self.pause_menu_selected - 1) % 5
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_DOWN, pygame.K_s):
                        self.pause_menu_selected = (self.pause_menu_selected + 1) % 5
                        self.sfx.play("ui_move")
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.activate_pause_menu_item(self.pause_menu_selected, now)
                continue

            if self.state == "leaderboard":
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_l):
                    self.state = "main_menu"
                    self.sfx.play("ui_move")
                continue

            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.state == "playing" and not self.boss_intro_active and self.question is not None:
                    click_pos = self.map_mouse_pos(e.pos)
                    for idx, rect in enumerate(self.option_rects):
                        if rect.collidepoint(click_pos):
                            self.question["selected"] = idx
                            self.submit_choice(idx, now)
                            break
                    for rect in self.ui_rects:
                        if rect.collidepoint(click_pos):
                            self.use_hint(now)
                            break

            if e.type != pygame.KEYDOWN:
                continue

            enter = e.key in (pygame.K_RETURN, pygame.K_KP_ENTER)

            if self.state in ("gameover", "victory"):
                if enter:
                    self.new_game(now)
                    self.sfx.play("ui_select")
                elif e.key == pygame.K_l:
                    self.leaderboard_cache = sort_leaderboard(load_leaderboard())
                    self.state = "leaderboard"
                elif e.key == pygame.K_m:
                    self.state = "main_menu"
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            elif self.state == "playing":
                if self.boss_intro_active:
                    if e.key == self.keybinds["pause"] or e.key == pygame.K_p:
                        self.enter_pause(now)
                    continue

                if self.question is not None:
                    if e.key == pygame.K_ESCAPE:
                        self.question = None
                        self.pending_ammo_cell = None
                        self.option_rects = []
                    elif e.key == self.keybinds["hint"]:
                        self.use_hint(now)
                    elif e.key in (pygame.K_a, pygame.K_1):
                        self.submit_choice(0, now)
                    elif e.key in (pygame.K_b, pygame.K_2):
                        self.submit_choice(1, now)
                    elif e.key in (pygame.K_c, pygame.K_3):
                        self.submit_choice(2, now)
                    elif e.key in (pygame.K_d, pygame.K_4):
                        self.submit_choice(3, now)
                    elif e.key in (pygame.K_LEFT, pygame.K_UP):
                        self.question["selected"] = (self.question["selected"] - 1) % 4
                    elif e.key in (pygame.K_RIGHT, pygame.K_DOWN):
                        self.question["selected"] = (self.question["selected"] + 1) % 4
                    elif enter:
                        self.submit_choice(self.question["selected"], now)
                else:
                    if e.key == self.keybinds["shoot"]:
                        self.fire_bullet(now)
                    elif e.key == self.keybinds["hint"]:
                        self.use_hint(now)
                    elif e.key == self.keybinds["pause"] or e.key == pygame.K_p:
                        self.enter_pause(now)

    def draw_dungeon_backdrop(self):
        self.screen.fill(PAL_VOID)
        brick_w, brick_h = 64, 32
        for row in range(0, SCREEN_H + brick_h, brick_h):
            off = (row // brick_h % 2) * (brick_w // 2)
            for col in range(-brick_w, SCREEN_W + brick_w, brick_w):
                rect = pygame.Rect(col + off, row, brick_w - 2, brick_h - 2)
                shade = PAL_ABYSS if ((col + row) // 32) % 2 == 0 else (26, 19, 30)
                pygame.draw.rect(self.screen, shade, rect)
        pygame.draw.rect(self.screen, PAL_STONE_DARK, (18, 18, SCREEN_W - 36, SCREEN_H - 36), 3, border_radius=12)

    def draw_stone_panel(self, rect, border_col=PAL_PARCHMENT, fill_col=PAL_ABYSS):
        pygame.draw.rect(self.screen, fill_col, rect, border_radius=12)
        pygame.draw.rect(self.screen, PAL_STONE_MID, rect.inflate(-8, -8), 2, border_radius=10)
        pygame.draw.rect(self.screen, border_col, rect, 3, border_radius=12)
        for cx, cy in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            pygame.draw.rect(self.screen, GOLD, (cx - 5, cy - 5, 10, 10))
            pygame.draw.rect(self.screen, PAL_VOID, (cx - 5, cy - 5, 10, 10), 2)

    def draw_player(self, surf, cx, cy, now=None):
        t_ms = now if now is not None else pygame.time.get_ticks()
        is_invincible = t_ms < self.invincible_until
        # Berkedap-kedip saat kebal sesaat (1.5 detik) setelah terkena serangan
        blink_hide = is_invincible and ((t_ms // 85) % 2 == 1)

        diam = self.T * 0.92
        if not blink_hide:
            sprite = self.get_avatar_sprite("player", diam)
            if sprite is not None:
                rect = sprite.get_rect(center=(round(cx), round(cy)))
                surf.blit(sprite, rect)
            else:
                u = self.T / 40
                circle(surf, CYAN, (cx, cy), max(5, 14 * u))

            if self.level >= BULLET_START_LEVEL and self.ammo > 0:
                fx = cx + self.facing[0] * (self.T * 0.44)
                fy = cy + self.facing[1] * (self.T * 0.44)
                circle(surf, GOLD, (fx, fy), max(2, self.T * 0.12))
        else:
            # Aura tipis saat frame kedip agar posisi tetap terbaca pemain
            circle(surf, CYAN, (cx, cy), max(6, diam * 0.48), 2)

        if self.level == MAX_LEVEL:
            bob = 5.0 * math.sin(t_ms / 160.0)
            top_y = cy - diam * 0.58 - 7 + bob
            head_h = max(15.0, self.T * 0.58)
            head_w = max(13.0, self.T * 0.48)
            stem_h = max(11.0, self.T * 0.38)
            stem_w = max(6.0, self.T * 0.20)

            pygame.draw.rect(
                surf,
                CYAN,
                (
                    round(cx - stem_w / 2),
                    round(top_y - head_h - stem_h + 2),
                    round(stem_w),
                    round(stem_h),
                ),
            )
            pygame.draw.rect(
                surf,
                WHITE,
                (
                    round(cx - stem_w / 2),
                    round(top_y - head_h - stem_h + 2),
                    round(stem_w),
                    round(stem_h),
                ),
                1,
            )
            arrow_pts = [
                (round(cx), round(top_y)),
                (round(cx - head_w), round(top_y - head_h)),
                (round(cx + head_w), round(top_y - head_h)),
            ]
            pygame.draw.polygon(surf, GOLD, arrow_pts)
            pygame.draw.polygon(surf, WHITE, arrow_pts, 2)

    def draw_chaser(self, surf, cx, cy, variant_idx=0, stunned=False):
        sprite = self.get_avatar_sprite("chaser", self.T * 0.92, variant_idx=variant_idx)
        if sprite is not None:
            rect = sprite.get_rect(center=(round(cx), round(cy)))
            surf.blit(sprite, rect)
        else:
            u = self.T / 40
            cols = [RED, ORANGE, PURPLE]
            circle(surf, cols[variant_idx % 3], (cx, cy), max(5, 14 * u))

        if stunned:
            circle(surf, CYAN, (cx, cy), max(6, self.T * 0.48), 2)

    def draw_boss(self, surf, cx, cy, now):
        diam = self.T * 1.15
        sprite = self.get_avatar_sprite("boss", diam)
        if sprite is not None:
            rect = sprite.get_rect(center=(round(cx), round(cy)))
            surf.blit(sprite, rect)
        else:
            circle(surf, RED, (cx, cy), max(8, diam * 0.45))
            circle(surf, GOLD, (cx, cy), max(8, diam * 0.45), 3)

        if now < self.boss.hit_flash_until:
            circle(surf, WHITE, (cx, cy), max(8, diam * 0.50), 3)

        bar_w = max(36, int(self.T * 1.4))
        bar_h = 6
        bx = round(cx - bar_w // 2)
        by = round(cy - diam * 0.62 - 6)
        pygame.draw.rect(surf, PAL_VOID, (bx, by, bar_w, bar_h))
        fill_w = int(bar_w * (max(0, self.boss.hp) / self.boss.max_hp))
        pygame.draw.rect(surf, RED, (bx, by, fill_w, bar_h))
        pygame.draw.rect(surf, GOLD, (bx, by, bar_w, bar_h), 1)

    def draw_ammo_pickup(self, surf, cell, now):
        cx, cy = self.cell_center(cell)
        bob = math.sin(now / 190.0 + (cell[0] + cell[1]) * 0.7) * (self.T * 0.08)
        pulse = 1.0 + 0.14 * math.sin(now / 180.0)
        glow_r = max(5, self.T * 0.30 * pulse)
        circle(surf, PAL_STONE_MID, (cx, cy + self.T * 0.24), glow_r * 0.85)
        circle(surf, (45, 110, 130), (cx, cy), glow_r, 1)

        spr = self.get_bullet_sprite(self.T * 0.78, angle_deg=0)
        rect = spr.get_rect(center=(round(cx), round(cy + bob)))
        surf.blit(spr, rect)

    def draw_bullets(self, surf):
        for b in self.bullets:
            if len(b.trail) >= 2:
                pts = [self.cell_center((tx - 0.5, ty - 0.5)) for tx, ty in b.trail]
                pygame.draw.lines(surf, GOLD, False, pts, max(2, self.T // 11))
            cx, cy = self.cell_center((b.x - 0.5, b.y - 0.5))
            if b.dx == 1:
                ang = -90
            elif b.dx == -1:
                ang = 90
            elif b.dy == 1:
                ang = 180
            else:
                ang = 0
            spr = self.get_bullet_sprite(self.T * 0.68, angle_deg=ang)
            rect = spr.get_rect(center=(round(cx), round(cy)))
            surf.blit(spr, rect)

    def draw_explosions(self, surf, now):
        for ex in self.explosions:
            progress = min(1.0, max(0.0, (now - ex.start_ms) / max(1, ex.duration_ms)))
            cx, cy = self.cell_center((ex.cx - 0.5, ex.cy - 0.5))

            if progress < 0.35:
                core_sz = max(4, round(self.T * (0.75 - progress * 1.4) * ex.scale))
                core_rect = pygame.Rect(
                    round(cx - core_sz // 2),
                    round(cy - core_sz // 2),
                    core_sz,
                    core_sz,
                )
                pygame.draw.rect(surf, WHITE if progress < 0.16 else GOLD, core_rect)

            if progress < 0.75:
                ring_half = round(self.T * (0.18 + progress * 0.95) * ex.scale)
                ring_rect = pygame.Rect(
                    round(cx - ring_half),
                    round(cy - ring_half),
                    ring_half * 2,
                    ring_half * 2,
                )
                ring_col = GOLD if progress < 0.4 else ORANGE
                pygame.draw.rect(surf, ring_col, ring_rect, max(1, round(2 * (1.0 - progress))))

            shrink = max(0.2, 1.0 - progress * 0.85)
            for ox_c, oy_c, _, _, base_sz, col in ex.blocks:
                px = round(cx + ox_c * self.T)
                py = round(cy + oy_c * self.T)
                sz = max(2, round(base_sz * (self.T / 32.0) * shrink))
                px = (px // 2) * 2
                py = (py // 2) * 2
                blk_rect = pygame.Rect(px - sz // 2, py - sz // 2, sz, sz)
                pygame.draw.rect(surf, col, blk_rect)

    def draw_heart(self, surf, cx, cy, size, broken=False):
        s = size / 14.0
        pts = [
            (cx, cy + 12 * s),
            (cx - 13 * s, cy + 1 * s),
            (cx - 14 * s, cy - 6 * s),
            (cx - 8 * s, cy - 12 * s),
            (cx - 2 * s, cy - 10 * s),
            (cx, cy - 6 * s),
            (cx + 2 * s, cy - 10 * s),
            (cx + 8 * s, cy - 12 * s),
            (cx + 14 * s, cy - 6 * s),
            (cx + 13 * s, cy + 1 * s),
        ]
        if not broken:
            pygame.draw.polygon(surf, RED, pts)
            pygame.draw.polygon(surf, PAL_PARCHMENT, pts, 2)
        else:
            pygame.draw.polygon(surf, DARK_RED, pts)
            pygame.draw.polygon(surf, PAL_STONE_MID, pts, 1)

    def draw_gate(self, surf, side, cell, closed, now):
        rect = self.cell_rect(cell)
        if closed:
            pygame.draw.rect(surf, DARK_RED, rect)
            pygame.draw.line(surf, RED, rect.topleft, rect.bottomright, 3)
            pygame.draw.line(surf, RED, rect.topright, rect.bottomleft, 3)
        else:
            glow = int(30 + 25 * math.sin(now / 250))
            pygame.draw.rect(surf, (35, 110 + glow, 75), rect)
            pygame.draw.rect(surf, GOLD, rect, max(2, rect.w // 10))

    def draw_blocker(self, surf, cell, now, near):
        pad = -2 if self.T < 22 else -4
        rect = self.cell_rect(cell).inflate(pad, pad)
        pygame.draw.rect(surf, PAL_STONE_MID, rect, border_radius=4)
        pygame.draw.rect(surf, PAL_PARCHMENT, rect, max(1, self.T // 12), border_radius=4)
        col = GOLD if (not near or (now // 250) % 2) else WHITE
        fnt = self.f_tiny if self.T < 22 else self.f_mid
        t = fnt.render("?", True, col)
        surf.blit(t, t.get_rect(center=rect.center))

    def text(self, s, font, color, **anchor):
        img = font.render(s, True, color)
        rect = img.get_rect(**anchor)
        self.screen.blit(img, rect)
        return rect

    def wrap_text_lines(self, text_str, font, max_width):
        words = text_str.split(" ")
        lines = []
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if font.size(test)[0] <= max_width:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def draw_undertale_boss_dialogue(self, now):
        elapsed = now - self.boss_intro_start_ms
        # Kotak dialog bergaya Undertale di tengah agak ke bawah
        box_w, box_h = 920, 175
        box_x = (SCREEN_W - box_w) // 2
        box_y = SCREEN_H - box_h - 65

        # Jika masuk fase teriakan terakhir (16.2s - 19.2s), getarkan kotak dialog
        shake_x, shake_y = 0, 0
        is_shout_phase = elapsed >= 16200
        if is_shout_phase:
            shake_x = random.randint(-5, 5)
            shake_y = random.randint(-4, 4)

        rect = pygame.Rect(box_x + shake_x, box_y + shake_y, box_w, box_h)

        # Bingkai hitam pekat dengan border putih tebal khas Undertale
        pygame.draw.rect(self.screen, (0, 0, 0), rect)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 6)
        pygame.draw.rect(self.screen, (40, 40, 40), rect.inflate(-10, -10), 2)

        # Potret wajah Panglima Boss di sisi kiri kotak dialog
        portrait_size = 116
        portrait_rect = pygame.Rect(rect.x + 22, rect.y + (box_h - portrait_size) // 2, portrait_size, portrait_size)
        pygame.draw.rect(self.screen, (15, 12, 18), portrait_rect)
        pygame.draw.rect(self.screen, GOLD if not is_shout_phase else RED, portrait_rect, 3)

        boss_raw = self.boss_raw_img if self.boss_raw_img is not None else (
            self.chaser_raw_imgs[0] if self.chaser_raw_imgs else None
        )
        if boss_raw is not None:
            iw, ih = boss_raw.get_size()
            side = min(iw, ih)
            crop = boss_raw.subsurface(pygame.Rect((iw - side) // 2, (ih - side) // 2, side, side))
            scaled = pygame.transform.smoothscale(crop, (portrait_size - 6, portrait_size - 6))
            self.screen.blit(scaled, (portrait_rect.x + 3, portrait_rect.y + 3))
        else:
            circle(self.screen, RED, portrait_rect.center, 42)

        # Nama pembicara di atas teks
        spk_col = RED if is_shout_phase else GOLD
        self.text("PANGLIMA TERTINGGI RONGAWI", self.f_tiny, spk_col, topleft=(portrait_rect.right + 22, rect.y + 18))

        text_area_x = portrait_rect.right + 22
        text_area_w = rect.right - text_area_x - 24

        if elapsed < 15000:
            line_slot_ms = 15000.0 / len(self.boss_intro_lines)
            idx = min(len(self.boss_intro_lines) - 1, int(elapsed // line_slot_ms))
            local_t = elapsed - idx * line_slot_ms
            full_line = self.boss_intro_lines[idx]
            type_dur = line_slot_ms * 0.36
            if local_t >= type_dur:
                shown = full_line
            else:
                n_ch = max(1, int((local_t / max(1.0, type_dur)) * len(full_line)))
                shown = full_line[:n_ch]

            wrapped = self.wrap_text_lines("* " + shown, self.f_dialogue, text_area_w)
            for li, line_str in enumerate(wrapped):
                self.text(line_str, self.f_dialogue, (255, 255, 255), topleft=(text_area_x, rect.y + 48 + li * 32))
        elif elapsed < 16200:
            # Jeda hening sesaat setelah musik BossDialogue berhenti
            self.text("* ...", self.f_dialogue, TEXT_MUTED, topleft=(text_area_x, rect.y + 54))
        else:
            # Teriakan akhir dengan audio LastDialogue
            wrapped = self.wrap_text_lines("* " + self.boss_intro_shout, self.f_dialogue_shout, text_area_w)
            for li, line_str in enumerate(wrapped):
                self.text(line_str, self.f_dialogue_shout, RED, topleft=(text_area_x, rect.y + 52 + li * 36))

    def draw_hud(self, now):
        pygame.draw.rect(self.screen, PAL_ABYSS, (0, 0, SCREEN_W, HUD_H))
        pygame.draw.line(self.screen, PAL_PARCHMENT, (0, HUD_H - 1), (SCREEN_W, HUD_H - 1), 2)

        diff_lbl = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])["label"]
        # Tidak ada tulisan "stage bonus" pada stage normal termasuk level 29
        lv_tag = f"STAGE {self.level}/{MAX_LEVEL} [{diff_lbl}]"
        if self.level == MAX_LEVEL:
            lv_tag += " [BOS]"
        elif is_boss_math_level(self.level):
            lv_tag += " [UJIAN]"
        self.text(lv_tag, self.f_mid, GOLD, topleft=(14, 10))
        self.text(f"SKOR: {self.score}", self.f_tiny, WHITE, topleft=(14, 40))

        spacing = 24 if self.max_lives > 5 else 30
        heart_sz = 10 if self.max_lives > 5 else 12
        center_x = SCREEN_W // 2 - 30
        start_x = center_x - ((self.max_lives - 1) * spacing) // 2

        flash = now < self.flash_until
        for i, alive in enumerate(self.lives):
            cx = start_x + i * spacing
            cy = 22
            if alive:
                self.draw_heart(self.screen, cx, cy, heart_sz, broken=False)
            else:
                if flash and i == max(j for j, a in enumerate(self.lives) if not a):
                    circle(self.screen, DARK_RED, (cx, cy), heart_sz + 3)
                self.draw_heart(self.screen, cx, cy, heart_sz, broken=True)

        sub_parts = []
        shoot_k = pygame.key.name(self.keybinds["shoot"]).upper()
        hint_k = pygame.key.name(self.keybinds["hint"]).upper()
        if self.level >= BULLET_START_LEVEL and (not is_boss_math_level(self.level) or self.level == MAX_LEVEL):
            sub_parts.append(f"PELURU: {self.ammo}/{MAX_BULLETS} [{shoot_k}]")
        if self.level >= HINT_START_LEVEL:
            if self.alive_lives_count() > 1:
                sub_parts.append(f"HINT [{hint_k}]: -1 NYAWA")
            else:
                sub_parts.append("HINT: TERKUNCI (1 NYAWA)")
        if self.level == MAX_LEVEL and self.boss is not None:
            sub_parts.append(f"HP BOS: {self.boss.hp}/{self.boss.max_hp}")
        else:
            sub_parts.append(f"GERBANG: {len(self.active_gates())}/{len(self.sides)}")
        self.text("   |   ".join(sub_parts), self.f_tiny, CYAN, center=(center_x, 48))

        elapsed_str = format_duration_ms(self.get_run_elapsed_ms(now))
        pause_k = pygame.key.name(self.keybinds["pause"]).upper()
        self.text(f"PEJUANG: {self.player_name}", self.f_tiny, GREEN, topright=(SCREEN_W - 14, 10))
        self.text(f"TOTAL WAKTU: {elapsed_str}", self.f_tiny, WHITE, topright=(SCREEN_W - 14, 29))

        if self.timer_end is not None:
            rem_sec = math.ceil(max(0, self.timer_end - now) / 1000)
            mm, ss = divmod(rem_sec, 60)
            t_col = RED if rem_sec <= 30 else ORANGE
            self.text(f"SISA WAKTU: {mm:02d}:{ss:02d}  |  [{pause_k}] Pause", self.f_tiny, t_col, topright=(SCREEN_W - 14, 47))
        else:
            self.text(f"[{pause_k}] Menu Pause", self.f_tiny, TEXT_MUTED, topright=(SCREEN_W - 14, 47))

    def draw_world(self, now):
        s = self.screen
        s.blit(self.maze_surf, (self.ox, self.oy))

        if len(self.hint_path) >= 2:
            pts = [self.cell_center(c) for c in self.hint_path]
            pygame.draw.lines(s, GOLD, False, pts, max(3, self.T // 7))
            circle(s, GREEN, pts[-1], max(4, self.T * 0.24))

        for side, cell in self.gates.items():
            self.draw_gate(s, side, cell, side in self.closed, now)

        for cell in self.blockers:
            near = abs(cell[0] - self.player.cell[0]) + abs(cell[1] - self.player.cell[1]) == 1
            self.draw_blocker(s, cell, now, near)

        for cell in self.ammo_pickups:
            self.draw_ammo_pickup(s, cell, now)

        for ch in self.chasers:
            stunned = now < ch.freeze_until
            if stunned and (now // 140) % 2:
                continue
            cx, cy = self.cell_center(ch.draw_pos(now))
            self.draw_chaser(s, cx, cy, variant_idx=ch.sprite_idx, stunned=stunned)

        if self.boss is not None and self.boss.hp > 0:
            bx, by = self.cell_center(self.boss.draw_pos(now))
            self.draw_boss(s, bx, by, now)

        self.draw_bullets(s)
        self.draw_explosions(s, now)

        cx, cy = self.cell_center(self.player.draw_pos(now))
        self.draw_player(s, cx, cy, now)

    def draw_question(self):
        qd = self.question
        w, h = 800, 275
        x, y = (SCREEN_W - w) // 2, SCREEN_H - h - 14
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((7, 6, 7, 246))
        self.screen.blit(panel, (x, y))
        border_col = CYAN if (is_boss_math_level(self.level) or qd["mode"] == "ammo") else GOLD
        pygame.draw.rect(self.screen, border_col, (x, y, w, h), 3, border_radius=10)

        if qd["mode"] == "ammo":
            header = "SEGEL AMUNISI SUCI! Jawab soal Kalkulus untuk mengambil peluru:"
        elif is_boss_math_level(self.level):
            header = "UJIAN LIMIT & TURUNAN! Pilih jawaban:"
        else:
            header = "JALAN TERBLOKIR! Pilih jawaban:"

        self.text(header, self.f_small, border_col, midtop=(x + w // 2, y + 10))
        self.text(qd["text"], self.f_mid, WHITE, midtop=(x + w // 2, y + 36))

        labels = ["A", "B", "C", "D"]
        self.option_rects = []
        btn_w, btn_h = 360, 44
        gap_x, gap_y = 24, 12
        start_x = x + (w - (btn_w * 2 + gap_x)) // 2
        start_y = y + 76

        for idx in range(4):
            col_i = idx % 2
            row_i = idx // 2
            bx = start_x + col_i * (btn_w + gap_x)
            by = start_y + row_i * (btn_h + gap_y)
            rect = pygame.Rect(bx, by, btn_w, btn_h)
            self.option_rects.append(rect)

            is_sel = (idx == qd["selected"])
            bg_col = PAL_STONE_MID if is_sel else PAL_ABYSS
            bd_col = GOLD if is_sel else PAL_PARCHMENT
            pygame.draw.rect(self.screen, bg_col, rect, border_radius=7)
            pygame.draw.rect(self.screen, bd_col, rect, 2, border_radius=7)

            opt_txt = f"{labels[idx]}.  {qd['options'][idx]}"
            self.text(opt_txt, self.f_small, WHITE, midleft=(bx + 14, rect.centery))

        self.ui_rects = []
        if self.level >= HINT_START_LEVEL:
            hint_k = pygame.key.name(self.keybinds["hint"]).upper()
            h_rect = pygame.Rect(x + w // 2 - 190, y + 190, 380, 32)
            self.ui_rects.append(h_rect)
            can_hint = self.alive_lives_count() > 1 and not qd.get("hint_used")
            h_bg = PAL_STONE_DARK if can_hint else PAL_ABYSS
            h_bd = GOLD if can_hint else TEXT_MUTED
            pygame.draw.rect(self.screen, h_bg, h_rect, border_radius=6)
            pygame.draw.rect(self.screen, h_bd, h_rect, 2, border_radius=6)
            if qd.get("hint_used"):
                lbl = "PETUNJUK AKTIF"
            elif self.alive_lives_count() <= 1:
                lbl = "HINT TERKUNCI (NYAWA TINGGAL 1)"
            else:
                lbl = f"GUNAKAN HINT [{hint_k}] (KORBANKAN 1 NYAWA)"
            self.text(lbl, self.f_tiny, h_bd, center=h_rect.center)

        if qd.get("hint_used") and qd.get("hint"):
            self.text(f"HINT: {qd['hint']}", self.f_tiny, GREEN, midbottom=(x + w // 2, y + h - 26))
        elif qd["msg"]:
            self.text(qd["msg"], self.f_small, RED, midbottom=(x + w // 2, y + h - 26))

        self.text("Tekan A/B/C/D atau 1-4 atau Klik untuk menjawab   |   Esc = batal",
                  self.f_tiny, TEXT_MUTED, midbottom=(x + w // 2, y + h - 8))

    def draw_main_menu(self, now):
        self.draw_dungeon_backdrop()
        self.text("ESCAPE FROM RONGAWI EMPIRE", self.f_title, GOLD, center=(SCREEN_W // 2, 105))
        self.text("BENTENG LABIRIN BAWAH TANAH — ARSIP PELARIAN 1842", self.f_small, CYAN, center=(SCREEN_W // 2, 152))

        self.T = 66
        prev_y = 245
        self.draw_player(self.screen, SCREEN_W // 2 - 220, prev_y)
        self.text("Pejuang", self.f_tiny, CYAN, center=(SCREEN_W // 2 - 220, prev_y + 44))

        for v in range(3):
            px = SCREEN_W // 2 - 95 + v * 75
            self.draw_chaser(self.screen, px, prev_y, variant_idx=v)
            self.text(f"Pengejar {v + 1}", self.f_tiny, RED, center=(px, prev_y + 44))

        boss_x = SCREEN_W // 2 + 190
        boss_diam = self.T * 1.12
        boss_sprite = self.get_avatar_sprite("boss", boss_diam)
        if boss_sprite is not None:
            brect = boss_sprite.get_rect(center=(boss_x, prev_y))
            self.screen.blit(boss_sprite, brect)
        else:
            circle(self.screen, RED, (boss_x, prev_y), max(8, boss_diam * 0.45))
            circle(self.screen, GOLD, (boss_x, prev_y), max(8, boss_diam * 0.45), 3)
        self.text("Panglima Bos", self.f_tiny, GOLD, center=(boss_x, prev_y + 44))

        menu_items = [
            "MULAI GAME BARU",
            "PENGATURAN",
            "TUTORIAL",
            "PAPAN PERINGKAT",
            "KELUAR DARI GAME",
        ]
        self.ui_rects = []
        btn_w, btn_h = 380, 52
        start_y = 340
        for idx, label in enumerate(menu_items):
            rect = pygame.Rect(SCREEN_W // 2 - btn_w // 2, start_y + idx * 66, btn_w, btn_h)
            self.ui_rects.append(rect)
            sel = (idx == self.main_menu_selected)
            fill = PAL_STONE_MID if sel else PAL_ABYSS
            border = GOLD if sel else PAL_PARCHMENT
            pygame.draw.rect(self.screen, fill, rect, border_radius=10)
            pygame.draw.rect(self.screen, border, rect, 3 if sel else 2, border_radius=10)
            prefix = "▶  " if sel else ""
            self.text(prefix + label, self.f_mid, GOLD if sel else WHITE, center=rect.center)

        self.text("Gunakan Panah Atas/Bawah & ENTER atau Klik Mouse   |   [F11] Fullscreen",
                  self.f_small, TEXT_MUTED, center=(SCREEN_W // 2, SCREEN_H - 42))

    def draw_settings_screen(self):
        self.draw_dungeon_backdrop()
        panel = pygame.Rect(160, 55, SCREEN_W - 320, SCREEN_H - 110)
        self.draw_stone_panel(panel, GOLD, PAL_ABYSS)

        self.text("PENGATURAN DUNGEON & KONTROL", self.f_big, GOLD, center=(SCREEN_W // 2, 100))
        self.ui_rects = []

        sfx_rect = pygame.Rect(SCREEN_W // 2 - 40, 150, 320, 26)
        self.ui_rects.append(sfx_rect)
        sel0 = (self.settings_selected == 0)
        self.text("Volume Efek Suara (SFX)", self.f_small, GOLD if sel0 else WHITE, midleft=(230, sfx_rect.centery))
        pygame.draw.rect(self.screen, PAL_VOID, sfx_rect, border_radius=6)
        pygame.draw.rect(self.screen, PAL_STONE_MID, (sfx_rect.x, sfx_rect.y, int(sfx_rect.w * self.sfx.sfx_volume), sfx_rect.h), border_radius=6)
        pygame.draw.rect(self.screen, GOLD if sel0 else PAL_PARCHMENT, sfx_rect, 2, border_radius=6)
        self.text(f"{int(self.sfx.sfx_volume * 100)}%", self.f_tiny, CYAN, midleft=(sfx_rect.right + 16, sfx_rect.centery))

        bgm_rect = pygame.Rect(SCREEN_W // 2 - 40, 195, 320, 26)
        self.ui_rects.append(bgm_rect)
        sel1 = (self.settings_selected == 1)
        self.text("Volume Musik Latar (BGM)", self.f_small, GOLD if sel1 else WHITE, midleft=(230, bgm_rect.centery))
        pygame.draw.rect(self.screen, PAL_VOID, bgm_rect, border_radius=6)
        pygame.draw.rect(self.screen, PAL_STONE_MID, (bgm_rect.x, bgm_rect.y, int(bgm_rect.w * self.sfx.bgm_volume), bgm_rect.h), border_radius=6)
        pygame.draw.rect(self.screen, GOLD if sel1 else PAL_PARCHMENT, bgm_rect, 2, border_radius=6)
        self.text(f"{int(self.sfx.bgm_volume * 100)}%", self.f_tiny, CYAN, midleft=(bgm_rect.right + 16, bgm_rect.centery))

        pygame.draw.line(self.screen, PAL_STONE_MID, (220, 238), (SCREEN_W - 220, 238), 2)
        self.text("MODIFIKASI TOMBOL KEYBOARD (Klik atau Tekan ENTER lalu tekan tombol baru)",
                  self.f_tiny, CYAN, center=(SCREEN_W // 2, 258))

        for i, (action_key, action_label) in enumerate(KEYBIND_LABELS):
            row_idx = 2 + i
            y = 285 + i * 44
            btn_rect = pygame.Rect(SCREEN_W // 2 + 40, y - 16, 240, 34)
            self.ui_rects.append(btn_rect)
            is_sel = (self.settings_selected == row_idx)
            self.text(action_label, self.f_small, GOLD if is_sel else WHITE, midleft=(240, y))
            pygame.draw.rect(self.screen, PAL_STONE_MID if is_sel else PAL_VOID, btn_rect, border_radius=6)
            pygame.draw.rect(self.screen, GOLD if is_sel else PAL_PARCHMENT, btn_rect, 2, border_radius=6)
            if self.waiting_rebind == action_key:
                key_txt = "TEKAN TOMBOL..."
                k_col = ORANGE
            else:
                key_txt = pygame.key.name(self.keybinds[action_key]).upper()
                k_col = GREEN if is_sel else CYAN
            self.text(key_txt, self.f_tiny, k_col, center=btn_rect.center)

        reset_idx = 2 + len(KEYBIND_LABELS)
        reset_rect = pygame.Rect(SCREEN_W // 2 - 310, SCREEN_H - 125, 280, 42)
        self.ui_rects.append(reset_rect)
        sel_r = (self.settings_selected == reset_idx)
        pygame.draw.rect(self.screen, PAL_STONE_MID if sel_r else PAL_STONE_DARK, reset_rect, border_radius=8)
        pygame.draw.rect(self.screen, GOLD if sel_r else PAL_PARCHMENT, reset_rect, 2, border_radius=8)
        self.text("RESET TOMBOL DEFAULT", self.f_tiny, GOLD if sel_r else WHITE, center=reset_rect.center)

        back_idx = reset_idx + 1
        back_rect = pygame.Rect(SCREEN_W // 2 + 30, SCREEN_H - 125, 280, 42)
        self.ui_rects.append(back_rect)
        sel_b = (self.settings_selected == back_idx)
        pygame.draw.rect(self.screen, PAL_STONE_MID if sel_b else PAL_STONE_DARK, back_rect, border_radius=8)
        pygame.draw.rect(self.screen, GOLD if sel_b else PAL_PARCHMENT, back_rect, 2, border_radius=8)
        self.text("SIMPAN & KEMBALI [ESC]", self.f_tiny, GREEN if sel_b else WHITE, center=back_rect.center)

    def draw_name_box(self, now):
        self.draw_dungeon_backdrop()
        panel = pygame.Rect(240, 140, SCREEN_W - 480, SCREEN_H - 280)
        self.draw_stone_panel(panel, GOLD, PAL_ABYSS)

        self.text("LANGKAH 1 / 4 — IDENTITAS PEJUANG", self.f_tiny, CYAN, center=(SCREEN_W // 2, 185))
        self.text("MASUKKAN NAMA PEJUANG", self.f_big, GOLD, center=(SCREEN_W // 2, 230))
        self.text("Nama ini akan dicatat pada Prasasti Kehormatan Benteng Rongawi:", self.f_small, WHITE, center=(SCREEN_W // 2, 275))

        box = pygame.Rect(SCREEN_W // 2 - 230, 325, 460, 58)
        pygame.draw.rect(self.screen, PAL_VOID, box, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, box, 3, border_radius=8)

        cursor = "|" if (now // 450) % 2 == 0 else ""
        disp = self.name_input + cursor
        self.text(disp, self.f_big, GOLD, center=box.center)
        self.text(f"{len(self.name_input)}/14 karakter", self.f_tiny, TEXT_MUTED,
                  topright=(box.right, box.bottom + 8))

        if self.name_error:
            self.text(self.name_error, self.f_small, RED, center=(SCREEN_W // 2, 425))

        self.text("ENTER = Lanjut Pilih Tingkat Kesulitan   |   ESC = Kembali ke Menu Utama",
                  self.f_small, GREEN, center=(SCREEN_W // 2, 485))

    def draw_difficulty_screen(self):
        self.draw_dungeon_backdrop()
        self.text("LANGKAH 2 / 4 — TINGKAT KESULITAN", self.f_tiny, CYAN, center=(SCREEN_W // 2, 85))
        self.text(f"PILIH TANTANGAN UNTUK PEJUANG {self.player_name.upper()}", self.f_big, GOLD, center=(SCREEN_W // 2, 130))

        diff_keys = ["normal", "hard", "very_hard"]
        self.ui_rects = []
        card_w, card_h = 340, 410
        gap = 36
        start_x = (SCREEN_W - (card_w * 3 + gap * 2)) // 2
        y = 185

        specs_map = {
            "normal": [
                "Nyawa Awal : +1 dari standar",
                "Batu Soal : Lebih sedikit (70%)",
                "Pengejar : -1 musuh, lebih lambat",
                "Kecepatan Pejuang : +12% lincah",
                "Bos Akhir : 7 HP, gerak lambat",
            ],
            "hard": [
                "Nyawa Awal : Standar Kekaisaran",
                "Batu Soal : Kepadatan standar",
                "Pengejar : Jumlah & kecepatan asli",
                "Kecepatan Pejuang : Standar",
                "Bos Akhir : 10 HP (Standar)",
            ],
            "very_hard": [
                "Nyawa Awal : -1 dari standar",
                "Batu Soal : Sangat padat (135%)",
                "Pengejar : +1 musuh, lebih cepat",
                "Kecepatan Pejuang : Lebih berat",
                "Bos Akhir : 14 HP, agresif",
            ],
        }

        for idx, k in enumerate(diff_keys):
            cfg = DIFFICULTIES[k]
            rect = pygame.Rect(start_x + idx * (card_w + gap), y, card_w, card_h)
            self.ui_rects.append(rect)
            sel = (idx == self.diff_selected)
            accent = GREEN if k == "normal" else (GOLD if k == "hard" else RED)
            self.draw_stone_panel(rect, accent if sel else PAL_PARCHMENT, PAL_STONE_DARK if sel else PAL_ABYSS)

            self.text(cfg["label"], self.f_big, accent, center=(rect.centerx, rect.y + 45))
            pygame.draw.line(self.screen, PAL_STONE_MID, (rect.x + 24, rect.y + 78), (rect.right - 24, rect.y + 78), 2)

            for s_i, line in enumerate(specs_map[k]):
                self.text("• " + line, self.f_small, WHITE if sel else TEXT_MUTED, midleft=(rect.x + 24, rect.y + 115 + s_i * 42))

            btn_r = pygame.Rect(rect.x + 30, rect.bottom - 62, card_w - 60, 42)
            pygame.draw.rect(self.screen, accent if sel else PAL_VOID, btn_r, border_radius=8)
            self.text("PILIH MODE INI" if sel else "KLIK UNTUK PILIH", self.f_tiny,
                      PAL_VOID if sel else WHITE, center=btn_r.center)

        self.text("Panah Kiri/Kanan & ENTER untuk memilih   |   ESC = Ubah Nama",
                  self.f_small, GREEN, center=(SCREEN_W // 2, SCREEN_H - 55))

    def draw_lore(self, now):
        self.draw_dungeon_backdrop()
        outer = pygame.Rect(110, 52, SCREEN_W - 220, SCREEN_H - 104)
        self.draw_stone_panel(outer, GOLD, PAL_ABYSS)

        page = LORE_PAGES[self.lore_page]
        self.text(f"LANGKAH 3 / 4 — KRONIK SEJARAH ({self.lore_page + 1}/{len(LORE_PAGES)})",
                  self.f_tiny, CYAN, center=(SCREEN_W // 2, 85))
        self.text(page["judul"], self.f_big, GOLD if self.lore_page == 0 else RED, center=(SCREEN_W // 2, 125))

        scene_rect = pygame.Rect(150, 155, SCREEN_W - 300, 185)
        pygame.draw.rect(self.screen, PAL_VOID, scene_rect, border_radius=8)
        pygame.draw.rect(self.screen, PAL_STONE_MID, scene_rect, 2, border_radius=8)
        self.text(f"LOKASI: {page['lokasi']}", self.f_tiny, GOLD, topleft=(scene_rect.x + 14, scene_rect.y + 10))

        self.T = 64
        sy = scene_rect.centery + 14
        if self.lore_page == 0:
            for bx in range(scene_rect.x + 40, scene_rect.x + 220, 28):
                col_b = PAL_STONE_LIGHT if bx != scene_rect.x + 124 else RED
                h_b = 110 if bx != scene_rect.x + 124 else 52
                pygame.draw.rect(self.screen, col_b, (bx, scene_rect.y + 42, 6, h_b))
            self.draw_player(self.screen, scene_rect.centerx + 40, sy)
            self.text(f"Komandan {self.player_name} membobol sel penjara...", self.f_small, CYAN,
                      midleft=(scene_rect.centerx + 95, sy))
        else:
            self.draw_player(self.screen, scene_rect.x + 150, sy)
            bob = math.sin(now / 180.0) * 4.0
            bspr = self.get_bullet_sprite(46, angle_deg=0)
            self.screen.blit(bspr, bspr.get_rect(center=(scene_rect.centerx - 40, round(sy + 8 + bob))))
            self.text("∫ f(x) dx", self.f_mid, CYAN, center=(scene_rect.centerx - 40, sy - 34))
            boss_sp = self.get_avatar_sprite("boss", 76)
            if boss_sp is not None:
                self.screen.blit(boss_sp, boss_sp.get_rect(center=(scene_rect.right - 160, sy)))
            else:
                circle(self.screen, RED, (scene_rect.right - 160, sy), 34)
            self.text("Panglima Rongawi (Stage 30)", self.f_tiny, RED, center=(scene_rect.right - 160, sy + 48))

        text_box = pygame.Rect(150, 355, SCREEN_W - 300, 235)
        pygame.draw.rect(self.screen, PAL_STONE_DARK, text_box, border_radius=8)
        pygame.draw.rect(self.screen, PAL_STONE_MID, text_box, 2, border_radius=8)
        self.text(page["bab"], self.f_mid, CYAN, topleft=(text_box.x + 22, text_box.y + 16))
        for i, para in enumerate(page["paragraf"]):
            self.text(para, self.f_small, WHITE, topleft=(text_box.x + 22, text_box.y + 58 + i * 48))

        self.ui_rects = []
        btn_prev = pygame.Rect(150, SCREEN_H - 125, 220, 44)
        btn_next = pygame.Rect(SCREEN_W - 390, SCREEN_H - 125, 240, 44)
        self.ui_rects.extend([btn_prev, btn_next])

        pygame.draw.rect(self.screen, PAL_STONE_MID if self.lore_page > 0 else PAL_VOID, btn_prev, border_radius=8)
        pygame.draw.rect(self.screen, PAL_PARCHMENT, btn_prev, 2, border_radius=8)
        self.text("<< BAB SEBELUMNYA", self.f_tiny, WHITE if self.lore_page > 0 else TEXT_MUTED, center=btn_prev.center)

        nxt_lbl = "BAB BERIKUTNYA >>" if self.lore_page < len(LORE_PAGES) - 1 else "CARA BERMAIN >>"
        pygame.draw.rect(self.screen, GOLD, btn_next, border_radius=8)
        self.text(nxt_lbl, self.f_tiny, PAL_VOID, center=btn_next.center)

    def draw_tutorial_screen(self):
        self.draw_dungeon_backdrop()
        panel = pygame.Rect(120, 60, SCREEN_W - 240, SCREEN_H - 120)
        self.draw_stone_panel(panel, CYAN, PAL_ABYSS)

        step_hdr = "LANGKAH 4 / 4 — PANDUAN PERTEMPURAN" if self.return_after_tutorial == "start_game" else "TUTORIAL BENTENG LABIRIN RONGAWI"
        self.text(step_hdr, self.f_tiny, CYAN, center=(SCREEN_W // 2, 95))
        self.text(f"CARA KERJA PERMAINAN (HALAMAN {self.tutorial_page + 1}/2)", self.f_big, GOLD, center=(SCREEN_W // 2, 138))

        up_k = pygame.key.name(self.keybinds["up"]).upper()
        dn_k = pygame.key.name(self.keybinds["down"]).upper()
        lt_k = pygame.key.name(self.keybinds["left"]).upper()
        rt_k = pygame.key.name(self.keybinds["right"]).upper()
        sh_k = pygame.key.name(self.keybinds["shoot"]).upper()
        hn_k = pygame.key.name(self.keybinds["hint"]).upper()
        ps_k = pygame.key.name(self.keybinds["pause"]).upper()

        if self.tutorial_page == 0:
            items = [
                ("1. TUJUAN UTAMA (STAGE 1 - 30)",
                 "Cari gerbang keluar berwarna hijau-emas di tepi labirin untuk naik ke stage berikutnya hingga Stage 30."),
                ("2. KONTROL PERGERAKAN & PAUSE",
                 f"Gunakan [{up_k}/{lt_k}/{dn_k}/{rt_k}] atau Panah untuk bergerak. Tekan [{ps_k}] untuk membuka Menu Pause."),
                ("3. BATU SANDI MATEMATIKA (?)",
                 "Lorong dan pintu keluar dijaga batu '?'. Dekati batu tersebut dan pilih jawaban A/B/C/D. Jawaban salah mengurangi 1 nyawa!"),
                ("4. PASUKAN PENGEJAR & KEBAL SESAAT",
                 "Terkena serangan mengurangi 1 nyawa dan membuatmu kebal 1.5 detik (berkedip) untuk kabur. Jika nyawa habis, posisi reset & gerbang tertutup."),
            ]
        else:
            items = [
                ("5. PELURU SUCI RNG (MULAI STAGE 15)",
                 f"Kumpulkan peluru emas di labirin (maks 4) dan tekan [{sh_k}] untuk melumpuhkan pengejar selama 10 detik."),
                ("6. FITUR HINT PENGORBANAN NYAWA (MULAI STAGE 16)",
                 f"Tekan [{hn_k}] untuk melihat jalur keluar atau petunjuk soal dengan mengorbankan 1 nyawa (tidak bisa dipakai jika nyawa tinggal 1)."),
                ("7. STAGE UJIAN KALKULUS (STAGE 9, 12, 15, ...)",
                 "Setiap kelipatan 3 mulai Stage 9 adalah ujian Limit & Turunan tanpa pengejar namun dibatasi waktu."),
                ("8. PERTARUNGAN TERAKHIR (STAGE 30)",
                 "Jawab soal Kalkulus untuk mengambil peluru suci, lalu tembak Panglima Rongawi hingga HP-nya habis dalam 5 menit!"),
            ]

        for i, (head, body) in enumerate(items):
            box = pygame.Rect(165, 185 + i * 112, SCREEN_W - 330, 94)
            pygame.draw.rect(self.screen, PAL_STONE_DARK, box, border_radius=8)
            pygame.draw.rect(self.screen, PAL_STONE_MID, box, 2, border_radius=8)
            self.text(head, self.f_mid, GOLD, topleft=(box.x + 18, box.y + 12))
            self.text(body, self.f_small, WHITE, topleft=(box.x + 18, box.y + 48))

        self.ui_rects = []
        btn_prev = pygame.Rect(165, SCREEN_H - 120, 220, 44)
        btn_next = pygame.Rect(SCREEN_W - 425, SCREEN_H - 120, 260, 44)
        self.ui_rects.extend([btn_prev, btn_next])

        pygame.draw.rect(self.screen, PAL_STONE_MID if self.tutorial_page > 0 else PAL_VOID, btn_prev, border_radius=8)
        pygame.draw.rect(self.screen, PAL_PARCHMENT, btn_prev, 2, border_radius=8)
        self.text("<< SEBELUMNYA", self.f_tiny, WHITE if self.tutorial_page > 0 else TEXT_MUTED, center=btn_prev.center)

        if self.tutorial_page == 0:
            end_lbl = "HALAMAN BERIKUTNYA >>"
        elif self.return_after_tutorial == "start_game":
            end_lbl = "MASUKI LABIRIN (STAGE 1) >>"
        else:
            end_lbl = "KEMBALI KE MENU UTAMA"
        pygame.draw.rect(self.screen, GREEN if self.tutorial_page == 1 else GOLD, btn_next, border_radius=8)
        self.text(end_lbl, self.f_tiny, PAL_VOID, center=btn_next.center)

    def draw_pause_overlay(self):
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((7, 6, 7, 200))
        self.screen.blit(dim, (0, 0))

        panel = pygame.Rect(SCREEN_W // 2 - 240, 165, 480, 490)
        self.draw_stone_panel(panel, GOLD, PAL_ABYSS)

        self.text("PERMAINAN DIJEDA", self.f_big, GOLD, center=(SCREEN_W // 2, 215))
        self.text(f"Stage {self.level}/{MAX_LEVEL}  •  Pejuang: {self.player_name}", self.f_small, CYAN, center=(SCREEN_W // 2, 255))

        items = [
            "LANJUTKAN PERMAINAN",
            "RESTART",
            "PENGATURAN",
            "KELUAR (KE MENU UTAMA)",
            "TUTUP GAME",
        ]
        self.ui_rects = []
        for idx, label in enumerate(items):
            rect = pygame.Rect(SCREEN_W // 2 - 190, 295 + idx * 66, 380, 50)
            self.ui_rects.append(rect)
            sel = (idx == self.pause_menu_selected)
            fill = PAL_STONE_MID if sel else PAL_STONE_DARK
            border = RED if (sel and idx == 4) else (GOLD if sel else PAL_PARCHMENT)
            pygame.draw.rect(self.screen, fill, rect, border_radius=8)
            pygame.draw.rect(self.screen, border, rect, 3 if sel else 2, border_radius=8)
            prefix = "▶  " if sel else ""
            self.text(prefix + label, self.f_mid, border if sel else WHITE, center=rect.center)

    def draw_leaderboard(self):
        self.draw_dungeon_backdrop()
        self.text("PAPAN PERINGKAT PEJUANG RONGAWI", self.f_big, GOLD, center=(SCREEN_W // 2, 70))
        self.text("Urutan: 1) Tamat tercepat (Stage 1-30)   2) Stage terjauh sebelum gugur",
                  self.f_small, CYAN, center=(SCREEN_W // 2, 112))

        panel = pygame.Rect(120, 145, SCREEN_W - 240, SCREEN_H - 245)
        self.draw_stone_panel(panel, PAL_PARCHMENT, PAL_ABYSS)

        headers = [("PERINGKAT", 155), ("NAMA PEJUANG", 295), ("MODE", 500), ("PENCAPAIAN", 635), ("WAKTU", 865), ("SKOR", 1020)]
        for h_txt, hx in headers:
            self.text(h_txt, self.f_tiny, GOLD, midleft=(hx, 175))
        pygame.draw.line(self.screen, PAL_STONE_MID, (145, 195), (SCREEN_W - 145, 195), 2)

        if not self.leaderboard_cache:
            self.text("Belum ada catatan pejuang. Jadilah yang pertama menaklukkan Rongawi!",
                      self.f_small, WHITE, center=panel.center)
        else:
            for idx, entry in enumerate(self.leaderboard_cache[:12]):
                y = 222 + idx * 40
                row_col = GOLD if idx == 0 else (CYAN if idx == 1 else (ORANGE if idx == 2 else WHITE))
                diff_txt = str(entry.get("difficulty", "SUSAH"))
                status = "TAMAT (1-30)" if entry.get("completed") else f"Sampai Stage {entry.get('stage_reached', 1)}"
                t_str = format_duration_ms(entry.get("time_ms", 0))
                sc_str = str(entry.get("score", 0))

                self.text(f"{idx + 1}.", self.f_small, row_col, midleft=(155, y))
                self.text(entry.get("name", "Pejuang"), self.f_small, row_col, midleft=(295, y))
                self.text(diff_txt, self.f_tiny, TEXT_MUTED, midleft=(500, y))
                self.text(status, self.f_small, GREEN if entry.get("completed") else WHITE, midleft=(635, y))
                self.text(t_str, self.f_small, row_col, midleft=(865, y))
                self.text(sc_str, self.f_small, row_col, midleft=(1020, y))

        self.text("Tekan ESC atau ENTER untuk kembali ke Menu Utama", self.f_mid, GREEN, center=(SCREEN_W // 2, SCREEN_H - 55))

    def draw_overlay(self, title, sub, color):
        dim = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        dim.fill((7, 6, 7, 190))
        self.screen.blit(dim, (0, 0))
        self.text(title, self.f_title, color, center=(SCREEN_W // 2, SCREEN_H // 2 - 55))
        self.text(sub, self.f_mid, WHITE, center=(SCREEN_W // 2, SCREEN_H // 2 + 15))

    def draw(self, now):
        self.screen.fill(BG)

        if self.state == "main_menu":
            self.draw_main_menu(now)
            self.present()
            return

        if self.state == "settings":
            self.draw_settings_screen()
            self.present()
            return

        if self.state == "name_entry":
            self.draw_name_box(now)
            self.present()
            return

        if self.state == "difficulty":
            self.draw_difficulty_screen()
            self.present()
            return

        if self.state == "lore":
            self.draw_lore(now)
            self.present()
            return

        if self.state == "tutorial":
            self.draw_tutorial_screen()
            self.present()
            return

        if self.state == "leaderboard":
            self.draw_leaderboard()
            self.present()
            return

        if self.state == "gameover":
            msg = self.fail_msg if self.fail_msg else f"Gugur di Stage {self.level}"
            t_str = format_duration_ms(self.final_elapsed_ms)
            self.draw_overlay("PEJUANG GUGUR", f"{msg}  |  Waktu: {t_str}  |  Skor: {self.score}", RED)
            self.text("ENTER = Main Lagi   |   L = Lihat Leaderboard   |   M = Menu Utama",
                      self.f_small, GREEN, center=(SCREEN_W // 2, SCREEN_H // 2 + 85))
            self.present()
            return

        if self.state == "victory":
            self.draw_dungeon_backdrop()
            panel = pygame.Rect(130, 90, SCREEN_W - 260, SCREEN_H - 180)
            self.draw_stone_panel(panel, GOLD, PAL_ABYSS)
            t_str = format_duration_ms(self.final_elapsed_ms)
            diff_lbl = DIFFICULTIES.get(self.difficulty, DIFFICULTIES["hard"])["label"]

            self.text("KEKAISARAN RONGAWI RUNTUH!", self.f_title, GOLD, center=(SCREEN_W // 2, 160))
            self.text(f"Selamat, Pejuang {self.player_name} [{diff_lbl}]!", self.f_big, CYAN, center=(SCREEN_W // 2, 230))
            ending_lines = [
                "Panglima Tertinggi Rongawi telah tumbang di ruang terdalam labirin.",
                "Gerbang utama benteng terbuka lebar dan rakyat timur kembali merdeka.",
                "Namamu diabadikan dalam Prasasti Kehormatan Leaderboard!",
                "",
                f"Total Waktu Penyelesaian : {t_str}",
                f"Skor Akhir Perjuangan    : {self.score} Poin",
            ]
            for i, line in enumerate(ending_lines):
                col = GREEN if i >= 4 else WHITE
                fnt = self.f_mid if i >= 4 else self.f_small
                self.text(line, fnt, col, center=(SCREEN_W // 2, 295 + i * 36))

            self.text("ENTER = Main Lagi   |   L = Lihat Leaderboard   |   M = Menu Utama",
                      self.f_mid, GOLD, center=(SCREEN_W // 2, SCREEN_H - 135))
            self.present()
            return

        self.draw_world(now)
        self.draw_hud(now)

        if self.state == "paused":
            self.draw_pause_overlay()
            self.present()
            return

        if self.state == "boss_victory_anim":
            for p in self.victory_particles:
                circle(self.screen, p[4], (p[0], p[1]), 5)
            self.text("PANGLIMA RONGAWI DIKALAHKAN!", self.f_title, GOLD, center=(SCREEN_W // 2, SCREEN_H // 2))
            self.present()
            return

        if self.state == "playing":
            if self.boss_intro_active:
                self.draw_undertale_boss_dialogue(now)
                self.present()
                return

            if self.chasers and now < self.wake_at:
                sec = math.ceil((self.wake_at - now) / 1000)
                self.text(f"Pasukan Rongawi mengejar dalam {sec}...", self.f_mid, RED,
                          midtop=(SCREEN_W // 2, HUD_H + 8))
            elif is_boss_math_level(self.level) and now < self.wake_at:
                self.text("STAGE UJIAN: Tanpa pengejar! Selesaikan sebelum waktu habis!",
                          self.f_mid, CYAN, midtop=(SCREEN_W // 2, HUD_H + 8))

            if self.toast and now < self.toast[2]:
                self.text(self.toast[0], self.f_small, self.toast[1],
                          midtop=(SCREEN_W // 2, HUD_H + 36))
            if self.question:
                self.draw_question()
        elif self.state == "clear":
            self.draw_overlay("STAGE SELESAI!", f"Menuju STAGE {self.level + 1} ...", GREEN)
        elif self.state == "failed":
            self.draw_overlay("NYAWA HABIS!", self.fail_msg, RED)

        self.present()

    def run(self):
        while True:
            dt_ms = self.clock.tick(FPS)
            dt_sec = dt_ms / 1000.0
            now = pygame.time.get_ticks()
            self.handle_events(now)
            self.update(dt_sec, now)
            self.draw(now)


if __name__ == "__main__":
    Game().run()
