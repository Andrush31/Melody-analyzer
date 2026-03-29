import React from 'react';

function getChordPositions(chordName) {
  // Pre-defined perfect open chords for standard sounding open keys
  const OPEN_CHORDS = {
    'C': [-1, 3, 2, 0, 1, 0],
    'D': [-1, -1, 0, 2, 3, 2],
    'E': [0, 2, 2, 1, 0, 0],
    'G': [3, 2, 0, 0, 0, 3],
    'A': [-1, 0, 2, 2, 2, 0],
    'Am': [-1, 0, 2, 2, 1, 0],
    'Dm': [-1, -1, 0, 2, 3, 1],
    'Em': [0, 2, 2, 0, 0, 0],
    'C7': [-1, 3, 2, 3, 1, 0],
    'D7': [-1, -1, 0, 2, 1, 2],
    'E7': [0, 2, 0, 1, 0, 0],
    'G7': [3, 2, 0, 0, 0, 1],
    'A7': [-1, 0, 2, 0, 2, 0],
    'Cmaj7': [-1, 3, 2, 0, 0, 0],
    'Dmaj7': [-1, -1, 0, 2, 2, 2],
    'Emaj7': [0, 2, 1, 1, 0, 0],
    'Amaj7': [-1, 0, 2, 1, 2, 0],
    'Dm7': [-1, -1, 0, 2, 1, 1],
    'Em7': [0, 2, 0, 0, 0, 0],
    'Am7': [-1, 0, 2, 0, 1, 0],
    'Dsus2': [-1, -1, 0, 2, 3, 0],
    'Asus2': [-1, 0, 2, 2, 0, 0],
    'Dsus4': [-1, -1, 0, 2, 3, 3],
    'Asus4': [-1, 0, 2, 2, 3, 0],
    'F': [1, 3, 3, 2, 1, 1], 
    'F#': [2, 4, 4, 3, 2, 2],
    'Fm': [1, 3, 3, 1, 1, 1],
    'F#m': [2, 4, 4, 2, 2, 2],
    'Gm': [3, 5, 5, 3, 3, 3],
    'Bm': [-1, 2, 4, 4, 3, 2]
  };

  if (OPEN_CHORDS[chordName]) return OPEN_CHORDS[chordName];
  
  // Parse Note and Type for barre chord generation
  let root = chordName.charAt(0);
  let type = chordName.slice(1);
  if (chordName.length > 1 && (chordName[1] === '#' || chordName[1] === 'b')) {
    root = chordName.slice(0, 2);
    type = chordName.slice(2);
  }
  
  const ROOT_FRETS = {
    'C': { E: 8, A: 3 }, 'C#': { E: 9, A: 4 }, 'D': { E: 10, A: 5 }, 'D#': { E: 11, A: 6 },
    'E': { E: 0, A: 7 }, 'F': { E: 1, A: 8 }, 'F#': { E: 2, A: 9 }, 'G': { E: 3, A: 10 },
    'G#': { E: 4, A: 11 }, 'A': { E: 5, A: 0 }, 'A#': { E: 6, A: 1 }, 'B': { E: 7, A: 2 }
  };
  
  const SHAPES = {
    '': { E: [0, 2, 2, 1, 0, 0], A: [-1, 0, 2, 2, 2, 0] },
    'm': { E: [0, 2, 2, 0, 0, 0], A: [-1, 0, 2, 2, 1, 0] },
    '7': { E: [0, 2, 0, 1, 0, 0], A: [-1, 0, 2, 0, 2, 0] },
    'maj7': { E: [0, -1, 1, 1, 0, -1], A: [-1, 0, 2, 1, 2, 0] },
    'm7': { E: [0, 2, 0, 0, 0, 0], A: [-1, 0, 2, 0, 1, 0] },
    'sus2': { E: [-1, 0, 2, 2, 0, 0], A: [-1, 0, 2, 2, 0, 0] }, // forced to A 
    'sus4': { E: [0, 2, 2, 2, 0, 0], A: [-1, 0, 2, 2, 3, 0] },
    'dim': { E: [-1, 0, 1, 2, 1, -1], A: [-1, 0, 1, 2, 1, -1] } // forced to A
  };

  if (!SHAPES[type]) {
    type = ''; 
  }
  
  if (!ROOT_FRETS[root]) return null;

  const fretsE = ROOT_FRETS[root].E;
  const fretsA = ROOT_FRETS[root].A;
  
  // Choose nearest barre shape to the nut
  let stringToUse = 'E';
  let rootFret = fretsE;
  
  if ((fretsA < fretsE && type !== 'dim' && type !== 'sus2') || type === 'dim' || type === 'sus2') {
     stringToUse = 'A';
     rootFret = fretsA;
  }
  
  const shape = SHAPES[type][stringToUse];
  return shape.map(offset => offset === -1 ? -1 : offset + rootFret);
}

