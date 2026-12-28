import { EditorialEpisodeConfig } from '../compositions/EditorialPuppetAffiliate';

export const EDITORIAL_SAMPLE_EPISODE: EditorialEpisodeConfig = {
  title: 'Stop Kontak di Atas Bantal (Original Comic-Editorial)',
  fps: 60,
  durationSec: 26.5,
  bgmAudioFile: 'audio-bakso/bgm-deadpan.mp3',
  product: {
    name: 'Lampu Tidur Proyektor Galaxy',
    tagline: 'Kamar Aman, Estetik, Bebas Drama',
    priceLabel: 'Rp 49.000',
    originalPriceLabel: 'Rp 129.000',
    discountBadge: 'DISKON 62%',
    bullets: [
      'Cahaya lembut, nyaman untuk tidur',
      'Mode RGB + timer otomatis hemat listrik',
      'Aman tanpa kabel berantakan di kasur',
    ],
  },
  beats: [
    // SHOT 1A: Wide Bedroom Shot (0.2s - 3.8s)
    {
      id: 'e1a',
      startSec: 0.2,
      endSec: 3.8,
      bgType: 'bedroom-pillow-outlet',
      headerTitle: 'KAMAR TIDUR JAM 02:00',
      subtitleText: 'Jangan pernah menaruh stop kontak di atas bantal,',
      audioFile: 'audio-editorial/e1.mp3',
      camera: { zoomStart: 1.0, zoomEnd: 1.06 },
      puppets: [
        {
          pose: 'idle-worried',
          shirtColor: '#e07a5f',
          pantsColor: '#2b2d42',
          x: 710,
          y: 1320,
          scale: 1.38,
        },
      ],
    },
    // SHOT 1B: Close-up on the Sparking Stop Kontak on Pillow (3.8s - 7.4s)
    {
      id: 'e1b',
      startSec: 3.8,
      endSec: 7.4,
      bgType: 'bedroom-pillow-outlet',
      headerTitle: 'STOP KONTAK DI KASUR',
      subtitleText: 'selaper apa pun kuota HP kamu.',
      camera: { zoomStart: 1.45, zoomEnd: 1.55, panX: 160, panY: -240 },
      puppets: [
        {
          pose: 'shocked',
          shirtColor: '#e07a5f',
          pantsColor: '#2b2d42',
          x: 710,
          y: 1320,
          scale: 1.38,
        },
      ],
    },
    // SHOT 2A: Bill Spike Cutaway (7.5s - 10.7s)
    {
      id: 'e2a',
      startSec: 7.5,
      endSec: 10.7,
      bgType: 'bill-spike',
      subLabel: 'ILUSTRASI KOMEDI',
      headerTitle: 'BEBERAPA MENIT KEMUDIAN',
      subtitleText: 'Beberapa menit kemudian,',
      audioFile: 'audio-editorial/e2.mp3',
      camera: { zoomStart: 0.96, zoomEnd: 1.06 },
      puppets: [],
    },
    // SHOT 2B: Close-up Reaction to Rising Bill (10.7s - 13.8s)
    {
      id: 'e2b',
      startSec: 10.7,
      endSec: 13.8,
      bgType: 'bill-spike',
      headerTitle: 'TAGIHAN NAIK DRASTIS',
      subtitleText: 'tagihan listrik kamar langsung naik drastis.',
      camera: { zoomStart: 1.15, zoomEnd: 1.25, panY: 50 },
      puppets: [
        {
          pose: 'shocked',
          shirtColor: '#e07a5f',
          pantsColor: '#2b2d42',
          x: 240,
          y: 1480,
          scale: 1.3,
        },
      ],
    },
    // SHOT 3A: Ops Room Wide Shot (13.9s - 16.5s)
    {
      id: 'e3a',
      startSec: 13.9,
      endSec: 16.5,
      bgType: 'ops-room',
      headerTitle: 'PUSAT OPERASI LISTRIK',
      subtitleText: 'Bahkan petugas operasi listrik',
      audioFile: 'audio-editorial/e3.mp3',
      camera: { zoomStart: 1.0, zoomEnd: 1.04 },
      puppets: [
        {
          pose: 'talking-point',
          shirtColor: '#3d5a80',
          pantsColor: '#2b2d42',
          hasMustache: true,
          hasGlasses: true,
          x: 330,
          y: 1380,
          scale: 1.4,
        },
        {
          pose: 'shocked',
          shirtColor: '#81b29a',
          pantsColor: '#2b2d42',
          x: 770,
          y: 1380,
          scale: 1.25,
        },
      ],
    },
    // SHOT 3B: Close-up on Puzzled Technician (16.5s - 19.2s)
    {
      id: 'e3b',
      startSec: 16.5,
      endSec: 19.2,
      bgType: 'ops-room',
      headerTitle: 'GRAFIK MEMUNCAK',
      subtitleText: 'kebingungan melihat grafiknya.',
      camera: { zoomStart: 1.38, zoomEnd: 1.46, panX: 180, panY: -120 },
      puppets: [
        {
          pose: 'talking-point',
          shirtColor: '#3d5a80',
          pantsColor: '#2b2d42',
          hasMustache: true,
          hasGlasses: true,
          x: 330,
          y: 1380,
          scale: 1.4,
        },
      ],
    },
    // SHOT 4: Cozy Galaxy Room + Affiliate Product Card (19.3s - 26.5s)
    {
      id: 'e4',
      startSec: 19.3,
      endSec: 26.5,
      bgType: 'cozy-galaxy-room',
      headerTitle: 'SOLUSI AMAN & ESTETIK',
      subtitleText:
        'Biar aman dan tetap estetik, mending pakai Lampu Tidur Proyektor di keranjang kuning.',
      audioFile: 'audio-editorial/e4.mp3',
      showProductCard: true,
      camera: { zoomStart: 1.0, zoomEnd: 1.05 },
      puppets: [
        {
          pose: 'holding-product',
          shirtColor: '#e07a5f',
          pantsColor: '#2b2d42',
          x: 540,
          y: 1520,
          scale: 1.35,
        },
      ],
    },
  ],
};
