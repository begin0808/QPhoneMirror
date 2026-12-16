"""QPhoneMirror 高畫質電腦螢幕錄影引擎（FFmpeg gdigrab + WASAPI 系統聲音內錄與耳機麥克風雙軌收音）。"""

from __future__ import annotations

from collections import deque
import ctypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import warnings
import wave
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Callable, Deque, List, Optional, Tuple

import numpy as np
import psutil

from config.i18n import tr
from config.settings import resolve_captures_dir, set_hidden_attribute
from core.binary_manager import BinaryManager
from core.window_finder import focus_and_get_window_rect, get_primary_monitor_bounds, get_virtual_screen_bounds

LogCallback = Optional[Callable[[str], None]]
ExitCallback = Optional[Callable[[int, Optional[Path]], None]]

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
SAMPLE_RATE = 48000
CHANNELS = 2
CHUNK_FRAMES = 2400  # 50ms per block

# 音畫同步：FFmpeg 印出「Press [q] to stop」時第一個畫格已擷取完成，實測（FFmpeg 9.0 gdigrab，
# 以 -copyts 比對牆上時鐘）穩定提前約 43～46 ms，取 45 ms 作為修正量。
FIRST_FRAME_MARKER = "Press [q] to stop"
FIRST_FRAME_LEAD_SEC = 0.045
# 偵測不到上述訊息時（例如非常舊版的 FFmpeg）的備援估計：啟動後約 0.12 秒擷取第一格
FALLBACK_FIRST_FRAME_DELAY_SEC = 0.12
# 音軌與畫面的起點差超過此範圍視為量測異常，不做校正
MAX_SYNC_CORRECTION_SEC = 5.0
_FFMPEG_PROBLEM_RE = re.compile(r"\[(warning|error|fatal|panic)\]\s*", re.IGNORECASE)

# 錄影暫存資料夾前綴（建立在儲存資料夾底下並設為隱藏）
TEMP_DIR_PREFIX = ".qpm_rec_"
# 暫存資料夾最後修改時間距今超過此秒數，才視為上次異常結束的殘留（避免動到另一個執行中程式的錄影）
ORPHAN_MIN_AGE_SEC = 120

# 黑畫面偵測：yuv420p 有限範圍的純黑亮度為 16，取 24 以下視為「接近純黑」
BLACK_LUMA_MAX = 24
BLACK_PIXEL_RATIO = 0.85  # 單一取樣畫面中接近純黑像素的比例門檻
BLACK_SAMPLE_POINTS = (0.15, 0.35, 0.55, 0.75, 0.90)
BLACK_SCREEN_HINT = (
    "偵測到錄影畫面幾乎全黑。若錄製的是 Netflix 等受版權保護的串流影片，這是正常現象（詳見「操作說明」的常見問題）；"
    "若不是，請確認錄影範圍與目標視窗是否正確。"
)


@dataclass
class ScreenRecordOptions:
    """電腦螢幕錄影參數設定。"""

    mode: str = "fullscreen"  # "fullscreen", "window", "region"
    region: Tuple[int, int, int, int] = (100, 100, 1280, 720)
    fps: int = 30
    quality: str = "high"  # "high" (CRF 18), "standard" (CRF 23), "compact" (CRF 28)
    draw_mouse: bool = True
    mic_enabled: bool = False
    mic_device: str = ""
    system_audio: bool = False  # 電腦系統聲音內錄（電腦播放音效／線上會議對方聲音），預設關閉
    target_window_title: str = ""
    target_hwnd: int = 0


def build_audio_sync_filter(track_count: int, offsets: Optional[List[float]] = None) -> str:
    """依各音軌與畫面第一格的時間差產生 filter_complex，輸出標籤為 [aout]。

    輸入 0 為畫面，輸入 1..N 為音軌。偏差在 ±20 ms 內視為已同步；超過 MAX_SYNC_CORRECTION_SEC
    視為量測異常而不校正。兩條音軌會以 amix 混音（normalize=0：不自動把各軌音量減半）。
    """
    parts: List[str] = []
    labels: List[str] = []
    for idx in range(track_count):
        offset = 0.0
        if offsets and idx < len(offsets) and offsets[idx] is not None:
            offset = float(offsets[idx])
        if abs(offset) > MAX_SYNC_CORRECTION_SEC:
            offset = 0.0
        src = f"[{idx + 1}:a]"
        label = f"[a{idx + 1}]"
        if offset <= -0.02:
            parts.append(f"{src}atrim=start={-offset:.3f},asetpts=PTS-STARTPTS{label}")
        elif offset >= 0.02:
            parts.append(f"{src}adelay=delays={int(round(offset * 1000))}:all=1{label}")
        else:
            parts.append(f"{src}anull{label}")
        labels.append(label)

    if track_count == 1:
        parts[-1] = parts[-1][: -len(labels[0])] + "[aout]"
    else:
        parts.append(f"{''.join(labels)}amix=inputs={track_count}:duration=longest:dropout_transition=2:normalize=0[aout]")
    return ";".join(parts)


def _dpi_aware_env() -> dict:
    """回傳啟動 FFmpeg 用的環境變數：強制以 DPI 感知模式執行 gdigrab。

    本程式以 Per-Monitor DPI 感知運作，傳給 FFmpeg 的錄影座標都是實體像素。官方 BtbN 版 FFmpeg 的
    manifest 已宣告 PerMonitorV2，但備援載點或系統 PATH 上的舊版 FFmpeg 可能沒有；未感知 DPI 時，
    gdigrab 會以縮放後的邏輯座標檢查虛擬桌面左界，導致主螢幕左側或上方的副螢幕在縮放非 100% 時無法錄製。
    Windows 相容性層 HighDpiAware 可讓這類程式改以實體像素運作，對已宣告感知的版本則不影響。
    """
    env = dict(os.environ)
    if sys.platform == "win32":
        layers = env.get("__COMPAT_LAYER", "").split()
        if not any(layer.lower() == "highdpiaware" for layer in layers):
            layers.append("HighDpiAware")
        env["__COMPAT_LAYER"] = " ".join(layers)
    return env


def normalize_even_region(region: Tuple[int, int, int, int]) -> Tuple[int, int, int, int]:
    """將框選區域或視窗的寬與高校正為不小於 64 的偶數，保留多螢幕負座標。"""
    x, y, w, h = (int(region[0]), int(region[1]), int(region[2]), int(region[3]))
    w = max(64, w - (w % 2))
    h = max(64, h - (h % 2))
    return (x, y, w, h)


def clamp_region_to_virtual_screen(
    region: Tuple[int, int, int, int],
    virtual_bounds: Optional[Tuple[int, int, int, int]] = None,
) -> Optional[Tuple[int, int, int, int]]:
    """將錄影區域與 Windows 虛擬桌面做交集裁切，保留負座標並確保不超出螢幕邊界導致 FFmpeg 啟動失敗。"""
    vx, vy, vw, vh = virtual_bounds if virtual_bounds is not None else get_virtual_screen_bounds()
    v_right = vx + vw
    v_bottom = vy + vh

    x, y, w, h = (int(region[0]), int(region[1]), int(region[2]), int(region[3]))
    left = max(vx, x)
    top = max(vy, y)
    right = min(v_right, x + w)
    bottom = min(v_bottom, y + h)

    cw = right - left
    ch = bottom - top
    cw = cw - (cw % 2)
    ch = ch - (ch % 2)
    if cw < 64 or ch < 64:
        return None
    return (left, top, cw, ch)


