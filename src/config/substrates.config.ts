import { AgentAnPbrTexturePack, SubstratePresetId } from '../types/packaging';

/**
 * PHASE 2: SUBSTRATE CONFIGURATION CONTRACT
 * Physical PBR material registry decoupled from model-specific artwork (albedo maps).
 * Any newly imported model automatically inherits these physical shaders across its panels.
 */
export interface SubstratePreset {
  id: string;
  name: string;
  weightGsm: number;
  roughness: number;
  metalness: number;
  clearcoat: number;
  clearcoatRoughness?: number;
  envMapIntensity?: number;
  normalMapUrl?: string;
  normalScale?: [number, number];
  roughnessMapUrl?: string;
  isKraftCore?: boolean;
}

export type CanonicalSubstrateId =
  | 'KRAFT_400GSM'
  | 'CCNB_350GSM'
  | 'IVORY_300GSM'
  | 'METALLIC_FOIL';

export const SUBSTRATE_REGISTRY: Record<CanonicalSubstrateId, SubstratePreset> = {
  KRAFT_400GSM: {
    id: 'KRAFT_400GSM',
    name: '400GSM DUPLEX / KRAFT CORRUGATED (E-FLUTE)',
    weightGsm: 400,
    roughness: 0.82,
    metalness: 0.0,
    clearcoat: 0.0,
    clearcoatRoughness: 0.85,
    envMapIntensity: 0.45,
    normalMapUrl: '/textures/substrates/kraft_corrugated_normal.png',
    normalScale: [0.6, 0.6],
    roughnessMapUrl: '/textures/substrates/kraft_roughness.png',
    isKraftCore: true,
  },
  CCNB_350GSM: {
    id: 'CCNB_350GSM',
    name: '350GSM CCNB + FLUTE RIGID BOARD',
    weightGsm: 350,
    roughness: 0.65,
    metalness: 0.0,
    clearcoat: 0.1,
    clearcoatRoughness: 0.45,
    envMapIntensity: 0.65,
    normalMapUrl: '/textures/substrates/coated_paper_normal.png',
    normalScale: [0.3, 0.3],
    isKraftCore: false,
  },
  IVORY_300GSM: {
    id: 'IVORY_300GSM',
    name: '300GSM HIGH-BRIGHT IVORY BOARD (GLOSS COATED)',
    weightGsm: 300,
    roughness: 0.22,
    metalness: 0.02,
    clearcoat: 0.75,
    clearcoatRoughness: 0.08,
    envMapIntensity: 1.05,
    isKraftCore: false,
  },
  METALLIC_FOIL: {
    id: 'METALLIC_FOIL',
    name: 'METALLIC FOIL EMBOSS + SPOT UV',
    weightGsm: 350,
    roughness: 0.18,
    metalness: 0.85,
    clearcoat: 1.0,
    clearcoatRoughness: 0.05,
    envMapIntensity: 1.4,
    isKraftCore: false,
  },
};

/**
 * Bridge legacy/UI SubstratePresetId keys to canonical SUBSTRATE_REGISTRY entries.
 */
export const UI_TO_CANONICAL_SUBSTRATE: Record<
  Exclude<SubstratePresetId, 'AGENT_AN_CUSTOM_PBR'>,
  CanonicalSubstrateId
> = {
  DUPLEX_KRAFT_CORRUGATED: 'KRAFT_400GSM',
  CCNB_EFLUTE_MATTE: 'CCNB_350GSM',
  IVORY_GLOSS_COATED: 'IVORY_300GSM',
  METALLIC_FOIL_SPOT_UV: 'METALLIC_FOIL',
};

/**
 * Resolve any canonical registry ID or UI SubstratePresetId into a concrete SubstratePreset.
 */
export function resolveSubstratePreset(
  presetId: SubstratePresetId | CanonicalSubstrateId | string,
  customPbrPack?: AgentAnPbrTexturePack
): SubstratePreset {
  if (presetId in SUBSTRATE_REGISTRY) {
    return SUBSTRATE_REGISTRY[presetId as CanonicalSubstrateId];
  }

  if (presetId === 'AGENT_AN_CUSTOM_PBR' && customPbrPack) {
    const scale = customPbrPack.normalScale ?? 0.5;
    return {
      id: 'AGENT_AN_CUSTOM_PBR',
      name: customPbrPack.packName || 'AGENT AN CUSTOM PBR',
      weightGsm: customPbrPack.gsm ?? 350,
      roughness: customPbrPack.roughness ?? 0.35,
      metalness: customPbrPack.metalness ?? 0.1,
      clearcoat: customPbrPack.roughness < 0.35 ? 0.65 : 0.1,
      clearcoatRoughness: Math.max(0.05, (customPbrPack.roughness ?? 0.35) * 0.4),
      envMapIntensity: 0.85 + (customPbrPack.metalness ?? 0) * 0.6,
      normalMapUrl: customPbrPack.normalMap ?? undefined,
      normalScale: [scale, scale],
      roughnessMapUrl: customPbrPack.roughnessMap ?? undefined,
      isKraftCore: (customPbrPack.roughness ?? 0.5) >= 0.75,
    };
  }

  const mapped =
    UI_TO_CANONICAL_SUBSTRATE[
      presetId as Exclude<SubstratePresetId, 'AGENT_AN_CUSTOM_PBR'>
    ];
  if (mapped) {
    return SUBSTRATE_REGISTRY[mapped];
  }

  return SUBSTRATE_REGISTRY.KRAFT_400GSM;
}
