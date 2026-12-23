"""
Preparation propre et modulaire du dataset Phase-4 pour les modeles IA (Groupe 1).

Fonctionnalites :
- Lit les 5 sessions propres de phase-4 (Normal x3, Serrage, Avec feuilles)
  en excluant uploads-normal-micro-decale-23min.
- Apparie audio (.wav), accelerometre (.csv) et relais Reed (laps_index.csv)
  par index de segment (100% des paires recuperees).
- Nettoie l'audio : suppression composante continue, filtres coupe-bande (notch)
  sur les raies parasites USB 1000 / 2000 / 3000 Hz, normalisation RMS par segment
  (elimine le biais de gain micro entre sessions).
- Genere des representations 2D standardisees (spectrogramme, mel-spectrogramme ou MFCC)
  avec echelle globale fixe calculee UNIQUEMENT sur le Train (zero data leakage).
- Extrait un tableau de features chiffrees (bandes de frequences + accel 3D + vitesse
  de rotation) pour l'Arbre de decision et l'analyse d'importance.
- Decoupage Train / Val / Test strict sans fuite de donnees (session Normal-42min
  100% en Test + decoupage chronologique avec marge d'embargo de 15 segments).
"""

import argparse
import glob
import json
import os
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from scipy import signal
from scipy.fft import dct
from scipy.io import wavfile

warnings.filterwarnings("ignore")

CLASS_MAP = {
    "Normal": 0,
    "Serrage": 1,
    "Feuilles": 2,
}
ID_TO_CLASS = {v: k for k, v in CLASS_MAP.items()}

# Sessions retenues (phase-4 uniquement, sans uploads-normal-micro-decale-23min)
# Strategie de split sans fuite temporelle :
#   - uploads-normal-1h      : 85% train, embargo, 15% val  (Normal gain fort)
#   - uploads-normal-42min   : 100% test                    (Normal gain fort, session jamais vue!)
#   - uploads-normal         : 70% train, embargo, 15% val, embargo, 15% test (Normal gain faible)
#   - uploads-serrage-40min  : 70% train, embargo, 15% val, embargo, 15% test
#   - uploads-avec-feuilles  : 70% train, embargo, 15% val, embargo, 15% test
SESSIONS_CONFIG = [
    {"folder": "uploads-normal-1h", "class_name": "Normal", "split_mode": "train_val"},
    {"folder": "uploads-normal-42min", "class_name": "Normal", "split_mode": "all_test"},
    {"folder": "uploads-normal", "class_name": "Normal", "split_mode": "train_val_test"},
    {"folder": "uploads-serrage-40min", "class_name": "Serrage", "split_mode": "train_val_test"},
    {"folder": "uploads-avec-feuilles", "class_name": "Feuilles", "split_mode": "train_val_test"},
]

LAPS_PER_SEGMENT = 5
EMBARGO_SEGMENTS = 15


def parse_segment_index(filepath: str) -> int:
    match = re.search(r"_(\d+)\.[^.]+$", os.path.basename(filepath))
    if not match:
        raise ValueError(f"Index introuvable dans le nom de fichier : {filepath}")
    return int(match.group(1))


def load_wav_centered(filepath: str):
    sr, raw = wavfile.read(filepath)
    if raw.ndim > 1:
        raw = raw[:, 0]
    if raw.dtype == np.uint8:
        x = (raw.astype(np.float64) - 128.0) / 128.0
    elif np.issubdtype(raw.dtype, np.integer):
        info = np.iinfo(raw.dtype)
        x = raw.astype(np.float64) / max(abs(info.min), info.max)
    else:
        x = raw.astype(np.float64)
    x = x - np.mean(x)
    return sr, x


def precompute_usb_notch_filters(sr: int, freqs=(1000.0, 2000.0, 3000.0), q: float = 30.0):
    nyq = sr / 2.0
    return [signal.iirnotch(w0=f0, Q=q, fs=sr) for f0 in freqs if 0 < f0 < nyq]


def apply_usb_notch_filters(x: np.ndarray, filters) -> np.ndarray:
    y = x
    for b, a in filters:
        y = signal.filtfilt(b, a, y)
    return y