def _unique_output_path(directory: Path, prefix: str, suffix: str, when: Optional[datetime] = None) -> Path:
    """產生不覆蓋既有檔案的唯一輸出檔名（when 未指定時以目前時間命名）。"""
    base = f"{prefix}_{(when or datetime.now()).strftime('%Y%m%d_%H%M%S')}"
    candidate = directory / f"{base}{suffix}"
    if not candidate.exists():
        return candidate
    for idx in range(1, 1000):
        alt = directory / f"{base}_{idx}{suffix}"
        if not alt.exists():
            return alt
    return directory / f"{base}_{int(time.time() * 1000)}{suffix}"


class _WasapiWavRecorder:
    """使用 SoundCard WASAPI 在背景執行緒擷取電腦系統聲音 (Loopback) 或麥克風並寫入 WAV 暫存檔。

    若錄音途中耳機或音訊裝置被拔除，會立即回報提示並自動補寫靜音直到錄影停止，絕不截斷影片。
    """

    def __init__(
        self,
        device_name: str,
        is_loopback: bool,
        out_wav: Path,
        on_notice: LogCallback = None,
    ) -> None:
        self.device_name = device_name
        self.is_loopback = is_loopback
        self.out_wav = out_wav
        self.on_notice = on_notice
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.error: Optional[str] = None
        self.frames_written = 0
        self.start_perf: Optional[float] = None
        self.discontinuity_count = 0

    def start(self) -> None:
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=4.0)

    def _notify(self, msg: str) -> None:
        if self.on_notice:
            try:
                self.on_notice(msg)
            except Exception:
                pass

    def _run(self) -> None:
        # 必須先載入 soundcard 再呼叫 CoInitializeEx：soundcard 第一次被載入時會自行初始化 COM，
        # 若本執行緒已先初始化，它會把回傳的 S_FALSE 誤判為錯誤（Error 0x100000001）而載入失敗。
        try:
            import soundcard  # noqa: F401
        except Exception:
            pass

        com_inited = False
        if sys.platform == "win32":
            try:
                hr = ctypes.windll.ole32.CoInitializeEx(None, 0x0)
                com_inited = hr in (0, 1)
            except Exception:
                pass

        label = tr("系統聲音") if self.is_loopback else tr("麥克風")
        silence_bytes = np.zeros((CHUNK_FRAMES, CHANNELS), dtype=np.int16).tobytes()
        chunk_sec = CHUNK_FRAMES / float(SAMPLE_RATE)

        try:
            import soundcard as sc

            if self.is_loopback:
                spk = sc.default_speaker()
                if spk is None:
                    raise RuntimeError(tr("找不到預設系統喇叭裝置"))
                # 用裝置 id 精準對應：以名稱查詢時，喇叭與麥克風同名（常見於 USB 耳麥）會改錄到麥克風
                mic = sc.get_microphone(id=spk.id, include_loopback=True)
            else:
                mic = None
                for candidate in sc.all_microphones(include_loopback=False):
                    if candidate.name == self.device_name:
                        mic = candidate
                        break
                if mic is None:
                    mic = sc.default_microphone()
                    if mic is None:
                        raise RuntimeError(tr("找不到可用麥克風裝置"))
                    if self.device_name:
                        self._notify(
                            tr("提示：找不到指定的麥克風「{name}」，已自動改用系統預設麥克風「{default}」。", name=self.device_name, default=mic.name)
                        )

            with wave.open(str(self.out_wav), "wb") as wf:
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(2)  # 16-bit PCM
                wf.setframerate(SAMPLE_RATE)

                try:
                    with warnings.catch_warnings(record=True) as caught_warnings:
                        warnings.simplefilter("always")
                        with mic.recorder(samplerate=SAMPLE_RATE, channels=CHANNELS) as rec:
                            self.start_perf = time.perf_counter()
                            while not self._stop_event.is_set():
                                data = rec.record(numframes=CHUNK_FRAMES)
                                if caught_warnings:
                                    for w_item in caught_warnings:
                                        if "discontinuity" in str(w_item.message).lower():
                                            self.discontinuity_count += 1
                                    caught_warnings.clear()

                                if data is None or len(data) == 0:
                                    continue
                                arr = np.asarray(data, dtype=np.float32)
                                if arr.ndim == 1:
                                    arr = np.column_stack((arr, arr))
                                elif arr.shape[1] == 1:
                                    arr = np.repeat(arr, 2, axis=1)
                                elif arr.shape[1] > 2:
                                    arr = arr[:, :2]
                                pcm = (np.clip(arr, -1.0, 1.0) * 32767.0).astype(np.int16)
                                wf.writeframes(pcm.tobytes())
                                self.frames_written += len(pcm)
                except Exception as exc:
                    self.error = str(exc)
                    self._notify(tr("注意：{label}在錄影中途發生中斷（{error}），已自動以靜音補齊並持續錄製完整畫面。", label=label, error=exc))
                    # 若已寫入部分音訊，持續補寫靜音直到手動停止，確保音軌完整不截斷影片
                    if self.frames_written > 0:
                        next_tick = time.perf_counter()
                        while not self._stop_event.is_set():
                            wf.writeframes(silence_bytes)
                            self.frames_written += CHUNK_FRAMES
                            next_tick += chunk_sec
                            wait_s = max(0.005, next_tick - time.perf_counter())
                            self._stop_event.wait(timeout=wait_s)
        except Exception as exc:
            self.error = str(exc)
            self._notify(tr("注意：{label}初始化失敗（{error}），本次錄影將保留畫面。", label=label, error=exc))
        finally:
            if com_inited and sys.platform == "win32":
                try:
                    ctypes.windll.ole32.CoUninitialize()
                except Exception:
                    pass


@dataclass
class _Segment:
    """一段錄影（暫停會把一次錄影分成多段）：FFmpeg 視訊暫存檔與同時段的音訊暫存檔。"""

    video: Optional[Path]
    recorders: list
    start_perf: float
    first_frame_perf: Optional[float] = None
    elapsed: float = 0.0


