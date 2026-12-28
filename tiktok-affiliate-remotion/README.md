# TikTok Affiliate 2D Meme (Remotion)

Template video 2D animasi horor komedi vertikal (1080×1920, 60 fps) untuk TikTok Affiliate menggunakan Remotion.

## Cara Preview & Render

```powershell
# Buka Remotion Studio (live preview di browser)
npm run studio

# Render video MP4 ke out/video.mp4
npm run build
```

## Cara Ganti Cerita, Subtitle & Produk

1. Edit [src/data/sampleEpisode.ts](src/data/sampleEpisode.ts):
   - `hookText`: teks hook di 0–3 detik pertama
   - `product`: nama produk, harga, diskon, dan 3 poin keunggulan (opsional `imageFile` di folder `public/`)
   - `beats`: urutan mood karakter (`chill`, `shocked`, `sweating`, `smug`), mood pocong (`hidden`, `peeking`, `spooky`, `chill`), dan pencahayaan (`dark`, `red-alert`, `cozy`)
   - `subtitles`: teks subtitle per segmen + kata yang di-highlight kuning
2. Jika sudah ada file audio Voice Over / BGM, taruh di folder `public/` (misal `public/vo.mp3` dan `public/bgm.mp3`), lalu aktifkan `voAudioFile` / `bgmAudioFile` di `sampleEpisode.ts`.
