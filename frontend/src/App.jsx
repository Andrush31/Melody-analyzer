import { useState } from 'react'
import ChordDiagram from './ChordDiagram'

function App() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [resultData, setResultData] = useState(null)
  const [error, setError] = useState('')

  const handleExtract = async (e) => {
    e.preventDefault()
    if (!url) return
    
    setLoading(true)
    setError('')
    setResultData(null)

    try {
      const response = await fetch('http://localhost:8000/api/extract', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      })
      
      const data = await response.json()
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to extract chords')
      }
      
      if (data.success) {
        setResultData(data.data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      <div className="glass-panel">
        <header className="header">
          <h1>Guitar Chord Extractor</h1>
          <p>Drop a YouTube link and discover the hidden chords within seconds.</p>
        </header>

        <form onSubmit={handleExtract} className="form-group">
          <input 
            type="url" 
            placeholder="https://www.youtube.com/watch?v=..." 
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="url-input"
            required
          />
          <button type="submit" className="extract-btn" disabled={loading}>
            {loading ? <span className="spinner"></span> : 'Extract Chords'}
          </button>
        </form>

        {error && <div className="error-msg">{error}</div>}

        {loading && (
          <div className="loading-state">
            <div className="pulse-wave"></div>
            <p>Analyzing audio frequencies... This may take a minute.</p>
          </div>
        )}

        {resultData && !loading && (
          <div className="results-container">
            
            <div className="stems-section">
              <h2>Stems: Piste Izolate</h2>
              <div className="stems-grid">
                <div className="stem-player">
                  <span>🎙️ Voce Solo</span>
                  <audio controls src={resultData.stems.vocals} />
                </div>
                <div className="stem-player">
                  <span>🎹 Chitară / Clape</span>
                  <audio controls src={resultData.stems.other} />
                </div>
                <div className="stem-player">
                  <span>🎸 Bass</span>
                  <audio controls src={resultData.stems.bass} />
                </div>
                <div className="stem-player">
                  <span>🥁 Tobe / Percuție</span>
                  <audio controls src={resultData.stems.drums} />
                </div>
              </div>
            </div>

            <div className="used-chords-section">
              <h2>Acorduri Folosite</h2>
              <div className="used-chords-grid">
                {resultData.used_chords.map((chordName) => (
                  <div key={chordName} id={`chord-${chordName}`} className="used-chord-item">
                    <span className="used-chord-title">{chordName}</span>
                    <ChordDiagram chord={chordName} />
                  </div>
                ))}
              </div>
            </div>

            <div className="lyrics-sheet">
              {resultData.blocks.map((block, bIdx) => (
                <div key={bIdx} className="song-block">
                  {block.type === 'instrumental' && (
                    <div className="instrumental-block">
                       <span className="block-label">[Instrumental]</span>
                       <div className="instrumental-chords">
                         {block.chords.map((c, i) => (
                           <a key={i} href={`#chord-${c.chord}`} className="inline-chord">{c.chord}</a>
                         ))}
                       </div>
                    </div>
                  )}

                  {block.type === 'verse' && (
                    <div className="lyric-line">
                      {block.words.map((w, wIdx) => (
                        <span key={wIdx} className="word-group">
                          {w.chords_list && w.chords_list.length > 0 && (
                            <span className="floating-chords">
                               {w.chords_list.map((c, cIdx) => (
                                 <a key={cIdx} href={`#chord-${c}`} className="floating-chord">{c}</a>
                               ))}
                            </span>
                          )}
                          <span className="word-text">{w.word}</span>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>

          </div>
        )}
      </div>
    </div>
  )
}

export default App