class ScreenRecorderEngine:
    """封裝 FFmpeg 與 WASAPI 音訊擷取，支援全螢幕／單選程式視窗／自訂區域高畫質錄影。"""

    QUALITY_TO_CRF = {
        "high": "18",
        "standard": "23",
        "compact": "28",
    }

    def __init__(self, binary_manager: BinaryManager) -> None:
        self.binary_manager = binary_manager
        self._proc: Optional[subprocess.Popen] = None
        self._output_path: Optional[Path] = None
        self._video_temp_path: Optional[Path] = None
        self._temp_dir: Optional[Path] = None
        self._audio_recorders: List[_WasapiWavRecorder] = []
        self._video_start_perf: float = 0.0
        self._video_first_frame_perf: Optional[float] = None
        self._lock = threading.Lock()
        self._stopping = False
        self._finalizing = False
        self._stop_done_event = threading.Event()
        self._stop_done_event.set()
        self._last_saved_path: Optional[Path] = None
        # 暫停功能：一次錄影（工作階段）由一或多段組成
        self._session: Optional[dict] = None
        self._segments: List[_Segment] = []
        self._seg_index = 0
        self._paused = False
        self._transition = False  # 暫停或繼續的切換進行中

    def is_recording(self) -> bool:
        """錄影工作階段進行中（含暫停中），尚未按下停止。"""
        with self._lock:
            return self._session is not None and not self._finalizing

    def is_busy(self) -> bool:
        """錄影進行中、暫停中或正在封裝／混流收尾中皆回傳 True。"""
        with self._lock:
            return self._finalizing or self._session is not None

    def wait_until_idle(self, timeout: Optional[float] = None) -> bool:
        """等待正在進行中的停止與混流收尾執行緒完成。"""
        return self._stop_done_event.wait(timeout=timeout)

    def list_audio_inputs(self) -> List[str]:
        """優先透過 Windows WASAPI (SoundCard) 即時列出所有麥克風（免等下載 FFmpeg），再以 FFmpeg 備援。"""
        devices: List[str] = []
        try:
            import soundcard as sc

            for mic in sc.all_microphones(include_loopback=False):
                name = str(mic.name).strip()
                if name and name not in devices:
                    devices.append(name)
            if devices:
                return devices
        except Exception:
            pass

        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg:
            return devices
        try:
            res = subprocess.run(
                [str(ffmpeg), "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
                creationflags=CREATE_NO_WINDOW,
            )
            combined = f"{res.stdout}\n{res.stderr}"
            in_audio = False
            for line in combined.splitlines():
                if "DirectShow audio devices" in line:
                    in_audio = True
                    continue
                if "DirectShow video devices" in line:
                    in_audio = False
                    continue
                if "(audio)" in line or in_audio:
                    if "Alternative name" in line:
                        continue
                    match = re.search(r'"([^"]+)"', line)
                    if match:
                        dev_name = match.group(1).strip()
                        if dev_name and dev_name not in devices:
                            devices.append(dev_name)
        except Exception:
            pass
        return devices

    def get_default_speaker_name(self) -> str:
        """取得目前 Windows 預設播放裝置（供系統聲音內錄顯示）。"""
        try:
            import soundcard as sc

            spk = sc.default_speaker()
            return str(spk.name) if spk else tr("系統預設喇叭")
        except Exception:
            return tr("系統預設喇叭")

    def build_ffmpeg_command(
        self,
        ffmpeg_path: Path,
        options: ScreenRecordOptions,
        output_path: Path,
        include_dshow_mic: bool = False,
        resolved_region: Optional[Tuple[int, int, int, int]] = None,
        crash_safe: bool = False,
    ) -> List[str]:
        """組合高畫質 H.264 MP4 電腦螢幕錄影的完整 FFmpeg 視訊指令。

        crash_safe=True 時改寫為分段式 MP4（fragmented MP4）：即使程式被強制結束、來不及寫入檔尾，
        已錄製的片段仍可播放，供下次啟動時救回；正式成品仍會在混流時重新封裝為一般 MP4。
        """
        cmd: List[str] = [
            str(ffmpeg_path),
            "-y",
            "-hide_banner",
            "-nostats",
            # 以 info 等級輸出並標記等級：用來偵測第一格擷取時間（音畫同步），執行紀錄只記錄警告與錯誤
            "-loglevel",
            "level+info",
            "-f",
            "gdigrab",
            "-framerate",
            str(int(options.fps)),
            "-draw_mouse",
            "1" if options.draw_mouse else "0",
        ]

        if options.mode in ("region", "window"):
            x, y, w, h = resolved_region if resolved_region is not None else normalize_even_region(options.region)
            cmd.extend(["-offset_x", str(x), "-offset_y", str(y), "-video_size", f"{w}x{h}"])
        else:
            # 全螢幕模式明確鎖定主螢幕範圍，避免多螢幕環境把全部螢幕拼接成超寬畫面
            px, py, pw, ph = resolved_region if resolved_region is not None else get_primary_monitor_bounds()
            pw = max(64, pw - (pw % 2))
            ph = max(64, ph - (ph % 2))
            cmd.extend(["-offset_x", str(px), "-offset_y", str(py), "-video_size", f"{pw}x{ph}"])

        cmd.extend(["-i", "desktop"])

        has_dshow = bool(include_dshow_mic and options.mic_enabled and options.mic_device.strip())
        if has_dshow:
            cmd.extend(["-f", "dshow", "-i", f"audio={options.mic_device.strip()}"])

        crf = self.QUALITY_TO_CRF.get(options.quality, "18")
        cmd.extend(
            [
                "-c:v",
                "libx264",
                "-crf",
                crf,
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            ]
        )

        if has_dshow:
            cmd.extend(["-c:a", "aac", "-b:a", "192k"])

        if crash_safe:
            # 每 2 秒一個關鍵影格並依關鍵影格分段，強制結束時最多只遺失約 2 秒畫面
            cmd.extend(
                [
                    "-g",
                    str(max(2, int(options.fps) * 2)),
                    "-movflags",
                    "+frag_keyframe+empty_moov+default_base_moof",
                ]
            )

        cmd.append(str(output_path))
        return cmd

    def is_paused(self) -> bool:
        with self._lock:
            return self._session is not None and self._paused

    def start_recording(
        self,
        options: ScreenRecordOptions,
        log_cb: LogCallback = None,
        on_exit: ExitCallback = None,
    ) -> tuple[bool, str, Optional[Path]]:
        """啟動高畫質電腦螢幕錄影（支援系統聲音內錄、耳機麥克風雙軌收音與暫停）。"""
        if self.is_busy():
            return False, tr("前一段錄影正在進行或合成封裝中，請稍候完成後再開始新錄影。"), self._output_path

        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg:
            msg = tr("尚未安裝 FFmpeg 錄影核心，請先按下上方「一鍵下載並安裝核心」。")
            self._log(log_cb, msg)
            return False, msg, None

        # 解析可寫入的儲存資料夾（若自訂路徑失效會自動回退預設 captures/）
        try:
            captures_dir = resolve_captures_dir(log_cb=log_cb)
            captures_dir.mkdir(parents=True, exist_ok=True)
        except Exception as exc:
            msg = tr("無法存取錄影儲存資料夾：{error}", error=exc)
            self._log(log_cb, msg)
            return False, msg, None

        # 驗證與虛擬桌面交集裁切，避免超出螢幕邊界導致 FFmpeg 立即失敗
        resolved_region: Optional[Tuple[int, int, int, int]] = None
        if options.mode in ("region", "window"):
            resolved_region = clamp_region_to_virtual_screen(options.region)
            if resolved_region is None:
                msg = tr("錄影區域超出螢幕範圍或尺寸小於 64x64，請重新框選或將目標視窗移回螢幕內。")
                self._log(log_cb, msg)
                return False, msg, None
        else:
            resolved_region = get_primary_monitor_bounds()

        final_out = _unique_output_path(captures_dir, "ScreenRecord", ".mp4")

        try:
            # 每一段錄影都先寫進暫存資料夾（建在儲存資料夾底下，同磁碟機），停止時再合成為單一 MP4
            temp_dir = Path(tempfile.mkdtemp(prefix=TEMP_DIR_PREFIX, dir=str(captures_dir)))
            set_hidden_attribute(temp_dir)
        except Exception as exc:
            msg = tr("無法建立錄影暫存資料夾：{error}", error=exc)
            self._log(log_cb, msg)
            return False, msg, None

        if options.mode == "fullscreen":
            mode_txt = tr("全螢幕 {size}", size=f"{resolved_region[2]}x{resolved_region[3]}")
        elif options.mode == "window":
            w_name = options.target_window_title[:24] or tr("指定程式視窗")
            mode_txt = tr("指定視窗（{name}）", name=w_name)
        else:
            mode_txt = tr("自訂區域 {size}", size=f"{resolved_region[2]}x{resolved_region[3]}")

        audio_tags = []
        if options.system_audio:
            audio_tags.append(tr("系統聲音內錄"))
        if options.mic_enabled and options.mic_device.strip():
            audio_tags.append(tr("麥克風：{name}", name=options.mic_device.strip()))
        audio_summary = tr(" ＋ ").join(audio_tags) if audio_tags else tr("純畫面無聲")

        self._log(log_cb, tr("開始電腦螢幕錄影（{mode} / {fps}FPS / {audio}），目標：{file}", mode=mode_txt, fps=options.fps, audio=audio_summary, file=final_out.name))

        with self._lock:
            self._stopping = False
            self._paused = False
            self._segments = []
            self._seg_index = 0
            self._output_path = final_out
            self._temp_dir = temp_dir
            self._session = {
                "ffmpeg": ffmpeg,
                "options": options,
                "region": resolved_region,
                "log_cb": log_cb,
                "on_exit": on_exit,
            }

        ok, err = self._start_segment()
        if not ok:
            with self._lock:
                self._session = None
                self._temp_dir = None
            self._cleanup_temp(temp_dir)
            msg = tr("啟動電腦螢幕錄影失敗：{error}", error=err)
            self._log(log_cb, msg)
            return False, msg, None
        return True, tr("正在錄製電腦螢幕（{mode} / {audio}）", mode=mode_txt, audio=audio_summary), final_out

    def _start_segment(self) -> tuple[bool, str]:
        """啟動一段錄影（開始錄影或暫停後繼續時呼叫）：FFmpeg 擷取畫面，WASAPI 同時收錄音訊。"""
        with self._lock:
            session = self._session
            temp_dir = self._temp_dir
            idx = self._seg_index
            self._seg_index += 1
        if session is None or temp_dir is None:
            return False, tr("錄影工作階段已結束")
        options: ScreenRecordOptions = session["options"]
        log_cb = session["log_cb"]

        video_target = temp_dir / f"video_{idx:02d}.mp4"
        recorders: List[_WasapiWavRecorder] = []
        if options.system_audio:
            recorders.append(_WasapiWavRecorder("", True, temp_dir / f"sys_audio_{idx:02d}.wav", on_notice=log_cb))
        if options.mic_enabled and options.mic_device.strip():
            recorders.append(
                _WasapiWavRecorder(options.mic_device.strip(), False, temp_dir / f"mic_audio_{idx:02d}.wav", on_notice=log_cb)
            )

        cmd = self.build_ffmpeg_command(
            session["ffmpeg"],
            options,
            video_target,
            include_dshow_mic=False,
            resolved_region=session["region"],
            crash_safe=True,
        )
        try:
            # 先啟動 FFmpeg（以 DPI 感知模式執行），再立即開始收錄 WASAPI 音訊
            proc = subprocess.Popen(
                cmd,
                cwd=str(session["ffmpeg"].parent),
                env=_dpi_aware_env(),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=CREATE_NO_WINDOW,
            )
            video_start_perf = time.perf_counter()
            with self._lock:
                self._video_first_frame_perf = None
            # 音訊立即開始收錄；與畫面第一格的實際時間差會在合成時依量測結果精準裁切或補齊
            for rec in recorders:
                rec.start()
        except Exception as exc:
            for rec in recorders:
                rec.stop()
            return False, str(exc)

        with self._lock:
            self._proc = proc
            self._video_temp_path = video_target
            self._audio_recorders = recorders
            self._video_start_perf = video_start_perf

        threading.Thread(
            target=self._watch_process,
            args=(proc, log_cb, session["on_exit"]),
            daemon=True,
        ).start()
        return True, ""

    @staticmethod
    def _stop_ffmpeg(proc: subprocess.Popen) -> None:
        """通知 FFmpeg 正常結束（寫入檔尾）；逾時才強制結束。"""
        try:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.write("q\n")
                proc.stdin.flush()
                proc.stdin.close()
            proc.wait(timeout=8)
        except Exception:
            try:
                parent = psutil.Process(proc.pid)
                for child in parent.children(recursive=True):
                    try:
                        child.terminate()
                    except Exception:
                        pass
                parent.terminate()
                parent.wait(timeout=3)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def _wait_transition(self, timeout: float = 20.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self._lock:
                if not self._transition:
                    return
            time.sleep(0.05)

    def pause_recording(self, log_cb: LogCallback = None) -> tuple[bool, str]:
        """暫停錄影：結束目前這一段（畫面與聲音），保留在暫存資料夾，繼續時再開新的一段。"""
        with self._lock:
            proc = self._proc
            if (
                self._session is None
                or self._paused
                or self._transition
                or self._finalizing
                or proc is None
                or proc.poll() is not None
            ):
                return False, tr("目前無法暫停錄影。")
            self._transition = True
            # 先讓監看執行緒知道這一段是正常結束，不是意外中止
            self._proc = None
            recorders = self._audio_recorders
            self._audio_recorders = []
            video = self._video_temp_path
            start_perf = self._video_start_perf
            first_frame = self._video_first_frame_perf
        try:
            self._stop_ffmpeg(proc)
            for rec in recorders:
                rec.stop()
            segment = _Segment(video, recorders, start_perf, first_frame, max(0.0, time.perf_counter() - start_perf))
            with self._lock:
                self._segments.append(segment)
                self._paused = True
            msg = tr("錄影已暫停，按下「繼續」接續錄影。")
            self._log(log_cb, msg)
            return True, msg
        finally:
            with self._lock:
                self._transition = False

    def resume_recording(self, log_cb: LogCallback = None) -> tuple[bool, str]:
        """暫停後繼續錄影：以相同的畫面大小開始新的一段（指定視窗模式會跟著視窗的新位置）。"""
        with self._lock:
            if self._session is None or not self._paused or self._transition or self._finalizing:
                return False, tr("目前無法繼續錄影。")
            self._transition = True
            session = self._session
        try:
            options: ScreenRecordOptions = session["options"]
            if options.mode == "window" and options.target_hwnd:
                rect = focus_and_get_window_rect(options.target_hwnd)
                if rect:
                    x, y, _w, _h = normalize_even_region(rect)
                    width, height = session["region"][2], session["region"][3]
                    moved = clamp_region_to_virtual_screen((x, y, width, height))
                    # 只有完整落在螢幕內時才跟著移動；大小必須和前幾段相同，最後才能無損接合
                    if moved and moved[2] == width and moved[3] == height:
                        session["region"] = moved
            ok, err = self._start_segment()
            if not ok:
                msg = tr("繼續錄影失敗：{error}", error=err)
                self._log(log_cb, msg)
                return False, msg
            with self._lock:
                self._paused = False
            msg = tr("已繼續錄影。")
            self._log(log_cb, msg)
            return True, msg
        finally:
            with self._lock:
                self._transition = False

    def _watch_process(
        self,
        proc: subprocess.Popen,
        log_cb: LogCallback,
        on_exit: ExitCallback,
    ) -> None:
        tail_lines: Deque[str] = deque(maxlen=8)
        first_frame_seen = False
        if proc.stdout:
            for raw_line in proc.stdout:
                line = raw_line.strip()
                if not line:
                    continue
                if not first_frame_seen and FIRST_FRAME_MARKER in line:
                    first_frame_seen = True
                    detected = time.perf_counter() - FIRST_FRAME_LEAD_SEC
                    with self._lock:
                        if self._proc is proc:
                            self._video_first_frame_perf = detected
                    continue
                # 只記錄警告與錯誤（info 等級的串流資訊與編碼統計不寫入執行紀錄）
                if _FFMPEG_PROBLEM_RE.search(line):
                    clean = _FFMPEG_PROBLEM_RE.sub("", line, count=1)
                    tail_lines.append(clean)
                    self._log(log_cb, f"[FFmpeg] {clean}")

        code = proc.wait()
        with self._lock:
            # 手動停止或暫停時，這一段由 stop_recording／pause_recording 負責收尾
            if self._stopping or self._proc is not proc or self._session is None:
                return
            # 非預期結束：把整個工作階段（含暫停前的各段）以「中斷保留」收尾
            self._session = None
            self._paused = False
            recorders = list(self._audio_recorders)
            start_perf = self._video_start_perf
            last = _Segment(
                self._video_temp_path,
                recorders,
                start_perf,
                self._video_first_frame_perf,
                max(0.0, time.perf_counter() - start_perf),
            )
            segments = self._segments + [last]
            self._segments = []
            self._proc = None
            self._audio_recorders = []
            self._video_temp_path = None
            temp_dir = self._temp_dir
            self._temp_dir = None
            final_out = self._output_path
            self._finalizing = True
            self._stop_done_event.clear()

        saved_path: Optional[Path] = None
        try:
            for rec in recorders:
                rec.stop()
            reason_hint = tr("（{reason}）", reason=tail_lines[-1]) if tail_lines else ""
            self._log(log_cb, tr("電腦螢幕錄影意外中止（狀態碼 {code}）{reason}，請檢視執行紀錄確認原因。", code=code, reason=reason_hint))
            if final_out is not None:
                rescue_out = final_out.with_name(f"{final_out.stem}{tr('_中斷保留')}.mp4")
                ok, _msg, path = self._finalize_segments(segments, rescue_out, temp_dir, log_cb)
                if ok and path is not None:
                    saved_path = path
                    self._log(log_cb, tr("已搶救意外中斷前的錄影畫面：{file}", file=path.name))
        except Exception as exc:
            self._log(log_cb, tr("搶救暫存影片失敗：{error}", error=exc))
        finally:
            with self._lock:
                self._finalizing = False
            self._stop_done_event.set()
        if on_exit:
            try:
                on_exit(code, saved_path)
            except Exception:
                pass

    def stop_recording(self, log_cb: LogCallback = None) -> tuple[bool, str, Optional[Path]]:
        """停止錄影並合成單一 MP4（含暫停前的各段）；具防重入保護，重複呼叫會等待同一次收尾完成。"""
        self._wait_transition()
        with self._lock:
            if self._finalizing:
                wait_ev = self._stop_done_event
                already_finalizing = True
            else:
                already_finalizing = False
                if self._session is None:
                    return False, tr("目前沒有進行中的電腦螢幕錄影。"), self._output_path
                proc = self._proc
                final_out = self._output_path
                temp_dir = self._temp_dir
                recorders = list(self._audio_recorders)
                video = self._video_temp_path
                start_perf = self._video_start_perf
                segments = list(self._segments)
                # 鎖定收尾狀態，防止重複呼叫 stop_recording 或關閉程式中斷混流
                self._stopping = True
                self._finalizing = True
                self._session = None
                self._paused = False
                self._segments = []
                self._stop_done_event.clear()

        if already_finalizing:
            wait_ev.wait()
            saved = self._last_saved_path
            if saved and saved.is_file():
                return True, tr("錄影已完成並儲存：{name}", name=saved.name), saved
            return True, tr("錄影已完成收尾。"), saved

        try:
            self._log(log_cb, tr("正在結束錄影並封裝 MP4 影片檔，請稍候..."))
            if proc is not None:
                # 先安全結束 FFmpeg（讓音訊完整涵蓋到最後一幀），再停止 WASAPI 錄音
                self._stop_ffmpeg(proc)
                for rec in recorders:
                    rec.stop()
                with self._lock:
                    first_frame = self._video_first_frame_perf
                segments.append(
                    _Segment(video, recorders, start_perf, first_frame, max(0.0, time.perf_counter() - start_perf))
                )

            with self._lock:
                self._proc = None
                self._audio_recorders = []
                self._video_temp_path = None
                self._temp_dir = None

            return self._finalize_segments(segments, final_out, temp_dir, log_cb)
        finally:
            with self._lock:
                self._finalizing = False
            self._stop_done_event.set()

    def _finalize_segments(
        self,
        segments: List["_Segment"],
        final_out: Path,
        temp_dir: Optional[Path],
        log_cb: LogCallback = None,
        check_black: bool = True,
    ) -> tuple[bool, str, Optional[Path]]:
        """把各段錄影合成為單一 MP4：每段先各自對齊並合成聲音，再無損接合。

        任何一步失敗都盡量保留已錄內容：聲音合成失敗改存純畫面，接合失敗改存成多個分段檔案。
        保留檔仍在暫存資料夾時不會刪除暫存資料夾。
        """
        valid = [s for s in segments if s.video is not None and s.video.is_file() and s.video.stat().st_size > 1024]
        total_elapsed = max(1.0, sum(s.elapsed for s in valid)) if valid else 1.0
        if not valid:
            self._last_saved_path = None
            self._cleanup_temp(temp_dir)
            msg = tr("已停止錄影（未產生有效檔案，請檢視執行紀錄）。")
            self._log(log_cb, msg)
            return False, msg, final_out

        final_out.parent.mkdir(parents=True, exist_ok=True)
        has_audio = any(getattr(s, "recorders", None) for s in valid)
        if len(valid) > 1:
            self._log(log_cb, tr("正在接合 {count} 段錄影...", count=len(valid)))

        # 1. 每段各自合成（單段直接輸出為最終檔名）
        parts: List[Path] = []
        audio_error: Optional[str] = None
        for idx, seg in enumerate(valid):
            out = final_out if len(valid) == 1 else temp_dir / f"part_{idx:02d}.mp4"
            ok, err = self._finalize_one_segment(seg, out, has_audio, log_cb)
            if not ok:
                audio_error = err or tr("FFmpeg 回傳狀態碼 {code}", code="?")
                break
            parts.append(out)

        saved: Optional[Path] = None
        msg = ""
        ok_result = True
        if audio_error is None:
            if len(parts) == 1:
                saved = parts[0]
            elif self._concat_parts(parts, final_out, total_elapsed):
                saved = final_out
            else:
                # 各段都已含聲音，只是無法接合：直接分段保存，保留聲音
                saved_parts = self._save_parts_separately(parts, final_out)
                if saved_parts:
                    self._cleanup_temp(temp_dir)
                    self._last_saved_path = saved_parts[0]
                    msg = tr("各段錄影無法接合，已分別儲存為 {count} 個檔案：{name} 等。", count=len(saved_parts), name=saved_parts[0].name)
                    self._log(log_cb, msg)
                    return True, msg, saved_parts[0]
                saved = None
                audio_error = tr("無法接合各段錄影")

        if saved is None:
            # 2. 備援：改存純畫面（仍盡量接成一個檔案），接合失敗則分段保存
            ok_result, msg, saved = self._salvage_video_only(
                valid, final_out, temp_dir, total_elapsed, audio_error, log_cb, has_audio=has_audio
            )
            if saved is not None and temp_dir is not None and temp_dir in saved.parents:
                self._last_saved_path = saved
                return ok_result, msg, saved
            self._cleanup_temp(temp_dir)
            self._last_saved_path = saved
            return ok_result, msg, saved

        self._cleanup_temp(temp_dir)
        self._last_saved_path = saved
        self._log(log_cb, tr("錄影已完成並儲存至：{path}", path=saved))
        ui_msg = tr("錄影已完成並儲存：{name}", name=saved.name)
        if check_black and self._is_mostly_black(saved, total_elapsed):
            self._log(log_cb, tr(BLACK_SCREEN_HINT))
            ui_msg = f"{ui_msg}{tr('。')}{tr(BLACK_SCREEN_HINT)}"
        return True, ui_msg, saved

    def _finalize_one_segment(
        self, seg: "_Segment", out: Path, session_has_audio: bool, log_cb: LogCallback
    ) -> tuple[bool, str]:
        recorders = list(getattr(seg, "recorders", None) or [])
        valid_recorders = [
            r for r in recorders if r.out_wav.is_file() and r.frames_written > 0 and r.out_wav.stat().st_size > 44
        ]
        for r in recorders:
            if getattr(r, "error", None):
                self._log(log_cb, tr("音訊收錄提示：{error}", error=r.error))
            if getattr(r, "discontinuity_count", 0) > 0:
                self._log(log_cb, tr("音訊緩衝提醒：錄影期間發生 {count} 次微小音訊中斷。", count=r.discontinuity_count))

        if valid_recorders:
            offsets = self._compute_audio_offsets(valid_recorders, seg.start_perf, seg.first_frame_perf, log_cb)
            return self._mux_video_and_audio(
                seg.video, valid_recorders, out, elapsed_sec=seg.elapsed, log_cb=log_cb, offsets=offsets
            )
        if session_has_audio:
            # 這一段沒有可用的音訊（例如裝置中途失效）：補上靜音軌，各段格式一致才能接合
            return self._mux_with_silence(seg.video, out, seg.elapsed)
        # 保留原始分段：後面若有一段失敗，備援流程仍需要每一段的原始畫面
        if self._remux_to_standard_mp4(seg.video, out, seg.elapsed, keep_src=True):
            return True, ""
        try:
            shutil.copy2(str(seg.video), str(out))
            return True, ""
        except Exception as exc:
            # 複製到一半失敗（例如磁碟已滿）：刪掉不完整的檔案，避免留下無法播放的影片
            try:
                out.unlink(missing_ok=True)
            except Exception:
                pass
            return False, str(exc)

    @staticmethod
    def _save_parts_separately(parts: List[Path], final_out: Path) -> List[Path]:
        """把各段依序搬移為「原檔名_第N段.mp4」，回傳成功保存的檔案。"""
        saved: List[Path] = []
        for num, part in enumerate(parts, start=1):
            dst = final_out.with_name(f"{final_out.stem}{tr('_第{n}段', n=num)}.mp4")
            for idx in range(1, 1000):
                if not dst.exists():
                    break
                dst = final_out.with_name(f"{final_out.stem}{tr('_第{n}段', n=num)}_{idx}.mp4")
            try:
                shutil.move(str(part), str(dst))
                saved.append(dst)
            except Exception:
                pass
        return saved

    def _salvage_video_only(
        self,
        segments: List["_Segment"],
        final_out: Path,
        temp_dir: Optional[Path],
        total_elapsed: float,
        reason: Optional[str],
        log_cb: LogCallback,
        has_audio: bool = True,
    ) -> tuple[bool, str, Optional[Path]]:
        # 本來就沒有錄聲音時，保留原檔名，也不提「音訊合成失敗」
        target = final_out.with_name(f"{final_out.stem}{tr('_無音訊')}.mp4") if has_audio else final_out
        videos: List[Path] = []
        for idx, seg in enumerate(segments):
            if not seg.video.is_file():
                continue
            if temp_dir is not None:
                out = temp_dir / f"vpart_{idx:02d}.mp4"
                if self._remux_to_standard_mp4(seg.video, out, seg.elapsed):
                    videos.append(out)
                    continue
            videos.append(seg.video)
        if not videos:
            self._last_saved_path = None
            return False, tr("已停止錄影（未產生有效檔案，請檢視執行紀錄）。"), final_out

        if len(videos) == 1 or self._concat_parts(videos, target, total_elapsed):
            try:
                if len(videos) == 1:
                    shutil.move(str(videos[0]), str(target))
                if has_audio:
                    msg = tr("音訊合成失敗（{error}），已保留完整純畫面影片：{name}", error=reason, name=target.name)
                else:
                    msg = tr("錄影已儲存：{name}（轉換為標準 MP4 時發生問題：{error}，影片仍可播放）", name=target.name, error=reason)
                self._log(log_cb, msg)
                return True, msg, target
            except Exception as move_exc:
                msg = tr("音訊合成失敗且搬移暫存檔異常（{error}），原始影片保留於：{path}", error=move_exc, path=videos[0])
                self._log(log_cb, msg)
                return False, msg, videos[0]

        # 無法接合：分段各自保存，不遺失任何一段
        saved_parts = self._save_parts_separately(videos, final_out)
        if not saved_parts:
            msg = tr("無法將錄影檔搬移至目的地（{error}），原始影片已保留於：{path}", error=reason, path=videos[0])
            self._log(log_cb, msg)
            return False, msg, videos[0]
        msg = tr("各段錄影無法接合，已分別儲存為 {count} 個檔案：{name} 等。", count=len(saved_parts), name=saved_parts[0].name)
        self._log(log_cb, msg)
        return True, msg, saved_parts[0]

    def _concat_parts(self, parts: List[Path], out: Path, elapsed_sec: float) -> bool:
        """以 FFmpeg concat 無損接合多段 MP4（各段編碼參數相同），成功才原子替換為 out。"""
        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg or not parts:
            return False
        list_file = parts[0].parent / "concat_list.txt"
        tmp = out.with_name(f"{out.stem}.muxing.mp4")
        try:
            lines = []
            for part in parts:
                safe = part.resolve().as_posix().replace("'", "'\\''")
                lines.append(f"file '{safe}'")
            list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
            res = subprocess.run(
                [
                    str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", str(list_file),
                    "-map", "0", "-c", "copy", "-movflags", "+faststart", str(tmp),
                ],
                capture_output=True,
                timeout=max(300, int(elapsed_sec) + 120),
                creationflags=CREATE_NO_WINDOW,
            )
            if res.returncode == 0 and tmp.is_file() and tmp.stat().st_size > 1024:
                os.replace(tmp, out)
                return True
        except Exception:
            pass
        finally:
            try:
                list_file.unlink(missing_ok=True)
            except Exception:
                pass
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass
        return False

    def _mux_with_silence(self, video: Path, out: Path, elapsed_sec: float) -> tuple[bool, str]:
        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg:
            return False, tr("找不到 FFmpeg 執行檔")
        tmp = out.with_name(f"{out.stem}.muxing.mp4")
        try:
            res = subprocess.run(
                [
                    str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(video), "-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo",
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(tmp),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=max(300, int(elapsed_sec * 2.0) + 120),
                creationflags=CREATE_NO_WINDOW,
            )
            if res.returncode == 0 and tmp.is_file() and tmp.stat().st_size > 1024:
                os.replace(tmp, out)
                return True, ""
            tmp.unlink(missing_ok=True)
            return False, res.stderr.strip() or tr("FFmpeg 回傳狀態碼 {code}", code=res.returncode)
        except Exception as exc:
            try:
                tmp.unlink(missing_ok=True)
            except Exception:
                pass
            return False, str(exc)

    def _mux_video_and_audio(
        self,
        video_path: Path,
        recorders: List[_WasapiWavRecorder],
        final_out: Path,
        elapsed_sec: float = 60.0,
        log_cb: LogCallback = None,
        offsets: Optional[List[float]] = None,
    ) -> tuple[bool, str]:
        """將視訊軌 (-c:v copy 無損) 與 1~2 條 WAV 音訊軌安全原子合成為最終 MP4。

        - 先輸出到同資料夾的 .muxing.mp4，確認成功後才原子替換為最終檔名。
        - 音軌先以 apad 補足靜音再配合 -shortest，輸出長度一律等於畫面長度：音訊提早中斷不會截斷影片，
          停止或暫停時 FFmpeg 收尾期間多錄到的聲音也會被裁掉，多段接合時不會在接合點出現定格與多餘的聲音。
        - 依錄影長度動態計算逾時，避免長時間高畫質錄影被 60 秒截斷。
        - offsets[i]：第 i 條音軌開始收錄的時間減去畫面第一格的時間（秒）。負值代表音訊較早開始，
          裁掉開頭多出的部分；正值代表音訊較晚開始，在開頭補上靜音，使聲音與畫面對齊。
        """
        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg:
            return False, tr("找不到 FFmpeg 執行檔")

        wav_paths = [r.out_wav for r in recorders]
        self._log(log_cb, tr("正在高速合成畫面與 {count} 條音訊軌至 MP4...", count=len(wav_paths)))

        mux_tmp = final_out.with_name(f"{final_out.stem}.muxing.mp4")
        cmd: List[str] = [str(ffmpeg), "-y", "-hide_banner", "-loglevel", "warning", "-i", str(video_path)]
        for wp in wav_paths:
            cmd.extend(["-i", str(wp)])

        cmd.extend(
            [
                "-filter_complex",
                build_audio_sync_filter(len(wav_paths), offsets) + ";[aout]apad[apad]",
                "-map",
                "0:v:0",
                "-map",
                "[apad]",
                "-shortest",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
            ]
        )
        cmd.append(str(mux_tmp))

        # 動態逾時：至少 5 分鐘，長時間錄影自動放寬
        mux_timeout = max(300, int(elapsed_sec * 2.0) + 120)

        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=mux_timeout,
                creationflags=CREATE_NO_WINDOW,
            )
            if res.returncode == 0 and mux_tmp.is_file() and mux_tmp.stat().st_size > 1024:
                os.replace(mux_tmp, final_out)
                return True, ""

            err_msg = res.stderr.strip() or tr("FFmpeg 回傳狀態碼 {code}", code=res.returncode)
            self._log(log_cb, tr("音訊混流失敗：{error}", error=err_msg))
            mux_tmp.unlink(missing_ok=True)
            return False, err_msg
        except subprocess.TimeoutExpired:
            self._log(log_cb, tr("音訊混流逾時（超過 {seconds} 秒）。", seconds=mux_timeout))
            mux_tmp.unlink(missing_ok=True)
            return False, tr("音訊合成逾時")
        except Exception as exc:
            self._log(log_cb, tr("音訊混流發生錯誤：{error}", error=exc))
            mux_tmp.unlink(missing_ok=True)
            return False, str(exc)

    def _compute_audio_offsets(
        self,
        recorders: List[_WasapiWavRecorder],
        video_start_perf: float,
        first_frame_perf: Optional[float],
        log_cb: LogCallback = None,
    ) -> List[float]:
        """計算每條音軌開始收錄時間與畫面第一格的時間差（秒），並寫入執行紀錄供排查。"""
        if first_frame_perf is not None:
            video_t0 = first_frame_perf
            source = tr("實測第一格時間")
        elif video_start_perf:
            video_t0 = video_start_perf + FALLBACK_FIRST_FRAME_DELAY_SEC
            source = tr("估計值")
        else:
            return [0.0] * len(recorders)

        offsets: List[float] = []
        notes: List[str] = []
        for rec in recorders:
            if rec.start_perf is None:
                offsets.append(0.0)
                continue
            off = rec.start_perf - video_t0
            offsets.append(off)
            label = tr("系統聲音") if getattr(rec, "is_loopback", False) else tr("麥克風")
            notes.append(f"{label} {off * 1000:+.0f} ms")
        if notes:
            self._log(log_cb, tr("音畫同步校正（{source}）：{notes}", source=source, notes=tr("、").join(notes)))
        return offsets

    def _remux_to_standard_mp4(self, src: Path, dst: Path, elapsed_sec: float = 60.0, keep_src: bool = False) -> bool:
        """把分段式 MP4 無損（-c copy）重新封裝為一般 MP4（含 faststart），成功才原子替換為 dst。"""
        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg:
            return False
        tmp = dst.with_name(f"{dst.stem}.muxing.mp4")
        cmd = [
            str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-map", "0", "-c", "copy", "-movflags", "+faststart", str(tmp),
        ]
        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                timeout=max(300, int(elapsed_sec) + 120),
                creationflags=CREATE_NO_WINDOW,
            )
            if res.returncode == 0 and tmp.is_file() and tmp.stat().st_size > 1024:
                os.replace(tmp, dst)
                if not keep_src:
                    src.unlink(missing_ok=True)
                return True
        except Exception:
            pass
        try:
            tmp.unlink(missing_ok=True)
        except Exception:
            pass
        return False

    def _is_mostly_black(self, video: Path, duration_sec: float) -> bool:
        """抽樣影片中段數個畫面，判斷是否幾乎全黑（常見於錄製受 DRM 保護的串流影片）。

        只用於事後提示，不影響錄影成品；任何錯誤一律視為「不是黑畫面」。
        """
        ffmpeg = self.binary_manager.get_ffmpeg_path()
        if not ffmpeg or duration_sec < 2.0:
            return False
        width, height = 64, 36
        pixel_count = width * height
        valid = 0
        black = 0
        for frac in BLACK_SAMPLE_POINTS:
            ts = max(0.0, min(duration_sec * frac, duration_sec - 0.5))
            try:
                res = subprocess.run(
                    [
                        str(ffmpeg), "-v", "error", "-ss", f"{ts:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", f"scale={width}:{height}",
                        "-pix_fmt", "yuv420p", "-f", "rawvideo", "-",
                    ],
                    capture_output=True,
                    timeout=20,
                    creationflags=CREATE_NO_WINDOW,
                )
            except Exception:
                continue
            luma = res.stdout[:pixel_count]
            if res.returncode != 0 or len(luma) < pixel_count:
                continue
            valid += 1
            dark_ratio = float(np.count_nonzero(np.frombuffer(luma, dtype=np.uint8) <= BLACK_LUMA_MAX)) / pixel_count
            if dark_ratio >= BLACK_PIXEL_RATIO:
                black += 1
        return valid >= 3 and black >= valid * 0.8

    def recover_orphan_recordings(self, captures_dirs, log_cb: LogCallback = None) -> List[Path]:
        """啟動時救回上次程式被強制結束而殘留在 .qpm_rec_* 暫存資料夾的錄影，並清除無用暫存檔。

        - 只處理最後修改時間超過 ORPHAN_MIN_AGE_SEC 的資料夾，避免動到另一個執行中程式正在寫入的錄影。
        - 救回的影片命名為 ScreenRecord_<錄影開始時間>_中斷復原.mp4，放在原儲存資料夾。
        - 搬移失敗（例如檔案仍被殘留的 FFmpeg 占用）時保留原資料夾，下次啟動再試。
        """
        recovered: List[Path] = []
        now = time.time()
        with self._lock:
            active_temp = self._temp_dir

        seen = set()
        for raw_dir in captures_dirs:
            try:
                base_dir = Path(raw_dir).resolve()
            except Exception:
                continue
            if base_dir in seen or not base_dir.is_dir():
                continue
            seen.add(base_dir)

            # 1. 混流中斷留下的殘缺 .muxing.mp4（原始影片仍在暫存資料夾，可安全刪除）
            for leftover in base_dir.glob("*.muxing.mp4"):
                try:
                    if now - leftover.stat().st_mtime > ORPHAN_MIN_AGE_SEC:
                        leftover.unlink()
                except Exception:
                    pass

            # 2. 殘留的錄影暫存資料夾
            for temp_dir in base_dir.glob(f"{TEMP_DIR_PREFIX}*"):
                if not temp_dir.is_dir():
                    continue
                if active_temp is not None and temp_dir.resolve() == active_temp.resolve():
                    continue
                try:
                    items = list(temp_dir.iterdir())
                    newest = max([temp_dir.stat().st_mtime] + [p.stat().st_mtime for p in items])
                except Exception:
                    continue
                if now - newest < ORPHAN_MIN_AGE_SEC:
                    continue

                segments = self._orphan_segments(temp_dir)
                if segments:
                    started = datetime.fromtimestamp(temp_dir.stat().st_ctime)
                    target = _unique_output_path(base_dir, "ScreenRecord", f"{tr('_中斷復原')}.mp4", when=started)
                    try:
                        ok, _msg, saved = self._finalize_segments(segments, target, temp_dir, check_black=False)
                    except Exception as exc:
                        ok, saved = False, None
                        self._log(log_cb, tr("暫存錄影目前無法救回（{error}），將於下次啟動再試：{path}", error=exc, path=temp_dir))
                    if ok and saved is not None:
                        recovered.append(saved)
                        self._log(log_cb, tr("已救回上次未正常結束的錄影：{file}", file=saved.name))
                    continue
                self._cleanup_temp(temp_dir)
        return recovered

    @staticmethod
    def _orphan_segments(temp_dir: Path) -> List[_Segment]:
        """讀取殘留暫存資料夾中的各段錄影（相容舊版單段命名 video_only.mp4 / sys_audio.wav）。

        WAV 每次寫入都會即時更新檔頭，程式被強制結束後仍可讀取，因此連同聲音一起救回。
        """
        pairs: List[Tuple[Path, List[Path]]] = []
        legacy = temp_dir / "video_only.mp4"
        if legacy.is_file():
            pairs.append((legacy, [temp_dir / "sys_audio.wav", temp_dir / "mic_audio.wav"]))
        for video in sorted(temp_dir.glob("video_[0-9][0-9].mp4")):
            idx = video.stem.split("_")[-1]
            pairs.append((video, [temp_dir / f"sys_audio_{idx}.wav", temp_dir / f"mic_audio_{idx}.wav"]))

        segments: List[_Segment] = []
        for video, wavs in pairs:
            if not video.is_file() or video.stat().st_size <= 1024:
                continue
            tracks = [
                SimpleNamespace(out_wav=w, frames_written=1, error=None, discontinuity_count=0, start_perf=None, is_loopback=False)
                for w in wavs
                if w.is_file() and w.stat().st_size > 44
            ]
            segments.append(_Segment(video, tracks, 0.0, None, 3600.0))
        return segments

    @staticmethod
    def _cleanup_temp(temp_dir: Optional[Path]) -> None:
        if not temp_dir or not temp_dir.exists():
            return
        for _ in range(3):
            try:
                for item in temp_dir.iterdir():
                    item.unlink(missing_ok=True)
                temp_dir.rmdir()
                return
            except Exception:
                time.sleep(0.2)

    @staticmethod
    def _log(cb: LogCallback, message: str) -> None:
        if cb:
            try:
                cb(message)
            except Exception:
                pass
