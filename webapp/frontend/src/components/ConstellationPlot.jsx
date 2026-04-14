import { ScatterChart, Scatter, XAxis, YAxis, ResponsiveContainer, ReferenceLine } from 'recharts'

export default function ConstellationPlot({ iqI, iqQ }) {
  if (!iqI || iqI.length === 0) return null

  // Use every 4th point for constellation (256/4 = 64 points)
  const data = iqI
    .filter((_, i) => i % 4 === 0)
    .map((v, i) => ({ x: parseFloat(v.toFixed(3)), y: parseFloat(iqQ[i * 4]?.toFixed(3) ?? 0) }))

  return (
    <div style={{ background: '#0A1520', borderRadius: 8, padding: '12px 4px 4px', border: '1px solid #1C3050' }}>
      <p style={{ fontSize: 11, color: '#8BA8C0', marginBottom: 8, paddingLeft: 12, fontFamily: 'var(--mono)' }}>
        CONSTELLATION DIAGRAM (I vs Q)
      </p>
      <ResponsiveContainer width="100%" height={160}>
        <ScatterChart margin={{ top: 4, right: 16, bottom: 4, left: 4 }}>
          <XAxis dataKey="x" type="number" domain={['auto', 'auto']} hide />
          <YAxis dataKey="y" type="number" domain={['auto', 'auto']} hide />
          <ReferenceLine x={0} stroke="#1C3050" strokeDasharray="3 3" />
          <ReferenceLine y={0} stroke="#1C3050" strokeDasharray="3 3" />
          <Scatter data={data} fill="#14A0A3" opacity={0.8} />
        </ScatterChart>
      </ResponsiveContainer>
      <div style={{ display: 'flex', justifyContent: 'space-between', paddingLeft: 12, paddingRight: 12, marginTop: 4 }}>
        <span style={{ fontSize: 10, color: '#3D5A73' }}>← I →</span>
        <span style={{ fontSize: 10, color: '#3D5A73' }}>↑ Q ↓</span>
      </div>
    </div>
  )
}
