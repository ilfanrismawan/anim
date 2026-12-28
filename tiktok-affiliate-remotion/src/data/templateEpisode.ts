import { DeadpanEpisodeConfig } from '../compositions/DeadpanStoryAffiliate';

/**
 * TEMPLATE KOSONG (Deadpan Absurd Storyteller)
 * Salin file ini untuk membuat episode orisinal baru.
 * Lihat panduan lengkap struktur 8-beat di: docs/deadpan-absurd-template.md
 */
export const TEMPLATE_EPISODE: DeadpanEpisodeConfig = {
  title: 'Judul Episode Orisinal Kamu',
  fps: 60,
  durationSec: 59.0,
  bgmAudioFile: 'audio-bakso/bgm-deadpan.mp3',
  sfxPopFile: 'audio-bakso/sfx-pop.mp3',
  product: {
    name: '[NAMA PRODUK AFFILIATE]',
    tagline: '[TAGLINE SINGKAT PRODUK]',
    priceLabel: 'Rp 00.000',
    originalPriceLabel: 'Rp 000.000',
    discountBadge: 'DISKON 00%',
    bullets: [
      '[Keunggulan 1]',
      '[Keunggulan 2]',
      '[Keunggulan 3 / punchline komedi]',
    ],
  },
  cues: [
    {
      id: 'beat1',
      startSec: 0.2,
      endSec: 5.0,
      text: 'Kalau kamu [kondisi mustahil], jangan panik.',
      highlightWord: 'jangan panik',
      scene: 'bakso',
      audioFile: 'audio-bakso/b1.mp3',
    },
    {
      id: 'beat2',
      startSec: 5.2,
      endSec: 9.0,
      text: '[Aksi konyol] aja ke arah [objek random].',
      highlightWord: '[objek random]',
      scene: 'gelinding',
      audioFile: 'audio-bakso/b2.mp3',
    },
    {
      id: 'beat3',
      startSec: 9.2,
      endSec: 17.0,
      text: 'Di sana ada [hewan/objek], tapi ternyata [benda receh] punya [Tokoh Lokal].',
      highlightWord: '[Tokoh Lokal]',
      scene: 'bebek-telur',
      audioFile: 'audio-bakso/b3.mp3',
    },
    {
      id: 'beat4',
      startSec: 17.2,
      endSec: 28.0,
      text: 'Nah, [Tokoh Lokal] marah, terus berubah jadi [benda]. [Detail aneh], padahal hari ini [hari random].',
      highlightWord: '[benda]',
      scene: 'pak-rt-kipas',
      audioFile: 'audio-bakso/b4.mp3',
    },
    {
      id: 'beat5',
      startSec: 28.2,
      endSec: 40.5,
      text: 'Makanya jangan pernah [larangan aneh]. Nanti [benda]nya [aksi mustahil].',
      highlightWord: 'jangan pernah',
      scene: 'sendal-sayur',
      audioFile: 'audio-bakso/b6.mp3',
    },
    {
      id: 'beat6',
      startSec: 40.7,
      endSec: 49.5,
      text: '[Warga komplek / Anak kos] udah tahu ini dari dulu. Makanya mereka [kebiasaan aneh].',
      highlightWord: 'dari dulu',
      scene: 'ibu-mi',
      audioFile: 'audio-bakso/b8.mp3',
    },
    {
      id: 'beat7',
      startSec: 49.7,
      endSec: 55.2,
      text: 'Jadi intinya, kalau [situasi], kamu perlu [NAMA PRODUK].',
      highlightWord: '[NAMA PRODUK]',
      scene: 'kulkas-outro',
      audioFile: 'audio-bakso/b10.mp3',
    },
    {
      id: 'beat8',
      startSec: 55.4,
      endSec: 59.0,
      text: '[Kalimat penutup paradoks, misal: Sampai jumpa minggu kemarin!]',
      highlightWord: 'minggu kemarin',
      scene: 'kulkas-outro',
      audioFile: 'audio-bakso/b11.mp3',
      showProductCard: true,
    },
  ],
};