const ChordDiagram = ({ chord }) => {
  const frets = getChordPositions(chord);
  if (!frets) return null;

  const numFrets = 4;
  const activeFrets = frets.filter(f => f > 0);
  const minFret = activeFrets.length > 0 ? Math.min(...activeFrets) : 1;
  const maxFret = activeFrets.length > 0 ? Math.max(...activeFrets) : 4;
  
  let startFret = 1;
  if (maxFret > 4) {
    if (minFret > 1) {
       startFret = minFret;
    } else {
       startFret = maxFret - 3;
    }
  }

  const stringSpacing = 14;
  const fretSpacing = 16;
  const width = stringSpacing * 5;
  const height = fretSpacing * numFrets;
  const paddingX = 16;
  const paddingTop = 15;
  const paddingBot = 5;

  return (
    <div style={{ margin: '5px 0' }}>
      <svg 
        width={width + paddingX*2} 
        height={height + paddingTop + paddingBot} 
        viewBox={`0 0 ${width + paddingX*2} ${height + paddingTop + paddingBot}`}
      >
        <g transform={`translate(${paddingX}, ${paddingTop})`}>
          {/* Fret offset number indicator */}
          {startFret > 1 && (
            <text x="-12" y={fretSpacing / 2 + 4} fontSize="10" fill="#cbd5e1">{startFret}</text>
          )}

          {/* Frets (horizontal lines) */}
          {[0, 1, 2, 3, 4].map(i => (
            <line 
              key={`fret-${i}`}
              x1={0} y1={i * fretSpacing} 
              x2={width} y2={i * fretSpacing} 
              stroke={i === 0 && startFret === 1 ? "#cbd5e1" : "#475569"} 
              strokeWidth={i === 0 && startFret === 1 ? 3 : 1}
            />
          ))}

          {/* Strings (vertical lines) */}
          {[0, 1, 2, 3, 4, 5].map(i => (
            <line 
              key={`str-${i}`}
              x1={i * stringSpacing} y1={0} 
              x2={i * stringSpacing} y2={height} 
              stroke="#475569" 
              strokeWidth={1}
            />
          ))}

          {/* Dots and open/muted marks */}
          {frets.map((fret, i) => {
            // Muted string
            if (fret === -1) {
              return <text key={`dot-${i}`} x={i * stringSpacing} y="-5" fontSize="10" fill="#ef4444" textAnchor="middle">x</text>;
            }
            // Open string
            if (fret === 0) {
              return <text key={`dot-${i}`} x={i * stringSpacing} y="-5" fontSize="10" fill="#3b82f6" textAnchor="middle">○</text>;
            }
            
            // Pressed string (Green Dot)
            const visualFret = fret - startFret;
            if (visualFret >= 0 && visualFret < numFrets) {
              return (
                <circle 
                  key={`dot-${i}`}
                  cx={i * stringSpacing} 
                  cy={visualFret * fretSpacing + fretSpacing / 2} 
                  r="4.5" 
                  fill="#10b981" 
                />
              )
            }
            return null;
          })}
        </g>
      </svg>
    </div>
  );
};

export default ChordDiagram;
