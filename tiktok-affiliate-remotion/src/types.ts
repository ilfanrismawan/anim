export type CharacterMood = 'chill' | 'shocked' | 'sweating' | 'smug';
export type GhostMood = 'hidden' | 'peeking' | 'spooky' | 'chill';
export type RoomLighting = 'dark' | 'red-alert' | 'cozy';

export interface SubtitleCue {
  id: string;
  startSec: number;
  endSec: number;
  speaker: 'narrator' | 'user' | 'ghost';
  text: string;
  highlightWord?: string;
  /** Optional VO audio file inside /public, e.g. "audio/vo-s1.mp3" */
  audioFile?: string;
}

export interface SfxCue {
  id: string;
  startSec: number;
  audioFile: string;
  volume?: number;
}

export interface SceneBeat {
  startSec: number;
  endSec: number;
  characterMood: CharacterMood;
  ghostMood: GhostMood;
  lighting: RoomLighting;
  shakeIntensity?: number;
  showProductInHand?: boolean;
  showProductCard?: boolean;
}

export interface AffiliateProduct {
  name: string;
  tagline: string;
  priceLabel: string;
  originalPriceLabel?: string;
  discountBadge?: string;
  bullets: string[];
  /** Optional filename inside /public, e.g. "product.png". Uses built-in SVG if omitted. */
  imageFile?: string;
}

export interface EpisodeConfig {
  title: string;
  hookText: string;
  hookEndSec: number;
  fps: number;
  durationSec: number;
  /** Optional VO audio filename inside /public, e.g. "vo.mp3" */
  voAudioFile?: string;
  /** Optional BGM audio filename inside /public, e.g. "bgm.mp3" */
  bgmAudioFile?: string;
  product: AffiliateProduct;
  beats: SceneBeat[];
  subtitles: SubtitleCue[];
  sfx?: SfxCue[];
}
