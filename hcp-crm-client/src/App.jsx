import React from 'react';
import Form from './components/Form';
import Chat from './components/Chat';
import './index.css';

function App() {
  return (
    <div className="app-container">
      <div className="split-layout">
        <Form />
        <Chat />
      </div>
    </div>
  );
}

export default App;
