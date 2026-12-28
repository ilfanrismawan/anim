import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AffiliateProduct } from '../types';

interface ProductCardProps {
  product: AffiliateProduct;
  visible: boolean;
  startSec: number;
}

export const ProductCard: React.FC<ProductCardProps> = ({
  product,
  visible,
  startSec,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!visible) return null;

  const startFrame = Math.floor(startSec * fps);
  const entrance = spring({
    frame: Math.max(0, frame - startFrame),
    fps,
    config: { damping: 13, stiffness: 160 },
  });

  const arrowBob = Math.sin(frame * 0.25) * 10;

  return (
    <>
      {/* Main Affiliate Product Card */}
      <div
        style={{
          position: 'absolute',
          top: 190,
          left: 70,
          right: 70,
          backgroundColor: '#ffffff',
          border: '8px solid #0f172a',
          borderRadius: 32,
          padding: 36,
          boxShadow: '16px 16px 0px #0f172a',
          transform: `translateY(${interpolate(entrance, [0, 1], [-120, 0])}px) scale(${entrance})`,
          fontFamily: 'system-ui, -apple-system, sans-serif',
        }}
      >
        {/* Discount Badge */}
        {product.discountBadge && (
          <div
            style={{
              position: 'absolute',
              top: -26,
              right: 28,
              backgroundColor: '#ef4444',
              color: '#ffffff',
              border: '5px solid #0f172a',
              borderRadius: 16,
              padding: '10px 22px',
              fontSize: 30,
              fontWeight: 900,
              boxShadow: '6px 6px 0px #0f172a',
              transform: 'rotate(3deg)',
            }}
          >
            {product.discountBadge}
          </div>
        )}

        <div style={{ display: 'flex', gap: 28, alignItems: 'center' }}>
          {/* Product Thumbnail or Built-in Vector */}
          <div
            style={{
              width: 220,
              height: 220,
              borderRadius: 24,
              backgroundColor: '#f3e8ff',
              border: '5px solid #0f172a',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              overflow: 'hidden',
            }}
          >
            {product.imageFile ? (
              <Img
                src={staticFile(product.imageFile)}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            ) : (
              <svg viewBox="0 0 160 160" width="170" height="170">
                <circle cx="80" cy="70" r="48" fill="#a855f7" stroke="#0f172a" strokeWidth="6" />
                <circle cx="64" cy="54" r="14" fill="#fde047" opacity="0.9" />
                <circle cx="96" cy="72" r="8" fill="#67e8f9" opacity="0.9" />
                <rect x="44" y="110" width="72" height="28" rx="10" fill="#1e293b" stroke="#0f172a" strokeWidth="6" />
              </svg>
            )}
          </div>

          <div style={{ flex: 1 }}>
            <div
              style={{
                fontSize: 38,
                fontWeight: 900,
                color: '#0f172a',
                lineHeight: 1.15,
              }}
            >
              {product.name}
            </div>
            <div
              style={{
                fontSize: 26,
                fontWeight: 700,
                color: '#64748b',
                marginTop: 8,
              }}
            >
              {product.tagline}
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: 16, marginTop: 18 }}>
              <span
                style={{
                  fontSize: 44,
                  fontWeight: 900,
                  color: '#16a34a',
                }}
              >
                {product.priceLabel}
              </span>
              {product.originalPriceLabel && (
                <span
                  style={{
                    fontSize: 28,
                    fontWeight: 700,
                    color: '#94a3b8',
                    textDecoration: 'line-through',
                  }}
                >
                  {product.originalPriceLabel}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Feature Bullets */}
        <div style={{ marginTop: 26, display: 'flex', flexDirection: 'column', gap: 12 }}>
          {product.bullets.map((bullet, idx) => (
            <div
              key={idx}
              style={{
                backgroundColor: '#f8fafc',
                border: '4px solid #0f172a',
                borderRadius: 16,
                padding: '12px 20px',
                fontSize: 28,
                fontWeight: 800,
                color: '#0f172a',
              }}
            >
              ✅ {bullet}
            </div>
          ))}
        </div>
      </div>

      {/* Bottom-Left Yellow Basket Pointer (TikTok Affiliate Position) */}
      <div
        style={{
          position: 'absolute',
          bottom: 58 + arrowBob,
          left: 44,
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          backgroundColor: '#facc15',
          color: '#0f172a',
          border: '5px solid #0f172a',
          borderRadius: 20,
          padding: '12px 24px',
          fontFamily: 'system-ui, -apple-system, sans-serif',
          fontSize: 28,
          fontWeight: 900,
          boxShadow: '6px 6px 0px #0f172a',
        }}
      >
        <span>↙️ KERANJANG KUNING</span>
      </div>
    </>
  );
};
