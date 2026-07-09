import React, { useState } from 'react';
import { useSelector } from 'react-redux';
import { Mic, Search, Plus, CheckCircle2, Circle, Smile, Meh, Frown } from 'lucide-react';

const Form = () => {
  const formState = useSelector((state) => state.interaction);
  const [isListening, setIsListening] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState(null);

  const handleVoiceNote = async () => {
    if (isListening && mediaRecorder) {
      mediaRecorder.stop();
      setIsListening(false);
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const audioChunks = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunks.push(e.data);
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach(track => track.stop());
        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
        
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        
        try {
          const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
          const response = await fetch(`${apiUrl}/api/transcribe`, {
            method: 'POST',
            body: formData,
          });
          
          if (!response.ok) throw new Error('Transcription failed');
          const data = await response.json();
          window.dispatchEvent(new CustomEvent('setChatInput', { detail: data.text }));
        } catch (err) {
          console.error(err);
          alert("Transcription failed. Please try again.");
        }
      };

      recorder.start();
      setMediaRecorder(recorder);
      setIsListening(true);
    } catch (err) {
      console.error(err);
      alert("Microphone access denied or not supported.");
    }
  };

  return (
    <div className="form-panel">
      <h1 className="main-title">Log HCP Interaction</h1>
      <h2 className="section-title">Interaction Details</h2>
      
      <div className="form-grid">
        <div className="form-group">
          <label>HCP Name</label>
          <input 
            type="text" 
            placeholder="" 
            value={formState.hcpName} 
            readOnly 
            className={formState.hcpName ? "active-field" : ""}
          />
        </div>
        <div className="form-group">
          <label>Interaction Type</label>
          <select value={formState.interactionType} readOnly className={formState.interactionType ? "active-field" : ""}>
            <option value="Meeting">Meeting</option>
            <option value="Call">Call</option>
            <option value="Email">Email</option>
          </select>
        </div>
        <div className="form-group">
          <label>Date</label>
          <input type="text" value={formState.date} placeholder="MM/DD/YYYY" readOnly className={formState.date ? "active-field" : ""} />
        </div>
        <div className="form-group">
          <label>Time</label>
          <input type="text" value={formState.time} placeholder="HH:MM AM/PM" readOnly className={formState.time ? "active-field" : ""} />
        </div>
        <div className="form-group full-width">
          <label>Attendees</label>
          <input 
            type="text" 
            placeholder="Enter names or search..." 
            value={formState.attendees} 
            readOnly 
            className={formState.attendees ? "active-field" : ""}
          />
        </div>
        <div className="form-group full-width">
          <label>Topics Discussed</label>
          <textarea 
            rows="3" 
            placeholder=""
            value={formState.topicsDiscussed}
            readOnly
            className={formState.topicsDiscussed ? "active-field" : ""}
          ></textarea>
          <div 
            className="voice-note-link" 
            onClick={handleVoiceNote} 
            style={{cursor: 'pointer', color: isListening ? '#ef4444' : '#3b82f6'}}
          >
            <Mic size={14} />
            <span>{isListening ? "Listening... (Click again to stop)" : "Summarize from Voice Note (Requires Consent)"}</span>
          </div>
        </div>
      </div>

      <div className="section-title" style={{marginTop: '2rem'}}>Materials Shared / Samples Distributed</div>
      
      <div className="form-grid">
        <div className="form-group full-width">
          <label>Materials Shared</label>
          <div style={{ position: 'relative' }}>
            <input 
              type="text" 
              placeholder={formState.materialsShared ? "" : "No materials added."} 
              value={formState.materialsShared}
              readOnly
              className={formState.materialsShared ? "active-field" : ""}
            />
            <div 
              style={{ position: 'absolute', right: '10px', top: '10px', display: 'flex', gap: '4px', alignItems: 'center', color: '#64748b', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
              onClick={() => alert("As per strict requirements, this form is controlled exclusively by the AI! Please type in the chat to add materials.")}
            >
              <Search size={14} /> Search/Add
            </div>
          </div>
        </div>
        <div className="form-group full-width" style={{marginTop: '-0.5rem'}}>
          <label>Samples Distributed</label>
          <div style={{ position: 'relative' }}>
            <input 
              type="text" 
              placeholder={formState.samplesDistributed ? "" : "No samples added."} 
              value={formState.samplesDistributed}
              readOnly
              className={formState.samplesDistributed ? "active-field" : ""}
            />
            <div 
              style={{ position: 'absolute', right: '10px', top: '10px', display: 'flex', gap: '4px', alignItems: 'center', color: '#3b82f6', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
              onClick={() => alert("As per strict requirements, this form is controlled exclusively by the AI! Please type in the chat to add a sample.")}
            >
              <Plus size={14} /> Add Sample
            </div>
          </div>
        </div>
      </div>

      <div className="form-group full-width" style={{marginTop: '1rem'}}>
        <label>Observed/Inferred HCP Sentiment</label>
        <div className="sentiment-group">
          <div className="sentiment-option">
            {formState.sentiment.toLowerCase() === 'positive' ? <CheckCircle2 size={16} color="#8b5cf6" /> : <Circle size={16} color="#cbd5e1"/>}
            <Smile size={18} color="#8b5cf6" />
            <span>Positive</span>
          </div>
          <div className="sentiment-option">
            {formState.sentiment.toLowerCase() === 'neutral' ? <CheckCircle2 size={16} color="#eab308" /> : <Circle size={16} color="#cbd5e1"/>}
            <Meh size={18} color="#eab308" />
            <span>Neutral</span>
          </div>
          <div className="sentiment-option">
            {formState.sentiment.toLowerCase() === 'negative' ? <CheckCircle2 size={16} color="#f97316" /> : <Circle size={16} color="#cbd5e1"/>}
            <Frown size={18} color="#f97316" />
            <span>Negative</span>
          </div>
        </div>
      </div>
      
      <div className="form-group full-width" style={{marginTop: '1.5rem'}}>
        <label>Outcomes</label>
        <textarea 
          rows="2" 
          placeholder="Key outcomes or agreements..."
          value={formState.outcomes}
          readOnly
          className={formState.outcomes ? "active-field" : ""}
        ></textarea>
      </div>

      <div className="form-group full-width" style={{marginTop: '1.5rem', marginBottom: '2rem'}}>
        <label>Follow-up Actions</label>
        <textarea 
          rows="2" 
          placeholder="Enter next steps or tasks..."
          value={formState.followUpActions}
          readOnly
          className={formState.followUpActions ? "active-field" : ""}
        ></textarea>
      </div>
    </div>
  );
};

export default Form;
