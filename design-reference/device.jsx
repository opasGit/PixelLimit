// device.jsx — ESP32 2.8" display module bezel mockup
// Exports to window: ESP32Module

function ESP32Module({ children, screenWidth = 240, screenHeight = 320, orientation = 'portrait', label = 'ESP32-2432S028R' }) {
  const isLandscape = orientation === 'landscape';
  const sW = isLandscape ? screenHeight : screenWidth;
  const sH = isLandscape ? screenWidth : screenHeight;

  // PCB dimensions
  const padX = 36;
  const padTop = 30;
  const padBottom = 80;
  const pcbW = sW + padX * 2;
  const pcbH = sH + padTop + padBottom;

  // Helper: pixel-row pin headers
  const PinHeader = ({ count = 8, vertical = false }) => {
    const pinSize = 6;
    const gap = 4;
    return (
      <div
        style={{
          display: 'flex',
          flexDirection: vertical ? 'column' : 'row',
          gap,
        }}
      >
        {Array.from({ length: count }).map((_, i) => (
          <div
            key={i}
            style={{
              width: pinSize,
              height: pinSize,
              background: '#c9a449',
              border: '1px solid #6b4f1b',
              borderRadius: 1,
              boxShadow: 'inset 0 0 0 1px #2a1d05',
            }}
          />
        ))}
      </div>
    );
  };

  return (
    <div
      style={{
        position: 'relative',
        width: pcbW,
        height: pcbH,
        background: 'linear-gradient(135deg, #1f4d2b 0%, #2a6638 50%, #1f4d2b 100%)',
        backgroundColor: '#234d29',
        boxShadow: 'inset 0 0 20px rgba(0,0,0,0.45), 0 6px 18px rgba(0,0,0,0.35)',
        borderRadius: 4,
        fontFamily: 'monospace',
      }}
    >
      {/* PCB silkscreen texture */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'radial-gradient(rgba(255,255,255,0.04) 1px, transparent 1px)',
          backgroundSize: '4px 4px',
          pointerEvents: 'none',
        }}
      />

      {/* Mounting holes */}
      {[
        [10, 10], [pcbW - 18, 10],
        [10, pcbH - 18], [pcbW - 18, pcbH - 18],
      ].map(([x, y], i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: x,
            top: y,
            width: 8,
            height: 8,
            background: '#c9a449',
            border: '1px solid #6b4f1b',
            borderRadius: 4,
            boxShadow: 'inset 0 0 0 1.5px #1a1006',
          }}
        />
      ))}

      {/* Top silkscreen label */}
      <div
        style={{
          position: 'absolute',
          top: 8,
          left: 0,
          right: 0,
          textAlign: 'center',
          color: 'rgba(255,255,255,0.55)',
          fontSize: 9,
          letterSpacing: 2,
        }}
      >
        {label}
      </div>

      {/* Screen frame (black bezel) */}
      <div
        style={{
          position: 'absolute',
          left: padX - 6,
          top: padTop - 6,
          width: sW + 12,
          height: sH + 12,
          background: '#0a0a0a',
          borderRadius: 2,
          boxShadow: '0 0 0 1px #000, inset 0 0 8px rgba(0,0,0,0.8)',
          padding: 6,
          boxSizing: 'border-box',
        }}
      >
        {/* The actual screen content */}
        <div
          style={{
            width: sW,
            height: sH,
            background: '#000',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          {children}
        </div>
      </div>

      {/* Side pin headers */}
      <div style={{ position: 'absolute', left: 6, top: padTop + 10, display: 'flex', flexDirection: 'column', gap: 4 }}>
        <PinHeader count={Math.floor((sH - 20) / 10)} vertical />
      </div>
      <div style={{ position: 'absolute', right: 6, top: padTop + 10, display: 'flex', flexDirection: 'column', gap: 4 }}>
        <PinHeader count={Math.floor((sH - 20) / 10)} vertical />
      </div>

      {/* Bottom: ESP32 chip + USB + TF slot */}
      <div
        style={{
          position: 'absolute',
          bottom: 8,
          left: padX,
          right: padX,
          display: 'flex',
          alignItems: 'flex-end',
          justifyContent: 'space-between',
          gap: 8,
        }}
      >
        {/* USB-C port */}
        <div
          style={{
            width: 30,
            height: 14,
            background: '#1a1a1a',
            border: '1px solid #444',
            borderRadius: 6,
            boxShadow: 'inset 0 0 4px rgba(0,0,0,0.8)',
          }}
        />

        {/* ESP-WROOM-32 module */}
        <div
          style={{
            width: 90,
            height: 50,
            background: 'linear-gradient(180deg, #2c2c2c, #1a1a1a)',
            border: '1px solid #000',
            borderRadius: 2,
            position: 'relative',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexDirection: 'column',
            boxShadow: '0 2px 4px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.06)',
          }}
        >
          <div style={{ color: '#888', fontSize: 7, letterSpacing: 0.5 }}>ESP-WROOM-32</div>
          <div style={{ color: '#555', fontSize: 6, marginTop: 1 }}>FCC ID: 2AC7Z</div>
          {/* RF antenna trace zigzag */}
          <svg width={90} height={8} style={{ position: 'absolute', top: -8, left: 0 }}>
            <polyline points="0,4 10,0 20,4 30,0 40,4 50,0 60,4 70,0 80,4 90,0" fill="none" stroke="#c9a449" strokeWidth="1.5" />
          </svg>
        </div>

        {/* TF / Reset buttons */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <div style={{ width: 28, height: 10, background: '#444', border: '1px solid #222', borderRadius: 1, color: '#888', fontSize: 6, textAlign: 'center', lineHeight: '10px' }}>TF</div>
          <div style={{ width: 28, height: 10, background: '#222', border: '1px solid #000', borderRadius: 5, color: '#666', fontSize: 6, textAlign: 'center', lineHeight: '10px' }}>RST</div>
        </div>
      </div>
    </div>
  );
}

Object.assign(window, { ESP32Module });
