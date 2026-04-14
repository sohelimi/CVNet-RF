import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, Tooltip } from 'recharts'

export default function WaveformChart({ iqI, iqQ }) {
  if (!iqI || iqI.length === 0) return null

  const data = iqI.map((v, i) => ({ t: i, I: parseFloat(v.toFixed(3)), Q: parseFloat(iqQ[i].toFixed(3)) }))

  return (
    <div style={{ background: '#0A1520', borderRadius: 8, padding: '12px 4px 4px', border: '1px solid #1C3050' }}>
      <p style={{ fontSize: 11, color: '#8BA8C0', marginBottom: 8, paddingLeft: 12, fontFamily: 'var(--mono)' }}>
        I/Q WAVEFORM — first 256 samples
      </p>
      <ResponsiveContainer width="100%" height={140}>
        <LineChart data={data}>
          <XAxis dataKey="t" hide />
          <YAxis domain={['auto', 'auto']} hide />
          <Tooltip
            contentStyle={{ background: '#162235', border: '1px solid #1C3050', fontSize: 11 }}
            labelStyle={{ color: '#8BA8C0' }}
          />
          <Line type="monotone" dataKey="I" stroke="#0F7173" dot={false} strokeWidth={1.5} name="I (In-phase)" />
          <Line type="monotone" dataKey="Q" stroke="#F59E0B" dot={false} strokeWidth={1.5} name="Q (Quadrature)" />
        </LineChart>
      </ResponsiveContainer>
      <div style={{ display: 'flex', gap: 16, paddingLeft: 12, marginTop: 4 }}>
        <span style={{ fontSize: 10, color: '#0F7173' }}>━ I (In-phase)</span>
        <span style={{ fontSize: 10, color: '#F59E0B' }}>━ Q (Quadrature)</span>
      </div>
    </div>
  )
}
