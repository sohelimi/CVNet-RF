export default function PredictionPanel({ result }) {
  if (!result) return null

  const { decision, confidence, predictions, inference_ms, model } = result
  const colors = ['#F59E0B', '#0F7173', '#0F7173', '#0F7173', '#0F7173']

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>

      {/* Decision banner */}
      <div style={{
        background: 'linear-gradient(135deg, #0A1A0A, #0D2A0D)',
        border: '1px solid #22C55E',
        borderLeft: '4px solid #22C55E',
        borderRadius: 8,
        padding: '14px 18px',
      }}>
        <div style={{ fontSize: 11, color: '#22C55E', fontFamily: 'var(--mono)', marginBottom: 4 }}>
          DECISION
        </div>
        <div style={{ fontSize: 26, fontWeight: 700, color: '#F59E0B', letterSpacing: 1 }}>
          {decision}
        </div>
        <div style={{ fontSize: 13, color: '#8BA8C0', marginTop: 4 }}>
          <span style={{ color: '#22C55E', fontWeight: 600 }}>{confidence}% confidence</span>
          {'  ·  '}
          <span style={{ fontFamily: 'var(--mono)' }}>{inference_ms} ms</span>
          {'  ·  '}
          <span style={{ textTransform: 'capitalize' }}>{model}CNN</span>
        </div>
      </div>

      {/* Probability bars */}
      <div style={{ background: '#0A1520', borderRadius: 8, padding: 14, border: '1px solid #1C3050' }}>
        <p style={{ fontSize: 11, color: '#8BA8C0', marginBottom: 10, fontFamily: 'var(--mono)' }}>
          TOP-5 CLASS PROBABILITIES
        </p>
        {predictions.map((p, i) => (
          <div key={p.label} style={{ marginBottom: i < predictions.length - 1 ? 8 : 0 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
              <span style={{ fontSize: 12, color: colors[i], fontWeight: i === 0 ? 700 : 400, fontFamily: 'var(--mono)' }}>
                {p.label}
              </span>
              <span style={{ fontSize: 12, color: colors[i], fontFamily: 'var(--mono)' }}>
                {(p.confidence * 100).toFixed(1)}%
              </span>
            </div>
            <div style={{ background: '#162235', borderRadius: 4, height: 8, overflow: 'hidden' }}>
              <div style={{
                width: `${(p.confidence * 100).toFixed(1)}%`,
                height: '100%',
                background: colors[i],
                borderRadius: 4,
                transition: 'width 0.6s ease',
              }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
