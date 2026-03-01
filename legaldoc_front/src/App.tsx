import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Home from './pages/Home';
import DocumentSelector from './pages/DocumentSelector';
import Wizard from './pages/Wizard';
import Confirmation from './pages/Confirmation';
import Tracker from './pages/Tracker';
import MyDocuments from './pages/MyDocuments';

function Header() {
  return (
    <header className="header">
      <div className="container header__container">
        <Link to="/" className="header__logo">
          <div className="header__logo-icon">⚖️</div>
          LegalDoc AI
        </Link>
        <nav className="header__nav">
          <Link to="/documents">Documents</Link>
          <Link to="/my-documents">Mon Historique</Link>
          <Link to="/documents" className="btn btn--primary btn--sm">Générer →</Link>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <Router>
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/documents" element={<DocumentSelector />} />
          <Route path="/wizard/:slug" element={<Wizard />} />
          <Route path="/confirmation/:id" element={<Confirmation />} />
          <Route path="/tracker/:id" element={<Tracker />} />
          <Route path="/my-documents" element={<MyDocuments />} />
        </Routes>
      </main>
    </Router>
  );
}