def hz_to_mel(hz):
    return 2595.0 * np.log10(1.0 + hz / 700.0)


def mel_to_hz(mel):
    return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)


def build_mel_filterbank(sr: int, n_fft: int, n_mels: int, fmin: float, fmax: float) -> np.ndarray:
    n_bins = n_fft // 2 + 1
    mels = np.linspace(hz_to_mel(fmin), hz_to_mel(fmax), n_mels + 2)
    hz_points = mel_to_hz(mels)
    bins = np.floor((n_fft + 1) * hz_points / sr).astype(int)
    bins = np.clip(bins, 0, n_bins - 1)

    fb = np.zeros((n_mels, n_bins), dtype=np.float64)
    for m in range(1, n_mels + 1):
        left, center, right = bins[m - 1], bins[m], bins[m + 1]
        if center == left:
            center = min(left + 1, n_bins - 1)
        if right == center:
            right = min(center + 1, n_bins - 1)
        for k in range(left, center):
            fb[m - 1, k] = (k - left) / max(1, (center - left))
        for k in range(center, right):
            fb[m - 1, k] = (right - k) / max(1, (right - center))
    return fb


def compute_2d_representation(
    x: np.ndarray,
    sr: int,
    mode: str = "spectrogram",
    fmax: float = 2000.0,
    nperseg: int = 256,
    noverlap: int = 192,
    img_size: int = 64,
    mel_fb: np.ndarray = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Calcule la matrice 2D (img_size x img_size) avant normalisation globale dB,
    ainsi que la PSD Welch pour l'extraction de features frequentielles.
    """
    n_seg = min(nperseg, len(x))
    n_ov = min(noverlap, n_seg - 1)
    freqs, _, Sxx = signal.spectrogram(
        x, fs=sr, window="hann", nperseg=n_seg, noverlap=n_ov, mode="psd"
    )

    if mode == "spectrogram":
        mask = freqs <= fmax
        mat = 10.0 * np.log10(np.maximum(Sxx[mask, :], 1e-12))
    elif mode == "mel":
        mel_power = mel_fb @ Sxx
        mat = 10.0 * np.log10(np.maximum(mel_power, 1e-12))
    elif mode == "mfcc":
        mel_power = mel_fb @ Sxx
        log_mel = np.log(np.maximum(mel_power, 1e-12))
        mat = dct(log_mel, type=2, axis=0, norm="ortho")[:20, :]
    else:
        raise ValueError(f"Mode inconnu : {mode}")

    # Redimensionnement bilineaire propre en (img_size, img_size) avec basses frequences en bas
    mat_flipped = np.flipud(mat).astype(np.float32)
    pil_img = Image.fromarray(mat_flipped, mode="F")
    resized = pil_img.resize((img_size, img_size), resample=Image.BILINEAR)
    img_2d = np.asarray(resized, dtype=np.float32)

    f_psd, pxx = signal.welch(x, fs=sr, nperseg=min(512, len(x)))
    return img_2d, f_psd, pxx


def extract_audio_features(x: np.ndarray, sr: int, f_psd: np.ndarray, pxx: np.ndarray, fmax: float) -> dict:
    feats = {}
    mask = f_psd <= fmax
    f = f_psd[mask]
    p = np.maximum(pxx[mask], 1e-15)
    p_sum = float(np.sum(p))
    p_norm = p / p_sum

    # 8 bandes de frequences regulieres entre 0 et fmax
    edges = np.linspace(0.0, fmax, 9)
    for b in range(8):
        lo, hi = edges[b], edges[b + 1]
        bmask = (f >= lo) & (f < hi if b < 7 else f <= hi)
        bp = p[bmask]
        if len(bp) > 0:
            feats[f"band_{int(lo)}_{int(hi)}hz_rel"] = float(np.sum(bp) / p_sum)
            feats[f"band_{int(lo)}_{int(hi)}hz_db"] = float(10.0 * np.log10(np.mean(bp) + 1e-12))
        else:
            feats[f"band_{int(lo)}_{int(hi)}hz_rel"] = 0.0
            feats[f"band_{int(lo)}_{int(hi)}hz_db"] = -120.0

    # Descripteurs spectraux globaux
    centroid = float(np.sum(f * p_norm))
    bandwidth = float(np.sqrt(np.sum(((f - centroid) ** 2) * p_norm)))
    cumsum = np.cumsum(p_norm)
    rolloff_idx = int(np.searchsorted(cumsum, 0.85))
    rolloff = float(f[min(rolloff_idx, len(f) - 1)])
    flatness = float(np.exp(np.mean(np.log(p + 1e-15))) / (np.mean(p) + 1e-15))
    dom_freq = float(f[int(np.argmax(p))])

    # Descripteurs temporels (invariants au gain car x est normalise RMS)
    zcr = float(np.mean(np.abs(np.diff(np.signbit(x)))))
    rms_norm = float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    crest = float(np.max(np.abs(x)) / rms_norm)
    kurtosis = float(np.mean((x / rms_norm) ** 4))

    feats.update({
        "audio_spectral_centroid_hz": centroid,
        "audio_spectral_bandwidth_hz": bandwidth,
        "audio_spectral_rolloff85_hz": rolloff,
        "audio_spectral_flatness": flatness,
        "audio_dominant_freq_hz": dom_freq,
        "audio_zcr": zcr,
        "audio_crest_factor": crest,
        "audio_kurtosis": kurtosis,
    })
    return feats


def extract_accel_features(csv_path: str) -> dict:
    xs, ys, zs = [], [], []
    with open(csv_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 4:
                try:
                    xs.append(float(parts[1]))
                    ys.append(float(parts[2]))
                    zs.append(float(parts[3]))
                except ValueError:
                    continue
    if len(xs) < 4:
        return None

    ax = np.asarray(xs, dtype=np.float64)
    ay = np.asarray(ys, dtype=np.float64)
    az = np.asarray(zs, dtype=np.float64)

    # Acceleration dynamique (on retire la moyenne / gravite statique)
    ax_d = ax - np.mean(ax)
    ay_d = ay - np.mean(ay)
    az_d = az - np.mean(az)

    mag_d = np.sqrt(ax_d ** 2 + ay_d ** 2 + az_d ** 2)
    rms_3d = float(np.sqrt(np.mean(mag_d ** 2)))
    max_3d = float(np.max(mag_d))

    return {
        "accel_x_std": float(np.std(ax_d)),
        "accel_y_std": float(np.std(ay_d)),
        "accel_z_std": float(np.std(az_d)),
        "accel_x_p2p": float(np.ptp(ax_d)),
        "accel_y_p2p": float(np.ptp(ay_d)),
        "accel_z_p2p": float(np.ptp(az_d)),
        "accel_rms_3d": rms_3d,
        "accel_max_3d": max_3d,
        "accel_crest_3d": float(max_3d / (rms_3d + 1e-8)),
        "accel_xy_ratio": float(np.std(ax_d) / (np.std(ay_d) + 1e-8)),
        "accel_z_share": float(np.var(az_d) / (np.var(ax_d) + np.var(ay_d) + np.var(az_d) + 1e-8)),
    }


def load_laps_table(session_dir: str) -> np.ndarray:
    laps_path = os.path.join(session_dir, "laps_index.csv")
    if not os.path.exists(laps_path):
        return np.array([], dtype=np.float64)
    df = pd.read_csv(laps_path, header=None, names=["lap", "ms"])
    return df["ms"].to_numpy(dtype=np.float64)


def extract_lap_features(laps_ms: np.ndarray, seg_idx: int, audio_duration_s: float) -> dict:
    # Segment k correspond aux tours [5*k .. 5*(k+1)-1], on prend un tour precedent si dispo pour avoir 5 intervalles
    start = max(0, seg_idx * LAPS_PER_SEGMENT - 1)
    end = (seg_idx + 1) * LAPS_PER_SEGMENT
    valid_dts = np.array([], dtype=np.float64)

    if len(laps_ms) >= end and end > start + 1:
        sub = laps_ms[start:end]
        dts = np.diff(sub)
        valid_dts = dts[(dts > 100.0) & (dts < 2000.0)]

    if len(valid_dts) >= 2:
        lap_mean = float(np.mean(valid_dts))
        lap_std = float(np.std(valid_dts))
    else:
        lap_mean = float((audio_duration_s / LAPS_PER_SEGMENT) * 1000.0)
        lap_std = 0.0

    rpm = float(60000.0 / max(lap_mean, 1.0))
    return {
        "lap_ms_mean": lap_mean,
        "lap_ms_std": lap_std,
        "rpm_est": rpm,
    }


def assign_splits(n_items: int, split_mode: str, embargo: int = EMBARGO_SEGMENTS) -> list[str | None]:
    """Assigne 'train', 'val', 'test' ou None (embargo) dans l'ordre chronologique."""
    if split_mode == "all_test":
        return ["test"] * n_items

    if split_mode == "train_val":
        n_train = int(n_items * 0.85)
        splits = [None] * n_items
        for i in range(0, max(0, n_train - embargo // 2)):
            splits[i] = "train"
        for i in range(min(n_items, n_train + (embargo - embargo // 2)), n_items):
            splits[i] = "val"
        return splits

    if split_mode == "train_val_test":
        i_val_start = int(n_items * 0.70)
        i_test_start = int(n_items * 0.85)
        splits = [None] * n_items
        for i in range(0, max(0, i_val_start - embargo)):
            splits[i] = "train"
        for i in range(i_val_start, max(i_val_start, i_test_start - embargo)):
            splits[i] = "val"
        for i in range(i_test_start, n_items):
            splits[i] = "test"
        return splits

    raise ValueError(f"split_mode inconnu : {split_mode}")


def save_preview_grid(X_by_split, y_by_split, meta_df, out_path: str, mode: str, fmax: float):
    fig, axes = plt.subplots(3, 4, figsize=(14, 9), layout="constrained")
    fig.suptitle(
        f"Apercu des images d'entree IA ({mode}, 0-{int(fmax)} Hz, echelle fixe [0, 1], sans axes)",
        fontsize=13,
        fontweight="bold",
    )

    for row, cls_id in enumerate([0, 1, 2]):
        cls_name = ID_TO_CLASS[cls_id]
        # 2 exemples Train + 2 exemples Test
        samples = []
        for sp in ["train", "test"]:
            idxs = np.where(y_by_split[sp] == cls_id)[0]
            if len(idxs) >= 2:
                picks = [idxs[len(idxs) // 4], idxs[(3 * len(idxs)) // 4]]
            else:
                picks = list(idxs)
            for p in picks:
                samples.append((sp, X_by_split[sp][p, 0]))

        for col in range(4):
            ax = axes[row, col]
            if col < len(samples):
                sp, img = samples[col]
                ax.imshow(img, cmap="magma", vmin=0.0, vmax=1.0, aspect="auto")
                ax.set_title(f"{cls_name} ({sp})", fontsize=10)
            ax.axis("off")

    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main():
    script_dir = Path(__file__).resolve().parent
    default_data_dir = script_dir.parent / "acquisition" / "server-computer" / "phase-4"
    default_out_dir = script_dir / "dataset_phase4"

    parser = argparse.ArgumentParser(description="Preparation du dataset Phase-4 pour les modeles IA (Groupe 1).")
    parser.add_argument("--data-dir", type=Path, default=default_data_dir, help="Dossier source phase-4.")
    parser.add_argument("--out-dir", type=Path, default=default_out_dir, help="Dossier de sortie du dataset prepare.")
    parser.add_argument("--mode", choices=["spectrogram", "mel", "mfcc"], default="spectrogram", help="Representation 2D.")
    parser.add_argument("--img-size", type=int, default=64, help="Taille des images carrees (defaut: 64).")
    parser.add_argument("--fmax", type=float, default=2000.0, help="Frequence max analysee en Hz (defaut: 2000).")
    parser.add_argument("--no-notch", action="store_true", help="Desactive les filtres coupe-bande USB 1/2/3 kHz.")
    parser.add_argument("--no-norm", action="store_true", help="Desactive la normalisation RMS par segment.")
    parser.add_argument("--export-png", action="store_true", help="Exporte aussi toutes les images en PNG sans axes.")
    args = parser.parse_args()

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=== PREPARATION DU DATASET PHASE-4 ===")
    print(f"Source       : {args.data_dir}")
    print(f"Sortie       : {out_dir}")
    print(f"Mode 2D      : {args.mode} | Taille: {args.img_size}x{args.img_size} | fmax: {args.fmax:.0f} Hz")
    print(f"Filtre USB   : {'NON' if args.no_notch else 'OUI (1000, 2000, 3000 Hz)'}")
    print(f"Norm RMS seg : {'NON' if args.no_norm else 'OUI'}")

    mel_fb = None
    if args.mode in ("mel", "mfcc"):
        mel_fb = build_mel_filterbank(sr=8000, n_fft=256, n_mels=64, fmin=20.0, fmax=args.fmax)
    notch_cache = {}

    raw_imgs = {"train": [], "val": [], "test": []}
    labels = {"train": [], "val": [], "test": []}
    feature_rows = []
    skipped = 0

    for cfg in SESSIONS_CONFIG:
        folder = cfg["folder"]
        class_name = cfg["class_name"]
        class_id = CLASS_MAP[class_name]
        session_dir = args.data_dir / folder

        if not session_dir.is_dir():
            raise FileNotFoundError(f"Dossier introuvable : {session_dir}")

        wav_map = {parse_segment_index(p): p for p in glob.glob(str(session_dir / "audio_*.wav"))}
        csv_map = {parse_segment_index(p): p for p in glob.glob(str(session_dir / "accel_*.csv"))}
        common_indices = sorted(wav_map.keys() & csv_map.keys())
        laps_ms = load_laps_table(str(session_dir))

        splits = assign_splits(len(common_indices), cfg["split_mode"], embargo=EMBARGO_SEGMENTS)
        counts = {"train": 0, "val": 0, "test": 0}

        for pos, seg_idx in enumerate(common_indices):
            sp = splits[pos]
            if sp is None:
                continue  # Zone d'embargo entre blocs chronologiques

            wav_path = wav_map[seg_idx]
            csv_path = csv_map[seg_idx]

            try:
                sr, x_raw = load_wav_centered(wav_path)
                duration_s = len(x_raw) / sr
                if duration_s < 1.0:
                    skipped += 1
                    continue

                raw_rms = float(np.sqrt(np.mean(x_raw ** 2)))
                if raw_rms < 1e-5:
                    skipped += 1
                    continue

                accel_feats = extract_accel_features(csv_path)
                if accel_feats is None:
                    skipped += 1
                    continue

                x = x_raw
                if not args.no_notch:
                    if sr not in notch_cache:
                        notch_cache[sr] = precompute_usb_notch_filters(sr)
                    x = apply_usb_notch_filters(x, notch_cache[sr])
                if not args.no_norm:
                    rms_after = float(np.sqrt(np.mean(x ** 2)) + 1e-8)
                    x = x / rms_after

                img_2d, f_psd, pxx = compute_2d_representation(
                    x=x,
                    sr=sr,
                    mode=args.mode,
                    fmax=args.fmax,
                    img_size=args.img_size,
                    mel_fb=mel_fb,
                )

                audio_feats = extract_audio_features(x, sr, f_psd, pxx, fmax=args.fmax)
                lap_feats = extract_lap_features(laps_ms, seg_idx, duration_s)

                row = {
                    "split": sp,
                    "split_idx": counts[sp],  # temporaire, recalcule globalement apres
                    "session": folder,
                    "class_id": class_id,
                    "class_name": class_name,
                    "segment_idx": seg_idx,
                    "session_progress": round(pos / max(1, len(common_indices) - 1), 5),
                    "duration_s": round(duration_s, 4),
                    "audio_rms_raw": round(raw_rms, 6),
                }
                row.update(audio_feats)
                row.update(accel_feats)
                row.update(lap_feats)

                raw_imgs[sp].append(img_2d)
                labels[sp].append(class_id)
                feature_rows.append(row)
                counts[sp] += 1
            except Exception:
                skipped += 1
                continue

        print(
            f"  {folder:24s} ({class_name:8s}) -> "
            f"train={counts['train']:4d} | val={counts['val']:4d} | test={counts['test']:4d}",
            flush=True,
        )

    # Normalisation globale FIXE calculee STRICTEMENT sur le Train (zero data leakage)
    train_stack = np.stack(raw_imgs["train"], axis=0)
    vmin = float(np.percentile(train_stack, 2.0))
    vmax = float(np.percentile(train_stack, 99.0))
    if vmax <= vmin:
        vmax = vmin + 1.0

    X_by_split = {}
    y_by_split = {}
    for sp in ("train", "val", "test"):
        arr = np.stack(raw_imgs[sp], axis=0)
        arr_scaled = np.clip((arr - vmin) / (vmax - vmin), 0.0, 1.0).astype(np.float32)
        # Format NCHW (N, 1, H, W) pret pour PyTorch Conv2d
        X_by_split[sp] = arr_scaled[:, np.newaxis, :, :]
        y_by_split[sp] = np.array(labels[sp], dtype=np.int64)

        np.save(out_dir / f"X_{sp}.npy", X_by_split[sp])
        np.save(out_dir / f"y_{sp}.npy", y_by_split[sp])

    # Mise a jour de split_idx global pour garantir alignement 1-a-1 avec X_{split}.npy
    df_feats = pd.DataFrame(feature_rows)
    for sp in ("train", "val", "test"):
        mask = df_feats["split"] == sp
        df_feats.loc[mask, "split_idx"] = np.arange(mask.sum())
    df_feats.to_csv(out_dir / "features.csv", index=False)

    # Export optionnel en PNG sans axes
    if args.export_png:
        print("Export des images PNG sans axes...")
        for sp in ("train", "val", "test"):
            sub_df = df_feats[df_feats["split"] == sp].reset_index(drop=True)
            for i in range(len(sub_df)):
                cls_name = sub_df.loc[i, "class_name"]
                sess = sub_df.loc[i, "session"]
                seg_idx = sub_df.loc[i, "segment_idx"]
                png_dir = out_dir / "png" / sp / cls_name
                png_dir.mkdir(parents=True, exist_ok=True)
                img_u8 = (X_by_split[sp][i, 0] * 255.0).round().astype(np.uint8)
                Image.fromarray(img_u8, mode="L").save(png_dir / f"{sess}_{seg_idx:05d}.png")

    # Apercu visuel de controle
    preview_path = out_dir / "preview_spectrograms.png"
    save_preview_grid(X_by_split, y_by_split, df_feats, str(preview_path), args.mode, args.fmax)

    # Liste des colonnes features recommandees pour l'Arbre de decision
    meta_cols = {
        "split", "split_idx", "session", "class_id", "class_name",
        "segment_idx", "session_progress", "duration_s", "audio_rms_raw",
    }
    feature_cols = [c for c in df_feats.columns if c not in meta_cols]

    metadata = {
        "mode": args.mode,
        "img_size": args.img_size,
        "fmax_hz": args.fmax,
        "usb_notch_filtered": not args.no_notch,
        "rms_normalized_per_segment": not args.no_norm,
        "scale_vmin_train_p2": vmin,
        "scale_vmax_train_p99": vmax,
        "class_map": CLASS_MAP,
        "embargo_segments": EMBARGO_SEGMENTS,
        "sessions": SESSIONS_CONFIG,
        "feature_columns": feature_cols,
        "skipped_segments": skipped,
        "counts": {
            sp: {
                "total": int(len(y_by_split[sp])),
                "per_class": {
                    ID_TO_CLASS[c]: int(np.sum(y_by_split[sp] == c)) for c in sorted(ID_TO_CLASS)
                },
            }
            for sp in ("train", "val", "test")
        },
    }
    with open(out_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("\n=== RESUME FINAL DU DATASET ===")
    print(f"Echelle fixe (Train p2..p99) : [{vmin:.2f}, {vmax:.2f}] | Ignores : {skipped}")
    for sp in ("train", "val", "test"):
        c = metadata["counts"][sp]
        print(f"  {sp:5s} -> X={X_by_split[sp].shape} | total={c['total']:4d} | {c['per_class']}")
    print(f"Features tabulaires : {len(feature_cols)} colonnes -> {out_dir / 'features.csv'}")
    print(f"Apercu visuel       : {preview_path}")
    print("Termine avec succes !")


if __name__ == "__main__":
    main()
