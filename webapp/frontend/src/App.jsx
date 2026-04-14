import { useState, useRef } from 'react'
import axios from 'axios'
import WaveformChart from './components/WaveformChart'
import ConstellationPlot from './components/ConstellationPlot'
import PredictionPanel from './components/PredictionPanel'

const API = import.meta.env.VITE_API_URL || '/api'

const MODULATIONS = [
  'BPSK','QPSK','8PSK','16QAM','64QAM','FM','AM-DSB-WC','GMSK'
]

const SNR_OPTIONS = [-10, -5, 0, 5, 10, 15, 20]

export default function App() {
  const [modulation, setModulation]   = useState('16QAM')
  const [snr, setSnr]                 = useState(10)
  const [modelType, setModelType]     = useState('complex')
  const [result, setResult]           = useState(null)
  const [loading, setLoading]         = useState(false)
  const [error, setError]             = useState(null)
  const [mode, setMode]               = useState('generate') // 'generate' | 'upload'
  const fileRef                       = useRef()

  const runGenerate = async () => {
    setLoading(true); setError(null)
    try {
      const res = await axios.post(`${API}/generate`, {
        modulation, snr_db: snr, model: modelType
      })
      setResult(res.data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Server error — is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  const runUpload = async () => {
    const file = fileRef.current?.files?.[0]
    if (!file) { setError('Please select a .npy file'); return }
    setLoading(true); setError(null)
    const form = new FormData()
    form.append('file', file)
    form.append('model', modelType)
    try {
      const res = await axios.post(`${API}/predict`, form)
      setResult(res.data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Upload failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ minHeight: '100vh', background: 'var(--navy)' }}>

      {/* ── Header ── */}
      <header style={{
        background: '#0A1520',
        borderBottom: '2px solid var(--teal)',
        padding: '18px 32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--teal)', boxShadow: '0 0 8px #0F7173' }} />
            <span style={{ fontSize: 20, fontWeight: 700, letterSpacing: 1 }}>CVNet-RF</span>
            <span style={{ fontSize: 13, color: 'var(--teal)', fontWeight: 500, marginLeft: 4 }}>
              Live Signal Classifier
            </span>
          </div>
          <p style={{ fontSize: 12, color: 'var(--slate)', marginTop: 4 }}>
            Complex-Valued Neural Network · RadioML 2018.01A · 24 Modulation Classes
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <a href="https://github.com/sohelimi/CVNet-RF" target="_blank" rel="noreferrer"
            style={{ fontSize: 12, color: 'var(--slate)', textDecoration: 'none', padding: '6px 12px',
              border: '1px solid #1C3050', borderRadius: 6, background: '#0D1F2D' }}>
            GitHub
          </a>
          <a href="https://huggingface.co/sohelimi/cvnet-rf" target="_blank" rel="noreferrer"
            style={{ fontSize: 12, color: 'var(--gold)', textDecoration: 'none', padding: '6px 12px',
              border: '1px solid #B45309', borderRadius: 6, background: '#0D1F2D' }}>
            HuggingFace
          </a>
        </div>
      </header>

      {/* ── Main ── */}
      <main style={{ maxWidth: 1100, margin: '0 auto', padding: '28px 24px' }}>

        {/* Mode toggle */}
        <div style={{ display: 'flex', gap: 4, marginBottom: 24, background: '#0A1520',
          borderRadius: 8, padding: 4, width: 'fit-content', border: '1px solid #1C3050' }}>
          {['generate', 'upload'].map(m => (
            <button key={m} onClick={() => setMode(m)} style={{
              padding: '7px 20px', borderRadius: 6, border: 'none', cursor: 'pointer',
              fontSize: 13, fontWeight: 500, fontFamily: 'var(--font)',
              background: mode === m ? 'var(--teal)' : 'transparent',
              color: mode === m ? 'var(--navy)' : 'var(--slate)',
              transition: 'all 0.2s'
            }}>
              {m === 'generate' ? '⚡ Generate Signal' : '📂 Upload .npy'}
            </button>
          ))}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: 20, alignItems: 'start' }}>

          {/* ── Controls panel ── */}
          <div style={{ background: 'var(--card)', borderRadius: 10, padding: 20,
            border: '1px solid var(--border)', display: 'flex', flexDirection: 'column', gap: 18 }}>

            <h3 style={{ fontSize: 13, color: 'var(--tealLt)', fontFamily: 'var(--mono)', letterSpacing: 1 }}>
              PARAMETERS
            </h3>

            {/* Model selector */}
            <div>
              <label style={{ fontSize: 12, color: 'var(--slate)', display: 'block', marginBottom: 6 }}>
                Model
              </label>
              <div style={{ display: 'flex', gap: 6 }}>
                {['complex', 'real'].map(m => (
                  <button key={m} onClick={() => setModelType(m)} style={{
                    flex: 1, padding: '8px 0', borderRadius: 6, border: '1px solid',
                    borderColor: modelType === m ? 'var(--teal)' : 'var(--border)',
                    background: modelType === m ? 'rgba(15,113,115,0.15)' : 'transparent',
                    color: modelType === m ? 'var(--tealLt)' : 'var(--slate)',
                    fontSize: 12, fontWeight: 600, cursor: 'pointer', fontFamily: 'var(--mono)'
                  }}>
                    {m === 'complex' ? 'ComplexCNN' : 'RealCNN'}
                    <div style={{ fontSize: 10, fontWeight: 400, marginTop: 2 }}>
                      {m === 'complex' ? '379K params' : '934K params'}
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {mode === 'generate' ? (
              <>
                {/* Modulation selector */}
                <div>
                  <label style={{ fontSize: 12, color: 'var(--slate)', display: 'block', marginBottom: 6 }}>
                    Modulation Scheme
                  </label>
                  <select value={modulation} onChange={e => setModulation(e.target.value)} style={{
                    width: '100%', padding: '9px 12px', borderRadius: 6,
                    background: '#0A1520', border: '1px solid var(--border)',
                    color: 'var(--white)', fontSize: 13, fontFamily: 'var(--mono)', cursor: 'pointer'
                  }}>
                    {MODULATIONS.map(m => <option key={m} value={m}>{m}</option>)}
                  </select>
                </div>

                {/* SNR slider */}
                <div>
                  <label style={{ fontSize: 12, color: 'var(--slate)', display: 'flex',
                    justifyContent: 'space-between', marginBottom: 6 }}>
                    <span>SNR</span>
                    <span style={{ color: 'var(--gold)', fontFamily: 'var(--mono)' }}>{snr} dB</span>
                  </label>
                  <input type="range" min={-20} max={30} step={1} value={snr}
                    onChange={e => setSnr(Number(e.target.value))}
                    style={{ width: '100%', accentColor: 'var(--teal)', cursor: 'pointer' }}
                  />
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: '#3D5A73', marginTop: 2 }}>
                    <span>−20 dB (noisy)</span>
                    <span>+30 dB (clean)</span>
                  </div>
                </div>

                <button onClick={runGenerate} disabled={loading} style={{
                  padding: '11px 0', background: loading ? '#0A4A4C' : 'var(--teal)',
                  border: 'none', borderRadius: 8, color: loading ? 'var(--slate)' : 'var(--navy)',
                  fontSize: 14, fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
                  transition: 'all 0.2s', fontFamily: 'var(--font)'
                }}>
                  {loading ? '⏳ Running...' : '▶ Run Inference'}
                </button>
              </>
            ) : (
              <>
                <div>
                  <label style={{ fontSize: 12, color: 'var(--slate)', display: 'block', marginBottom: 6 }}>
                    Upload I/Q file (.npy)
                  </label>
                  <input ref={fileRef} type="file" accept=".npy" style={{
                    width: '100%', padding: '8px', borderRadius: 6,
                    background: '#0A1520', border: '1px solid var(--border)',
                    color: 'var(--slate)', fontSize: 12, cursor: 'pointer'
                  }} />
                  <p style={{ fontSize: 10, color: '#3D5A73', marginTop: 4 }}>
                    Shape: (2, 1024) or (1024, 2) — float32
                  </p>
                </div>

                <button onClick={runUpload} disabled={loading} style={{
                  padding: '11px 0', background: loading ? '#0A4A4C' : 'var(--teal)',
                  border: 'none', borderRadius: 8, color: loading ? 'var(--slate)' : 'var(--navy)',
                  fontSize: 14, fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
                  fontFamily: 'var(--font)'
                }}>
                  {loading ? '⏳ Running...' : '▶ Classify Signal'}
                </button>
              </>
            )}

            {/* Stats */}
            <div style={{ borderTop: '1px solid var(--border)', paddingTop: 14 }}>
              <p style={{ fontSize: 11, color: '#3D5A73', marginBottom: 8, fontFamily: 'var(--mono)' }}>
                MODEL STATS
              </p>
              {[
                ['Dataset',  'RadioML 2018.01A'],
                ['Classes',  '24 modulations'],
                ['ComplexCNN acc', '50.3% val'],
                ['RealCNN acc',    '54.4% val'],
                ['Latency',  '< 2 ms'],
              ].map(([k, v]) => (
                <div key={k} style={{ display: 'flex', justifyContent: 'space-between',
                  marginBottom: 5, fontSize: 11 }}>
                  <span style={{ color: 'var(--slate)' }}>{k}</span>
                  <span style={{ color: 'var(--white)', fontFamily: 'var(--mono)' }}>{v}</span>
                </div>
              ))}
            </div>
          </div>

          {/* ── Results panel ── */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>

            {error && (
              <div style={{ background: '#1A0808', border: '1px solid #7F1D1D',
                borderRadius: 8, padding: '12px 16px', fontSize: 13, color: '#FCA5A5' }}>
                ⚠ {error}
              </div>
            )}

            {!result && !loading && (
              <div style={{ background: 'var(--card)', borderRadius: 10, padding: 48,
                border: '1px solid var(--border)', textAlign: 'center' }}>
                <div style={{ fontSize: 48, marginBottom: 16 }}>📡</div>
                <p style={{ fontSize: 15, color: 'var(--slate)', marginBottom: 8 }}>
                  Select a modulation and SNR, then click <strong style={{ color: 'var(--tealLt)' }}>Run Inference</strong>
                </p>
                <p style={{ fontSize: 12, color: '#3D5A73' }}>
                  CVNet-RF will classify the signal in real time using a complex-valued neural network
                </p>
              </div>
            )}

            {loading && (
              <div style={{ background: 'var(--card)', borderRadius: 10, padding: 48,
                border: '1px solid var(--teal)', textAlign: 'center' }}>
                <div style={{ fontSize: 13, color: 'var(--tealLt)', fontFamily: 'var(--mono)',
                  letterSpacing: 2, animation: 'pulse 1s infinite' }}>
                  RUNNING INFERENCE...
                </div>
                <div style={{ marginTop: 16, display: 'flex', justifyContent: 'center', gap: 6 }}>
                  {[0,1,2].map(i => (
                    <div key={i} style={{
                      width: 8, height: 8, borderRadius: '50%', background: 'var(--teal)',
                      animation: `bounce 0.8s ${i * 0.15}s infinite alternate`
                    }} />
                  ))}
                </div>
              </div>
            )}

            {result && !loading && (
              <>
                {/* Charts row */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
                  <WaveformChart iqI={result.iq_i} iqQ={result.iq_q} />
                  <ConstellationPlot iqI={result.iq_i} iqQ={result.iq_q} />
                </div>
                {/* Prediction */}
                <PredictionPanel result={result} />
              </>
            )}
          </div>
        </div>

        {/* Footer */}
        <footer style={{ marginTop: 40, textAlign: 'center', borderTop: '1px solid #1C3050', paddingTop: 20 }}>
          <p style={{ fontSize: 12, color: '#3D5A73' }}>
            CVNet-RF · Complex-Valued Neural Networks for Automatic Modulation Classification ·{' '}
            <a href="https://github.com/sohelimi/CVNet-RF" style={{ color: 'var(--teal)', textDecoration: 'none' }}>
              GitHub
            </a>{' '}·{' '}
            <a href="https://huggingface.co/sohelimi/cvnet-rf" style={{ color: 'var(--gold)', textDecoration: 'none' }}>
              HuggingFace
            </a>
          </p>
        </footer>
      </main>

      <style>{`
        @keyframes pulse { 0%,100% { opacity:1 } 50% { opacity:0.4 } }
        @keyframes bounce { from { transform: translateY(0) } to { transform: translateY(-8px) } }
      `}</style>
    </div>
  )
}
